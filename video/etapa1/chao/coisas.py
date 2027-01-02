"""O que está espalhado na areia, cada coisa onde o vento ou o mar a deixaria. Nenhum bicho.
Lugar fixo: a planta rasteira (chao.PLANTA) e a concha quebrada (chao.CONCHA), sinais para o público reconhecer o ponto."""
import bpy, math, os, urllib.request
import numpy as np
from mathutils import Euler, Matrix, Vector
import chao, graos, planta
from chao import acaso, ruido, suave
from fios import fios, junta_malhas, treme
from nos import Nos, material, fecha, malha, atributo, objeto

INSUMO = 'https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/chao_coisas_v1.blend'
PO = (.235, .218, .197)             # poeira da própria areia


def _peca(nome, tipo='FLOAT'): return lambda n: n('ShaderNodeAttribute', de='Fac', attribute_name=nome)


def _empoeira(n, cor, quanto=.35, escala=900.):
    """areia fina pousada no que olha para cima"""
    geo = n.no('ShaderNodeNewGeometry'); cima = n('ShaderNodeSeparateXYZ', geo.outputs['Normal'], de='Z')
    return n.mistura(n.vezes(n.faixa(cima, .35, .95, 0, quanto), n.faixa(n.ruido(geo.outputs['Position'], escala, 4., .7), .42, .62, 0, 1)), cor, PO)


def tinta_planta():
    m, n = material('planta_rasteira'); geo = n.no('ShaderNodeNewGeometry'); onde = geo.outputs['Position']
    ao, tom, tipo, seco = (_peca(k)(n) for k in ('ao', 'tom', 'tipo', 'seco')); miudo = n.ruido(onde, 1400., 4., .65)
    folha = n.mistura(tom, (.150, .185, .042), (.285, .290, .085))
    folha = n.mistura(n.faixa(ao, .34, 0, 0, .55), folha, (.36, .35, .18)); folha = n.mistura(n.vezes(n.faixa(ao, .66, 1., 0, .75), n.faixa(tom, .2, .9, .35, 1)), folha, (.300, .105, .055))
    folha = n.mistura(n.faixa(miudo, .40, .70, 0, .30), folha, (.10, .105, .030))
    morta = n.mistura(miudo, (.105, .060, .032), (.330, .225, .120)); folha = n.mistura(seco, folha, morta)
    caule = n.mistura(n.ruido(onde, 420., 5., .7), (.235, .105, .070), (.420, .235, .165)); caule = n.mistura(n.faixa(miudo, .55, .72, 0, .6), caule, (.130, .075, .050))
    raiz = n.mistura(tom, (.085, .055, .035), (.190, .130, .085))
    cor = n.mistura(n.conta('GREATER_THAN', tipo, .5), caule, folha); cor = n.mistura(n.conta('GREATER_THAN', tipo, 1.5), cor, raiz); cor = _empoeira(n, cor, .42)
    viva = n.vezes(n.conta('GREATER_THAN', tipo, .5), n.conta('SUBTRACT', 1., seco))
    p = n.no('ShaderNodeBsdfPrincipled', entra={'Base Color': cor, 'Roughness': n.faixa(viva, 0, 1, .82, .46, False), 'Specular IOR Level': .45, 'Subsurface Weight': n.vezes(viva, .22), 'Subsurface Radius': (.7, 1., .3), 'Subsurface Scale': .0010, 'Normal': n.relevo(miudo, .00010, .8)})
    fecha(n, p.outputs[0]); return m


