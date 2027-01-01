"""Plumagem do pinguim: dezenas de milhares de penas curtas modeladas, presas aos ossos, com a cor tirada da pele escaneada (a foto original é pequena e borra de perto).
Também refaz bico e olho. empluma(E) roda uma vez por espécie; veste(z, 'longe' | 'filhote') troca a plumagem de um bicho."""
PLUMA = ['perto']
def _pele(o):
    me = o.data; me.calc_loop_triangles(); nT = len(me.loop_triangles); nV = len(me.vertices)
    def pega(c, n, k, t=np.float32): a = np.empty(n * k, t); return a
    co = np.empty(nV * 3, np.float32); me.vertices.foreach_get('co', co); no_ = np.empty(nV * 3, np.float32); me.vertices.foreach_get('normal', no_)
    tv = np.empty(nT * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tl = np.empty(nT * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); mi = np.empty(nT, np.int32); me.loop_triangles.foreach_get('material_index', mi)
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); W = np.zeros((nV, len(o.vertex_groups)), np.float32)
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    return co.reshape(-1, 3), no_.reshape(-1, 3), tv.reshape(-1, 3), tl.reshape(-1, 3), mi, uv.reshape(-1, 2), W
OLHOS_P = []
def _medidas(P, tipo):
    """comprimento, largura e levantada da pena em cada ponto do corpo (corpo em pé com altura 1, cara para -y)"""
    z = P[:, 2]; l = np.interp(z, [.05, .30, .62, .78, .88, 1.], [.017, .021, .020, .0155, .0115, .0115]); w = l * .36; h = np.full(len(z), .125)
    asa = np.abs(P[:, 0]) > .185; l = np.where(asa, .0115, l); w = np.where(asa, .0052, w); h = np.where(asa, .10, h)
    cara = (z > .80) & (P[:, 1] < -.15); l = np.where(cara, .0085, l); w = np.where(cara, .0034, w)
    if tipo == 'longe': l, w = l * 1.9, w * 2.3
    if tipo == 'filhote': l, w, h = l * np.where(cara, 1.5, 1.9), l * .17, np.where(cara, .32, .62)
    return l, w, h
