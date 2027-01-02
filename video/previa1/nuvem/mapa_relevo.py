"""Relevo do mapa das 35 regiões, visto de cima: blender -b -P mapa_relevo.py -- <seculos.json> <saida> [escala]
Sai: relevo_<k>.png (luz do sol já assada), altura_<k>.png (R = altura, G = água) e regioes.png (número da região x 7). Base: esp_mapa.py, com o dobro de detalhe."""
import bpy, json, math, os, struct, sys, zlib
import numpy as np
A = sys.argv[sys.argv.index('--') + 1:]; D = json.load(open(A[0])); S = A[1]; K = float(A[2]) if len(A) > 2 else 2.0; os.makedirs(S, exist_ok=True)
NX, NY = int(1050 * K), int(750 * K); W, H = int(1400 * K), int(1000 * K)
def ruido(nx, ny, cel, sem):
    g = np.random.default_rng(sem); an = g.random() * 6.283; y0, x0 = np.mgrid[0:ny, 0:nx].astype(np.float32) / cel; x = x0 * math.cos(an) - y0 * math.sin(an); y = x0 * math.sin(an) + y0 * math.cos(an); x -= x.min(); y -= y.min(); th = g.random((int(y.max()) + 3, int(x.max()) + 3)).astype(np.float32) * 6.283; i, j = y.astype(int), x.astype(int); a, b = y - i, x - j
    f = lambda di, dj: np.cos(th[i + di, j + dj]) * (b - dj) + np.sin(th[i + di, j + dj]) * (a - di); u, v = a * a * a * (a * (a * 6 - 15) + 10), b * b * b * (b * (b * 6 - 15) + 10)
    return ((f(0, 0) * (1 - v) + f(0, 1) * v) * (1 - u) + (f(1, 0) * (1 - v) + f(1, 1) * v) * u) * 1.55
def fbm(nx, ny, cel, sem, n=5): return sum(ruido(nx, ny, max(cel / 2 ** k, 1.5), sem + k) / 2 ** k for k in range(n)) / 1.9
def arvores(nx, ny, passo, sem):
    g = np.random.default_rng(sem); alt = np.zeros((ny, nx), np.float32); tom = np.zeros((ny, nx), np.float32)
    for y0 in np.arange(0, ny, passo):
        for x0 in np.arange(0, nx, passo):
            cy, cx, r = y0 + g.random() * passo, x0 + g.random() * passo, passo * (.55 + .62 * g.random()); a, b, c, d = int(max(0, cy - r)), int(min(ny, cy + r + 1)), int(max(0, cx - r)), int(min(nx, cx + r + 1))
            if a >= b or c >= d: continue
            yy, xx = np.mgrid[a:b, c:d]; h = np.sqrt(np.clip(1 - ((yy - cy) ** 2 + (xx - cx) ** 2) / r ** 2, 0, 1)) * (.6 + .6 * g.random()); m = h > alt[a:b, c:d]; alt[a:b, c:d][m] = h[m]; tom[a:b, c:d][m] = g.random()
    return alt, tom
def picos(nx, ny, passo, sem):
    g = np.random.default_rng(sem); alt = np.zeros((ny, nx), np.float32); y, x = np.mgrid[0:ny, 0:nx].astype(np.float32); x = x + fbm(nx, ny, 38, sem + 1, 4) * 15; y = y + fbm(nx, ny, 38, sem + 7, 4) * 15
    for y0 in np.arange(-passo, ny + passo, passo):
        for x0 in np.arange(-passo, nx + passo, passo):
            cy, cx, r = y0 + g.random() * passo, x0 + g.random() * passo, passo * (.85 + .75 * g.random()); a, b, c, d = int(max(0, cy - r * 1.3)), int(min(ny, cy + r * 1.3 + 1)), int(max(0, cx - r * 1.3)), int(min(nx, cx + r * 1.3 + 1)); n = g.integers(4, 8); f = g.random() * 6.28; al = .6 + .5 * g.random()
            if a >= b or c >= d: continue
            X, Y = x[a:b, c:d] - cx, y[a:b, c:d] - cy; q = np.hypot(X, Y); t = np.arctan2(Y, X); ar = np.abs(np.sin(t * n / 2 + f + .5 * np.sin(t * 2 + f))); alt[a:b, c:d] = np.maximum(alt[a:b, c:d], np.clip(1 - q / r * (.82 + .42 * ar), 0, 1) * al)
    return alt
