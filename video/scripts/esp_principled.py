# troca material "sem luz" do escaneamento por Principled com a mesma textura: blender -b -P esp_principled.py -- entra.glb sai.glb
import bpy, sys
a, b = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a)
for m in bpy.data.materials:
    if not m.use_nodes or any(n.type == 'BSDF_PRINCIPLED' for n in m.node_tree.nodes): continue
    im = next((n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image), None); assert im, m.name
    nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); p = nt.nodes.new('ShaderNodeBsdfPrincipled'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im
    p.inputs['Roughness'].default_value = .72; p.inputs['Metallic'].default_value = 0; nt.links.new(t.outputs['Color'], p.inputs['Base Color']); nt.links.new(p.outputs['BSDF'], o.inputs['Surface']); print('trocado', m.name, im.name)
bpy.ops.export_scene.gltf(filepath=b, export_format='GLB')
