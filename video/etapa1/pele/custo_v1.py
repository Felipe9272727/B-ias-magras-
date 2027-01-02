"""Custo no bicho vestido, em pé: mesma foto, mesma máquina, amostra fixa. custo_v1.py -- <pele_krav.blend> <esqueleto.json> <vistas>  (cru = a foto do escaneamento em material simples)"""
import bpy, sys, os, time
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.environ['PH'])
import pele, cena, krav, pose as po
ARQ, JES, VI = sys.argv[sys.argv.index('--') + 1:][:3]; esq = krav.le_esqueleto(JES); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_denoising = False; c.use_adaptive_sampling = False; c.max_bounces = 6; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; r.resolution_x, r.resolution_y = 960, 540
P = krav.carrega(ARQ, 'perto'); M = po.corpo(esq['corpo_na_pose']['descanso']); W = krav.mundo(esq, esq['poses']['descanso'], M); krav.posa(P, W, esq); cena.areia(0.); cena.luz('baixo', -50)
VISTAS = dict(quarto=(np.array((0, -6, -8)) / 1000 + M[:3, 3], (.55, -1, .38), 210), pinca=(krav.leva_ponto(W['pinca_E_palma'], esq['pecas']['pinca_E_palma']['pivo']), (1, -.6, .2), 60), bando=(np.array((0, 0, -8)) / 1000 + M[:3, 3], (.3, -1, .5), 600))
def tempo(nome):
    T = []
    for a in (4, 20): c.samples = a; t = time.time(); bpy.ops.render.render(write_still=False); T.append(time.time() - t)
    k = (T[1] - T[0]) / 16; print('CUSTO', nome, 'por amostra', round(k, 2), 's, fixo', round(T[0] - 4 * k, 1), 's', flush=True); return k
def cru(im):
    if 'cru' in bpy.data.materials: return bpy.data.materials['cru']
    m = bpy.data.materials.new('cru'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); return m
for v in VI.split(','):
    al, de, larg = VISTAS[v]; cena.camera(Vector(al), Vector(de), larg / 1000, 100, 11); pele.lente(sc); R = {}
    for nivel, pen in (('perto', 'todas'), ('foto', 'todas'), ('foto', 'frente'), ('foto', None), ('cru', None)):
        fora = pele.krav_casca(P, 0, 0., 0., .35, 1., nivel='perto' if nivel == 'cru' else nivel, penugens=pen); chave = nivel if nivel == 'cru' or pen == 'todas' else f'{nivel}_{pen}'
        if nivel == 'cru':
            for o in P.values():
                for k in o.material_slots:
                    m = k.material
                    if m and m.name.startswith('krav_casca_'): x = cru(pele.imagem_do(m)); k.link = 'OBJECT'; k.material = x
            [bpy.data.objects.remove(x) for x in fora]; fora = []
        R[chave] = tempo(v + '_' + chave); [bpy.data.objects.remove(x) for x in fora]
    print('CUSTO', v, 'perto/cru', round(R['perto'] / R['cru'], 2), 'foto/cru', round(R['foto'] / R['cru'], 2), 'perto/foto', round(R['perto'] / R['foto'], 2), 'cerda em todas pesa', round(R['foto'] / R['foto_None'] - 1, 3), 'só na frente', round(R['foto_frente'] / R['foto_None'] - 1, 3), flush=True)