def placas(nx, ny, n, sem):
    g = np.random.default_rng(sem); y, x = np.mgrid[0:ny, 0:nx].astype(np.float32); x = x + fbm(nx, ny, 60, sem + 1, 4) * 26; y = y + fbm(nx, ny, 60, sem + 9, 4) * 26; d1 = np.full((ny, nx), 1e9, np.float32); d2 = d1.copy()
    for a, b in g.random((n, 2)): d = np.hypot(x - b * nx, y - a * ny); d2 = np.minimum(d2, np.maximum(d, d1)); d1 = np.minimum(d1, d)
    return d2 - d1
def borra(a, r):
    a = a.astype(np.float32)
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.concatenate([np.repeat(np.take(a, [0], ax), r + 1, ax), a, np.repeat(np.take(a, [-1], ax), r, ax)], ax), ax, dtype=np.float64); n = a.shape[ax]; a = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(0, n), ax)) / (2 * r + 1)).astype(np.float32)
    return a
def amostra(a, nx, ny): return a[(np.arange(ny) * NY // ny)][:, (np.arange(nx) * NX // nx)]
def celulas(nx, ny): y, x = np.mgrid[0:ny, 0:nx]; u = x / nx * 7 + amostra(DU, nx, ny); v = y / ny * 5 + amostra(DV, nx, ny); return np.clip(v.astype(int), 0, 4), np.clip(u.astype(int), 0, 6)
DU, DV = fbm(NX, NY, 170 * K, 11) * .58 + fbm(NX, NY, 46 * K, 13, 5) * .17, fbm(NX, NY, 170 * K, 31) * .58 + fbm(NX, NY, 46 * K, 33, 5) * .17
def png(p, a):
    h, w = a.shape[:2]; c = 0 if a.ndim == 2 else 2; raw = b''.join(b'\0' + a[y].tobytes() for y in range(h)); f = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b)); open(p, 'wb').write(b'\x89PNG\r\n\x1a\n' + f(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, c, 0, 0, 0)) + f(b'IDAT', zlib.compress(raw, 6)) + f(b'IEND', b''))
