# igual.py <a.blend> <b.blend>: compara malha, uv e material do peso perto de duas versoes do corpo, peca por peca
import bpy, sys, hashlib
import numpy as np
def le(f):
    bpy.ops.wm.open_mainfile(filepath=f); R = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        m = o.data; v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); l = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', l); u = np.empty(0, np.float32)
        if m.uv_layers.active: u = np.empty(len(m.loops) * 2, np.float32); m.uv_layers.active.data.foreach_get('uv', u)
        R[o.name] = (sorted(c.name for c in o.users_collection), v, l, u, [x.name if x else None for x in m.materials], np.array(o.matrix_world))
    I = {i.name: hashlib.md5(i.packed_file.data).hexdigest() for i in bpy.data.images if i.packed_file}
    return R, I
(A, IA), (B, IB) = [le(f) for f in sys.argv[sys.argv.index('--') + 1:][:2]]
cs = {}
for n in sorted(set(A) | set(B)):
    c = (A.get(n) or B.get(n))[0]; k = str(c); cs.setdefault(k, [0, []]); cs[k][0] += 1
    if n not in A or n not in B: cs[k][1].append(n + ' falta'); continue
    a, b = A[n], B[n]; r = []
    for q, i in (('vertice', 1), ('face', 2), ('uv', 3)):
        if a[i].shape != b[i].shape: r.append(q + ' contagem')
        elif a[i].size and np.abs(a[i] - b[i]).max() > 0: r.append('%s %.2g' % (q, np.abs(a[i] - b[i]).max()))
    if a[4] != b[4]: r.append('material')
    if np.abs(a[5] - b[5]).max() > 0: r.append('matriz')
    if r: cs[k][1].append(n + ': ' + ', '.join(r))
for k, (n, r) in cs.items(): print('IGUAL', k, n, 'objetos,', len(r), 'diferentes', r[:6])
for n in sorted(set(IA) | set(IB)): print('IGUAL imagem', n, 'igual' if IA.get(n) == IB.get(n) else 'DIFERENTE')
