"""Olha o sulco do meio do dorso de cima, em barro, com régua: onde estão os dentes que o pelo deixou na malha do escaneamento"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pele, bruto as B
S = os.environ['SAIDA']; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P = B.carrega(); o = P['krav']; pele.tira_pelo(P); s = pele.Corpo(P); cima = B.gira((0, .45, .89)); d = np.array(cima) / np.linalg.norm(cima)
nl = s.alisa(s.nor, .0055); nl /= np.linalg.norm(nl, axis=1, keepdims=True); h = s.p - s.alisa(s.p, .0021); a = np.linalg.norm(h, axis=1); reg = B.regiao(s); corpo = np.bincount(s.volta, reg['corpo'], s.n) / np.maximum(1, np.bincount(s.volta, minlength=s.n)) if len(reg['corpo']) != s.n else reg['corpo']
m = (a > .00035) & (nl @ d > .35) & (corpo > .5) & (np.abs(s.p[:, 0]) < .012); print('dentes perto do meio', int(m.sum()))
e = np.sort(s.t[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); u, c = np.unique(e, axis=0, return_counts=True); bo = np.unique(u[c == 1]); mb = np.zeros(s.n, bool); mb[bo] = 1; mb &= (nl @ d > .35) & (corpo > .5); print('pontos em beira aberta no dorso', int(mb.sum()))
for nome, q in (('dente', m), ('beira', mb)):
    p = s.p[q] * 1000
    if len(p): print(nome, 'x', np.percentile(p[:, 0], (0, 5, 50, 95, 100)).round(1), 'y', np.percentile(p[:, 1], (0, 5, 50, 95, 100)).round(1), 'z', np.percentile(p[:, 2], (0, 5, 50, 95, 100)).round(1))
for y in range(-26, 12, 2):
    q = m & (np.abs(s.p[:, 1] * 1000 - y) < 1)
    if q.sum() > 5: p = s.p[q] * 1000; print('y', y, 'n', int(q.sum()), 'x', p[:, 0].min().round(1), 'a', p[:, 0].max().round(1), 'z', p[:, 2].min().round(1), 'a', p[:, 2].max().round(1))
r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = 24; c.use_denoising = True; r.resolution_x = r.resolution_y = 900; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .5, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
l = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); l.data.energy = 3; l.data.angle = .02; l.rotation_euler = Vector((.9, -.3, .7)).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(l); bm = bpy.data.materials.new('barro'); bm.use_nodes = True; bm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.4, .36, .32, 1); M0 = list(o.data.materials)
ver = bpy.data.materials.new('regua'); ver.diffuse_color = (1, 0, 0, 1); ver.use_nodes = True; ver.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (1, .02, .02, 1)
topo = {}
for x in range(-10, 11, 5):
    for y in range(-26, 11, 4):
        q = (np.abs(s.p[:, 0] * 1000 - x) < .8) & (np.abs(s.p[:, 1] * 1000 - y) < .8) & (corpo > .5)
        if q.any(): bpy.ops.mesh.primitive_uv_sphere_add(radius=.00018 * (2 if x == 0 or y == -10 else 1), location=(x / 1000, y / 1000, s.p[q][:, 2].max() + .0004)); bpy.context.object.data.materials.append(ver)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_start = .001; sc.view_settings.view_transform = 'Standard'
for nome, alvo, de, larg in (('cima', (0, -.008, .012), (0, -.15, 1), 46), ('perto', (0, -.014, .010), (0, -.25, 1), 22), ('lado', (0, -.012, .012), (1, -.3, .5), 30), ('frente', (0, -.018, .008), (0, -1, .5), 26)):
    for k in range(2):
        for i in range(len(M0)): o.data.materials[i] = bm if k == 0 else M0[i]
        cam.data.ortho_scale = larg / 1000; dd = Vector(de).normalized(); cam.location = Vector(alvo) + dd * .2; cam.rotation_euler = dd.to_track_quat('Z', 'Y').to_euler(); r.filepath = f'{S}/{nome}{k}.png'; bpy.ops.render.render(write_still=True)
