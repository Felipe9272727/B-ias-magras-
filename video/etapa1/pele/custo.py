"""Quanto custa a pele: mesma foto, mesma máquina, amostra fixa. custo.py <vista> [partes...]
partes tira um pedaço do material por vez, para saber o que pesa"""
import bpy, sys, os, math, time
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pele, bruto as B, cena
ARG = sys.argv[sys.argv.index('--') + 1:]; VISTA = dict(marca=((2.84, -.74, .25), (1, -.25, .12), 46), alto=((.1, 0, .1), (.35, -1, .95), 235), casco=((.55, -.62, 1.50), (.25, -.75, 1.0), 42))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_denoising = False; c.use_adaptive_sampling = False; c.samples = 16; c.max_bounces = 6; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; r.resolution_x, r.resolution_y = 960, 540
P = B.carrega(); o = P['krav']; pts = []
def pontas(s): pts.extend(B.pontas(s)); return pts
pele.prepara(P, B.regiao, pontas, cima=B.gira((0, .45, .89)), palma=B.PALMA); giro = Matrix.Rotation(math.radians(B.INCLINA), 4, 'X'); o.matrix_world = giro; pz = min((giro @ Vector(p)).z for p, _, de in pts); cena.areia(pz + .0008); cena.luz('baixo', -25); LIMPA = list(o.data.materials)
def tempo(nome):
    """segundos por amostra (o que cresce com a qualidade) e a parte fixa (montar a cena)"""
    T = []
    for a in (4, 20): c.samples = a; t = time.time(); bpy.ops.render.render(write_still=False); T.append(time.time() - t)
    k = (T[1] - T[0]) / 16; print('CUSTO', nome, 'por amostra', round(k, 2), 's, fixo', round(T[0] - 4 * k, 1), 's', flush=True); return k
def corta(que):
    """tira um pedaço do material e devolve como desfazer: refaz do zero"""
    for m in [m for m in bpy.data.materials if m.name.startswith('krav_casca_')]:
        nt = m.node_tree; pr = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        def solta(nome, v=None):
            s = pr.inputs[nome]; [nt.links.remove(l) for l in list(s.links)]
            if v is not None: s.default_value = v
        if que == 'sem_relevo': solta('Normal'); solta('Coat Normal')
        if que == 'sem_verniz': solta('Coat Weight', 0.)
        if que == 'sem_sss': solta('Subsurface Weight', 0.)
        if que in ('sem_ruido', 'sem_objeto', 'sem_ponto'):
            for n in list(nt.nodes):
                if que == 'sem_ruido' and n.type in ('TEX_NOISE', 'TEX_VORONOI') or que == 'sem_objeto' and n.type == 'ATTRIBUTE' and n.attribute_type == 'INSTANCER' or que == 'sem_ponto' and n.type == 'ATTRIBUTE' and n.attribute_type == 'GEOMETRY':
                    for s in n.outputs:
                        for l in list(s.links):
                            e = l.to_socket; nt.links.remove(l)
                            if hasattr(e, 'default_value'): e.default_value = (.5,) * len(e.default_value) if hasattr(e.default_value, '__len__') else .5
for v in ARG[0].split(','):
    al, de, larg = VISTA[v]; cena.camera(giro @ Vector(B.leva(al)), giro.to_3x3() @ Vector(B.gira(de)), larg / 1000, 100, 22); pele.lente(sc)
    for i, m in enumerate(LIMPA): o.data.materials[i] = m
    base = tempo(v + '_cru'); fora = pele.krav_casca(P, 0, 0., 0., .35, 1.); cheio = tempo(v + '_pele'); print('CUSTO', v, 'pele / cru =', round(cheio / base, 2), flush=True)
    [setattr(x, 'hide_render', True) for x in fora]; tempo(v + '_sem_miudeza'); [bpy.data.objects.remove(x) for x in fora]
    for que in ARG[1:]:
        for i, m in enumerate(LIMPA): o.data.materials[i] = m
        for m in [m for m in bpy.data.materials if m.name.startswith('krav_casca_')]: bpy.data.materials.remove(m)
        pele.krav_casca(P, 0, 0., 0., 0., 1., cerda=None, grao_solto=False); corta(que); tempo(v + '_' + que)
    for m in [m for m in bpy.data.materials if m.name.startswith('krav_casca_')]: bpy.data.materials.remove(m)
