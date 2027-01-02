"""O que está espalhado na areia, cada coisa onde o vento ou o mar a deixaria. Nenhum bicho.
Lugar fixo: a planta rasteira (chao.PLANTA) e a concha quebrada (chao.CONCHA), sinais para o público reconhecer o ponto."""
import bmesh, bpy, math, os, urllib.request
import numpy as np
from mathutils import Euler, Matrix, Vector
import chao, graos, planta, puxa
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
    folha = n.mistura(tom, (.185, .225, .040), (.350, .355, .085))
    folha = n.mistura(n.faixa(ao, .34, 0, 0, .55), folha, (.36, .35, .18)); folha = n.mistura(n.vezes(n.faixa(ao, .66, 1., 0, .75), n.faixa(tom, .2, .9, .35, 1)), folha, (.300, .105, .055))
    folha = n.mistura(n.faixa(miudo, .40, .70, 0, .25), folha, (.11, .125, .030))
    morta = n.mistura(miudo, (.105, .060, .032), (.330, .225, .120)); folha = n.mistura(seco, folha, morta)
    caule = n.mistura(n.faixa(n.ruido(onde, 420., 5., .7), .36, .64), (.180, .072, .045), (.370, .200, .125)); caule = n.mistura(n.faixa(miudo, .48, .66, 0, .75), caule, (.105, .058, .038)); caule = n.mistura(n.faixa(n.ruido(onde, 700., 2.), .62, .70, 0, .5), caule, (.40, .33, .25))
    raiz = n.mistura(tom, (.085, .055, .035), (.190, .130, .085))
    cor = n.mistura(n.conta('GREATER_THAN', tipo, .5), caule, folha); cor = n.mistura(n.conta('GREATER_THAN', tipo, 1.5), cor, raiz); cor = _empoeira(n, cor, .34)
    viva = n.vezes(n.conta('GREATER_THAN', tipo, .5), n.conta('SUBTRACT', 1., seco))
    p = n.no('ShaderNodeBsdfPrincipled', entra={'Base Color': cor, 'Roughness': n.faixa(viva, 0, 1, .82, .46, False), 'Specular IOR Level': .45, 'Subsurface Weight': n.vezes(viva, .22), 'Subsurface Radius': (.7, 1., .3), 'Subsurface Scale': .0010, 'Normal': n.relevo(miudo, .00022, .9)})
    fecha(n, p.outputs[0]); return m


def tinta_pedra(nome, escura, clara, relevo, bolhas=.5, po=.16):
    """rocha vulcânica: manchada, furada de bolhas, com areia presa em cima. A peça mede 1 no próprio referencial; `relevo` em metros"""
    m, n = material(nome); tom = n.conta('FRACT', n.soma(n('ShaderNodeAttribute', de='Fac', attribute_type='INSTANCER', attribute_name='tom'), n('ShaderNodeObjectInfo', de='Random')))
    onde = n.vetor('ADD', n('ShaderNodeTexCoord', de='Object'), n('ShaderNodeCombineXYZ', n.vezes(tom, 41.), n.vezes(tom, 17.), n.vezes(tom, 29.)))
    desvio = n('ShaderNodeVectorMath', n('ShaderNodeTexNoise', de='Color', entra={'Vector': onde, 'Scale': 9., 'Detail': 3.}), entra={'Scale': .10}, operation='SCALE'); torto = n.vetor('ADD', onde, desvio)
    grosso, fino = n.ruido(onde, 5., 8., .68), n.ruido(onde, 46., 5., .7); cor = n.mistura(n.faixa(grosso, .34, .68), escura, clara)
    cor = n.mistura(n.faixa(fino, .60, .74, 0, .22), cor, (.20, .19, .18)); cor = n.mistura(n.faixa(fino, .44, .30, 0, .7), cor, tuple(v * .35 for v in escura))
    furo = lambda escala, corte: n.faixa(n('ShaderNodeTexVoronoi', de='Distance', entra={'Vector': torto, 'Scale': escala, 'Randomness': 1.}), corte, corte * .55, 0, 1)
    f = n.conta('MAXIMUM', n.vezes(furo(13., .30), n.faixa(n.ruido(onde, 3., 2.), .40, .58)), n.vezes(furo(31., .34), n.faixa(n.ruido(onde, 4.3, 2.), .38, .60))); f = n.vezes(f, bolhas * 2 if bolhas < .5 else 1.)
    cor = n.mistura(n.vezes(f, .80), cor, tuple(v * .22 for v in escura)); cor = n.mistura(n.faixa(tom, 0, 1, 0, .22, False), cor, (.100, .088, .078)); cor = _empoeira(n, cor, po, 520.)
    alt = n.soma(n.vezes(grosso, .55), n.conta('SUBTRACT', n.vezes(fino, .22), n.vezes(f, .42)))
    fecha(n, n('ShaderNodeBsdfPrincipled', entra={'Base Color': cor, 'Roughness': n.faixa(fino, .3, .7, .88, .52, False), 'Specular IOR Level': .5, 'Normal': n.relevo(alt, relevo, .9)})); return m


