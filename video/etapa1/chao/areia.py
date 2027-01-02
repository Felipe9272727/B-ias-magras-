"""A areia no Blender: malha do relevo, material e grãos de verdade perto da câmera (instâncias)."""
import bpy, math, time
import numpy as np
import chao, graos
from nos import Nos, material, fecha, malha, atributo, objeto

# cor de cada mineral: escura e clara, em luz linear
COR = {'basalto': ((.017, .017, .020), (.066, .063, .067)), 'cinza': ((.092, .089, .090), (.225, .216, .210)), 'claro': ((.42, .380, .325), (.74, .700, .630)),
       'ferrugem': ((.110, .056, .038), (.440, .270, .180)), 'oliva': ((.070, .078, .036), (.190, .200, .100)), 'vidro': ((.64, .610, .55), (.88, .860, .81))}
PO = .11                         # quanto de pó claro cobre o alto de cada grão
RASTRO = .5                      # o grão risca metade do que riscaria com o obturador da cena: riscado demais, vira pelo
FRESTA = .62                     # a malha é pintada mais escura que o grão: desconta a sombra que um grão faz no outro (medido em prova_cor.py)
TINTA = {'basalto': (.50, .9), 'cinza': (.58, .6), 'claro': (.42, .5), 'ferrugem': (.74, .4), 'oliva': (.22, .7), 'vidro': (.09, .8)}      # aspereza, brilho


def _tom(n):
    """sorteio do grão: vem da instância; dentro de um torrão (muitos grãos numa malha só) cada pedaço tem o seu"""
    return n.conta('FRACT', n.soma(n('ShaderNodeAttribute', de='Fac', attribute_type='INSTANCER', attribute_name='tom'), n.no('ShaderNodeNewGeometry').outputs['Random Per Island']))


def tinta_grao(mineral):
    """um grão: cor pelo sorteio, salpico de cristal, brilho quebrado (parte polida, parte fosca) e poeira clara em cima"""
    m, n = material('grao_' + mineral); tom = _tom(n); a, b = COR[mineral]; aspero, brilho = TINTA[mineral]
    onde = n.vetor('ADD', n('ShaderNodeTexCoord', de='Object'), n('ShaderNodeCombineXYZ', n.vezes(tom, 57.), n.vezes(tom, 31.), n.vezes(tom, 83.)))
    molhado = n('ShaderNodeAttribute', de='Fac', attribute_type='INSTANCER', attribute_name='umido')
    cor = n.mistura(tom, a, b); salpico = n.ruido(onde, 8., 5., .72); fino = n.ruido(onde, 23., 2., .6)
    if mineral in ('basalto', 'cinza'):
        cor = n.mistura(n.faixa(salpico, .58, .68, 0, .60), cor, (.38, .365, .350))      # cristalzinho claro na pedra escura
        cor = n.mistura(n.faixa(salpico, .46, .32, 0, .65), cor, (.012, .012, .014))
        cor = n.mistura(n.faixa(n.ruido(onde, 2.1, 2.), .62, .76, 0, .30), cor, (.150, .128, .092))       # crosta amarelada de sal e óxido
    elif mineral != 'vidro':
        cor = n.mistura(n.faixa(salpico, .40, .66, 0, .5), cor, tuple(v * .55 for v in a))
    cima = n('ShaderNodeSeparateXYZ', n.no('ShaderNodeNewGeometry').outputs['Normal'], de='Z')
    po = n.vezes(n.faixa(cima, .25, .95, 0, PO), n.faixa(n.ruido(onde, 3.1, 2.), .38, .66, .2, 1.))
    if mineral != 'vidro': cor = n.mistura(po, cor, (.215, .206, .196))
    cor = n.mistura(molhado, cor, n.mistura(1., cor, (.70, .68, .66), 'MULTIPLY'))
    p = n.no('ShaderNodeBsdfPrincipled', entra={'Base Color': cor, 'Roughness': n.faixa(salpico, .36, .64, aspero * 1.35, aspero * .55, False), 'Specular IOR Level': brilho})
    if mineral != 'vidro': n.liga(n.relevo(n.soma(salpico, n.vezes(fino, .5)), .000045, .9), p.inputs['Normal'])
    if mineral == 'vidro': p.inputs['Transmission Weight'].default_value = .72; p.inputs['IOR'].default_value = 1.54
    if mineral == 'oliva': p.inputs['Transmission Weight'].default_value = .30; p.inputs['IOR'].default_value = 1.65
    fecha(n, p.outputs[0]); return m