def tinta_pedra(nome, escura, clara, bolhas=.5):
    """rocha vulcânica: manchada, furada de bolhas, com crosta clara nas quinas e areia em cima. A peça mede 1 no próprio referencial"""
    m, n = material(nome); tom = n.conta('FRACT', n.soma(n('ShaderNodeAttribute', de='Fac', attribute_type='INSTANCER', attribute_name='tom'), n('ShaderNodeObjectInfo', de='Random')))
    onde = n.vetor('ADD', n('ShaderNodeTexCoord', de='Object'), n('ShaderNodeCombineXYZ', n.vezes(tom, 41.), n.vezes(tom, 17.), n.vezes(tom, 29.))); torto = n.vetor('ADD', onde, n.vetor('SCALE', n('ShaderNodeTexNoise', de='Color', entra={'Vector': onde, 'Scale': 9., 'Detail': 3.}))); torto.node.inputs[1].links[0].from_node.inputs['Scale'].default_value = .10
    grosso, fino = n.ruido(onde, 5., 8., .68), n.ruido(onde, 46., 5., .7); cor = n.mistura(n.faixa(grosso, .34, .68), escura, clara); cor = n.mistura(n.faixa(fino, .58, .72, 0, .55), cor, (.26, .245, .225)); cor = n.mistura(n.faixa(fino, .44, .30, 0, .7), cor, tuple(v * .35 for v in escura))
    furo = lambda escala, corte: n.faixa(n('ShaderNodeTexVoronoi', de='Distance', entra={'Vector': torto, 'Scale': escala, 'Randomness': 1.}), corte, corte * .55, 0, 1)
    f = n.conta('MAXIMUM', n.vezes(furo(13., .26), n.faixa(n.ruido(onde, 3., 2.), .42, .60)), n.vezes(furo(31., .30), n.faixa(n.ruido(onde, 4.3, 2.), .40, .62))); f = n.vezes(f, bolhas * 2 if bolhas < .5 else 1.)
    cor = n.mistura(n.vezes(f, .80), cor, tuple(v * .22 for v in escura)); cor = n.mistura(n.faixa(tom, 0, 1, 0, .30, False), cor, (.155, .135, .110)); cor = _empoeira(n, cor, .55, 520.)
    alt = n.soma(n.vezes(grosso, .55), n.conta('SUBTRACT', n.vezes(fino, .22), n.vezes(f, .42)))
    p = n.no('ShaderNodeBsdfPrincipled', entra={'Base Color': cor, 'Roughness': n.faixa(fino, .3, .7, .92, .66, False), 'Specular IOR Level': .4, 'Normal': n('ShaderNodeBump', entra={'Height': alt, 'Distance': .10, 'Strength': .75})}); p.inputs['Normal'].links[0].from_node.inputs['Distance'].default_value = .10
    fecha(n, p.outputs[0]); return m


def tinta_alga(nome='alga_seca', clara=1.):
    """alga parda seca: dourado-oliva no corpo fino, quase preta onde dobra, com sal e deixando passar um pouco de luz"""
    m, n = material(nome); onde = n('ShaderNodeTexCoord', de='Object'); ao, tom, tipo = (_peca(k)(n) for k in ('ao', 'tom', 'tipo'))
    mancha, risco = n.ruido(onde, 420., 5., .65), n.ruido(n('ShaderNodeCombineXYZ', n.vezes(ao, 9.), n.vezes(tom, 91.), 0.), 3.2, 4., .7); k = clara
    cor = n.mistura(tom, (.120 * k, .078 * k, .022 * k), (.360 * k, .255 * k, .082 * k)); cor = n.mistura(n.faixa(risco, .36, .66, 0, .65), cor, (.235 * k, .190 * k, .060 * k)); cor = n.mistura(n.faixa(mancha, .55, .36, 0, .70), cor, (.050, .032, .014))
    cor = n.mistura(n.faixa(ao, .84, 1., 0, .55), cor, (.400 * k, .300 * k, .130 * k)); cor = n.mistura(n.faixa(n.ruido(onde, 1900., 2.), .60, .72, 0, .55), cor, (.50, .46, .39)); cor = n.mistura(n.faixa(tipo, 2.5, 3., 0, .5), cor, (.300 * k, .185 * k, .060 * k))
    rel = n.relevo(n.soma(risco, n.vezes(mancha, .8)), .00016, .9); p = n.no('ShaderNodeBsdfPrincipled', entra={'Base Color': cor, 'Roughness': n.faixa(mancha, .3, .7, .68, .40, False), 'Specular IOR Level': .5, 'Normal': rel})
    passa = n('ShaderNodeBsdfTranslucent', n.mistura(.35, cor, (.55, .33, .07)), rel); fecha(n, n('ShaderNodeMixShader', n.faixa(tipo, 0, 1, .16, .34, False), p.outputs[0], passa)); return m