TROUXA = float(__import__('os').environ.get('CHAO_TROUXA', .66)); OLIVA = (.88, 1.03, 1.30)          # quanto da luz a trouxa devolve: em 1 ela acendia dentro da cova, 2,2 vezes a areia seca ao sol


def tinta_alga(nome='alga_seca', clara=1., luz=1.):
    """alga parda seca: dourado-oliva no corpo fino, quase preta onde dobra, com sal e deixando passar um pouco de luz"""
    m, n = material(nome); onde = n('ShaderNodeTexCoord', de='Object'); ao, tom, tipo = (_peca(k)(n) for k in ('ao', 'tom', 'tipo'))
    mancha, risco = n.ruido(onde, 420., 5., .65), n.ruido(n('ShaderNodeCombineXYZ', n.vezes(ao, 9.), n.vezes(tom, 91.), 0.), 3.2, 4., .7); k = clara
    cor = n.mistura(tom, (.105 * k, .060 * k, .020 * k), (.285 * k, .185 * k, .062 * k)); cor = n.mistura(n.faixa(risco, .36, .66, 0, .55), cor, (.190 * k, .140 * k, .048 * k)); cor = n.mistura(n.faixa(mancha, .52, .34, 0, .55), cor, (.055, .032, .014))
    cor = n.mistura(n.faixa(ao, .84, 1., 0, .5), cor, (.330 * k, .235 * k, .105 * k)); cor = n.mistura(n.faixa(n.ruido(onde, 1900., 2.), .60, .72, 0, .55), cor, (.50, .46, .39)); cor = n.mistura(n.faixa(tipo, 2.5, 3., 0, .5), cor, (.300 * k, .185 * k, .060 * k))
    fibra = n.ruido(n('ShaderNodeCombineXYZ', n.soma(n.vezes(ao, 34.), n.vezes(mancha, 2.2)), n.vezes(tom, 53.), 0.), 3., 3., .7); ruga = n.ruido(onde, 1500., 4., .65); cor = n.mistura(n.faixa(fibra, .38, .64, .60, 0), cor, (.046, .028, .013))          # fibra fina ao longo da tira e ruga de coisa que secou
    rel = n.relevo(n.soma(n.soma(n.vezes(risco, .7), n.vezes(fibra, .6)), n.soma(n.vezes(mancha, .9), n.vezes(ruga, .7))), .00026, 1.); cor = n.mistura(n.faixa(n.ruido(onde, 760., 5., .7), .44, .68, 0, .42), cor, (.235, .205, .160))          # pó e sal secos por cima
    if luz != 1.: cor = n.mistura(1., cor, tuple(luz * v for v in OLIVA), 'MULTIPLY')          # a trouxa puxa para o verde-oliva da alga
    p = n.no('ShaderNodeBsdfPrincipled', entra={'Base Color': cor, 'Roughness': n.faixa(mancha, .3, .7, 1., .90, False), 'Specular IOR Level': .12, 'Sheen Weight': .10, 'Sheen Roughness': .6, 'Normal': rel})
    passa = n('ShaderNodeBsdfTranslucent', n.mistura(.35, cor, (.45 * luz * (1 if luz == 1. else OLIVA[0]), .27 * luz * (1 if luz == 1. else OLIVA[1]), .07 * luz)), rel); fecha(n, n('ShaderNodeMixShader', n.faixa(tipo, 0, 1, .07, .20, False), p.outputs[0], passa)); return m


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


