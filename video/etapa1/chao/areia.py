"""A areia no Blender: malha do relevo, material e grãos de verdade perto da câmera (instâncias)."""
import bpy, math, os, time
import numpy as np
import chao, graos
from nos import Nos, material, fecha, malha, atributo, objeto

# cor de cada mineral: escura e clara, em luz linear
COR = {'basalto': ((0.018, 0.0172, 0.022), (0.07, 0.0636, 0.0737)), 'cinza': ((0.0975, 0.0899, 0.099), (0.2385, 0.2182, 0.231)),
       'claro': ((0.4452, 0.3838, 0.3575), (0.7844, 0.707, 0.693)), 'ferrugem': ((0.1166, 0.0566, 0.0418), (0.4664, 0.2727, 0.198)),
       'oliva': ((0.0742, 0.0788, 0.0396), (0.2014, 0.202, 0.11)), 'vidro': ((0.6784, 0.6161, 0.605), (0.9328, 0.8686, 0.891))}
PO = .11                         # quanto de pó claro cobre o alto de cada grão
RASTRO = .5                      # o grão risca metade do que riscaria com o obturador da cena: riscado demais, vira pelo
FRESTA = .76                     # a malha é pintada mais escura que o grão: desconta a sombra que um grão faz no outro (medido em prova_cor.py)
TINTA = {'basalto': (.50, .9), 'cinza': (.58, .6), 'claro': (.42, .5), 'ferrugem': (.74, .4), 'oliva': (.22, .7), 'vidro': (.09, .8)}      # aspereza, brilho


def _tom(n):
    """sorteio do grão: vem da instância; dentro de um torrão (muitos grãos numa malha só) cada pedaço tem o seu"""
    return n.conta('FRACT', n.soma(n('ShaderNodeAttribute', de='Fac', attribute_type='INSTANCER', attribute_name='tom'), n.no('ShaderNodeNewGeometry').outputs['Random Per Island']))


DE_LONGE = (.8, 2.4)            # metros entre câmera e areia: o acerto de tom abaixo entra aos poucos neste trecho
CLAREIA = 1.22                  # vista de longe, a área de grãos lê mais escura que a praia pintada em volta (um grão sombreia o outro): mancha de 40 cm no fim da subida


MOLHA = os.environ.get('CHAO_MOLHA', 'forte')          # 'antes' volta à umidade fraca, para comparar
ESCURECE = dict(forte=((.36, .345, .33), (.40, .385, .37), .06), antes=((.70, .68, .66), (.76, .745, .73), .15))[MOLHA]          # quanto da cor fica na areia cavada, ainda úmida: nos grãos, no pó entre eles; e quanto da umidade resta vista de longe (ela seca na subida da câmera)


BARRO = float(os.environ.get('CHAO_BARRO', .75)) * (MOLHA != 'antes'), (.020, .0175, .0150)          # pó fino molhado colado no grão: apaga o salpico claro e o brilho, e a areia cavada lê junta


def _encharca(n, u):
    """a areia cavada lê úmida por inteiro, não só no alto do monte"""
    return u if MOLHA == 'antes' else n.faixa(u, .12, .68)


SECA = (22.8, 26.5)          # a areia cavada seca enquanto a câmera da D2 sobe (segundos do relógio da cena): de longe a praia parece intacta


def _agua(n, u, longe):
    """quanto de água a areia cavada mostra: some de longe (câmera que viaja) e com o relógio (`Areia.atualiza` põe o valor do nó `seca`)"""
    fica = n('ShaderNodeValue'); fica.node.name = 'seca'; fica.node.outputs[0].default_value = 1.; return n.vezes(fica, n.vezes(_encharca(n, u), n.faixa(longe, 0, 1, 1., ESCURECE[2], False)))


