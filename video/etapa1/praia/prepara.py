# junta o material livre num arquivo so, limpo e leve: praia_insumos_v3.blend (vai para o release).  uso: prepara.py
import bpy, sys, os, math, json, subprocess, time
import numpy as np
from mathutils import Vector, Matrix
AQ = os.path.dirname(os.path.abspath(__file__)); PH = os.environ['PH']; SAIDA = os.environ['SAIDA']; SOLTAS = PH + '/soltas'; os.makedirs(SOLTAS, exist_ok=True); L = json.load(open(AQ + '/acervo.json'))
def baixa(u, f):
    f = os.path.join(PH, f); os.makedirs(os.path.dirname(f), exist_ok=True)
    if not os.path.exists(f): subprocess.run(['curl', '-fsSL', '--retry', '4', '-A', 'estudo-3d/1.0', '-o', f, u], check=True)
    return f
def ph(nome, res):
    d = json.load(open(baixa(f'https://api.polyhaven.com/files/{nome}', f'{nome}/f.json')))['gltf'][res]['gltf']; f = baixa(d['url'], f'{nome}/{res}/{nome}.gltf')
    for k, v in d['include'].items(): baixa(v['url'], f'{nome}/{res}/{k}')
    return f
def acervo(k): x = next(a for a in L if a['id'].startswith(k)); return baixa(x['link_download'], k + '/m.glb')
def bk(k):
    """BlenderKit: o endereco devolve um JSON com o caminho do .blend"""
    x = next(a for a in L if a['id'].startswith(k)); f = baixa(json.load(open(baixa(x['link_download'], k + '/f.json')))['filePath'], k + '/m.blend')
    with bpy.data.libraries.load(f) as (de, para): para.objects = de.objects
    M = []
    for o in para.objects:
        if o and o.type == 'MESH': bpy.context.scene.collection.objects.link(o); M.append(o)
    bpy.context.view_layer.update()
    for o in M: w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.hide_set(False)
    for o in M:
        so(o)
        for d in list(o.modifiers): o.modifiers.remove(d)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    print(k, [(o.name, tris(o), [round(float(v), 3) for v in np.ptp(verts(o), 0)]) for o in M][:6], flush=True); return M
def so(*obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
def importa(f):
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); N = [o for o in bpy.data.objects if o not in antes]; bpy.context.view_layer.update(); M = [o for o in N if o.type == 'MESH']
    for o in M: w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w
    for o in N:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    for o in M: so(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return M
def junta(M, nome):
    so(*M)
    if len(M) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = nome; return o
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def reduz(o, n):
    t = tris(o)
    if t > n: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / t; so(o); bpy.ops.object.modifier_apply(modifier='d')
def verts(o): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3)
def poe(o, v): o.data.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); o.data.update()
def assenta(o, maior=None):
    """centro no meio, base em z = 0, maior medida em metros"""
    v = verts(o); lo, hi = v.min(0), v.max(0); e = 1 if maior is None else maior / float(max(hi - lo)); poe(o, (v - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])) * e)
def imagem(o, papel='Base Color'):
    for m in o.data.materials:
        for l in m.node_tree.links:
            if l.to_node.type == 'BSDF_PRINCIPLED' and l.to_socket.name == papel:
                n = l.from_node
                while n.type != 'TEX_IMAGE':
                    k = [x for x in m.node_tree.links if x.to_node == n]
                    if not k: break
                    n = k[0].from_node
                if n.type == 'TEX_IMAGE': return n.image
    for m in o.data.materials:                                                  # material 'sem luz' dos escaneamentos: pega a unica foto que houver
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image: return n.image
def encolhe(o, px):
    for m in o.data.materials:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and max(n.image.size) > px: s = px / max(n.image.size); n.image.scale(int(n.image.size[0] * s), int(n.image.size[1] * s))
def por_face(o):
    """centro, cor da textura e z de cada triangulo"""
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); lt = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', lt); vt = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('vertices', vt); pi = np.empty(n, np.int32); me.loop_triangles.foreach_get('polygon_index', pi)
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[lt.reshape(-1, 3)].mean(1); v = verts(o)[vt.reshape(-1, 3)].mean(1); im = imagem(o); w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); p = p.reshape(h, w, 4)
    return pi, v, p[np.clip((uv[:, 1] % 1 * h).astype(int), 0, h - 1), np.clip((uv[:, 0] % 1 * w).astype(int), 0, w - 1), :3]
