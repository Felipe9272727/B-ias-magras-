"""Escaneamento bruto do Chasmagnathus convexus (ffish.asia / floraZia.com, CC0): uma malha só, soldada, em metros, na inclinação original do arquivo."""
import bpy, os, subprocess
import numpy as np

URL = 'https://huggingface.co/datasets/YiboZhang2001/TexVerse/resolve/main/glbs/glbs_4k/000-023/18274b2d31cb4c58aba07c5f9c6fa950_4096.glb'
PH = os.environ.get('PH', '/tmp')
ESCALA = float(os.environ.get('ESCALA_BICHO', '0.02807'))     # metros por unidade do arquivo (carapaça = 80 mm)


def baixa():
    arq = f'{PH}/convexus_4096.glb'
    if not os.path.exists(arq):
        subprocess.run(['curl', '-fsSL', '--retry', '5', '-o', arq, URL], check=True)
    return arq


def le_malha(o):
    """posição (mundo), cantos dos triângulos, UV por canto e material por triângulo"""
    me = o.data; n, k, p = len(me.vertices), len(me.loops), len(me.polygons)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(np.float64)
    M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    vi = np.empty(k, np.int32); me.loops.foreach_get('vertex_index', vi)
    uv = np.empty(k * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv)
    mi = np.empty(p, np.int32); me.polygons.foreach_get('material_index', mi)
    assert k == p * 3, 'esperava só triângulos'
    return co, vi.reshape(-1, 3), uv.reshape(-1, 3, 2), mi


def cria_malha(nome, co, tri, uv, mi, mats, col=None):
    me = bpy.data.meshes.new(nome); p = len(tri)
    me.vertices.add(len(co)); me.vertices.foreach_set('co', co.astype(np.float32).ravel())
    me.loops.add(p * 3); me.loops.foreach_set('vertex_index', tri.astype(np.int32).ravel())
    me.polygons.add(p); me.polygons.foreach_set('loop_start', np.arange(0, p * 3, 3, dtype=np.int32))
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', mi.astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(p, bool))
    u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', uv.astype(np.float32).ravel())
    me.update(calc_edges=True); o = bpy.data.objects.new(nome, me); (col or bpy.context.scene.collection).objects.link(o); return o


def carrega(escala=None):
    """devolve o objeto único do bicho e o lado do cubo de calibração que vem no arquivo"""
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=baixa()); bpy.context.view_layer.update()
    novos = [o for o in bpy.data.objects if o not in antes]; malhas = [o for o in novos if o.type == 'MESH']
    cubo = [o for o in malhas if len(o.data.vertices) < 100]; partes = [o for o in malhas if o not in cubo]
    e = escala or ESCALA; mats = []; C, T, U, I = [], [], [], []; base = 0
    for o in partes:
        co, tri, uv, mi = le_malha(o); nomes = [m.name for m in o.data.materials]
        for m in o.data.materials:
            if m not in mats: mats.append(m)
        de = np.array([mats.index(bpy.data.materials[x]) for x in nomes]); C.append(co); T.append(tri + base); U.append(uv); I.append(de[mi]); base += len(co)
    co, tri, uv, mi = (np.concatenate(x) for x in (C, T, U, I))
    _, um, inv = np.unique(np.round(co / 2e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True); co2 = co[um]; tri = inv.reshape(-1)[tri]
    bom = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
    print('SOLDA', len(co), '->', len(co2), 'pontos;', len(tri), 'triângulos, tirados', int((~bom).sum()), flush=True)
    o = cria_malha('krav_bruto', co2 * e, tri[bom], uv[bom], mi[bom], mats); lado = [tuple(round(v, 4) for v in c.dimensions) for c in cubo]
    for x in novos: bpy.data.objects.remove(x)
    return o, lado


def ilhas(n, tri):
    """rótulo de pedaço solto para cada ponto"""
    a = np.concatenate([tri[:, 0], tri[:, 1]]); b = np.concatenate([tri[:, 1], tri[:, 2]]); r = np.arange(n)
    while True:
        m = np.minimum(r[a], r[b]); s = r.copy(); np.minimum.at(s, a, m); np.minimum.at(s, b, m); np.minimum.at(s, r[a], m); np.minimum.at(s, r[b], m)
        while True:
            t = s[s]
            if (t == s).all(): break
            s = t
        if (s == r).all(): return r
        r = s


def imagens(o):
    """imagem de cor de cada material, na ordem dos materiais"""
    L = []
    for m in o.data.materials: L.append(next(n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image))
    return L


def pixels(im):
    W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(H, W, 4)[..., :3]
