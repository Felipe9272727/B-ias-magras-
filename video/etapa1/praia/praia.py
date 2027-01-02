"""A praia dos Kravi no Blender 4.2: areia, mar, lamina d'agua, espuma, linha de mare, pedra, planta e o Teide de verdade. Metros.

    import costa, praia; costa.usa('agua')               a forma e as contas sem Blender ficam em costa.py (altura, normal, agua, dobra)
    P = praia.Praia(cena)                                o que nao depende da camera: Teide, mar aberto, pedras, linha de mare, plantas
    P.foca(quadros, s=, l=, ...)                         a cada plano, com a camera ja na cena: areia fina, graos, agua e bolhas em volta do ponto (s, l)
    P.atualiza(t)                                        t em segundos da onda; o resultado nunca depende de outro quadro

A luz vem do bloco LUZ (luz.ceu) e a areia de perto do bloco CHAO (areia.tinta_areia e os graos dele), que tem que estar em $PH/blocos (traz.sh)."""
import bpy, os, sys, math, subprocess, time
import numpy as np
from mathutils import Vector, Matrix
AQUI = os.path.dirname(os.path.abspath(__file__)); AQUI in sys.path or sys.path.insert(0, AQUI); PH = os.environ.get('PH', '/tmp/ph'); sys.path.append(f'{PH}/blocos/video/etapa1/chao')
import sulco, onda as O, costa as C, alga as A, chao, graos, areia, vivo
from pincel import Mat, Grupo, V
RELEASE = 'https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/'; INSUMOS = 'praia_insumos_v3.blend'; RENDA = 'praia_renda_v1.npy'; LADO_RENDA = 2.4
lad, sobe, NIV = O.lad, O.sobe, lambda: C.NIVEL
CINZA = (.2126, .7152, .0722)
MEDIA = (.1450, .1318, .1332)                            # cor media da areia pintada do bloco CHAO (soma dos minerais dele x .76 de sombra x o tom que ele mede em prova_cor.py)
ENCHARCA = (.63, .605, .58)                            # a areia que a onda encharca e mais escura que a areia so umida do CHAO


def baixa(f):
    g = os.path.join(PH, f); os.makedirs(os.path.dirname(g), exist_ok=True)
    if not os.path.exists(g): subprocess.run(['curl', '-fsSL', '--retry', '4', '-A', 'estudo-3d/1.0', '-o', g + '.p', RELEASE + f], check=True); os.replace(g + '.p', g)
    return g
def grade(centro, fino, cresce, a, b, igual=0.):
    """pontos de a ate b, juntos no centro e cada vez mais abertos para longe; `igual` = metros em volta do centro com passo fixo"""
    k = np.arange(0, 6000); d = fino / cresce * (np.exp(np.minimum(k * math.log1p(cresce), 30)) - 1); meio = np.arange(1, int(igual / fino)) * fino; fim = meio[-1] if len(meio) else 0.; x = np.r_[centro - fim - d[::-1], centro - meio[::-1][1:], centro, centro + meio[:-1], centro + fim + d] if igual else np.r_[centro - d[::-1], centro + d[1:]]; x = x[(x > a) & (x < b)]; return np.r_[a, x, b].astype(np.float32)


# ------------------------------------------------------------------ blender: malha, imagem, pontos
def malha_grade(nome, nl, ns):
    me = bpy.data.meshes.new(nome); nf = (nl - 1) * (ns - 1); i = np.arange(nl - 1)[:, None] * ns + np.arange(ns - 1)[None]; q = np.stack([i, i + 1, i + ns + 1, i + ns], -1)
    me.vertices.add(nl * ns); me.loops.add(nf * 4); me.polygons.add(nf); me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, nf * 4, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(nf, bool)); me.update(calc_edges=True); return me
def malha_faces(nome, v, f):
    me = bpy.data.meshes.new(nome); me.vertices.add(len(v)); me.loops.add(f.size); me.polygons.add(len(f)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, f.shape[1], dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update(calc_edges=True); return me
def co(me): v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); return v.reshape(-1, 3)
def poe_co(me, x, y, z): me.vertices.foreach_set('co', np.stack([x, y, z], -1).astype(np.float32).ravel())
def atributo(me, nome, v):
    v = np.asarray(v, np.float32); tipo = 'FLOAT' if v.ndim == 1 else 'FLOAT_VECTOR'; a = me.attributes.get(nome) or me.attributes.new(nome, tipo, 'POINT'); a.data.foreach_set('value' if v.ndim == 1 else 'vector', v.ravel())
def imagem(nome, a, real=True):
    a = np.asarray(a, np.float32); h, w = a.shape[:2]; im = bpy.data.images.new(nome, w, h, float_buffer=real, is_data=True); p = np.ones((h, w, 4), np.float32); p[..., :a.shape[2] if a.ndim == 3 else 3] = a if a.ndim == 3 else a[..., None]; im.pixels.foreach_set(p.ravel()); im.update(); return im
