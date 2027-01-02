"""Prova em cinza dos planos da abertura (bloco LUZ, pasta ab), dentro do Blender: blender -b -P ab_cinza.py -- <pasta com ab_N.npz> <pasta ab da LUZ> <pasta dos blocos> <boneco.blend> <pasta dos quadros> <q0> <q1> [largura]
PLANO no ambiente. Bicho de argila, areia com risco de 1 cm, a câmera do plano."""
import math, os, sys, time
import bpy, mathutils
import numpy as np
ar = sys.argv[sys.argv.index('--') + 1:]; npz, AB, B, boneco, pasta = ar[:5]; q0, q1 = int(ar[5]), int(ar[6]); larg = int(ar[7]) if len(ar) > 7 else 960
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AB, B + '/praia', B + '/chao', os.path.join(AQUI, '..', 'corpo')]; PLANO = os.environ['PLANO']
import lugar as L; L.usa()
import costa as C, planos_ab as P, cameras_ab as K, krav
bpy.ops.wm.read_factory_settings(use_empty=True); c = bpy.context.scene


def argila(nome, cor, rug=.75):
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (*cor, 1), rug; return m


def areia():
    m = argila('areia', (.19, .19, .195), .95); t, l = m.node_tree.nodes, m.node_tree.links; x = t.new('ShaderNodeSeparateXYZ'); l.new(t.new('ShaderNodeNewGeometry').outputs['Position'], x.inputs[0])
    def mat(op, a, b=None, v=None):
        n = t.new('ShaderNodeMath'); n.operation = op; l.new(a, n.inputs[0])
        if b is not None: l.new(b, n.inputs[1])
        else: n.inputs[1].default_value = v
        return n.outputs[0]
    risco = lambda p, w: mat('MAXIMUM', *[mat('LESS_THAN', mat('PINGPONG', x.outputs[e], v=p / 2), v=w) for e in (0, 1)]); ant = None
    for s, cor in ((risco(.01, .0003), (.14, .14, .145, 1)), (risco(.05, .0006), (.08, .08, .09, 1))):
        n = t.new('ShaderNodeMixRGB'); n.inputs[1].default_value = (.19, .19, .195, 1); n.inputs[2].default_value = cor; l.new(s, n.inputs[0])
        if ant: l.new(ant, n.inputs[1])
        ant = n.outputs[0]
    l.new(ant, t['Principled BSDF'].inputs['Base Color']); return m


def malha(nome, V, F, mat):
    me = bpy.data.meshes.new(nome); V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True); me.materials.append(mat); o = bpy.data.objects.new(nome, me); c.collection.objects.link(o); return o


TOM = dict(pata=argila('pata', (.40, .385, .36)), pinca=argila('pinca', (.43, .41, .385)), corpo=argila('corpo', (.36, .345, .325)), olho=argila('olho', (.012, .012, .012), .15), concha=argila('concha', (.50, .30, .16)))
um = krav.carrega(boneco, 'perto'); BI = P.bichos(PLANO)
def prato():
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 25), np.linspace(.15, 1, 7)); k = (np.arange(6)[:, None] * 25 + np.arange(24)).ravel(); return np.stack([.021 * v * np.cos(u), .017 * v * np.sin(u), .008 * v ** 2], -1).reshape(-1, 3), np.stack([k, k + 1, k + 26, k + 25], 1)
for nome, o in um.items(): o.data.materials.clear(); o.data.materials.append(TOM['olho' if 'olho' in nome else nome.split('_')[0] if nome.startswith(('pata', 'pinca')) else 'corpo'])
for n in range(len(BI)):
    z = np.load(f'{npz}/ab_{n}.npz', allow_pickle=False); N, M = [str(x) for x in z['pecas']], z['mundo'].astype(float); obj = {}
    for nome, o in um.items():
        if n: q = o.copy(); q.animation_data_clear(); c.collection.objects.link(q); obj[nome] = q
        else: obj[nome] = o
    if 'concha' in N: obj['concha'] = malha('concha', *prato(), TOM['concha'])
    for nome, o in obj.items():
        if nome not in N: continue
        W, ant = M[:, N.index(nome)], None; Q = np.zeros((len(W), 4))
        for k in range(len(W)):
            q = mathutils.Matrix(W[k, :3, :3].tolist()).to_quaternion()
            if ant is not None and q.dot(ant) < 0: q.negate()
            Q[k], ant = q[:], q
        o.rotation_mode = 'QUATERNION'; ac = bpy.data.actions.new(f'a{n}_{nome}'); o.animation_data_create().action = ac; t = np.arange(len(W), dtype=float)
        for cam_, D in (('location', W[:, :3, 3]), ('rotation_quaternion', Q)):
            for e in range(D.shape[1]): fc = ac.fcurves.new(cam_, index=e); fc.keyframe_points.add(len(W)); fc.keyframe_points.foreach_set('co', np.stack([t, D[:, e]], 1).astype(np.float32).ravel()); fc.keyframe_points.foreach_set('interpolation', np.full(len(W), 1, np.int32)); fc.update()
