# prova_luz.py: mede no RENDER se a luz sai como a conta manda. Um cartão cinza de 18% deitado no chão, metade ao sol, metade na sombra de um disco lá no alto.
# Esperado: ao sol 0,180 de brilho; sombra exatamente `pontos` abaixo; e o mesmo resultado para qualquer lado de sol.
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import bpy
import numpy as np
from mathutils import Vector
import luz
SA = os.environ.get('SAIDA', '.'); res = []
for hdri, az, pts in (('autumn_field_puresky', 200, 2.5), ('autumn_field_puresky', 35, 2.5), ('autumn_field_puresky', 290, 3.0), ('syferfontein_18d_clear_puresky', 200, 2.5), ('kloofendal_43d_clear_puresky', 120, 2.0)):
    bpy.ops.wm.read_factory_settings(use_empty=True); c = bpy.context.scene; c.render.engine = 'CYCLES'; L = luz.ceu(c, hdri, az, pts); luz.tom(c)
    bpy.ops.mesh.primitive_plane_add(size=400); o = bpy.context.object; m = bpy.data.materials.new('cartao'); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); b = n.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (.18, .18, .18, 1); s = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(b.outputs[0], s.inputs[0]); o.data.materials.append(m)
    d = Vector(L['direcao']); bpy.ops.mesh.primitive_circle_add(vertices=64, radius=.30, fill_type='NGON', location=Vector((.5, 0, 0)) + d * 12); q = bpy.context.object; q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = d.to_track_quat('Z', 'Y')
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); c.collection.objects.link(cam); c.camera = cam; cam.location = (0, 0, 3); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2
    r = c.render; r.resolution_x, r.resolution_y = 200, 100; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; c.cycles.samples = 256; c.cycles.use_denoising = False; c.cycles.use_adaptive_sampling = False; r.filepath = SA + '/_cartao.exr'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(SA + '/_cartao.exr'); a = np.empty(200 * 100 * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(100, 200, 4)[..., :3] * 2 ** L['exposicao']; bpy.data.images.remove(im)
    ao_sol, na_sombra = a[30:70, 35:65].mean((0, 1)), a[44:56, 144:156].mean((0, 1)); ls, lo = float(ao_sol @ luz.LUMA), float(na_sombra @ luz.LUMA); res.append(dict(ceu=hdri, azimute=az, altura=L['altura'], pontos_pedidos=pts, pontos_da_foto=L['pontos_da_foto'], cartao=round(ls, 4), pontos_medidos=round(math.log2(ls / lo), 3), cor_ao_sol=(ao_sol / ls).round(3).tolist(), cor_na_sombra=(na_sombra / lo).round(3).tolist(), exposicao=L['exposicao']))
    print('CARTAO', json.dumps(res[-1]), flush=True)
os.remove(SA + '/_cartao.exr'); json.dump(res, open(SA + '/cartao.json', 'w'), indent=1); ok = all(abs(x['cartao'] - .18) < .006 and abs(x['pontos_medidos'] - x['pontos_pedidos']) < .12 for x in res); print('CARTAO', 'PASSOU' if ok else 'REPROVOU', flush=True); sys.exit(0 if ok else 3)
