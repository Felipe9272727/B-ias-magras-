"""Pele do Krávi: casca de caranguejo, seca ou molhada, para Blender 4.2 e Cycles. Tudo em metros.

    prepara(pecas)              uma vez por corpo, na pose do escaneamento: mede a geometria, limpa a luz gravada e guarda nos pontos da malha o que o material lê
    krav_casca(pecas, ...)      veste um bicho; devolve os objetos extras (cerdas, grãos, cracas), presos às peças
    muda(pecas, molhado=.6)     troca parâmetro depois; com quadro=N grava chave de animação

pecas: dicionário nome -> objeto (nomes do contrato) ou lista de objetos. A espiral mora em pinca_E_palma."""
import bpy, math, os, json
import numpy as np
from mathutils import Vector

LUM = np.array([.2126, .7152, .0722]); PARAM = dict(clareza=('bicho', 0), molhado=('bicho', 1), areia=('bicho', 2), espiral=('bicho', 3), gasto=('sorte', 0), mancha=('sorte', 1), mist=('sorte', 2), tom=('tom', 0), des=('des', 0), r0=('r0', 0), r1=('r1', 0), l0=('l0', 0), lr=('l0', 3), viva=('viva', 0), pin=('pin', 0)); TAM = dict(pin=3, bicho=4, sorte=4, tom=3, viva=3, des=3, r0=3, r1=3, l0=4)
VEU = (.90, .97, 1.08)          # cor do véu claro que ficou gravado no dorso


# ======================================================================= montador de nós
class Nos:
    """escreve material como conta: cada função devolve a saída do nó"""
    def __init__(s, nt): s.nt, s.k = nt, 0

    def novo(s, tipo, **pro):
        n = s.nt.nodes.new('ShaderNode' + tipo); n.location = (s.k // 12 * 190, -(s.k % 12) * 170); s.k += 1; n.hide = True
        for a, v in pro.items(): setattr(n, a, v)
        return n

    def poe(s, ent, v):
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, ent); return
        if hasattr(ent.default_value, '__len__'):
            v = tuple(v) if hasattr(v, '__len__') else (v,) * 3; n = len(ent.default_value); v = (v + (1.,))[:n] if len(v) < n else v[:n]
        ent.default_value = v

    def conta(s, op, *v, prende=False):
        n = s.novo('Math', operation=op, use_clamp=prende); [s.poe(n.inputs[i], x) for i, x in enumerate(v)]; return n.outputs[0]

    def vet(s, op, *v, esc=None):
        n = s.novo('VectorMath', operation=op); [s.poe(n.inputs[i], x) for i, x in enumerate(v)]
        if esc is not None: s.poe(n.inputs['Scale'], esc)
        return n.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 'Vector']

    def mix(s, f, a, b, modo='MIX'):
        n = s.novo('Mix', data_type='RGBA', blend_type=modo); s.poe(n.inputs[0], f); s.poe(n.inputs[6], a); s.poe(n.inputs[7], b); return n.outputs[2]

    def mixf(s, f, a, b):
        n = s.novo('Mix', data_type='FLOAT'); s.poe(n.inputs[0], f); s.poe(n.inputs[2], a); s.poe(n.inputs[3], b); return n.outputs[0]

    def faixa(s, v, a, b, c=0., d=1., suave=True):
        n = s.novo('MapRange', interpolation_type='SMOOTHSTEP' if suave else 'LINEAR'); [s.poe(n.inputs[k], x) for k, x in zip(('Value', 'From Min', 'From Max', 'To Min', 'To Max'), (v, a, b, c, d))]; return n.outputs['Result']

    def ruido(s, p, mm, det=2., rug=.5, torce=0.):
        """ruído com mancha do tamanho pedido, em milímetros; p em milímetros"""
        n = s.novo('TexNoise'); s.poe(n.inputs['Vector'], p); [s.poe(n.inputs[k], x) for k, x in (('Scale', 1 / mm), ('Detail', det), ('Roughness', rug), ('Distortion', torce))]; return n.outputs[0]

    def celula(s, p, mm, rumo=False):
        """uma bolinha sorteada por célula: distância ao centro (em célula), três sorteios e, se pedir, o rumo do centro para fora, no mundo"""
        n = s.novo('TexVoronoi'); s.poe(n.inputs['Vector'], p); s.poe(n.inputs['Scale'], 1 / mm); r = n.outputs['Distance'], *s.separa(n.outputs['Color'])
        if not rumo: return r
        t = s.novo('VectorTransform', vector_type='VECTOR', convert_from='OBJECT', convert_to='WORLD'); s.poe(t.inputs[0], s.vet('SUBTRACT', p, n.outputs['Position'])); return *r, s.vet('NORMALIZE', t.outputs[0])

    def ladeira(s, d, raio, mm, alto):
        """quanto a normal tomba numa bolinha de raio e altura dados (célula e metro). É conta direta: o nó Bump calcularia a célula três vezes"""
        k = s.menos(raio, .02); u = s.conta('DIVIDE', s.menos(raio, d), k, prende=True); return s.vezes(u, s.nao(u), s.conta('DIVIDE', s.vezes(alto, 6000. / mm), k))

    def riscos(s, p, mm, larg, chance):
        """arranhões retos e curtos, um por célula sorteada: a linha é um plano ao acaso cortando a casca"""
        n = s.novo('TexVoronoi'); s.poe(n.inputs['Vector'], p); s.poe(n.inputs['Scale'], 1 / mm); c = n.outputs['Color']; t = s.conta('ABSOLUTE', s.vet('DOT_PRODUCT', s.vet('SUBTRACT', p, n.outputs['Position']), s.vet('NORMALIZE', s.vet('SUBTRACT', c, (.5, .5, .5)))))
        return s.vezes(s.faixa(t, larg, larg * .25), s.faixa(n.outputs['Distance'], .50, .25), s.conta('LESS_THAN', s.separa(c)[2], chance))

    def separa(s, c): n = s.novo('SeparateColor'); s.poe(n.inputs[0], c); return tuple(n.outputs)

    def lum(s, c): n = s.novo('RGBToBW'); s.poe(n.inputs[0], c); return n.outputs[0]

    def atr(s, nome, tipo='GEOMETRY'): return s.novo('Attribute', attribute_name=nome, attribute_type=tipo)

    def obj4(s, nome): a = s.atr('kr_' + nome, 'INSTANCER'); return (*s.separa(a.outputs['Color']), a.outputs['Alpha'])

    def objv(s, nome): return s.atr('kr_' + nome, 'INSTANCER').outputs['Vector']

    # atalhos
    def soma(s, *v):
        r = v[0]
        for x in v[1:]: r = s.conta('ADD', r, x)
        return r

    def vezes(s, *v):
        r = v[0]
        for x in v[1:]: r = s.conta('MULTIPLY', r, x)
        return r

    def menos(s, a, b): return s.conta('SUBTRACT', a, b)

    def nao(s, a): return s.conta('SUBTRACT', 1., a)


# ======================================================================= material
def espiral_imagem(n=1024):
    """a marca do Taru: R quanto pigmento (0 a 1, macio), G relevo, B cicatriz. Não é linha: é onde as pintas da casca se juntam. O material transforma a densidade em pintas na escala real"""
    if 'krav_espiral' in bpy.data.images: return bpy.data.images['krav_espiral']
    L = 1.4; y, x = np.meshgrid(np.linspace(-L, L, n), np.linspace(-L, L, n), indexing='ij'); rg = np.random.default_rng(7); liga = lambda v: v * v * (3 - 2 * v)
    def nuvem(t):
        g = rg.standard_normal((t + 3, t + 3)); u = np.linspace(0, t, n); i = np.minimum(u.astype(int), t); f = liga(u - i); a = g[i][:, i] * (1 - f) + g[i][:, i + 1] * f; b = g[i + 1][:, i] * (1 - f) + g[i + 1][:, i + 1] * f; return a * (1 - f[:, None]) + b * f[:, None]
    def corre(t, k): g = rg.standard_normal(k + 2); u = t * k; i = np.minimum(u.astype(int), k); f = liga(u - i); return g[i] * (1 - f) + g[i + 1] * f
    calma = np.clip(np.hypot(x, y) / .7, .25, 1); x2 = x + calma * (.022 * nuvem(8) + .010 * nuvem(26)); y2 = y + calma * (.022 * nuvem(8) + .010 * nuvem(26)); r = np.hypot(x2, y2); th = np.arctan2(y2, x2)
    r0, r1, T = .05, 1.15, 2 * math.pi * 2.5; d = np.full_like(r, 9.); t = np.zeros_like(r); R = lambda f: r0 + (r1 - r0) * (f / T) ** 1.25
    for k in range(-1, 5):
        fi = th + 2 * math.pi * k; fi2 = np.clip(fi, 0, T); rr = R(fi2); inc = (R(np.minimum(T, fi2 + .01)) - R(np.maximum(0, fi2 - .01))) / .02; q = np.where(fi == fi2, np.abs(r - rr) / np.sqrt(1 + (inc / np.maximum(rr, .05)) ** 2), np.hypot(x2 - rr * np.cos(fi2), y2 - rr * np.sin(fi2))); m = q < d; d = np.where(m, q, d); t = np.where(m, fi2 / T, t)
    larg = np.where(t < .8, .08 + .06 * np.sin(math.pi * .5 * np.minimum(1, t * 1.25)), .14 * (1 - .45 * np.clip((t - .8) / .2, 0, 1) ** 1.5)) * np.clip(1 + .12 * corre(t, 21), .84, 1.18); dens = np.exp(-np.clip(d / larg, 0, 9) ** 2.4 * .85); lado = .5 + .5 * np.cos(th - 2.3)
    falha = .46 * np.exp(-((t - .635) / .0075) ** 2); anda = (1 - falha) * np.clip(1 + .08 * corre(t, 23), .88, 1.1); halo = .17 * np.exp(-np.clip(d / (larg * 1.55), 0, 9) ** 2)      # uma falha pequena só; o halo é o pigmento que vaza por dentro da casca
    c = dens * anda * (.90 + .16 * lado) * (1 - .10 * np.clip((t - .8) / .2, 0, 1)); pig = np.clip(np.maximum(c * (1 + .07 * nuvem(11) + .11 * nuvem(30) + .13 * nuvem(70)), halo), 0, 1); rel = liga(np.clip(c * (1 + .25 * nuvem(30)), 0, 1))
    cic = np.zeros_like(r)      # três riscos antigos, tortos, que passam por cima da marca
    for (ax, ay), (bx, by), e, w in (((-.95, .30), (.20, .62), .05, .011), ((-.10, -.95), (.62, -.28), -.04, .009), ((.30, .15), (.98, .42), .03, .007)):
        ux, uy = bx - ax, by - ay; c2 = math.hypot(ux, uy); k = np.clip(((x - ax) * ux + (y - ay) * uy) / c2 ** 2, 0, 1); o = ((x - ax) * uy - (y - ay) * ux) / c2 - e * np.sin(k * math.pi) * 1. - .004 * corre(k, 24); fora_ = np.hypot(x - ax - k * ux, y - ay - k * uy) - np.abs(((x - ax) * uy - (y - ay) * ux) / c2); ok = fora_ < .02
        cic = np.maximum(cic, np.clip(1.4 - np.abs(o) / (w * (.55 + .6 * np.sin(k * math.pi))), 0, 1) * ok * np.clip(np.minimum(k, 1 - k) * 14, 0, 1) * np.clip(.8 + .6 * corre(k, 17), .1, 1))
    im = bpy.data.images.new('krav_espiral', n, n, alpha=False, float_buffer=True, is_data=True); im.pixels.foreach_set(np.stack([pig, rel, cic, np.ones_like(pig)], -1).astype(np.float32).ravel()); im.pack(); return im


