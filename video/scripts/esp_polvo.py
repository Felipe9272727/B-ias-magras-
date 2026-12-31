# prepara o polvo: blender -b -P esp_polvo.py -- <entrada.glb> <saida.glb> <fotos>
# tira as bolhas, apaga o nome pintado na cabeca, troca o roxo por marrom de polvo, acende os aneis, alivia a malha e guarda o movimento original
import bpy, sys, math, os, colorsys
import numpy as np
from mathutils import Vector
E, S, F = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(F, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 30; bpy.ops.import_scene.gltf(filepath=E)
arm = next(o for o in sc.objects if o.type == 'ARMATURE'); mal = [o for o in sc.objects if o.type == 'MESH' and o.name.startswith('Object_')]
guarda = set(mal) | {arm}; x = arm
while x.parent: x = x.parent; guarda.add(x)
for o in list(sc.objects):
    if o not in guarda: bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions):
    if 'Sphere' in a.name: bpy.data.actions.remove(a)
print('SOBROU', [(o.name, o.type, tuple(round(v, 3) for v in o.scale)) for o in sc.objects], 'ACOES', [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
# --- textura
M = mal[0].data.materials[0]; nt = M.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
def imagem(sk):
    n = sk.links[0].from_node if sk.links else None
    while n and n.type != 'TEX_IMAGE': l = next((i.links[0] for i in n.inputs if i.links), None); n = l.from_node if l else None
    return n
no = imagem(b.inputs['Base Color']); im = no.image; W, H = im.size; px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(H, W, 4); rgb = px[..., :3].copy()
def hsv(c):
    mx, mn = c.max(-1), c.min(-1); d = mx - mn + 1e-9; r, g, bb = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(mx == r, ((g - bb) / d) % 6, np.where(mx == g, (bb - r) / d + 2, (r - g) / d + 4)) / 6; return h, d / (mx + 1e-6), mx
def cresce(m, n):
    for _ in range(n): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m
def le(n): i = n.image; a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(i.size[1], i.size[0], 4)[..., :3]; return a if a.shape[:2] == (H, W) else a[(np.arange(H) * a.shape[0] // H)][:, (np.arange(W) * a.shape[1] // W)]
for sk in ('Base Color', 'Emission Color', 'Roughness', 'Metallic', 'Normal'): n_ = imagem(b.inputs[sk]); print('SOQUETE', sk, n_.image.name if n_ else None)
ne = imagem(b.inputs['Emission Color']); luz_ = le(ne) if ne else np.zeros_like(rgb); eh, es, ev = hsv(luz_); print('LUZ media', luz_.mean((0, 1)), 'max', luz_.max((0, 1)), 'ouro', int(((eh > .03) & (eh < .22) & (es > .2) & (ev > .15)).sum()), 'azul', int(((eh > .4) & (eh < .65) & (es > .2) & (ev > .15)).sum()))
for nome_, a_ in (('cor', rgb), ('luz', luz_)): ii = bpy.data.images.new(nome_, W, H); z = np.ones((H, W, 4), np.float32); z[..., :3] = a_; ii.pixels.foreach_set(z.ravel()); ii.file_format = 'PNG'; ii.filepath_raw = f'{F}/tex_{nome_}.png'; ii.save()
h, s, v = hsv(rgb); ouro = (h > .03) & (h < .2) & (s > .28) & (v > .2); print('OURO', int(ouro.sum()), 'ROXO', int(((h > .58) & (h < .85) & (s > .2)).sum()), 'CIANO', int(((h > .42) & (h < .57) & (s > .25) & (v > .35)).sum()))
ys, xs = np.nonzero(ouro); print('ONDE O OURO', [np.percentile(ys, q) for q in (1, 50, 99)] if len(ys) else None, [np.percentile(xs, q) for q in (1, 50, 99)] if len(xs) else None)
# so apaga o ouro que faz letra: o que fica cercado de roxo
roxo = (h > .58) & (h < .85) & (s > .2); viz = roxo.astype(np.float32)
for _ in range(14): viz = (viz + np.roll(viz, 1, 0) + np.roll(viz, -1, 0) + np.roll(viz, 1, 1) + np.roll(viz, -1, 1)) / 5
letra = (eh > .03) & (eh < .22) & (es > .2) & (ev > .12)
furo = cresce(letra, 7) if letra.sum() > 200 else cresce(ouro & (viz > .12), 5); print('LETRA', int(furo.sum())); c = rgb.copy(); c[furo] = 0; ok = (~furo).astype(np.float32)
soma, peso = c * ok[..., None], ok.copy()
for _ in range(140):
    s2 = sum(np.roll(soma, d, e) for d, e in ((1, 0), (-1, 0), (1, 1), (-1, 1))); p2 = sum(np.roll(peso, d, e) for d, e in ((1, 0), (-1, 0), (1, 1), (-1, 1)))
    cheio = furo & (p2 > 0) & (peso == 0); soma[cheio] = (s2[cheio] / p2[cheio][:, None]); peso[cheio] = 1
    if not (furo & (peso == 0)).any(): break
rgb = soma; h, s, v = hsv(rgb); anel = np.clip((ev - .08) / .25, 0, 1) * ((eh > .38) & (eh < .72) & (es > .15)) * ~furo; corpo = np.clip((s - .12) / .16, 0, 1) * ((h >= .575) & (h < .92))
rng = np.random.default_rng(4); gr = rng.random((H // 16, W // 16)); yy, xx = np.mgrid[0:H, 0:W] / 16.0; y0, x0 = yy.astype(int) % gr.shape[0], xx.astype(int) % gr.shape[1]; fy, fx = yy % 1, xx % 1; y1, x1 = (y0 + 1) % gr.shape[0], (x0 + 1) % gr.shape[1]; man = (gr[y0, x0] * (1 - fx) + gr[y0, x1] * fx) * (1 - fy) + (gr[y1, x0] * (1 - fx) + gr[y1, x1] * fx) * fy
claro, escuro = np.array([.80, .52, .27]), np.array([.36, .17, .08]); k = np.clip(man * .8 + .1, 0, 1)[..., None]; novo = (claro * (1 - k) + escuro * k) * (v / max(1e-3, float(np.median(v[corpo > .5]))))[..., None]
rgb = rgb * (1 - corpo[..., None]) + np.clip(novo, 0, 1) * corpo[..., None]; rgb = rgb * (1 - anel[..., None]) + np.array([.05, .42, .95]) * anel[..., None]
def nova(nome, c): i = bpy.data.images.new(nome, W, H); a = np.ones((H, W, 4), np.float32); a[..., :3] = c; i.pixels.foreach_set(a.ravel()); i.file_format = 'PNG'; i.pack(); return i
no.image = nova('polvo_cor', rgb); em = nt.nodes.new('ShaderNodeTexImage'); em.image = nova('polvo_anel', np.array([.02, .35, 1.]) * anel[..., None])
for l in list(b.inputs['Emission Color'].links): nt.links.remove(l)
nt.links.new(em.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .6
for l in list(b.inputs['Metallic'].links): nt.links.remove(l)
b.inputs['Metallic'].default_value = 0
for l in list(b.inputs['Roughness'].links): nt.links.remove(l)
b.inputs['Roughness'].default_value = .3
# --- malha: de 690 mil para ~90 mil faces, com os pesos
for o in mal:
    n0 = len(o.data.polygons); bpy.context.view_layer.objects.active = o; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .4; o.modifiers.move(len(o.modifiers) - 1, 0)
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); a0 = len(bm.verts); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=max(o.dimensions) * 2e-5); print('SOLDA', a0, '->', len(bm.verts), 'bordas', sum(e.is_boundary for e in bm.edges)); bm.to_mesh(o.data); bm.free(); o.data.update(); bpy.ops.object.modifier_apply(modifier='d'); print('MALHA', o.name, n0, '->', len(o.data.polygons), 'sem peso', sum(1 for q in o.data.vertices if not q.groups))
# --- tamanho 1 e pe no chao, na altura mais baixa do movimento
def cx(passo=20):
    lo, hi = Vector([1e9] * 3), Vector([-1e9] * 3)
    for q in range(0, 81, passo):
        sc.frame_set(q); dg = bpy.context.evaluated_depsgraph_get()
        for o in mal:
            e = o.evaluated_get(dg); me = e.to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3) @ np.array(e.matrix_world.to_3x3()).T + np.array(e.matrix_world.translation); e.to_mesh_clear(); lo = Vector([min(lo[i], float(a[:, i].min())) for i in range(3)]); hi = Vector([max(hi[i], float(a[:, i].max())) for i in range(3)])
    return lo, hi
lo, hi = cx(); print('CAIXA', lo, hi); eixo = bpy.data.objects.new('polvo', None); sc.collection.objects.link(eixo); topo = [o for o in sc.objects if o.parent is None and o is not eixo]
for o in topo: o.parent = eixo
k = 1 / max(hi.x - lo.x, hi.y - lo.y); eixo.scale = [k] * 3; eixo.location = (-(lo.x + hi.x) / 2 * k, -(lo.y + hi.y) / 2 * k, -lo.z * k); bpy.context.view_layer.update(); print('CAIXA FINAL', *cx())
bpy.ops.export_scene.gltf(filepath=S, export_format='GLB', export_animations=True, export_image_format='AUTO'); print('GLB', os.path.getsize(S))
# --- fotos
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .45, .6, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
bpy.ops.mesh.primitive_plane_add(size=20); sol = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sol.data.energy = 3.5; sol.data.color = (1, .85, .68); sol.rotation_euler = (.8, .1, .7); sc.collection.objects.link(sol)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60; r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 24; r.resolution_x, r.resolution_y = 720, 540; r.image_settings.file_format = 'JPEG'; sc.view_settings.view_transform = 'AgX'
c = Vector((0, 0, .42))
for i, (az, el, d, q) in enumerate([(-90, 14, 2.3, 0), (-45, 14, 2.3, 20), (0, 10, 2.9, 40), (90, 14, 2.3, 60), (180, 14, 2.3, 0), (-20, 32, 1.5, 0), (30, 12, 1.6, 10), (0, 60, 2.0, 0)]):
    sc.frame_set(q); az, el = math.radians(az), math.radians(el); cam.location = c + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * d; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); r.filepath = f'{F}/polvo_{i}.jpg'; bpy.ops.render.render(write_still=True)
