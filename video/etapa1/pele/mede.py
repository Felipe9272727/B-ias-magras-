"""Passo 1, medir antes de mexer: pontos de textura por milímetro em cada região, a partir de que tamanho borra, e luz gravada na cor."""
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import escaneamento as E
S = os.environ['SAIDA'] + '/cru'; os.makedirs(S, exist_ok=True); UN = E.ESCALA
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
o, cubo = E.carrega(); me = o.data; bpy.context.view_layer.update()
n, p = len(me.vertices), len(me.polygons)
co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
no = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
tri = np.empty(p * 3, np.int32); me.loops.foreach_get('vertex_index', tri); tri = tri.reshape(-1, 3)
uv = np.empty(p * 6, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2)
mi = np.empty(p, np.int32); me.polygons.foreach_get('material_index', mi)
im = E.imagens(o); px = [E.pixels(i) for i in im]; T = im[0].size[0]
# ---------- onde medir: (região, de onde se olha, ponto na unidade do arquivo)
ONDE = {'carapaça, centro': ('carapaça', (0, 0, 1), (.55, -.55, 0)), 'carapaça, beirada': ('carapaça', (0, 0, 1), (1.18, -.45, 0)), 'carapaça, costas': ('carapaça', (0, 1, .15), (.15, 0, .95)),
        'rosto, placa lateral': ('rosto', (0, -1, 0), (.85, 0, .55)), 'rosto, boca': ('rosto', (0, -1, 0), (.36, 0, .68)), 'rosto, órbita': ('rosto', (0, -1, 0), (.95, 0, 1.2)), 'rosto, olho': ('rosto', (0, -1, 0), (.84, 0, 1.5)),
        'palma E, centro': ('palma', (1, 0, 0), (0, -.75, .35)), 'palma E, perto do dedo': ('palma', (1, 0, 0), (0, -1.05, -.25)), 'palma D, centro': ('palma', (-1, 0, 0), (0, -.75, .35)), 'dedo fixo E': ('dedo', (1, 0, 0), (0, -.88, -1.)),
        'mero da pata E3': ('pata', (0, 0, 1), (1.62, 1.12, 0)), 'própodo da pata E3': ('pata', (0, 0, 1), (1.72, 2.05, 0)), 'dáctilo da pata E3': ('pata', (0, 0, 1), (.95, 2.53, 0))}
A, B, C = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]; area = np.linalg.norm(np.cross(B - A, C - A), axis=1) / 2; cen = (A + B + C) / 3
d1, d2 = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; auv = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / 2 * T * T
def acerta(d, q):
    """raio de fora para dentro; devolve ponto e normal média em volta"""
    d = Vector(d).normalized(); c = Vector([v * UN for v in q]); ok, loc, nn, i = o.ray_cast(c + d * .3, -d); assert ok, q
    m = np.linalg.norm(co - np.array(loc), axis=1) < .0022; nm = Vector(no[m].mean(0)).normalized() if m.any() else nn; return loc, nm
J = dict(unidade_em_mm=round(UN * 1000, 3), cubo_de_calibracao=cubo, textura=T, regioes={}); P = {}
print('ponto de textura por mm (bicho de 80 mm), no centro de cada lugar'); tot = math.sqrt(auv.sum() / (area.sum() * 1e6)); J['media_do_corpo'] = round(tot, 1); J['aresta_media_mm'] = round(float(np.linalg.norm(A - B, axis=1).mean() * 1000), 3); J['uso_da_textura'] = [round(float(auv[mi == k].sum() / T / T), 3) for k in range(len(im))]
for k, (reg, d, q) in ONDE.items():
    loc, nm = acerta(d, q); r = .0028 if reg in ('carapaça', 'palma') else .0016; m = np.linalg.norm(cen - np.array(loc), axis=1) < r; den = math.sqrt(auv[m].sum() / (area[m].sum() * 1e6)); P[k] = (loc, nm, den)
    J['regioes'][k] = dict(pontos_por_mm=round(den, 1), mm_por_ponto=round(1 / den, 3), quadro_um_para_um_mm=round(1920 / den, 1), carapaca_na_tela_px=round(80 * den))
