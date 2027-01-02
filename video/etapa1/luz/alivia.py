"""alivia.py: a mesma areia com menos trabalho por quadro. Os grãos do bloco CHÃO são centenas de milhares de objetos soltos, e o Blender entrega todos
de novo ao Cycles a cada quadro (três vezes, por causa do desfoque). Aqui, os que NÃO saem do lugar no plano inteiro viram uma malha só, montada uma vez e
guardada (dados persistentes); soltos ficam os que andam e os muito grandes na tela. Nada é sorteado: a conta é a mesma em qualquer máquina."""
import time
import bpy
import numpy as np


def _le(me, nome, k=1):
    a = me.attributes.get(nome); n = len(me.vertices)
    if a is None: return np.zeros((n, k) if k > 1 else n, np.float32)
    v = np.empty(n * k, np.int32 if a.data_type == 'INT' else np.float32); a.data.foreach_get('vector' if k == 3 else 'value', v); return v.reshape(-1, k) if k > 1 else v


def dados(o):
    me = o.data; p = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', p)
    return dict(pos=p.reshape(-1, 3), rot=_le(me, 'rot', 3), esc=_le(me, 'esc', 3), qual=_le(me, 'qual').astype(int), tom=_le(me, 'tom'), umido=_le(me, 'umido'))


def giro(r):
    """ângulos XYZ do nó de instâncias -> matriz"""
    (a, b, c), (d, e, f) = np.cos(r).T, np.sin(r).T; z = np.zeros_like(a)
    X = np.stack([z + 1, z, z, z, a, -d, z, d, a], 1).reshape(-1, 3, 3); Y = np.stack([b, z, e, z, z + 1, z, -e, z, b], 1).reshape(-1, 3, 3); Z = np.stack([c, -f, z, f, c, z, z, z, z + 1], 1).reshape(-1, 3, 3); return Z @ Y @ X


def tinta_junta(mat):
    """a mesma tinta do grão, lendo da malha o que antes vinha da instância"""
    nome = mat.name + '_junto'; m = bpy.data.materials.get(nome)
    if m: return m
    m = mat.copy(); m.name = nome; t = m.node_tree
    for n in list(t.nodes):
        if n.type == 'ATTRIBUTE' and n.attribute_type == 'INSTANCER': n.attribute_type = 'GEOMETRY'
        if n.type == 'TEX_COORD':
            a = t.nodes.new('ShaderNodeAttribute'); a.attribute_type = 'GEOMETRY'; a.attribute_name = 'local'
            for l in list(n.outputs['Object'].links): t.links.new(a.outputs['Vector'], l.to_socket)
        if n.type == 'NEW_GEOMETRY':
            for l in list(n.outputs['Random Per Island'].links): v = t.nodes.new('ShaderNodeValue'); v.outputs[0].default_value = 0.; t.links.new(v.outputs[0], l.to_socket)
    return m


def enterrados(pos, vivos, lado=.002, fundo=.0032):
    """grãos parados debaixo de pelo menos `fundo` metros de areia parada, com folga de um quadradinho em volta: nunca aparecem. Onde algum grão anda por perto (`vivos`), nada sai"""
    c0 = pos[:, :2].min(0) - 3 * lado; I = ((pos[:, :2] - c0) / lado).astype(int); n = I.max(0) + 4; top = np.full(n, -9., np.float32); np.maximum.at(top, (I[:, 0], I[:, 1]), pos[:, 2]); mexe = np.zeros(n, bool)
    if len(vivos):
        J = ((vivos[:, :2] - c0) / lado).astype(int); J = J[((J >= 0) & (J < n)).all(1)]; mexe[J[:, 0], J[:, 1]] = True
        for _ in range(5): mexe = mexe | np.roll(mexe, 1, 0) | np.roll(mexe, -1, 0) | np.roll(mexe, 1, 1) | np.roll(mexe, -1, 1)
    baixo = top.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): baixo = np.minimum(baixo, np.roll(np.roll(top, a, 0), b, 1))
    return (pos[:, 2] < baixo[I[:, 0], I[:, 1]] - fundo) & ~mexe[I[:, 0], I[:, 1]]


