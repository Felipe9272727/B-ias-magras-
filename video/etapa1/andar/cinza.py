"""Prova em cinza do andar, dentro do Blender: bicho de argila, areia quadriculada de 1 cm, câmera parada, 60 quadros por segundo com desfoque de meio quadro.
    blender -b -P cinza.py -- <andar.npz> <esqueleto.json> <pasta do chao.py> <vista lado|frente|cima|filme> <pasta dos quadros> [t0 t1] [motor CY|WB] [largura] [corpo.blend peso]
O corpo sai do esqueleto (linha do meio e raios medidos na malha real); com corpo.blend usa as peças de verdade do bloco CORPO."""
import json, math, os, sys
import bpy, mathutils
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import passos, planos
ar = sys.argv[sys.argv.index('--') + 1:]
arq, esqj, chao_dir, vista, pasta = ar[:5]
t0, t1 = float(ar[5]), float(ar[6])
motor, larg = (ar[7] if len(ar) > 7 else 'CY'), int(ar[8]) if len(ar) > 8 else 960
corpo = ar[9:11] if len(ar) > 10 else None
sys.path.insert(0, chao_dir)
import chao
z = np.load(arq, allow_pickle=False)
inf = json.loads(str(z['info']))
if inf['chao'] == 'praia':                                                    # a demo: chão e câmeras do bloco PRAIA
    sys.path.insert(0, os.environ['PRAIA'])
    import costa, praia_cam
    chao_altura = costa.altura
else:
    chao.usa(inf['chao'] or 'plano')
    chao_altura = chao.altura
esq, nomes, M, qps = passos.Esqueleto(esqj), [str(n) for n in z['pecas']], z['mundo'].astype(float), float(z['qps'])

bpy.ops.wm.read_factory_settings(use_empty=True)
c = bpy.context.scene


# ------------------------------------------------------------------ material
def argila(nome, cor, rug=.75):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (*cor, 1), rug
    m.diffuse_color = (*cor, 1)
    return m


TOM = dict(pata=argila('pata', (.40, .385, .36)), pinca=argila('pinca', (.43, .41, .385)), corpo=argila('corpo', (.36, .345, .325)), olho=argila('olho', (.012, .012, .012), .15),
           boca=argila('boca', (.36, .345, .32)), trouxa=argila('trouxa', (.085, .095, .035), .6), haste=argila('haste', (.52, .47, .40)))


def areia():
    """cinza liso com riscos finos a cada 1 cm: o risco mostra na hora se a pata escorrega"""
    m = argila('areia', (.19, .19, .195), .95)
    t, l = m.node_tree.nodes, m.node_tree.links
    g = t.new('ShaderNodeNewGeometry')
    x = t.new('ShaderNodeSeparateXYZ')
    l.new(g.outputs['Position'], x.inputs[0])
    def risco(s, passo, meia):
        a = t.new('ShaderNodeMath'); a.operation = 'PINGPONG'; a.inputs[1].default_value = passo / 2
        l.new(s, a.inputs[0])
        b = t.new('ShaderNodeMath'); b.operation = 'LESS_THAN'; b.inputs[1].default_value = meia
        l.new(a.outputs[0], b.inputs[0])
        return b.outputs[0]
    def soma(a, b, op='MAXIMUM'):
        n = t.new('ShaderNodeMath'); n.operation = op
        l.new(a, n.inputs[0]); l.new(b, n.inputs[1])
        return n.outputs[0]
    fino = soma(risco(x.outputs[0], .01, .00022), risco(x.outputs[1], .01, .00022))
    grosso = soma(risco(x.outputs[0], .05, .00045), risco(x.outputs[1], .05, .00045))
    mx = t.new('ShaderNodeMixRGB'); mx.inputs[1].default_value = (.19, .19, .195, 1); mx.inputs[2].default_value = (.125, .125, .13, 1)
    l.new(fino, mx.inputs[0])
    m2 = t.new('ShaderNodeMixRGB'); m2.inputs[2].default_value = (.07, .07, .08, 1)
    l.new(grosso, m2.inputs[0]); l.new(mx.outputs[0], m2.inputs[1])
    l.new(m2.outputs[0], t['Principled BSDF'].inputs['Base Color'])
    return m


# ------------------------------------------------------------------ formas
def malha(nome, V, F, mat, pai_piv=(0, 0, 0)):
    me = bpy.data.meshes.new(nome)
    me.from_pydata((np.asarray(V, float) - np.asarray(pai_piv, float)).tolist(), [], [list(map(int, f)) for f in F])
    me.materials.append(mat)
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    me.update()
    o = bpy.data.objects.new(nome, me)
    c.collection.objects.link(o)
    return o