def _malha_com(nome, partes, mat, **atr):
    me = malha(nome, partes[0], partes[1], [mat])
    for k, v in atr.items(): atributo(me, k, v)
    return me


def _poe(o, x, y, enterra, giro=(0, 0, 0), escala=1., t=0.):
    """assenta pela parte de baixo: `enterra` = fração da altura que fica sob a areia, acompanhando a inclinação do chão"""
    n = Vector(chao.normal(x, y, t)); R = Vector((0, 0, 1)).rotation_difference(n).to_matrix() @ Euler(giro).to_matrix(); V = np.array([v.co for v in o.data.vertices]) * escala @ np.array(R).T
    z = float(chao.altura(x, y, t)) - V[:, 2].min() - enterra * np.ptp(V[:, 2]); o.matrix_world = Matrix.Translation((x, y, z)) @ R.to_4x4() @ Matrix.Scale(escala, 4); return o


def ramo(nome='planta_rasteira', pontos=chao.PLANTA, semente=4, tam=1., mat=None):
    V, F, ao, tom, tipo, seco = planta.monta(pontos, chao.altura, semente, tam); return objeto(nome, _malha_com(nome, (V, F), mat or tinta_planta(), ao=ao, tom=tom, tipo=tipo, seco=seco))


def escaneados():
    """concha quebrada, cacos e craca, já cortados (coisas_corta.py)"""
    arq = f"{os.environ.get('PH', '.')}/chao_coisas_v1.blend"
    if not os.path.exists(arq): urllib.request.urlretrieve(INSUMO, arq)
    with bpy.data.libraries.load(arq) as (de, para): para.objects = de.objects
    for m in bpy.data.materials:                # gasto de sol e sal: menos brilho, um pouco da areia por cima
        if m.use_nodes and m.node_tree.nodes.get('Principled BSDF') and not m.get('chao'):
            p = m.node_tree.nodes['Principled BSDF']; n = Nos(m.node_tree); e = p.inputs['Base Color']; cor = e.links[0].from_socket if e.links else tuple(e.default_value)[:3]; m['chao'] = 1
            n.a.links.new(_empoeira(n, n.mistura(.22, cor, (.62, .55, .45)), .22), e); p.inputs['Specular IOR Level'].default_value = .35
            if not p.inputs['Roughness'].links: p.inputs['Roughness'].default_value = .62
    return {o.name: o for o in para.objects if o}


def _livre(x, y, folga=0.):
    """1 onde pode ficar coisa solta; 0 no buraco, no monte, no caminho do bicho, na concha e no ramo"""
    (x0, y0), c = chao.PARADA, chao.CORREDOR; ok = np.hypot(x, y) > .088 + folga; ok &= ~((y > c[0] - folga) & (y < c[1] + folga) & (x > -.10) & (x < .62)); ok &= np.hypot(x - chao.CONCHA[0], y - chao.CONCHA[1]) > .026 + folga
    C, _ = planta.curva(chao.PLANTA, .004); d = np.min(np.hypot(np.ravel(x)[:, None] - C[:, 0], np.ravel(y)[:, None] - C[:, 1]), 1).reshape(np.shape(x)); return ok & (d > .007 + folga)


def mare_velha(x): return .335 + .050 * np.sin(x * 3.1 + .6) + .018 * np.sin(x * 9.7)          # linha onde a última ressaca largou alga, graveto e caco