def _de_longe(n):
    """0 de perto e em toda câmera que não viaja; 1 quando a câmera que viaja já está longe"""
    liga = n('ShaderNodeValue'); liga.node.name = 'viaja_liga'; liga.node.outputs[0].default_value = 0.; return n.vezes(liga, n.faixa(n.no('ShaderNodeCameraData').outputs['View Distance'], *DE_LONGE))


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
    longe = _de_longe(n); agua = _agua(n, molhado, longe); cor = n.mistura(agua, cor, n.mistura(BARRO[0], n.mistura(1., cor, ESCURECE[0], 'MULTIPLY'), BARRO[1])); cor = n.vetor('SCALE', cor); n.liga(n.faixa(longe, 0, 1, 1., CLAREIA, False), cor.node.inputs['Scale'])
    p = n.no('ShaderNodeBsdfPrincipled', entra={'Base Color': cor, 'Roughness': n.faixa(salpico, .36, .64, aspero * 1.35, aspero * .55, False), 'Specular IOR Level': n.faixa(agua, 0, 1, brilho, brilho * (1 - .8 * BARRO[0]), False)})
    if mineral != 'vidro': n.liga(n.relevo(n.soma(salpico, n.vezes(fino, .5)), .000045, .9), p.inputs['Normal'])
    if mineral == 'vidro': n.liga(n.faixa(agua, 0, 1, .72, .72 * (1 - BARRO[0]), False), p.inputs['Transmission Weight']); p.inputs['IOR'].default_value = 1.54
    if mineral == 'oliva': p.inputs['Transmission Weight'].default_value = .30; p.inputs['IOR'].default_value = 1.65
    fecha(n, p.outputs[0]); return m


def colecao_graos(nivel, graudo=None):
    """as formas em dois tamanhos de malha: primeiro a do grão comum, depois a do graúdo"""
    c = bpy.data.collections.new('graos'); tintas = {m: tinta_grao(m) for m in graos.NOMES}
    for k, (m, V, F) in enumerate(graos.formas(nivel) + graos.formas(graudo or nivel)): me = malha(f'grao_{k:03d}', V, F, [tintas[m]]); me.set_sharp_from_angle(angle=math.radians(24)); objeto(me.name, me, c)
    return c


# quanto a areia de grãos de verdade brilha em relação à malha pintada, pelo cosseno do ângulo entre quem olha e o sol (1 = sol atrás da câmera).
# Os grãos fazem sombra uns nos outros; a malha não. Medido em prova_angulo.py. `Areia.atualiza` liga sozinho em toda tinta de areia da cena (a do CHÃO e a da PRAIA), pelo sol mais forte; CHAO_FASE=0 desliga
# Medido com D = 0, 53, 90 e 135 graus no chão e câmera a 20 e 30 graus de altura: a mesma curva serve às duas alturas. 1 perto de cosseno 0,4, onde a exposição foi acertada
FASE_PADRAO = 1.
FASE = [(-1., (3.1, 2.8, 2.1)), (-.52, (2.32, 2.17, 1.73)), (-.42, (2.12, 2.01, 1.63)), (.13, (1.145, 1.14, 1.105)), (.42, (1., 1., 1.)), (.65, (.869, .872, .887)), (1., (.895, .89, .898))]


def _fase(n, geo, perto):
    c = n('ShaderNodeVectorMath', geo.outputs['Incoming'], de='Value', operation='DOT_PRODUCT'); c.node.name = 'fase_sol'; c.node.inputs[1].default_value = (0, 0, 1)
    f = n.vetor('SCALE', n.rampa(n.faixa(c, -1, 1, 0, 1, False), [((x + 1) / 2, tuple(v / 4 for v in y)) for x, y in FASE])); f.node.inputs['Scale'].default_value = 4.; liga = n('ShaderNodeValue'); liga.node.name = 'fase_liga'; liga.node.outputs[0].default_value = 0.
    return n.mistura(n.vezes(liga, n.conta('SUBTRACT', 1., perto)), (1., 1., 1.), f)


_fase_posta = None


