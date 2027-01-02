"""Prova da V0: a faixa de teste do andar e o relevo da cena A em cinza, com bloco de 8 cm para escala."""
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao
from mathutils import Vector

SAIDA = os.environ['SAIDA']
VISTAS = {'lado': ((0, -.95, .30), (0, 0, .005), 50), 'alto': ((0, -.02, 1.05), (0, 0, 0), 50), 'rente': ((.05, -.42, .045), (-.03, 0, .01), 40)}


def cinza(nome, v):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (v, v, v, 1); b.inputs['Roughness'].default_value = .9
    return m


for nome, lado, passo in (('teste', .36, .001), ('A', .45, .0012)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = bpy.context.scene; chao.usa(nome)
    g = np.arange(-lado, lado, passo); X, Y = np.meshgrid(g, g); n = len(g)
    V = np.stack([X, Y, chao.altura(X, Y)], -1).reshape(-1, 3)
    i = np.arange(n * n).reshape(n, n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('chao'); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(cinza('areia', .35))
    c.collection.objects.link(bpy.data.objects.new('chao', me))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(.16, .09, float(chao.altura(.16, .09)) + .02), scale=(.08, .055, .04)); bpy.context.object.data.materials.append(cinza('bloco', .18))
    s = bpy.data.lights.new('sol', 'SUN'); s.energy = 4; s.angle = .0093; o = bpy.data.objects.new('sol', s); c.collection.objects.link(o)
    o.rotation_euler = Vector((-math.cos(math.radians(25)) * .85, -math.cos(math.radians(25)) * .5, math.sin(math.radians(25)))).to_track_quat('Z', 'Y').to_euler()
    c.world = bpy.data.worlds.new('w'); c.world.use_nodes = True; c.world.node_tree.nodes['Background'].inputs['Color'].default_value = (.5, .6, .8, 1); c.world.node_tree.nodes['Background'].inputs['Strength'].default_value = .5
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); c.collection.objects.link(cam); c.camera = cam; cam.data.clip_start = .005
    r = c.render; r.engine = 'CYCLES'; c.cycles.samples = 24; c.cycles.use_denoising = True; r.resolution_x, r.resolution_y = 1280, 720; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88; c.view_settings.view_transform = 'AgX'
    for v, (de, para, mm) in VISTAS.items():
        cam.location = de; cam.rotation_euler = (Vector(para) - Vector(de)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = mm
        r.filepath = f'{SAIDA}/{nome}_{v}.jpg'; bpy.ops.render.render(write_still=True); print('FEZ', r.filepath, flush=True)
