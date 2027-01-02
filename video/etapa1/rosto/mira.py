"""mira.py <versão>: a haste do olho aceita tombar para a frente? Para cada ângulo: quanto da haste entra na casca parada e quanto do pé sai para fora dela"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from blend import *
sys.path.insert(0, PH)
import krav, encaixa
from mathutils.bvhtree import BVHTree
V = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.read_factory_settings(use_empty=True); esq = krav.le_esqueleto(encaixa.junta_esqueletos(f'{PH}/corpo_esqueleto_v8.json', f'{PH}/rosto_esqueleto.json')); ob = krav.carrega(f'{PH}/rosto_{V}.blend')
def pontos(n): me = ob[n].data; c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', c); return c.reshape(-1, 3).astype(float) + np.array(esq['pecas'][n]['pivo'])
fx = ob['rosto_fixo'].data; T = BVHTree.FromPolygons((pontos('rosto_fixo')).tolist(), [list(p.vertices) for p in fx.polygons])
def dist(q):
    r = np.empty(len(q))
    for i, p in enumerate(q): a, n, _, d = T.find_nearest(p.tolist()); r[i] = d * (1 if np.dot(p - np.array(a), np.array(n)) >= 0 else -1) * 1000
    return r
for l in 'ED':
    pv = np.array(esq['pecas']['olho_' + l]['pivo']); h = np.array(esq['pecas']['cornea_' + l]['centro']) - pv; h /= np.linalg.norm(h); q = np.concatenate([pontos('olho_' + l)[::3], pontos('cornea_' + l)[::3]]); al = (q - pv) @ h; pe = al < np.percentile(al, 6); d0 = dist(q); fora = d0 > .10; diz('MIRA', l, len(q), 'pontos; pé', int(pe.sum()), 'de', round(al.min() * 1000, 2), 'a', round(al[pe].max() * 1000, 2), 'mm na haste; pé parado vai de', round(d0[pe].min(), 2), 'a', round(d0[pe].max(), 2), 'mm')
    for a in [(0, 0, g) for g in (-6, -3, 0, 5, 10, 14, 18, 22, 26, 30)] + [(6, 0, 22), (-6, 0, 22), (esq['poses']['olho_recolhe']['olho_' + l][0], 0, 0)]:
        M = krav.mundo(esq, {'olho_' + l: list(a)})['olho_' + l]; d = dist(q @ M[:3, :3].T + M[:3, 3]); diz('MIRA', l, [round(x) for x in a], 'entrou (>0,15 mm)', round(float((d[fora] < -.15).mean()) * 100, 2), '% mais fundo', round(float(d[fora].min()), 2), 'mm; pé mais alto', round(float(d[pe].max()), 2), 'mm; pé à mostra (>0,1)', round(float((d[pe] > .1).mean()) * 100, 1), '%')