def principled(m): return next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None) if m and m.node_tree else None


def confere(objetos, cor=(.14, .10, .06)):
    """garante que cada material destas peças tem um Principled para receber cor e desgaste. O que veio sem (outro bloco já trocou, ou o arquivo perdeu) é refeito só na nossa peça, com a foto dela se houver"""
    for o in objetos:
        for k, m in enumerate(o.data.materials):
            if principled(m): continue
            foto, _ = _fotos(o); print('AVISO material refeito:', o.name, 'estava com', m and m.name_full, [x.type for x in m.node_tree.nodes] if m and m.node_tree else None, 'foto', foto and foto.name, flush=True)
            novo, n = material('chao_refeito_' + o.name); im = None
            if foto: im = n.no('ShaderNodeTexImage', n('ShaderNodeTexCoord', de='UV')); im.image = foto
            p = n.no('ShaderNodeBsdfPrincipled', entra={'Base Color': im.outputs[0] if im else cor, 'Roughness': .8}); p.name = 'Principled BSDF'; fecha(n, p.outputs[0]); o.data.materials[k] = novo


def gasta(mats):
    """gasto de sol e sal: menos brilho, um pouco da areia por cima. Só nos materiais dados: a cena tem bicho, pedra e planta de outros blocos"""
    for m in mats:
        if principled(m) and not m.get('chao'):
            p = principled(m); n = Nos(m.node_tree); e = p.inputs['Base Color']; cor = e.links[0].from_socket if e.links else tuple(e.default_value)[:3]; m['chao'] = 1
            n.a.links.new(_empoeira(n, n.mistura(.22, cor, (.62, .55, .45)), .22), e); p.inputs['Specular IOR Level'].default_value = .35
            if not p.inputs['Roughness'].links: p.inputs['Roughness'].default_value = .62


def materiais(objetos): return list({m.name_full: m for o in objetos if o and o.data for m in getattr(o.data, 'materials', ()) if m}.values())


def escaneados():
    """concha quebrada, cacos e craca, já cortados (coisas_corta.py)"""
    arq = f"{os.environ.get('PH', '.')}/chao_coisas_v1.blend"
    if not os.path.exists(arq): urllib.request.urlretrieve(INSUMO, arq)
    with bpy.data.libraries.load(arq) as (de, para): nomes = list(de.objects); para.objects = list(nomes)
    confere([o for o in para.objects if o]); gasta(materiais(para.objects))
    return {pede: o for pede, o in zip(nomes, para.objects) if o}


PEDRAS_E_TUFOS = INSUMO.replace('chao_coisas_v1', 'chao_pedras_v1')


def pecas():
    """lava em quatro formas (lava_0..3) e leves (lavinha_0..3, feitas aqui), capim e galho; peças de pedras_corta.py"""
    arq = f"{os.environ.get('PH', '.')}/chao_pedras_v1.blend"
    if not os.path.exists(arq): urllib.request.urlretrieve(PEDRAS_E_TUFOS, arq)
    with bpy.data.libraries.load(arq) as (de, para): nomes = [n for n in de.objects if n.startswith(('lava_', 'grass', 'dry'))]; para.objects = list(nomes)
    P = {pede: o for pede, o in zip(nomes, para.objects) if o}; confere(P.values()); gasta(materiais(o for n, o in P.items() if n.startswith('dry')))
    for k in range(4): P[f'lavinha_{k}'] = _leve(P[f'lava_{k}'], f'lavinha_{k}', 2400)
    return P


def _leve(o, nome, n):
    """cópia com poucos triângulos. Solda primeiro as costuras da foto: sem isso a pedra abre em rasgos"""
    me = o.data.copy(); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); b.to_mesh(me); b.free(); q = objeto(nome, me); m = q.modifiers.new('d', 'DECIMATE'); m.ratio = n / len(me.polygons)
    pronta = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); q.modifiers.clear(); q.data = pronta; bpy.context.scene.collection.objects.unlink(q); return q


