"""Primeira olhada no escaneamento: vistas retas com régua, pedaços soltos e miniatura das texturas"""
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escaneamento as E
S = os.environ['SAIDA'] + '/cru'; os.makedirs(S, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
o, cubo = E.carrega(1.0); me = o.data; print('CUBO', cubo, 'CAIXA', [tuple(round(v, 3) for v in c) for c in (o.bound_box[0], o.bound_box[6])])
n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); tri = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', tri); tri = tri.reshape(-1, 3)
r = E.ilhas(n, tri); u, c = np.unique(r, return_counts=True); k = np.argsort(-c); print('PEDAÇOS', len(u), 'maiores', c[k][:12]); P = []
for i in k[:400]:
    q = co[r == u[i]]; P.append([int(c[i])] + [round(float(v), 3) for v in (*q.min(0), *q.max(0))])
json.dump(P, open(S + '/../pedacos.json', 'w'))
for i, im in enumerate(E.imagens(o)):
    print('TEXTURA', i, im.name, tuple(im.size), im.file_format); a = im.copy(); a.scale(1400, 1400); a.file_format = 'JPEG'; a.filepath_raw = f'{S}/textura{i}.jpg'; a.save()
def mat(nome, cor):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); s = nt.nodes.new('ShaderNodeOutputMaterial')
    if cor: e = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = cor; nt.links.new(t.outputs[0], e.inputs[0])
    else: e = nt.nodes.new('ShaderNodeBsdfDiffuse'); e.inputs[0].default_value = (.6, .6, .6, 1)
    nt.links.new(e.outputs[0], s.inputs[0]); return m
cor = [mat(f'cor{i}', im) for i, im in enumerate(E.imagens(o))]; barro = [mat('barro', None)] * len(cor)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .7, .7, 1)
l = bpy.data.lights.new('s', 'SUN'); l.energy = 2; lo = bpy.data.objects.new('s', l); sc.collection.objects.link(lo)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 100
x = sc.render; x.engine = 'CYCLES'; x.resolution_x = x.resolution_y = 1500; sc.cycles.samples = 12; sc.view_settings.view_transform = 'Standard'; x.image_settings.file_format = 'JPEG'; x.image_settings.quality = 90
V = {'frente': ((0, -1, 0), (0, .25, -.6), 7), 'tras': ((0, 1, 0), (0, .25, -.6), 7), 'direita_menosX': ((-1, 0, 0), (0, .25, -.6), 7), 'esquerda_maisX': ((1, 0, 0), (0, .25, -.6), 7), 'cima': ((0, 0, 1), (0, .25, -.6), 7), 'baixo': ((0, 0, -1), (0, .25, -.6), 7), 'palma_E': ((1, 0, 0), (2, -1., -.3), 3.2), 'rosto': ((0, -1, 0), (0, 0, .7), 3.6)}
J = {}
for nome, (d, c_, lado) in V.items():
    d = Vector(d); cam.location = Vector(c_) + d * 12; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.data.ortho_scale = lado; lo.rotation_euler = (d + Vector((.5, .3, .8))).to_track_quat('Z', 'Y').to_euler(); bpy.context.view_layer.update(); R = cam.matrix_world.to_3x3()
    J[nome] = dict(centro=list(c_), lado=lado, direita=list(R.col[0]), cima=list(R.col[1]))
    for t, M in (('cor', cor), ('barro', barro)):
        for i, m in enumerate(M): me.materials[i] = m
        x.filepath = f'{S}/{nome}_{t}.jpg'; bpy.ops.render.render(write_still=True)
json.dump(J, open(S + '/vistas.json', 'w'))