def colecao_graos(nivel, graudo=None):
    """as formas em dois tamanhos de malha: primeiro a do grão comum, depois a do graúdo"""
    c = bpy.data.collections.new('graos'); tintas = {m: tinta_grao(m) for m in graos.NOMES}
    for k, (m, V, F) in enumerate(graos.formas(nivel) + graos.formas(graudo or nivel)): objeto(f'grao_{k:03d}', malha(f'grao_{k:03d}', V, F, [tintas[m]]), c)
    return c


def tinta_areia():
    """a mesma mistura de minerais pintada na malha, para longe e para as frestas entre os grãos"""
    m, n = material('areia'); geo = n.no('ShaderNodeNewGeometry'); pos = geo.outputs['Position']
    atr = lambda nome: n('ShaderNodeAttribute', de='Fac', attribute_name=nome)
    claro, umido = atr('claro'), atr('umido')

    def casas(mm, paradas, troca):
        v = n.no('ShaderNodeTexVoronoi', entra={'Vector': pos, 'Scale': 1000 / mm}); s = n.no('ShaderNodeSeparateColor', v.outputs['Color'])
        classe = n.soma(s.outputs[0], n.vezes(claro, troca))
        return n.vetor('SCALE', n.rampa(classe, paradas, 'CONSTANT')), v.outputs['Distance'], s, v.outputs['Color']
    meio = {k: tuple(.5 * (a + b) for a, b in zip(*c)) for k, c in COR.items()}
    paleta = [(0, meio['basalto']), (.50, meio['cinza']), (.75, meio['ferrugem']), (.805, meio['oliva']), (.85, meio['claro']), (.945, meio['vidro'])]
    c1, d1, s1, r1 = casas(.46, paleta, .07)
    c2, d2, s2, _ = casas(1.3, paleta, .07)
    graudo = n.vezes(n.conta('GREATER_THAN', s2.outputs[1], .93), n.conta('LESS_THAN', d2, .40))
    cor = n.mistura(graudo, c1, c2)
    cor = n.mistura(1., cor, n('ShaderNodeCombineColor', *[n.faixa(s1.outputs[1], 0, 1, FRESTA - .22, FRESTA + .22, False)] * 3), 'MULTIPLY')
    cor = n.mistura(umido, cor, n.mistura(1., cor, (.76, .745, .73), 'MULTIPLY'))
    grao = n.soma(n.conta('SUBTRACT', 1., d1), n.vezes(graudo, n.conta('SUBTRACT', 1.3, d2)))
    nrm = n.relevo(grao, .00030, .9)
    difuso = n('ShaderNodeBsdfDiffuse', cor, 1., nrm)
    solta = n.vetor('NORMALIZE', n.vetor('ADD', geo.outputs['Normal'], n.vetor('SCALE', n.vetor('SUBTRACT', r1, (.5, .5, .5)))))
    faisca = n('ShaderNodeBsdfGlossy', entra={'Color': (.8, .78, .74), 'Roughness': .16, 'Normal': solta})
    fecha(n, n('ShaderNodeMixShader', n.vezes(n.conta('GREATER_THAN', s1.outputs[0], .95), .35), difuso, faisca)); return m