def _fotos(o):
    """(foto de cor, foto de relevo) do material escaneado"""
    cor = rel = None
    for m in [m for m in o.data.materials if m and m.node_tree]:
        for l in m.node_tree.links:
            if l.from_node.type == 'TEX_IMAGE' and l.from_node.image:
                if l.to_node.type in ('NORMAL_MAP', 'SEPARATE_COLOR') and l.to_node.type == 'NORMAL_MAP': rel = l.from_node.image
                elif l.to_socket.name == 'Base Color' or l.to_node.type in ('MIX', 'MIX_RGB'): cor = l.from_node.image
        cor = cor or next((n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image != rel), None)
    return cor, rel


def tinta_lava(o, k=1.):
    """a mesma lava e a mesma receita do bloco PRAIA: basalto quase sem cor, cinza escuro, com poro preto; areia só encostada no pé (atributo `pe`, metros acima do chão)"""
    foto, rel = _fotos(o); m, n = material('basalto_lava'); uv = n('ShaderNodeTexCoord', de='UV'); im = n.no('ShaderNodeTexImage', uv); im.image = foto; cinza = n('ShaderNodeRGBToBW', im.outputs[0]); tom = n.conta('FRACT', n.soma(n('ShaderNodeAttribute', de='Fac', attribute_type='INSTANCER', attribute_name='tom'), n('ShaderNodeObjectInfo', de='Random')))
    onde = n('ShaderNodeTexCoord', de='Object'); cor = n.mistura(.35, n('ShaderNodeCombineColor', cinza, cinza, cinza), im.outputs[0]); g, fino = n.ruido(onde, 7., 5., .62), n.ruido(onde, 60., 4., .65)
    ganho = n.vezes(n.faixa(g, .3, .7, .62 * k, 1.34 * k, False), n.faixa(tom, 0, 1, .72, 1.25, False)); cor = n.mistura(1., cor, n('ShaderNodeCombineColor', ganho, n.vezes(ganho, .97), n.vezes(ganho, .96)), 'MULTIPLY')
    pe = n('ShaderNodeAttribute', de='Fac', attribute_name='pe'); mundo = n.no('ShaderNodeNewGeometry'); cima = n('ShaderNodeSeparateXYZ', mundo.outputs['Normal'], de='Z'); borda = n.ruido(mundo.outputs['Position'], 260., 4., .65)
    saia = n.vezes(n.faixa(n.conta('SUBTRACT', pe, n.vezes(borda, .012)), .0005, -.0055, 0, .9), n.faixa(cima, -.1, .5, .35, 1.)); cor = n.mistura(saia, cor, (.150, .138, .124)); cor = n.mistura(n.vezes(n.faixa(cima, .70, .98, 0, .16), n.faixa(borda, .50, .66)), cor, (.17, .153, .138))
    nrm = None
    if rel: t = n.no('ShaderNodeTexImage', uv); t.image = rel; rel.colorspace_settings.name = 'Non-Color'; nrm = n('ShaderNodeNormalMap', entra={'Strength': 1., 'Color': t.outputs[0]})
    alt = n.soma(n.vezes(cinza, 1.), n.vezes(fino, .25)); fecha(n, n('ShaderNodeBsdfPrincipled', entra={'Base Color': cor, 'Roughness': n.faixa(fino, .3, .7, .92, .70, False), 'Specular IOR Level': .35, 'Normal': n('ShaderNodeBump', entra={'Height': alt, 'Distance': .0008, 'Strength': .6, **({'Normal': nrm} if nrm else {})})})); return m


def _pe(o):
    """altura de cada ponto acima da areia em volta, para a saia de areia no pé"""
    V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation); atributo(o.data, 'pe', V[:, 2] - chao.altura(V[:, 0], V[:, 1], 0., parada=True))


def palha(o):
    """o capim vivo do acervo vira capim seco: cor de palha, um resto de verde, base mais escura"""
    for m in o.data.materials:
        if m.get('palha'): continue
        m['palha'] = 1; n = Nos(m.node_tree); e = principled(m).inputs['Base Color']; cor = e.links[0].from_socket if e.links else tuple(e.default_value)[:3]; cinza = n('ShaderNodeRGBToBW', cor); v = n('ShaderNodeObjectInfo', de='Random')
        n.a.links.new(n.mistura(.10, n.mistura(n.faixa(cinza, .01, .16, 0, 1, False), n.mistura(v, (.080, .064, .044), (.115, .095, .066)), n.mistura(v, (.300, .262, .195), (.375, .335, .255))), cor), e)


