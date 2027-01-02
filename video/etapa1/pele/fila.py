"""Os oito do bando na mesma foto: uma malha só, oito sementes. fila.py <largura> <altura> <amostras> <luz> <azimute> [clareza]"""
import bpy, sys, os, math, time
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pele, bruto as B, cena
W, H, AM, LUZ, AZ, *R = sys.argv[sys.argv.index('--') + 1:]; cl = float(R[0]) if R else 0.
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.sample_clamp_indirect = 4; c.max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; c.samples = int(AM); r.resolution_x, r.resolution_y = int(W), int(H)
P = B.carrega(); o = P['krav']; pts = []
def pontas(s): pts.extend(B.pontas(s)); return pts
pele.prepara(P, B.regiao, pontas, cima=B.gira((0, .45, .89)), palma=B.PALMA); giro = Matrix.Rotation(math.radians(B.INCLINA), 4, 'X'); pz = min((giro @ Vector(p)).z for p, _, de in pts); rg = np.random.default_rng(4)
for k in range(8):
    q = o if k == 0 else o.copy()
    if k: sc.collection.objects.link(q)
    lin, col = divmod(k, 4); q.matrix_world = Matrix.Translation(((col - 1.5) * .232 + (lin - .5) * .07, lin * .225, 0)) @ Matrix.Rotation(math.radians(float(rg.uniform(-24, 24))), 4, 'Z') @ giro; t = time.time(); pele.krav_casca([q], k, clareza=min(1., cl * float(rg.uniform(.7, 1.2))), espiral=1. if k == 0 else 0., cerda=1); print('BICHO', k, {a: (round(b, 2) if not hasattr(b, '__len__') else [round(x, 2) for x in b]) for a, b in pele.sorteio(k).items()}, round(time.time() - t, 1), 's', flush=True)
cena.areia(pz + .0008); cena.luz(LUZ, float(AZ)); cena.camera(Vector((.0, .125, pz + .045)), Vector((.0, -1, .80)), 1.02, 85, 11); pele.lente(sc); bpy.context.view_layer.update(); r.filepath = f"{os.environ['SAIDA']}/fila.png"; t = time.time(); bpy.ops.render.render(write_still=True); print('TEMPO fila', round(time.time() - t, 1), 's', W, H, AM, flush=True)