RODA = PLANO.startswith('k3_ensina'); qual = PLANO[:2]; fx, fy, lado, passo = 0., 0., 1.1, .004
if RODA: fx, fy = L.CIMA
elif qual == 'k3': fx, fy, lado, passo = -.1, .6, 2.2, .006
g = np.arange(-lado, lado, passo); A_, B_ = np.meshgrid(fx + g, fy + g); X, Y = L.mundo(A_, B_, qual); Z = np.asarray(L.com_pedra(X, Y) if qual == 'k3' and not RODA else C.altura(X, Y), float); n = len(g); k = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([k, k + 1, k + n + 1, k + n], 1); mat = areia()
if qual == 'k3' and not RODA:
    V, Q = L.casca(); malha('toca', V, Q, mat); cx, cy = L.mundo(*(L.TOCA - L.M * .12)); Z = Z - .20 * (np.maximum(np.abs(X - cx), np.abs(Y - cy)) < .44)
malha('chao', np.stack([X, Y, Z], -1).reshape(-1, 3), F, mat)
if PLANO in P.CONCHA_NA_PEDRA: M = P.concha_na_pedra(L); V, Q = prato(); malha('concha_pedra', V @ M[:3, :3].T + M[:3, 3], Q, TOM['concha'])
w = bpy.data.worlds.new('m'); c.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .66, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
s = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); c.collection.objects.link(s); s.data.energy, s.data.angle = 3.2, math.radians(4); d = L.U * .75 + L.F * .25; s.rotation_mode = 'QUATERNION'; s.rotation_quaternion = mathutils.Vector((float(d[0]), float(d[1]), -.62)).to_track_quat('-Z', 'Y')      # o sol vem de a negativo
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); c.collection.objects.link(cam); c.camera = cam; cam.data.sensor_width, cam.rotation_mode = K.SENSOR, 'QUATERNION'; cam.data.clip_start, cam.data.clip_end = .01, 30
for k in range(q0, q1 + 1):
    q = K.camera(PLANO, k / 30.); cam.location, cam.data.lens = q['pos'], q['mm']; cam.rotation_quaternion = (mathutils.Vector(q['alvo']) - mathutils.Vector(q['pos'])).to_track_quat('-Z', 'Y'); cam.keyframe_insert('location', frame=k); cam.keyframe_insert('rotation_quaternion', frame=k); cam.data.keyframe_insert('lens', frame=k)
r = c.render; r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = larg, larg * 9 // 16, 100, 30; r.image_settings.file_format, r.image_settings.quality = 'JPEG', 92; c.view_settings.view_transform = 'Standard'; r.engine = 'CYCLES'
y = c.cycles; y.device, y.samples, y.use_adaptive_sampling, y.adaptive_threshold, y.use_denoising, y.denoiser = 'CPU', 12, True, .08, True, 'OPENIMAGEDENOISE'; y.max_bounces, y.diffuse_bounces, y.glossy_bounces, y.transmission_bounces = 1, 1, 1, 0; r.use_persistent_data = True; r.use_motion_blur, r.motion_blur_shutter = True, .5
os.makedirs(pasta, exist_ok=True); T = time.time()
for k in range(q0, q1 + 1): c.frame_set(k); r.filepath = f'{pasta}/{k:05d}.jpg'; bpy.ops.render.render(write_still=True)
print('QUADROS', q1 - q0 + 1, 'segundos por quadro %.2f' % ((time.time() - T) / (q1 - q0 + 1)), flush=True)