def ressaca(px, py, comp, gira, semente):
    """um monte de alga velha que a ressaca largou: baixo, comprido, feito de fita e fiapo soltos que seguem o chão"""
    g = np.random.default_rng(semente); S = int(26 + 210 * comp); u = np.linspace(0, 1, 34)[None]; fino = g.random((S, 1)) < .45; meio = np.stack([g.normal(0, .27 * comp, S), g.normal(0, .085 * comp, S)], -1); a = g.normal(0, .55, (S, 1)) + np.pi * (g.random((S, 1)) < .5); L = comp * g.uniform(.16, .62, (S, 1))
    C = np.stack([meio[:, :1] + L * (u - .5) * np.cos(a), meio[:, 1:] + L * (u - .5) * np.sin(a), 0 * u + 0 * a], -1) + treme(u + 0 * a, semente + 1, S, .9, .020 * comp); c, s = np.cos(gira), np.sin(gira); d2 = (C[..., 0] / (.42 * comp)) ** 2 + (C[..., 1] / (.13 * comp)) ** 2; sobe = np.abs(C[..., 2]) * .25 + .075 * comp * np.exp(-d2) * g.random((S, 1)) + .0008
    C = np.stack([px + C[..., 0] * c - C[..., 1] * s, py + C[..., 0] * s + C[..., 1] * c, sobe], -1); C[..., 2] += chao.altura(C[..., 0], C[..., 1]); larg = np.where(fino, g.uniform(.0004, .0009, (S, 1)), g.uniform(.0016, .0046, (S, 1))) * np.sin(np.pi * np.clip(u * .94 + .03, 0, 1)) ** .5 * (1 + .18 * np.sin(u * 47 + g.uniform(0, 6.28, (S, 1))))
    V, F, fio, ao = fios(C, larg, np.minimum(larg, .00035), 6, g.uniform(-.5, .5, S) + np.pi / 2, g.uniform(-.5, .5, S), .35); return V, F, ao, acaso(fio.astype(int), 0 * fio.astype(int) + semente, 92), 0 * ao + 1


def longe(P, lava, cena):
    """de 1,1 a 6 m: pedra em grupos, pedrinha nas cavas, alga e galho na linha da última ressaca, touceira de capim seco"""
    def solta(o, x, y, tam, gira, enterra):
        q = o.copy(); cena.objects.link(q); V = np.array([v.co for v in o.data.vertices]); k = tam / np.ptp(V, 0).max(); _poe(q, x, y, enterra, (0, 0, gira), k); return q
    n = 46; k = np.arange(n * 6); s = lambda q: acaso(k, 0 * k + q, 1300); r = 1.05 + 5.1 * s(1) ** .75; a = np.radians(90 + 150 * (s(2) - .5)); x, y = r * np.cos(a), r * np.sin(a); ordem = np.argsort(-(ruido(x, y, .9, 1301) + .5 * s(3)), kind='stable')[:n]
    for i in ordem:
        f = int(s(4)[i] * 4); d = .014 + .105 * s(5)[i] ** 3.2; o = P[f'lava_{f}' if d > .06 and r[i] < 3.5 else f'lavinha_{f}'].copy(); o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(lava); cena.objects.link(o); _poe(o, x[i], y[i], .26 + .22 * s(6)[i], (.4 * (s(7)[i] - .5), .4 * (s(8)[i] - .5), 6.283 * s(9)[i]), d); _pe(o)
    linha = lambda x: 2.35 + .32 * np.sin(x * .9 + .4) + .10 * np.sin(x * 3.3)
    rolos = [ressaca(-2.7 + .58 * j + .3 * u, float(linha(-2.7 + .58 * j + .3 * u)) + .10 * (u - .5), tam, .9 * (u - .5) + .25, 1310 + j) for j, (tam, u) in enumerate(zip((.26, .14, .40, .11, .20, .30, .13, .24, .10, .17), acaso(np.arange(10), 0 * np.arange(10), 1310)))]
    V, F, ao, tom, tipo = junta_malhas(rolos); objeto('alga_ressaca', _malha_com('alga_ressaca', (V, F), tinta_alga('alga_ressaca', .34), ao=ao, tom=tom, tipo=tipo))
    galhos = sorted(q for q in P if q.startswith('dry'))
    for j, (px, dy, tam) in enumerate(((-1.25, -.20, .26), (.62, .14, .19), (1.9, -.12, .34), (-2.3, .2, .22))):
        if galhos: solta(P[galhos[j % len(galhos)]], px, float(linha(px)) + dy, tam, 1.3 * j + .4, .18)
    capim = sorted(q for q in P if q.startswith('grass')); [palha(P[q]) for q in capim]
    for j, (cx, cy, alto, tipo) in enumerate(chao.TUFOS):
        for q in range(5 if tipo == 0 else 3):
            if not capim: break
            u = acaso(np.full(4, j * 10 + q), np.arange(4), 1320); rr = .30 * alto * u[0]; solta(P[capim[int(u[1] * len(capim))]], cx + rr * np.cos(6.28 * u[2]), cy + rr * np.sin(6.28 * u[2]), alto * (1.15 if tipo == 0 else .75) * (.75 + .5 * u[3]), 6.28 * u[1] * 7, .05)