def oito(f):
    """o grão de 1 ou 2 pixels: 8 faces no lugar de 20, com o mesmo tamanho nos três eixos"""
    m, v, _ = f; v = np.asarray(v, np.float32); return m, np.array([d * (v @ d).max() for d in np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], np.float32)]), np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], np.int32)


def quatro(f):
    """o grão menor que um pixel e meio: 4 faces, com a mesma área de fora das 8 (a mesma sombra média de qualquer lado)"""
    m, v, _ = f; v = np.asarray(v, np.float32); e = np.array([v[:, i].max() - v[:, i].min() for i in range(3)], np.float32) / 2 * .5 ** .5; return m, np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], np.float32) * e, np.array([(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)], np.int32)


def junta(g, tam_px, formas, tintas, nome='graos_juntos', limites=(4., 14., 30.), minimo=0.):
    """g: os grãos parados; tam_px: tamanho de cada um na tela (no momento mais perto). Menor que limites[0]: 8 faces; até limites[1]: 20; até limites[2]: 80. Devolve quem ficou de fora (grande demais)"""
    t0 = time.time(); velho = bpy.data.objects.get(nome)
    if velho: me = velho.data; bpy.data.objects.remove(velho); bpy.data.meshes.remove(me)
    N = len(formas[0]); V, F, M, T, U, L = [], [], [], [], [], []; base = 0; fora = tam_px >= limites[2]
    for nivel, sel in ((3, tam_px < minimo), (0, (tam_px >= minimo) & (tam_px < limites[0])), (1, (tam_px >= limites[0]) & (tam_px < limites[1])), (2, (tam_px >= limites[1]) & ~fora)):
        for q in np.unique(g['qual'][sel]):
            i = np.flatnonzero(sel & (g['qual'] == q)); _, v0, f0 = formas[nivel][q % N]; v0, f0 = np.asarray(v0, np.float32), np.asarray(f0, np.int32); R = giro(g['rot'][i]).astype(np.float32); m, k = len(i), len(v0)
            W = np.einsum('mij,mkj->mki', R, v0[None] * g['esc'][i][:, None, :]) + g['pos'][i][:, None, :]; V.append(W.reshape(-1, 3).astype(np.float32)); F.append((f0[None] + (base + np.arange(m, dtype=np.int32) * k)[:, None, None]).reshape(-1, 3)); base += m * k
            M.append(np.full(m * len(f0), (q % N) // (N // len(tintas)), np.int32)); T.append(np.repeat(g['tom'][i], k)); U.append(np.repeat(g['umido'][i], k)); L.append(np.tile(v0, (m, 1)))
    if not V: return fora
    V = np.concatenate(V); F = np.concatenate(F); M = np.concatenate(M); T = np.concatenate(T); U = np.concatenate(U); L = np.concatenate(L); me = bpy.data.meshes.new(nome); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32))
    [me.materials.append(t) for t in tintas]; me.polygons.foreach_set('material_index', M); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    for a, tipo, v in (('tom', 'FLOAT', T), ('umido', 'FLOAT', U), ('local', 'FLOAT_VECTOR', L)): me.attributes.new(a, tipo, 'POINT').data.foreach_set('vector' if v.ndim > 1 else 'value', v.ravel())
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); o.cycles.use_motion_blur = False; o.cycles.use_deform_motion = False
    print('JUNTOS', int((~fora).sum()), 'grãos parados numa malha de', len(F), 'triângulos;', int(fora.sum()), 'grandes ficaram soltos;', round(time.time() - t0, 1), 's', flush=True); return fora


def na_tela(pos, esc, percurso, res_x, sensor=24.89):
    """tamanho do grão em pixels no momento em que a câmera chega mais perto dele"""
    P = np.array([c['pos'] for c in percurso], np.float32); d = np.full(len(pos), 1e9, np.float32)
    for p in np.unique(P.round(4), axis=0): d = np.minimum(d, np.linalg.norm(pos - p, axis=1))
    return esc.max(1) * res_x * percurso[0]['mm'] / sensor / np.maximum(d, .004)