def espalha(n, semente, perto_da_mare=0., cava=0., raio=1.1, folga=0., meio=(.05, .15)):
    """sorteia lugares: mais nas cavas da onda de areia, em grupos, e perto da linha de maré velha quando pedido"""
    k = np.arange(n * 14); s = lambda q: acaso(k, 0 * k + q, 900 + semente); r, a = raio * np.sqrt(s(1)), 2 * np.pi * s(2); x, y = meio[0] + r * np.cos(a), meio[1] + r * np.sin(a)
    onda, mancha = chao._onda(x, y); p = np.exp(-cava * onda * mancha) * (.25 + suave(ruido(x, y, .11, 71 + semente), -.3, .6)) * np.exp(-.5 * (r / (.55 * raio)) ** 2)
    if perto_da_mare: p = p * ((1 - perto_da_mare) + perto_da_mare * 6 * np.exp(-((y - mare_velha(x)) / .030) ** 2))
    p = p * _livre(x, y, folga); ordem = np.argsort(-np.log(np.maximum(s(3), 1e-9)) / np.maximum(p, 1e-9), kind='stable')[:n]; return x[ordem], y[ordem], np.stack([s(4), s(5), s(6), s(7)], 1)[ordem]


def pedra(nome, semente, nivel, mat, **forma):
    V, F = graos.pedrinha(semente, nivel=nivel, **dict(dict(cortes=11, quina=14, eixos=(1, .84, .66), caroco=.16, rugoso=.030, covas=14), **forma)); return malha(nome, V, F, [mat])


def torroes(quantos=5):
    """pelotas de areia úmida que se soltaram da escavação: muitos grãos grudados numa malha só"""
    fs, saida = graos.formas(1), []; ordem = [m for m in graos.NOMES]; mats = [bpy.data.materials['grao_' + m] for m in ordem]; parte = np.cumsum([graos.MINERAIS[m][0] for m in ordem])
    for k in range(quantos):
        g = np.random.default_rng(300 + k); B, _ = graos.pedrinha(400 + k, nivel=4, cortes=9, quina=7, eixos=(1, .86, .74), caroco=.20, rugoso=.05, covas=3); r = .0030; n = 640; i = g.choice(len(B), n, replace=len(B) < n); P = B[i] * r * 2 * g.uniform(.92, 1.0, (n, 1)); V, F, M = [], [], []; base = 0
        for p in P:
            q = min(int(np.searchsorted(parte / parte[-1], g.random())), len(ordem) - 1); _, v, f = fs[q * graos.FORMAS + g.integers(graos.FORMAS)]; d = np.clip(.00046 * np.exp(.3 * g.normal()), .00026, .0009); R = np.array(Euler(g.uniform(0, 6.283, 3)).to_matrix()); V.append(p + v @ R.T * d); F.append(f + base); M.append(np.full(len(f), q)); base += len(v)
        me = malha(f'torrao_{k}', np.concatenate(V), np.concatenate(F), mats); me.polygons.foreach_set('material_index', np.concatenate(M).astype(np.int32)); saida.append(me)
    return saida