def borra(z, n):
    k = np.exp(-np.linspace(-2, 2, 2 * n + 1) ** 2); k /= k.sum(); f = lambda a: np.apply_along_axis(lambda r: np.convolve(np.pad(r, n, 'edge'), k, 'valid'), 1, a); return f(f(z).T).T
def tira_areia(o, nome, sat, claro, passo=.03):
    """a areia do escaneamento e clara e sem cor: acha o chao por ela, mede a altura de cada ponto acima desse chao e joga o chao fora"""
    pi, c, cor = por_face(o); mx, mn = cor.max(1), cor.min(1); S = (mx - mn) / np.maximum(mx, 1e-4); areia = (S < sat) & (mx > claro); lo = c.min(0); ij = ((c[:, :2] - lo[:2]) / passo).astype(int); G = ij.max(0) + 1; z = np.zeros(G); w = np.zeros(G)
    baixo = areia & (c[:, 2] < np.percentile(c[areia, 2], 90)); np.add.at(z, tuple(ij[baixo].T), c[baixo, 2]); np.add.at(w, tuple(ij[baixo].T), 1); B = np.zeros(G); W = np.zeros(G)
    for n, peso in ((2, 1.), (6, .02), (18, .0004), (40, 1e-6)): a, b = borra(z, n), borra(w, n); B += peso * a; W += peso * b
    B = borra(B / np.maximum(W, 1e-12), 3); v = verts(o); iv = np.clip(((v[:, :2] - lo[:2]) / passo).astype(int), 0, G - 1); v[:, 2] -= B[tuple(iv.T)]; h = c[:, 2] - B[tuple(ij.T)]; fica = ((~areia) & (h > -.004)) | (h > .030); print(nome, 'areia', round(float(areia.mean()), 2), 'fica', round(float(fica.mean()), 2), 'altura', h[fica].max().round(3)); poe(o, v)
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); ruim = np.zeros(len(b.faces), bool); ruim[pi[~fica]] = True; bmesh.ops.delete(b, geom=[b.faces[i] for i in np.nonzero(ruim)[0]], context='FACES')
    vis = set(); fora = []                                                      # ilhas soltas pequenas sao sujeira
    for f in b.faces:
        if f.index in vis: continue
        p = [f]; vis.add(f.index); ilha = []
        while p:
            g = p.pop(); ilha.append(g)
            for e in g.edges:
                for k in e.link_faces:
                    if k.index not in vis: vis.add(k.index); p.append(k)
        if len(ilha) < 60: fora += ilha
    bmesh.ops.delete(b, geom=fora, context='FACES'); b.to_mesh(o.data); b.free(); o.data.update()
