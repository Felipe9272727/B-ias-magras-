"""Costura da barriga do polvo: no modelo, a pele liga a cabeça direto nos braços e estica até 300 vezes quando o braço abre. Corta essas faces e fecha por baixo com uma barriga."""
def costura(E):
    import bmesh
    o0 = E.mal[0]; BR_ = [n for n, _ in Octo.BR]; C = sum((E.arm.matrix_world @ E.arm.data.bones[n].head_local for n in BR_), Vector()) / 8; fora = 0
    for o in E.mal:
        me = o.data; nV = len(me.vertices); W = np.zeros((nV, len(o.vertex_groups)), np.float32)
        for v in me.vertices:
            for g in v.groups: W[v.index, g.group] = g.weight
        A = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', A); A = A.reshape(-1, 2); dur = np.zeros(len(A), np.float32)
        for k in range(0, len(A), 40000): dur[k:k + 40000] = np.abs(W[A[k:k + 40000, 0]] - W[A[k:k + 40000, 1]]).sum(1)
        mau = set(np.nonzero(dur > .85)[0].tolist())
        if not mau: continue
        b = bmesh.new(); b.from_mesh(me); b.edges.ensure_lookup_table(); F = {f for i in mau for f in b.edges[i].link_faces}; fora += len(F); bmesh.ops.delete(b, geom=list(F), context='FACES'); b.to_mesh(me); b.free(); me.update()
    inv = o0.matrix_world.inverted(); V, F = [], []; n, m = 40, 22
    for j in range(m + 1):
        th = math.pi * j / m
        for i in range(n): a = 6.28318 * i / n; r = 1 + .035 * math.sin(8 * a) * math.sin(th); V.append(tuple(inv @ (C + Vector((.100 * r * math.sin(th) * math.cos(a), .100 * r * math.sin(th) * math.sin(a), .012 + .080 * math.cos(th))))))
    for j in range(m):
        for i in range(n): F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
    me = bpy.data.meshes.new('barriga'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); M, nt, bs = material('barriga'); nt.links.new(mistura(nt, ruido(nt, 26, 7, .3, .7), (.105, .060, .040), (.23, .15, .105)), bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .42; bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .4; bp.inputs['Distance'].default_value = .006; nt.links.new(ruido(nt, 90, 5, .3, .7), bp.inputs['Height']); nt.links.new(bp.outputs[0], bs.inputs['Normal']); me.materials.append(M)
    p = bpy.data.objects.new('barriga', me); sc.collection.objects.link(p); p.parent = o0.parent; p.matrix_parent_inverse = o0.matrix_parent_inverse.copy(); p.matrix_basis = o0.matrix_basis.copy(); p.hide_render = True; p.vertex_groups.new(name='Bone004_02').add(list(range(len(V))), 1, 'REPLACE'); md = p.modifiers.new('a', 'ARMATURE'); md.object = E.arm; E.barriga = p; print('COSTURA do polvo:', fora, 'faces cortadas', flush=True)