def tubo(C, ra, rb, n, lados=18, tampa=True):
    """malha em volta de uma linha; ra = raio no plano da pata, rb = raio atravessado, n = direção atravessada"""
    C, ra, rb = np.asarray(C, float), np.asarray(ra, float), np.asarray(rb, float)
    T = passos.unit(np.gradient(C, axis=0))
    if tampa:
        a, b = T[0] * ra[0] * .6, T[-1] * ra[-1] * .6
        C = np.vstack([C[0] - a, C[0] - a * .62, C, C[-1] + b * .62, C[-1] + b])
        ra, rb, T = np.r_[ra[0] * .05, ra[0] * .72, ra, ra[-1] * .72, ra[-1] * .05], np.r_[rb[0] * .05, rb[0] * .72, rb, rb[-1] * .72, rb[-1] * .05], np.vstack([T[0], T[0], T, T[-1], T[-1]])
    n = np.broadcast_to(np.asarray(n, float), T.shape)
    e1 = passos.unit(np.cross(n, T))
    e2 = np.cross(T, e1)
    a = np.linspace(0, 2 * np.pi, lados, False)
    V = C[:, None] + (ra[:, None] * np.cos(a))[..., None] * e1[:, None] + (rb[:, None] * np.sin(a))[..., None] * e2[:, None]
    k, m = len(C), lados
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(k - 1) for j in range(m)]
    return V.reshape(-1, 3), F


def bolao(E, r, exp=(.55, .8), nu=40, nv=24):
    """superelipsoide: E = eixos (3 x 3, linhas), r = meias medidas"""
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, nu, False), np.linspace(-np.pi / 2, np.pi / 2, nv))
    p = lambda x, e: np.sign(x) * np.abs(x) ** e
    q = np.stack([r[0] * p(np.cos(v), exp[0]) * p(np.cos(u), exp[1]), r[1] * p(np.cos(v), exp[0]) * p(np.sin(u), exp[1]), r[2] * p(np.sin(v), exp[0])], -1)
    F = [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu)]
    return q.reshape(-1, 3) @ np.asarray(E, float), F


def junta_malhas(*ps):
    V, F, b = [], [], 0
    for v, f in ps:
        V.append(v)
        F += [[i + b for i in q] for q in f]
        b += len(v)
    return np.vstack(V), F


def casco():
    """casca larga na frente e estreita atrás, teto quase chato, cara em pé e barriga que sobe para trás"""
    V, F = bolao(np.eye(3), (.040, .031, 1.), (.5, .72), 64, 32)
    zz = V[:, 2].copy()
    V[:, 2] = np.where(zz > 0, zz * .0125, zz * .0245)
    atras = np.clip(V[:, 1] / .031, 0, 1)
    V[:, 0] *= 1 - .24 * atras ** 1.5
    V[:, 2] = np.where(zz < 0, V[:, 2] * (1 - .42 * atras), V[:, 2] * (1 - .30 * atras ** 2))
    fundo = np.clip(-zz, 0, 1)
    V[:, 0] *= 1 - .22 * fundo ** 1.4
    V[:, 1] = np.where(V[:, 1] < 0, V[:, 1] * (1 - .10 * fundo), V[:, 1])
    V[:, 1] += .001
    return V, F


def pinca_palma(l):
    p, d = esq.p[f'pinca_{l}_palma'], esq.p[f'pinca_{l}_dedo']
    pa, g, td = [np.array(q, float) for q in (p['pivo'], d['pivo'], d['ponta'])]
    tf = 2 * passos.pega(esq, l) - td
    u = passos.unit(tf - pa)
    w = passos.unit((g - pa) - ((g - pa) @ u) * u)
    n = np.cross(u, w)
    V, F = bolao(np.stack([u, w, n]), (.0225, .0150, .0088), (.75, .85))
    meio = pa + .0200 * u + .0035 * w
    base = meio + .0165 * u - .0075 * w
    s = np.linspace(0, 1, 14)[:, None]
    arco = base + (tf - base) * s - w * .0030 * np.sin(np.pi * s)
    dedo = tubo(arco, np.interp(s[:, 0], [0, .25, .8, 1], [.0072, .0056, .0026, .0008]), np.interp(s[:, 0], [0, .3, .8, 1], [.0060, .0042, .0020, .0007]), n)
    return junta_malhas((V + meio, F), dedo)


