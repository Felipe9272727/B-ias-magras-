"""Os nossos grãos na mesma escala e com a mesma luz de flash da foto real de lupa (05_graos_2mm: 11 mm de largura)."""
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import palco, areia, graos
from nos import Nos, material, fecha, malha, objeto

bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene; palco.ajusta(cena, 1280, 1076, 96)
n = 15; g = np.random.default_rng(3); P = np.array([((i + .5 * (j % 2)) * .00092, j * .00084) for j in range(-7, 8) for i in range(-8, 9)]); P += g.normal(0, .00013, P.shape); N = len(P)
parte = np.array([graos.MINERAIS[m][0] for m in graos.NOMES]); q = g.choice(len(parte), N, p=parte / parte.sum()); d = np.clip(.00118 * np.exp(.24 * g.normal(size=N)), .0006, .0021)
planta = dict(pos=np.stack([P[:, 0], P[:, 1], d * .36], 1), rot=g.uniform(0, 6.283, (N, 3)), esc=d[:, None] * g.uniform(.9, 1.1, (N, 3)), qual=q * graos.FORMAS + g.integers(0, graos.FORMAS, N), tom=g.random(N), umido=np.zeros(N))
areia.planta('graos', planta, areia.arvore_instancias(areia.colecao_graos(5)))
m, k = material('preto'); fecha(k, k('ShaderNodeBsdfDiffuse', (.004, .004, .005))); objeto('fundo', malha('fundo', [(-.02, -.02, 0), (.02, -.02, 0), (.02, .02, 0), (-.02, .02, 0)], [(0, 1, 2, 3)], [m]))
c = bpy.data.cameras.new('cam'); o = objeto('cam', c); cena.camera = o; o.location = (0, 0, .09); c.lens = 36 * .09 / .0112; c.clip_start = .002
w = cena.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .05, .055, 1)
for x, y, z, e in ((-.05, .05, .06, .022), (.06, .03, .05, .010)):
    l = bpy.data.lights.new('flash', 'AREA'); l.size = .012; l.energy = e; f = objeto('flash', l); f.location = (x, y, z); f.rotation_euler = (-f.location).to_track_quat('-Z', 'Y').to_euler()
cena.view_settings.view_transform = 'AgX'; cena.view_settings.look = 'AgX - Medium High Contrast'; cena.view_settings.exposure = float(os.environ.get('EXPO', 0))
cena.render.filepath = os.environ['SAIDA'] + '/graos.jpg'; bpy.ops.render.render(write_still=True)