def _plumas(o, tipo, mats, semente=7):
    co, nr, tv, tl, mi, uv, W = _pele(o); rd = np.random.default_rng(semente); ng = [g.name for g in o.vertex_groups]
    a, b, c = co[tv[:, 0]], co[tv[:, 1]], co[tv[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; ce = (a + b + c) / 3; l, w, _ = _medidas(ce, tipo)
    pe = sum((W[tv[:, 0], ng.index(n)] for n in ('pe.L', 'pe.R') if n in ng), np.zeros(len(ce))); ok = (pe < .55) & (ce[:, 2] > .035) & ~((ce[:, 1] < -.212) & (ce[:, 2] > .78))
    for e, r in OLHOS_P: ok &= np.linalg.norm(ce - np.array(e), axis=1) > r * 1.12
    den = ar * ok * {'perto': 2.7, 'longe': 2.2, 'filhote': 4.2}[tipo] / (l * w * .7); n = rd.poisson(den); T = np.repeat(np.arange(len(n)), n); N = len(T)
    r1, r2 = np.sqrt(rd.random(N)), rd.random(N); B = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], 1).astype(np.float32); tri = tv[T]; P = (co[tri] * B[..., None]).sum(1); n_ = (nr[tri] * B[..., None]).sum(1); n_ /= np.linalg.norm(n_, axis=1, keepdims=True) + 1e-9; U = (uv[tl[T]] * B[..., None]).sum(1); Wf = (W[tri] * B[..., None]).sum(1); M = mi[T]
    l, w, h = _medidas(P, tipo); k = np.clip((P[:, 2] - .80) / .12, 0, 1); d = np.stack([np.zeros(N), k, -(1 - k) - .22], 1); d += rd.normal(0, .13 if tipo != 'filhote' else .45, (N, 3)); d -= n_ * (d * n_).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    s = np.cross(n_, d); rol = rd.normal(0, .10, N)[:, None]; s = s + n_ * rol; s /= np.linalg.norm(s, axis=1, keepdims=True); l = (l * rd.uniform(.8, 1.18, N))[:, None]; w = (w * rd.uniform(.85, 1.15, N) / 2)[:, None]; h = (h * rd.uniform(.7, 1.35, N))[:, None]
    P = P - n_ * .0006; cai = .35 if tipo == 'filhote' else 0
    pt = lambda u, la, al: P + d * (l * u) + n_ * (l * h * al) + s * (w * la) + np.array([0, 0, -1.]) * (l * cai * u * u)
    V = np.stack([pt(0, -.62, 0), pt(0, .62, 0), pt(.56, -1, .72), pt(.56, 1, .72), pt(1, 0, 1.)], 1).reshape(-1, 3).astype(np.float32); i = np.arange(N, dtype=np.int32)[:, None] * 5
    me = bpy.data.meshes.new('pluma_' + tipo); me.vertices.add(N * 5); me.vertices.foreach_set('co', V.ravel()); L = np.concatenate([i + [0, 2, 3, 1], i + [2, 4, 3]], 1).astype(np.int32).ravel(); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L); st = (np.arange(N, dtype=np.int32)[:, None] * 7 + [0, 4]).astype(np.int32).ravel(); me.polygons.add(N * 2); me.polygons.foreach_set('loop_start', st); me.polygons.foreach_set('loop_total', np.tile(np.array([4, 3], np.int32), N)); me.update(calc_edges=True)
    [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', np.repeat(M, 2).astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(N * 2, bool)); x = me.uv_layers.new(name='UVMap'); x.data.foreach_set('uv', np.repeat(U, 7, 0).astype(np.float32).ravel())
    at = me.attributes.new('jeito', 'FLOAT', 'POINT'); cor = rd.normal(1, .11, N).clip(.68, 1.35)[:, None] * np.array([[.58, .58, .92, .92, 1.10]]); at.data.foreach_set('value', cor.astype(np.float32).ravel())
    nn = np.repeat(n_, 5, 0) + np.tile(np.array([0, 0, -.12, .12, 0]), N)[:, None] * np.repeat(s, 5, 0) + np.repeat(d * .10, 5, 0); nn /= np.linalg.norm(nn, axis=1, keepdims=True); me.normals_split_custom_set_from_vertices(nn.astype(np.float32).tolist())
    p = bpy.data.objects.new('pluma_' + tipo, me); sc.collection.objects.link(p); p.parent = o.parent; p.matrix_parent_inverse = o.matrix_parent_inverse.copy(); p.matrix_basis = o.matrix_basis.copy(); p.hide_render = True; Wf /= Wf.sum(1, keepdims=True) + 1e-9; qz = np.round(Wf * 40).astype(np.int32)
    for g, nome in enumerate(ng):
        vg = p.vertex_groups.new(name=nome)
        for v in np.unique(qz[:, g]):
            if v > 0: f = np.nonzero(qz[:, g] == v)[0]; vg.add((f[:, None] * 5 + np.arange(5)).ravel().tolist(), float(v) / 40, 'REPLACE')
    print('PLUMAGEM', tipo, N, 'penas', flush=True); return p
def _mat_pluma(orig, tipo):
    """cor da pele escaneada no pé da pena, com variação de pena para pena e ponta mais clara"""
    M, nt, b = material(f'pluma_{tipo}'); img = next((x.image for x in orig.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image), None); j = no(nt, 'ShaderNodeAttribute', attribute_name='jeito')
    if 'faixa' in orig.name: cor = mistura(nt, conta(nt, 'MULTIPLY', j.outputs['Fac'], .55), (.20, .095, .010), (.62, .37, .07))
    else: t = no(nt, 'ShaderNodeTexImage'); t.image = img; hs = no(nt, 'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .62; hs.inputs['Value'].default_value = .95; nt.links.new(t.outputs['Color'], hs.inputs['Color']); cor = hs.outputs['Color']
    if tipo == 'filhote': cor = mistura(nt, .74, cor, (.165, .130, .105))
    c3 = no(nt, 'ShaderNodeCombineXYZ'); [nt.links.new(j.outputs['Fac'], c3.inputs[q]) for q in range(3)]; nt.links.new(mistura(nt, 1, cor, c3.outputs[0], 'MULTIPLY'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .80 if tipo == 'filhote' else .52; b.inputs['Specular IOR Level'].default_value = .35; b.inputs['Sheen Weight'].default_value = .25 if tipo == 'filhote' else .08; return M
def _bico(o):
    """tira a foto borrada do bico: chifre escuro com risca clara, linha da boca e brilho"""
    me = o.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); a = me.attributes.new('repouso', 'FLOAT_VECTOR', 'POINT') if 'repouso' not in me.attributes else me.attributes['repouso']; a.data.foreach_set('vector', co); M, nt, b = material('bico'); _, x, y, z = eixos(nt); f = conta(nt, 'MULTIPLY', y, -1); r = ruido(nt, 60, 6, .35, .65)
    fr = conta(nt, 'ADD', f, conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', r, .5), .012)); risca = conta(nt, 'MULTIPLY', faixa_(nt, fr, .272, .277), conta(nt, 'SUBTRACT', 1, faixa_(nt, fr, .288, .294))); boca = conta(nt, 'ABSOLUTE', conta(nt, 'SUBTRACT', z, conta(nt, 'SUBTRACT', .905, conta(nt, 'MULTIPLY', f, .175)))); ri = conta(nt, 'SUBTRACT', 1, faixa_(nt, boca, .0008, .0030))
    nt.links.new(mistura(nt, ri, mistura(nt, risca, mistura(nt, r, (.014, .013, .015), (.050, .044, .044)), (.36, .31, .28)), (.004, .003, .003)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .34; bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .002; nt.links.new(conta(nt, 'SUBTRACT', r, conta(nt, 'MULTIPLY', ri, 3)), bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    me.materials.append(M); k = len(me.materials) - 1; co = co.reshape(-1, 3)
    for p in me.polygons:
        c = p.center
        if c.y < -.209 and c.z > .78: p.material_index = k
def _olhos(o):
    """duas esferas molhadas com pálpebra, no lugar do borrão"""
    co, nr, *_ = _pele(o); S = []; me = bpy.data.meshes.new('olhos'); V, F, I = [], [], []; R = .0125; mx = co[(co[:, 2] > .84) & (co[:, 1] > -.20)][:, 0]; meio = (mx.min() + mx.max()) / 2
    for lado in (-1, 1):
        d = np.abs(co[:, 1] + .172) + np.abs(co[:, 2] - .936) + 9. * ((co[:, 0] - meio) * lado < .02); i = np.argsort(d)[:10]; c = co[i].mean(0); n = nr[i].mean(0); n /= np.linalg.norm(n); ce = c - n * R * .52; OLHOS_P.append((tuple(c), R * 1.15)); u = np.cross(n, [0, 0, 1.]); u /= np.linalg.norm(u); v = np.cross(n, u)
        k0 = len(V); A, Bn = 28, 14
        for a in range(Bn + 1):
            t = math.pi * .62 * a / Bn
            for q in range(A): w = 6.28318 * q / A; V.append(tuple(ce + R * (n * math.cos(t) + (u * math.cos(w) + v * math.sin(w)) * math.sin(t))))
        for a in range(Bn):
            for q in range(A): F.append((k0 + a * A + q, k0 + a * A + (q + 1) % A, k0 + (a + 1) * A + (q + 1) % A, k0 + (a + 1) * A + q)); I.append(0 if a < 6 else 1)
        k0 = len(V); A2 = 10   # pálpebra
        for q in range(A):
            w = 6.28318 * q / A; e = u * math.cos(w) + v * math.sin(w)
            for a in range(A2): h = 6.28318 * a / A2; V.append(tuple(ce + e * R * (.93 + .17 * math.cos(h)) * (1 - .13 * abs(math.sin(w))) + n * R * (.42 + .20 * math.sin(h))))
        for q in range(A):
            for a in range(A2): F.append((k0 + q * A2 + a, k0 + q * A2 + (a + 1) % A2, k0 + ((q + 1) % A) * A2 + (a + 1) % A2, k0 + ((q + 1) % A) * A2 + a)); I.append(2)
        print('OLHO', lado, [round(float(x), 3) for x in c], [round(float(x), 2) for x in n], flush=True)
    me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F))
    for nome, cor, rug in (('pupila', (.002, .002, .002), .04), ('iris', (.055, .018, .007), .06), ('palpebra', (.030, .024, .026), .42)): M, nt, b = material(nome); b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Coat Weight'].default_value = 1. if nome != 'palpebra' else .2; b.inputs['Coat Roughness'].default_value = .03; me.materials.append(M)
    me.polygons.foreach_set('material_index', I); me.update(); p = bpy.data.objects.new('olhos', me); sc.collection.objects.link(p); p.parent = o.parent; p.matrix_parent_inverse = o.matrix_parent_inverse.copy(); p.matrix_basis = o.matrix_basis.copy(); p.hide_render = True; vg = p.vertex_groups.new(name='cabeca'); vg.add(list(range(len(V))), 1, 'REPLACE'); return p
def empluma(E):
    o = max(E.mal, key=lambda m: len(m.data.vertices)); orig = [m for m in o.data.materials if m]; OLHOS_P.clear(); ol = _olhos(o); E.pluma = {}
    for t in ('perto', 'longe', 'filhote'): E.pluma[t] = _plumas(o, t, [_mat_pluma(m, t) for m in orig])
    _bico(o)
    for p in [ol] + list(E.pluma.values()): md = p.modifiers.new('a', 'ARMATURE'); md.object = E.arm
    E.mal += [ol, E.pluma['perto']]
def veste(z, tipo, neve=0):
    for c in z.mal:
        if c.name.startswith('pluma_'):
            c.data = z.E.pluma[tipo].data; c.name = 'pluma_' + tipo
            if neve:
                c.data = c.data.copy()
                for i, m in enumerate(c.data.materials): m = m.copy(); c.data.materials[i] = m; cobre_de_neve(m, neve, .12)
    return z
