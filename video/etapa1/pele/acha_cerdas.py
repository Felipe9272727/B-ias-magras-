"""lê no escaneamento os retalhos soltos que são pelo e guarda raiz, direção e comprimento de cada um, no referencial do contrato"""
import bpy, sys, os, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escaneamento as E, bruto as B
bpy.ops.wm.read_factory_settings(use_empty=True); o, _ = E.carrega(1.0); me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = B.leva(co.reshape(-1, 3)); print('CAIXA mm', (co.min(0) * 1000).round(1), (co.max(0) * 1000).round(1)); tri = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', tri); tri = tri.reshape(-1, 3)
r = E.ilhas(n, tri); u, c = np.unique(r, return_counts=True); pr = u[c.argmax()]; f = tri[r[tri[:, 0]] == pr]; us = np.unique(f); nv = np.full(n, -1); nv[us] = np.arange(len(us)); bv = BVHTree.FromPolygons([tuple(p) for p in co[us].tolist()], nv[f].tolist()); R = []; fora = [0, 0]
for k in u:
    if k == pr: continue
    p = co[r == k]
    if len(p) < 3: continue
    q = p - p.mean(0); w, v = np.linalg.eigh(q.T @ q / len(p)); s = np.sqrt(np.maximum(w, 0))[::-1]; eixo = v[:, 2]
    if s[0] < 2.2 * s[1]: fora[0] += 1; continue
    t = q @ eixo; a, b = p[t.argmin()], p[t.argmax()]; A, Z = bv.find_nearest(Vector(a.tolist())), bv.find_nearest(Vector(b.tolist()))
    if Z[3] < A[3]: a, b, A = b, a, Z
    la, na, _, da = A
    if da > .0045: fora[1] += 1; continue
    d = np.array(b) - np.array(la); comp = float(np.linalg.norm(d)); d = d / max(comp, 1e-9); na = np.array(na)
    if float(d @ na) < .12: d = d + .5 * na; d /= np.linalg.norm(d)
    R.append([round(float(x), 5) for x in (*la, *d)] + [round(min(comp, .0042), 5)])
R = np.array(R); print('CERDAS', len(R), 'fora (bolota, longe)', fora, 'comprimento mm', np.percentile(R[:, 6] * 1000, [5, 25, 50, 75, 95]).round(2)); json.dump(R.tolist(), open(os.environ['SAIDA'] + '/cerdas_raiz.json', 'w'))