def passos(ate, fino, fino_ate, cresce):
    """distâncias da grade a partir do centro: passo fixo até `fino_ate`, depois cada passo `cresce` vezes o anterior"""
    l = list(np.arange(0, fino_ate, fino)); d = fino
    while l[-1] < ate: d *= cresce; l.append(l[-1] + d)
    return np.array(l)


def relevo_malha(centro, fino=.0006, fino_ate=(.16, .12), ate=60., cresce=1.035, t=0.):
    """uma malha só, sem emenda: fina em volta do centro, cada vez mais larga até o horizonte"""
    lx, ly = (passos(ate, fino, f, cresce) for f in fino_ate)
    xs, ys = centro[0] + np.concatenate([-lx[:0:-1], lx]), centro[1] + np.concatenate([-ly[:0:-1], ly])
    X, Y = np.meshgrid(xs, ys); perto = 1 - graos.suave(np.hypot(X - centro[0], Y - centro[1]), 1.5, 4.)
    Z = chao.altura(X, Y, t) + graos.pele(X, Y) * perto
    i = np.arange(X.size).reshape(X.shape)
    F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    return np.stack([X, Y, Z], -1).reshape(-1, 3), F


def arvore_instancias(colecao, anda=False):
    """Geometry Nodes: cada ponto vira a peça número `qual` da coleção, com giro `rot` e tamanho `esc`.
    `anda`: o ponto segue com a velocidade `vel` em volta da hora `T`, para o desfoque de movimento sair certo"""
    a = bpy.data.node_groups.new('planta_' + colecao.name, 'GeometryNodeTree'); a.is_modifier = True
    a.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); a.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    n = Nos(a); entra, sai = a.nodes.new('NodeGroupInput'), a.nodes.new('NodeGroupOutput'); pontos = entra.outputs[0]
    atr = lambda nome, tipo: n('GeometryNodeInputNamedAttribute', data_type=tipo, entra={'Name': nome})
    if anda:
        hora = a.nodes.new('ShaderNodeValue'); hora.name = 'T'; passou = n.conta('SUBTRACT', n('GeometryNodeInputSceneTime'), hora.outputs[0])
        pontos = n('GeometryNodeSetPosition', entra={'Geometry': pontos, 'Offset': n.vetor('SCALE', atr('vel', 'FLOAT_VECTOR'))}); a.nodes[-1].name = 'move'; v = pontos.node.inputs['Offset'].links[0].from_node; n.liga(passou, v.inputs['Scale'])
    col = n('GeometryNodeCollectionInfo', entra={'Collection': colecao, 'Separate Children': True, 'Reset Children': True})
    ip = n.no('GeometryNodeInstanceOnPoints', entra={'Points': pontos, 'Instance': col, 'Pick Instance': True, 'Instance Index': atr('qual', 'INT'), 'Rotation': n('FunctionNodeEulerToRotation', atr('rot', 'FLOAT_VECTOR')), 'Scale': atr('esc', 'FLOAT_VECTOR')})
    a.links.new(ip.outputs[0], sai.inputs[0]); return a


ATRIBUTOS = (('rot', 'FLOAT_VECTOR'), ('esc', 'FLOAT_VECTOR'), ('qual', 'INT'), ('tom', 'FLOAT'), ('umido', 'FLOAT'), ('vel', 'FLOAT_VECTOR'))


def planta(nome, g, arvore):
    """nuvem de pontos que vira grãos; chamada de novo com o mesmo nome, só troca os valores"""
    o = bpy.data.objects.get(nome); me = bpy.data.meshes.new(nome); me.vertices.add(len(g['pos'])); me.vertices.foreach_set('co', np.asarray(g['pos'], np.float32).ravel())
    for k, tipo in ATRIBUTOS:
        if k in g: atributo(me, k, g[k], tipo)
    if o: velha = o.data; o.data = me; bpy.data.meshes.remove(velha); return o
    o = objeto(nome, me); o.modifiers.new('instancias', 'NODES').node_group = arvore; return o


