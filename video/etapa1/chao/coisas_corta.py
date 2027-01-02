"""Concha quebrada, cacos e cracas a partir de peças escaneadas livres: corta com borda de quebra, encolhe e guarda num .blend só."""
import bpy, bmesh, math, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

crus, saida = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene


def traz(nome, tamanho):
    """importa, junta, deita (lado mais fino para cima) e põe na largura pedida, em metros"""
    d = f'{crus}/{nome}'; cabeca = open(d + '/bruto', 'rb').read(8); antes = set(bpy.data.objects)
    if cabeca[:4] == b'glTF': shutil.copy(d + '/bruto', d + '/peca.glb'); bpy.ops.import_scene.gltf(filepath=d + '/peca.glb')
    elif cabeca[:7] == b'BLENDER' or cabeca[:4] in (b'\x28\xb5\x2f\xfd', b'\x1f\x8b\x08\x00'):
        with bpy.data.libraries.load(d + '/bruto') as (de, para): para.objects = de.objects
        for o in para.objects:
            if o: cena.collection.objects.link(o)
    else: raise SystemExit(f'{nome}: formato {cabeca!r}')
    novos = [o for o in bpy.data.objects if o not in antes and o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
    for o in novos: o.select_set(True)
    bpy.context.view_layer.objects.active = novos[0]
    if len(novos) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.parent = None; M = o.matrix_world.copy(); o.data.transform(M); o.matrix_world = Matrix(); o.name = nome
    V = np.array([v.co for v in o.data.vertices]); c = (V.max(0) + V.min(0)) / 2; E, W = np.linalg.eigh(np.cov((V - c).T)); R = W[:, ::-1].T
    if np.linalg.det(R) < 0: R[2] *= -1
    k = tamanho / np.ptp((V - c) @ R.T, 0).max(); T = Matrix.Identity(4)
    for i in range(3):
        for j in range(3): T[i][j] = R[i, j] * k
    T.translation = Vector(-k * R @ c); o.data.transform(T)
    V = np.array([v.co for v in o.data.vertices]); r = np.hypot(V[:, 0], V[:, 1]); q = np.quantile(r, [.3, .8])
    if V[r < q[0], 2].mean() > V[r > q[1], 2].mean(): o.data.transform(Matrix.Rotation(math.pi, 4, 'X'))      # fica de boca para cima
    print('PECA', nome, len(o.data.polygons), 'faces', np.round(np.ptp(np.array([v.co for v in o.data.vertices]), 0) * 1000, 1), 'mm', [m.name for m in o.data.materials], flush=True); return o


def quebrado(g, cantos, raio, torto=.30, lasca=.020, passos=90):
    """contorno de caco: poucos cantos, lados quase retos, borda lascada"""
    a = np.sort((np.arange(cantos) + g.uniform(-.32, .32, cantos)) / cantos * 2 * math.pi); r = raio * g.uniform(1 - torto, 1 + torto * .6, cantos)
    C = np.stack([r * np.cos(a), r * np.sin(a)], 1); u = np.linspace(0, cantos, passos, endpoint=False); i = u.astype(int); f = (u - i)[:, None]
    P = C[i] * (1 - f) + C[(i + 1) % cantos] * f; n = P / np.linalg.norm(P, axis=1, keepdims=True); s = 2 * math.pi * u / cantos
    dente = sum(g.uniform(.4, 1) * np.sin(k * s + g.uniform(0, 6.28)) for k in (7, 11, 17, 23, 31)) / 2.2
    return P + n * (dente * lasca * raio + g.normal(0, lasca * .35 * raio, passos))[:, None]


def cor_de(o):
    """imagem de cor da peça, como matriz linear"""
    for m in o.data.materials:
        if not (m and m.use_nodes): continue
        ims = [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]; p = m.node_tree.nodes.get('Principled BSDF'); l = p.inputs['Base Color'].links if p else []; fila, visto = [k.from_node for k in l], set()
        while fila:
            n = fila.pop(0)
            if n in visto: continue
            visto.add(n)
            if n.type == 'TEX_IMAGE' and n.image: ims = [n.image] + ims; break
            fila += [k.from_node for i in n.inputs for k in i.links]
        if ims: im = ims[0]; W, H = im.size; x = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(x); x = x.reshape(H, W, 4)[..., :3]; print('COR', im.name, W, H, 'media', np.round(x.mean((0, 1)), 3)); return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4) if im.colorspace_settings.name == 'sRGB' else x
    return np.full((2, 2, 3), .5, np.float32)


def prepara(o):
    """árvore de raios, mais o que é preciso para ler a cor no ponto atingido"""
    me = o.data; me.calc_loop_triangles(); T = np.array([t.vertices for t in me.loop_triangles]); L = np.array([t.loops for t in me.loop_triangles]); V = np.array([v.co for v in me.vertices]); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv)
    return BVHTree.FromPolygons(V.tolist(), T.tolist()), V[T], uv.reshape(-1, 2)[L], cor_de(o)


