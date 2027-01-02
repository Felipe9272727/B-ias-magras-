"""Inventário do rosto de um escaneamento. blender -b -P olha.py -- <nome> [auto]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
nome = args()[0]; sc = limpa(); o = traz(nome); estudio(sc); prepara_pele(o); P = pontos(o); T = triangulos(o)
lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; R = float((hi - lo).max()); print('CAIXA', lo.round(3), hi.round(3), 'R', round(R, 3))
inv, cont = pedacos(o); g = np.argsort(-cont)[:25]
for k in g: q = P[inv == k]; print('PEDACO', int(cont[k]), 'pontos, caixa', q.min(0).round(2), q.max(0).round(2))
F, nb, nm = furos(o); print('BORDA', nb, 'arestas abertas,', nm, 'arestas com mais de 2 faces,', len(F), 'furos com perimetro > 0.02')
for per, n, ce, a, b in F[:60]: print('FURO perimetro', round(per, 3), 'pontos', n, 'centro', ce.round(3), 'caixa', a.round(2), b.round(2))
# largura da carapaça e densidade da textura no rosto
CEN = {'convexus': ((0, -1.5, .62), 3.4), 'haematocheir': (tuple(c), R * .466)}.get(nome, (tuple(c), R * .466)); al, la = CEN
uv = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); LT = np.empty(len(o.data.loop_triangles) * 3, np.int32); o.data.loop_triangles.foreach_get('loops', LT); LT = LT.reshape(-1, 3)
mi = np.empty(len(o.data.polygons), np.int32); o.data.polygons.foreach_get('material_index', mi); tam = [next((n.image.size[0] for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image), 0) for m in o.data.materials]; print('MATERIAIS', [(m.name, t) for m, t in zip(o.data.materials, tam)])
a3 = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2; U = uv[LT]; a2 = np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 2, 0] - U[:, 0, 0]) * (U[:, 1, 1] - U[:, 0, 1])) / 2 * np.array(tam)[mi] ** 2
m = P[T].mean(1); ros = (np.abs(m[:, 0] - al[0]) < la * .35) & (np.abs(m[:, 2] - al[2]) < la * .28) & (m[:, 1] < c[1]); print('ROSTO triangulos', int(ros.sum()), 'pontos de textura por unidade', round(math.sqrt(a2[ros].sum() / a3[ros].sum()), 1), 'aresta media', round(float(np.linalg.norm(P[T[ros, 0]] - P[T[ros, 1]], axis=1).mean()), 4))
V = []
for q in ('cor', 'barro', 'buraco', 'luz'):
    modo(o, q); am = {'cor': 4, 'buraco': 4, 'barro': 24, 'luz': 24}[q]; h = (2000, 1360)
    V.append(vista(f'frente_{q}', al, (0, -1, 0), la, h, am=am))
    V.append(vista(f'baixo_{q}', al, (0, -1, -1), la, h, am=am))
    if q in ('cor', 'barro'): V.append(vista(f'boca_{q}', (al[0], al[1], al[2] - la * .10), (0, -1, 0), la * .36, h, am=am)); V.append(vista(f'bocabaixo_{q}', (al[0], al[1], al[2] - la * .10), (0, -1, -1), la * .36, h, am=am))
    if q in ('luz', 'barro'):
        for s, n in ((-1, 'D'), (1, 'E')): V.append(vista(f'quarto{n}_{q}', al, (s * .8, -1, .12), la * .95, h, am=am))
        V.append(vista(f'cima_{q}', (al[0], al[1] + .3, al[2]), (0, -.6, 1), la, h, am=am)); V.append(vista(f'lado_{q}', (al[0], al[1] + .6, al[2]), (1, 0, 0), la, h, am=am))
json.dump(V, open(os.path.join(SAIDA, 'vistas.json'), 'w'))
# cortes de frente para trás em vários x: perfil da boca
S = {}
for x0 in np.linspace(-.5, .5, 11) * la / 3.4:
    d = P[:, 0] - (al[0] + x0); s = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = d[T[:, i]], d[T[:, j]]; k = a * b < 0; t = (a[k] / (a[k] - b[k]))[:, None]; s.append((np.nonzero(k)[0], P[T[k, i]] * (1 - t) + P[T[k, j]] * t))
    id_ = np.concatenate([q[0] for q in s]); pt = np.concatenate([q[1] for q in s]); od = np.argsort(id_, kind='stable'); id_, pt = id_[od], pt[od]; k = np.nonzero(id_[:-1] == id_[1:])[0]; S[f'{x0:+.3f}'] = np.stack([pt[k], pt[k + 1]], 1)[:, :, 1:]
np.savez(os.path.join(SAIDA, 'cortes.npz'), **S)
for i, im in enumerate(x for x in bpy.data.images if x.size[0] > 500):
    j = im.copy(); j.scale(2000, 2000); j.file_format = 'JPEG'; j.filepath_raw = os.path.join(SAIDA, f'textura_{i}.jpg'); j.save()