def pinca_dedo(l):
    d, p = esq.p[f'pinca_{l}_dedo'], esq.p[f'pinca_{l}_palma']
    g, td, tf = np.array(d['pivo'], float), np.array(d['ponta'], float), 2 * passos.pega(esq, l) - np.array(d['ponta'], float)
    n = passos.unit(np.array(d['eixos'][0], float))
    fora = passos.unit(np.cross(n, td - g))
    if fora @ (tf - td) > 0:
        fora = -fora
    s = np.linspace(0, 1, 16)[:, None]
    arco = g + (td - g) * s + fora * .0042 * np.sin(np.pi * s ** .9) - fora * .0025 * (1 - s)
    return tubo(arco, np.interp(s[:, 0], [0, .2, .8, 1], [.0052, .0056, .0026, .0008]), np.interp(s[:, 0], [0, .3, .8, 1], [.0050, .0042, .0019, .0007]), n)


def peca(n):
    p, t = esq.p[n], n.split('_')[0]
    piv, fim = np.array(p['pivo'], float), np.array(p.get('fim', p['pivo']), float)
    if n == 'corpo':
        return casco(), 'corpo'
    if 'perfil' in p:
        q = np.array(p['perfil'])
        return tubo(q[:, :3], q[:, 3], q[:, 4], p['plano']), 'pata'
    if n.startswith('pinca') and n.endswith('palma'):
        return pinca_palma(n.split('_')[1]), 'pinca'
    if n.startswith('pinca') and n.endswith('dedo'):
        return pinca_dedo(n.split('_')[1]), 'pinca'
    if n.startswith('pata') and np.linalg.norm(fim - piv) < .004:
        fim = piv + passos.unit(fim - piv) * .004
    r = p.get('raio', .004)
    d = fim - piv
    lado = passos.unit(np.cross(d, [0.31, .77, .55]))
    s = np.linspace(0, 1, 7)[:, None]
    V, F = tubo(piv + d * s, np.full(7, r), np.full(7, r * (.85 if t == 'pinca' else .9)), lado)
    if t == 'olho':
        b = bolao(np.stack([lado, np.cross(passos.unit(d), lado), passos.unit(d)]), (.0031, .0031, .0046), (1, 1), 24, 14)
        return (V, F), 'haste', (b[0] + fim, b[1])
    return (V, F), 'pinca' if t == 'pinca' else 'boca' if t in ('boca', 'abdome') else 'pata'


obj = {}
if corpo:
    sys.path.insert(0, os.path.join(AQUI, '..', 'corpo'))
    import krav
    obj = krav.carrega(corpo[0], corpo[1])
    for o in obj.values():
        if len(ar) > 11 and ar[11] == 'argila':
            o.data.materials.clear()
            o.data.materials.append(TOM['pinca' if o.name.startswith('pinca') else 'pata' if o.name.startswith('pata') else 'olho' if 'olho' in o.name else 'corpo'])
else:
    for n in esq.nomes:
        r = peca(n)
        (V, F), tom = r[0], r[1]
        o = malha(n, V, F, TOM[tom], esq.p[n]['pivo'])
        if len(r) > 2:
            k = len(o.data.polygons)
            V2, F2 = junta_malhas((V, F), r[2])
            bpy.data.objects.remove(o)
            o = malha(n, V2, F2, TOM[tom], esq.p[n]['pivo'])
            o.data.materials.append(TOM['olho'])
            o.data.polygons.foreach_set('material_index', [0] * k + [1] * (len(o.data.polygons) - k))
        obj[n] = o
for o, e in inf['objetos'].items():
    import trouxa
    V, F = trouxa.monta()[:2]                                               # a provisão de verdade, feita pelo CHÃO
    obj[o] = malha(o, V, F, TOM['trouxa'])

# ------------------------------------------------------------------ movimento: uma chave por quadro, em linha reta entre elas
N = len(M)
quadros = np.arange(N, dtype=float)
for n, o in obj.items():
    if n not in nomes:
        print('SEM MOVIMENTO', n, flush=True)
        continue
    W, Q, ant = M[:, nomes.index(n)], np.zeros((N, 4)), None
    for k in range(N):
        q = mathutils.Matrix(W[k, :3, :3].tolist()).to_quaternion()
        if ant is not None and q.dot(ant) < 0:
            q.negate()
        Q[k], ant = q[:], q
    o.rotation_mode = 'QUATERNION'
    ac = bpy.data.actions.new('a_' + n)
    o.animation_data_create().action = ac
    for cam_, D in (('location', W[:, :3, 3]), ('rotation_quaternion', Q)):
        for e in range(D.shape[1]):
            fc = ac.fcurves.new(cam_, index=e)
            fc.keyframe_points.add(N)
            fc.keyframe_points.foreach_set('co', np.stack([quadros, D[:, e]], 1).astype(np.float32).ravel())
            fc.keyframe_points.foreach_set('interpolation', np.full(N, 1, np.int32))
            fc.update()