def grupo_pontos(mat):
    """vertices com raio viram esferas exatas; o atributo `velocity` passa junto e da o desfoque de movimento"""
    g = bpy.data.node_groups.new('bolhas', 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links; a, z = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
    n = N.new('GeometryNodeInputNamedAttribute'); n.data_type = 'FLOAT'; n.inputs['Name'].default_value = 'raio'; raio = next(s for s in n.outputs if s.name == 'Attribute' and s.enabled); m = N.new('GeometryNodeMeshToPoints'); s = N.new('GeometryNodeSetMaterial'); s.inputs['Material'].default_value = mat
    L.new(a.outputs[0], m.inputs['Mesh']); L.new(raio, m.inputs['Radius']); L.new(m.outputs[0], s.inputs['Geometry']); L.new(s.outputs[0], z.inputs[0]); return g


class Mapa:
    """imagem de molhado de uma janela da praia: (s0, largura, l0, comprimento); serve a textura e serve aos graos"""
    def __init__(m, j, n): m.j = j; m.s = (j[0] + (np.arange(n[0]) + .5) / n[0] * j[1]).astype(np.float32); m.l = (j[2] + (np.arange(n[1]) + .5) / n[1] * j[3]).astype(np.float32); m.a = None
    def faz(m, t): L = m.l[:, None]; m.a, u = O.escuro(m.s[None], L, t, True); return np.stack([m.a, 1 - sobe(-.55, .30, m.s[None] - O.mare(L) + .10 * lad('mancha')(m.s[None], L)), u], -1)
    def le(m, s, l):
        u = np.clip((s - m.j[0]) / m.j[1] * len(m.s) - .5, 0, len(m.s) - 1.001); v = np.clip((l - m.j[2]) / m.j[3] * len(m.l) - .5, 0, len(m.l) - 1.001); i, k = u.astype(int), v.astype(int); u, v, a = u - i, v - k, m.a; return ((a[k, i] * (1 - u) + a[k, i + 1] * u) * (1 - v) + (a[k + 1, i] * (1 - u) + a[k + 1, i + 1] * u) * v).astype(np.float32)


class Placa:
    """a altura da praia guardada numa grade de 2,5 mm em volta da camera: a mesma forma, lida depressa por milhoes de graos"""
    def __init__(p, x, y, meio=1.9, passo=.0025):
        p.n = int(2 * meio / passo) + 1; p.p, p.x0, p.y0 = passo, round((x - meio) / passo) * passo, round((y - meio) / passo) * passo; k = np.arange(p.n) * passo; X, Y = np.meshgrid(p.x0 + k, p.y0 + k); p.z = C.minha(X, Y)
    def __call__(p, x, y):
        u, v = (x - p.x0) / p.p, (y - p.y0) / p.p; d = (u >= 0) & (v >= 0) & (u < p.n - 1) & (v < p.n - 1); z = np.empty(np.shape(x)); i, j = u[d].astype(int), v[d].astype(int); a, b = u[d] - i, v[d] - j; z[d] = (p.z[j, i] * (1 - a) + p.z[j, i + 1] * a) * (1 - b) + (p.z[j + 1, i] * (1 - a) + p.z[j + 1, i + 1] * a) * b
        if not d.all(): z[~d] = C.minha(x[~d], y[~d])
        return z


class Praia:
    PRETA = (1., 1., 1.)           # quanto a areia escurece quando vista de longe, sem os graos soltos que fazem sombra (so os planos da abertura mudam)
    MAR_AZ = (-84, 45, 430)      # de onde ate onde vai o mar aberto, em graus; quem olha para o alto-mar muda antes de criar
    def __init__(P, cena, detalhe=1., livre=None):
        t0 = time.time(); P.cena, P.detalhe = cena, detalhe; P.fala = lambda *a: print(f'[praia {time.time() - t0:5.1f}s]', *a, flush=True); P.livre = livre or (lambda x, y, r: True); P.relogios = []; P.bolhas = {}; P.amostra = {}; P.doplano = []; P.com_ceu = False; P.velhas = []; P.olho = np.array([0., 0., .13]); P.me_lam = None
        try: P.renda = np.load(baixa(RENDA)).astype(np.float32) / 65535
        except Exception as e: import espuma_tex; P.fala('sem renda pronta, faco uma', e); P.renda = espuma_tex.renda(1024, LADO_RENDA)
        chao.CHAOS['praia'] = C.minha; chao.usa('praia')
        c = cena.cycles; c.transparent_max_bounces = 48; c.max_bounces = 7; P.t_renda = imagem('renda', P.renda, False); P.t_ond = imagem('ondinha', np.clip(lad('ondinha').z / 8 + .5, 0, 1)); P.grupo_ar(); P.grupo_molhado(); P.pecas(); P.pedras(); P.longe(); P.mat_agua_(); P.linha_de_mare(); P.plantas(); C.ONDE == 'toca' and P.cascalho(); P.fala('praia pronta, falta o plano')
    def poe(P, o): P.cena.collection.objects.link(o); return o

    # ---------------- ar: o que esta longe toma a cor do horizonte da propria foto do ceu
    def grupo_ar(P):
        g = P.g_ar = Grupo('ar', (('cor', 'Shader'), ('alcance', 'Float')), (('cor', 'Shader'),)); dist = g.longe(); x, y, z = g.sep(g.vm('SCALE', g.geo('Incoming'), -1.)); h = g.f('MAXIMUM', g.sep(g.geo())[2], 2.); k = (1. - g.f('EXPONENT', h / -1400.)) * 1400. / h; d = dist * (.34 + .66 * k) / g.entra('alcance')      # o ar sujo mora embaixo: a montanha alta fica mais limpa que a base
        r, v, b = (1. - g.f('EXPONENT', d * -q) for q in (.90, 1., 1.24)); u = g.f('ARCTAN2', y, x) / (2 * math.pi) + .5; e = g.no('TexImage', interpolation='Linear', extension='REPEAT'); g.poe(e.inputs[0], g.vec(u, .5)); P.no_ar = e; cr, cg, cb = g.sep(V(g, e.outputs[0])); preto = g.emite((0, 0, 0), 0.); g.sai(cor=g.soma(g.mistura(g.entra('cor'), preto, v), g.emite(g.vec(cr * r, cg * v, cb * b))))
    def nevoa(P, m, s, alcance=15000.): m.mat.cycles.emission_sampling = 'NONE'; return m.usa(P.g_ar, cor=s, alcance=alcance)['cor']
    def ceu(P):
        """le no mundo montado pelo bloco LUZ a cor do horizonte (1 a 5 graus) em volta toda"""
        if P.com_ceu: return
        n = P.cena.world.node_tree.nodes; im = next(q for q in n if q.type == 'TEX_ENVIRONMENT').image; giro = next(q for q in n if q.type == 'MAPPING').inputs['Rotation'].default_value[2]; w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); p = np.minimum(p.reshape(h, w, 4)[..., :3], 4.); j = slice(int(h * (.5 + 1 / 180)), int(h * (.5 + 5 / 180)) + 1); faixa = p[j].mean(0); k = max(3, w // 60) | 1; faixa = np.stack([np.convolve(np.r_[c[-k:], c, c[:k]], np.hanning(k + 2)[1:-1] / np.hanning(k + 2).sum(), 'same')[k:-k] for c in faixa.T], 1)
        N = 192; az = -math.pi + (np.arange(N) + .5) / N * 2 * math.pi; col = np.floor(((math.pi - (az + giro)) / (2 * math.pi) % 1.) * w).astype(int) % w; P.no_ar.image = imagem('ar', np.repeat(faixa[col][None], 2, 0)); P.com_ceu = True; P.fala('cor do ar atras do Teide', [round(float(v), 3) for v in faixa[col][int((math.radians(73) + math.pi) / (2 * math.pi) * N)]])

    # ---------------- molhado: dois mapas que atualiza() refaz a cada quadro, lidos por todos os materiais
    def sl(P, m):
        """s e l do ponto. A conta e reta ate l = 40 m; dali em diante uma tabela desconta a curva da baia, senao a areia seca de longe sai como molhada"""
        if not getattr(P, 't_curva', None):
            c = C.COSTA; r, a = c.x * C.CF - c.y * C.SF + C.S0, c.x * C.SF + c.y * C.CF; k = c.l > 0; L = 40 + 500 * (np.arange(1000) + .5) / 1000; P.t_curva = imagem('curva', np.repeat(np.stack([np.interp(L, a[k], r[k]) * sobe(41, 50, L), 1 - (1 - np.interp(L, a[k], (c.tx * C.SF + c.ty * C.CF)[k])) * sobe(41, 50, L), 0 * L], -1)[None], 2, 0))
        x, y, z = m.sep(m.geo()); s, l = x * C.CF - y * C.SF + C.S0, x * C.SF + y * C.CF; d, k, _ = m.sep(m.img(P.t_curva, m.vec((l - 40.) / 500., .5), ext='EXTEND')); return (s - d) * k, l
    def grupo_molhado(P):
        g = P.g_mol = Grupo('molhado', (), (('esc', 'Float'), ('umi', 'Float'), ('lus', 'Float'))); s, l = P.sl(g); P.jan = [g.valor(1.) for _ in range(8)]; u = lambda k: (g.vec((s - P.jan[k]) / P.jan[k + 1], (l - P.jan[k + 2]) / P.jan[k + 3])); a, b = (g.no('TexImage', extension='EXTEND', interpolation='Linear') for _ in (0, 1)); g.poe(a.inputs[0], u(0)); g.poe(b.inputs[0], u(4)); P.no_perto, P.no_largo = a, b
        x, y, _ = g.sep(u(0)); d = g.f('MAXIMUM', g.f('ABSOLUTE', x - .5), g.f('ABSOLUTE', y - .5)); r = g.sep(g.cor(V(g, a.outputs[0]), V(g, b.outputs[0]), g.passo(.46, .495, d))); g.sai(esc=r[0], umi=r[1], lus=r[2])
    def molhado(P, m): k = m.usa(P.g_mol); return k['esc'], k['umi']
    def _umidade(P, t):
        for no, M, nome in ((P.no_perto, P.m_perto, 'perto'), (P.no_largo, P.m_largo, 'largo')):       # imagem nova a cada quadro, para a placa nunca reaproveitar a velha
            P.velhas.append(no.image); no.image = imagem(f'molhado_{nome}_{t:.3f}', M.faz(t))
        while len(P.velhas) > 6: v = P.velhas.pop(0); v and bpy.data.images.remove(v)      # a velha so sai tres quadros depois: apagada na hora, a nova nascia no endereco dela e o render continuava com o mapa antigo

    # ---------------- material livre
    def pecas(P):
        with bpy.data.libraries.load(baixa(INSUMOS)) as (de, para): para.objects = de.objects
        P.peca = {o.name.split('.')[0]: o for o in para.objects if o and o.type == 'MESH'}
        for o in P.peca.values(): o.name = 'praia_' + o.name.replace('praia_', '')                    # o bloco CHAO tem pecas com o mesmo nome e as procura pelo nome
        P.fala(len(P.peca), 'pecas')
    def foto(P, nome):
        """(imagem de cor, imagem de relevo ou None, cor media) da peca"""
        cor = rel = None
        for m in P.peca[nome].data.materials:
            if not m or not m.use_nodes: continue
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image:
                    alvos = {l.to_node.type + ':' + l.to_socket.name for l in m.node_tree.links if l.from_node == n}
                    if any('NORMAL_MAP' in a for a in alvos): rel = n.image
                    elif cor is None or any('Base Color' in a for a in alvos): cor = n.image
        w, h = cor.size; p = np.empty(w * h * 4, np.float32); cor.pixels.foreach_get(p); p = p.reshape(-1, 4)[::97]; p = p[p[:, :3].sum(1) > .02]; return cor, rel, p[:, :3].mean(0)
    def mat_pedra(P, nome, media=.07, sat=.40, tom=(1., .96, .93)):
        """basalto: cinza escuro com poeira clara em cima; embaixo da linha da onda fica molhado, mais escuro e com brilho quebrado, nunca espelho"""
        cor, rel, md = P.foto(nome); m = Mat('pedra_' + nome); c = m.img(cor, m.uv()); cinza = m.vm('DOT_PRODUCT', c, CINZA); k = media / float(md @ np.array(CINZA)); c = m.cor(m.vec(cinza, cinza, cinza), c, sat); c = m.vezes(c, tuple(k * a for a in tom)); s, l = P.sl(m); esc, umi = P.molhado(m); z = m.sep(m.geo())[2]
        g = m.ruido(m.geo(), 38., 5, .62); g2 = m.ruido(m.geo(), 6., 3); g3 = m.ruido(m.geo(), 210., 3, .6); alto = z - (s * O.RAMPA + C.NIVEL); molh = m.corta(esc * (1. - m.passo(.008, .050, alto + (g2 - .5) * .03)) + (1. - m.passo(-.10, .10, z - (C.NIVEL + O.RAMPA * 2.6) + (g2 - .5) * .12)) * .8); c = m.vezes(c, (.66 + .68 * g) * (1. - .42 * molh))
        po = m.passo(.45, .95, m.sep(m.geo('Normal'))[2]) * (1. - molh) * m.passo(.36, .62, g2); c = m.cor(c, (.17, .153, .135), po * .50); n = m.mapa_normal(m.img(rel, m.uv()), 1.) if rel else None; n = m.relevo(g3, .0007, .6, m.relevo(g, .0022, .7, n)); return m.sai(P.nevoa(m, m.solido(c, m.num(.88, .36, molh * m.passo(.30, .62, g3)), n, Specular_IOR_Level=m.num(.30, .55, molh))))
    def mat_coisa(P, nome, rug=.5, mistura=None, forca=.0, ganho=1., transluz=0.):
        cor, rel, md = P.foto(nome); m = Mat('coisa_' + nome); c = m.img(cor, m.uv()); c = m.cor(c, mistura, forca) if mistura else c; esc, umi = P.molhado(m); g = m.ruido(m.geo(), 260., 3); c = m.vezes(c, (.72 + .50 * g) * ganho * (1. - .25 * esc)); n = m.mapa_normal(m.img(rel, m.uv()), 1.) if rel else None; b = m.solido(c, m.num(rug, .26, esc), n); return m.sai(m.mistura(b, m.passa_luz(c, n), transluz) if transluz else b)
    def mat_alga(P):
        m = Mat('alga'); t = m.attr('tom'); esc, umi = P.molhado(m); g = m.ruido(m.geo(), 420., 3, .6); g2 = m.ruido(m.geo(), 30., 2); c = m.rampa(m.corta(t * .85 + (g2 - .5) * .5 + .04), [(0., (.030, .021, .013)), (.30, (.080, .043, .019)), (.62, (.150, .080, .032)), (1., (.27, .185, .095))]); c = m.vezes(c, (.70 + .60 * g) * (1. - .35 * esc)); n = m.relevo(g, .0004, .6); return m.sai(m.mistura(m.solido(c, m.num(.58, .26, esc), n, Specular_IOR_Level=.45), m.passa_luz(m.vezes(c, 1.5), n), .30))
    def miudeza(P, m, p, dist, esc, c):
        """o que se ve da areia entre 1 e 20 m: torrao, sombra de calombo, cascalho preto e caco claro. Na areia molhada, bem menos"""
        k = m.passo(1.2, 3., dist) * (1. - m.passo(14., 32., dist)) * (1. - .7 * esc); a, b = m.ruido(p, 55., 3, .62), m.ruido(p, 210., 2, .6); c = m.vezes(c, m.num(1., (.10 + 1.8 * a) * (.30 + 1.4 * b), k))
        if C.ONDE == 'toca': c = m.vezes(c, .62 + .76 * P.trilha)
        v = m.no('TexVoronoi'); m.poe(v.inputs['Vector'], p); v.inputs['Scale'].default_value = 48.; r, g, _ = m.sep(V(m, v.outputs['Color'])); d = V(m, v.outputs['Distance']); dentro = lambda raio: m.passo(raio, raio * .75, d) * k
        c = m.cor(c, (.030, .028, .031), m.f('GREATER_THAN', r, .84) * dentro(.10 + .22 * g)); return m.cor(c, (.36, .33, .29), m.f('LESS_THAN', r, .035) * dentro(.08 + .14 * g))
    def vento(P, m, p, dist, s, umi, nrm):
        """marca de vento na areia alta e seca, com o passo e a direcao das do bloco CHAO (chao._onda)"""
        x, y, _ = m.sep(p); a = math.radians(28); corta = x * math.sin(a) + y * math.cos(a); fase = corta / .074 + 1.6 * m.ruido(p, 3.8, 2) + .5 * m.ruido(p, 11., 2)
        onda = m.f('SINE', fase * (2 * math.pi)); alto = m.passo(6.2, 8.6, s) * (1. - umi) * m.passo(.36, .58, m.ruido(p, 1.6, 2)) * (1. - m.passo(9., 30., dist)) * (m.passo(7.5, 9.5, m.vm('LENGTH', p)) if C.ONDE == 'toca' else 1.)      # perto, a onda e da malha
        nrm = m.relevo(onda * alto, .0062, 1., nrm)
        if C.ONDE == 'toca': nrm = m.relevo(P.trilha, .0075, 1., nrm)
        return m.relevo(m.ruido(p, 55., 3, .62) * (1. - umi) * m.passo(1.2, 3., dist) * (1. - m.passo(10., 26., dist)), .006, .8, nrm)
    def mat_areia(P):
        """a areia pintada do bloco CHAO, igual; por cima: molhado que muda com a onda, mancha larga, cor media ao longe e o ar"""
        mat = areia.tinta_areia(); mat.name = 'praia_areia'; m = Mat.de(mat); nt = m.nt; no = lambda tipo: next(n for n in nt.nodes if n.type == tipo); esc, umi = P.molhado(m); dist = m.longe(); p = m.geo(); s, l = P.sl(m)
        for n in [n for n in nt.nodes if n.type == 'ATTRIBUTE' and n.attribute_name == 'umido']:
            for k in [k for o in n.outputs for k in o.links]: alvo = k.to_socket; nt.links.remove(k); nt.links.new(esc.s, alvo)
        d = no('BSDF_DIFFUSE'); cor = V(m, d.inputs['Color'].links[0].from_socket); nrm = V(m, d.inputs['Normal'].links[0].from_socket); x_, y_, _ = m.sep(p); P.trilha = m.sep(m.img(imagem('trilhas', P.trilhas(), False), m.vec(x_ / 14. + .5, (y_ - 8.) / 14. + .5), ext='EXTEND'))[0] if C.ONDE == 'toca' else None; nrm = P.vento(m, p, dist, s, umi, nrm); m.poe(d.inputs['Normal'], nrm); mx = no('MIX_SHADER'); fx = mx.inputs[0].links[0].from_socket; perto = 1. - m.passo(7., 20., dist); nt.links.new((V(m, fx) * perto).s, mx.inputs[0])
        cor = m.cor(m.vm('MULTIPLY', MEDIA, m.cor((1, 1, 1), (.46, .43, .40), esc)), m.vm('MULTIPLY', cor, m.cor((1, 1, 1), ENCHARCA, esc)), perto); grande = m.ruido(p, 1.1, 4, .55); medio = m.ruido(p, 9., 3, .55); faixa = m.passo(.50, .68, m.ruido(m.vec(s * 4.2, l * .7, 3.), 1., 4, .6)); fora = m.passo(4.6, 7.2, m.vm('LENGTH', p) + 1.6 * (grande - .5)) if C.ONDE == 'toca' else 1.; cor = P.miudeza(m, p, dist, esc, cor); k = (.74 + .52 * grande) * (.86 + .28 * medio) * (1. - .30 * faixa * (1. - umi)); cor = m.vm('MULTIPLY', m.vezes(cor, m.num(1., k, fora)), P.PRETA); m.poe(d.inputs['Color'], cor); saida = V(m, mx.outputs[0])
        brilho = m.fresnel(nrm) * esc * .55; saida = m.mistura(saida, m.brilho((1, 1, 1), .30, nrm), brilho); lus = m.usa(P.g_mol)['lus']; saida = m.mistura(saida, m.brilho((1, 1, 1), m.num(.24, .07, lus)), m.fresnel(None) * m.passo(.05, .8, lus)); return m.sai(P.nevoa(m, saida))

    # ---------------- pedras enterradas de verdade
    def pedras(P):
        M = {}
        for nome, s, l, gz, gx, gy, e, h, tom in C.ROCHAS:
            if C.ONDE == 'toca' and math.hypot(s - C.S0, l) < 6.8: continue
            k = (nome, tom); M[k] = M.get(k) or P.mat_pedra(nome, tom); me = P.peca[nome].data.copy(); me.materials.clear(); me.materials.append(M[k]); v = co(me) * e; v -= (v.min(0) + v.max(0)) / 2; R = np.array(Matrix.Rotation(math.radians(gz), 3, 'Z') @ Matrix.Rotation(math.radians(gx), 3, 'X') @ Matrix.Rotation(math.radians(gy), 3, 'Y')); v = v @ R.T; x, y = C.lugar(s, l); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.update()
            o = P.poe(bpy.data.objects.new(f'pedra_{nome}', me)); o.location = (x, y, C.NIVEL + max(float(C.perfil(np.array(s))), 0.) + h - float(v[:, 2].max()))
        P.fala(len(C.ROCHAS), 'pedras')

    # ---------------- longe: Teide real e mar aberto
    def longe(P):
        d = np.load(os.path.join(AQUI, 'dados/teide_v3.npz')); k = 1 if P.detalhe > .7 else 2; z = np.cumsum(d['dz'].astype(np.int32), 0)[:, ::k] / 10.; r, az = d['r'][:, None], np.radians(d['az'][::k])[None]; perto = np.arange(40., 200., 10.)[:, None]; r = np.vstack([perto, r]); z = np.vstack([np.repeat(z[:1], len(perto), 0), z]); queda = r * r / 2 / (6371000 / .87); zz = np.where(z < .6, -6., z); xx, yy = r * np.sin(az), r * np.cos(az); s, l = C.COSTA.beira(xx, yy); w = np.maximum(sobe(170, 330, s), sobe(230, 340, l)) * sobe(200, 320, r); w = np.where(l > 690, 1., w)      # perto, a serra passa por baixo da praia: a borda dela flutuava a 200 m e o vao preto aparecia no horizonte
        zz = (1 - w) * (C.perfil(np.clip(s, -40, 190)) - .6 - 1.5 * sobe(230, 320, l)) + w * zz + C.NIVEL - queda; inc = np.hypot(np.gradient(z, axis=0) / np.gradient(r, axis=0), np.gradient(z, axis=1) / (r * np.gradient(az, axis=1)))
        me = malha_grade('teide', *z.shape); poe_co(me, xx, yy, zz); atributo(me, 'zi', np.stack([z, np.clip(inc, 0, 3), np.zeros_like(z)], -1).reshape(-1, 3)); me.update(); m = Mat('teide'); h, i, _ = m.sep(m.attr('zi', 'Vector')); n = m.ruido(m.geo(), .0016, 6, .62); n2 = m.ruido(m.geo(), .012, 5, .65); n3 = m.ruido(m.geo(), .085, 4, .6); hh = h + (n - .5) * 700.
        c = m.cor((.150, .118, .090), (.105, .098, .066), m.passo(250., 900., hh)); c = m.cor(c, (.036, .050, .030), m.passo(950., 1250., hh) * (1. - m.passo(1950., 2250., hh))); c = m.cor(c, (.140, .108, .088), m.passo(1950., 2300., hh)); c = m.cor(c, (.085, .075, .068), m.passo(.55, 1.0, i) * .6); mato = m.passo(.50, .62, n3) * (1. - m.passo(500., 900., h)); c = m.cor(c, (.046, .050, .028), mato * .65); c = m.vezes(c, .58 + .84 * n2); me.materials.append(m.sai(P.nevoa(m, m.difuso(c, None, .4), 19300.))); P.poe(bpy.data.objects.new('teide', me))
        r = np.geomspace(25, 11000, 150); a = np.radians(np.linspace(*P.MAR_AZ)); P.mr, P.ma = r[:, None].astype(np.float32), a[None].astype(np.float32); P.mx, P.my = P.mr * np.sin(P.ma), P.mr * np.cos(P.ma); s, l = C.COSTA.beira(P.mx, P.my); P.ms = np.where(l > 690, 30., s).astype(np.float32); g = np.random.default_rng(12); P.ondas = [(math.radians(a), 2 * math.pi / c, h, f) for a, c, h, f in zip(g.normal(62, 24, 26), np.geomspace(2.2, 34, 26) * (.9 + .2 * g.random(26)), .014 * np.geomspace(2.2, 34, 26) ** .72, g.random(26) * 6.28)]; P.m_mar = malha_grade('mar_longe', *P.mx.shape)
        m = Mat('mar_longe'); tt = m.valor(); P.relogios.append(tt); x, y, z = m.sep(m.geo()); dist = m.longe(); n = m.relevo(m.ruido(m.vec(x * .9 + tt * .5, y * .9, tt * .35), 1.1, 5, .6), .16, m.reta(20., 900., dist, .9, .25)); F = m.fresnel(n); b = m.mistura(m.difuso((.010, .052, .066), n), m.brilho((1, 1, 1), m.reta(20., 2000., dist, .10, .26), n), F); P.m_mar.materials.append(m.sai(P.nevoa(m, b))); P.poe(bpy.data.objects.new('mar_longe', P.m_mar)); P.fala('longe')
        # por baixo de tudo: entre o fim do mar e o comeco da serra nao pode aparecer o nada (era a faixa preta no horizonte). Brilho proprio, igual ao da terra ao sol: aqui embaixo o mar faria sombra
        r = np.array([30., 12000.])[:, None]; a = np.radians(np.linspace(-180, 180, 73))[None]; f = malha_grade('fundo', 2, 73); poe_co(f, r * np.sin(a), r * np.cos(a), 0 * r * a + C.NIVEL - 1.75 - r ** 2 / 2 / (6371000 / .87)); f.update(); m = Mat('fundo'); f.materials.append(m.sai(P.nevoa(m, m.emite((.150, .122, .095), 1.3)))); P.poe(bpy.data.objects.new('fundo', f))
    def ondulacao(P, x, y, t):
        """mar aberto: soma de ondas com a velocidade certa de cada comprimento"""
        z = np.zeros(np.shape(x), np.float32)
        for a, k, h, f in P.ondas: z += (h * np.cos(k * (x * math.sin(a) + y * math.cos(a)) - math.sqrt(9.81 * k * math.tanh(k * 6.)) * t + f)).astype(np.float32)
        return z

    # ---------------- material da agua: lamina, mar e espuma numa conta so
    def mat_agua_(P):
        m = Mat('agua'); lim, ca, cb = m.sep(m.attr('e1', 'Vector')); w, Dm, um = m.sep(m.attr('e2', 'Vector')); sel, prof, crista = m.sep(m.attr('e3', 'Vector')); l, tex, rip = m.sep(m.attr('e4', 'Vector')); t = m.valor(); P.relogios.append(t); p = m.geo(); dist = m.longe(); L = LADO_RENDA
        renda = lambda u, k: m.sep(m.img(P.t_renda, m.vec(u / L + k * .61, l / L + k * .37)))[0]; mordida = m.ruido(p, 55., 3, .6) - .5; xs = m.num(renda(ca, 3), renda(cb, 4), w); xm = renda(um, 7); miudo = (m.num(m.ruido(m.vec(ca, l, 0.), 420., 2, .6), m.ruido(m.vec(cb, l, 1.), 420., 2, .6), w) - .5) * .16; Ms = m.passo(lim - .03, lim + .07, xs + miudo); P.rala = m.valor(0.); densa = m.passo(.45, .80, 1. - lim); fina = lambda u, k: m.sep(m.img(P.t_renda, m.vec(u * 2.7 / L + k * .61, l * 2.7 / L + k * .37)))[0]; furo = .50 * (1. - densa); Mr = Ms * m.passo(furo - .07, furo + .07, m.num(fina(ca, 5), fina(cb, 6), w))
        veia = lambda u, k: 1. - m.passo(.012, .040, m.f('ABSOLUTE', m.ruido(m.vec(u * .55, l, k), 7.5, 4, .55) - .5)); fiapo = m.num(veia(ca, 0.), veia(cb, 1.), w) * m.passo(lim - .34, lim - .06, xs) * (1. - Mr); pinta = m.num(m.ruido(m.vec(ca, l, 2.), 190., 3, .6), m.ruido(m.vec(cb, l, 3.), 190., 3, .6), w); Ms = m.num(Ms, Mr, P.rala); Mm = m.passo(1. - Dm - .02, 1.05 - Dm, xm); qual = m.passo(-.15, .15, sel * .25 + mordida * 1.4); M = m.num(Mm, Ms * tex, qual)
        ond = lambda a, b: m.sep(m.img(P.t_ond, m.vec(a / 2.4, b / 2.4), interp='Cubic'))[0]; hs = m.num(ond(ca - t * .05, l), ond(cb - t * .05, l + .7), w) + m.num(ond(ca * .6 + t * .13, l * .8 + t * .10 + .3), ond(cb * .6 + t * .13, l * .8 + t * .10 + .9), w) * .8; hm = ond(um * .8 - t * .22, l * .8) + ond(um * .55 + t * .12, l * .6 - t * .15 + .4) * 1.5; h = m.num(hm * 1.6, hs, qual); n = m.relevo(h * rip, .0125, m.reta(1., 26., dist, 1., .45)); P.pel = m.valor(0.); F = m.fresnel(n); F = m.corta(F * (1. + 1.6 * P.pel) + .050 * P.pel * m.passo(.0006, .0035, prof)); rug = m.reta(.5, 30., dist, .025, .17)
        T = m.vec(*[m.f('EXPONENT', prof * -k) for k in (9., 3.6, 4.2)]); op = 1. - m.f('EXPONENT', prof * -4.2); fundo_ = m.cor((.055, .078, .066), (.012, .062, .070), m.passo(.08, .9, prof)); corpo = m.mistura(m.difuso(fundo_, n), m.passa_luz((.10, .34, .27), n), .25 + .55 * m.corta(crista)); ag = m.mistura(m.mistura(m.transp(T), corpo, op), m.brilho((1, 1, 1), rug, n), F); ag = m.mistura(m.transp((1, 1, 1)), ag, m.passo(0., .0011, prof - .0005 * m.ruido(p, 130., 3, .6) * (1. - m.passo(.0011, .0030, prof))))      # agua mais fina que o grao some aos poucos, sem borda
        gordo = m.corta((m.num(xm, xs, qual) - m.num(1. - Dm, lim, qual)) * 2.2); ne = m.relevo(gordo * 1.1 + m.ruido(p, 240., 2) * .5 + m.ruido(p, 42., 3) * 1.0, .010, .8); grosso = .55 + .45 * m.passo(.02, .35, gordo); ralo = (.16 + .46 * m.passo(.0, .55, gordo)) * (.55 + .9 * m.passo(.35, .68, pinta)); grosso = m.num(grosso, m.num(ralo, grosso, densa), P.rala * qual); esp = m.mistura(m.mistura(m.difuso((.82, .84, .84), ne), m.passa_luz((.78, .82, .82), ne), .30), m.brilho((1, 1, 1), .25, ne), .05); P.mat_agua = m.sai(P.nevoa(m, m.mistura(ag, esp, m.corta(M * .97 * grosso + fiapo * tex * qual * P.rala * .42))))      # borda da espuma e veu fino: deixa passar a areia
        mb = Mat('bolha'); i = mb.no('PointInfo'); pc, pr = V(mb, i.outputs['Position']), V(mb, i.outputs['Radius']); alto = mb.sep(mb.vm('SUBTRACT', mb.geo(), pc))[2] / pr; F = mb.fresnel(None, .035, 4.2); torta = mb.relevo(mb.ruido(mb.geo(), 260., 2), .0006, .35); vid = mb.mistura(mb.transp((.985, .99, .99)), mb.brilho((1, 1, 1), .035, torta), F); P.esc_bolha = mb.valor(1.); P.so_orla = mb.valor(0.); P.rala_b = mb.valor(0.); falta = P.rala_b * (1. - mb.attr('denso')); sorte = V(mb, i.outputs['Random']); acaso_ = lambda k: mb.f('FRACT', sorte * k) - .5; lado = mb.vm('NORMALIZE', mb.vm('ADD', mb.geo('Normal'), mb.vec(acaso_(61.7) * 1.9, acaso_(149.3) * 1.9, acaso_(283.1) * 1.1))); miuda = (1. - mb.passo(.00060, .0019, pr / P.esc_bolha)) * (1. - P.so_orla) * (1. - .86 * falta); orla = (1. - mb.passo(.12, .62, mb.f('ABSOLUTE', mb.vm('DOT_PRODUCT', mb.geo('Normal'), mb.geo('Incoming'))))) * P.so_orla * (1. - mb.passo(.0008, .0016, pr)); grande = mb.passo(.0008, .0012, pr); aro = mb.num(1. - mb.passo(.03, .24, alto), 1. - mb.passo(.00015, .00060, alto * pr), grande); br = mb.corta(miuda * .55 + aro * mb.num(.60, .32, miuda) * mb.num(1., .55, P.so_orla) + orla * .62 + falta * (.50 + .55 * acaso_(421.9)) * (1. - mb.passo(.10, .55, mb.f('ABSOLUTE', mb.vm('DOT_PRODUCT', lado, mb.geo('Incoming'))))) * (1. - mb.passo(.0016, .0034, pr)) + P.so_orla * (1. - mb.passo(.00016, .00042, pr)) * .30); leite = mb.mistura(mb.difuso((.86, .88, .88)), mb.passa_luz((.84, .87, .88)), .42); s = mb.mistura(vid, leite, br * (1. - F)); P.mat_bolha = mb.sai(mb.mistura(mb.transp(), s, mb.f('GREATER_THAN', alto, -.02))); P.g_bolhas = grupo_pontos(P.mat_bolha)

    # ---------------- o plano: tudo o que precisa de malha fina perto da lente
    def foca(P, quadros, s, l, fino=.0022, cresce=.0075, janela=None, com_graos=(1, 2), px=areia.GRAO_PX, ladrilho=.05, longe=1.7, bolhas=None, menor_bolha=.00076, atras=3., mar_de=.5, marcas=None, escala_bolha=1., pelicula=0., volume=None, rala=0., voo=None):
        """quadros: amostra dos quadros do plano inteiro; (s, l): onde a malha e mais fina; bolhas = (q maximo, l de, l ate) ou None; voo = (l de, l ate, s de, s ate, passo) quando a camera atravessa a praia: malha igual no trecho todo"""
        toca = C.ONDE == 'toca' and com_graos is None; atras = max(atras, 15.) if toca else atras      # visto do alto: a malha comecava a 3 m e deixava uma fresta preta
        P.esc_bolha.s.default_value = escala_bolha; P.so_orla.s.default_value = 1. if volume else 0.; P.rala.s.default_value = P.rala_b.s.default_value = P.tem_rala = rala; P.pel.s.default_value = P.molha_grao = pelicula; t0 = time.time(); P.ceu(); dobra, chao._dobra = chao._dobra, None; chao.usa('praia')
        for o in P.doplano: d = o.data; bpy.data.objects.remove(o); d.users == 0 and bpy.data.meshes.remove(d)
        P.doplano = []; P.bolhas = {}; P.volume = volume; P.marcas = marcas; P.sc, P.lc = s, l; d = P.detalhe; P.vista = areia.Olho(P.cena, list(quadros)); P.olho = P.vista.pos; fps = P.cena.render.fps; P.horas = [q / fps for q in quadros]; j = janela or (s - 2.2, 3.4, l - .8, 3.4); n = int(1100 * d ** .5); P.m_perto, P.m_largo = Mapa(j, (n, n)), Mapa((-.5, 8., l - atras - 1., 44.), (640, 1100)); [setattr(v.s, 'default_value', a) for v, a in zip(P.jan, P.m_perto.j + P.m_largo.j)]
        novo = lambda nome, me: P.doplano.append(P.poe(bpy.data.objects.new(nome, me))) or P.doplano[-1]
        ll, ss = (grade(4.25, .010, .03, l - atras, 700., 5.25), grade(10.75, .010, .03, -2.2, 190., 6.25)) if toca else (grade(l, fino / d, cresce / d ** .5, l - atras, 700.), grade(s, fino * 1.1 / d, cresce * 1.3 / d ** .5, -2.2, 190.))
        if voo: l, l1, s0, s1, pv = voo; pv /= d; ll, ss = grade((l + l1) / 2, pv, .02, l - atras, 700., (l1 - l) / 2), grade((s0 + s1) / 2, pv, .025, -2.2, 190., (s1 - s0) / 2); P.m_perto = Mapa((-.3, 6.5, l - 1., l1 - l + 12.), (700, 1700)); [setattr(v.s, 'default_value', a) for v, a in zip(P.jan, P.m_perto.j)]      # no alto: casa de 10 mm onde encosta na malha do bloco CHAO, e dali para longe 3% por casa, como a dele
        S, Lg = np.meshgrid(ss, ll); x, y = C.COSTA.lugar(S, Lg); z = C.altura_sl(S, Lg) - sobe(230, 320, Lg) * 1.5; z = z if C.ONDE != 'toca' else z - .04 * (1 - sobe(0., .5, C.some(x, y))); perto = np.hypot(x - P.olho[0], y - P.olho[1]) < 4.; z[perto] += graos.pele(x[perto], y[perto]) * (1 - graos.suave(np.hypot(x - P.olho[0], y - P.olho[1])[perto], 1.5, 4.)); cl = np.zeros_like(z); m14 = np.hypot(x, y) < 14; cl[m14] = graos.claro(x[m14], y[m14])
        me = malha_grade('areia', len(ll), len(ss)); poe_co(me, x, y, z - .00012); atributo(me, 'claro', cl.ravel()); ve = P.vista.ve(x, y, z, .05); atributo(me, 'perto', (graos.suave(graos.CAMADAS['grosso'][1] / ve[1], *areia.GRAO_PX) * ve[0]).astype(np.float32).ravel() if com_graos else np.zeros(x.size, np.float32)); me.update(); P.m_areia = getattr(P, 'm_areia', None) or P.mat_areia(); me.materials.append(P.m_areia); P.chao_ = novo('areia_praia', me); P.fala('areia', S.shape); p_ = [(m[0], m[1], m[2], m[3], m[4], m[5], m[6]) for m in marcas or ()]; P.g_pisa = None; C.ONDE == 'agua' and chao.pisadas([])
        if marcas: i = np.flatnonzero(vivo.perto_de_pisada(np.stack([x.ravel(), y.ravel()], 1), p_, .036)); P.pe = (i, x.ravel()[i], y.ravel()[i], z.ravel()[i] - .00012); P.sulcos = P.faz_sulcos(marcas); P.me_poca = bpy.data.meshes.new('pocas'); novo('pocas', P.me_poca); P.me_poca.materials.append(P.mat_poca())
        if com_graos:
            chao.usa('praia'); chao.CHAOS['praia'] = Placa(*(float(v) for v in P.vista.alvo[:2]))
            g = areia.graos_da_foto(P.vista, 0., px, ladrilho, longe); gs, gl = C.COSTA.beira(g['pos'][:, 0], g['pos'][:, 1]); U = []
            for t in np.linspace(min(P.horas), max(P.horas), 9): P.m_perto.faz(t); U.append(P.m_perto.le(gs, gl))
            U = np.array(U); muda = np.ptp(U, 0) > .07; g['umido'] = U.mean(0); P.col = P.encharca(areia.colecao_graos(*com_graos)); ar = areia.arvore_instancias(P.col); parte = lambda k: {a: v[k] for a, v in g.items()}
            if marcas: pe = vivo.perto_de_pisada(g['pos'], p_, .036); P.g_pisa = parte(pe); P.sl_pisa = (gs[pe], gl[pe]); g, gs, gl, muda = parte(~pe), gs[~pe], gl[~pe], muda[~pe]; P.viva = areia.arvore_instancias(P.col, True); P.fala('graos que a pata empurra', int(pe.sum()))
            P.doplano.append(areia.planta('praia_graos_parados', parte(~muda), ar)); P.g_sl = (gs[muda], gl[muda]); P.o_graos = areia.planta('praia_graos_da_onda', parte(muda), ar) if muda.any() else None; P.o_graos and P.doplano.append(P.o_graos); P.fala('graos', len(muda), 'dos quais a onda molha', int(muda.sum()))
        else: P.o_graos = None
        la = grade((l + l1) / 2, .045 / d, .016, l - atras, 690., (l1 - l) / 2) if voo else grade(l, max(fino, .0030) / d, .016, l - atras, 690.); P.la = la[:, None]; P.nA, P.nB, P.nC = int(230 * d ** .5), int(120 * d ** .5), int(70 * d ** .5); u = np.linspace(0, 1, P.nA); P.wA = (1 - (1 - u) ** 2.1)[None].astype(np.float32); u = np.linspace(0, 1, P.nB); P.wB = (.5 - .5 * np.cos(np.pi * u))[None].astype(np.float32); P.wC = np.linspace(0, 1, P.nC)[None].astype(np.float32); P.me_lam = malha_grade('lamina', len(la), P.nA + P.nB + P.nC + 1); P.me_lam.materials.append(P.mat_agua); novo('lamina', P.me_lam)
        P.lm = la[la > l + mar_de][:, None]; k = np.arange(0, 400); a = np.cumsum(np.r_[0, np.clip((.030 + .0012 * k) / d ** .7, 0, .22)]); P.sm = (O.BICO - a[a < 46])[::-1][None].astype(np.float32); P.sm[0, 0] = -47.; P.me_mar = malha_grade('mar', len(P.lm), P.sm.size); P.me_mar.materials.append(P.mat_agua); novo('mar', P.me_mar); P.fala('lamina', len(la), P.nA + P.nB + P.nC + 1, 'mar', len(P.lm), P.sm.size); P.lay = None
        if bolhas:
            P.me_bol = bpy.data.meshes.new('bolhas'); novo('bolhas', P.me_bol).modifiers.new('pontos', 'NODES').node_group = P.g_bolhas; Q, l0, l1 = bolhas; B = np.load(os.path.join(AQUI, 'dados/bolhas_v1.npz')); lb = float(B['lado']) * escala_bolha; xy = B['xy'] / 65535. * lb; r = B['r'] * 1e-6 * escala_bolha; P.empilha = .0009 * escala_bolha ** 2; q, lg, a = [], [], []
            for i in range(int(Q / lb) + 1):
                for k in range(int((l1 - l0) / lb) + 2): q.append(xy[:, 0] + i * lb); lg.append(xy[:, 1] + (k + math.floor(l0 / lb)) * lb); a.append(r)
            q, lg, a = map(np.concatenate, (q, lg, a)); dl = np.maximum(lg - C.COSTA.beira(*P.olho[:2])[1], .15); g = np.random.default_rng(9); ok = (q < Q) & (lg > l0) & (lg < l1) & (a > menor_bolha * dl * (.75 + .5 * g.random(len(a)))) & (g.random(len(a)) > sobe(l1 - .8, l1, lg)); P.lay = (q[ok].astype(np.float32), lg[ok].astype(np.float32), a[ok].astype(np.float32)); P.fala('bolhas por onda', int(ok.sum()))
        chao._dobra = dobra; C.ONDE == 'toca' and chao.usa('A')                                     # devolve o chao do outro bloco como estava
        P.fala('plano montado em', round(time.time() - t0, 1), 's')

    def _agua(P, t):
        l = P.la; W = O.na_rampa(l, t); n = W[-1]; a = W[-2] if len(W) > 1 else None; F = np.maximum(n.frente, O.BICO); Ea = np.maximum(a.frente, O.BICO) if a else F; E_ = np.maximum(F, Ea); topo = np.full(l.shape, O.BICO, np.float32)
        for o in W: topo = np.maximum(topo, np.where(o.tp > o.tu, o.R, np.where(o.tp > 0, o.frente, O.BICO)))
        Lim = np.maximum(E_, topo); s = np.concatenate([O.BICO + (F - O.BICO) * P.wA, F + 3e-4 + (E_ - F) * P.wB, E_ + 5e-4 + (Lim - E_) * P.wC, Lim + .012], 1).astype(np.float32); A_ = P.nA; fi = O.filme(s, W); h = fi.copy(); lim = np.full(s.shape, 2., np.float32); ca, cb, w, v = (np.zeros(s.shape, np.float32) for _ in range(4)); some_ = np.ones(s.shape, np.float32)      # a beirada no ponto mais alto apaga em 6 cm em vez de acabar num risco
        def trecho(o, x):
            sx = s[:, x]; seco = o.tp > o.tu; hh = o.lamina(sx); hh = np.where(seco, np.maximum(hh, o.filme0(sx)), hh); rasgo = .030 * (1.2 + O.lad('calombo')(sx * 1.6, l * 1.6) + .8 * O.lad('calombo')(sx * 6., l * 6. + 2.)); some_[:, x] = 1 - (1 - sobe(.0, .10, o.R - sx - rasgo)) * sobe(o.tu - .75, o.tu - .15, o.tp);      # na volta a lamina acaba na mesma altura em que o filme comeca: o degrau era a linha clara
            D, q, preso = o.espuma(sx); c1, c2, ww = o.fases(sx, q); c1 = np.where(preso, sx, c1); c2 = np.where(preso, sx, c2); ww = np.where(preso, 0, ww); dentro = sx <= o.frente; h[:, x] = np.where(dentro, hh, h[:, x]); lim[:, x] = np.where(D > .004, O.limiar(D, ww), 2.); ca[:, x], cb[:, x], w[:, x] = c1, c2, ww; v[:, x] = np.where(dentro, o.velocidade(sx), 0)
        trecho(n, slice(0, A_)); volta = a is None or t > O.ONDAS[n.i][0] + 2.6; trecho(n if volta else a, slice(A_, None)); bed = O.fundo(s); rel = P.rel(s, l, h); alto = np.where(lim < 1.9, np.maximum(h, .0009), h); sup = bed + alto + rel; m = s < .9;      # a espuma largada fica em cima do grao mesmo quando a agua dela ja afundou
        eta = np.full(s.shape, -9., np.float32); Dm, um, cr = (np.zeros(s.shape, np.float32) for _ in range(3)); L1 = np.broadcast_to(l, s.shape); um[:] = s
        if m.any(): e, d, u, q, ve = O.mar(s[m], L1[m], t); eta[m] = e + O.onda_miuda(s[m], L1[m], t) * sobe(.2, -.8, s[m]); Dm[m], um[m] = d, u; cr[m] = sobe(.06, .24, e); v[m] = np.where(eta[m] > sup[m], ve, v[m])
        z = (sup + eta + np.sqrt(np.square(sup - eta) + .004 ** 2)) / 2; z = np.where(eta < -5, sup, z); z[:, -1] = bed[:, -1] - .006; x, y = C.COSTA.lugar(s, l); tx, ty = C.COSTA.em(l)[2:]; tex = np.ones(s.shape, np.float32) if P.lay is None else sobe(.75, 1.9, np.hypot(x - P.olho[0], y - P.olho[1])); riz = np.where(eta > sup, 1., np.clip(h / .007, .04, 1.)); me = P.me_lam; poe_co(me, x, y, z + C.NIVEL)
        for k, c in (('e1', (lim, ca, cb)), ('e2', (w, Dm, um)), ('e3', (np.clip((sup - eta) / .010, -5, 5), np.maximum(z - bed - rel - np.maximum(alto - h, 0), 0) * some_, cr)), ('e4', (L1, np.clip(tex, 0, 1), riz)), ('velocity', (v * ty, -v * tx, np.zeros_like(v)))): atributo(me, k, np.stack(c, -1).reshape(-1, 3))
        me.update()
        s, l = P.sm, P.lm; e, D, u, q, ve = O.mar(s, l, t); x, y = C.COSTA.lugar(s, l); pf = sobe(-14., -44., s); z = e * (1 - .55 * pf) + O.onda_miuda(s, l, t) * (1 - .6 * pf) + P.ondulacao(x, y, t) * pf; z[:, 0] -= .9; prof = z - O.fundo(s); tx, ty = C.COSTA.em(l)[2:]; L1 = np.broadcast_to(l, e.shape); u1 = np.ones_like(e); me = P.me_mar; poe_co(me, x, y, z + C.NIVEL)
        for k, c in (('e1', (u1 * 2, u, u)), ('e2', (u1 * 0, D, u)), ('e3', (u1 * -5, prof, sobe(.06, .24, e))), ('e4', (L1, u1, u1)), ('velocity', (ve * ty, -ve * tx, u1 * 0))): atributo(me, k, np.stack(c, -1).reshape(-1, 3))
        me.update(); z = P.ondulacao(P.mx, P.my, t) * sobe(25, 60, P.mr) - P.mr ** 2 / 2 / (6371000 / .87); poe_co(P.m_mar, P.mx, P.my, np.where(P.ms > -43.5, -1.6, z) + C.NIVEL); P.m_mar.update()
    def rel(P, s, l, h):
        """o filme fino deita no relevo da areia (molha por igual e some por igual, sem virar poca de borda dura); a agua funda passa reta por cima"""
        s, l = np.broadcast_arrays(s, l); z = np.zeros(s.shape, np.float32); m = (s > .3) & (s < 7) & (l < 30) & (h < .010); z[m] = C.relevo(s[m], l[m]) * (1 - sobe(.0025, .010, h[m])); return z
    def _bolhas(P, t):
        X = []
        for i in [i for i, (T, R, k) in enumerate(O.ONDAS) if T + .05 < t < T + 13]:
            if i not in P.bolhas: g = O.beirada_grossa(i, *P.volume) if P.volume else None; P.bolhas[i] = O.Bolhas(i, *P.lay, P.renda, LADO_RENDA, g, bool(P.tem_rala)); g and P.fala('beirada grossa: onda', i, 'grandes', int((g['r'] > .00095).sum()), 'miudas', int((g['r'] <= .00095).sum()))
            b = P.bolhas[i]; j, s, enc = b.agora(t, [k for k in range(len(O.ONDAS)) if k > i and O.ONDAS[k][0] - .5 < t])
            if not len(j): continue
            l = b.l[j]; o = O.Onda(i, l, t); h = np.where(enc, np.maximum(O.filme(s, [o]), .0004), np.maximum(o.lamina(s), .0008)); te = np.minimum(o.tp, b.ts[j]); r = b.r[j] * (.60 + .40 * sobe(.6, 2.1, te)); x, y = C.COSTA.lugar(s, l); v = np.where(enc, 0, o.velocidade(s)); X.append(np.stack([x, y, C.NIVEL + O.fundo(s) + h + P.rel(s, l, h) + r * np.where(r > .0016, -.06, .15) + np.where((r < .0016) & ~b.cheia[j], b.u[j] * P.empilha, 0) + b.alto[j] * np.exp(-np.maximum(o.tp - b.ts[j], 0) / 1.1), r, v, b.denso[j]], -1))
        X = np.concatenate(X) if X else np.zeros((1, 6)); d = np.hypot(X[:, 0] - P.olho[0], X[:, 1] - P.olho[1]); X = X[(d > .07) & (X[:, 3] > .00035 * d)] if len(X) > 1 else X; me = P.me_bol; me.clear_geometry(); me.vertices.add(len(X)); me.vertices.foreach_set('co', X[:, :3].astype(np.float32).ravel()); atributo(me, 'raio', X[:, 3]); atributo(me, 'denso', X[:, 5]); atributo(me, 'velocity', np.stack([X[:, 4] * C.CF, -X[:, 4] * C.SF, X[:, 4] * 0], -1)); me.update(); P.n_bolhas = len(X)

    def encharca(P, col):
        """os graos do CHAO, mais escuros onde a onda molhou"""
        for mat in {m for o in col.objects for m in o.data.materials}:
            m = Mat.de(mat); b = next(n for n in m.nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']
            if P.molha_grao:                                                        # visto de cima, a agua rasa que passou so se le pelo grao: mais escuro e lustroso, voltando ao umido em uns 3 s
                lus = m.usa(P.g_mol)['lus'] * P.molha_grao; e = b.node.inputs; e['Coat Roughness'].default_value = .10; e['Coat IOR'].default_value = 1.33; m.poe(e['Coat Weight'], lus * .8); cor = V(m, b.links[0].from_socket) if b.links else m.cor(tuple(b.default_value)[:3], (1, 1, 1), 0.); m.poe(b, m.vezes(cor, 1. - .36 * lus))
            if b.links: m.poe(b, m.vm('MULTIPLY', V(m, b.links[0].from_socket), m.cor((1, 1, 1), ENCHARCA, V(m, m.no('Attribute', attribute_type='INSTANCER', attribute_name='umido').outputs['Fac']))))
        return col
    def mat_poca(P): m = Mat('poca'); n = m.relevo(m.ruido(m.geo(), 160., 2), .0006, .35); return m.sai(m.mistura(m.transp((.42, .45, .47)), m.brilho((1, 1, 1), .02, n), m.corta(m.fresnel(n) * 1.3 + .030)))      # o ceu na agua um pouco mais forte que o real, para a poca se ler num instante
    def dentro(P, ps, t):
        """1 nos graos do fundo e da parede das pegadas: a areia de baixo esta sempre mais molhada que a de cima"""
        x, y = P.g_pisa['pos'][:, 0], P.g_pisa['pos'][:, 1]; d = np.zeros(len(x), np.float32)
        for p in ps:
            if p[2] < t: r = p[4] / math.tan(chao.REPOUSO) + .0012; d = np.maximum(d, 1 - sobe(.75 * r, 1.25 * r, np.hypot(x - p[0], y - p[1])))
        return d
    def faz_sulcos(P, marcas):
        """a barriga da pata de verdade, medida nos vertices do corpo que esta na cena"""
        d = getattr(P, 'andar', None); V = {o.name: co(o.data) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('pata_') and o.name.endswith(('_dactilo', '_propodo'))}; P.fala('sulcos: pecas', len(V), 'vertices do dactilo', [len(v) for k, v in V.items() if k.endswith('dactilo')][:2])
        return sulco.Sulcos(marcas, d, V, C.altura) if d is not None and V else None
    def _marcas(P, t):
        """pegadas na areia: nascem no toque, enchem de agua por baixo onde a areia esta encharcada e a onda que passa por cima as alisa"""
        gasta = lambda m: m[4] * (.07 + .93 * math.exp(-max(t - m[7], 0) / .45)); ps = [(m[0], m[1], m[2], m[3], gasta(m), m[5], m[6]) for m in P.marcas]; antes = chao.afunda, chao.REPOUSO; chao.afunda = lambda f: float(f); chao.REPOUSO = math.radians(58)      # areia umida fica em pe: buraco fundo e estreito
        pisado = chao._pisado; resta = lambda m: float(np.clip((gasta(m) / m[4] - .07) / .93, 0, 1))
        def com_sulco(x, y, h):
            f = pisado(x, y, h); f = np.where(f > 0, .6 * f, f)                                          # borda levantada mais baixa que a do CHAO, e nunca por cima da pata
            if not P.sulcos: return f
            base = C.altura(x, y); return P.sulcos.corta(x, y, h, base + f, resta) - base
        chao._pisado = com_sulco; chao.pisadas(ps); i, x, y, z0 = P.pe; me = P.chao_.data; f = chao._pisado(x, y, t); P.fala('marcas: fundo %.1f mm, beira %.1f mm, %d pontos' % (f.min() * 1e3, f.max() * 1e3, len(i))); c = co(me); c[i, 2] = z0 + f; me.vertices.foreach_set('co', c.ravel()); me.update()
        if P.g_pisa:
            P.g_pisa['umido'] = np.maximum(P.m_perto.le(*P.sl_pisa), P.dentro(ps, t)); G = [vivo.pisa(P.g_pisa, ps, t)];  nova = bpy.data.objects.get('praia_graos_vivos') is None; o = areia.planta('praia_graos_vivos', graos.junta([{k: v[k] for k, _ in areia.ATRIBUTOS} | {'pos': v['pos']} for v in G]), P.viva); nova and P.doplano.append(o); P.viva.nodes['T'].outputs[0].default_value = P.cena.frame_current_final / P.cena.render.fps
        V, F = [], []; a = np.arange(28) / 28 * 2 * math.pi
        for m, p in zip(P.marcas, ps):
            sobe_ = float(sobe(m[2] + .10, m[3] + .75, np.array(t)))
            if not m[8] or sobe_ <= 0 or p[4] < .35 * m[4]: continue
            f = p[4] * (1 - .22 * float(sobe(m[3], m[3] + .16, np.array(t)))); cheio = m[8] * sobe_; z = float(C.altura(np.array(m[0]), np.array(m[1]))) - f * (1 - cheio); r = (f / math.tan(chao.REPOUSO) + .0012) * cheio + .0009; k = len(V) * 28      # a beira da agua sobe na parede molhada (menisco) e e ali que o sol bate de volta
            torta = 1 + .09 * np.sin(2 * a + 61. * m[0]) + .07 * np.sin(3 * a + 97. * m[1]) + .05 * np.sin(5 * a + 41. * m[0]); rs = np.maximum(r - np.array([.0040, .0020, .0013, .0009, .0005, .0002, 0.]), .0001 * np.arange(1, 8)); V += [np.stack([m[0] + q * torta * np.cos(a), m[1] + q * torta * np.sin(a), 0 * a + z + .0007 * math.exp(-(r - q) / .0005) * min(1., r / .003)], 1) for q in rs]; F.append(k + np.arange(28))
            for n in range(6): b = k + 28 * n + np.arange(28); d = k + 28 * n + (np.arange(28) + 1) % 28; F += list(np.stack([b, d, d + 28, b + 28], 1))
        chao.afunda, chao.REPOUSO = antes; chao._pisado = pisado
        me = P.me_poca; me.clear_geometry(); V and (me.from_pydata(np.concatenate(V).tolist(), [], [f.tolist() for f in F]), me.shade_smooth(), me.update())

    # ---------------- o que o mar largou
    def relevo_do_chao(P, x, y):
        """perto do buraco a areia e a do bloco CHAO: a minha altura mais o relevo dele, que some entre 4,4 e 5,6 m"""
        r = math.hypot(x, y)
        if C.ONDE != 'toca' or r > 5.6: return 0.
        X, Y = np.array([x]), np.array([y]); return float((C.dobra(X, Y) + chao.CHAOS['A'](X, Y) * (1 - sobe(4.4, 5.6, r)) - C.altura(X, Y))[0])
    def coisa(P, nome, me, x, y, e, giro, tombo=(0, 0), fundo=0., desce=False):
        """poe a peca com o ponto mais baixo `fundo` metros abaixo do chao, inclinada como o chao. Com `desce`, peca larga que ficou no ar na encosta baixa ate encostar"""
        if me.name not in P.amostra: v = co(me); P.amostra[me.name] = v[:: max(1, len(v) // 1500)].copy()
        n = Vector(C.normal(np.array(x), np.array(y), 0, .012).tolist()); M = n.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(giro, 3, 'Z') @ Matrix.Rotation(tombo[0], 3, 'X') @ Matrix.Rotation(tombo[1], 3, 'Y') * e; z = float(C.altura(np.array(x), np.array(y))) + P.relevo_do_chao(x, y); w = P.amostra[me.name] @ np.array(M).T; z -= float(w[:, 2].min()) + fundo
        if desce: z -= max(0., float((z + w[:, 2] - C.altura(x + w[:, 0], y + w[:, 1])).min()) + fundo)
        o = P.poe(bpy.data.objects.new(nome, me)); o.matrix_world = Matrix.Translation((x, y, z)) @ M.to_4x4(); return o
    def linha_de_mare(P):
        """a onda larga o que carrega no ponto mais alto: alga em montes compridos na beirada, caco miudo escorrido um pouco para baixo, pedrinha mais embaixo ainda"""
        g = np.random.default_rng(41); ma = P.mat_alga(); mare = lambda l: float(O.mare(np.array(float(l)))); montes = []
        for T in A.TIPOS: v, f, tom = A.monte(*T); me = malha_faces('alga', v, f); atributo(me, 'tom', tom); me.materials.append(ma); montes.append(me)
        onde = lambda s, l: C.COSTA.lugar(s, l); fora = lambda x, y: C.ONDE == 'toca' and math.hypot(x, y) < 6.8
        def alga(s, l, qual, e, giro):
            x, y = (float(v) for v in onde(s, l))
            if P.livre(x, y, .10 * e) and not fora(x, y): P.coisa('alga', montes[qual], x, y, e, giro, (0, 0), .004)
        eixo = math.pi / 2 - C.FI                                                          # a linha corre quase ao longo de +Y
        for s, l, q, e, gi in ((4.37, .99, 5, .85, .4), (4.48, 1.16, 1, .95, eixo + .25), (4.56, 1.52, 0, 1.05, eixo - .12), (4.50, 1.96, 6, 1.0, eixo + .1), (4.60, 2.5, 3, 1., 1.), (4.42, .66, 4, .8, 2.2)): alga(s, l, q, e, gi)
        l = 2.9
        while l < 62: q = int(g.integers(7)); e = .8 + .5 * g.random() + .012 * l; alga(mare(l) + g.normal(0, .05), l, q, e, eixo + g.normal(0, .35)); l += .30 + .75 * g.random() ** 2 * (1 + .05 * l)
        l = -1.2
        while l > -11: alga(mare(l) + g.normal(0, .05), l, int(g.integers(7)), .8 + .5 * g.random(), eixo + g.normal(0, .35)); l -= .4 + .9 * g.random() ** 2
        M = {}
        def caco(n, s, l, e, gi, tx, ty, af):
            b = n.replace('caco_', '').rsplit('_', 1)[0] if n.startswith('caco_') else n; x, y = (float(v) for v in onde(s, l))
            if not P.livre(x, y, .01) or fora(x, y): return
            if b not in M: M[b] = P.mat_coisa(b, .55, (.50, .45, .38), .45, .80)
            me = P.peca[n].data
            if not me.get('ok'): [me.materials.__setitem__(i, M[b]) for i in range(len(me.materials))]; me['ok'] = 1
            P.coisa('caco', me, x, y, e, gi, (tx, ty), af)
        for c in (('caco_leque_0', 4.415, .735, .80, .6, 3.3, .1, .002), ('caco_concha_c_1', 4.345, 1.06, .8, 2.1, .2, .1, .002), ('torre', 4.395, 1.22, .42, 1.1, 1.3, .1, .004), ('caco_leque_3', 4.52, 1.30, .9, 4.0, .2, .2, .002), ('caco_caramujo_0', 4.30, 1.42, .9, 2., .4, 0, .002)): c[0] in P.peca and caco(*c)      # as cinco que a camera ve: 1 a 2 cm, contra o casco de 8 cm
        mi = sorted(n for n in P.peca if n.startswith('caco_'))
        for _ in range(46): l = 2.6 + 26 * g.random(); caco(mi[g.integers(len(mi))], mare(l) + .03 - g.exponential(.10), l, .30 + .40 * g.random(), 6.28 * g.random(), g.normal(0, .35) + math.pi * (g.random() < .5), g.normal(0, .35), .001)
        for n in ('seixo', 'rock_09_0', 'moon_rock_01_0'):                                 # pedrinha escura, espalhada
            me = P.peca[n].data; a = P.mat_pedra(n, .070 if n != 'moon_rock_01_0' else .11, .30); me.materials.clear(); me.materials.append(a); t = float(max(P.peca[n].dimensions))
            for _ in range(260):
                l = -11 + 30 * g.random() ** 1.3; s = mare(l) - g.exponential(.30) + .06 if g.random() < .55 else 1.6 + 6.5 * g.random(); d = .004 + .020 * g.random() ** 2.8; x, y = (float(v) for v in onde(s, l))
                if P.livre(x, y, d) and not fora(x, y): P.coisa(n, me, x, y, d / t, g.random() * 6.28, (g.normal(0, .5), g.normal(0, .5)), d * .24)
        for i in range(18): n = f'dry_branches_medium_01_{g.integers(3)}'; l = 1.6 + 26 * g.random() ** 1.2; x, y = (float(v) for v in onde(mare(l) + g.normal(.05, .05), l)); P.livre(x, y, .08) and not fora(x, y) and P.coisa('graveto', P.peca[n].data, x, y, .05 + .09 * g.random() ** 2, C.FI + g.normal(0, .5), (0, 0), .002)
        if C.ONDE == 'toca':                                                               # a linha velha, da mare mais alta: resto seco e ralo, para o meio do plano do alto nao ficar vazio
            velha = lambda l: 8.3 + .45 * math.sin(l * .55 + 1.) + .18 * math.sin(l * 1.7); l = -3.
            while l < 30:
                s = velha(l) + g.normal(0, .13); q = g.random(); longe_ = fora(*(float(v) for v in onde(s, l))); x, y = (float(v) for v in onde(s, l)); l += .10 + .42 * g.random() ** 1.5
                if math.hypot(x, y) < 2.2: continue
                if q < .45: P.coisa('alga', montes[int(g.integers(7))], x, y, .22 + .38 * g.random() ** 1.6, eixo + g.normal(0, .6), (0, 0), .004)
                elif q < .70: P.coisa('graveto', P.peca[f'dry_branches_medium_01_{g.integers(3)}'].data, x, y, .05 + .10 * g.random() ** 2, C.FI + g.normal(0, .6), (0, 0), .002)
                elif not longe_: caco(mi[g.integers(len(mi))], s, l, .5 + .7 * g.random(), 6.28 * g.random(), g.normal(0, .35), g.normal(0, .35), .001)
            for s, l, d in ((9.3, 6.6, .115), (9.55, 6.75, .060), (11.9, 7.9, .085), (8.9, 9.8, .14), (12.6, 6.1, .050)): x, y = (float(v) for v in onde(s, l)); me = P.peca['lava'].data; P.coisa('lavinha', me, x, y, d / .34, 6.28 * g.random(), (g.normal(0, .3), g.normal(0, .3)), d * .2)
        P.fala('linha de mare')
    def cascalho(P):
        """pedrisco e caco escuro soltos na areia alta, de 4,5 a 17 m do buraco, em faixas; continua o que o bloco CHAO espalha ate 6 m"""
        g = np.random.default_rng(23); n = 26000; r = 4.4 + 12.6 * g.random(n) ** .8; a = np.radians(g.uniform(-115, 115, n)); x, y = r * np.sin(a), r * np.cos(a); s, l = C.COSTA.beira(x, y); f = lad('mancha')(x * .8, y * 1.9) + .5 * lad('calombo')(x * 2., y * 2.); k = (s > 5.4) & (g.random(n) < .08 + .92 * sobe(-.1, 1.5, f)) & (g.random(n) < C.some(x, y) + .15); x, y = x[k], y[k]; n = len(x); d = .0035 + .021 * g.random(n) ** 5
        col = areia.colecao_graos(1); q = dict(pos=np.stack([x, y, C.altura(x, y) + d * .18], 1), rot=np.stack([g.normal(0, .35, n), g.normal(0, .35, n), 6.283 * g.random(n)], 1), esc=d[:, None] * np.stack([g.uniform(.85, 1.25, n), g.uniform(.85, 1.25, n), g.uniform(.55, .95, n)], 1), qual=graos.mineral(g.random(n)) * graos.FORMAS + g.integers(graos.FORMAS, size=n), tom=g.random(n), umido=np.zeros(n)); areia.planta('praia_cascalho', q, areia.arvore_instancias(col)); P.fala(n, 'pedriscos')
    def trilhas(P):
        """pegadas velhas do povo na areia alta: duas fileiras de furinhos por caminho, ja meio comidas pelo vento. Imagem de 14 m, 5 mm por ponto"""
        n = 2800; h = np.zeros((n, n), np.float32); g = np.random.default_rng(31); q = np.arange(-5, 6); X, Y = np.meshgrid(q, q)
        for _ in range(13):
            x, y, a = g.uniform(-6, 6), g.uniform(-6, 6), g.uniform(0, 6.28); forca = g.uniform(.35, 1.); passo_ = .021
            for i in range(int(g.uniform(120, 330))):
                a += g.normal(0, .035); x += passo_ * math.cos(a); y += passo_ * math.sin(a)
                for lado in (-1, 1):
                    if g.random() < .30: continue
                    b = lado * (.058 + g.normal(0, .016)); u, v = (x - b * math.sin(a) + g.normal(0, .009)) / .005 + n / 2, (y + b * math.cos(a) + g.normal(0, .009)) / .005 + n / 2; i0, j0 = int(u), int(v)
                    if 6 < i0 < n - 6 and 6 < j0 < n - 6: d = np.hypot(X - u + i0, Y - v + j0); w = forca * g.uniform(.5, 1.); h[j0 - 5:j0 + 6, i0 - 5:i0 + 6] += w * (-np.exp(-(d / 1.5) ** 2) + .35 * np.exp(-((d - 2.8) / .9) ** 2))
        return np.clip(.5 + .5 * h, 0, 1)
    def plantas(P):
        """planta rasteira so na areia alta e seca, em moitas; arbusto na duna"""
        g = np.random.default_rng(8); R = P.peca['leipoldtia_schultzei_0'].data; B = [P.peca[f'crystalline_iceplant_{i}'].data for i in range(6)]; S = [P.peca[f'searsia_lucida_{i}'].data for i in range(7)]; D = [P.peca[f'grass_medium_02_{i}'].data for i in range(5)]; secos = set()
        for me in [R] + B + S + D:
            for m in me.materials:
                if m and m.name not in secos and m.use_nodes:
                    secos.add(m.name); nt = m.node_tree
                    for k in [k for k in nt.links if k.to_node.type == 'BSDF_PRINCIPLED' and k.to_socket.name == 'Base Color']: h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = .485; h.inputs['Saturation'].default_value = .62; h.inputs['Value'].default_value = 1.15; a, b = k.from_socket, k.to_socket; nt.links.remove(k); nt.links.new(a, h.inputs['Color']); nt.links.new(h.outputs[0], b)
        cont = 0
        def moita(s, l, raio, n, tam, tipos):
            nonlocal cont
            for _ in range(n):
                r = raio * math.sqrt(g.random()); a = g.random() * 6.28; x, y = (float(v) for v in C.COSTA.lugar(s + r * math.cos(a), l + r * math.sin(a))); me = tipos[g.integers(len(tipos))]; e = tam * (.55 + .7 * g.random()); gi, t1, t2 = g.random() * 6.28, g.normal(0, .08), g.normal(0, .08)
                if C.ONDE == 'toca' and math.hypot(x, y) < 6.8: continue
                P.coisa('planta', me, x, y, e, gi, (t1, t2), .01, desce=True); cont += 1
        for s, l, r, n in ((7.9, 3.2, .7, 8), (8.6, 6.5, .9, 10), (7.6, 9.8, .8, 9), (9.4, 12., 1.4, 14), (8.2, 16.5, 1.2, 12), (10.5, 20., 2., 18), (8.9, 26., 1.8, 16), (11., 33., 2.5, 22), (7.8, -4.2, .6, 7), (8.8, .2, .8, 9)): moita(s, l, r, n, 1., [R]); moita(s, l, r * 1.3, n // 2, .8, B); moita(s, l, r * 1.2, n // 3, 1., D)
        for _ in range(70): s = 15 + 60 * g.random() ** 1.3; l = 2 + 190 * g.random() ** 1.5; moita(s, l, 1.5 + 2 * g.random(), int(2 + 5 * g.random()), .9 + .6 * g.random(), S if g.random() < .55 else [R] + D)
        P.fala(cont, 'plantas')

    # ---------------- o tempo
    def atualiza(P, t):
        t0 = time.time(); P.ceu()
        for n in P.relogios: n.s.default_value = t
        hasattr(areia, 'acerta_fase') and areia.acerta_fase(P.cena)                                      # a areia do CHAO liga sozinha; aqui a minha tambem, quando ela esta sozinha na cena
        P._umidade(t); P._agua(t); P.lay and P._bolhas(t)
        if P.o_graos: a = P.o_graos.data.attributes['umido']; a.data.foreach_set('value', P.m_perto.le(*P.g_sl)); P.o_graos.data.update()
        if P.marcas: P._marcas(t)
        P.seg = time.time() - t0; return P.seg
