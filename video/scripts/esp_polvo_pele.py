"""Costura da barriga do polvo: no modelo, a pele liga a cabeça direto nos braços e estica até 300 vezes quando o braço abre. Corta essas faces e fecha por baixo com uma barriga."""
def costura(E):
    import bmesh
    o0 = E.mal[0]; BR_ = [n for n, _ in Octo.BR]; bo = E.arm.data.bones; C = sum((E.arm.matrix_world @ bo[n].head_local for n in BR_), Vector()) / 8; fora = 0; ilhas = 0; lugar = {}
    for a_, n in enumerate(BR_):
        k = bo[n]; i_ = 0; lugar[n] = (a_, 0)
        while k.children: k = k.children[0]; i_ += 1; lugar[k.name] = (a_, i_)
    for o in E.mal:
        me = o.data; nomes = [g.name for g in o.vertex_groups]; dom = []
        for v in me.vertices: g = max(v.groups, key=lambda g: g.weight, default=None); dom.append(lugar.get(nomes[g.group], (-1, 0)) if g else (-1, 0))
        def ruim(a, b):   # liga braço com outro braço, ou cabeça com o meio de um braço, ou pula osso no mesmo braço
            if a == b: return False
            if a[0] == b[0]: return abs(a[1] - b[1]) > 2
            return a[0] >= 0 and b[0] >= 0 or max(a[1], b[1]) > 1
        b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); mw = o.matrix_world; P = [mw @ v.co for v in b.verts]
        baixo = [dom[i][0] < 0 and P[i].z < C.z - .012 and math.hypot(P[i].x - C.x, P[i].y - C.y) < .24 for i in range(len(P))]   # boca e saia presas na cabeça: ficam penduradas quando o corpo sobe
        F = [f for f in b.faces if all(baixo[v.index] for v in f.verts) or any(ruim(dom[e.verts[0].index], dom[e.verts[1].index]) for e in f.edges)]; fora += len(F); bmesh.ops.delete(b, geom=F, context='FACES')
        b.verts.ensure_lookup_table(); b.faces.ensure_lookup_table(); b.faces.index_update(); visto = set(); lixo = []
        for f0 in b.faces:   # retalho solto que sobrou embaixo
            if f0.index in visto: continue
            L = [f0]; visto.add(f0.index); k = 0
            while k < len(L):
                for e in L[k].edges:
                    for g in e.link_faces:
                        if g.index not in visto: visto.add(g.index); L.append(g)
                k += 1
            if len(L) < 1500:
                c = mw @ (sum((g.calc_center_median() for g in L), Vector()) / len(L))
                if c.z < C.z + .02 and math.hypot(c.x - C.x, c.y - C.y) < .26: lixo += L; ilhas += 1
        bmesh.ops.delete(b, geom=lixo, context='FACES'); b.to_mesh(me); b.free(); me.update()
    inv = o0.matrix_world.inverted(); V, F = [], []; n, m = 40, 22
    for j in range(m + 1):
        th = math.pi * j / m
        for i in range(n): a = 6.28318 * i / n; r = 1 + .035 * math.sin(8 * a) * math.sin(th); V.append(tuple(inv @ (C + Vector((.100 * r * math.sin(th) * math.cos(a), .100 * r * math.sin(th) * math.sin(a), .012 + .080 * math.cos(th))))))
    for j in range(m):
        for i in range(n): F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n))
    me = bpy.data.meshes.new('barriga'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); M, nt, bs = material('barriga'); nt.links.new(mistura(nt, ruido(nt, 26, 7, .3, .7), (.105, .060, .040), (.23, .15, .105)), bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = .42; bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .4; bp.inputs['Distance'].default_value = .006; nt.links.new(ruido(nt, 90, 5, .3, .7), bp.inputs['Height']); nt.links.new(bp.outputs[0], bs.inputs['Normal']); me.materials.append(M)
    p = bpy.data.objects.new('barriga', me); sc.collection.objects.link(p); p.parent = o0.parent; p.matrix_parent_inverse = o0.matrix_parent_inverse.copy(); p.matrix_basis = o0.matrix_basis.copy(); p.hide_render = True; p.vertex_groups.new(name='Bone004_02').add(list(range(len(V))), 1, 'REPLACE'); md = p.modifiers.new('a', 'ARMATURE'); md.object = E.arm; E.barriga = p; print('COSTURA do polvo:', fora, 'faces cortadas', ilhas, 'retalhos', flush=True)
