"""Os oito do bando na mesma foto: uma malha só, oito sementes, cada um numa pose. fila.py -- <pele_krav.blend> <esqueleto.json> <largura> <altura> <amostras> <luz> <azimute> [clareza]"""
import bpy, sys, os, math, time, json
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.environ['PH'])
import pele, cena, krav, pose as po
ARQ, JES, W, H, AM, LUZ, AZ, *R = sys.argv[sys.argv.index('--') + 1:]; cl = float(R[0]) if R else 0.; esq = krav.le_esqueleto(JES)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.sample_clamp_indirect = 4; c.max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; c.samples = int(AM); r.resolution_x, r.resolution_y = int(W), int(H)
P0 = krav.carrega(ARQ, 'perto'); rg = np.random.default_rng(4); B = [P0] + [pele.copia(P0) for _ in range(7)]
for k, P in enumerate(B):
    pose = ('descanso', 'alerta')[k % 2]; lin, col = divmod(k, 4); M = krav.leva(krav.gira((0, 0, 1), float(rg.uniform(-38, 38))), ((col - 1.5) * .235 + (lin - .5) * .08, lin * .215, 0)) @ po.corpo(esq['corpo_na_pose'][pose]); krav.posa(P, krav.mundo(esq, esq['poses'][pose], M), esq); pele.krav_casca(P, k, clareza=cl, espiral=1. if k == 0 else 0., cerda=1, nivel=R[1] if len(R) > 1 else 'perto'); print('BICHO', k, {a: b if not hasattr(b, '__len__') else [round(x, 2) for x in b] for a, b in pele.sorteio(k).items() if a in ('tom', 'pin', 'viva', 'claro', 'cracas')}, flush=True)
cena.areia(0.); cena.luz(LUZ, float(AZ)); LUZ == 'sombra' or cena.cartao(); cena.camera(Vector((0, .10, .012)), Vector((.05, -1, .85)), 1.0, 85, 16); pele.lente(sc); bpy.context.view_layer.update(); r.filepath = f"{os.environ['SAIDA']}/fila.png"; t = time.time(); bpy.ops.render.render(write_still=True); print('TEMPO fila', round(time.time() - t, 1), 's', W, H, AM, flush=True)