class Olho:
    """a câmera vista pelo sorteio: o que aparece e quantos pixels tem cada grão. Aceita vários momentos da câmera"""
    def __init__(self, cena, quadros=None):
        r = cena.render; antes = cena.frame_current; self.poses = []
        for q in quadros or [antes]:
            if quadros: cena.frame_set(q)
            c = cena.camera; m = np.array(c.matrix_world); tx = c.data.sensor_width / 2 / c.data.lens; self.poses.append((m[:3, 3], m[:3, :3], tx, tx * r.resolution_y / r.resolution_x, 2 * tx / r.resolution_x, c.data.dof.focus_distance or .3))
        if quadros: cena.frame_set(antes)
        self.pos = np.mean([p[0] for p in self.poses], 0); self.alvo = np.mean([p[0] - p[1][:, 2] * p[5] for p in self.poses], 0)

    def ve(self, x, y, z, folga=.015):
        """(aparece em algum momento, quantos metros tem um pixel ali no momento mais perto)"""
        P = np.stack([x, y, z], -1); viu = np.zeros(P.shape[:-1], bool); mpp = np.full(P.shape[:-1], 9.)
        for pos, R, tx, ty, px, _ in self.poses:
            q = (P - pos) @ R; d = -q[..., 2]; v = (d > .004) & (np.abs(q[..., 0]) < tx * np.maximum(d, 0) + folga) & (np.abs(q[..., 1]) < ty * np.maximum(d, 0) + folga); viu |= v; mpp = np.where(v, np.minimum(mpp, d * px), mpp)
        return viu, mpp


def graos_da_foto(olho, t=0., px=(1.1, 2.0), ladrilho=.04, longe=1.6, camadas=('grosso', 'fino', 'graudo'), fora_de=None):
    """sorteia só onde a câmera vê e só enquanto o grão tem tamanho na tela; some aos poucos entre px[0] e px[1] pixels"""
    k = np.arange(math.floor((olho.pos[0] - longe) / ladrilho), math.ceil((olho.pos[0] + longe) / ladrilho)); l = np.arange(math.floor((olho.pos[1] - longe) / ladrilho), math.ceil((olho.pos[1] + longe) / ladrilho))
    K, L = (v.ravel() for v in np.meshgrid(k, l)); cx, cy = (K + .5) * ladrilho, (L + .5) * ladrilho; ok, mpp = olho.ve(cx, cy, chao.altura(cx, cy, t), .75 * ladrilho + .01); partes = []
    for c in camadas:
        meio = graos.CAMADAS[c][1]; perto = ok & (meio / np.maximum(mpp - .75 * ladrilho * olho.poses[0][4], 1e-7) > px[0] * .9)

        def filtro(x, y, z, d):
            v, m = olho.ve(x, y, z); v = v * graos.suave(meio / m, *px)
            return v * ~fora_de(x, y) if fora_de else v
        partes += [graos.sorteia(c, (a * ladrilho, (a + 1) * ladrilho, b * ladrilho, (b + 1) * ladrilho), filtro, t) for a, b in zip(K[perto], L[perto])]
    g = graos.junta(partes); print('GRAOS', len(g['tom']), 'em', int(ok.sum()), 'ladrilhos', flush=True); return g


MALHA = {'macro': (.00025, (.045, .05)), 'media': (.0005, (.11, .11)), 'aberta': (.0009, (.26, .24))}       # passo fino e até onde, por lente
NIVEL = {'macro': (3, 4), 'media': (2, 3), 'aberta': (1, 2)}