def casca(im):
    """o material; um por imagem do escaneamento, dividido por todos os bichos.
    O que é maior que 1 mm vem pronto nos pontos da malha (barato); aqui só se calcula o miúdo"""
    nome = 'krav_casca_' + im.name
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    M = bpy.data.materials.new(nome); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); S, V_, X, F, N = n.soma, n.vezes, n.mix, n.faixa, n.nao
    # ---------- o que a malha guarda
    a = n.atr('kr_a'); sulco, quina, fina = n.separa(a.outputs['Color'])[:3]; ponta = a.outputs['Alpha']
    r = n.atr('kr_r'); pinca, pata, memb = n.separa(r.outputs['Color'])[:3]; barriga = r.outputs['Alpha']
    a = n.atr('kr_m'); casco, suja, estria = n.separa(a.outputs['Color'])[:3]; dedo = a.outputs['Alpha']
    c = n.atr('kr_cor'); limpa, buraco = c.outputs['Color'], c.outputs['Alpha']; c = n.atr('kr_med'); media, veu = c.outputs['Color'], c.outputs['Alpha']
    p0 = n.atr('pos_corpo').outputs['Vector']; mm = n.vet('SCALE', n.vet('ADD', p0, n.objv('des')), esc=1000.)
    # ---------- o que é de cada bicho
    clareza, molhado, areia, marca = n.obj4('bicho'); gasto, mancha, mc, ms = n.obj4('sorte'); tom = n.vet('ADD', n.objv('tom'), (1., 1., 1.))
    a = n.atr('kr_n'); na, nb_, nc = n.separa(a.outputs['Color'])[:3]; nd = a.outputs['Alpha']
    g1 = S(V_(n.menos(na, .5), mc), V_(n.menos(nb_, .5), ms), .5); g2 = S(V_(n.menos(nc, .5), mc), V_(n.menos(nd, .5), ms), .5)      # nuvens de 7 e de 2 mm, outras em cada bicho
    # ---------- tamanho do ponto de tela no bicho: some com o relevo que a câmera não resolve
    pix = V_(n.novo('CameraData').outputs['View Distance'], n.atr('kr_pix', 'VIEW_LAYER').outputs['Fac'], 1000.); pix.node.name = 'pix'; perto = F(pix, .16, .55, 1., 0.)
    # ---------- a foto, sem o véu e sem a luz larga: sobra o detalhe
    t = n.novo('TexImage', image=im, interpolation='Cubic'); foto = t.outputs['Color']; vv = n.vet('SCALE', VEU, esc=veu)
    alto = n.vet('MAXIMUM', n.vet('SUBTRACT', foto, vv), n.vet('SCALE', foto, esc=.12)); baixo = n.vet('MAXIMUM', n.vet('SUBTRACT', media, vv), n.vet('SCALE', media, esc=.12))
    det = n.vet('MINIMUM', n.vet('DIVIDE', alto, n.vet('MAXIMUM', baixo, (.002,) * 3)), (2.6,) * 3); det = X(buraco, det, (1., 1., 1.)); dl = n.lum(det)
    # ---------- miúdo, na escala real, sem repetir
    g3 = n.ruido(mm, .55, 2., .6); fino = n.ruido(mm, .085, 0.); d1, s1, s1b, _, q1 = n.celula(mm, .46, True); d2, s2, s2b, s2c, q2 = n.celula(mm, .24, True)      # grânulo; pinta e poro
    # ---------- casca escura
    lar = n.separa(limpa); laranja = V_(F(n.conta('DIVIDE', lar[2], n.conta('MAXIMUM', lar[0], .004)), .42, .16), F(lar[0], .05, .16)); tom = X(pinca, tom, n.vet('ADD', n.objv('pin'), (1., 1., 1.))); tom = X(laranja, tom, n.vet('ADD', n.objv('viva'), (1., 1., 1.)))
    escura = X(1., X(1., limpa, det, 'MULTIPLY'), tom, 'MULTIPLY')
    nuv = F(S(V_(g1, .75), V_(g2, .25)), .36, .64); escura = X(V_(mancha, .55), escura, X(1., escura, X(nuv, (.50, .47, .46), (1.42, 1.34, 1.24)), 'MULTIPLY'))
    # ---------- casca clara: areia manchada com poro
    densa = F(g1, .44, .64); al = X(F(g1, .38, .62), (.430, .335, .222), (.590, .485, .340)); al = X(V_(F(g2, .50, .78), .5), al, (.315, .238, .160)); al = X(1., al, n.conta('POWER', n.conta('MAXIMUM', dl, .05), .46), 'MULTIPLY')
    borrao = F(S(V_(g2, .62), V_(g3, .38), V_(densa, .085), V_(mancha, .03)), .640, .690); sarda = F(S(V_(g3, .56), V_(g2, .44), V_(densa, .030)), .570, .596); al = X(V_(borrao, .62), al, X(g3, (.070, .042, .026), (.170, .108, .066))); al = X(V_(sarda, .84), al, X(s2c, (.055, .034, .022), (.130, .082, .050)))
    al = X(V_(laranja, .72), al, X(1., escura, (1.25, 1.2, 1.15), 'MULTIPLY')); al = X(1., al, tom, 'MULTIPLY')
    # quanto cada região clareia, e o meio do caminho em manchas, não em mistura lisa
    onde = S(casco, V_(N(casco), S(V_(pinca, .22), V_(pata, .13), V_(N(n.conta('MAXIMUM', pinca, pata)), .12)))); meio = V_(clareza, N(clareza), 4.)
    cl = V_(F(S(clareza, V_(n.menos(S(V_(g1, .45), V_(g2, .35), V_(g3, .20)), .5), 2.1, meio)), .02, .98, suave=False), onde); cor = X(cl, escura, al)
    # ---------- quina gasta, ponta da unha
    ga = V_(quina, F(S(g2, V_(g3, .4)), .52, .86), S(.25, gasto), .62); cor = X(ga, cor, X(.5, (.47, .375, .265), X(1., cor, (1.9, 1.85, 1.75), 'MULTIPLY')))
    chifre = X(F(g2, .35, .65), (.030, .019, .012), (.085, .050, .027)); pt = V_(F(S(ponta, V_(n.menos(g2, .5), .5)), .48, .84), S(.62, V_(pata, .20))); cor = X(V_(pt, .9), cor, X(pinca, chifre, X(F(g3, .4, .6), (.215, .130, .070), (.440, .320, .195))))
    # ---------- pinça usada: veio ao longo do dedo e encardido
    cor = X(V_(dedo, F(estria, .40, .66), .72), cor, X(1., cor, (.70, .52, .33), 'MULTIPLY')); enc = V_(pinca, F(S(V_(g2, .6), V_(g1, .4)), .46, .70), N(pt)); cor = X(V_(enc, .58), cor, X(1., cor, (.64, .51, .37), 'MULTIPLY'))
    # ---------- pinta: o pigmento de caranguejo vem em pontinho, não em aquarela. A malha diz onde há muita
    e = n.atr('kr_e'); ec, pinta = n.separa(e.outputs['Color']), e.outputs['Alpha']; pi_ = V_(n.faixa(d2, S(.30, V_(s2b, .26)), S(.16, V_(s2b, .14))), n.faixa(S(s2, V_(n.menos(g2, .5), -.9)), pinta, S(pinta, -.10)), N(pt), N(V_(cl, .5))); cor = X(V_(pi_, .60), cor, X(1., cor, (.30, .235, .25), 'MULTIPLY'))
    # ---------- espiral do Taru: o mesmo pontinho, em ocre, tão junto que vira mancha; falha no topo dos grânulos e fica por baixo de poro e risco
    ev = n.novo('CombineXYZ'); [n.poe(ev.inputs[i], S(V_(ec[i], 1 / 2.8), .5)) for i in (0, 1)]; ti = n.novo('TexImage', image=espiral_imagem(), interpolation='Cubic', extension='CLIP'); n.poe(ti.inputs[0], ev.outputs[0]); dens, erel, cic = n.separa(ti.outputs['Color'])[:3]; vale = V_(ec[2], marca); cic = V_(cic, vale)
    dens = V_(dens, vale, F(S(g3, V_(dl, -.14), V_(g2, .30)), .24, .52, .80, 1.)); raio = S(V_(dens, 1.34), -.05); cheio = V_(n.faixa(S(d2, V_(n.menos(s2b, .5), .42)), raio, S(raio, -.26)), F(dens, .05, .14)); pg = V_(S(V_(cheio, S(.56, V_(dens, .42))), V_(dens, N(cheio), .60)), 1.)
    cor = X(pg, cor, X(1., cor, X(F(S(V_(dens, .62), V_(g2, .5), V_(s2, .16)), .42, .92), (.43, .255, .030), (.215, .122, .012)), 'MULTIPLY'))
    # ---------- poro solto e arranhão fino: passam por cima de tudo, da marca também
    rporo = S(.16, V_(s2b, .24)); poro = V_(F(S(s2, V_(g1, .9), V_(dedo, n.menos(estria, .42), 1.9)), 1.14, 1.36), pinca, N(pt)); cor = X(V_(n.faixa(d2, rporo, V_(rporo, .35)), poro, .56), cor, (.15, .092, .058))
    arr = n.conta('MAXIMUM', V_(n.riscos(mm, 5.5, .050, S(.16, V_(gasto, .22))), S(pinca, V_(casco, .5)), F(g3, .36, .52)), cic); cor = X(V_(arr, .55), cor, X(pinca, (.34, .26, .19), (.60, .51, .39)))
    # ---------- risco e lasca do indivíduo
    r0, r1 = n.objv('r0'), n.objv('r1'); ab = n.vet('SUBTRACT', r1, r0); ap = n.vet('SUBTRACT', p0, r0); q = n.conta('DIVIDE', n.vet('DOT_PRODUCT', ap, ab), n.conta('MAXIMUM', n.vet('DOT_PRODUCT', ab, ab), 1e-9), prende=True); treme = n.menos(g3, .5)
    dr = V_(n.vet('LENGTH', n.vet('SUBTRACT', ap, n.vet('SCALE', ab, esc=q))), 1000.); tem = F(n.vet('LENGTH', ab), .0005, .001); lg = V_(S(.10, V_(g3, .22)), F(V_(q, N(q)), 0., .12)); risco = V_(n.faixa(S(dr, V_(treme, .35)), lg, V_(lg, .35)), tem, F(g3, .34, .46))
    lz = n.atr('kr_l0', 'INSTANCER'); dl0 = S(V_(n.vet('LENGTH', n.vet('SUBTRACT', p0, lz.outputs['Vector'])), 1000.), V_(n.menos(g2, .5), 2.2), V_(treme, 1.1)); lr = V_(lz.outputs['Alpha'], 1000.); lasca = V_(n.faixa(dl0, lr, V_(lr, .80)), F(lr, .1, .3)); ferida = n.conta('MAXIMUM', V_(risco, .75), lasca); cor = X(V_(ferida, .8), cor, X(g3, (.36, .29, .215), (.60, .51, .40)))
    # ---------- água: a casca seca por partes. Onde ainda está úmida fica escura e fosca; só onde sobra filme é que brilha
    fica = S(V_(sulco, .55), V_(quina, -.35), V_(n.menos(g1, .5), 1.7), V_(n.menos(g2, .5), 1.0)); tem_agua = F(molhado, 0., .06); umi = V_(F(S(V_(molhado, 1.45), fica), .30, .62), tem_agua); ag = V_(F(S(V_(molhado, 1.22), fica), .62, .90), tem_agua)
    pp = V_(umi, .36); cor = n.vet('DIVIDE', n.vet('SCALE', cor, esc=N(pp)), n.vet('SUBTRACT', (1., 1., 1.), n.vet('SCALE', cor, esc=pp)))
    # ---------- pó nos sulcos; crosta de areia fina nas patas, no ventre e onde o bicho encosta no chão
    po = V_(F(S(sulco, V_(barriga, .22), V_(pata, .10), V_(casco, .08), V_(n.menos(g2, .5), 1.0)), .30, .95), areia, N(V_(umi, .7))); cor = X(V_(po, .72), cor, X(g3, (.120, .104, .088), (.235, .208, .175)))
    bm = S(V_(memb, -.9), V_(suja, .62), V_(sulco, .18), V_(n.menos(g1, .5), 1.5), V_(n.menos(g2, .5), 1.1), V_(treme, .5), V_(areia, .55)); ha = F(areia, 0., .08); barro = V_(F(S(bm, V_(n.menos(s2c, .5), .24)), .66, .78), ha); filme = V_(F(bm, .44, .78), ha, .46); gc = n.novo('ValToRGB'); gc.color_ramp.interpolation = 'LINEAR'; el = gc.color_ramp.elements
    for i, (x, k) in enumerate(((0, (.030, .029, .031)), (.42, (.098, .091, .084)), (.76, (.205, .188, .165)), (1, (.50, .45, .38)))): z = el[i] if i < 1 else el[-1] if i == 3 else el.new(x); z.position = x; z.color = (*k, 1)
    n.poe(gc.inputs[0], s2c); lama = X(V_(umi, .55), X(.40, gc.outputs[0], (.096, .086, .075)), (.028, .025, .023)); lama = X(V_(pata, .85), lama, X(1., lama, (.92, .66, .46), 'MULTIPLY')); cor = X(filme, cor, lama); cor = X(V_(barro, S(.88, V_(pata, -.20))), cor, lama)
    beira = V_(vale, F(n.vet('LENGTH', n.vet('MULTIPLY', e.outputs['Vector'], (1., 1., 0.))), 1.20, 1.50, 1., 0.)); qt = V_(S(V_(pinca, S(.05, V_(suja, .44), V_(ponta, .25), V_(sulco, .15))), V_(pata, .17), V_(casco, .035)), F(areia, 0., .5, 0., 1.6, suave=False), S(.45, V_(g1, 1.1)), N(V_(beira, .9)))      # grão solto miúdo, um por célula sorteada
    gr = V_(n.faixa(d2, .36, .26), n.conta('LESS_THAN', n.conta('FRACT', V_(s2b, 7.13)), qt)); cor = X(V_(gr, .95), cor, gc.outputs[0])
    # ---------- relevo, em metros. O que entra no Bump é calculado três vezes: só o barato. Grânulo, poro e grão da crosta vão por conta direta
    liso = S(V_(pinca, .20), V_(memb, .7)); fg = V_(N(liso), N(V_(ponta, .8))); claro = V_(clareza, casco); temg = F(S(s1, V_(g1, .7)), .62, .78)
    h = S(V_(n.conta('MINIMUM', n.menos(dl, 1.), .9), 5.2e-5, S(.35, V_(fg, .65)), N(V_(claro, .70))), V_(g3, S(3.0e-5, V_(pinca, 2.6e-5))), V_(fino, 9e-6, perto), V_(erel, vale, 7e-6), V_(cic, -4e-5), V_(ferida, -6.5e-5), V_(F(bm, .66, .78), ha, S(.55, V_(g3, .8)), 7e-5))
    b = n.novo('Bump'); n.poe(b.inputs['Strength'], N(V_(ag, .30))); n.poe(b.inputs['Distance'], 1.); n.poe(b.inputs['Height'], h); ng = n.novo('NewGeometry').outputs['Normal']
    t1 = V_(n.ladeira(d1, S(.16, V_(s1b, .26)), .46, V_(temg, 3.4e-5, S(.16, V_(fg, .84)), N(V_(claro, .45)))), perto, N(V_(ag, .5)), N(barro)); t2 = V_(S(n.ladeira(d2, .66, .24, V_(barro, 3.2e-5)), V_(n.ladeira(d2, rporo, .24, V_(poro, 2.4e-5)), -1.), n.ladeira(d2, .42, .24, V_(gr, 6e-5))), perto)
    nb = n.vet('NORMALIZE', n.vet('ADD', b.outputs['Normal'], n.vet('ADD', n.vet('SCALE', q1, esc=t1), n.vet('SCALE', q2, esc=t2))))
    nv = n.vet('NORMALIZE', n.vet('ADD', n.vet('SCALE', ng, esc=S(.28, V_(ag, .56))), n.vet('SCALE', nb, esc=S(.72, V_(ag, -.56)))))
    # ---------- brilho por região: casca acetinada, não louça
    rug = S(.52, V_(pinca, .06), V_(pata, .08), V_(memb, .28), V_(ponta, -.10), V_(sulco, .18), V_(quina, -.13), V_(n.conta('MINIMUM', n.menos(dl, 1.), .9), -.15), V_(n.menos(g2, .5), .22), V_(n.menos(g3, .5), .14), V_(N(perto), .07)); rug = S(rug, V_(cl, .10)); rug = n.mixf(po, rug, .92); rug = n.mixf(ferida, rug, .82); rug = n.mixf(V_(pg, .45), rug, .62); rug = n.mixf(gr, rug, .84); rug = n.mixf(umi, rug, .40); rug = n.mixf(barro, rug, n.mixf(umi, .94, .50))
    seco = V_(S(.30, V_(quina, .24), V_(pinca, -.21), V_(pata, -.18), V_(memb, -.30)), N(V_(sulco, .85)), F(S(V_(g1, .5), V_(g2, .5)), .34, .62, .25, 1.), N(V_(po, .9)), N(ferida), N(V_(pg, .60)), N(V_(cl, .55)))
    for k, v in dict(cor=cor, pg=pg, gr=V_(gr, S(.25, V_(s2c, .75))), rug=rug, campo=S(V_(g1, .45), V_(g2, .35), V_(g3, .20)), laranja=laranja, bm=V_(S(bm, V_(n.menos(s2c, .5), .24), 1.), 1 / 2.7), normal=n.vet('ADD', n.vet('SCALE', nb, esc=.5), (.5, .5, .5))).items(): x = nt.nodes.new('NodeReroute'); x.name = 'sai_' + k; nt.links.new(v, x.inputs[0])      # o que o modo foto assa
    s = n.novo('BsdfPrincipled', subsurface_method='RANDOM_WALK'); I = s.inputs
    for k, v in (('Base Color', cor), ('Roughness', rug), ('IOR', 1.52), ('Specular IOR Level', n.mixf(ag, S(.5, V_(pinca, -.14), V_(pata, -.18), V_(pg, -.14)), .22)), ('Normal', nb), ('Coat Weight', V_(n.mixf(ag, V_(seco, N(V_(umi, .5))), .92), N(V_(barro, N(V_(ag, .5)))))), ('Coat Roughness', n.mixf(ag, S(.30, V_(n.menos(g2, .5), .20)), S(.075, V_(n.menos(g3, .5), .10)))), ('Coat IOR', n.mixf(ag, 1.5, 1.33)), ('Coat Normal', nv),
                 ('Subsurface Weight', V_(S(V_(F(fina, .25, .9), S(V_(pinca, .45), V_(pata, .50))), V_(pinca, F(ponta, .0, .5), .45), V_(memb, .40)), N(po), N(barro))), ('Subsurface Radius', (1., .58, .32)), ('Subsurface Scale', .0017)): n.poe(I[k], v)
    # ---------- só o raio que sai da câmera (ou que atravessou uma gota) paga o material inteiro; reflexo e luz rebatida veem a cor lisa
    d = n.novo('BsdfDiffuse'); n.poe(d.inputs[0], X(V_(clareza, casco), limpa, (.40, .33, .235))); m = n.novo('MixShader'); l = n.novo('LightPath'); n.poe(m.inputs[0], n.conta('MAXIMUM', l.outputs['Is Camera Ray'], l.outputs['Is Transmission Ray'])); n.poe(m.inputs[1], d.outputs[0]); n.poe(m.inputs[2], s.outputs[0]); o = n.novo('OutputMaterial'); n.poe(o.inputs[0], m.outputs[0]); return M


