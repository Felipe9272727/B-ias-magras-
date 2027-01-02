"""Provas da pele no corpo em peças, com o bicho em pé na pose do esqueleto. prova_v1.py -- <pele_krav.blend> <esqueleto.json> foto:chave=valor,...
chaves: vista (quarto lado alto costas frente casco longe marca dedo pata), pose, peso, luz, az, clareza, molhado, areia, espiral, semente, res, am, larg, lente, f, ev"""
import bpy, sys, os, math, time, json
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.environ['PH'])
import pele, bruto as B, cena, krav, pose as po
S = os.environ['SAIDA']; ARQ, JES, *R = sys.argv[sys.argv.index('--') + 1:]; esq = krav.le_esqueleto(JES); FOTOS = []
for a in R: n, _, r = a.partition(':'); FOTOS.append((n, dict(x.split('=') for x in r.split(',') if x)))
# alvo em milímetros a partir do meio do casco, de onde se olha, largura em mm, abertura
VISTAS = dict(quarto=((0, -6, -8), (.55, -1, .38), 210, 11), lado=((18, 0, -10), (1, -.55, .30), 190, 11), alto=((0, 0, -2), (.35, -1, .95), 200, 11), costas=((0, 4, -4), (-.5, 1, .75), 200, 11), frente=((0, -8, -8), (.06, -1, .16), 175, 11), casco=((8, -4, 8), (.25, -.75, 1.0), 42, 32), b2=((0, -4, -6), (.30, -1, .30), 290, 16), longe=((10, 0, 0), (1, -.6, .3), 600, 11))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.sample_clamp_indirect = 4; c.max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False
OB = {}; luz_de = None; feitos = []; AP = json.load(open(os.environ['PH'] + '/ajustes.json'))['alvos_prova']; GUARDA = {}
for nome, k in FOTOS:
    peso = k.get('peso', 'perto')
    for x in OB.values(): [setattr(o, 'hide_render', True) for o in x.values()]
    if peso not in OB: OB[peso] = krav.carrega(ARQ, peso)
    P = OB[peso]; [setattr(o, 'hide_render', False) for o in P.values()]; [bpy.data.objects.remove(x) for x in feitos]; pose = k.get('pose', 'descanso')
    if pose not in GUARDA:      # as poses de prova são achadas pelos alvos, na hora, com a conta do próprio CORPO
        if pose in esq['poses']: GUARDA[pose] = esq['poses'][pose], po.corpo(esq['corpo_na_pose'][pose])
        else: GUARDA[pose] = po.calcula(esq, {pose: AP[pose]})[0][pose], po.corpo(AP[pose]['corpo'])
    ang, M = GUARDA[pose]
    W = krav.mundo(esq, ang, M); krav.posa(P, W, esq); t = time.time(); feitos = pele.krav_casca(P, int(k.get('semente', 0)), float(k.get('clareza', 0)), float(k.get('molhado', 0)), float(k.get('areia', .35)), float(k.get('espiral', 1)), nivel=k.get('nivel', 'perto'))
    if 'chao' not in bpy.data.objects: cena.areia(.0)
    chave = (k.get('luz', 'baixo'), float(k.get('az', -50)))
    if chave != luz_de:
        for x in ('sol', 'parede'):
            if x in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[x])
        cena.luz(*chave); luz_de = chave; chave[0] == 'sombra' or cena.cartao(); expo = sc.view_settings.exposure
    r.resolution_x, r.resolution_y = (int(v) for v in k.get('res', '960x540').split('x')); c.samples = int(k.get('am', 48)); v = k.get('vista', 'quarto')
    if v in VISTAS: al, de, larg, f = VISTAS[v]; al = np.array(al) / 1000 + M[:3, 3]; de = np.array(de, float)
    elif v.startswith('j.'):    # junta de perto: j.<peça>, olhada de fora e de cima
        al = W[v[2:]][:3, :3] @ np.array(esq['pecas'][v[2:]]['pivo']) + W[v[2:]][:3, 3]; de = al - M[:3, 3]; de = de / np.linalg.norm(de) + np.array([float(x) for x in k.get('de', '0/-.35/.75').split('/')]); larg, f = 34, 32
    else:
        pc, p, d, larg, f = {'marca': ('pinca_E_palma', B.PALMA[0], B.gira((1, -.25, .12)), 46, 32), 'b3': ('pinca_E_palma', B.PALMA[0], (.42, -1, .22), 108, 32), 'dedo': ('pinca_E_palma', B.leva((2.45, -1.1, -.75)), B.gira((1, -.7, .15)), 40, 32), 'pata': ('pata_E2_propodo', esq['pecas']['pata_E2_dactilo']['pivo'], (.9, -.5, .4), 50, 32)}[v]; al = krav.leva_ponto(W[pc], p); de = W[pc][:3, :3] @ np.array(d) if v not in ('pata', 'b3') else np.array(d)
    sc.view_settings.exposure = expo + float(k.get('ev', 0)); cena.camera(Vector(al), Vector(de), float(k.get('larg', larg)) / 1000, float(k.get('lente', 100)), float(k.get('f', f))); pele.lente(sc); bpy.context.view_layer.update(); r.filepath = f'{S}/{nome}.png'; t1 = time.time(); bpy.ops.render.render(write_still=True); print('TEMPO', nome, 'monta', round(t1 - t, 1), 'render', round(time.time() - t1, 1), 's', r.resolution_x, r.resolution_y, c.samples, flush=True)