def caco(o, nome, sem, n=3):
    """pedaco de concha: corta por planos tortos e fecha a quebra"""
    g = np.random.default_rng(sem); q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); q.name = q.data.name = nome; so(q); v = verts(q); ct = v[g.integers(len(v))]; raio = float(np.ptp(v, 0).max()); br = bpy.data.materials.get('quebra') or bpy.data.materials.new('quebra'); q.data.materials.append(br); idx = len(q.data.materials) - 1
    for k in range(n):
        a = 2 * math.pi * (k + .6 * g.random()) / n; d = Vector((math.cos(a), .25 * g.normal(), math.sin(a))).normalized(); p = Vector(ct.tolist()) + d * raio * (.07 + .12 * g.random()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.bisect(plane_co=p, plane_no=d, use_fill=True, clear_outer=True); q.active_material_index = idx; bpy.ops.object.mode_set(mode='OBJECT')
        for f in q.data.polygons:
            if f.select and abs(f.normal.dot(d)) > .98: f.material_index = idx
    if len(q.data.vertices) < 30: bpy.data.objects.remove(q); return None
    w = verts(q); w -= w.mean(0); u, s, vt = np.linalg.svd(w - w.mean(0), full_matrices=False); R = vt if np.linalg.det(vt) > 0 else vt * np.array([[1], [1], [-1]]); poe(q, w @ R.T); return q
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
T0 = time.time(); FIM = []
def pronto(o, px, n, maior=None, chao=True):
    reduz(o, n); encolhe(o, px)
    if chao: assenta(o, maior)
    FIM.append(o); print(f'{o.name:14s} tri {tris(o)} dims {[round(float(x),3) for x in np.ptp(verts(o),0)]} {time.time()-T0:.0f}s', flush=True)
def tenta(f):
    try: f()
    except Exception as e: import traceback; traceback.print_exc(); print('FALHOU', f.__name__, flush=True)
@tenta
def lava(): pronto(junta(importa(acervo('4212b4b7')), 'lava'), 4096, 100000, .34)
@tenta
def matacao(): pronto(junta(importa(acervo('17d7471a')), 'matacao'), 4096, 20000)
@tenta
def laje():
    M = importa(acervo('c637fee7')); ok = [o for o in M if any('Pahoehoe' in m.name for m in o.data.materials)]; [bpy.data.objects.remove(o) for o in M if o not in ok]; pronto(junta(ok, 'laje'), 4096, 10 ** 7)
@tenta
def campo(): pronto(junta(importa(acervo('923fcade')), 'campo'), 4096, 40000)
@tenta
def afloramento(): pronto(junta(importa(acervo('7cfd1e21')), 'afloramento'), 4096, 120000)
@tenta
def lava2(): pronto(junta(importa(acervo('6a9917c1')), 'lava2'), 2048, 90000, 6.)
@tenta
def seixo(): pronto(junta(importa(acervo('72a33024')), 'seixo'), 1024, 3000, .06)
@tenta
def kelp(): o = junta(importa(acervo('c9b5ef07')), 'kelp'); tira_areia(o, 'kelp', .20, .42); pronto(o, 4096, 170000, None, False)
@tenta
def tapete(): o = junta(importa(acervo('ed57fa7a')), 'tapete'); reduz(o, 420000); tira_areia(o, 'tapete', .17, .46); pronto(o, 4096, 200000, None, False)
CONCHAS = (('leque', 'si_eec586cd', .038), ('torcida', 'si_2bc117dd', .045), ('vieira', 'si_5dbe459a', .034), ('caramujo', 'si_2c285b92', .030), ('craca', 'si_f87e3c52', .030), ('coral_osso', 'si_585af949', .020), ('coral_graveto', 'si_f5420444', .050))
for nome, k, tam in CONCHAS:
    @tenta
    def concha():
        o = junta(importa(acervo(k)), nome); pronto(o, 1024, 9000, tam)
        if nome in ('leque', 'torcida', 'vieira', 'caramujo'):
            for j in range(5):
                q = caco(o, f'caco_{nome}_{j}', 10 * j + len(nome))
                if q: FIM.append(q); print(q.name, tris(q), [round(float(x), 4) for x in np.ptp(verts(q), 0)])
for nome, k, n, px in (('concha_a', 'bk_4b4a2e51', 9000, 2048), ('concha_b', 'bk_dec8c941', 9000, 2048), ('concha_c', 'bk_30f5f1f7', 9000, 1024), ('concha_d', 'bk_9e28d809', 9000, 1024), ('torre', 'bk_6c437b25', 9000, 1024), ('pedra_preta', 'bk_aa66f708', 260000, 4096), ('crista_preta', 'bk_cf47a290', 260000, 4096), ('seixos', 'bk_9f2461a8', 50000, 4096)):
    @tenta
    def doblenderkit():
        o = junta(bk(k), nome); pronto(o, px, n)
        if nome in ('concha_a', 'concha_b', 'concha_c', 'concha_d'):
            for j in range(4):
                q = caco(o, f'caco_{nome}_{j}', 100 + 10 * j + ord(nome[-1]))
                if q: FIM.append(q)
@tenta
def renda_real():
    """Foam003 (ambientCG) virada em mapa de cobertura: o valor de cada ponto e a posicao dele na fila, entao mostrar 'valor > 1 - D' da exatamente a cobertura D"""
    import zipfile; z = zipfile.ZipFile(baixa('https://ambientcg.com/get?file=Foam003_4K-JPG.zip', 'espuma/f.zip')); print(z.namelist()); 
    for n in z.namelist():
        if 'Opacity' in n or 'Color' in n: open(f'{PH}/espuma/{"o" if "Opacity" in n else "c"}.jpg', 'wb').write(z.read(n))
    v = {}
    for k in 'oc': im = bpy.data.images.load(f'{PH}/espuma/{k}.jpg'); im.scale(2048, 2048); p = np.empty(2048 * 2048 * 4, np.float32); im.pixels.foreach_get(p); v[k] = p.reshape(2048, 2048, 4)[..., 0]; bpy.data.images.remove(im)
    def bl(a, s): f = np.fft.fftfreq(2048); g = np.exp(-2 * (np.pi * s) ** 2 * (f[:, None] ** 2 + f[None] ** 2)); return np.fft.ifft2(np.fft.fft2(a) * g).real
    a = v['o'] + .35 * v['c'] * v['o'] + .9 * bl(v['o'], 5) + .7 * bl(v['o'], 18); o = np.argsort(a, axis=None, kind='stable'); P = np.empty(a.size, np.float32); P[o] = (np.arange(a.size) + .5) / a.size; P = P.reshape(2048, 2048); np.save(f'{PH}/renda.npy', (P * 65535).astype(np.uint16)); print('cheio', float(v['o'].mean()), float(v['c'].mean()))
    from_png = lambda q, f: (lambda im: (im.pixels.foreach_set(np.repeat(q[..., None], 4, 2).astype(np.float32).ravel()), setattr(im, 'filepath_raw', f), setattr(im, 'file_format', 'JPEG'), im.save(), bpy.data.images.remove(im)))(bpy.data.images.new('t', q.shape[1], q.shape[0]))
    for D in (.8, .5, .25): from_png((P[:1024, :1024] > 1 - D).astype(np.float32), f'{SOLTAS}/f_renda_{int(D*100)}.jpg')
for nome, res, px in (('leipoldtia_schultzei', '2k', 2048), ('crystalline_iceplant', '2k', 2048), ('shrub_04', '2k', 2048), ('searsia_lucida', '1k', 1024), ('grass_medium_02', '1k', 1024), ('dry_branches_medium_01', '1k', 1024), ('rock_09', '1k', 1024), ('moon_rock_01', '1k', 1024), ('coast_land_rocks_03', '2k', 2048)):
    @tenta
    def planta():
        M = importa(ph(nome, res)); M = M[1:2] if nome == 'moon_rock_01' else M[2:] if nome == 'leipoldtia_schultzei' else M
        for j, o in enumerate(M): o.name = o.data.name = f'{nome}_{j}'; pronto(o, px, {'leipoldtia_schultzei': 60000, 'searsia_lucida': 30000, 'coast_land_rocks_03': 250000}.get(nome, 20000))
for o in list(bpy.data.objects):
    if o not in FIM: bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
for im in bpy.data.images:
    if im.size[0]: cor = im.colorspace_settings.name; f = f'{PH}/soltas/{im.name.replace("/","_")[:60]}.{"png" if im.channels == 4 and im.depth == 32 else "jpg"}'; im.file_format = 'PNG' if f.endswith('png') else 'JPEG'; im.filepath_raw = f; im.save(); im.source = 'FILE'; im.filepath = f; im.reload(); im.colorspace_settings.name = cor; im.pack()
f = PH + '/praia_insumos_v3.blend'; bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print('arquivo', round(os.path.getsize(f) / 1e6, 1), 'MB', len(FIM), 'pecas', f'{time.time()-T0:.0f}s')
# folha de conferencia
c = bpy.context.scene; r = c.render; r.engine = 'CYCLES'; c.cycles.device = 'CPU'; c.cycles.samples = 16; c.cycles.use_denoising = True; r.resolution_x, r.resolution_y = 480, 340; c.view_settings.view_transform = 'AgX'; r.image_settings.file_format = 'JPEG'; w = bpy.data.worlds.new('w'); c.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .62, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
s = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); s.data.energy = 4; s.data.angle = .01; s.rotation_euler = (math.radians(58), 0, math.radians(-50)); c.collection.objects.link(s); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = 50; c.collection.objects.link(cam); c.camera = cam; cam.data.clip_end = 1e4
for o in FIM: o.hide_render = True
for o in FIM:
    o.hide_render = False; v = verts(o); lo, hi = v.min(0), v.max(0); ct = Vector(((lo + hi) / 2).tolist()); tam = float(max(hi - lo)); cima = o.name in ('kelp', 'tapete', 'laje', 'campo', 'afloramento')
    for k, (az, al) in enumerate(((35, 24), (0, 78)) if cima else ((35, 24),)): d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(al)), -math.cos(math.radians(az)) * math.cos(math.radians(al)), math.sin(math.radians(al)))); cam.location = ct + d * tam * 1.6; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = tam * .01; r.filepath = f'{SOLTAS}/f_{o.name}_{k}.jpg'; bpy.ops.render.render(write_still=True)
    o.hide_render = True
