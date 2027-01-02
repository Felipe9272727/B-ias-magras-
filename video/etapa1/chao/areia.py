"""A areia no Blender: malha do relevo, material e grãos de verdade perto da câmera (instâncias)."""
import bpy, math, time
import numpy as np
import chao, graos
from nos import Nos, material, fecha, malha, atributo, objeto

# cor de cada mineral: escura e clara, em luz linear
COR = {'basalto': ((.024, .023, .025), (.088, .082, .081)), 'cinza': ((.105, .098, .093), (.245, .228, .212)), 'claro': ((.40, .350, .285), (.70, .650, .565)),
       'ferrugem': ((.100, .054, .037), (.255, .148, .098)), 'oliva': ((.080, .084, .036), (.205, .205, .105)), 'vidro': ((.62, .585, .50), (.86, .835, .775))}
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
        cor = n.mistura(n.faixa(salpico, .57, .68, 0, .62), cor, (.40, .375, .345))      # cristalzinho claro na pedra escura
        cor = n.mistura(n.faixa(salpico, .46, .32, 0, .65), cor, (.016, .015, .017))
        cor = n.mistura(n.faixa(n.ruido(onde, 2.1, 2.), .58, .74, 0, .45), cor, (.150, .128, .082))       # crosta amarelada de sal e óxido
    elif mineral != 'vidro':
        cor = n.mistura(n.faixa(salpico, .40, .66, 0, .5), cor, tuple(v * .55 for v in a))
    cima = n('ShaderNodeSeparateXYZ', n.no('ShaderNodeNewGeometry').outputs['Normal'], de='Z')
    po = n.vezes(n.faixa(cima, .25, .95, 0, .24), n.faixa(n.ruido(onde, 3.1, 2.), .38, .66, .2, 1.))
    if mineral != 'vidro': cor = n.mistura(po, cor, (.235, .218, .197))
    cor = n.mistura(molhado, cor, n.mistura(1., cor, (.50, .47, .44), 'MULTIPLY'))
    p = n.no('ShaderNodeBsdfPrincipled', entra={'Base Color': cor, 'Roughness': n.faixa(salpico, .36, .64, aspero * 1.35, aspero * .55, False), 'Specular IOR Level': brilho})
    if mineral != 'vidro': n.liga(n.relevo(n.soma(salpico, n.vezes(fino, .5)), .000045, .9), p.inputs['Normal'])
    if mineral == 'vidro': p.inputs['Transmission Weight'].default_value = .72; p.inputs['IOR'].default_value = 1.54
    if mineral == 'oliva': p.inputs['Transmission Weight'].default_value = .30; p.inputs['IOR'].default_value = 1.65
    fecha(n, p.outputs[0]); return m


def colecao_graos(nivel):
    c = bpy.data.collections.new('graos')
    tintas = {m: tinta_grao(m) for m in graos.NOMES}
    for k, (m, V, F) in enumerate(graos.formas(nivel)): objeto(f'grao_{k:03d}', malha(f'grao_{k:03d}', V, F, [tintas[m]]), c)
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
    cor = n.mistura(1., cor, n('ShaderNodeCombineColor', *[n.faixa(s1.outputs[1], 0, 1, .40, .84, False)] * 3), 'MULTIPLY')      # .62 em média: a sombra que um grão faz no outro
    cor = n.mistura(umido, cor, n.mistura(1., cor, (.46, .43, .40), 'MULTIPLY'))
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


def arvore_instancias(colecao):
    """Geometry Nodes: cada ponto vira a peça número `qual` da coleção, com giro `rot` e tamanho `esc`"""
    a = bpy.data.node_groups.new('planta_' + colecao.name, 'GeometryNodeTree'); a.is_modifier = True
    a.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); a.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    n = Nos(a); entra, sai = a.nodes.new('NodeGroupInput'), a.nodes.new('NodeGroupOutput')
    atr = lambda nome, tipo: n('GeometryNodeInputNamedAttribute', data_type=tipo, entra={'Name': nome})
    col = n('GeometryNodeCollectionInfo', entra={'Collection': colecao, 'Separate Children': True, 'Reset Children': True})
    ip = n.no('GeometryNodeInstanceOnPoints', entra={'Points': entra.outputs[0], 'Instance': col, 'Pick Instance': True, 'Instance Index': atr('qual', 'INT'), 'Rotation': n('FunctionNodeEulerToRotation', atr('rot', 'FLOAT_VECTOR')), 'Scale': atr('esc', 'FLOAT_VECTOR')})
    a.links.new(ip.outputs[0], sai.inputs[0]); return a


