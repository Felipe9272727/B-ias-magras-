"""Concha quebrada, cacos e cracas a partir de peças escaneadas livres: corta com borda de quebra, encolhe e guarda num .blend só."""
import bpy, bmesh, math, os, shutil, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector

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


borda = bpy.data.materials.new('quebra'); borda.use_nodes = True; b = borda.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.66, .60, .50, 1); b.inputs['Roughness'].default_value = .85


def corta(o, nome, contorno, meio, gira=0., faces=None):
    """pedaço de `o` dentro do contorno, com a espessura da concha aparecendo na quebra"""
    bm = bmesh.new(); z = .2; c, s = math.cos(gira), math.sin(gira); P = [(meio[0] + c * x - s * y, meio[1] + s * x + c * y) for x, y in contorno]
    cima = [bm.verts.new((x, y, z)) for x, y in P]; baixo = [bm.verts.new((x, y, -z)) for x, y in P]; n = len(P)
    bm.faces.new(cima); bm.faces.new(baixo[::-1])
    for i in range(n): bm.faces.new((baixo[i], baixo[(i + 1) % n], cima[(i + 1) % n], cima[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('faca'); bm.to_mesh(me); bm.free(); me.materials.append(borda); faca = bpy.data.objects.new('faca', me); cena.collection.objects.link(faca)
    p = o.copy(); p.data = o.data.copy(); p.name = p.data.name = nome; cena.collection.objects.link(p); p.data.materials.append(borda)
    m = p.modifiers.new('corte', 'BOOLEAN'); m.operation = 'INTERSECT'; m.solver = 'EXACT'; m.object = faca; m.use_self = True; m.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get(); novo = bpy.data.meshes.new_from_object(p.evaluated_get(dg)); p.modifiers.clear(); p.data = novo; bpy.data.objects.remove(faca)
    bm = bmesh.new(); bm.from_mesh(p.data); vistos, ilhas = set(), []           # só a maior ilha: sem farelo solto do corte
    for f in bm.faces:
        if f in vistos: continue
        pilha, ilha = [f], []; vistos.add(f)
        while pilha:
            q = pilha.pop(); ilha.append(q)
            for e in q.edges:
                for v in e.link_faces:
                    if v not in vistos: vistos.add(v); pilha.append(v)
        ilhas.append(ilha)
    if not ilhas: bm.free(); bpy.data.objects.remove(p); print('VAZIO', nome); return None
    ilhas.sort(key=len); bmesh.ops.delete(bm, geom=[f for i in ilhas[:-1] for f in i], context='FACES'); bm.to_mesh(p.data); bm.free()
    V = np.array([v.co for v in p.data.vertices]); p.data.transform(Matrix.Translation(Vector(-(V.max(0) + V.min(0)) / 2)))
    if faces and len(p.data.polygons) > faces: d = p.modifiers.new('menos', 'DECIMATE'); d.ratio = faces / len(p.data.polygons); dg = bpy.context.evaluated_depsgraph_get(); novo = bpy.data.meshes.new_from_object(p.evaluated_get(dg)); p.modifiers.clear(); p.data = novo
    for f in p.data.polygons: f.use_smooth = True
    print('CORTE', nome, len(p.data.polygons), 'faces', np.round(np.ptp(np.array([v.co for v in p.data.vertices]), 0) * 1000, 1), 'mm', flush=True); return p


def encolhe(o, lado):
    """imagens no tamanho que a peça usa na tela"""
    for m in o.data.materials:
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and max(n.image.size) > lado: n.image.scale(lado, lado * n.image.size[1] // n.image.size[0])


g = np.random.default_rng(11); fica = []
concha = traz('concha', .054); encolhe(concha, 2048)
fica.append(corta(concha, 'concha_quebrada', quebrado(g, 7, .0178, .20), (.007, -.003), .4))
for k in range(5): a = g.uniform(0, 6.28); fica.append(corta(concha, f'caco_{k}', quebrado(g, 4 + k % 2, g.uniform(.0022, .0055), .32, .03, 60), (.014 * math.cos(a), .011 * math.sin(a)), g.uniform(0, 6)))
for nome, tam, n in (('leque', .060, 5), ('torcida', .060, 3)):
    o = traz(nome, tam); encolhe(o, 2048)
    d = o.modifiers.new('menos', 'DECIMATE'); d.ratio = .25; dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = m
    for k in range(n): a = g.uniform(0, 6.28); fica.append(corta(o, f'caco_{nome}_{k}', quebrado(g, 4 + k % 3, g.uniform(.0025, .0068), .32, .03, 60), (.015 * math.cos(a), .009 * math.sin(a)), g.uniform(0, 6)))
    bpy.data.objects.remove(o)
craca = traz('craca', .014); encolhe(craca, 1024); d = craca.modifiers.new('menos', 'DECIMATE'); d.ratio = .09; dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(craca.evaluated_get(dg)); craca.modifiers.clear(); craca.data = m
for f in craca.data.polygons: f.use_smooth = True
fica.append(craca); bpy.data.objects.remove(concha); fica = [f for f in fica if f]
for i in bpy.data.images:
    if i.users and i.has_data: i.pack()
# folha de prova: todas as peças em fila, vistas de três quartos
sys.argv += ['--']; import palco
palco.ajusta(cena, 1600, 1000, 48); c = bpy.data.cameras.new('cam'); oc = bpy.data.objects.new('cam', c); cena.collection.objects.link(oc); cena.camera = oc; oc.location = (.055, -.16, .19); oc.rotation_euler = (Vector((.055, .018, 0)) - oc.location).to_track_quat('-Z', 'Y').to_euler(); c.lens = 62; c.clip_start = .005; bpy.context.view_layer.update(); palco.luz(cena, 50, 2.0)
for k, p in enumerate(fica): p.location = (.0, .016, .004) if k == 0 else (.034 + .018 * ((k - 1) % 5), .046 - .020 * ((k - 1) // 5), .003)
m = bpy.data.materials.new('mesa'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.12, .11, .10, 1); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -.004)); mesa = bpy.context.object; mesa.data.materials.append(m)
cena.render.filepath = saida + '/coisas.jpg'; bpy.ops.render.render(write_still=True)
for o in list(bpy.data.objects):
    if o not in fica: bpy.data.objects.remove(o)
for p in fica: p.location = (0, 0, 0)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=saida + '/chao_coisas_v1.blend', compress=True); print('GUARDADO', [p.name for p in fica])
