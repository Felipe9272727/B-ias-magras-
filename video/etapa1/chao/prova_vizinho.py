"""O areal não pode mexer no que é de outro bloco: monta o chão com um cubo escuro, uma luz e um mundo já na cena e compara tudo antes e depois. Sai com erro se algo mudou"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, areia, palco, coisas
from nos import material, fecha, malha, objeto


def valor(s): v = getattr(s, 'default_value', None); return tuple(round(float(x), 6) for x in v) if hasattr(v, '__len__') and not isinstance(v, str) else repr(v)


def arvore(a): return None if a is None else ([(n.name, n.bl_idname, [(s.identifier, valor(s)) for s in n.inputs], [(s.identifier, valor(s)) for s in n.outputs]) for n in a.nodes], [(l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier) for l in a.links])


def retrato():
    r = {}
    for m in DONO['materials']: r['material ' + m.name_full] = (arvore(m.node_tree), sorted(m.keys()))
    for o in DONO['objects']: r['objeto ' + o.name_full] = ([tuple(l) for l in o.matrix_world], o.hide_render, [c.name for c in o.users_collection], [s.material.name_full if s.material else None for s in o.material_slots])
    for l in DONO['lights']: r['luz ' + l.name_full] = (l.energy, tuple(l.color), l.type)
    for w in DONO['worlds']: r['mundo ' + w.name_full] = arvore(w.node_tree) if w.node_tree else None
    for i in DONO['images']: r['imagem ' + i.name_full] = (i.colorspace_settings.name, tuple(i.size))
    r['cena'] = (bpy.context.scene.world.name_full, bpy.context.scene.camera.name_full, bpy.context.scene.view_settings.view_transform, bpy.context.scene.render.engine); return r


bpy.ops.wm.read_homefile(use_empty=False, use_factory_startup=True); cena = bpy.context.scene; chao.usa('A'); cubo = bpy.data.objects['Cube']; cubo.scale = (.02,) * 3
m = bpy.data.materials.new('Material'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.02, .015, .01, 1); p.inputs['Roughness'].default_value = .31; im = bpy.data.images.new('pele', 8, 8); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; cubo.data.materials.clear(); cubo.data.materials.append(m)
m2 = bpy.data.materials.new('com_foto'); m2.use_nodes = True; t = m2.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m2.node_tree.links.new(t.outputs[0], m2.node_tree.nodes['Principled BSDF'].inputs['Base Color']); q = cubo.copy(); q.data = cubo.data.copy(); q.data.materials.clear(); q.data.materials.append(m2); cena.collection.objects.link(q); palco.camera(cena, 'aberta'); bpy.context.view_layer.update()
# outro bloco já carregou o mesmo arquivo de alga, e numa das peças o material dele nem tem Principled
if not os.path.exists(arq := f"{os.environ.get('PH', '.')}/chao_pedras_v1.blend"): coisas.urllib.request.urlretrieve(coisas.PEDRAS_E_TUFOS, arq)
with bpy.data.libraries.load(arq) as (de, para): para.objects = [n for n in de.objects if n.startswith(('kelp', 'dry', 'grass'))]
for o in para.objects: cena.collection.objects.link(o); print('ALGA DO OUTRO', o.name, [(m.name_full, sorted({n.type for n in m.node_tree.nodes})) for m in o.data.materials if m and m.node_tree], flush=True)
seca = bpy.data.materials.new('dry_do_outro'); seca.use_nodes = True; seca.node_tree.nodes.clear(); seca.node_tree.nodes.new('ShaderNodeEmission'); next(o for o in para.objects if o.name.startswith('dry')).data.materials[0] = seca; bpy.context.view_layer.update()
DONO = {k: list(getattr(bpy.data, k)) for k in ('materials', 'objects', 'lights', 'worlds', 'images')}; antes = retrato(); print('VIZINHO antes', len(antes), flush=True); areia.monta(cena, 'aberta'); bpy.context.view_layer.update(); depois = retrato()
mudou = [k for k in antes if antes[k] != depois[k]]; print('VIZINHO conferidos', len(antes), sorted(antes)); print('VIZINHO MUDOU', mudou)
b = bpy.data.materials['basalto_lava']; print('LAVA passou pelo desgaste:', bool(b.get('chao')), '; gastos:', sorted(x.name for x in bpy.data.materials if x.get('chao'))); sys.exit(1 if mudou or b.get('chao') else 0)