def toca(ar, x, y, de):
    """raio na vertical: altura e cor de onde bate (None se passa reto)"""
    arv, T, U, im = ar; p, _, i, _ = arv.ray_cast(Vector((x, y, .3 * de)), Vector((0, 0, -de)))
    if p is None: return None
    a, b, c = T[i]; n = np.cross(b - a, c - a); q = np.array(p); k = n @ n + 1e-30; v, w = np.cross(q - a, c - a) @ n / k, np.cross(b - a, q - a) @ n / k; t = U[i, 0] * (1 - v - w) + U[i, 1] * v + U[i, 2] * w; H, W = im.shape[:2]
    return p.z, im[int(t[1] % 1 * H) % H, int(t[0] % 1 * W) % W]


def lasca_de(ar, nome, contorno, meio, gira=0., passo=.00016, grossa=(.0006, .0019), g=None):
    """caco: as duas faces verdadeiras da concha dentro do contorno, e a quebra em volta com a espessura dela"""
    g = g or np.random.default_rng(1); c, s = math.cos(gira), math.sin(gira); C = contorno @ np.array([[c, s], [-s, c]]) + np.array(meio); O = np.array(meio); k = len(C); lim = []
    for p in C:                                 # se o contorno passa da beirada, para na beirada natural da concha
        lo, hi = 0., 1.
        if toca(ar, *p, 1) is None:
            for _ in range(9): m = (lo + hi) / 2; lo, hi = (m, hi) if toca(ar, *(O + (p - O) * m), 1) else (lo, m)
            hi = lo * .995
        lim.append(hi)
    C = O + (C - O) * np.array(lim)[:, None]; R = np.linalg.norm(C - O, axis=1); na = max(int(2 * math.pi * R.mean() / passo), 40); nr = max(int(R.mean() / passo), 10); u = np.arange(na) / na * k; i = u.astype(int); f = (u - i)[:, None]; D = C[i] * (1 - f) + C[(i + 1) % k] * f - O
    topo, baixo, cima_c, baixo_c = [], [], [], []; ult = None
    for r in np.linspace(0, 1, nr + 1)[1:]:
        for d in D:
            p = O + d * r; a, b = toca(ar, *p, 1), toca(ar, *p, -1); a = a or ult or (0., np.array([.6, .55, .48])); ult = a; e = np.clip(a[0] - b[0], *grossa) if b else grossa[0]; topo.append((*p, a[0])); baixo.append((*p, a[0] - e)); cima_c.append(a[1]); baixo_c.append(b[1] if b else a[1])
    topo, baixo = np.array(topo), np.array(baixo); z = topo[:, 2].reshape(nr, na); z = np.where(np.abs(z - np.median(z, 1, keepdims=True)) > .012, np.median(z, 1, keepdims=True), z)       # raio perdido não vira agulha
    for _ in range(2): z = (np.roll(z, 1, 1) + np.roll(z, -1, 1) + 2 * z) / 4
    e = (topo[:, 2] - baixo[:, 2]).reshape(nr, na)
    for _ in range(6): e = (np.roll(e, 1, 1) + np.roll(e, -1, 1) + 2 * e) / 4; e[1:-1] = (e[:-2] + e[2:] + 2 * e[1:-1]) / 4
    topo[:, 2] = z.ravel(); baixo[:, 2] = (z - e).ravel(); m0 = np.array([[*O, z[0].mean()]]); m1 = np.array([[*O, (z - e)[0].mean()]]); fim = (nr - 1) * na
    nq = 4; quebra = []                         # a quebra: camadas ásperas entre uma face e a outra
    for q in range(1, nq): w = q / nq; p = topo[fim:] * (1 - w) + baixo[fim:] * w; fora = np.append(D, np.zeros((na, 1)), 1); fora /= np.linalg.norm(fora, axis=1, keepdims=True); quebra.append(p + fora * (g.normal(0, .00006, na) - .00010 * math.sin(math.pi * w) + .00005 * (q % 2))[:, None])
    V = np.concatenate([topo, baixo, *quebra, m0, m1]); N = nr * na; g0 = np.arange(nr * na).reshape(nr, na); viz = np.roll(g0, -1, 1); F = [np.stack([g0[:-1], g0[1:], viz[1:], viz[:-1]], -1).reshape(-1, 4), np.stack([g0[:-1], viz[:-1], viz[1:], g0[1:]], -1).reshape(-1, 4) + N]
    tiras = [np.arange(na) + fim] + [2 * N + na * q + np.arange(na) for q in range(nq - 1)] + [np.arange(na) + N + fim]
    for a, b in zip(tiras[:-1], tiras[1:]): F.append(np.stack([a, b, np.roll(b, -1), np.roll(a, -1)], -1))
    c0, c1 = 2 * N + na * (nq - 1), 2 * N + na * (nq - 1) + 1; F.append(np.stack([np.full(na, c0), g0[0], viz[0], viz[0]], -1)); F.append(np.stack([np.full(na, c1), viz[0] + N, g0[0] + N, g0[0] + N], -1))
    giz = np.array([.62, .565, .48]); K = np.concatenate([cima_c, baixo_c, giz * g.uniform(.72, 1.1, (na * (nq - 1), 1)), [cima_c[0], baixo_c[0]]]); meio3 = (V.max(0) + V.min(0)) / 2; V = V - meio3; lados = [tuple(dict.fromkeys(f)) for f in np.concatenate(F).tolist()]
    me = bpy.data.meshes.new(nome); me.from_pydata(V.tolist(), [], lados); me.validate(); a = me.color_attributes.new('cor', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.append(K, np.ones((len(K), 1)), 1).astype(np.float32).ravel())
    for f in me.polygons: f.use_smooth = True
    me.materials.append(nacar); o = bpy.data.objects.new(nome, me); cena.collection.objects.link(o); print('CACO', nome, len(me.polygons), 'faces', np.round(np.ptp(V, 0) * 1000, 1), 'mm; espessura', np.round([e.min() * 1000, e.max() * 1000], 2), flush=True); return o