def acerta_fase(cena):
    """põe o fator de ângulo no valor padrão; refaz se o sol mudou ou se nasceu tinta nova. Quem chamar `liga_fase` na mão manda a partir dali"""
    global _fase_posta
    if _fase_posta == 'na mão': return
    sois = [o for o in cena.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
    if not sois: return
    bpy.context.view_layer.update(); s = max(sois, key=lambda o: o.data.energy); v = tuple(round(float(q), 5) for q in s.matrix_world.to_3x3().col[2]); n = sum(1 for m in bpy.data.materials if m.node_tree and 'fase_liga' in m.node_tree.nodes)
    if _fase_posta != (v, n): liga_fase(cena, v, float(os.environ.get('CHAO_FASE', FASE_PADRAO))); _fase_posta = (v, n)


def liga_fase(cena=None, sol=None, quanto=1.):
    """liga (ou desliga, com quanto=0) o fator de ângulo em todas as tintas feitas com `tinta_areia`, a do CHÃO e a da PRAIA. `sol` = direção de onde vem a luz; sem ela, usa o sol mais forte da cena. Chamar depois de pôr o sol"""
    global _fase_posta; _fase_posta = 'na mão'
    if sol is None: s = max((o for o in (cena or bpy.context.scene).objects if o.type == 'LIGHT' and o.data.type == 'SUN'), key=lambda o: o.data.energy); bpy.context.view_layer.update(); sol = s.matrix_world.to_3x3().col[2]
    v = np.array(sol, float); v /= np.linalg.norm(v); ligadas = []
    for m in bpy.data.materials:
        if m.node_tree and 'fase_liga' in m.node_tree.nodes: m.node_tree.nodes['fase_liga'].outputs[0].default_value = quanto; m.node_tree.nodes['fase_sol'].inputs[1].default_value = v; ligadas.append(m.name)
    print('FASE', quanto, np.round(v, 3), ligadas, flush=True); return ligadas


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
    cor = n.mistura(1., cor, (1.01, 1.04, 1.055), 'MULTIPLY')                  # o mesmo tom dos grãos de verdade (prova_cor.py)
    # entre os grãos de verdade a malha é só o pó fino e escuro que enche os vãos
    perto = atr('perto'); c0, d0, s0, _ = casas(.17, [(0, meio['basalto']), (.62, meio['cinza']), (.90, meio['ferrugem']), (.94, tuple(.5 * v for v in meio['claro']))], .05); cor = n.mistura(perto, cor, n.mistura(1., c0, (.74, .75, .78), 'MULTIPLY'))
    alto = _de_longe(n); cor = n.mistura(_agua(n, umido, alto), cor, n.mistura(1., cor, ESCURECE[1], 'MULTIPLY')); cor = n.vetor('SCALE', cor); n.liga(n.faixa(n.vezes(alto, perto), 0, 1, 1., CLAREIA, False), cor.node.inputs['Scale'])
    cor = n.vetor('MULTIPLY', cor, _fase(n, geo, perto))
    grao = n.soma(n.conta('SUBTRACT', 1., d1), n.vezes(graudo, n.conta('SUBTRACT', 1.3, d2)))
    miudo = n.soma(n.vezes(n.ruido(pos, 62., 2., .6), .0022), n.vezes(n.ruido(pos, 170., 1., .5), .0010)); longe = n.faixa(n('ShaderNodeVectorMath', pos, de='Value', operation='LENGTH'), .55, 1.05)          # de um metro para fora não há grão de verdade: caroço de 6 a 16 mm com 1 a 2 mm de altura, que a câmera alta ainda enxerga
    nrm = n.relevo(n.soma(n.mistura(perto, n.vezes(grao, .00030), n.vezes(n.conta('SUBTRACT', 1., d0), .00010)), n.vezes(miudo, n.vezes(longe, n.conta('SUBTRACT', 1., perto)))), 1., .9)
    difuso = n('ShaderNodeBsdfDiffuse', cor, 1., nrm)
    solta = n.vetor('NORMALIZE', n.vetor('ADD', geo.outputs['Normal'], n.vetor('SCALE', n.vetor('SUBTRACT', r1, (.5, .5, .5)))))
    faisca = n('ShaderNodeBsdfGlossy', entra={'Color': (.8, .78, .74), 'Roughness': .16, 'Normal': solta})
    fecha(n, n('ShaderNodeMixShader', n.vezes(n.vezes(n.conta('GREATER_THAN', s1.outputs[0], .95), .35), n.conta('SUBTRACT', 1., perto)), difuso, faisca)); return m


def passos(ate, fino, fino_ate, cresce, teto=.006):
    """distâncias da grade a partir do centro: passo fixo até `fino_ate`, depois cada passo `cresce` vezes o anterior, até `teto`"""
    l = list(np.arange(0, fino_ate, fino)); d = fino
    while l[-1] < ate: d = min(d * cresce, teto); l.append(l[-1] + d)
    return np.array(l)


def _faces(n, m): i = np.arange(n * m).reshape(n, m); return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)


