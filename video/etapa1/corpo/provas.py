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
diz('fim')