FOTOS = dict(escura=('cor',), clara=('cor',), dados=('pg', 'gr', 'rug'), campos=('campo', 'laranja', 'bm'), normal=('normal',))


def assa(pecas, lado=3072, am=4, qual=94):
    """passa o material para cinco fotos no mesmo desenho de UV do escaneamento, para o plano médio. Rodar depois de krav_casca, com as peças sem giro. As fotos ficam penduradas no material de perto e viajam com ele"""
    sc = bpy.context.scene; cols = []; pasta = os.environ.get('PH', '/tmp'); vl = bpy.context.view_layer
    for o in lista(pecas):
        if o.type != 'MESH' or nome_de(o).startswith('dobra') or not any(m and m.name.startswith('krav_casca_') for m in o.data.materials): continue
        q = o.copy(); q.data = o.data.copy(); q.parent = None; q.matrix_world = o.matrix_world.copy(); sc.collection.objects.link(q); q.data.uv_layers.active.name = 'UVMap'; cols.append(q)
    for o in vl.objects: o.select_set(o in cols)
    vl.objects.active = cols[0]; bpy.ops.object.join(); tudo = vl.objects.active
    for M in {m.name: m for m in tudo.data.materials if m and m.name.startswith('krav_casca_')}.values():
        J = tudo.copy(); J.data = tudo.data.copy(); sc.collection.objects.link(J); [o.select_set(o == J) for o in vl.objects]; vl.objects.active = J; assa_uma(J, M, lado, am, qual, pasta)
    me = tudo.data; bpy.data.objects.remove(tudo); bpy.data.meshes.remove(me)


def assa_uma(J, M, lado, am, qual, pasta):
    """as cinco fotos de um material só"""
    import bmesh
    sc = bpy.context.scene; nt = M.node_tree; n = Nos(nt); fim = '_' + M.name[len('krav_casca_'):]
    b = bmesh.new(); b.from_mesh(J.data); den = b.verts.layers.float.get('dentro'); bmesh.ops.delete(b, geom=[f for f in b.faces if J.data.materials[f.material_index] != M or (den and max(v[den] for v in f.verts) > .5)], context='FACES'); uv = b.loops.layers.uv.active
    for f in b.faces:       # parte do escaneamento tem o desenho fora do quadro de 0 a 1 (a imagem se repete): traz para dentro, senão assa vazio
        du, dv = (math.floor(sum(l[uv].uv[i] for l in f.loops) / len(f.loops)) for i in (0, 1))
        if du or dv:
            for l in f.loops: l[uv].uv = (l[uv].uv[0] - du, l[uv].uv[1] - dv)
    print('FOTO', M.name, 'faces', len(b.faces), flush=True); b.to_mesh(J.data); b.free()
    for i in range(len(J.data.materials)): J.data.materials[i] = M
    esconde = [(o, o.hide_render) for o in sc.objects]; [setattr(o, 'hide_render', o != J) for o, _ in esconde]; pix = nt.nodes['pix']; volta = [(e, [l.from_socket for l in e.links], e.default_value) for e in pix.inputs[:2]]
    for e, x in zip(pix.inputs[:2], (.30, 1.)): [nt.links.remove(l) for l in list(e.links)]; e.default_value = x
    saida = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); era = saida.inputs[0].links[0].from_socket; em = n.novo('Emission'); cc = n.novo('CombineColor'); alvo = bpy.data.images.new('_assa', lado, lado, float_buffer=True, is_data=True); ti = n.novo('TexImage', image=alvo); guarda = sc.cycles.samples, sc.render.bake.margin, sc.cycles.use_denoising; sc.render.engine = 'CYCLES'; sc.cycles.samples = am; sc.cycles.use_denoising = False; sc.render.bake.margin = max(4, lado // 512); nt.links.new(em.outputs[0], saida.inputs[0]); nt.nodes.active = ti
    rg = np.random.default_rng(9)
    for nome, que in FOTOS.items():
        muda([J], clareza=float(nome == 'clara'), molhado=0., areia=.35 if nome in ('dados', 'normal') else 0., espiral=float(nome == 'dados'), gasto=.45, mancha=0., mist=(1., 0.), tom=(0, 0, 0), viva=(0, 0, 0), pin=(0, 0, 0), des=(0, 0, 0), r0=(0, 0, 0), r1=(0, 0, 0), l0=(9, 9, 9), lr=0.)
        if len(que) == 1: nt.links.new(nt.nodes['sai_' + que[0]].outputs[0], em.inputs[0])
        else: [nt.links.new(nt.nodes['sai_' + k].outputs[0], cc.inputs[i]) for i, k in enumerate(que)]; nt.links.new(cc.outputs[0], em.inputs[0])
        alvo.generated_color = (0, 0, 0, 0); bpy.ops.object.bake(type='EMIT', target='IMAGE_TEXTURES', use_clear=True, margin=sc.render.bake.margin); a = np.empty(lado * lado * 4, np.float32); alvo.pixels.foreach_get(a); a = a.reshape(-1, 4); cheio = float((np.abs(a[:, :3]).max(1) > 0).mean()); cor = nome in ('escura', 'clara'); v = np.clip(a[:, :3], 0, 1)
        if cor: v = np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-6) ** (1 / 2.4) - .055)
        a[:, :3] = np.clip(v + (rg.random(v.shape, np.float32) - .5) / 255, 0, 1); a[:, 3] = 1; im = bpy.data.images.new('krav_foto_' + nome + fim, lado, lado, alpha=False, is_data=not cor); im.pixels.foreach_set(a.ravel()); arq = f'{pasta}/krav_foto_{nome}{fim}.jpg'; im.file_format = 'JPEG'; im.filepath_raw = arq; im.save(quality=qual); bpy.data.images.remove(im)
        im = bpy.data.images.load(arq); im.name = 'krav_foto_' + nome + fim; im.colorspace_settings.name = 'sRGB' if cor else 'Non-Color'; im.pack(); velho = nt.nodes.get('foto_' + nome); assert cheio > .01 or not len(J.data.polygons), f'foto vazia: {nome}{fim}'
        if velho: nt.nodes.remove(velho)
        x = n.novo('TexImage', image=im); x.name = 'foto_' + nome; nt.nodes.active = ti; print('FOTO', nome + fim, round(os.path.getsize(arq) / 1e6, 1), 'MB, cobre', round(cheio, 2), 'média', np.round(a[:, :3][a[:, :3].max(1) > .01].mean(0), 3), flush=True)
    nt.links.new(era, saida.inputs[0]); [nt.nodes.remove(x) for x in (em, cc, ti)]; bpy.data.images.remove(alvo)
    for e, de, v in volta: e.default_value = v; [nt.links.new(x, e) for x in de]
    [setattr(o, 'hide_render', h) for o, h in esconde if o != J]; me = J.data; bpy.data.objects.remove(J); bpy.data.meshes.remove(me); sc.cycles.samples, sc.render.bake.margin, sc.cycles.use_denoising = guarda