PERTO = .80                      # meio lado do quadrado de malha fina; dali em diante vale o leque


PASSO_ONDA = .010                # a marca de vento tem 4 a 8 cm de crista a crista: com casa maior que 1 cm ela vira dobra mole e perde a encosta na sombra


def _linhas(a, b, passo, ate=60., cresce=1.03):
    """passo igual entre a e b; para fora dali, cada casa 3% maior que a anterior, até `ate` metros"""
    fora = [b]; d = passo
    while fora[-1] - b < ate: d *= cresce; fora.append(fora[-1] + d)
    m = np.linspace(a, b, int((b - a) / passo) + 1); q = np.array(fora[1:]); return np.concatenate([(a + b) - q[::-1], m, q])


def relevo_malha(olho, fino, fino_ate):
    """(pontos, faces): grade fina em volta de onde a câmera olha de perto e, além dela, até 60 m: um leque que parte da câmera, se ela quase não anda; uma grade de 1 cm em tudo o que aparece até 6,5 m da cova, se ela viaja"""
    c = olho.alvo; lx, ly = (passos(PERTO, fino, f, 1.035, .0025 if olho.viaja else .006) for f in fino_ate); xs, ys = c[0] + np.concatenate([-lx[:0:-1], lx]), c[1] + np.concatenate([-ly[:0:-1], ly]); X, Y = np.meshgrid(xs, ys); Z = chao.altura(X, Y, 0., parada=True)
    if olho.viaja: r = np.hypot(X - c[0], Y - c[1]); some = lambda de, ate, torto, mm, s: 1 - graos.suave(r + torto * chao.ruido(X, Y, mm, s), de, ate); Z = Z + graos.pele(X, Y, some(.11, .24, .05, .08, 2205)) * some(.42, .70, .16, .17, 2203)          # a aspereza some aos poucos e com contorno torto antes de a casa da malha ficar maior que ela: quando sumia de uma vez, a câmera alta via uma linha reta
    else: Z = Z + graos.pele(X, Y)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); F = _faces(len(ys), len(xs))
    if olho.viaja:
        x, y = (v.ravel() for v in np.meshgrid(np.arange(-6.5, 6.51, .1), np.arange(-6.5, 6.51, .1))); v = olho.ve(x, y, chao.altura(x, y, 0., parada=True), .05)[0] & (np.hypot(x, y) < 6.5); x, y = np.append(x[v], c[:1]), np.append(y[v], c[1:2]); X, Y = np.meshgrid(_linhas(x.min() - .1, x.max() + .1, PASSO_ONDA), _linhas(y.min() - .1, y.max() + .1, PASSO_ONDA))
    else:
        A = []
        for pos, R, tx, ty, *_ in olho.poses:
            for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): d = R @ np.array([a * tx, b * ty, -1.]); A.append(math.atan2(d[1], d[0]) - math.pi / 2)
        A = (np.array(A) + math.pi) % (2 * math.pi) - math.pi; a0, a1 = A.min() - .06, A.max() + .06; dentro = np.linspace(a0, a1, int((a1 - a0) / math.radians(.085))); az = math.pi / 2 + np.concatenate([dentro, np.linspace(a1, a0 + 2 * math.pi, 90)[1:]]); r = [.35]; d = 0.
        g = np.linspace(0, 2 * math.pi, 180); longe = any(olho.ve(u * np.cos(g), u * np.sin(g), chao.altura(u * np.cos(g), u * np.sin(g), 0., parada=True))[0].any() for u in (1.6, 2.5, 4., 6.))          # P3 e P4 olham para baixo: não pagam a malha de 1 cm
        while r[-1] < 60.: d = min(r[-1] * .0068, (PASSO_ONDA if r[-1] < 7. else d * 1.03) if longe else 9.); r.append(r[-1] + d)
        Q, Az = np.meshgrid(np.array(r), az, indexing='ij'); X, Y = olho.pos[0] + Q * np.cos(Az), olho.pos[1] + Q * np.sin(Az)
    sob = (np.abs(X - c[0]) < PERTO - .03) & (np.abs(Y - c[1]) < PERTO - .03); Z = chao.altura(X, Y, 0., parada=True) - .0010 * sob; G = _faces(*X.shape); G = G[~sob.ravel()[G].all(1)]
    F = np.concatenate([F, G + len(V)]); V = np.concatenate([V, np.stack([X, Y, Z], -1).reshape(-1, 3)]); usa = np.zeros(len(V), bool); usa[F] = True; n = np.cumsum(usa) - 1; return V[usa], n[F]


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
        L = np.array([p[0] for p in self.poses]); self.viaja = bool(np.linalg.norm(L - L[0], axis=1).max() > .5); juntas = [min(self.poses, key=lambda p: p[5])] if self.viaja else self.poses          # câmera que viaja: o grão mora onde ela olhou mais de perto
        self.pos = np.mean([p[0] for p in juntas], 0); self.alvo = np.mean([p[0] - p[1][:, 2] * p[5] for p in juntas], 0)

    def chance(self, x, y, z, meio, faixa, larga=.20):
        """para câmera que viaja: a chance de haver grão de verdade, pelo tamanho dele na tela no melhor momento. Em volta de cada quadro a chance cai até 0 em até `larga` metros, com contorno torto: o que a câmera vê depois, de longe, não mostra a linha do quadro antigo"""
        P = np.stack([x, y, z], -1); torto = larga * np.clip(.65 + .35 * chao.ruido(x, y, .11, 2101) + .25 * chao.ruido(x, y, .035, 2102), .40, 1.); tem = np.zeros(P.shape[:-1])
        for pos, R, tx, ty, px, _ in self.poses:
            q = (P - pos) @ R; d = np.maximum(-q[..., 2], .004); fora = np.maximum(np.maximum(np.abs(q[..., 0]) - tx * d, np.abs(q[..., 1]) - ty * d), 0); tem = np.maximum(tem, (q[..., 2] < -.004) * graos.suave(fora, torto, 0.) * graos.suave(meio / (d * px), *faixa))
        return tem

    def ve(self, x, y, z, folga=.015):
        """(aparece em algum momento, quantos metros tem um pixel ali no momento mais perto)"""
        P = np.stack([x, y, z], -1); viu = np.zeros(P.shape[:-1], bool); mpp = np.full(P.shape[:-1], 9.)
        for pos, R, tx, ty, px, _ in self.poses:
            q = (P - pos) @ R; d = -q[..., 2]; v = (d > .004) & (np.abs(q[..., 0]) < tx * np.maximum(d, 0) + folga) & (np.abs(q[..., 1]) < ty * np.maximum(d, 0) + folga); viu |= v; mpp = np.where(v, np.minimum(mpp, d * px), mpp)
        return viu, mpp


