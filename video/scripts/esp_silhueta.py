"""Silhueta branca dos três bichos, tirada dos próprios modelos. blender -b -P esp_silhueta.py -- <pasta dos glb> <saida>"""
import bpy, math, os, sys
from mathutils import Vector
P, S = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(S, exist_ok=True)
for n in ('caranguejo', 'pinguim', 'polvo'):
    for g in (0, 35):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f'{P}/{n}.glb'); sc.frame_set(1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V = []
        for o in sc.objects:
            if o.type != 'MESH' or o.name.startswith('Icosphere'): o.hide_render = True; continue
            e = o.evaluated_get(dg); m = e.to_mesh(); st = max(1, len(m.vertices) // 20000); V += [e.matrix_world @ m.vertices[k].co for k in range(0, len(m.vertices), st)]; e.to_mesh_clear()
        mt = bpy.data.materials.new('b'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); em = nt.nodes.new('ShaderNodeEmission'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], ou.inputs[0]); bpy.context.view_layer.material_override = mt
        el = math.radians(dict(pinguim=4, polvo=18, caranguejo=24)[n]); a = math.radians(g); d = Vector((math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), math.sin(el))); q = (-d).to_track_quat('-Z', 'Y'); ce = sum(V, Vector()) / len(V); L = [q.inverted() @ (v - ce) for v in V]; x0, x1, y0, y1 = min(v.x for v in L), max(v.x for v in L), min(v.y for v in L), max(v.y for v in L)
        c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = max(x1 - x0, y1 - y0) * 1.04; c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = q; R = (Vector(max(V, key=lambda v: (v - ce).length)) - ce).length; c.location = ce + q @ Vector(((x0 + x1) / 2, (y0 + y1) / 2, R * 3)); c.data.clip_end = R * 10; c.data.clip_start = R * .01
        r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 16; r.resolution_x = r.resolution_y = 512; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = f'{S}/sil_{n}_{g}.png'; bpy.ops.render.render(write_still=True); print('SIL', n, g, flush=True)