def foto(casca_):
    """o material do plano médio: lê as cinco fotos e só calcula o que muda de bicho para bicho e com a água"""
    nome = casca_.name.replace('krav_casca_', 'krav_foto_')
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    M = bpy.data.materials.new(nome); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); S, V_, X, F, N = n.soma, n.vezes, n.mix, n.faixa, n.nao; T = {k: n.novo('TexImage', image=casca_.node_tree.nodes['foto_' + k].image).outputs[0] for k in FOTOS}; pg, gr, rug = n.separa(T['dados']); campo, laranja, bm = n.separa(T['campos'])
    pinca, pata, memb = n.separa(n.atr('kr_r').outputs['Color'])[:3]; sulco, quina = n.separa(n.atr('kr_a').outputs['Color'])[:2]; a = n.atr('kr_n'); na, nb_, nc = n.separa(a.outputs['Color'])[:3]; nd = a.outputs['Alpha']; clareza, molhado, areia, marca = n.obj4('bicho'); gasto, mancha, mc, ms = n.obj4('sorte')
    g1 = S(V_(n.menos(na, .5), mc), V_(n.menos(nb_, .5), ms), .5); g2 = S(V_(n.menos(nc, .5), mc), V_(n.menos(nd, .5), ms), .5); um = (1., 1., 1.); tom = X(pinca, n.vet('ADD', n.objv('tom'), um), n.vet('ADD', n.objv('pin'), um)); tom = X(laranja, tom, n.vet('ADD', n.objv('viva'), um))
    nuv = F(S(V_(g1, .75), V_(g2, .25)), .36, .64); esc = X(V_(mancha, .55), T['escura'], X(1., T['escura'], X(nuv, (.50, .47, .46), (1.42, 1.34, 1.24)), 'MULTIPLY')); cl = F(S(clareza, V_(n.menos(campo, .5), 8.4, clareza, N(clareza))), .02, .98, suave=False); cor = X(1., X(cl, esc, T['clara']), tom, 'MULTIPLY')
    cor = X(memb, cor, n.atr('kr_cor').outputs['Color']); pg = V_(pg, marca); cor = X(pg, cor, X(1., cor, X(F(pg, .45, 1.), (.43, .255, .030), (.215, .122, .012)), 'MULTIPLY'))
    fica = S(V_(sulco, .55), V_(quina, -.35), V_(n.menos(g1, .5), 1.7), V_(n.menos(g2, .5), 1.0)); tem = F(molhado, 0., .06); umi = V_(F(S(V_(molhado, 1.45), fica), .30, .62), tem); ag = V_(F(S(V_(molhado, 1.22), fica), .62, .90), tem); pp = V_(umi, .36); cor = n.vet('DIVIDE', n.vet('SCALE', cor, esc=N(pp)), n.vet('SUBTRACT', um, n.vet('SCALE', cor, esc=pp)))
    po = V_(F(S(sulco, V_(pata, .10), V_(n.menos(g2, .5), 1.0)), .30, .95), areia, N(V_(umi, .7))); cor = X(V_(po, .72), cor, (.178, .156, .132)); ha = F(areia, 0., .08); b_ = S(V_(bm, 2.7), -1., V_(areia, .55), V_(memb, -2.)); barro = V_(F(b_, .66, .78), ha); filme = V_(F(b_, .44, .78), ha, .46); lama = X(V_(umi, .55), X(g2, (.060, .056, .052), (.160, .146, .127)), (.028, .025, .023)); lama = X(V_(pata, .85), lama, X(1., lama, (.92, .66, .46), 'MULTIPLY')); cor = X(n.conta('MAXIMUM', filme, V_(barro, S(.88, V_(pata, -.20)))), cor, lama); gg = V_(F(gr, .06, .2), ha, N(memb)); cor = X(V_(gg, .95), cor, X(F(gr, .25, 1., suave=False), (.032, .031, .032), (.42, .38, .32)))
    rug = n.mixf(po, rug, .92); rug = n.mixf(umi, rug, .40); rug = n.mixf(barro, rug, n.mixf(umi, .94, .50)); nm = n.novo('NormalMap', space='OBJECT'); n.poe(nm.inputs['Color'], T['normal']); nn = n.vet('NORMALIZE', X(memb, nm.outputs[0], n.novo('NewGeometry').outputs['Normal'])); rug = n.mixf(memb, rug, .6); s = n.novo('BsdfPrincipled'); I = s.inputs
    for k, v in (('Base Color', cor), ('Roughness', rug), ('IOR', 1.52), ('Specular IOR Level', S(.5, V_(pinca, -.10), V_(pata, -.18), V_(pg, -.14), V_(ag, -.2))), ('Normal', nn), ('Coat Weight', V_(ag, .92, N(V_(barro, N(V_(ag, .5)))))), ('Coat Roughness', .10), ('Coat IOR', 1.33)): n.poe(I[k], v)
    d = n.novo('BsdfDiffuse'); n.poe(d.inputs[0], n.atr('kr_cor').outputs['Color']); m = n.novo('MixShader'); l = n.novo('LightPath'); n.poe(m.inputs[0], n.conta('MAXIMUM', l.outputs['Is Camera Ray'], l.outputs['Is Transmission Ray'])); n.poe(m.inputs[1], d.outputs[0]); n.poe(m.inputs[2], s.outputs[0]); o = n.novo('OutputMaterial'); n.poe(o.inputs[0], m.outputs[0]); return M


def membrana(cor_atr=None):
    """couro das juntas, para malha que não tem foto. cor_atr: cor por ponto herdada da casca vizinha; UV em milímetros, com U ao longo da beira"""
    nome = 'krav_membrana' + ('_' + cor_atr if cor_atr else '')
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    M = bpy.data.materials.new(nome); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); p0 = n.atr('pos_corpo').outputs['Vector']; mm = n.vet('SCALE', p0, esc=1000.); _, molhado, areia, _ = n.obj4('bicho')
    g = n.ruido(mm, 2.6, 2., .5); uv = n.novo('UVMap', uv_map='UVMap').outputs[0]; uvs = n.novo('SeparateXYZ'); n.poe(uvs.inputs[0], uv); gm = n.ruido(mm, .62, 3., .6); gf = n.ruido(mm, .17, 2., .55); prega = n.ruido(n.vet('MULTIPLY', uv, (.16, 1., 1.)), .95, 2., .5, .6)      # couro: poro fino, grão médio e prega rasa ao longo da beira
    fundo = n.faixa(uvs.outputs[1], .5, 3.4) if cor_atr else 0.; clara = n.mix(g, (.40, .300, .200), (.56, .450, .320))
    cor = n.mix(1., n.atr(cor_atr).outputs['Color'], n.mix(g, (.86, .84, .82), (1.10, 1.10, 1.10)), 'MULTIPLY') if cor_atr else clara; cor = n.mix(1., cor, n.mix(n.faixa(gm, .30, .70), (.80, .76, .71), (1.07, 1.06, 1.05)), 'MULTIPLY'); cor = n.mix(n.vezes(fundo, .5), cor, n.mix(1., cor, (.45, .36, .30), 'MULTIPLY')); po = n.vezes(areia, n.faixa(g, .56, .72), n.nao(molhado), .45); cor = n.mix(po, cor, (.160, .145, .125)); cor = n.mix(n.vezes(molhado, .45), cor, n.mix(1., cor, (.5, .46, .42), 'MULTIPLY'))
    b = n.novo('Bump'); n.poe(b.inputs['Distance'], 1.); n.poe(b.inputs['Strength'], 1.); n.poe(b.inputs['Height'], n.soma(n.vezes(g, 7e-5), n.vezes(prega, 9e-5), n.vezes(gm, 6e-5), n.vezes(gf, 1.6e-5))); s = n.novo('BsdfPrincipled', subsurface_method='RANDOM_WALK'); I = s.inputs
    for k, v in (('Base Color', cor), ('Roughness', n.mixf(molhado, n.faixa(gm, .25, .75, .62, .46), .22)), ('Normal', b.outputs[0]), ('Subsurface Weight', n.vezes(n.nao(po), n.nao(n.vezes(fundo, .6)), .45)), ('Subsurface Radius', (1., .58, .34)), ('Subsurface Scale', .0008)): n.poe(I[k], v)
    o = n.novo('OutputMaterial'); n.poe(o.inputs[0], s.outputs[0]); return M


def simples(nome, cor_atr, rug, spec=.5, sss=0.):
    """material das miudezas: a cor vem de cada ponto"""
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    M = bpy.data.materials.new(nome); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); s = n.novo('BsdfPrincipled'); n.poe(s.inputs['Base Color'], n.atr(cor_atr).outputs['Color']); n.poe(s.inputs['Roughness'], rug); n.poe(s.inputs['Specular IOR Level'], spec); n.poe(s.inputs['Subsurface Weight'], sss); n.poe(s.inputs['Subsurface Scale'], .0006); o = n.novo('OutputMaterial'); n.poe(o.inputs[0], s.outputs[0]); return M


# ======================================================================= leitura do corpo
def lista(pecas): return list(pecas.values()) if isinstance(pecas, dict) else list(pecas)


def nome_de(o):
    """nome da peça no contrato, com ou sem prefixo do bicho"""
    return o.get('peca') or o.name.split(':')[-1].split('@')[0].split('.')[0]


def imagem_do(m):
    """a foto do escaneamento que um material usa, se usar"""
    if not m or not m.use_nodes: return None
    return next((x.image for x in m.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image and not x.image.name.startswith(('krav_espiral', 'krav_foto_'))), None)


class Corpo:
    """todas as peças numa lista só de pontos, soldada por posição, na pose de repouso"""
    def __init__(s, pecas):
        s.obj = [o for o in lista(pecas) if o.type == 'MESH' and len(o.data.polygons)]; P, T, U, I, s.fatia = [], [], [], [], []; s.ims = []; base = 0
        for o in s.obj:
            me = o.data; me.calc_loop_triangles(); k, t = len(me.vertices), len(me.loop_triangles); co = np.empty(k * 3, np.float32); me.vertices.foreach_get('co', co); M = np.array(o.matrix_world); pc = le_atr(o, 'pos_corpo', 3) if 'pos_corpo' in me.attributes else None; P.append(pc.astype(float) if pc is not None else co.reshape(-1, 3).astype(float) @ M[:3, :3].T + M[:3, 3])
            tr = np.empty(t * 3, np.int32); me.loop_triangles.foreach_get('vertices', tr); lo = np.empty(t * 3, np.int32); me.loop_triangles.foreach_get('loops', lo); mi = np.empty(t, np.int32); me.loop_triangles.foreach_get('material_index', mi); uv = np.zeros(len(me.loops) * 2, np.float32)
            if me.uv_layers: me.uv_layers.active.data.foreach_get('uv', uv)
            qual = []
            for m in me.materials:
                i = imagem_do(m)
                if i and i not in s.ims: s.ims.append(i)
                qual.append(s.ims.index(i) if i else -1)
            T.append(tr.reshape(-1, 3) + base); U.append(uv.reshape(-1, 2)[lo].reshape(-1, 3, 2)); I.append(np.array(qual or [-1])[np.minimum(mi, max(0, len(qual) - 1))]); s.fatia.append(slice(base, base + k)); base += k
        s.P, s.T, s.U, s.I = (np.concatenate(x) for x in (P, T, U, I)); _, um, s.volta = np.unique(np.round(s.P / 2e-6).astype(np.int64), axis=0, return_index=True, return_inverse=True); s.volta = s.volta.reshape(-1); s.p = s.P[um]; s.t = s.volta[s.T]; s.n = len(s.p)
        a, b = s.t[:, [0, 1, 2]].ravel(), s.t[:, [1, 2, 0]].ravel(); s.a, s.b = np.concatenate([a, b]), np.concatenate([b, a]); s.g = np.maximum(1, np.bincount(s.a, minlength=s.n)); s.aresta = float(np.median(np.linalg.norm(s.p[a] - s.p[b], axis=1)))
        c = np.cross(s.p[s.t[:, 1]] - s.p[s.t[:, 0]], s.p[s.t[:, 2]] - s.p[s.t[:, 0]]); s.area = np.linalg.norm(c, axis=1) / 2; N = np.stack([sum(np.bincount(s.t[:, k], c[:, d], s.n) for k in range(3)) for d in range(3)], 1); s.nor = N / np.maximum(1e-20, np.linalg.norm(N, axis=1, keepdims=True))

    def viz(s, v): return np.stack([np.bincount(s.a, v[s.b, k], s.n) for k in range(v.shape[1])], 1) / s.g[:, None]

    def alisa(s, v, raio, peso=None):
        """média em volta, com raio em metros, andando pela malha"""
        um = v.ndim == 1; v = (v[:, None] if um else v).astype(float); k = max(1, int(round((raio / s.aresta) ** 2 / .7)))
        if peso is not None:
            w = peso.astype(float)[:, None]; v = v * w
            for _ in range(k): v = .3 * v + .7 * s.viz(v); w = .3 * w + .7 * s.viz(w)
            v = v / np.maximum(w, 1e-6)
        else:
            for _ in range(k): v = .3 * v + .7 * s.viz(v)
        return v[:, 0] if um else v

    def cor_da_foto(s):
        """cor linear por ponto, e se o ponto tem foto"""
        R = np.zeros((s.n, 3)); W = np.zeros(s.n)
        for k, i in enumerate(s.ims):
            m = s.I == k; W_, H_ = i.size; px = np.empty(W_ * H_ * 4, np.float32); i.pixels.foreach_get(px); px = px.reshape(H_, W_, 4); u = (s.U[m] * .4 + s.U[m].mean(1, keepdims=True) * .6).reshape(-1, 2) % 1; q = px[np.minimum((u[:, 1] * H_).astype(int), H_ - 1), np.minimum((u[:, 0] * W_).astype(int), W_ - 1), :3].astype(float); del px
            q = np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4); j = s.t[m].ravel(); R += np.stack([np.bincount(j, q[:, c], s.n) for c in range(3)], 1); W += np.bincount(j, minlength=s.n)
        return R / np.maximum(1, W)[:, None], W > 0

    def grava(s, nome, v, tipo):
        """leva um valor por ponto soldado de volta para cada peça"""
        campo = {'FLOAT': 'value', 'FLOAT_VECTOR': 'vector', 'FLOAT_COLOR': 'color'}[tipo]; w = v[s.volta].astype(np.float32)
        for o, f in zip(s.obj, s.fatia):
            at = o.data.attributes; x = at.get(nome)
            if x: at.remove(x)
            at.new(nome, tipo, 'POINT').data.foreach_set(campo, w[f].ravel())