# ---------- materiais de prova
def mat(nome, i=None, modo='cor'):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); s = nt.nodes.new('ShaderNodeOutputMaterial'); t = None
    if i is not None: t = nt.nodes.new('ShaderNodeTexImage'); t.image = im[i]
    if modo == 'cor': e = nt.nodes.new('ShaderNodeEmission')
    elif modo == 'luz': e = nt.nodes.new('ShaderNodeBsdfPrincipled'); e.inputs['Roughness'].default_value = .5
    if t: nt.links.new(t.outputs[0], e.inputs[0])
    else: e.inputs[0].default_value = (.35, .35, .35, 1)
    nt.links.new(e.outputs[0], s.inputs[0]); return m
cor = [mat('cor', i) for i in range(len(im))]; luz = [mat('luz', i, 'luz') for i in range(len(im))]; cinza = [mat('cinza', None, 'luz')] * len(im)
def veste(M):
    for i, m in enumerate(M): me.materials[i] = m
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; fundo = w.node_tree.nodes['Background']; fundo.inputs[0].default_value = (.5, .5, .5, 1)
sol = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); sol.data.angle = .0093; sc.collection.objects.link(sol)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .001; cam.data.clip_end = 20
x = sc.render; x.engine = 'CYCLES'; sc.view_settings.view_transform = 'Standard'; x.film_transparent = False
def foto(nome, W, H, am, redutor=False, exr=False):
    x.resolution_x, x.resolution_y = W, H; sc.cycles.samples = am; sc.cycles.use_denoising = redutor; x.image_settings.file_format = 'OPEN_EXR' if exr else 'PNG'
    if exr: x.image_settings.color_depth = '32'
    x.filepath = f'{S}/{nome}.' + ('exr' if exr else 'png'); bpy.ops.render.render(write_still=True); return x.filepath
def le(arq):
    i = bpy.data.images.load(arq); i.colorspace_settings.name = 'Non-Color'; a = E.pixels(i); bpy.data.images.remove(i); return a
def mira(loc, nm, larg):
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = larg; cam.location = loc + nm * .1; cima = Vector((0, 0, 1)) if abs(nm.z) < .8 else Vector((0, 1, 0)); z = nm; xx = cima.cross(z).normalized(); yy = z.cross(xx)
    from mathutils import Matrix
    M = Matrix((xx, yy, z)).transposed().to_4x4(); M.translation = cam.location; cam.matrix_world = M
# ---------- nitidez de verdade: uma foto em que 1 ponto da tela = 1 ponto da textura, energia por oitava
veste(cor); fundo.inputs[1].default_value = 0; sol.data.energy = 0
def caixa(a, k):
    c = np.cumsum(np.pad(a, ((k, k - 1), (0, 0)), 'edge'), 0); c = np.concatenate([np.zeros((1, a.shape[1]), a.dtype), c]); a = (c[2 * k:] - c[:-2 * k]) / (2 * k); a = a.T; c = np.cumsum(np.pad(a, ((k, k - 1), (0, 0)), 'edge'), 0); c = np.concatenate([np.zeros((1, a.shape[1]), a.dtype), c]); return ((c[2 * k:] - c[:-2 * k]) / (2 * k)).T
for k, (loc, nm, den) in P.items():
    N = 640; mira(loc, nm, N / den / 1000); nome = 'um_' + ''.join(c if c.isascii() and c.isalnum() else '_' for c in k); a = le(foto(nome, N, N, 8)); g = (a @ np.array([.2126, .7152, .0722], np.float32)).astype(np.float64)[120:-120, 120:-120]
    nv = [g] + [caixa(g, q) for q in (1, 2, 4, 8)]; en = [float(np.var((nv[i] - nv[i + 1])[16:-16, 16:-16])) for i in range(4)]; J['regioes'][k]['energia_por_oitava'] = [round(math.sqrt(e) * 1000, 2) for e in en]; J['regioes'][k]['arquivo'] = nome
# ---------- a mesma região em três enquadramentos de 1920
for reg, k in (('carapaca', 'carapaça, centro'), ('rosto', 'rosto, placa lateral'), ('palma', 'palma E, centro'), ('pata', 'própodo da pata E3')):
    loc, nm, den = P[k]
    for larg in (160, 60, 25): mira(loc, nm, larg / 1000 / 3); foto(f'q_{reg}_{larg}', 640, 360, 24)