# ------------------------------------------------------------------ chão, luz, câmera
pl = dict(camera=dict(lado=(0., .05, .4, 0.)), trilho='parado') if inf['chao'] == 'praia' else planos.plano(inf['plano'])
a, b, lg = pl['camera']['lado' if vista == 'filme' else vista][:3]
tr = np.zeros((N, 2)) if inf['chao'] == 'praia' else planos.trilho(pl, z['corpo'].astype(float), quadros / qps, max(t0, .3), min(t1, N / qps - .2))
cx = 0. if vista == 'frente' else a
if vista == 'filme':
    cx, tr = .10, np.array([[-.45, 0], [.45, 0]])
xs, ys = np.arange(cx + tr[:, 0].min() - .5, cx + tr[:, 0].max() + .5, .0025), np.arange(-.42, 1.6001 if vista == 'filme' else .8001, .0025)
if inf['chao'] == 'praia':
    xs, ys = np.arange(-.9, 1.1, .003), np.arange(.15, 2.2, .003)
X, Y = np.meshgrid(xs, ys)
Zc = chao_altura(X, Y)
nx, ny = len(xs), len(ys)
i, j = np.meshgrid(np.arange(ny - 1), np.arange(nx - 1), indexing='ij')
k = (i * nx + j).ravel()
me = bpy.data.meshes.new('chao')
me.vertices.add(nx * ny)
me.vertices.foreach_set('co', np.stack([X, Y, Zc], -1).astype(np.float32).ravel())
f = np.stack([k, k + 1, k + nx + 1, k + nx], 1).astype(np.int32)
me.loops.add(f.size)
me.loops.foreach_set('vertex_index', f.ravel())
me.polygons.add(len(f))
me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32))
me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
me.update(calc_edges=True)
me.materials.append(areia())
c.collection.objects.link(bpy.data.objects.new('chao', me))
vivo = None
areia_viva = os.path.join(chao_dir, 'reacao_altura.npz')                        # a areia que o CHÃO simulou com o mesmo gesto
if inf['chao'] == 'A' and os.path.exists(areia_viva):
    import puxa
    chao.usa_mapa(np.load(areia_viva))
    me.update()
    Vz = np.stack([X, Y, Zc], -1).astype(np.float32).reshape(-1, 3)
    x0_, y0_, _, x1_, y1_, _ = chao._mapa['caixa']
    perto = np.flatnonzero((Vz[:, 0] > x0_) & (Vz[:, 0] < x1_) & (Vz[:, 1] > y0_) & (Vz[:, 1] < y1_))
    px, py = Vz[perto, 0].astype(float), Vz[perto, 1].astype(float)
    fim_mapa = float(chao._mapa['t0']) + (len(chao._mapa['muda']) - 1) / float(chao._mapa['mapa_qps'] if 'mapa_qps' in chao._mapa else chao._mapa['qps'])

    def vivo(t):
        return chao.altura(px, py, min(t, fim_mapa))

w = bpy.data.worlds.new('m')
c.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .66, .72, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .75
s = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN'))
c.collection.objects.link(s)
s.data.energy, s.data.angle = 3.2, math.radians(4)
s.rotation_mode = 'QUATERNION'
s.rotation_quaternion = mathutils.Vector((-.62, .55, -.80)).to_track_quat('-Z', 'Y')
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
c.collection.objects.link(cam)
c.camera = cam
d = lg * 1.95
if vista == 'lado':
    alvo, olho = (a, pl['camera'][vista][3], b), (a, pl['camera'][vista][3] - d, b + d * .16)
elif vista == 'frente':
    alvo, olho = (0., a, b), (-d, a - d * .10, b + d * .16)
else:
    alvo, olho = (a, b, 0.), (a, b - d * .02, d)
