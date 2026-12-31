"""Relevo do mapa das 35 regiões, visto de cima. blender -b -P esp_mapa.py -- <saida>
Sai: relevo_<k>.png (um por terreno diferente) e regioes.png (número da região em cada ponto, para pintar por cima)."""
import bpy, json, math, os, sys
import numpy as np
S = sys.argv[sys.argv.index('--') + 1]; os.makedirs(S, exist_ok=True)
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../especies3d/mapa_dados.json')))
W, H = 1260, 900; NX, NY = 1050, 750; rnd = np.random.default_rng(7)
def ruido(nx, ny, cel, sem):
    g = np.random.default_rng(sem).random((int(ny / cel) + 4, int(nx / cel) + 4)); y, x = np.mgrid[0:ny, 0:nx] / cel; i, j = y.astype(int), x.astype(int); a, b = y - i, x - j; a, b = a * a * a * (a * (a * 6 - 15) + 10), b * b * b * (b * (b * 6 - 15) + 10)
    return (g[i, j] * (1 - a) * (1 - b) + g[i + 1, j] * a * (1 - b) + g[i, j + 1] * (1 - a) * b + g[i + 1, j + 1] * a * b) * 2 - 1
def fbm(nx, ny, cel, sem, n=5): return sum(ruido(nx, ny, max(cel / 2 ** k, 1.5), sem + k) / 2 ** k for k in range(n)) / 1.9
def borra(a, r):
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.concatenate([np.repeat(np.take(a, [0], ax), r + 1, ax), a, np.repeat(np.take(a, [-1], ax), r, ax)], ax), ax); n = a.shape[ax]; a = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(0, n), ax)) / (2 * r + 1)
    return a
def celulas(nx, ny):
    k = nx / 1050; y, x = np.mgrid[0:ny, 0:nx]; u = x / nx * 7 + amostra(DU, nx, ny); v = y / ny * 5 + amostra(DV, nx, ny); return np.clip(v.astype(int), 0, 4), np.clip(u.astype(int), 0, 6)
def amostra(a, nx, ny): return a[(np.arange(ny) * NY // ny)][:, (np.arange(nx) * NX // nx)]
DU, DV = fbm(NX, NY, 95, 11) * .30, fbm(NX, NY, 95, 31) * .30
i, j = celulas(W, H)
import struct, zlib
def png(p, a):
    h, w = a.shape[:2]; c = 0 if a.ndim == 2 else 2; raw = b''.join(b'\0' + a[y].tobytes() for y in range(h)); f = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b)); open(p, 'wb').write(b'\x89PNG\r\n\x1a\n' + f(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, c, 0, 0, 0)) + f(b'IDAT', zlib.compress(raw)) + f(b'IEND', b''))
png(f'{S}/regioes.png', ((i * 7 + j) * 7).astype(np.uint8))
CI, CJ = celulas(NX, NY)
g = fbm(NX, NY, 150, 51); m = fbm(NX, NY, 60, 71); fino = fbm(NX, NY, 14, 91, 3); copa = ruido(NX, NY, 7, 101); crista = 1 - np.abs(fbm(NX, NY, 85, 121, 6)) * 2.1; yy, xx = np.mgrid[0:NY, 0:NX]
duna = np.sin((xx * .55 + yy + g * 90) / 7.5) * .5 + .5; racha = np.abs(ruido(NX, NY, 34, 141))
ALT = dict(M=-.055 + .004 * m, P=.022 + .012 * m, F=.075 + .035 * m + .022 * copa, C=.060 + .030 * m + .002 * fino, D=.065 + .035 * m + .012 * duna, G=.100 + .030 * m - .02 * (racha < .05), T=.20 + .30 * np.clip(crista, 0, 1) ** 1.6 + .02 * fino)
C3 = lambda *c: np.array(c, float)
def mist(a, b, t): t = np.clip(t, 0, 1)[..., None]; return a * (1 - t) + b * t
COR = dict(M=mist(C3(.012, .060, .105), C3(.020, .110, .150), m * .5 + .4), P=mist(C3(.50, .40, .25), C3(.62, .53, .37), fino + .5), F=mist(C3(.018, .055, .020), C3(.055, .115, .035), copa * .6 + .4), C=mist(C3(.13, .17, .045), C3(.27, .25, .08), m + .4), D=mist(C3(.42, .22, .10), C3(.62, .38, .19), duna * .6 + m * .4), G=mist(C3(.80, .87, .93), C3(.42, .62, .76), (racha < .045) * 1.), T=mist(C3(.10, .095, .09), C3(.23, .21, .19), fino + .5))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
faces = np.arange(NX * NY).reshape(NY, NX); faces = np.stack([faces[:-1, :-1], faces[1:, :-1], faces[1:, 1:], faces[:-1, 1:]], -1).reshape(-1, 4)
me = bpy.data.meshes.new('t'); me.vertices.add(NX * NY); me.loops.add(faces.size); me.polygons.add(len(faces)); me.loops.foreach_set('vertex_index', faces.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, faces.size, 4)); ob = bpy.data.objects.new('t', me); sc.collection.objects.link(ob)
cor = me.color_attributes.new('cor', 'FLOAT_COLOR', 'POINT')
mt = bpy.data.materials.new('m'); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'cor'; nt.links.new(at.outputs['Color'], bs.inputs['Base Color']); nt.links.new(at.outputs['Alpha'], bs.inputs['Roughness']); me.materials.append(mt)
sol = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sol.data.energy = 3.6; sol.data.angle = .02; sol.data.color = (1, .93, .82); sol.rotation_euler = (math.radians(52), 0, math.radians(-128)); sc.collection.objects.link(sol)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .62, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 7; cam.location = (3.5, -2.5, 10); sc.collection.objects.link(cam); sc.camera = cam
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = W, H; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'PNG'
feitos = {}; indice = []
for s in D:
    k = '|'.join(s['chao'])
    if k not in feitos:
        n = feitos[k] = len(feitos); B = np.array([list(l) for l in s['chao']])[CI, CJ]; P = {b: borra((B == b) * 1., 9) for b in 'MPFCDGT'}; F = {b: borra((B == b) * 1., 4) for b in 'MPFCDGT'}
        alt = sum(P[b] * ALT[b] for b in P); c = sum(F[b][..., None] * COR[b] for b in F); ag = alt < 0; costa = np.clip(1 + alt / .030, 0, 1); c = np.where(ag[..., None], mist(COR['M'], C3(.09, .33, .34), costa ** 1.5 * .9), c); esp = ag & (alt > -.0045); c[esp] = c[esp] * .4 + .5
        neve = np.clip((alt - .33 + fino * .05) / .05, 0, 1); c = mist(c, C3(.86, .90, .95), neve); z = np.where(ag, .0012 * fbm(NX, NY, 9, 161, 2), alt) * 1.15
        rug = np.where(ag, .22, .92); co = np.stack([xx / (NX - 1) * 7, -yy / (NY - 1) * 5, z], -1).reshape(-1, 3).astype(np.float32); me.vertices.foreach_set('co', co.ravel()); cor.data.foreach_set('color', np.concatenate([np.clip(c, 0, 1), rug[..., None]], -1).astype(np.float32).ravel())
        me.polygons.foreach_set('use_smooth', np.ones(len(faces), bool)); me.update(calc_edges=True); r.filepath = f'{S}/relevo_{n}.png'; bpy.ops.render.render(write_still=True); print('RELEVO', n, flush=True)
    indice.append(feitos[k])
json.dump(indice, open(f'{S}/indice.json', 'w')); print('PRONTO', indice)
