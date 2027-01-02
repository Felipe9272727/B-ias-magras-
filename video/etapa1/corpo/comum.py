# comum.py: o que todo script do corpo usa (ler malha, juntar, ilhas, foto ortogonal com regua)
import bpy, sys, os, json, math, time
PH, SA = os.environ.get('PH', '.'), os.environ.get('SAIDA', '.')
sys.path.append(PH + '/pip')
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()


def diz(*a):
    print('%6.1f' % (time.time() - T0), *a, flush=True)


def argumentos():
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def vazio():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = bpy.context.scene
    c.render.engine = 'CYCLES'
    c.cycles.device = 'CPU'
    return c


def le_malha(o):
    """vertices no mundo, triangulos, uv por canto (F,3,2) e material por face"""
    m = o.data
    m.calc_loop_triangles()
    V = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    W = np.array(o.matrix_world)
    V = V @ W[:3, :3].T + W[:3, 3]
    n = len(m.loop_triangles)
    F = np.empty(n * 3, np.int64); m.loop_triangles.foreach_get('vertices', F); F = F.reshape(-1, 3)
    L = np.empty(n * 3, np.int64); m.loop_triangles.foreach_get('loops', L)
    M = np.empty(n, np.int64); m.loop_triangles.foreach_get('material_index', M)
    U = None
    if m.uv_layers:
        u = np.empty(len(m.loops) * 2); m.uv_layers.active.data.foreach_get('uv', u)
        U = u.reshape(-1, 2)[L].reshape(-1, 3, 2)
    return V, F, U, M


def faz_malha(nome, V, F, U=None, M=None, mats=(), liso=True, atributos=None, ligar=True):
    m = bpy.data.meshes.new(nome)
    m.vertices.add(len(V)); m.vertices.foreach_set('co', np.asarray(V, np.float32).ravel())
    m.loops.add(len(F) * 3); m.loops.foreach_set('vertex_index', np.asarray(F, np.int32).ravel())
    m.polygons.add(len(F)); m.polygons.foreach_set('loop_start', np.arange(0, len(F) * 3, 3, dtype=np.int32))
    if M is not None: m.polygons.foreach_set('material_index', np.asarray(M, np.int32))
    m.update(calc_edges=True)
    if U is not None:
        m.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(U, np.float32).ravel())
    for a, (tipo, dom, dados) in (atributos or {}).items():
        at = m.attributes.new(a, tipo, dom)
        at.data.foreach_set('color' if 'COLOR' in tipo else 'vector' if 'VECTOR' in tipo else 'value', np.asarray(dados).ravel())
    m.polygons.foreach_set('use_smooth', np.full(len(F), liso))
    for x in mats: m.materials.append(x)
    m.validate()
    o = bpy.data.objects.new(nome, m)
    if ligar: bpy.context.scene.collection.objects.link(o)
    return o


def solda(V, F):
    """junta pontos com a mesma coordenada exata; o uv fica por canto, entao nao se perde"""
    _, prim, inv = np.unique(np.ascontiguousarray(V.astype(np.float32)).view('V12').ravel(), return_index=True, return_inverse=True)
    return V[prim], inv.ravel()[F]


def ilhas(n, F):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    i = np.r_[F[:, 0], F[:, 1]]; j = np.r_[F[:, 1], F[:, 2]]
    return connected_components(coo_matrix((np.ones(len(i)), (i, j)), (n, n)), directed=False)


def arestas(F):
    e = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1)
    return np.unique(e, axis=0, return_counts=True)


def normais(V, F):
    c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        for d in range(3): N[:, d] += np.bincount(F[:, k], c[:, d], len(V))
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20), c


# ---------- foto ortogonal ----------
def luzes(forca=1.0, dir_sol=(0.5, 0.7, -1.0)):
    w = bpy.data.worlds.new('m'); bpy.context.scene.world = w; w.use_nodes = True
    b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.55, .6, .66, 1); b.inputs[1].default_value = .8 * forca
    s = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); bpy.context.scene.collection.objects.link(s)
    s.data.energy = 2.2 * forca; s.data.angle = .1
    import mathutils
    s.rotation_mode = 'QUATERNION'; s.rotation_quaternion = mathutils.Vector(dir_sol).to_track_quat('-Z', 'Y')
    return s


def material(nome, img=None, cor=(.6, .6, .6, 1), rug=.5):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = cor; b.inputs['Roughness'].default_value = rug
    if img:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img
        m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    return m


def camera_orto(centro, olho, cima, largura, res, dist=50.0):
    """olho = de onde se olha (direcao). devolve funcao mundo -> pixel"""
    import mathutils
    c = bpy.context.scene
    cam = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    if cam.name not in c.collection.objects: c.collection.objects.link(cam)
    c.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = largura * (1 if res[0] >= res[1] else res[1] / res[0])
    z = np.array(olho, float); z /= np.linalg.norm(z)
    x = np.cross(cima, z); x /= np.linalg.norm(x); y = np.cross(z, x)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = x, y, z; M[:3, 3] = np.array(centro, float) + z * dist
    cam.matrix_world = mathutils.Matrix(M.tolist())
    cam.data.clip_start = dist * 1e-3; cam.data.clip_end = dist * 3
    c.render.resolution_x, c.render.resolution_y = res; c.render.resolution_percentage = 100
    k = res[0] / largura
    def pix(p):
        d = np.asarray(p, float) - np.array(centro, float)
        return np.stack([res[0] / 2 + d @ x * k, res[1] / 2 - d @ y * k], -1)
    return pix


def fotografa(nome, amostras=24, sem_redutor=False):
    c = bpy.context.scene
    c.cycles.samples = amostras; c.cycles.use_denoising = not sem_redutor
    c.view_settings.view_transform = 'Standard'
    c.render.image_settings.file_format = 'PNG'
    p = '%s/_%s.png' % (PH, nome); c.render.filepath = p
    bpy.ops.render.render(write_still=True)
    return p


def fonte(t=20):
    from PIL import ImageFont
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', t)


def quadricula(p, pix, centro, eixo_u, eixo_v, passo, n, rotulo, cor=(255, 255, 0)):
    """risca linhas de valor constante nos dois eixos do mundo que a foto mostra"""
    from PIL import Image, ImageDraw
    im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im, 'RGBA'); W, H = im.size; f = fonte(15)
    for eixo in (eixo_u, eixo_v):
        for k in range(-n, n + 1):
            q = np.zeros(3); q[eixo] = k * passo
            base = np.array(centro, float).copy(); base[eixo] = k * passo
            u, v = pix(base)
            forte = 110 if k % 5 == 0 else 45
            if eixo == eixo_u and 0 <= u < W:
                d.line([(u, 0), (u, H)], fill=cor + (forte,)); d.text((u + 2, 2), '%g' % round(k * passo, 4), fill=cor, font=f)
            if eixo == eixo_v and 0 <= v < H:
                d.line([(0, v), (W, v)], fill=cor + (forte,)); d.text((2, v + 1), '%g' % round(k * passo, 4), fill=cor, font=f)
    d.text((W // 2 - 200, H - 24), rotulo, fill=(255, 255, 255), font=fonte(18))
    return im


def folha(ims, colunas, nome, lado=2000, q=88):
    from PIL import Image
    w = max(i.size[0] for i in ims); h = max(i.size[1] for i in ims); l = -(-len(ims) // colunas)
    f = Image.new('RGB', (w * colunas, h * l), (25, 25, 25))
    for k, i in enumerate(ims): f.paste(i, (k % colunas * w, k // colunas * h))
    f.thumbnail((lado, lado)); f.save('%s/%s.jpg' % (SA, nome), quality=q)