# ---------- luz girando meia volta
cam.data.type = 'PERSP'; cam.data.lens = 90; c0 = Vector((0, .1, .25)) * UN
VISTAS = {'frente': Vector((-.35, -1, .55)), 'costas': Vector((.35, 1, .75))}
for v, d in VISTAS.items():
    d = d.normalized(); cam.location = c0 + d * .62; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); az0 = math.atan2(d.y, d.x)
    for g in (-90, -45, 0, 45, 90):
        a = az0 + math.radians(g); s = Vector((math.cos(a) * math.cos(.55), math.sin(a) * math.cos(.55), math.sin(.55))); sol.rotation_euler = s.to_track_quat('Z', 'Y').to_euler(); sol.data.energy = 3; fundo.inputs[1].default_value = .25
        for t, M in (('scan', luz), ('cinza', cinza)): veste(M); foto(f'luz_{v}_{t}_{g}', 720, 520, 24, True, True)
# ---------- quanto a cor de baixa frequência acompanha a direção da superfície (só o dorso, que é de uma cor só)
ci = np.empty((p * 3, 3), np.float32); U = np.clip((uv.reshape(-1, 2) % 1) * T, 0, T - 1).astype(int); M3 = np.repeat(mi, 3)
for k in range(len(im)): q = M3 == k; ci[q] = px[k][U[q, 1], U[q, 0]]
lin = np.where(ci <= .04045, ci / 12.92, ((ci + .055) / 1.055) ** 2.4); vc = np.stack([np.bincount(tri.ravel(), lin[:, c], n) for c in range(3)], 1) / np.maximum(1, np.bincount(tri.ravel(), minlength=n))[:, None]
a_ = np.concatenate([tri[:, 0], tri[:, 1], tri[:, 2]]); b_ = np.concatenate([tri[:, 1], tri[:, 2], tri[:, 0]]); gr = np.maximum(1, np.bincount(a_, minlength=n) + np.bincount(b_, minlength=n))
def alisa(v, vezes):
    for _ in range(vezes): v = .3 * v + .7 * np.stack([(np.bincount(a_, v[b_, c], n) + np.bincount(b_, v[a_, c], n)) / gr for c in range(v.shape[1])], 1)
    return v
lis = alisa(vc.astype(np.float64), 60); q = co / UN; dorso = (np.abs(q[:, 0]) < 1.3) & (q[:, 1] > -1.25) & (q[:, 1] < .62) & (q[:, 2] > .55) & ((no[:, 2] > .25) | (no[:, 1] > .55)); L = lis @ np.array([.2126, .7152, .0722]); az = lis[:, 2] / np.maximum(1e-4, lis[:, 0])
J['dorso'] = {'pontos': int(dorso.sum()), 'faixas': []}
for lo, hi in ((0, 15), (15, 30), (30, 45), (45, 60), (60, 80)):
    ang = np.degrees(np.arccos(np.clip(no[:, 2], -1, 1))); m = dorso & (ang >= lo) & (ang < hi)
    if m.sum() > 50: J['dorso']['faixas'].append(dict(inclinacao=[lo, hi], brilho=round(float(np.median(L[m])), 4), azul_sobre_vermelho=round(float(np.median(az[m])), 3), pontos=int(m.sum())))
J['estourado'] = {'parte_dos_pontos_acima_de_250': round(float((ci.min(1) > .98).mean()), 4), 'parte_preta_sem_foto': round(float((ci.max(1) < .02).mean()), 4)}
json.dump(J, open(os.environ['SAIDA'] + '/medidas.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(J, ensure_ascii=False, indent=1))
for v in VISTAS:
    for g in (-90, -45, 0, 45, 90):
        a, b = (le(f'{S}/luz_{v}_{t}_{g}.exr') for t in ('scan', 'cinza')); r = np.where(b.max(-1, keepdims=True) > .02, a / np.maximum(b, .012) * .35, 0)
        for t, z in (('scan', a), ('cinza', b), ('conta', r)):
            z = np.clip(z, 0, 1) ** (1 / 2.2); i = bpy.data.images.new('t', z.shape[1], z.shape[0]); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(np.concatenate([z, np.ones_like(z[..., :1])], -1).astype(np.float32).ravel()); i.file_format = 'PNG'; i.filepath_raw = f'{S}/luz_{v}_{t}_{g}.png'; i.save(); bpy.data.images.remove(i)