def assa_ao(s, perto=.0016, longe=.008, dentro=.0024):
    """sombra de canto de perto e de longe, e finura (o raio que entra e sai do outro lado), por ponto, feita pelo próprio Cycles"""
    sc = bpy.context.scene; M = bpy.data.materials.new('_ao'); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); e = n.novo('Emission'); c = n.novo('CombineColor')
    for k, (d, den) in enumerate(((perto, 0), (dentro, 1), (longe, 0))): x = n.novo('AmbientOcclusion', samples=24, inside=bool(den), only_local=False); n.poe(x.inputs['Distance'], d); n.poe(c.inputs[k], x.outputs['AO'])
    n.poe(e.inputs[0], c.outputs[0]); o = n.novo('OutputMaterial'); n.poe(o.inputs[0], e.outputs[0]); guarda = []
    for ob in bpy.context.view_layer.objects: ob.select_set(False)
    for ob in s.obj:
        me = ob.data; guarda.append([m for m in me.materials]); at = me.color_attributes.new('_ao', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at; ob.select_set(True)
        for k in range(len(me.materials)): me.materials[k] = M
        if not len(me.materials): me.materials.append(M)
    bpy.context.view_layer.objects.active = s.obj[0]; sc.render.engine = 'CYCLES'; am = sc.cycles.samples; sc.cycles.samples = 1; bpy.ops.object.bake(type='EMIT', target='VERTEX_COLORS'); sc.cycles.samples = am; R = np.zeros((s.n, 3)); W = np.zeros(s.n)
    for ob, f, g in zip(s.obj, s.fatia, guarda):
        me = ob.data; at = me.color_attributes['_ao']; a = np.empty(len(me.vertices) * 4, np.float32); at.data.foreach_get('color', a); a = a.reshape(-1, 4)[:, :3]; j = s.volta[f]; R += np.stack([np.bincount(j, a[:, k], s.n) for k in range(3)], 1); W += np.bincount(j, minlength=s.n); me.color_attributes.remove(at)
        for k, m in enumerate(g): me.materials[k] = m
    bpy.data.materials.remove(M); return (R / np.maximum(1, W)[:, None]).T


def nuvens(mm, tam, oitavas, rg, estica=None):
    """mancha ao acaso feita de ondas, média .5 e desvio .125; estica = eixo ao longo do qual ela corre comprida"""
    r = np.zeros(len(mm), np.float32); pe = 0.
    for o in range(oitavas):
        k = rg.standard_normal((44, 3)); k /= np.linalg.norm(k, axis=1, keepdims=True); k *= (2 * math.pi / (1.8 * tam / 2 ** o * rg.uniform(.7, 1.45, 44)))[:, None]
        if estica is not None: e = np.array(estica, float); k -= .93 * (k @ e)[:, None] * e
        f = rg.uniform(0, 2 * math.pi, 44); w = .55 ** o; pe += w * w
        for q, a in zip(k.astype(np.float32), f): r += np.cos(mm @ q + np.float32(a)) * np.float32(w * math.sqrt(2 / 44))
    return np.clip(.5 + .125 * r / math.sqrt(pe), 0, 1).astype(float)


def regiao_por_nome(s):
    """peso de região a partir do nome da peça"""
    R = {k: np.zeros(len(s.P)) for k in ('pinca', 'pata', 'memb', 'corpo')}
    for o, f in zip(s.obj, s.fatia): n = nome_de(o); R['pinca' if n.startswith('pinca') else 'pata' if n.startswith('pata') else 'memb' if n.startswith('dobra') else 'corpo'][f] = 1
    w = np.maximum(1, np.bincount(s.volta, minlength=s.n)); return {k: np.bincount(s.volta, v, s.n) / w for k, v in R.items()}


def pontas_do_esqueleto(esq):
    """as pontas que o krav_esqueleto.json traz, mais a do dedo que não abre: o ponto da palma mais longe do punho"""
    def f(s):
        r = []
        for n, p in esq['pecas'].items():
            if p.get('ponta') and n.startswith('pata'): r.append((p['ponta'], .0105, 'pata'))
            if p.get('ponta') and n.startswith('pinca'): r.append((p['ponta'], .0085, 'pinca'))
        for n, p in esq['pecas'].items():
            if p.get('ponta_fixa'): r.append((p['ponta_fixa'], .0085, 'pinca'))
        for o, k in zip(s.obj, s.fatia):
            n = nome_de(o)
            if n.startswith('pinca') and n.endswith('palma') and n in esq['pecas'] and not esq['pecas'][n].get('ponta_fixa'): q = s.P[k]; r.append((q[np.linalg.norm(q - np.array(esq['pecas'][n]['pivo']), axis=1).argmax()], .0085, 'pinca'))
        return r
    return f


def juntas_do_esqueleto(esq):
    """onde as patas dobram"""
    return [p['pivo'] for n, p in esq['pecas'].items() if n.startswith('pata') and p.get('pivo')]


def palma_do_nome(s, lado='E', raio=.0135):
    """onde cai a espiral: o meio da face de fora da palma"""
    for o, k in zip(s.obj, s.fatia):
        if nome_de(o) == 'pinca_%s_palma' % lado: q, j = s.P[k], s.volta[k]; f = np.array((1. if lado == 'E' else -1., 0, 0)); m = s.nor[j] @ f > .75; c = q[m].mean(0) if m.any() else q.mean(0); i = np.linalg.norm(q - c, axis=1).argmin(); return q[i], f, (0, -.39, .92), raio


def lima(s, cima):
    """o tufo de pelo do escaneamento virou aba e dente nas duas margens do sulco do meio do dorso: só ali a casca é refeita esticada entre o que está bom em volta"""
    d = np.array(cima, float) / np.linalg.norm(cima); nl = s.alisa(s.nor, .0055); nl /= np.maximum(1e-9, np.linalg.norm(nl, axis=1, keepdims=True))
    x, y, z = (s.p * 1000).T; sulco = (np.abs(x + .05) < 3.9) & (y > -28.4) & (y < -8.8) & (z > 4.) & (nl @ d > -.1); m = sulco; n_ = int(m.sum()); dp = np.zeros_like(s.p); X = s.p.copy(); e = m[s.a]; ia = np.cumsum(m) - 1; i, j = ia[s.a[e]], s.b[e]
    for _ in range(900 if n_ >= 20 else 0): v = X[j]; X[m] = np.stack([np.bincount(i, v[:, k], n_) for k in range(3)], 1) / s.g[m][:, None]
    fundo = np.exp(-((x + .05) / 1.5) ** 2) * np.clip((y + 28.4) / 3, 0, 1) * np.clip((-8.8 - y) / 5, 0, 1) * sulco; X -= fundo[:, None] * .00045 * nl      # o sulco continua sendo sulco
    dp = X - s.p
    if n_ < 20: return 0
    for o, f in zip(s.obj, s.fatia):
        v = dp[s.volta[f]]
        if not np.abs(v).max() > 1e-6: continue
        me = o.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) + v @ np.linalg.inv(np.array(o.matrix_world)[:3, :3]).T; me.vertices.foreach_set('co', co.astype(np.float32).ravel()); me.update()
    s.p = s.p + dp; s.P = s.P + dp[s.volta]; c = np.cross(s.p[s.t[:, 1]] - s.p[s.t[:, 0]], s.p[s.t[:, 2]] - s.p[s.t[:, 0]]); s.area = np.linalg.norm(c, axis=1) / 2; N = np.stack([sum(np.bincount(s.t[:, k], c[:, e], s.n) for k in range(3)) for e in range(3)], 1); s.nor = N / np.maximum(1e-20, np.linalg.norm(N, axis=1, keepdims=True)); return n_


