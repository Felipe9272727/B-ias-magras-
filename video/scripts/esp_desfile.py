"""desfile de modelos: seis lados e um três quartos de cada candidato, mesma luz. blender -b -P esp_desfile.py -- <arquivo.glb|.blend> <saida> <nome>"""
import bpy, sys, math, os
import numpy as np
from mathutils import Vector
ARQ, S, NOME = sys.argv[sys.argv.index('--') + 1:][:3]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
if ARQ.endswith('.blend'):
    with bpy.data.libraries.load(ARQ) as (a, b): b.objects = a.objects
    [sc.collection.objects.link(o) for o in bpy.data.objects if o.name not in sc.collection.objects]
else: bpy.ops.import_scene.gltf(filepath=ARQ)
bpy.context.view_layer.update(); M = [o for o in bpy.data.objects if o.type == 'MESH']
for o in M: print('MALHA', o.name, len(o.data.vertices), 'v', len(o.data.polygons), 'f', [round(v, 3) for v in o.dimensions], 'pai', o.parent and o.parent.name, 'mat', [m and m.name for m in o.data.materials], 'mod', [d.type for d in o.modifiers], 'esconde', o.hide_render)
for i in bpy.data.images: print('IMAGEM', i.name, tuple(i.size), i.colorspace_settings.name)
for a in bpy.data.armatures: print('OSSOS', len(a.bones), [b.name for b in a.bones])
print('ACOES', [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
big = max(M, key=lambda o: len(o.data.vertices)); base = {m for m in big.data.materials}; fica = [o for o in M if len(o.data.vertices) > 100 and not o.hide_render and not any(m and m.name.startswith(('Material.001', 'AOFLoor')) for m in o.data.materials)]
for o in M: o.hide_render = o not in fica
B = np.array([o.matrix_world @ Vector(c) for o in fica for c in o.bound_box]); lo, hi = B.min(0), B.max(0); c = Vector((lo + hi) / 2); R = float((hi - lo).max()); print('CAIXA', lo.round(3), hi.round(3), 'usa', [o.name for o in fica])
for m in {m for o in fica for m in o.data.materials if m and m.use_nodes}:   # material sem luz vira material de verdade
    nt = m.node_tree; p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None); t = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None); print('MATERIAL', m.name, [n.type for n in nt.nodes][:12])
    if not p and t: p = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(t.outputs['Color'], p.inputs['Base Color']); nt.links.new(p.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    if p and not p.inputs['Roughness'].links: p.inputs['Roughness'].default_value = .5
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .46, .52, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
for d, e, k in (((-.5, -.7, .8), 3.2, (1, .95, .88)), ((.7, .6, .3), 1.2, (.8, .9, 1))): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = k; l.angle = .05; o = bpy.data.objects.new('s', l); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 85; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 720, 540; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88; cam.data.clip_start = R * .01; cam.data.clip_end = R * 50
V = [('1_menosY', (0, -1, .05), 1), ('2_maisY', (0, 1, .05), 1), ('3_menosX', (-1, 0, .05), 1), ('4_maisX', (1, 0, .05), 1), ('5_cima', (0, -.02, 1), 1), ('6_baixo', (0, -.02, -1), 1), ('7_quarto', (-.6, -1, .45), .8), ('8_rosto', (0, -1, .12), .40)] + [('9_rosto_quarto', (-.55, -1, .30), .40)]
for n, d, z in V: d = Vector(d).normalized(); cam.location = c + d * R * 2.75 * z; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); r.filepath = f'{S}/{NOME}_{n}.jpg'; bpy.ops.render.render(write_still=True)