i, j = celulas(W, H); png(f'{S}/regioes.png', ((i * 7 + j) * 7).astype(np.uint8))
CI, CJ = celulas(NX, NY)
g = fbm(NX, NY, 150 * K, 51); m = fbm(NX, NY, 60 * K, 71, 6); fino = fbm(NX, NY, 16, 91, 4); copa, tom = arvores(NX, NY, 9, 101); copa2, tom2 = arvores(NX, NY, 10, 103); ralo = np.where(tom2 > .90 - .18 * np.clip(m, 0, 1), copa2, 0); crista = picos(NX, NY, 78, 121); crista = np.maximum(crista, .62 * picos(NX, NY, 34, 131)); yy, xx = np.mgrid[0:NY, 0:NX].astype(np.float32)
duna = np.sin((xx * .55 + yy + g * 150 + m * 26) / 8.5) * .5 + .5; racha = placas(NX, NY, 260, 141); rio = np.abs(fbm(NX, NY, 90 * K, 171, 5)); print('ruidos prontos', flush=True)
ALT = dict(M=-.055 + .006 * m, P=.020 + .012 * m + .002 * fino, F=.055 + .040 * m + .034 * copa * (.55 + .7 * tom), C=.055 + .036 * m + .003 * fino + .026 * ralo, D=.062 + .040 * m + .008 * duna, G=.085 + .030 * m + .007 * fino - .020 * np.clip(1 - racha / 3.4, 0, 1), T=.09 + .36 * crista ** 1.2 + .012 * fino)
C3 = lambda *c: np.array(c, np.float32)
def mist(a, b, t): t = np.clip(t, 0, 1)[..., None]; return a * (1 - t) + b * t
COR = dict(M=mist(C3(.010, .046, .082), C3(.016, .088, .122), m * .5 + .4), P=mist(C3(.40, .33, .22), C3(.58, .50, .36), fino + m * .5 + .45), F=mist(C3(.014, .036, .016), C3(.072, .112, .036), copa * .75 * (.35 + .85 * tom) + m * .18), C=mist(mist(C3(.090, .118, .038), C3(.235, .205, .085), m * 1.1 + .45 + fino * .4), C3(.030, .062, .022), ralo * 1.7), D=mist(C3(.37, .205, .105), C3(.60, .40, .225), duna * .45 + m * .55), G=mist(C3(.78, .85, .90), C3(.36, .55, .68), np.clip(1.1 - racha / 3.4, 0, 1) * .75 + np.clip(m, 0, 1) * .25), T=mist(C3(.085, .080, .075), C3(.24, .215, .19), fino + m * .4 + .5))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
faces = np.arange(NX * NY).reshape(NY, NX); faces = np.stack([faces[:-1, :-1], faces[1:, :-1], faces[1:, 1:], faces[:-1, 1:]], -1).reshape(-1, 4)
me = bpy.data.meshes.new('t'); me.vertices.add(NX * NY); me.loops.add(faces.size); me.polygons.add(len(faces)); me.loops.foreach_set('vertex_index', faces.ravel().astype(np.int32)); me.polygons.foreach_set('loop_start', np.arange(0, faces.size, 4, dtype=np.int32)); ob = bpy.data.objects.new('t', me); sc.collection.objects.link(ob)
cor = me.color_attributes.new('cor', 'FLOAT_COLOR', 'POINT')
mt = bpy.data.materials.new('m'); mt.use_nodes = True; nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'cor'; nt.links.new(at.outputs['Color'], bs.inputs['Base Color']); nt.links.new(at.outputs['Alpha'], bs.inputs['Roughness']); me.materials.append(mt)
sol = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sol.data.energy = 3.7; sol.data.angle = .02; sol.data.color = (1, .92, .80); sol.rotation_euler = (math.radians(56), 0, math.radians(-128)); sc.collection.objects.link(sol)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .62, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 7; cam.location = (3.5, -2.5, 10); sc.collection.objects.link(cam); sc.camera = cam
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = W, H; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.image_settings.file_format = 'PNG'
feitos = {}; indice = []
for s in D:
    k = s['chao']
    if k not in feitos:
        n = feitos[k] = len(feitos); B = np.array([list(k[a * 7:a * 7 + 7]) for a in range(5)])[CI, CJ]; r1, r2 = int(6 * K), int(3 * K); P = {b: borra((B == b) * 1., r1) for b in 'MPFCDGT'}; F = {b: borra((B == b) * 1., r2) for b in 'MPFCDGT'}
        alt = sum(P[b] * ALT[b] for b in P); c = sum(F[b][..., None] * COR[b] for b in F); ag = alt < 0; costa = np.clip(1 + alt / .030, 0, 1); c = np.where(ag[..., None], mist(COR['M'], C3(.075, .27, .28), costa ** 1.5 * .9), c); esp = ag & (alt > -.0042); c[esp] = c[esp] * .4 + .5
        neve = np.clip((alt - .285 + fino * .05) / .035, 0, 1); c = mist(c, C3(.86, .90, .95), neve); z = np.where(ag, .0012 * fbm(NX, NY, 9, 161, 2), alt) * 1.15
        rug = np.where(ag, .22, .92); co = np.stack([xx / (NX - 1) * 7, -yy / (NY - 1) * 5, z], -1).reshape(-1, 3).astype(np.float32); me.vertices.foreach_set('co', co.ravel()); cor.data.foreach_set('color', np.concatenate([np.clip(c, 0, 1), rug[..., None]], -1).astype(np.float32).ravel())
        a8 = np.clip(np.where(ag, 0, borra(z, 1)) / .45, 0, 1); png(f'{S}/altura_{n}.png', np.stack([(a8 * 255).astype(np.uint8), (borra(ag * 1., 1) * 255).astype(np.uint8), np.zeros_like(a8, np.uint8)], -1))
        me.polygons.foreach_set('use_smooth', np.ones(len(faces), bool)); me.update(calc_edges=True); r.filepath = f'{S}/relevo_{n}.png'; bpy.ops.render.render(write_still=True); print('RELEVO', n, flush=True)
    indice.append(feitos[k])
json.dump(indice, open(f'{S}/indice.json', 'w')); print('PRONTO', indice)