def polvilha(pecas, semente=5, por_cm2=150., teto=60000):
    """grãos pousados no que olha para cima, mais onde a peça forma cuia. pecas = [(objeto, cobertura de 0 a 1, tamanho do grão)]"""
    P = []
    for k, (o, cobre, tam) in enumerate(pecas):
        g = np.random.default_rng(semente * 1000 + k); me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
        N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); A = np.linalg.norm(N, axis=1) / 2; nz = N[:, 2] / (2 * A + 1e-15); M = V[T].mean(1); alto = (M[:, 2] - V[:, 2].min()) / (np.ptp(V[:, 2]) + 1e-9)
        w = A * suave(nz, .62, .96) * (.15 + suave(ruido(M[:, 0], M[:, 1], .0060, 81 + k), -.25, .55)) * (1.6 - alto); n = int(min(w.sum() * 1e4 * por_cm2 * cobre, teto))
        if n < 1: continue
        i = g.choice(len(T), n, p=w / w.sum()); u = g.random((n, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); q = V[T[i, 0]] + (V[T[i, 1]] - V[T[i, 0]]) * u[:, :1] + (V[T[i, 2]] - V[T[i, 0]]) * u[:, 1:]; d = np.clip(tam * np.exp(.34 * g.normal(size=n)), .00016, .0016); parte = np.array([graos.MINERAIS[m][0] for m in graos.NOMES])
        P.append(dict(pos=q + np.array([0, 0, 1.]) * d[:, None] * .32, rot=g.uniform(0, 6.283, (n, 3)), esc=d[:, None] * g.uniform(.88, 1.12, (n, 3)), qual=g.choice(len(parte), n, p=parte / parte.sum()) * graos.FORMAS + g.integers(0, graos.FORMAS, n), tom=g.random(n), umido=np.zeros(n)))
    return graos.junta(P) if P else None


def provisao(t=0.):
    """a trouxa de alga seca (V4), com a origem no ponto de pega"""
    import trouxa
    V, F, fio, ao, tipo = trouxa.monta(); return objeto('provisao', _malha_com('provisao', (V, F), tinta_alga('alga_provisao', 1.15), ao=ao, tom=acaso(fio.astype(int), 0 * fio.astype(int), 91), tipo=tipo))


def monta(t=0.):
    """põe tudo; devolve as peças que recebem areia por cima, para `polvilha`"""
    import areia
    pl = tinta_planta(); ramo(mat=pl); suja = []
    for k, (pts, tam) in enumerate((((( .46, .47), (.40, .455), (.335, .47), (.29, .50)), 1.25), (((-.40, .46), (-.34, .43), (-.28, .44)), 1.1), (((.62, .78), (.52, .74), (.44, .78)), 1.5))): ramo(f'ramo_{k}', pts, 20 + k, tam, pl)
    bas, esc, cin = tinta_pedra('basalto_pedra', (.030, .029, .031), (.088, .083, .082)), tinta_pedra('escoria', (.070, .038, .030), (.165, .095, .074), 1.), tinta_pedra('pedra_cinza', (.085, .080, .077), (.205, .192, .180), .2)
    for k, (x, y, r) in enumerate(chao.PEDRAS): o = objeto(f'rocha_{k}', pedra(f'rocha_{k}', 60 + k, 6, bas, rugoso=.024, covas=26)); _poe(o, x, y, .40, (.2 * k, .3 * (k % 3), 1.7 * k), 2 * r); suja.append((o, .55, .00046))
    # pedrinhas: instâncias, mais nas cavas
    col = bpy.data.collections.new('pedrinhas')
    for k in range(12): objeto(f'pedrinha_{k:02d}', pedra(f'pedrinha_{k:02d}', 90 + k, 4, (bas, bas, cin, bas, esc, cin)[k % 6], eixos=(1, .80, .58)), col)
    x, y, s = espalha(330, 1, cava=1.3); d = .0021 + .0062 * s[:, 0] ** 4.2; giro = np.stack([(s[:, 1] - .5) * .7, (s[:, 2] - .5) * .7, 6.283 * s[:, 3]], 1)
    g = dict(pos=np.stack([x, y, chao.altura(x, y, t) + d * .17], 1), rot=giro, esc=np.repeat(d[:, None], 3, 1), qual=(s[:, 2] * 977).astype(int) % 12, tom=s[:, 1], umido=0 * d); areia.planta('pedrinhas_soltas', g, areia.arvore_instancias(col))
    # torrões úmidos do lado de fora do monte e um ou outro rolado
    col = bpy.data.collections.new('torroes'); [objeto(me.name, me, col) for me in torroes()]; n = 46; k = np.arange(n); s = np.stack([acaso(k, 0 * k + q, 500) for q in range(6)], 1); a = np.radians(chao.MEIA_LUA[0] + 74 * (s[:, 0] - .5) * 2); r = .0655 + .030 * s[:, 1] ** 2.2; x, y = r * np.cos(a), r * np.sin(a); e = .22 + .75 * s[:, 2] ** 2.5
    g = dict(pos=np.stack([x, y, chao.altura(x, y, t) + .0030 * e * .55], 1), rot=s[:, 3:6] * 6.283, esc=np.repeat(e[:, None], 3, 1), qual=k % 5, tom=s[:, 4], umido=.35 + .5 * s[:, 5]); areia.planta('torroes_soltos', g, areia.arvore_instancias(col))
    # concha, cacos e craca
    E = escaneados(); cena = bpy.context.scene.collection; c = E['concha_quebrada']; cena.objects.link(c); _poe(c, *chao.CONCHA, .30, (.26, -.10, .5)); suja.append((c, .8, .00040)); cacos = sorted(k for k in E if k.startswith('caco')); x, y, s = espalha(58, 2, .55, .9, folga=.004)
    for k in range(len(x)): o = E[cacos[k % len(cacos)]].copy(); cena.objects.link(o); _poe(o, x[k], y[k], .30 + .4 * s[k, 0], ((s[k, 1] - .5) * .9, (s[k, 2] - .5) * .9, 6.283 * s[k, 3]), .55 + .7 * s[k, 1])
    for k, (px, py, e, gi) in enumerate(((-.243, .128, 1., .3), (-.262, .118, .62, 1.9), (.232, .236, .8, 4.))): o = E['craca'].copy(); cena.objects.link(o); _poe(o, px, py, .28, (.12, -.1, gi), e); suja.append((o, .5, .00036))
    # graveto e alga velha na linha de maré
    gal, alg = [], []; x, y, s = espalha(11, 3, .85, .4, folga=.006); u = np.linspace(0, 1, 40)[None]
    for k in range(11):
        a, comp = 6.283 * s[k, 0], .014 + .040 * s[k, 1]; C = np.stack([x[k] + comp * (u - .5) * np.cos(a), y[k] + comp * (u - .5) * np.sin(a), 0 * u], -1) + treme(u, 60 + k, 1, .8, comp * .05); C[..., 2] = chao.altura(x[k], y[k]) + .0006 + np.abs(C[..., 2]) * .6 + .25 * comp * (u - .4) * (s[k, 2] - .35); r = .0005 + .0012 * s[k, 3]
        gal.append((*fios(C, r * (1 - .55 * u) * (1 + .10 * np.sin(u * 70 + k)), None, 9)[:2],))
    V, F = junta_malhas(gal); m, n = material('graveto'); pos = n('ShaderNodeNewGeometry', de='Position'); veia = n.ruido(n.vetor('MULTIPLY', pos, (1, 1, 1)), 900., 6., .75); fecha(n, n('ShaderNodeBsdfPrincipled', entra={'Base Color': _empoeira(n, n.mistura(n.faixa(veia, .3, .7), (.090, .066, .048), (.300, .250, .200)), .35), 'Roughness': .88, 'Normal': n.relevo(veia, .00022, 1.)})); o = objeto('gravetos', malha('gravetos', V, F, [m])); suja.append((o, .5, .00032))
    x, y, s = espalha(16, 4, .95, .3, folga=.006); u = np.linspace(0, 1, 46)[None]
    for k in range(16):
        nf = 2 + int(3 * s[k, 0]); comp = .010 + .024 * s[k, 1]; C = np.array([x[k], y[k], 0]) + treme(u + np.zeros((nf, 1)), 90 + k, nf, 1.15, comp * .34); C[..., 2] = chao.altura(C[..., 0], C[..., 1]) + .0004 + np.abs(C[..., 2]) * .32; V, F, fio, ao = fios(C, (.0006 + .0016 * s[k, 2]) * np.sin(np.pi * np.clip(u * .95 + .03, 0, 1)) ** .5 * np.ones((nf, 1)), .00012, 7, s[k, 3] * 6, .8 * (s[k, 1] - .3), .35); alg.append((V, F, ao, acaso(fio.astype(int), 0 * fio.astype(int) + k, 92), 0 * ao + 1))
    V, F, ao, tom, tipo = junta_malhas(alg); objeto('alga_velha', _malha_com('alga_velha', (V, F), tinta_alga('alga_velha', .55), ao=ao, tom=tom, tipo=tipo)); return suja