def lugar(ar, contorno, g, largo, raso=.30, tenta=60):
    """procura na concha um pedaço inteiro e raso para recortar: devolve (centro, giro)"""
    melhor = None
    for _ in range(tenta):
        a, r, gira = g.uniform(0, 6.28), largo * math.sqrt(g.random()), g.uniform(0, 6.28); c = (r * math.cos(a), r * .7 * math.sin(a)); R = np.array([[math.cos(gira), math.sin(gira)], [-math.sin(gira), math.cos(gira)]]); z = [toca(ar, *(p @ R * f + c), 1) for p in contorno[::9] for f in (.5, 1.)]
        falta = np.mean([v is None for v in z]); h = [v[0] for v in z if v]; nota = falta * 1.2 + (abs(np.ptp(h) / np.ptp(contorno, 0).max() - raso) if h else 9)
        if melhor is None or nota < melhor[0]: melhor = (nota, c, gira)
    print('LUGAR', round(melhor[0], 2), np.round(np.array(melhor[1]) * 1000, 1)); return melhor[1], melhor[2]


nacar = bpy.data.materials.new('concha'); nacar.use_nodes = True; nt = nacar.node_tree; b = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'cor'; nt.links.new(at.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55


def encolhe(o, lado):
    """imagens no tamanho que a peça usa na tela"""
    for m in o.data.materials:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and max(n.image.size) > lado: n.image.scale(lado, lado * n.image.size[1] // n.image.size[0])


g = np.random.default_rng(11); fica = []
concha = traz('concha', .058); ar = prepara(concha)
C = quebrado(g, 7, .0172, .22, .016, 150); fica.append(lasca_de(ar, 'concha_quebrada', C, *lugar(ar, C, g, .016, .26), grossa=(.0006, .0016), g=g))
for k in range(6): C = quebrado(g, 4 + k % 2, g.uniform(.0022, .0062), .32, .03, 60); fica.append(lasca_de(ar, f'caco_{k}', C, *lugar(ar, C, g, .018, .22, 20), grossa=(.0005, .0011), g=g))
bpy.data.objects.remove(concha)
for nome, tam, n in (('leque', .060, 5), ('torcida', .060, 3)):
    o = traz(nome, tam); ar = prepara(o)
    for k in range(n): C = quebrado(g, 4 + k % 3, g.uniform(.0025, .0075), .32, .03, 60); fica.append(lasca_de(ar, f'caco_{nome}_{k}', C, *lugar(ar, C, g, .020, .22, 20), grossa=(.0004, .0013), g=g))
    bpy.data.objects.remove(o)
craca = traz('craca', .014); encolhe(craca, 1024); d = craca.modifiers.new('menos', 'DECIMATE'); d.ratio = .09; dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(craca.evaluated_get(dg)); craca.modifiers.clear(); craca.data = m
for f in craca.data.polygons: f.use_smooth = True
fica.append(craca); fica = [f for f in fica if f]
for m in craca.data.materials:
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image: n.image.pack()
# folha de prova: todas as peças em fila, vistas de três quartos
sys.argv += ['--']; import palco
palco.ajusta(cena, 1600, 1000, 48); c = bpy.data.cameras.new('cam'); oc = bpy.data.objects.new('cam', c); cena.collection.objects.link(oc); cena.camera = oc; oc.location = (.055, -.16, .19); oc.rotation_euler = (Vector((.055, .018, 0)) - oc.location).to_track_quat('-Z', 'Y').to_euler(); c.lens = 62; c.clip_start = .005; bpy.context.view_layer.update(); palco.luz(cena, 50, 2.0)
for k, p in enumerate(fica): p.location = (.010, .018, .004) if k == 0 else (.044 + .017 * ((k - 1) % 5), .048 - .020 * ((k - 1) // 5), .003)
m = bpy.data.materials.new('mesa'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.12, .11, .10, 1); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -.004)); mesa = bpy.context.object; mesa.data.materials.append(m)
cena.render.filepath = saida + '/coisas.jpg'; bpy.ops.render.render(write_still=True)
for o in list(bpy.data.objects):
    if o not in fica: bpy.data.objects.remove(o)
for p in fica: p.location = (0, 0, 0)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=saida + '/chao_coisas_v1.blend', compress=True); print('GUARDADO', [p.name for p in fica])