def alivia(cena, chao_, graos, t0, t1, percurso, relevo=None, limites=(4., 14., 30.), minimo=0.):
    """chamado uma vez por plano, depois que o CHÃO montou a areia: junta o que não anda entre t0 e t1 (segundos) e deixa a parte viva só com quem anda"""
    vivos = np.zeros((0, 3)); re = chao_.reacao; partes = [(bpy.data.objects.get(n), dados(bpy.data.objects[n])) for n in ('graos_parados', 'graos_em_cima') if bpy.data.objects.get(n) and len(bpy.data.objects[n].data.vertices)]; lista = [d for _, d in partes]
    if re is not None:
        re.__dict__.pop('graos', None); a, b = re.graos(t0); q0, q1 = max(int((t0 - re.t0) * re.qps) - 1, 0), max(int((t1 - re.t0) * re.qps) + 3, 0); c = re.conta; anda = np.zeros(len(re.raio), bool); anda[re.quem[c[min(q0, len(c) - 1)]:c[min(q1, len(c) - 1)]]] = True; leva = anda[re.leva]
        if hasattr(re, 'mostra'): anda, leva = anda[re.mostra], leva[re.mostra_po]                      # CHÃO novo: só parte dos grãos simulados entra na cena
        chaves = ('pos', 'rot', 'esc', 'qual', 'tom', 'umido'); lista += [{k: np.asarray(g[k])[~m] if np.ndim(g[k]) else np.full((~m).sum(), g[k]) for k in chaves} for g, m in ((a, anda), (b, leva))]; classe = type(re)
        def so_quem_anda(t): x, y = classe.graos(re, t); return [{k: (v[m] if np.ndim(v) else v) for k, v in g.items()} for g, m in ((x, anda), (y, leva))]
        vivos = np.concatenate([g['pos'][m] for q in np.linspace(t0, t1, 9) for g, m in zip(classe.graos(re, q), (anda, leva))]); classe.graos(re, t0); re.graos = so_quem_anda; print('REACAO andam', int(anda.sum() + leva.sum()), 'de', len(anda) + len(leva), flush=True)
    g = {k: np.concatenate([np.asarray(d[k]) for d in lista]) for k in ('pos', 'rot', 'esc', 'qual', 'tom', 'umido')}
    if relevo: g['pos'] = g['pos'] + np.stack([0 * g['tom'], 0 * g['tom'], relevo(g['pos'][:, 0].astype(float), g['pos'][:, 1].astype(float))], 1).astype(np.float32)
    some = enterrados(g['pos'], vivos); print('ENTERRADOS', int(some.sum()), 'grãos que nunca aparecem saíram', flush=True); g = {k: v[~some] for k, v in g.items()}; import enxuga; ve = enxuga.na_vista(g['pos'], percurso); print('FORA DA VISTA', int((~ve).sum()), 'grãos de', len(ve), flush=True); g = {k: v[ve] for k, v in g.items()}
    px = na_tela(g['pos'], g['esc'], percurso, cena.render.resolution_x); f0 = graos.formas(0); formas = [[oito(f) for f in f0], f0, graos.formas(1), [quatro(f) for f in f0]]; print('TAMANHO dos grãos em pixels', np.percentile(px, (5, 25, 50, 75, 95)).round(2), 'abaixo de', minimo, int((px < minimo).sum()), flush=True)
    tintas = [tinta_junta(next(x for x in bpy.data.materials if x.name == 'grao_' + m or x.name.startswith('grao_' + m + '.'))) for m in graos.NOMES]; fora = junta(g, px, formas, tintas, limites=limites, minimo=minimo); import areia
    resto = {k: v[fora] for k, v in g.items()}; [bpy.data.objects.remove(o) for o, _ in partes if o.name != 'graos_parados']; areia.planta('graos_parados', resto, None); chao_.atualiza(cena, t0)