def _livre(x, y, folga=0.):
    """1 onde pode ficar coisa solta; 0 no buraco, no monte, no caminho do bicho, na concha e no ramo"""
    (x0, y0), c = chao.PARADA, chao.CORREDOR; ok = np.hypot(x, y) > .088 + folga; ok &= ~((y > c[0] - folga) & (y < c[1] + folga) & (x > -.10) & (x < .62)); ok &= np.hypot(x - .118, y + .106) > .031 + folga          # lugar antigo da concha: continua vazio, para nenhuma outra coisa trocar de lugar
    C, _ = planta.curva(chao.PLANTA, .004); d = np.min(np.hypot(np.ravel(x)[:, None] - C[:, 0], np.ravel(y)[:, None] - C[:, 1]), 1).reshape(np.shape(x)); return ok & (d > .007 + folga)


def mare_velha(x): return .335 + .050 * np.sin(x * 3.1 + .6) + .018 * np.sin(x * 9.7)          # linha onde a última ressaca largou alga, graveto e caco


def espalha(n, semente, perto_da_mare=0., cava=0., raio=1.1, folga=0., meio=(.05, .15)):
    """sorteia lugares: mais nas cavas da onda de areia, em grupos, e perto da linha de maré velha quando pedido"""
    k = np.arange(n * 14); s = lambda q: acaso(k, 0 * k + q, 900 + semente); r, a = raio * np.sqrt(s(1)), 2 * np.pi * s(2); x, y = meio[0] + r * np.cos(a), meio[1] + r * np.sin(a)
    onda, mancha = chao._onda_perto(x, y), chao._onda(x, y)[1]; p = np.exp(-cava * onda * mancha) * (.25 + suave(ruido(x, y, .11, 71 + semente), -.3, .6)) * np.exp(-.5 * (r / (.55 * raio)) ** 2)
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


def provisao(t=0., graos_presos=420):
    """a trouxa de alga seca (V4) numa peça só, com areia grudada, e a origem no ponto de pega"""
    import trouxa
    V, F, fio, ao, tipo = trouxa.monta(); tom = acaso(fio.astype(int), 0 * fio.astype(int), 91); g = np.random.default_rng(17); fs = graos.formas(1); mats = [tinta_alga('alga_provisao', 1.15, TROUXA)]
    for m in graos.NOMES:
        if 'grao_' + m not in bpy.data.materials: import areia; areia.tinta_grao(m)
        mats.append(bpy.data.materials['grao_' + m])
    T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); A = np.linalg.norm(N, axis=1); M = V[T].mean(1); longe = np.linalg.norm(M - M.mean(0), axis=1); w = A * (tipo[T[:, 0]] < 2) * suave(longe, .004, .012); i = g.choice(len(T), graos_presos, p=w / w.sum()); Vs, Fs, mat, base = [V], [T], [np.zeros(len(T), np.int32)], len(V)
    for k, q in zip(i, graos.mineral(g.random(graos_presos))): _, v, f = fs[q * graos.FORMAS + g.integers(graos.FORMAS)]; d = np.clip(.00036 * np.exp(.3 * g.normal()), .0002, .0008); R = np.array(Euler(g.uniform(0, 6.283, 3)).to_matrix()); Vs.append(M[k] + N[k] / A[k] * d * .28 + v @ R.T * d); Fs.append(f + base); mat.append(np.full(len(f), q + 1, np.int32)); base += len(v)
    n = base - len(V); cheio = lambda a: np.concatenate([a, np.zeros(n)]); me = malha('provisao', np.concatenate(Vs), np.concatenate(Fs), mats); me.polygons.foreach_set('material_index', np.concatenate(mat))
    for k, v in dict(ao=ao, tom=tom, tipo=tipo).items(): atributo(me, k, cheio(v))
    return objeto('provisao', me)


