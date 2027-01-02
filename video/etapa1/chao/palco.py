"""Palco das provas do chão: céu de verdade com o sol no lugar dele, exposição pelo cartão cinza e três lentes reais."""
import bpy, math, os, urllib.request
import numpy as np
from mathutils import Vector
import chao
from nos import Nos, material, fecha, objeto

CEU = 'syferfontein_18d_clear_puresky'          # Poly Haven, CC0: sol a 18 graus
LENTES = {      # alvo, distância, lado e altura da câmera em graus, milímetros (quadro de 36 mm), abertura
    'aberta': ((.050, .010, .012), .40, -4, 11, 35, 11),
    'media': ((.020, .008, .002), .20, -9, 17, 50, 11),
    'macro': ((.030, -.026, .000), .08, 12, 20, 60, 16),
    'cena': ((.004, .020, .012), .30, 0, 13, 35, 11),          # o mesmo quadro das metas C1 a C3
    'trouxa': ((.002, .000, .007), .13, 14, 36, 60, 13),
    'pisa': ((.071, .027, .003), .10, 10, 20, 60, 13),         # de perto, onde a pata do filme de prova pousa
    'cobre': ((-.016, .000, .000), .175, 10, 31, 50, 13),      # perto e de cima: a areia descendo sobre a trouxa
}
DETALHE = {'P1N': 'aberta', 'P2N': 'media', 'P4L': 'media', 'P4N': 'media', 'P3L': 'media', 'cena': 'aberta', 'P1': 'aberta', 'P3': 'media', 'P4': 'media', 'puxa': 'media', 'faixa': 'aberta', 'cima': 'aberta', 'rente': 'aberta', 'sobe': 'aberta', 'trouxa': 'media', 'cobre': 'media', 'pisa': 'macro', 'cor': 'media'}          # quanto detalhe de areia cada lente pede
PLANOS = {      # as câmeras da cena A do bloco LUZ (cameras_a.py): lugar, graus para baixo, graus para a esquerda, milímetros (Super 35), ponto nítido, abertura
    'P1': ((.082, -.160, .090), 15, 0, 15, (.10, .050, .035), 16),
    'P3': ((.004, -.257, .1265), 20, 0, 35, (.0, .012, .005), 16),
    'P4L': ((-.0404, -.2470, .1782), 31.0, -8.0, 35, (-.003, .012, .003), 16),      # fim do P4 no ramo da LUZ (7cd9556); usar lado=37, o sol a 225 graus
    'P1N': ((-.045, -.290, .130), 11., -30.3, 18, (.20, .02, .02), 16),      # começo do P1 da LUZ (4b5fc56); usar lado=15 expo=-.25
    'P2N': ((.170, -.227, .213), 31., 35., 28, (.025, .015, .022), 16),      # fim do P2 da LUZ (4b5fc56), com o bicho parado; usar lado=80 expo=.4
    'P4N': ((.2230, -.3682, .2315), 25., 28., 50, (-.003, .012, .006), 16),      # P4 da LUZ (4b5fc56), a 298 graus, no fim do avanço; usar lado=73 expo=.25
    'P3L': ((-.2478, -.1162, .2453), 40.0, -60.0, 35, (.003, .006, .006), 16),      # fim do P3 da LUZ; lado=-15
    'cima': ((.0, -.35, .55), 58, 0, 28, (.0, .0, .0), 11),      # de cima: a beira da caixa simulada não pode aparecer
    'rente': ((.03, -.34, .060), 9, 0, 24, (.0, .0, .0), 11),      # rente ao chão
    'sobe': ((.0, -1.1, 1.05), 27, 0, 24, (.0, 1.2, .0), 11),      # como na câmera que sobe
    'faixa': ((.0, -.30, .16), 7, 0, 24, (.0, 1.6, .0), 11),      # de 1 a 6 m, para conferir pedra, alga e capim
    'puxa': ((-.026, -.205, .135), 27, -5, 30, (-.01, .004, -.004), 11),      # P4 mais alta: a cova inteira e um pouco do horizonte
    'P4': ((-.034, -.226, .078), 11.5, -6, 24, (-.01, .012, .0), 8),
}