class Areia:
    """O chão montado na cena: parte parada (feita uma vez) e parte viva (refeita a cada `atualiza`)"""
    def __init__(self, cena, detalhe='media', t=0., quadros=None, coisas=True, provisao=True):
        import vivo
        t0 = time.time(); self.olho = Olho(cena, quadros); self.detalhe = detalhe; self.reacao = vivo.reacao(); self.passos = chao.passos(); alvo = self.olho.alvo
        V, F = relevo_malha((alvo[0], alvo[1]), *MALHA[detalhe], t=0.); self.XY = V[:, :2].astype(float); self.Z0 = V[:, 2].copy(); me = malha('chao', V - np.array([0, 0, .00012]), F, [tinta_areia()]); atributo(me, 'claro', graos.claro(V[:, 0], V[:, 1])); atributo(me, 'umido', chao.umido(V[:, 0], V[:, 1], 0.)); self.chao = objeto('chao', me)
        caixa = self.reacao.caixa if self.reacao else None
        self.na_caixa = (lambda x, y, f=.0012: (x > caixa[0] + f) & (x < caixa[3] - f) & (y > caixa[1] + f) & (y < caixa[4] - f)) if caixa is not None else (lambda x, y, f=0: np.zeros(np.shape(x), bool))
        print('CHAO', len(V), 'pontos', len(F) * 2, 'triangulos', round(time.time() - t0, 1), 's', flush=True)
        self.col = colecao_graos(*NIVEL[detalhe]); parada, viva = arvore_instancias(self.col), arvore_instancias(self.col, True); self.viva = viva
        g = graos_da_foto(self.olho, 0., fora_de=self.na_caixa); mexe = vivo.perto_de_pisada(g['pos'], self.passos); self.pisados = {k: v[mexe] for k, v in g.items()}; self.total = len(mexe)
        planta('graos_parados', {k: v[~mexe] for k, v in g.items()}, parada); self.malha_viva = np.flatnonzero(self.na_caixa(self.XY[:, 0], self.XY[:, 1], 0) | vivo.perto_de_pisada(self.XY, self.passos)); self.provisao = None
        if coisas or provisao:
            import coisas as co
            if coisas:
                em_cima = co.polvilha(co.monta())
                if em_cima: planta('graos_em_cima', em_cima, parada)
            if provisao: self.provisao = co.provisao()
        print('MONTADO', round(time.time() - t0, 1), 's;', int(mexe.sum()), 'grãos pisáveis', flush=True); self.atualiza(cena, t)

    def atualiza(self, cena, t):
        import vivo
        i = self.malha_viva
        if len(i):
            x, y = self.XY[i].T; z = chao.altura(x, y, t) + graos.pele(x, y) - .00012; dentro = self.na_caixa(x, y, 0)
            if self.reacao: z += (self.reacao.assento(x, y) - .0017) * dentro * graos.suave(np.min([x - self.reacao.caixa[0], self.reacao.caixa[3] - x, y - self.reacao.caixa[1], self.reacao.caixa[4] - y], 0), 0, .004)
            co = np.empty(len(self.XY) * 3, np.float32); self.chao.data.vertices.foreach_get('co', co); co[i * 3 + 2] = z; self.chao.data.vertices.foreach_set('co', co); self.chao.data.update()
        P = []
        if len(self.pisados['tom']): P.append(vivo.pisa(self.pisados, self.passos, t))
        pingo = vivo.pingos(self.passos, t)
        if pingo: P.append(pingo)
        if self.reacao: P += self.reacao.graos(t)
        if P: planta('graos_vivos', graos.junta([{k: p[k] for k, _ in ATRIBUTOS} | {'pos': p['pos'], 'vel': RASTRO * p['vel']} for p in P]), self.viva); self.viva.nodes['T'].outputs[0].default_value = cena.frame_current_final / (cena.render.fps / cena.render.fps_base)
        if self.provisao and not self.provisao.animation_data:
            import puxa
            from mathutils import Matrix
            self.provisao.matrix_world = Matrix(puxa.provisao(t).tolist())


def monta(cena, detalhe='media', t=0., **k): return Areia(cena, detalhe, t, **k)
