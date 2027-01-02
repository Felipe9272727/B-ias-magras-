# provas.py <corpo.blend> <esqueleto.json> <o que> [peso]: poses extremas de cada junta em close, teste de fresta e poses com nome
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
import krav, junta as jt
from PIL import Image, ImageDraw
arq, ej, oque = argumentos()[:3]; peso = argumentos()[3] if len(argumentos()) > 3 else 'perto'
vazio(); esq = krav.le_esqueleto(ej); obj = krav.carrega(arq, peso); pc = esq['pecas']; luzes(); c = bpy.context.scene; c.render.use_persistent_data = True; diz('carregado', len(obj))
FILHO = {'coxa': 'mero', 'mero': 'carpo', 'carpo': 'propodo', 'propodo': 'dactilo', 'base': 'mero', 'palma': 'dedo'}


def poe(ang, corpo=None):
    M = krav.mundo(esq, ang, corpo); krav.posa(obj, M, esq); bpy.context.view_layer.update(); return M


def escreve(im, t, cor=(255, 255, 255)):
    ImageDraw.Draw(im).text((6, 4), t, fill=cor, font=fonte(17), stroke_width=2, stroke_fill=(0, 0, 0)); return im


def raio_x():
    """frente cinza, avesso rosa-choque: avesso a vista quer dizer fresta"""
    m = bpy.data.materials.get('raio_x')
    if not m:
        m = bpy.data.materials.new('raio_x'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = t.nodes.new('ShaderNodeNewGeometry'); a = t.nodes.new('ShaderNodeEmission'); a.inputs[0].default_value = (.2, .2, .2, 1); b = t.nodes.new('ShaderNodeEmission'); b.inputs[0].default_value = (1, 0, 1, 1); x = t.nodes.new('ShaderNodeMixShader'); s = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g.outputs['Backfacing'], x.inputs[0]); t.links.new(a.outputs[0], x.inputs[1]); t.links.new(b.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], s.inputs[0])
    return m


def conta_avesso(p):
    a = np.asarray(Image.open(p).convert('RGB')).astype(int); return int(((a[..., 0] > 200) & (a[..., 1] < 60) & (a[..., 2] > 200)).sum())


def eixo_da(n):
    """direcao da peca: do pivo dela para o da filha (ou ponta)"""
    f = [x for x in pc if pc[x].get('pai') == n and not x.startswith('dobra')]; q = pc[n].get('ponta') or (pc[f[0]]['pivo'] if f else pc[n]['pivo']); return jt.uni(np.array(q) - pc[n]['pivo'])


TAM = {'coxa': .034, 'mero': .03, 'carpo': .022, 'propodo': .02, 'dactilo': .017, 'base': .05, 'palma': .042, 'dedo': .034}
if oque.startswith('extremos'):
    so = oque.split(':')[1].split(',') if ':' in oque else None; lista = [n for n in pc if pc[n].get('eixos') and (so is None or any(n.startswith(s) for s in so))]; total = 0; rel = {}; grupos = {}
    for n in lista:
        for k, a in enumerate(pc[n]['eixos']):
            a = jt.uni(a); e = eixo_da(n); lo, hi = pc[n]['limites'][k]; seg = n.split('_')[-1]; tam = TAM.get(seg, .03) * (1.6 if n.startswith('pinca') and seg in ('carpo', 'mero') else 1); ims = []
            for g, lado in ((lo, -1), (0, -1), (0, 1), (hi, 1)):
                ang = [0.] * len(pc[n]['eixos']); ang[k] = g; M = poe({n: ang}); o = np.cross(e, a) * lado; o = jt.uni(o + .35 * a + .25 * e); camera_orto(pc[n]['pivo'], o, e, tam, (480, 480), 1.)
                ims.append(escreve(Image.open(fotografa('x', 12)).convert('RGB'), '%s eixo %d  %+d' % (n, k + 1, g))); c.view_layers[0].material_override = raio_x(); q = conta_avesso(fotografa('y', 4, True)); c.view_layers[0].material_override = None; total += q; rel['%s %d %+d' % (n, k, g)] = q
                if q: escreve(ims[-1], '\n\navesso %d' % q, (255, 80, 255))
            grupos.setdefault(n.rsplit('_', 1)[0] if n.count('_') > 1 else n, []).extend(ims)
        diz(n)
    for g, ims in grupos.items(): folha(ims, 4, 'extremos_' + g, 2000, 86)
    print('AVESSO total', total, json.dumps({k: v for k, v in rel.items() if v}))
if oque == 'zero':
    poe({}); P = np.array([[0, 0, 0]]); ims = []
    for nome, o, cima in (('frente', (0, -1, 0), (0, 0, 1)), ('direita', (-1, 0, 0), (0, 0, 1)), ('cima', (0, 0, 1), (0, 1, 0)), ('baixo', (0, 0, -1), (0, -1, 0)), ('tras', (0, 1, 0), (0, 0, 1)), ('tres quartos', (.7, -1, .6), (0, 0, 1))):
        camera_orto((0, .01, -.02), o, cima, .2, (900, 760), 1.); ims.append(escreve(Image.open(fotografa('x', 20)).convert('RGB'), nome))
    folha(ims, 3, 'zero', 2000, 88)

def camera_foto(alvo, azimute, sobe, dist, lente, res):
    """camera de lente: azimute 0 = de frente para o bicho, 90 = do lado esquerdo dele (+x)"""
    import mathutils
    cam = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if cam.name not in c.collection.objects: c.collection.objects.link(cam)
    a, e = np.radians(azimute), np.radians(sobe); d = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); cam.data.type = 'PERSP'; cam.data.lens = lente; cam.data.sensor_width = 36; cam.data.clip_start = .005; cam.data.clip_end = 20; cam.location = (np.array(alvo) + d * dist).tolist(); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = mathutils.Vector((-d).tolist()).to_track_quat('-Z', 'Y'); c.camera = cam; c.render.resolution_x, c.render.resolution_y = res


def chao(liga=True):
    o = bpy.data.objects.get('chao')
    if not o: bpy.ops.mesh.primitive_plane_add(size=6); o = bpy.context.object; o.name = 'chao'; o.data.materials.append(material('chao', cor=(.32, .31, .30, 1), rug=.9))
    o.hide_render = not liga


VISTAS = [('frente', 0, 5, 1), ('lado', -90, 6, 1), ('tras', 180, 8, 1), ('cima', 0, 88, 1), ('tres quartos', -38, 14, 1), ('rente ao chao', 20, 2, 1), ('baixo', 0, -70, 0), ('tras baixo', 150, -12, 0), ('lado baixo', -75, -25, 0)]
if oque.startswith('poses'):
    import pose
    for nome in oque.split(':')[1].split(','):
        M0 = pose.corpo(esq['corpo_na_pose'][nome]); poe(esq['poses'][nome], M0); ims = []
        for v, az, el, com in VISTAS:
            chao(bool(com)); camera_foto((0, -.005, .022), az, el, .62, 85, (1000, 700)); ims.append(escreve(Image.open(fotografa('x', 40)).convert('RGB'), nome + ' ' + v))
        folha(ims, 3, 'pose_' + nome, 2000, 90); diz('pose', nome)
diz('fim')