def prepara(pecas, regiao=None, pontas=None, cima=(0, 0, 1), prumo=(0, -.39, .92), palma=None, juntas=None):
    """regiao: função (Corpo) -> pesos por ponto, quando as peças não têm nome. pontas: lista de (ponto, comprimento escuro, 'pata' ou 'pinca'), ou função (Corpo) que a devolve. cima: para onde o dorso olha. prumo: o alto de verdade com o bicho de frente levantada. palma: (centro, para fora, para cima, raio) da espiral. juntas: pontos das juntas das patas, onde a casca escurece"""
    tira_pelo(pecas); s = Corpo(pecas); print('PELE: pontos', len(s.P), 'soldados', s.n, 'triângulos', len(s.T), 'aresta', round(s.aresta * 1000, 3), 'mm', flush=True); pontas = pontas(s) if callable(pontas) else pontas; R = (regiao or regiao_por_nome)(s); R = {k: np.clip(s.alisa(v, .0006), 0, 1) for k, v in R.items()}; D = np.concatenate([le_atr(o, 'dentro', 1) for o in s.obj]); D = np.clip(np.bincount(s.volta, D, s.n) / np.maximum(1, np.bincount(s.volta, minlength=s.n)), 0, 1) * (R['pinca'] + R['pata'] > .5)
    for k in ('pinca', 'pata'): R[k] = R[k] * (1 - D)      # a parede de dentro do encaixe não é casca: fica com a cor que o CORPO escolheu, sem sujeira nem sombra por cima
    R['memb'] = np.maximum(R['memb'], D); dentro_ = D; print('PELE: dentes limados no dorso', lima(s, cima), 'pontos', flush=True)
    ao, den, aol = assa_ao(s); oco = s.p - s.alisa(s.p, .0013); curva = (oco * s.nor).sum(1) / .00016; curva = s.alisa(curva, .0004); sulco = np.clip(np.maximum((1 - ao) * 1.5 - .12, -curva * 1.2 - .08), 0, 1); curva -= .9 * s.alisa(curva, .0035); quina = np.clip(curva * 1.5 - .16, 0, 1) * np.clip(ao * 1.6 - .6, 0, 1); fina = np.clip((1 - s.alisa(den, .0008)) * 1.35 - .15, 0, 1)
    # ---------- cor: separa o que é pigmento do que é luz da foto
    c0, tem = s.cor_da_foto(); vivo = tem & (c0.max(1) > .0045); vivo = s.alisa(vivo.astype(float), .0005) > .72; med = s.alisa(c0, .0012, vivo); falta = s.alisa(vivo.astype(float), .0012) < .30; cheio = ~falta; x = np.where(falta[:, None], 0, med); w = cheio.astype(float)[:, None]
    for _ in range(900):
        if w.min() > 0: break
        sx, sw = s.viz(x * w), s.viz(w); m = (w[:, 0] == 0) & (sw[:, 0] > 0); x[m] = sx[m] / sw[m]; w[m] = 1
    y = x.copy()
    for _ in range(60): y = np.where(falta[:, None], s.viz(y), x)
    med = np.maximum(y, .0008); buraco = np.clip(s.alisa(1 - vivo.astype(float), .0005), 0, 1); nl = s.alisa(s.nor, .004); nl /= np.maximum(1e-9, np.linalg.norm(nl, axis=1, keepdims=True)); d = np.array(cima, float); d /= np.linalg.norm(d)
    casco = np.clip((nl @ d - .10) / .30, 0, 1) * R['corpo']; casco = np.clip(s.alisa(casco, .0012), 0, 1); pr = np.array(prumo, float) / np.linalg.norm(prumo); barriga = np.clip((-(nl @ pr) - .45) / .35, 0, 1) * np.maximum(R['corpo'], .6 * R['pata'])
    # véu: no dorso o azul sobe junto com a luz da foto; tira o que passa da proporção do próprio pigmento
    az = med[:, 2] / np.maximum(med[:, 0], 1e-4); m = casco > .9; b0 = float(np.percentile(az[m], 22)) if m.sum() > 100 else .4; veu = np.clip((med[:, 2] - b0 * med[:, 0]) / (VEU[2] - b0 * VEU[0]), 0, None) * .42 * casco; veu = np.minimum(s.alisa(veu, .0025), .8 * med.min(1)); lim = np.maximum(med - veu[:, None] * np.array(VEU), .12 * med)
    # sombra de canto gravada: devolve parte; estouro da foto: baixa para marfim; pinça clara do ano 0
    lim = lim * (np.clip(.35 + .65 * (.5 * ao + .5 * aol), .45, 1) ** -.55)[:, None]; L = lim @ LUM; L2 = np.where(L > .42, .42 + (L - .42) * .36, L); lim = lim * (L2 / np.maximum(L, 1e-5))[:, None]; k = np.clip((L - .55) / .35, 0, 1)[:, None] * .75; lim = lim * (1 - k) + k * L2[:, None] * np.array([1.11, .985, .815])
    L = lim @ LUM; q = np.clip((L - .10) / .16, 0, 1) * R['pinca']; L = L * (1 + .16 * q); L = np.where(L > .17, .17 + (L - .17) * .44, L); lim = lim * (L / np.maximum(lim @ LUM, 1e-5))[:, None]; q = .60 * q[:, None]; lim = lim * (1 - q) + q * L[:, None] * np.array([1.15, .98, .71])
    # cor local viva, como no bicho vivo: laranja na borda e nas juntas, violeta no rosto, no alto da pinça e atrás, ponto amarelado no dorso
    rn = np.random.default_rng(23); mm = (s.p * 1000).astype(np.float32); az = lim[:, 2] / np.maximum(lim[:, 0], 1e-4); L = (lim @ LUM)[:, None]; lar = np.clip((.44 - az) / .24, 0, 1) * np.clip((lim[:, 0] - .05) / .10, 0, 1); vio = np.clip((az - .66) / .26, 0, 1); lim = np.maximum(L + (lim - L) * (1 + .42 * lar + .85 * vio)[:, None], .0015)
    t = np.clip((nuvens(mm, 11., 2, rn) - .5) * 4.5, -1, 1) * R['pinca'] * .72; lim = lim * (1 + np.maximum(t, 0)[:, None] * np.array([.16, .02, -.34]) + np.maximum(-t, 0)[:, None] * np.array([-.14, -.06, .16]))
    Ld = lim @ LUM; pa = np.clip((Ld / np.maximum(s.alisa(Ld, .0045), 1e-4) - 1.45) / .7, 0, 1) * casco * .8; lim = lim * (1 - pa[:, None]) + pa[:, None] * Ld[:, None] * np.array([1.30, .98, .46])
    fosco = np.clip(1.15 * (1 - aol) - .10, 0, 1) ** 1.2 * np.maximum(R['pinca'], .6 * R['pata']); lim = lim * (1 - fosco[:, None] * np.array([.30, .46, .66]))
    # ponta: escurece nos últimos milímetros de cada unha; a areia gruda do chão para cima
    ponta = np.zeros(s.n); suja = np.zeros(s.n); dedo = np.zeros(s.n); dp = np.full(s.n, 9.)
    for P_, comp, de in (pontas or []):
        dd = np.linalg.norm(s.p - np.array(P_), axis=1); ponta = np.maximum(ponta, np.clip(1 - dd / comp, 0, 1) * R[de])
        if de == 'pata': suja = np.maximum(suja, np.clip(1.12 - dd / .034, 0, 1) * R['pata'])
        else: dedo = np.maximum(dedo, np.clip(1.5 - dd / .016, 0, 1) * R['pinca']); dp = np.minimum(dp, dd)
    base = np.exp(-((dp - .0205) / .0050) ** 2) * R['pinca']        # onde os dedos nascem junta sujeira
    suja = np.clip(suja + .55 * dedo * np.clip(1 - s.nor @ pr, 0, 1) + .55 * base + .40 * barriga, 0, 1); rn = np.random.default_rng(11); nuv = np.stack([nuvens(mm, 7., 3, rn), nuvens(mm, 7., 3, rn), nuvens(mm, 2.4, 2, rn), nuvens(mm, 2.4, 2, rn)], 1); veio = nuvens(mm, 1.5, 2, rn, estica=pr)
    lon = np.clip(dp / .030, 0, 1) if len(pontas or []) else np.ones(s.n); lim = lim * (1 - (R['pinca'] * (1 - lon) * .8)[:, None] * np.array([.12, .22, .40]))        # o dedo amarela para a ponta
    # pata parda e suja, perto do tom do dorso: a de trás mais escura, junta escura, só a ponta clara
    dq = np.full(s.n, 9.)
    for P_, _, de in (pontas or []):
        if de == 'pata': dq = np.minimum(dq, np.linalg.norm(s.p - np.array(P_), axis=1))
    jun = np.zeros(s.n)
    for P_ in (juntas or []): jun = np.maximum(jun, np.exp(-(np.linalg.norm(s.p - np.array(P_), axis=1) / .0034) ** 2))
    tras = np.ones(len(s.P))
    for o, f in zip(s.obj, s.fatia):
        k = nome_de(o)
        if k.startswith('pata_') and k[6:7].isdigit(): tras[f] = {1: 1.08, 2: .92, 3: .74, 4: .60}.get(int(k[6]), 1.)
    tras = s.alisa(np.bincount(s.volta, tras, s.n) / np.maximum(1, np.bincount(s.volta, minlength=s.n)), .0006); m = (R['pata'] > .9) & (buraco < .1) & (dq > .012)
    if m.any():
        cp = np.median(lim[m], axis=0); alvo = np.array([.080, .049, .029]); clara = np.clip(1.15 - dq / .0085, 0, 1); man = np.clip((nuvens(mm, 5.5, 3, rn) - .5) * 4.2, -1, 1); forca = (R['pata'] * (1 - .55 * clara))[:, None]; print('PELE: pata', np.round(cp, 3), '->', alvo, 'dorso', np.round(np.median(lim[casco > .9], axis=0), 3) if (casco > .9).any() else '-', flush=True)
        lim = lim * np.exp(np.log(alvo / cp) * forca) * (1 - R['pata'] * (1 - tras * (1 - .45 * jun) * (1 + .34 * man)) * (1 - .6 * clara))[:, None]; L = lim @ LUM; L2 = np.where(L > .11, .11 + (L - .11) * .45, L); q = (R['pata'] * (1 - clara))[:, None]; lim = lim * (1 - q + q * (L2 / np.maximum(L, 1e-5))[:, None])
    # pinta de pigmento: muita no alto da pinça e no rosto, pouca embaixo e no dedo
    L = lim @ LUM; frio = np.clip((lim[:, 2] / np.maximum(lim[:, 0], 1e-4) - .55) / .30, 0, 1); nu = np.clip((nuvens(mm, 9., 3, rn) - .5) * 5, -1, 1); pinta = R['pinca'] * np.clip(.20 + .30 * frio + .20 * nu + .18 * (s.nor @ pr), .03, .75) * (.30 + .70 * lon) + R['pata'] * np.clip(.22 + .16 * nu, .05, .5) + R['corpo'] * (1 - casco) * .22 + casco * .06
    esp = np.zeros((s.n, 3)); palma = palma(s) if callable(palma) else palma
    if palma is not None:
        ce, fora, alto, raio = (np.array(v, float) for v in palma); fora /= np.linalg.norm(fora); alto = alto - fora * (alto @ fora); alto /= np.linalg.norm(alto); lado = np.cross(alto, fora); r_ = s.p - ce; h = r_ @ fora; ok = (np.abs(h) < .014) & (s.nor @ fora > .15) & (np.linalg.norm(r_, axis=1) < float(raio) * 2.2) & (R['pinca'] > .5)
        u, v = r_ @ lado, r_ @ alto; rr = np.hypot(u, v); est = np.where(rr > 1e-9, np.sqrt(rr ** 2 + np.minimum(h, 0) ** 2) / np.maximum(rr, 1e-9), 1); esp = np.stack([u * est / float(raio), v * est / float(raio), np.clip(s.alisa(ok.astype(float), .0005), 0, 1)], 1)
    lim = lim * (1 - dentro_[:, None]) + c0 * dentro_[:, None]; buraco = np.maximum(buraco, dentro_); sulco, quina, suja, pinta, ponta, veu, barriga, dedo = (v * (1 - dentro_) for v in (sulco, quina, suja, pinta, ponta, veu, barriga, dedo))
    if (dentro_ > .9).any(): print('PELE: parede de dentro', int((dentro_ > .9).sum()), 'pontos, cor', np.round(np.median(lim[dentro_ > .9], axis=0), 3), flush=True)
    s.grava('pos_corpo', s.p, 'FLOAT_VECTOR'); s.grava('kr_a', np.stack([sulco, quina, fina, ponta], 1), 'FLOAT_COLOR'); s.grava('kr_r', np.stack([R['pinca'], R['pata'], R['memb'], barriga], 1), 'FLOAT_COLOR'); s.grava('kr_m', np.stack([casco, suja, veio, dedo], 1), 'FLOAT_COLOR'); s.grava('kr_n', nuv, 'FLOAT_COLOR'); s.grava('kr_cor', np.concatenate([lim, buraco[:, None]], 1), 'FLOAT_COLOR'); s.grava('kr_med', np.concatenate([med, veu[:, None]], 1), 'FLOAT_COLOR'); s.grava('kr_e', np.concatenate([esp, pinta[:, None]], 1), 'FLOAT_COLOR')
    for o in s.obj: o.data['kr_pronto'] = 1
    print('PELE: véu médio no dorso', round(float(veu[m].mean()), 4) if m.any() else 0, 'azul/vermelho de referência', round(b0, 3), 'sem foto', round(float((buraco > .5).mean()), 4), 'dorso', int(m.sum()), flush=True); return s


# ======================================================================= miudezas presas à casca
def pontos_na_pele(o, peso, n, rg):
    """sorteia n pontos na peça, com a chance dada por ponto da malha; devolve posição e normal no espaço da peça"""
    me = o.data; me.calc_loop_triangles(); k = len(me.vertices); co = np.empty(k * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(k * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3)
    w = np.linalg.norm(np.cross(co[t[:, 1]] - co[t[:, 0]], co[t[:, 2]] - co[t[:, 0]]), axis=1) * peso[t].mean(1); tot = w.sum()
    if tot <= 0 or n < 1: return np.zeros((0, 3)), np.zeros((0, 3)), 0.
    i = t[np.minimum(np.searchsorted(np.cumsum(w), rg.random(n) * tot), len(t) - 1)]; u = np.sqrt(rg.random(n)); v = rg.random(n); b = np.stack([1 - u, u * (1 - v), u * v], 1); P = (co[i] * b[..., None]).sum(1); N = (no[i] * b[..., None]).sum(1); return P, N / np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True)), tot / 2


def le_atr(o, nome, k):
    at = o.data.attributes.get(nome); v = np.zeros(len(o.data.vertices) * k, np.float32)
    if at: at.data.foreach_get({1: 'value', 3: 'vector', 4: 'color'}[k], v)
    return v.reshape(-1, k) if k > 1 else v


def malha(nome, V, F, cor, mat, pai, liso=True):
    """objeto preso à peça, sem deslocamento: coordenadas já no espaço dela"""
    me = bpy.data.meshes.new(nome); lados = F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, lados, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.full(len(F), liso)); me.update(calc_edges=True)
    me.attributes.new('tom', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([cor, np.ones((len(cor), 1))], 1).astype(np.float32).ravel()); me.materials.append(mat); o = bpy.data.objects.new(nome, me); o.parent = pai; col = pai.users_collection[0] if pai.users_collection else bpy.context.scene.collection; col.objects.link(o); return o


def base_em(N, rg):
    """dois eixos ao acaso, perpendiculares a cada normal"""
    a = rg.standard_normal(N.shape); a -= (a * N).sum(1, keepdims=True) * N; a /= np.maximum(1e-9, np.linalg.norm(a, axis=1, keepdims=True)); return a, np.cross(N, a)


