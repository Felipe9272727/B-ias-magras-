"""Pedra de lava em quatro formas (quina quebrada por cortes tortos), capim seco, alga de ressaca e galho, a partir das peças livres já
preparadas pelo bloco PRAIA. Cada peça sai com a maior medida igual a 1 (pedra) ou no tamanho natural (o resto), base em z = 0."""
import bpy, math, os, sys
import numpy as np

fonte, saida = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); cena = bpy.context.scene.collection
with bpy.data.libraries.load(fonte) as (de, para):
    print('TEM', sorted(de.objects)); QUER = ('lava', 'grass_medium_02', 'kelp', 'dry_branches_medium_01'); para.objects = [n for n in de.objects if n == 'lava' or n.startswith(QUER[1:])]
OB = {o.name: o for o in para.objects if o}; [cena.objects.link(o) for o in OB.values()]; bpy.context.view_layer.update()


def verts(o): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)


def poe(o, V): o.data.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); o.data.update()


def reduz(o, n):
    t = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if t <= n: return
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / t; d = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(d)); o.modifiers.clear(); o.data = me


def onda(V, semente, de, ate, n=14):
    g = np.random.default_rng(semente); K = g.normal(size=(n, 3)); K *= g.uniform(de, ate, (n, 1)) / np.linalg.norm(K, axis=1, keepdims=True); return (np.sin(V @ K.T + g.uniform(0, 6.283, n)) / math.sqrt(n / 2)).sum(1)


def quebra(V, semente, cortes):
    """tira lascas: quem passa do plano torto volta para ele; a face nova fica áspera"""
    g = np.random.default_rng(semente)
    for k in range(cortes):
        n = g.normal(size=3); n /= np.linalg.norm(n); s = V @ n; h = np.quantile(s, g.uniform(.76, .90)) + .020 * onda(V, semente * 10 + k, 5, 11) + .008 * onda(V, semente * 10 + k + 5, 20, 44); fora = s > h; V = V - np.where(fora, s - h, 0)[:, None] * n
    return V


L = OB['lava']; V0 = verts(L); V0 = (V0 - (V0.max(0) + V0.min(0)) / 2) / np.ptp(V0, 0).max(); print('LAVA', len(V0), 'pontos', [(m.name, [(n.image.name, tuple(n.image.size)) for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]) for m in L.data.materials], flush=True)
for im in {n.image for m in L.data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image}:
    if max(im.size) > 2048: im.scale(2048, 2048); im.pack()
guarda = []
for k, (semente, cortes, estica) in enumerate(((1, 2, (1, .92, .80)), (2, 3, (1, .80, .72)), (5, 4, (.90, 1, .66)), (9, 3, (1, .86, .58)))):
    o = L.copy(); o.data = L.data.copy(); cena.objects.link(o); g = np.random.default_rng(semente + 50); Q, _ = np.linalg.qr(g.normal(size=(3, 3))); Q *= np.sign(np.linalg.det(Q)); V = quebra(V0 @ Q.T, semente, cortes) * estica; V = V * (1 + .05 * onda(V, semente + 90, 2, 5)[:, None]); E = np.ptp(V, 0).max(); V = V / E; V[:, :2] -= (V[:, :2].max(0) + V[:, :2].min(0)) / 2; V[:, 2] -= V[:, 2].min(); poe(o, V); o.name = o.data.name = f'lava_{k}'; o.matrix_world = o.matrix_world.Identity(4); reduz(o, 42000); guarda.append(o)
    p = o.copy(); p.data = o.data.copy(); cena.objects.link(p); p.name = p.data.name = f'lavinha_{k}'; reduz(p, 2200); guarda.append(p)
for n, o in OB.items():
    if n == 'lava': continue
    V = verts(o) @ np.array(o.matrix_world.to_3x3()).T; V[:, :2] -= (V[:, :2].max(0) + V[:, :2].min(0)) / 2; V[:, 2] -= V[:, 2].min(); poe(o, V); o.parent = None; o.matrix_world = o.matrix_world.Identity(4); reduz(o, 60000 if 'kelp' in n else 20000); guarda.append(o)
for o in guarda: print('PECA', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangulos', np.round(np.ptp(verts(o), 0), 3), [m.name for m in o.data.materials if m], flush=True)
bpy.data.libraries.write(f'{saida}/chao_pedras_v1.blend', set(guarda), fake_user=True, compress=True); print('GUARDOU', round(os.path.getsize(f'{saida}/chao_pedras_v1.blend') / 1e6, 1), 'MB')
# vitrine: cada peça na mesma luz
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cena.objects.link(cam); s = bpy.context.scene; s.camera = cam; s.render.engine = 'CYCLES'; s.cycles.samples = 16; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 420, 320; w = s.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .62, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
l = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); l.data.energy = 3.5; l.rotation_euler = (math.radians(62), 0, math.radians(-60)); cena.objects.link(l); [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.type == 'MESH']; s.render.image_settings.file_format = 'JPEG'
from mathutils import Vector
for o in guarda:
    o.hide_render = False; V = verts(o); c = Vector((V.max(0) + V.min(0)) / 2); t = float(np.linalg.norm(np.ptp(V, 0))); cam.location = c + Vector((.35, -1.5, .75)).normalized() * t * 1.7; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = t / 50; cam.data.clip_end = t * 50; s.render.filepath = f'{saida}/v_{o.name}.jpg'; bpy.ops.render.render(write_still=True); o.hide_render = True