def planta(nome, g, arvore):
    me = bpy.data.meshes.new(nome); me.vertices.add(len(g['pos'])); me.vertices.foreach_set('co', np.asarray(g['pos'], np.float32).ravel())
    for k, tipo in (('rot', 'FLOAT_VECTOR'), ('esc', 'FLOAT_VECTOR'), ('qual', 'INT'), ('tom', 'FLOAT'), ('umido', 'FLOAT')): atributo(me, k, g[k], tipo)
    o = objeto(nome, me); o.modifiers.new('instancias', 'NODES').node_group = arvore; return o


class Olho:
    """a câmera vista pelo sorteio: o que aparece e quantos pixels tem cada grão"""
    def __init__(self, cena):
        c = cena.camera; m = np.array(c.matrix_world); r = cena.render
        self.pos, self.R = m[:3, 3], m[:3, :3]
        self.tx = c.data.sensor_width / 2 / c.data.lens; self.ty = self.tx * r.resolution_y / r.resolution_x
        self.px = 2 * self.tx / r.resolution_x          # radianos por pixel no meio do quadro

    def ve(self, x, y, z, folga=.015):
        """dentro do quadro com `folga` em metros; devolve (aparece, distância no eixo)"""
        p = np.stack([x, y, z], -1) - self.pos; q = p @ self.R; d = -q[..., 2]
        return (d > .004) & (np.abs(q[..., 0]) < self.tx * np.maximum(d, 0) + folga) & (np.abs(q[..., 1]) < self.ty * np.maximum(d, 0) + folga), d


def graos_da_foto(olho, t=0., px=(1.1, 2.0), ladrilho=.04, longe=1.6, camadas=('grosso', 'fino', 'graudo'), teto=900000):
    """sorteia só onde a câmera vê e só enquanto o grão tem tamanho na tela; some aos poucos entre px[0] e px[1] pixels"""
    k = np.arange(math.floor((olho.pos[0] - longe) / ladrilho), math.ceil((olho.pos[0] + longe) / ladrilho)); l = np.arange(math.floor((olho.pos[1] - longe) / ladrilho), math.ceil((olho.pos[1] + longe) / ladrilho))
    K, L = (v.ravel() for v in np.meshgrid(k, l)); cx, cy = (K + .5) * ladrilho, (L + .5) * ladrilho
    ok, d = olho.ve(cx, cy, chao.altura(cx, cy, t), .75 * ladrilho + .01); partes = []
    for c in camadas:
        meio = chao_d = graos.CAMADAS[c][1]; perto = ok & (meio / np.maximum(d, .01) / olho.px > px[0] * .7)

        def filtro(x, y, dd):
            v, prof = olho.ve(x, y, chao.altura(x, y, t)); return v * graos.suave(chao_d / np.maximum(prof, .004) / olho.px, *px)
        partes += [graos.sorteia(c, (a * ladrilho, (a + 1) * ladrilho, b * ladrilho, (b + 1) * ladrilho), filtro, t) for a, b in zip(K[perto], L[perto])]
    g = graos.junta(partes); print('GRAOS', len(g['tom']), 'em', int(ok.sum()), 'ladrilhos', flush=True)
    return g


def monta(cena, detalhe='media', t=0.):
    """põe o chão na cena, medido pela câmera que já está nela"""
    t0 = time.time(); olho = Olho(cena); foco = cena.camera.data.dof.focus_distance or .3
    alvo = olho.pos - olho.R[:, 2] * foco
    V, F = relevo_malha((alvo[0], alvo[1]), *{'macro': (.00025, (.045, .05)), 'media': (.0005, (.11, .11)), 'aberta': (.0009, (.26, .24))}[detalhe], t=t)
    me = malha('chao', V - np.array([0, 0, .00012]), F, [tinta_areia()]); atributo(me, 'claro', graos.claro(V[:, 0], V[:, 1])); atributo(me, 'umido', chao.umido(V[:, 0], V[:, 1], t))
    objeto('chao', me); print('CHAO', len(V), 'pontos', len(F) * 2, 'triangulos', round(time.time() - t0, 1), 's', flush=True)
    col = colecao_graos({'macro': 3, 'media': 2, 'aberta': 1}[detalhe]); g = graos_da_foto(olho, t)
    planta('graos_soltos', g, arvore_instancias(col)); print('MONTADO', round(time.time() - t0, 1), 's', flush=True); return g