if vista == 'filme':                                                         # as câmeras do bloco LUZ, plano por plano, com corte seco
    sys.path.insert(0, os.path.join(chao_dir, '..', 'luz'))
    if inf['chao'] == 'praia':
        import types
        cameras_a, contas, anda = praia_cam, types.SimpleNamespace(SENSOR=praia_cam.roteiro.SENSOR), None
    else:
        import cameras_a, contas
        if os.environ.get('CAMERAS') == 'prova':
            import cam_prova as cameras_a
        anda = contas.caminho(dict(pecas=nomes, mundo=M, qps=qps))
    cam.data.sensor_width, cam.rotation_mode, ant = contas.SENSOR, 'QUATERNION', None
    for k in range(N):
        nome = next(n for n, a_, b_ in cameras_a.PLANOS if k / qps < b_ or b_ >= cameras_a.PLANOS[-1][2])
        q = cameras_a.camera(nome, k / qps, anda)
        cam.location, cam.data.lens = q['pos'], q['mm']
        g = (mathutils.Vector(q['alvo']) - mathutils.Vector(q['pos'])).to_track_quat('-Z', 'Y')
        cam.rotation_quaternion = -g if ant is not None and nome == ant[0] and g.dot(ant[1]) < 0 else g
        for quando in ((k - .5, k) if ant is not None and nome != ant[0] else (k,)):       # no corte a câmera nova já está lá antes do desfoque começar
            cam.keyframe_insert('location', frame=quando)
            cam.keyframe_insert('rotation_quaternion', frame=quando)
            cam.data.keyframe_insert('lens', frame=quando)
        ant = (nome, cam.rotation_quaternion.copy())
    cortes = [int(np.ceil(a_ * qps - 1e-6)) for n, a_, b_ in cameras_a.PLANOS]
    for ac in (cam.animation_data.action, cam.data.animation_data.action):
        for fc in ac.fcurves:
            for q in fc.keyframe_points:
                q.interpolation = 'CONSTANT' if any(abs(q.co[0] - (x - 1)) < .01 for x in cortes) else 'LINEAR'
else:
    cam.location = olho
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = (mathutils.Vector(alvo) - mathutils.Vector(olho)).to_track_quat('-Z', 'Y')
    cam.data.sensor_width, cam.data.lens = 36, 36 * 1.95
    if tr.any():                                                                # trilho reto: a câmera anda em linha reta, o quadriculado fica no mundo
        for k in (range(N) if pl['trilho'] == 'segue' else (0, N - 1)):
            cam.location = mathutils.Vector(olho) + mathutils.Vector((tr[k, 0], 0, tr[k, 1] if vista != 'cima' else 0))
            cam.keyframe_insert('location', frame=k)
        for fc in cam.animation_data.action.fcurves:
            for q in fc.keyframe_points:
                q.interpolation = 'LINEAR'
cam.data.clip_start, cam.data.clip_end = .01, 20

r = c.render
r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = larg, larg * 9 // 16, 100, int(qps)
r.image_settings.file_format, r.image_settings.quality = 'JPEG', 93
c.view_settings.view_transform = 'Standard'
if motor == 'CY':
    r.engine = 'CYCLES'
    y = c.cycles
    y.device, y.samples, y.use_adaptive_sampling, y.adaptive_threshold = 'CPU', 20, True, .05
    y.use_denoising, y.denoiser = True, 'OPENIMAGEDENOISE'
    y.max_bounces, y.diffuse_bounces, y.glossy_bounces, y.transmission_bounces = 2, 2, 1, 0
    y.caustics_reflective = y.caustics_refractive = False
    r.use_persistent_data = True
    r.use_motion_blur, r.motion_blur_shutter = True, .5
else:
    r.engine = 'BLENDER_WORKBENCH'
    h = c.display.shading
    h.light, h.color_type, h.show_shadows, h.shadow_intensity, h.show_cavity, h.cavity_type = 'STUDIO', 'MATERIAL', True, .45, True, 'BOTH'
    c.display.light_direction = (.5, -.45, .74)
    c.display.render_aa = '8'
os.makedirs(pasta, exist_ok=True)
import time
T = time.time()
ks = range(int(round(t0 * qps)), min(N - 1, int(round(t1 * qps))) + 1)
if os.environ.get('HORAS'):
    ks = [int(round(float(h) * qps)) for h in os.environ['HORAS'].split()]
for k in ks:
    c.frame_set(k)
    if vivo is not None and k / qps > 9.4:
        Vz[perto, 2] = vivo(k / qps)
        me.vertices.foreach_set('co', Vz.ravel())
        me.update()
    r.filepath = f'{pasta}/{k:05d}.jpg'
    bpy.ops.render.render(write_still=True)
print('QUADROS', len(ks), 'segundos por quadro %.2f' % ((time.time() - T) / max(1, len(ks))), flush=True)