VAO = -.00010                    # quanto a areia fina fica abaixo do mapa dos grãos simulados; negativo enterra mais
GRAO_PX = (.8, 2.3)              # o grão de verdade entra aos poucos entre estes tamanhos na tela, em pixels


def graos_da_foto(olho, t=0., px=GRAO_PX, ladrilho=.04, longe=1.6, camadas=('grosso', 'fino', 'graudo'), fora_de=None):
    """sorteia só onde a câmera vê e só enquanto o grão tem tamanho na tela; some aos poucos entre px[0] e px[1] pixels"""
    k = np.arange(math.floor((olho.pos[0] - longe) / ladrilho), math.ceil((olho.pos[0] + longe) / ladrilho)); l = np.arange(math.floor((olho.pos[1] - longe) / ladrilho), math.ceil((olho.pos[1] + longe) / ladrilho))
    K, L = (v.ravel() for v in np.meshgrid(k, l)); cx, cy = (K + .5) * ladrilho, (L + .5) * ladrilho; cz = chao.altura(cx, cy, t); ok, mpp = olho.ve(cx, cy, cz, .75 * ladrilho + .01 + .20 * olho.viaja); partes = []
    for c in camadas:
        meio = graos.CAMADAS[c][1]; perto = ok & (meio / np.maximum(mpp - .75 * ladrilho * olho.poses[0][4], 1e-7) > px[0] * .9)

        def filtro(x, y, z, d):
            if olho.viaja: v = olho.chance(x, y, z, meio, px)
            else: v, m = olho.ve(x, y, z); v = v * graos.suave(meio / m, *px)
            return v * ~fora_de(x, y) if fora_de else v
        partes += [graos.sorteia(c, (a * ladrilho, (a + 1) * ladrilho, b * ladrilho, (b + 1) * ladrilho), filtro, t) for a, b in zip(K[perto], L[perto])]
    g = graos.junta(partes or [graos.sorteia('grosso', (0, ladrilho, 0, ladrilho), lambda x, y, z, d: 0 * x, t)]); print('GRAOS', len(g['tom']), 'em', int(ok.sum()), 'ladrilhos', flush=True); return g


