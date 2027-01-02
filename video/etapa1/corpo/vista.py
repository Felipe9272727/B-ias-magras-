# vista.py: pinta cada peca de uma cor e mostra juntas em close, de 8 lados, com a linha do corte e mapa de posicao 3D
import gzip, json
from comum import *
from PIL import Image, ImageDraw
import mathutils
from mathutils.bvhtree import BVHTree
CORES = [(.55, .55, .55), (.9, .2, .15), (.15, .55, .95), (.2, .8, .25), (.98, .75, .1), (.7, .25, .85), (.1, .8, .8), (.95, .45, .7), (.5, .35, .1), (.4, .9, .6), (.95, .55, .25)]


def prepara_cena():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    c = bpy.context.scene; c.render.engine = 'CYCLES'; c.cycles.device = 'CPU'; c.render.use_persistent_data = True; luzes()
    return [bpy.data.images['krav_cor_%d' % i] for i in range(2)]


def tinta(img, cor=None, f=.5, k=0):
    """material com a foto, misturada com a cor da peca"""
    m = material('t%s%d' % (''.join('%02x' % int(255 * x) for x in cor) if cor else 'foto', k), img)
    if cor:
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'
        x.inputs[0].default_value = f; x.inputs[7].default_value = (*cor, 1); nt.links.new(t.outputs['Color'], x.inputs[6]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
    return m


def objeto(nome, V, F, U, M, imgs, grupo=None):
    """grupo = numero da cor por face (None = so foto)"""
    if grupo is None: return faz_malha(nome, V, F, U, M, [tinta(im, None, 0, k) for k, im in enumerate(imgs)])
    n = int(grupo.max()) + 1; mats = [tinta(im, CORES[g % len(CORES)], .55, k) for g in range(n) for k, im in enumerate(imgs)]
    return faz_malha(nome, V, F, U, grupo * 2 + M, mats)


def quatro(nome, ob, cen, e, tam, res=950, am=12, legenda=''):
    """4 vistas em volta do eixo e"""
    e = np.asarray(e, float) / np.linalg.norm(e); a = np.cross(e, [0, 0, 1.]); a = a / np.linalg.norm(a) if np.linalg.norm(a) > .2 else np.array([1., 0, 0]); b = np.cross(e, a); out = []
    for k, olho in enumerate([a, b, -a, -b]):
        camera_orto(cen, olho, e, tam, (res, res), 1.0); im = Image.open(fotografa('q', am)).convert('RGB'); ImageDraw.Draw(im).text((8, 6), '%s lado %d %s' % (nome, k, legenda if k == 0 else ''), fill=(255, 255, 255), font=fonte(18), stroke_width=2, stroke_fill=(0, 0, 0)); out.append(im)
    return out


def oito(nome, bvh, cen, eixo, tam, linhas, V, res=480, am=12, mapa=None, pontos=()):
    """8 vistas em volta do eixo do membro; risca as linhas de corte que estao a vista. mapa recebe as posicoes 3D (centesimos de mm)"""
    e = np.asarray(eixo, float) / np.linalg.norm(eixo); ref = np.array([0, 0, 1.]) if abs(e[2]) < .8 else np.array([0, -1., 0]); a = ref - (ref @ e) * e; a /= np.linalg.norm(a); b = np.cross(e, a); out = []
    for k in range(8):
        t = k * math.pi / 4; olho = math.cos(t) * a + math.sin(t) * b
        pix = camera_orto(cen, olho, e, tam, (res, res), 1.0); im = Image.open(fotografa('o', am)).convert('RGB'); dr = ImageDraw.Draw(im)
        for cor, l in linhas:
            P = V[l]; uv = pix(P); vis = []
            for p in P:
                h = bvh.ray_cast(mathutils.Vector(p + olho * .2), mathutils.Vector(-olho)); vis.append(h[3] is not None and abs(h[3] - .2) < 4e-4)
            for i in range(len(l)):
                j = (i + 1) % len(l)
                if vis[i] and vis[j]: dr.line([tuple(uv[i]), tuple(uv[j])], fill=cor, width=2)
        for cor, p in pontos:
            u, v = pix(p); dr.ellipse([u - 4, v - 4, u + 4, v + 4], outline=cor, width=2)
        dr.text((6, 4), '%s v%d' % (nome, k), fill=(255, 255, 255), font=fonte(16), stroke_width=2, stroke_fill=(0, 0, 0))
        for g in range(0, res, 60): dr.line([(g, res - 5), (g, res)], fill=(255, 255, 0)); dr.line([(0, g), (5, g)], fill=(255, 255, 0))
        out.append(im)
        if mapa is not None:
            x = np.array(cima_x(olho, e)); y = np.cross(olho, x); g = np.arange(4, res, 8); R = []
            for v in g:
                for u in g:
                    o = np.array(cen) + olho * .2 + x * ((u - res / 2) * tam / res) + y * ((res / 2 - v) * tam / res); h = bvh.ray_cast(mathutils.Vector(o), mathutils.Vector(-olho))
                    R.append([int(round(c * 1e5)) for c in h[0]] if h[0] else None)
            mapa['%s v%d' % (nome, k)] = R
    return out


def cima_x(olho, cima):
    z = np.asarray(olho, float); z = z / np.linalg.norm(z); x = np.cross(cima, z); return x / np.linalg.norm(x)


def grava_mapa(nome, mapa):
    with gzip.open('%s/%s.json.gz' % (SA, nome), 'wt') as f: json.dump(mapa, f)