def monta(t=0.):
    """põe tudo; devolve as peças que recebem areia por cima, para `polvilha`"""
    import areia
    pl = tinta_planta(); gasta([pl]); ramo(mat=pl); suja = []
    for k, (pts, tam) in enumerate((((( .46, .47), (.40, .455), (.335, .47), (.29, .50)), 1.25), (((-.40, .46), (-.34, .43), (-.28, .44)), 1.1), (((.62, .78), (.52, .74), (.44, .78)), 1.5))): ramo(f'ramo_{k}', pts, 20 + k, tam, pl)
    cena = bpy.context.scene.collection; P = pecas(); lava = tinta_lava(P['lava_0']); esc, cin = tinta_pedra('escoria', (.050, .030, .025), (.120, .072, .056), .00045, 1.), tinta_pedra('pedra_cinza', (.060, .057, .055), (.150, .142, .134), .00030, .2)
    for k, (x, y, r) in enumerate(chao.PEDRAS): o = P[f'lava_{(3, 1, 2)[k % 3]}'].copy(); o.data = o.data.copy(); o.name = o.data.name = f'rocha_{k}'; o.data.materials.clear(); o.data.materials.append(lava); cena.objects.link(o); _poe(o, x, y, .40, (.16 * (k % 3) - .1, .12 * (k % 2), 1.7 * k + .6), 2 * r); _pe(o)
    longe(P, lava, cena)
    # pedrinhas: instâncias, mais nas cavas; três de cada quatro são a mesma lava
    col = bpy.data.collections.new('pedrinhas'); nomes = []
    for k in range(12):
        if k % 6 in (2, 4): me = pedra(f'pedrinha_{k:02d}', 90 + k, 4, cin if k % 6 == 2 else esc, eixos=(1, .80, .58))
        else: me = P[f'lavinha_{k % 4}'].data.copy(); me.name = f'pedrinha_{k:02d}'; me.materials.clear(); me.materials.append(lava); me.transform(Matrix.Translation((0, 0, -.28))); atributo(me, 'pe', np.ones(len(me.vertices)))
        objeto(f'pedrinha_{k:02d}', me, col)
    x, y, s = espalha(330, 1, cava=1.3); d = (.0019 + .0062 * s[:, 0] ** 4.2) * suave(np.hypot(x, y), .0, .30) ** .35; giro = np.stack([(s[:, 1] - .5) * .7, (s[:, 2] - .5) * .7, 6.283 * s[:, 3]], 1)
    g = dict(pos=np.stack([x, y, chao.altura(x, y, t) + d * .17], 1), rot=giro, esc=np.repeat(d[:, None], 3, 1), qual=(s[:, 2] * 977).astype(int) % 12, tom=s[:, 1], umido=0 * d); areia.planta('pedrinhas_soltas', g, areia.arvore_instancias(col))
    # de 80 cm a 6 m: pedrisco solto em faixas, como o vento deixa, e caco de concha
    k = np.arange(5200); u = lambda q: acaso(k, 0 * k + q, 1400); r = .75 + 5.6 * u(1) ** .8; a = np.radians(90 + 190 * (u(2) - .5)); x, y = r * np.cos(a), r * np.sin(a); onda, mancha = chao._onda(x, y); fica = np.flatnonzero(u(3) < (.10 + .90 * suave(ruido(x / 2.2, y, .55, 1401) + .5 * ruido(x, y, .16, 1402), .05, .8)) * np.exp(-.7 * onda * mancha)); d = .0026 + .0170 * u(4) ** 5; d *= .8 + .10 * r
    g = {q: w[fica] for q, w in dict(pos=np.stack([x, y, chao.altura(x, y, t) + d * .16], 1), rot=np.stack([(u(5) - .5) * .8, (u(6) - .5) * .8, 6.283 * u(7)], 1), esc=np.repeat(d[:, None], 3, 1), qual=(u(8) * 12).astype(int).clip(0, 11), tom=u(9), umido=0 * d).items()}; areia.planta('pedrisco_longe', g, areia.arvore_instancias(col)); print('PEDRISCO', len(fica), flush=True)
    # torrões úmidos que rolaram para fora do monte, longe de onde a pinça passa
    col = bpy.data.collections.new('torroes'); [objeto(me.name, me, col) for me in torroes()]; n = 46; k = np.arange(n); s = np.stack([acaso(k, 0 * k + q, 500) for q in range(6)], 1); a = np.radians(184. + 80 * (s[:, 0] - .5) * 2); r = .0805 + .034 * s[:, 1] ** 2.0; x, y = r * np.cos(a), r * np.sin(a); e = .22 + .75 * s[:, 2] ** 2.5
    # os que ele jogou junto com a areia, em volta da boca: muitos miúdos perto, poucos e maiores longe. Nenhum no caminho das pinças: torrão não se mexe, e a mão passaria por dentro dele
    w = np.arange(260); u = np.stack([acaso(w, 0 * w + q, 540) for q in range(7)], 1); a = np.radians(-90 + 128 * (2 * u[:, 0] - 1)); r = chao.BOCA * 1.12 + .062 * u[:, 1] ** 1.5; x, y = np.r_[x, r * np.cos(a)], np.r_[y, r * np.sin(a)]; e = np.r_[e, .10 + .42 * u[:, 2] ** 3 + .22 * u[:, 1] * u[:, 3]]; s = np.r_[s, u[:, [0, 1, 2, 4, 5, 6]]]
    livre = (puxa.rastro(x, y, tudo=True) > .0215) & (np.hypot(x, y) > chao.BOCA * 1.10) & (np.r_[np.ones(n), y[n:] < .024] > 0) & (np.r_[np.ones(n), ruido(x[n:], y[n:], .017, 541) + .25 > 0] > 0); x, y, e, s = x[livre], y[livre], e[livre], s[livre]; k = np.arange(len(x)); print('TORROES', len(x), flush=True)
    g = dict(pos=np.stack([x, y, chao.altura(x, y, t) + .0030 * e * .55], 1), rot=s[:, 3:6] * 6.283, esc=np.repeat(e[:, None], 3, 1), qual=k % 5, tom=s[:, 4], umido=.35 + .5 * s[:, 5]); areia.planta('torroes_soltos', g, areia.arvore_instancias(col))
    # concha, cacos e craca
    E = escaneados(); c = E['concha_quebrada']; cena.objects.link(c); _poe(c, *chao.CONCHA, .30, (.26, -.10, .5), .87); suja.append((c, .8, .00040)); cacos = sorted(k for k in E if k.startswith('caco')); x, y, s = espalha(58, 2, .55, .9, folga=.004)
    w = np.arange(70); u = lambda q: acaso(w, 0 * w + q, 1450); r = .8 + 4.2 * u(1); a = np.radians(90 + 170 * (u(2) - .5))
    for k in range(70): o = E[cacos[k * 7 % len(cacos)]].copy(); cena.objects.link(o); _poe(o, r[k] * np.cos(a[k]), r[k] * np.sin(a[k]), .30 + .4 * u(3)[k], ((u(4)[k] - .5) * .9, (u(5)[k] - .5) * .9, 6.283 * u(6)[k]), .6 + 1.3 * u(7)[k] ** 2)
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
    V, F, ao, tom, tipo = junta_malhas(alg); objeto('alga_velha', _malha_com('alga_velha', (V, F), tinta_alga('alga_velha', .55), ao=ao, tom=tom, tipo=tipo))
    for o in cena.objects:                      # nada solto debaixo da concha
        if o.type == 'MESH' and o.name != 'concha_quebrada' and 0 < math.hypot(o.location.x - chao.CONCHA[0], o.location.y - chao.CONCHA[1]) < .026: print('TIROU de baixo da concha', o.name, flush=True); o.hide_render = True
    return suja
