"""Provas da pele. Cada argumento é uma foto: nome:chave=valor,chave=valor
chaves: vista, luz (baixo meiodia sombra dourado), az, clareza, molhado, areia, espiral, semente, res (1920x1080), am, larg (mm), f, cru (1 = material simples), ver (mostra um atributo em vez da casca)"""
import bpy, sys, os, math, time
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pele, bruto as B, cena
S = os.environ['SAIDA']; FOTOS = []
for a in sys.argv[sys.argv.index('--') + 1:]: n, _, r = a.partition(':'); FOTOS.append((n, dict(x.split('=') for x in r.split(',') if x)))
# vista: alvo e de onde se olha (eixo do arquivo escaneado), largura do quadro em mm, abertura
VISTAS = dict(quarto=((.05, -.1, -.1), (.42, -1, .42), 250, 11), alto=((.1, 0, .1), (.35, -1, .95), 235, 11), frente=((0, -.3, .1), (.08, -1, .18), 190, 11), lado=((1.2, 0, -.2), (1, -.45, .30), 220, 11), costas=((0, .2, .3), (-.45, 1, .75), 210, 11), cima=((0, .3, .8), (.1, -.35, 1), 230, 11),
              casco=((.55, -.62, 1.50), (.25, -.75, 1.0), 42, 32), rosto=((.35, -1.3, .95), (.12, -1, .16), 75, 32), palma=((2.84, -.78, .18), (1, -.38, .10), 52, 32), dedo=((2.45, -1.1, -.75), (1, -.7, .15), 40, 32), pata=((1.75, 1.9, -1.15), (.8, .55, .7), 60, 32), ponta=((.62, 2.5, -1.35), (.5, .6, .6), 26, 45), marca=((2.84, -.74, .25), (1, -.25, .12), 46, 32), longe=((1.0, 0, -.5), (1, -.55, .25), 620, 11))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.sample_clamp_indirect = 4; c.max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False; r.image_settings.file_format = 'PNG'
P = B.carrega(); o = P['krav']; t = time.time(); pts = []
def pontas(s): pts.extend(B.pontas(s)); return pts
pele.prepara(P, B.regiao, pontas, cima=B.gira((0, .45, .89)), palma=B.PALMA); print('PREPARO', round(time.time() - t, 1), 's', flush=True)
LIMPA = [m for m in o.data.materials]; luz_de = None; feitos = []; giro = Matrix.Rotation(math.radians(B.INCLINA), 4, 'X'); o.matrix_world = giro; bpy.context.view_layer.update()
pz = min((giro @ Vector(p)).z for p, _, de in pts); print('ponta mais baixa', round(pz * 1000, 1), 'mm'); cena.areia(pz + .0008); DIR = giro.to_3x3()
def mostra(nome):
    """material de conferência: a cor é o próprio atributo"""
    M = bpy.data.materials.new('ver'); M.use_nodes = True; nt = M.node_tree; nt.nodes.clear(); n = pele.Nos(nt); nome, _, canal = nome.partition('.'); a = n.atr(nome); e = n.novo('Emission'); n.poe(e.inputs[0], a.outputs[{'a': 'Alpha', 'f': 'Fac', 'v': 'Vector'}.get(canal, 'Color')]); q = n.novo('OutputMaterial'); n.poe(q.inputs[0], e.outputs[0]); return M
for nome, k in FOTOS:
    t = time.time(); [bpy.data.objects.remove(x) for x in feitos]; feitos = []; W, H = (int(v) for v in k.get('res', '960x540').split('x')); r.resolution_x, r.resolution_y = W, H; c.samples = int(k.get('am', 48)); chave = (k.get('luz', 'baixo'), float(k.get('az', -25)))
    if chave != luz_de:
        for x in ('sol', 'parede'):
            if x in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[x])
        cena.luz(*chave); luz_de = chave; visual = sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure
    alvo, de, larg, f = VISTAS[k.get('vista', 'quarto')]; larg = float(k.get('larg', larg)); cena.camera(giro @ Vector(B.leva(alvo)), DIR @ Vector(B.gira(de)), larg / 1000, float(k.get('lente', 100)), float(k.get('f', f))); pele.lente(sc); v = sc.view_settings; v.view_transform, v.look, v.exposure = visual; v.exposure += float(k.get('ev', 0))
    for i, m in enumerate(LIMPA): o.data.materials[i] = m
    if 'ver' in k:
        M = mostra(k['ver']); v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0
        for i in range(len(LIMPA)): o.data.materials[i] = M
    elif 'cru' not in k: feitos = pele.krav_casca(P, int(k.get('semente', 0)), float(k.get('clareza', 0)), float(k.get('molhado', 0)), float(k.get('areia', .35)), float(k.get('espiral', 1)), gota=float(k['gota']) if 'gota' in k else None)
    bpy.context.view_layer.update(); r.filepath = f'{S}/{nome}.png'; t1 = time.time(); bpy.ops.render.render(write_still=True); print('TEMPO', nome, 'monta', round(t1 - t, 1), 'render', round(time.time() - t1, 1), 's', W, H, c.samples, flush=True)
if os.environ.get('GUARDA'): bpy.ops.wm.save_as_mainfile(filepath=f"{os.environ['PH']}/{os.environ['GUARDA']}", compress=True)