f_ = (1 + 5 ** .5) / 2; ICO = np.array([(-1, f_, 0), (1, f_, 0), (-1, -f_, 0), (1, -f_, 0), (0, -1, f_), (0, 1, f_), (0, -1, -f_), (0, 1, -f_), (f_, 0, -1), (f_, 0, 1), (-f_, 0, -1), (-f_, 0, 1)]) / math.hypot(1, f_)
ICOF = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
MINERAL = np.array([(.050, .047, .047), (.120, .102, .086), (.205, .168, .120), (.330, .275, .190), (.620, .560, .480)]); CHANCE = np.array([.30, .26, .18, .13, .13])


_r = np.random.default_rng(5); ONDAS = [(_r.normal(0, e, 3), _r.uniform(0, 6.28)) for e in (.35, .5, .7, .9, 1.2, 1.5, 1.9, 2.4)]


def graos(pecas, areia, rg, maximo=(8000, 56000)):
    """grão de areia de verdade grudado: patas, sulco e barriga; na pinça em toda parte, mais na ponta, na base do dedo e embaixo, quase nada em volta da marca"""
    fora = []; K = []; pr = np.array((0, -.39, .92))
    for o in lista(pecas):
        a, r, m, e = (le_atr(o, k, 4) for k in ('kr_a', 'kr_r', 'kr_m', 'kr_e')); q = le_atr(o, 'pos_corpo', 3) * 1000; no = np.empty(len(a) * 3, np.float32); o.data.vertices.foreach_get('normal', no); baixo = np.clip(-(no.reshape(-1, 3) @ pr), 0, 1); monte = np.clip(sum(np.sin(q @ k + f) for k, f in ONDAS) / 3.2, 0, 1) ** 2
        corpo = (a[:, 3] ** 1.3 * np.maximum(r[:, 1], .55) + np.clip(a[:, 0] * 1.5 - .45, 0, 1) * .55 + r[:, 3] * .10 + r[:, 1] * (.09 + .22 * m[:, 1]) + .016) * (.06 + monte) * (1 - r[:, 0])
        marca = (o['kr_bicho'][3] if 'kr_bicho' in o else 0) * e[:, 2] * np.clip((1.55 - np.hypot(e[:, 0], e[:, 1])) / .3, 0, 1); pinca = r[:, 0] * (.045 + 1.5 * a[:, 3] ** .8 + 1.9 * np.clip(m[:, 1] - .12, 0, 1) + .16 * baixo + .55 * np.clip(a[:, 0] * 1.5 - .3, 0, 1)) * (.35 + monte) * (1 - .92 * marca); K.append([(w, pontos_na_pele(o, w, 1, np.random.default_rng(0))[2]) for w in (corpo, pinca)])
    tot = [max(1e-12, sum(k[i][1] for k in K)) for i in (0, 1)]; grupo = [(o, k[i][0], maximo[i] * areia * k[i][1] / tot[i], i) for o, k in zip(lista(pecas), K) for i in (0, 1)]
    for o, w, n, i_ in grupo:
        n = int(round(n))
        if n < 3: continue
        P, N, _ = pontos_na_pele(o, w, n, rg); A, B = base_em(N, rg); sobe = np.zeros(n)
        if i_:      # dois terços em montinho: sorteia o meio, espalha em volta e empilha no centro
            k = max(1, n // 24); C, NC, _ = pontos_na_pele(o, w, k, rg); rc = np.clip(np.exp(rg.normal(math.log(.00034), .45, k)), .00014, .0009); j = rg.choice(k, n, p=rc ** 2 / (rc ** 2).sum()); em = rg.random(n) < .68; AC, BC = base_em(NC, rg); u = rg.normal(0, 1, (n, 2)) * rc[j][:, None]; h = np.exp(-(u ** 2).sum(1) / rc[j] ** 2) * rc[j] * .55 * rg.random(n); P = np.where(em[:, None], C[j] + AC[j] * u[:, :1] + BC[j] * u[:, 1:], P); N = np.where(em[:, None], NC[j], N); sobe = np.where(em, h, 0); A, B = base_em(N, rg)
        tam = np.clip(np.exp(rg.normal(math.log((.00017, .00013)[i_]), (.42, .50)[i_], n)), .00006, .00046); e = tam[:, None] * rg.uniform(.65, 1.15, (n, 3)); giro = rg.normal(0, .5, (n, 3)); N2 = N + giro * .5; N2 /= np.linalg.norm(N2, axis=1, keepdims=True); A = A - (A * N2).sum(1, keepdims=True) * N2; A /= np.maximum(1e-9, np.linalg.norm(A, axis=1, keepdims=True)); B = np.cross(N2, A)
        Q = ICO[None] * rg.uniform(.60, 1.22, (n, 12, 1)); V = (P + N * (tam * rg.uniform(.15, .75, n) + sobe)[:, None])[:, None] + Q[..., :1] * (A * e[:, :1])[:, None] + Q[..., 1:2] * (B * e[:, 1:2])[:, None] + Q[..., 2:] * (N2 * e[:, 2:] * .85)[:, None]; cor = MINERAL[rg.choice(5, n, p=(CHANCE, (.18, .22, .20, .22, .18))[i_])] * rg.uniform(.7, 1.3, (n, 1))
        fora.append(malha('graos_' + o.name, V.reshape(-1, 3), (ICOF[None] + np.arange(n)[:, None, None] * 12).reshape(-1, 3), np.repeat(cor, 12, 0), simples('krav_grao', 'tom', .55), o, liso=False))
    return fora


def agua():
    """gota: a luz do sol atravessa, senão a casca embaixo fica preta"""
    if 'krav_agua' in bpy.data.materials: return bpy.data.materials['krav_agua']
    M = bpy.data.materials.new('krav_agua'); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = Nos(nt); g = n.novo('BsdfGlass'); n.poe(g.inputs['IOR'], 1.33); n.poe(g.inputs['Roughness'], 0.); t = n.novo('BsdfTransparent'); n.poe(t.inputs[0], (.94, .95, .95)); m = n.novo('MixShader'); l = n.novo('LightPath'); n.poe(m.inputs[0], n.conta('MAXIMUM', l.outputs['Is Shadow Ray'], l.outputs['Is Diffuse Ray'])); n.poe(m.inputs[1], g.outputs[0]); n.poe(m.inputs[2], t.outputs[0]); o = n.novo('OutputMaterial'); n.poe(o.inputs[0], m.outputs[0]); return M


def bola(voltas=2):
    """esfera de triângulos iguais, para gota"""
    V, F = [tuple(v) for v in ICO], [tuple(f) for f in ICOF]
    for _ in range(voltas):
        meio, G = {}, []
        def no_meio(a, b):
            k = (min(a, b), max(a, b))
            if k not in meio: p = np.array(V[a]) + np.array(V[b]); V.append(tuple(p / np.linalg.norm(p))); meio[k] = len(V) - 1
            return meio[k]
        for a, b, c in F: x, y, z = no_meio(a, b), no_meio(b, c), no_meio(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G
    return np.array(V), np.array(F)


def gotas(pecas, quanto, rg, maximo=850):
    """gota parada na casca molhada: muita miúda, pouca grande, meio achatada pelo peso"""
    fora = []; BV, BF = bola(); W = []; T = []
    for o in lista(pecas): a, r, k = le_atr(o, 'kr_a', 4), le_atr(o, 'kr_r', 4), le_atr(o, 'kr_m', 4)[:, 0]; W.append((.35 + k + .5 * r[:, 0]) * (1 - a[:, 3]) * (1 - .7 * a[:, 1]) * (1 - .8 * r[:, 3])); T.append(pontos_na_pele(o, W[-1], 1, np.random.default_rng(0))[2])
    for o, w, t in zip(lista(pecas), W, T):
        n = int(round(maximo * quanto * t / max(sum(T), 1e-12)))
        if n < 1: continue
        P, N, _ = pontos_na_pele(o, w, n, rg); A, B = base_em(N, rg); R = np.clip(np.exp(rg.normal(math.log(.00030), .58, n)), .00010, .0013); ach = np.clip(1 - R / .0045, .7, 1); V = (P + N * (R * .30 * ach)[:, None])[:, None] + R[:, None, None] * (BV[None, :, :1] * (A * rg.uniform(.92, 1.12, (n, 1)))[:, None] + BV[None, :, 1:2] * B[:, None] + BV[None, :, 2:] * (N * ach[:, None])[:, None])
        fora.append(malha('gotas_' + o.name, V.reshape(-1, 3), (BF[None] + np.arange(n)[:, None, None] * len(BV)).reshape(-1, 3), np.ones((n * len(BV), 3)), agua(), o))
    return fora


def tira_pelo(pecas):
    """o pelo escaneado é retalho preto marcado no atributo de face pelo: sai da malha, as cerdas entram no lugar"""
    import bmesh
    for o in lista(pecas):
        me = o.data; at = me.attributes.get('pelo') if o.type == 'MESH' else None
        if not at: continue
        f = np.zeros(len(me.polygons), np.int32); at.data.foreach_get('value', f); me.attributes.remove(at)
        if f.any(): bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(f)], context='FACES'); bm.to_mesh(me); bm.free()


def nasce_cerda(pecas, rg, vezes=2):
    """onde o escaneamento mostra pelo nasce uma cerda, e mais algumas em volta, na mesma quina; devolve por peça (posição, direção, comprimento)"""
    from mathutils.kdtree import KDTree
    a = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cerdas_raiz.json')
    if not os.path.exists(a): return {}
    J = np.array(json.load(open(a)), float); P = [o for o in lista(pecas) if o.type == 'MESH' and o.data.get('kr_pronto')]; pos, co, no, qu, dono = [], [], [], [], []
    for i, o in enumerate(P):
        k = len(o.data.vertices); c, m = np.empty(k * 3, np.float32), np.empty(k * 3, np.float32); o.data.vertices.foreach_get('co', c); o.data.vertices.foreach_get('normal', m); co.append(c.reshape(-1, 3)); no.append(m.reshape(-1, 3)); pos.append(le_atr(o, 'pos_corpo', 3)); qu.append(le_atr(o, 'kr_a', 4)[:, 1]); dono.append(np.full(k, i))
    pos, co, no, qu, dono = (np.concatenate(v) for v in (pos, co, no, qu, dono)); T = KDTree(len(pos)); [T.insert(p, i) for i, p in enumerate(pos.tolist())]; T.balance(); R = {i: [] for i in range(len(P))}
    for x, y, z, dx, dy, dz, c in J.tolist():
        d = np.array((dx, dy, dz)); _, i, dist = T.find((x, y, z))
        if dist > .0015: continue
        viz = [j for _, j, _ in T.find_range((x, y, z), .0019) if qu[j] >= .6 * qu[i]]; filhos = [(i, 1.)] + [(int(viz[k]), rg.uniform(.35, .95)) for k in (rg.integers(0, len(viz), rg.integers(0, 2 * vezes + 1)) if viz else [])]
        for j, f in filhos:
            e = d + rg.normal(0, .16, 3) * (f < 1); e = e + no[j] * max(0., .15 - e @ no[j]); R[int(dono[j])].append((*co[j], *(e / np.linalg.norm(e)), c * f * 1.25))
    return {P[i]: (lambda v: (v[:, :3], v[:, 3:6], v[:, 6]))(np.array(v)) for i, v in R.items() if v}


def franja(pecas, rg, n=520):
    """cerdas curtas e duras na beira das placas do rosto e em volta da boca, apontando para baixo"""
    R = {}; W = {}; baixo = np.array((0, .39, -.92))
    for o in lista(pecas):
        if o.type != 'MESH' or not o.data.get('kr_pronto') or nome_de(o).startswith('dobra'): continue
        p, a, r = le_atr(o, 'pos_corpo', 3), le_atr(o, 'kr_a', 4), le_atr(o, 'kr_r', 4); x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; m = np.empty(len(p) * 3, np.float32); o.data.vertices.foreach_get('normal', m); m = m.reshape(-1, 3)
        rosto = (1 - np.clip(r[:, 0] + r[:, 1] + r[:, 2], 0, 1)) * (y < -.009) * (m[:, 1] < .25); zona = np.maximum(np.clip((-.0135 - z) / .004, 0, 1) * (x < .031), (x < .0165) * (z < -.003) * .8) * (z > -.028); W[o] = rosto * zona * np.clip(a[:, 1] * 1.6 - .25, 0, 1)
    for o, w in W.items():
        k = int(round(n * w.sum() / max(1e-6, sum(v.sum() for v in W.values()))))
        if k < 3: continue
        P, N, _ = pontos_na_pele(o, w, k, rg); D = .50 * N + .80 * baixo + rg.normal(0, .17, (len(P), 3)); D += N * np.maximum(0, .18 - (D * N).sum(1))[:, None]; R[o] = (P, D, np.clip(rg.normal(.00115, .00035, len(P)), .0005, .0021))
    return R