MALHA = {'macro': (.00025, (.045, .05)), 'media': (.0005, (.11, .11)), 'aberta': (.0009, (.26, .24))}       # passo fino e até onde, por lente
NIVEL = {'macro': (3, 4), 'media': (2, 3), 'aberta': (1, 2)}


class Areia:
    """O chão montado na cena: parte parada (feita uma vez) e parte viva (refeita a cada `atualiza`)"""
    def __init__(self, cena, detalhe='media', t=0., quadros=None, coisas=True, provisao=True):
        import vivo
        t0 = time.time(); self.olho = Olho(cena, quadros); self.detalhe = detalhe; self.reacao = vivo.reacao(); self.passos = chao.passos(); alvo = self.olho.alvo
        V, F = relevo_malha(self.olho, *MALHA[detalhe]); tinta = tinta_areia()
        caixa = self.reacao.caixa if self.reacao else None
        self.na_caixa = (lambda x, y, f=.0012: (x > caixa[0] + f) & (x < caixa[3] - f) & (y > caixa[1] + f) & (y < caixa[4] - f)) if caixa is not None else (lambda x, y, f=0: np.zeros(np.shape(x), bool))
        x, y = V[:, :2].T; viva = self.na_caixa(x, y, 0) | vivo.perto_de_pisada(V, self.passos); Fv = viva[F].all(1); _, mpp = self.olho.ve(*V.T, folga=.05); meio = graos.CAMADAS['grosso'][1]; perto = self.olho.chance(*V.T, meio, GRAO_PX) if self.olho.viaja else graos.suave(meio / mpp, *GRAO_PX)          # o pó escuro dos vãos só onde há grão em cima: a conta tem de ser a mesma do sorteio

        def monta_malha(nome, F):
            usa = np.zeros(len(V), bool); usa[F] = True; n = np.cumsum(usa) - 1; P = V[usa].astype(float); me = malha(nome, P - np.array([0, 0, .00012]), n[F], [tinta]); atributo(me, 'claro', graos.claro(P[:, 0], P[:, 1])); atributo(me, 'umido', chao.umido(P[:, 0], P[:, 1], 0.)); atributo(me, 'perto', perto[usa]); return objeto(nome, me), P
        self.chao, _ = monta_malha('chao', F[~Fv]); self.viva_malha = None
        if Fv.any():
            self.viva_malha, P = monta_malha('chao_vivo', F[Fv]); self.XY = P[:, :2]; x, y = self.XY.T; self.Z0 = P[:, 2] - .00012
            if self.reacao: self.dentro = self.reacao.vale(x, y) * self.na_caixa(x, y, 0)
        print('CHAO', len(V), 'pontos', len(F) * 2, 'triangulos', round(time.time() - t0, 1), 's', flush=True)
        self.col = colecao_graos(*NIVEL[detalhe]); parada, viva = arvore_instancias(self.col), arvore_instancias(self.col, True); self.viva = viva
        if self.reacao: self.reacao.escolhe(self.olho, GRAO_PX)
        tomado = (lambda x, y: self.na_caixa(x, y, 0) & (chao.acaso((x * 1e6).astype(int), (y * 1e6).astype(int), 97) < self.reacao.vale(x, y))) if self.reacao else None
        for m in bpy.data.materials:
            if m.node_tree and 'viaja_liga' in m.node_tree.nodes: m.node_tree.nodes['viaja_liga'].outputs[0].default_value = float(self.olho.viaja)
        g = graos_da_foto(self.olho, 0., fora_de=tomado); mexe = vivo.perto_de_pisada(g['pos'], self.passos); self.pisados = {k: v[mexe] for k, v in g.items()}; self.total = len(mexe)
        planta('graos_parados', {k: v[~mexe] for k, v in g.items()}, parada); self.provisao = None
        if coisas or provisao:
            import coisas as co
            if coisas:
                em_cima = co.polvilha(co.monta())
                if em_cima: planta('graos_em_cima', em_cima, parada)
            if provisao: self.provisao = co.provisao()
        print('MONTADO', round(time.time() - t0, 1), 's;', int(mexe.sum()), 'grãos pisáveis', flush=True); self.atualiza(cena, t)

    def atualiza(self, cena, t):
        import vivo; acerta_fase(cena); fica = 1. - float(chao.suave(t, *SECA))
        for m in bpy.data.materials:
            if m.node_tree and 'seca' in m.node_tree.nodes: m.node_tree.nodes['seca'].outputs[0].default_value = fica
        if self.viva_malha:
            x, y = self.XY.T; z = self.Z0 + chao.mexida(x, y, t)
            if self.reacao: m = np.flatnonzero(self.dentro > 0); z[m] += (self.reacao.piso(x[m], y[m], t) - VAO - z[m]) * self.dentro[m]
            me = self.viva_malha.data; me.vertices.foreach_set('co', np.column_stack([x, y, z]).astype(np.float32).ravel()); me.update()
        P = []
        if len(self.pisados['tom']): P.append(vivo.pisa(self.pisados, self.passos, t))
        pingo = vivo.pingos(self.passos, t)
        if pingo: P.append(pingo)
        if self.reacao: P += self.reacao.graos(t)
        if P: planta('graos_vivos', graos.junta([{k: p[k] for k, _ in ATRIBUTOS} | {'pos': p['pos'], 'vel': RASTRO * p['vel']} for p in P]), self.viva); self.viva.nodes['T'].outputs[0].default_value = cena.frame_current_final / (cena.render.fps / cena.render.fps_base)
        col = bpy.data.collections.get('torroes'); pelotas = self.reacao.torroes(t) if self.reacao and col else None
        if pelotas:
            if not getattr(self, 'viva_torroes', None): self.viva_torroes = arvore_instancias(col, True)
            pelotas['vel'] = RASTRO * pelotas['vel']; planta('torroes_vivos', pelotas, self.viva_torroes); self.viva_torroes.nodes['T'].outputs[0].default_value = self.viva.nodes['T'].outputs[0].default_value
        if self.provisao and not self.provisao.animation_data:
            import puxa
            from mathutils import Matrix
            self.provisao.matrix_world = Matrix(puxa.provisao(t).tolist())


def monta(cena, detalhe='media', t=0., **k): return Areia(cena, detalhe, t, **k)
