# mede, limpa e fotografa os bichos escaneados: blender -b -P esp_bichos.py -- <glb> <nome> <saida>
import bpy, sys, math, json
from mathutils import Vector
glb, nome, sai = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); sc = bpy.context.scene
def cx():
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in sc.objects:
        if o.type == 'MESH': e = o.evaluated_get(dg); P += [e.matrix_world @ Vector(c) for c in e.bound_box]
    return Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])
R = dict(nome=nome, malhas=[(o.name, len(o.data.polygons), [m.name for m in o.data.materials if m]) for o in sc.objects if o.type == 'MESH'], ossos=[(o.name, len(o.data.bones), [b.name for b in o.data.bones][:60]) for o in sc.objects if o.type == 'ARMATURE'], acoes=[(a.name, list(a.frame_range)) for a in bpy.data.actions], imagens=[(i.name, list(i.size)) for i in bpy.data.images])
sc.frame_set(1); a, b = cx(); R['caixa'] = [list(a), list(b)]; json.dump(R, open(f'{sai}/{nome}.json', 'w'), indent=1, ensure_ascii=False)
c, t = (a + b) / 2, max(b - a)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .45, .6, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
def luz(p, e, s, cor): l = bpy.data.lights.new('l', 'AREA'); l.energy = e * t * t; l.size = s * t; l.color = cor; o = bpy.data.objects.new('l', l); o.location = c + Vector(p) * t; o.rotation_euler = (c - o.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
luz((1.6, -1.6, 1.5), 90, 1, (1, .86, .68)); luz((-1.8, 1.2, .8), 60, 1.2, (.6, .78, 1))
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60; cam.data.clip_end = 1e5; cam.data.clip_start = t / 1000
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 640, 480; sc.render.image_settings.file_format = 'JPEG'; sc.view_settings.view_transform = 'AgX'
fim = max([x[1][1] for x in R['acoes']] or [1])
for k, (az, el, d, f) in enumerate([(-90, 12, 2.3, 0), (-40, 18, 2.3, .33), (90, 15, 2.3, .66), (-65, 8, 1.1, 0)]):
    sc.frame_set(int(1 + f * (fim - 1))); az, el = math.radians(az), math.radians(el); cam.location = c + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * d * t; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{sai}/{nome}_{k}.jpg'; bpy.ops.render.render(write_still=True)