def baixa(nome, tam='2k'):
    arq = f"{os.environ.get('PH', '.')}/{nome}_{tam}.hdr"
    if not os.path.exists(arq):
        p = urllib.request.Request(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/{tam}/{nome}_{tam}.hdr', headers={"User-Agent": "chao-etapa1/1.0"})
        open(arq, 'wb').write(urllib.request.urlopen(p, timeout=120).read())
    return arq


def luz(cena, lado=70., pontos=2.4, forca=1., compensa=0.):
    """lado = graus entre o sol e a câmera, contados para a esquerda da imagem; pontos = quanto a sombra é mais escura"""
    w = cena.world = bpy.data.worlds.new('ceu'); w.use_nodes = True; w.node_tree.nodes.clear(); n = Nos(w.node_tree)
    im = bpy.data.images.load(baixa(CEU)); W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)[..., :3]
    lu = a @ np.array([.2126, .7152, .0722], np.float32); th = ((np.arange(H) + .5) / H - .5) * math.pi
    j0, i0 = np.unravel_index(lu.argmax(), lu.shape); alt = ((j0 + .5) / H - .5) * math.pi; az = math.pi - (i0 + .5) / W * 2 * math.pi
    ang = np.cos(th) * (math.pi / H) * (2 * math.pi / W) * np.maximum(np.sin(th), 0); ceu = float((np.minimum(lu, 6.) * ang[:, None]).sum()) * forca
    cor = a[max(0, j0 - 2):j0 + 3, max(0, i0 - 2):i0 + 3].reshape(-1, 3).mean(0); cor = .25 + .75 * cor / cor.max()
    c = cena.camera.matrix_world.to_3x3() @ Vector((0, 0, 1)); alvo = math.atan2(c.y, c.x) - math.radians(lado)
    mp = n.no('ShaderNodeMapping', n('ShaderNodeTexCoord')); mp.inputs['Rotation'].default_value = (0, 0, az - alvo)
    t = n.no('ShaderNodeTexEnvironment', mp.outputs[0]); t.image = im
    n.a.links.new(n('ShaderNodeBackground', n.vetor('MINIMUM', t.outputs[0], (6., 6., 6.)), forca), n.a.nodes.new('ShaderNodeOutputWorld').inputs[0])
    d = Vector((math.cos(alvo) * math.cos(alt), math.sin(alvo) * math.cos(alt), math.sin(alt)))
    s = bpy.data.lights.new('sol', 'SUN'); s.angle = .0093; s.energy = (2 ** pontos - 1) * ceu / math.sin(alt); s.color = [float(v) for v in cor]; objeto('sol', s).rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    v = cena.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = math.log2(math.pi / (ceu + s.energy * math.sin(alt))) + compensa
    print('SOL altura', round(math.degrees(alt), 1), 'ceu', round(ceu, 3), 'sol', round(s.energy, 2), 'exposicao', round(v.exposure, 2), flush=True)


def camera(cena, lente):
    if lente in PLANOS:
        pos, desce, gira, mm, foco, f = PLANOS[lente]; i, g = math.radians(desce), math.radians(90 + gira); pos = Vector(pos); d = Vector((math.cos(i) * math.cos(g), math.cos(i) * math.sin(g), -math.sin(i)))
        c = bpy.data.cameras.new('cam'); o = objeto('cam', c); cena.camera = o; o.location = pos; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.lens = mm; c.sensor_width = 24.89; c.clip_start = .002; c.clip_end = 1e4
        c.dof.use_dof = True; c.dof.focus_distance = (Vector(foco) - pos).dot(d); c.dof.aperture_fstop = f; c.dof.aperture_blades = 7; bpy.context.view_layer.update(); return o
    alvo, dist, lado, alto, mm, f = LENTES[lente]; a, b = math.radians(lado), math.radians(alto)
    alvo = Vector(alvo) + Vector((0, 0, float(chao.altura(alvo[0], alvo[1])))); pos = alvo + dist * Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
    c = bpy.data.cameras.new('cam'); o = objeto('cam', c); cena.camera = o; o.location = pos; o.rotation_euler = (alvo - pos).to_track_quat('-Z', 'Y').to_euler()
    c.lens = mm; c.sensor_width = 36; c.clip_start = .002; c.clip_end = 1e4; c.dof.use_dof = True; c.dof.focus_distance = dist; c.dof.aperture_fstop = f; c.dof.aperture_blades = 7
    bpy.context.view_layer.update(); return o


def bloco(x=.110, y=.012, gira=-8):
    """cartão cinza de 18% em forma de bloco de 8 cm: faz o papel do bicho"""
    m, n = material('cartao'); fecha(n, n('ShaderNodeBsdfPrincipled', entra={'Base Color': (.18, .18, .18), 'Roughness': .6}))
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, float(chao.altura(x, y)) + .0165)); o = bpy.context.object; o.scale = (.080, .056, .036); o.rotation_euler = (0, 0, math.radians(gira)); o.data.materials.append(m)
    b = o.modifiers.new('quina', 'BEVEL'); b.width = .004; b.segments = 4; return o


def ajusta(cena, largura=1920, altura=1080, amostras=48):
    r, c = cena.render, cena.cycles; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = largura, altura, 100
    c.samples = amostras; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'ACCURATE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.max_bounces = 8; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transmission_bounces = 6; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; r.use_persistent_data = True; r.film_transparent = False