def penugem(pecas, rg, quais='todas', n=17000):
    """cerda curta e dura das patas: em linha no fio de cima e no de baixo, mais junta perto da ponta. quais: 'todas' ou 'frente' (os dois primeiros pares)"""
    R = {}; W = {}; pr = np.array((0, -.39, .92)); meio = np.array((0., 0., 0.))
    for o in lista(pecas):
        k = nome_de(o)
        if o.type != 'MESH' or not k.startswith('pata_') or k.endswith('coxa') or (quais == 'frente' and k[6:7] not in '12'): continue
        p, a, m, r = le_atr(o, 'pos_corpo', 3), le_atr(o, 'kr_a', 4), le_atr(o, 'kr_m', 4), le_atr(o, 'kr_r', 4); no = np.empty(len(p) * 3, np.float32); o.data.vertices.foreach_get('normal', no); no = no.reshape(-1, 3); c = p.mean(0); eixo = np.linalg.svd(p[::max(1, len(p) // 400)] - c, full_matrices=False)[2][0]; s_ = (p - c) @ eixo; su = m[:, 1]; sinal = ((s_ - s_.mean()) * (su - su.mean())).sum() if su.std() > .05 else eixo @ (c - meio); eixo = eixo * (1 if sinal >= 0 else -1)
        alto = pr - eixo * (pr @ eixo); alto /= np.linalg.norm(alto); fio = np.abs(no @ alto) ** 9; W[o] = r[:, 1] * (fio + .05 + .5 * np.clip(a[:, 1] * 1.6 - .2, 0, 1)) * (.45 + 1.1 * su) * (1 - .75 * a[:, 3]), eixo
    tot = sum(float(w.sum()) for w, _ in W.values()) if W else 0
    for o, (w, eixo) in W.items():
        k = int(round(n * (.55 if quais == 'frente' else 1) * w.sum() / max(1e-9, tot)))
        if k < 3: continue
        P, N, _ = pontos_na_pele(o, w, k, rg); D = .62 * N + .70 * eixo + rg.normal(0, .17, (len(P), 3)); D += N * np.maximum(0, .25 - (D * N).sum(1))[:, None]; R[o] = (P, D, np.clip(np.exp(rg.normal(math.log(.00092), .38, len(P))), .00035, .0023))
    return R


def cerdas(raizes, rg, tons=((.016, .011, .008), (.085, .048, .022)), grossa=1.):
    """raizes: dicionário objeto -> (posição, direção, comprimento) no espaço da peça. Pelo duro, grosso na base, torto para a ponta"""
    fora = []
    for o, (P, D, C) in raizes.items():
        n = len(P)
        if not n: continue
        D = D / np.maximum(1e-9, np.linalg.norm(D, axis=1, keepdims=True)); A, B = base_em(D, rg); K = 5; t = np.linspace(0, 1, K)[None, :, None]; torto = (A * rg.normal(0, .16, (n, 1)) + B * rg.normal(0, .16, (n, 1)))[:, None]; E = P[:, None] + (D[:, None] * t + torto * t ** 2) * C[:, None, None]; g = (rg.uniform(.030, .055, n) * .001 * grossa)[:, None, None] * np.maximum(.10, (1 - t) ** .8)
        an = np.arange(3) * 2.0944; V = E[:, :, None] + g[:, :, None] * (A[:, None, None] * np.cos(an)[None, None, :, None] + B[:, None, None] * np.sin(an)[None, None, :, None]); q = np.array([(k * 3 + i, k * 3 + (i + 1) % 3, k * 3 + 3 + (i + 1) % 3, k * 3 + 3 + i) for k in range(K - 1) for i in range(3)])
        tom = rg.uniform(0, 1, (n, 1)); cor = (1 - tom) * np.array([tons[0]]) + tom * np.array([tons[1]]); cor = np.repeat(cor[:, None], K * 3, 1) * (1 + 1.5 * np.repeat(np.linspace(0, 1, K), 3)[None, :, None] ** 2); fora.append(malha('cerdas_' + o.name, V.reshape(-1, 3), (q[None] + np.arange(n)[:, None, None] * K * 3).reshape(-1, 4), cor.reshape(-1, 3), simples('krav_cerda', 'tom', .42), o))
    return fora


def craca(P, N, raio, pai, rg):
    """craca pequena: cone de seis placas com boca funda"""
    A, B = base_em(N[None], rg); A, B = A[0], B[0]; n, V = 30, []; perfil = ((1.0, 0.), (.90, .30), (.72, .62), (.52, .86), (.40, .90), (.30, .70), (.22, .35), (.0, .30)); gomo = rg.uniform(.8, 1.25, 6)
    for r, h in perfil:
        for i in range(n): w = 6.28319 * i / n; k = int(i * 6 / n) % 6; f = i * 6 / n % 1; costela = 1 + .07 * math.sin(i * 2.51 + k) * (r > .45) - .16 * math.exp(-((min(f, 1 - f)) / .10) ** 2) * (r > .25); V.append(P + (A * math.cos(w) + B * math.sin(w)) * r * raio * costela * (1 + .10 * (gomo[k] - 1)) + N * (h * raio * .78 * (gomo[k] if .3 < r < .8 else 1) - raio * .10))
    k = len(perfil); F = np.array([(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(k - 1) for i in range(n)]); alt = np.repeat([p_[1] for p_ in perfil], n)[:, None]; rr = np.repeat([p_[0] for p_ in perfil], n)[:, None]; cor = np.array([(.40, .365, .315)]) * (.75 + .35 * alt) * rg.uniform(.8, 1.15, (len(V), 1)); cor = np.where((rr < .36), np.array([(.05, .042, .036)]), cor); return malha('craca_' + pai.name, np.array(V), F, cor, simples('krav_craca', 'tom', .78), pai)


# ======================================================================= vestir
def sorteio(semente):
    """o que muda de um bicho para outro; semente 0 é o Taru, neutro"""
    rg = np.random.default_rng(1000 + int(semente))
    zero = (0., 0., 0.)
    if not semente: return dict(tom=zero, viva=zero, pin=zero, claro=0., des=zero, mist=(1., 0., 0.), mancha=.25, gasto=.45, cracas=0, risco=0, lasca=0)
    # famílias vistas em foto de bicho vivo do mesmo tipo: dorso pardo, oliva, roxo ou ferrugem; pinça marfim, mel, lilás ou acobreada. Sempre com mistura, nunca a cor pura
    def sai(op, forca): i, j = rg.choice(len(op), 2, replace=False); k = rg.uniform(.6, 1.); v = (np.array(op[i]) * k + np.array(op[j]) * (1 - k)) * forca; return tuple(float(x) for x in v + rg.normal(0, .05))
    u, g, luz = float(rg.uniform(-1, 1)), float(rg.uniform(0, 6.28)), float(rg.normal(0, .14))      # u: a borda e as juntas vão do vermelho ao amarelo
    return dict(tom=tuple(float(np.clip(x + luz, -.5, .7)) for x in sai(((.05, .02, -.05), (.10, .30, -.25), (-.05, -.28, .45), (.55, -.05, -.25)), .42)), pin=sai(((.0, .0, .0), (.0, -.14, -.40), (-.20, -.27, -.06), (-.06, -.36, -.56)), .75), viva=(.08 - .15 * abs(u), .55 * u, .30 * u), claro=float(max(0, rg.uniform(-.15, .45))), mist=(math.cos(g), math.sin(g), 0.), des=tuple(float(x) for x in rg.uniform(.05, .25, 3)), mancha=float(rg.uniform(.15, 1.)), gasto=float(rg.uniform(.2, 1.)), cracas=int(rg.choice([0, 0, 1, 2, 3])), risco=int(rg.random() < .55), lasca=int(rg.random() < .35))


def muda(pecas, quadro=None, **v):
    """troca parâmetro em todas as peças; quadro=N grava chave"""
    for o in lista(pecas):
        for k, x in v.items():
            p, i = PARAM[k]; nome = 'kr_' + p; x = [float(j) for j in x] if hasattr(x, '__len__') else [float(x)]
            if k == 'mist': x = x[:2]
            a = list(o[nome]) if nome in o else [0.] * TAM[p]; a[i:i + len(x)] = x; o[nome] = a
            if quadro is not None: [o.keyframe_insert(data_path=f'["{nome}"]', index=i + j, frame=quadro) for j in range(len(x))]
        o.update_tag()


def krav_casca(pecas, semente=0, clareza=0., molhado=0., areia=.35, espiral=0., cerda=2, grao_solto=True, gota=None, nivel='perto', penugens='todas', **troca):
    """veste um bicho já preparado. espiral: 0 a 1, só o Taru usa. cerda: quantas nascem em volta de cada pelo do escaneamento (None = sem cerda). gota: 0 a 1; sem valor, acompanha a água. nivel: 'perto' calcula tudo; 'foto' lê as fotos assadas (plano médio e bando) e pode mudar de bicho para bicho. penugens: cerda curta nas patas, 'todas', 'frente' ou None"""
    P = lista(pecas); falta = [o.name for o in P if o.type == 'MESH' and not o.data.get('kr_pronto')]; assert not falta, f'rode prepara() antes: {falta[:5]}'; z = {**sorteio(semente), **troca}; rg = np.random.default_rng(77 + int(semente)); fora = []
    for o in P:
        for i, m in enumerate(o.data.materials):
            im = imagem_do(m)
            if im and not m.name.startswith('krav_casca_'): o.data.materials[i] = casca(im)
            elif not im and not (m and m.name.startswith('krav_membrana')): o.data.materials[i] = membrana('dobra_cor' if 'dobra_cor' in o.data.attributes else None)
        for i, m in enumerate(o.data.materials):      # a escolha mora no objeto: as malhas são divididas entre os bichos
            k = o.material_slots[i]; k.link = 'DATA'
            if nivel == 'foto' and m and m.name.startswith('krav_casca_'): k.link = 'OBJECT'; k.material = foto(m)
    muda(P, viva=z['viva'], pin=z['pin'], clareza=clareza + z['claro'] * (1 - clareza), molhado=molhado, areia=areia, espiral=espiral, gasto=z['gasto'], mancha=z['mancha'], tom=z['tom'], des=z['des'], mist=z['mist'], r0=(0, 0, 0), r1=(0, 0, 0), l0=(9, 9, 9), lr=0.)
    dono = max(P, key=lambda o: float(le_atr(o, 'kr_m', 4)[:, 0].sum())); cas = le_atr(dono, 'kr_m', 4)[:, 0]; kp = le_atr(dono, 'pos_corpo', 3); alvo = np.clip(cas - .8, 0, 1)
    def no_dorso(k=1): return pontos_na_pele(dono, alvo, k, rg)[:2]
    def repouso(q): co = np.empty(len(dono.data.vertices) * 3, np.float32); dono.data.vertices.foreach_get('co', co); i = np.linalg.norm(co.reshape(-1, 3) - q, axis=1).argmin(); return kp[i]
    if z['risco']: a, na = (x[0] for x in no_dorso()); A, _ = base_em(na[None], rg); b = a + A[0] * rg.uniform(.007, .016); muda(P, r0=repouso(a), r1=repouso(b))
    if z['lasca']: a = no_dorso()[0][0]; muda(P, l0=repouso(a), lr=float(rg.uniform(.0011, .0024)))
    for _ in range(z['cracas']): a, na = (x[0] for x in no_dorso()); fora.append(craca(a, na, float(rg.uniform(.0009, .0021)), dono, rg))
    if cerda is not None: fora += cerdas(nasce_cerda(P, rg, cerda), rg) + cerdas(franja(P, rg), rg, ((.13, .070, .028), (.40, .27, .13)))
    if cerda is not None and penugens: fora += cerdas(penugem(P, rg, penugens), rg, ((.050, .030, .016), (.36, .235, .125)), 1.35)
    if grao_solto and areia > 0: fora += graos(P, areia * (.3 if nivel == 'foto' else 1.), rg)
    gota = max(0., molhado - .35) / .65 if gota is None else gota
    if gota > 0: fora += gotas(P, gota, rg)
    return fora


def copia(pecas, colecao=None):
    """outro bicho com as mesmas malhas (não gasta memória); depois é só chamar krav_casca com outra semente"""
    R = {}
    for n, o in (pecas.items() if isinstance(pecas, dict) else ((nome_de(o), o) for o in pecas)): q = o.copy(); q.parent = None; (colecao or bpy.context.scene.collection).objects.link(q); R[n] = q
    return R


def lente(cena):
    """diz ao material quanto vale um ponto de tela; chamar depois de escolher câmera e tamanho (e a cada quadro, se o zoom mudar)"""
    c = cena.camera.data; w = cena.render.resolution_x * cena.render.resolution_percentage / 100; cena['kr_pix'] = float(c.sensor_width / c.lens / w) if c.type == 'PERSP' else 0.
