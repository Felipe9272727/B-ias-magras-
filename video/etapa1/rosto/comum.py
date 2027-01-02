"""Peças comuns do bloco ROSTO. Roda dentro do Blender 4.2 (bpy + numpy)."""
import bpy, os, sys, math, json, time, urllib.request
import numpy as np
from mathutils import Matrix, Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
PH = os.environ.get('PH', os.path.expanduser('~/ph')); SAIDA = os.environ.get('SAIDA', AQUI)
HF = 'https://huggingface.co/datasets/YiboZhang2001/TexVerse/resolve/main/glbs/'
ARQUIVO = {'convexus': HF + 'glbs_4k/000-023/18274b2d31cb4c58aba07c5f9c6fa950_4096.glb',      # o corpo do Krávi
           'haematocheir': HF + 'glbs_8k/000-016/f2c86b2c05ec4979b97599d0c9b849d1_8192.glb',  # parente, mesmo tipo de boca
           'depressus': HF + 'glbs_4k/000-025/4967d3d1e2074b12b9cd2a6e97b39593_4096.glb',
           'squamosa': HF + 'glbs_4k/000-029/8a2e13f470194856943c81f001e04e25_4096.glb'}

def args(): return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []

def baixa(url, nome=None):
    os.makedirs(PH, exist_ok=True); p = os.path.join(PH, nome or url.split('/')[-1])
    if not os.path.exists(p):
        t = time.time()
        for i in range(4):
            try:
                urllib.request.urlretrieve(url, p + '.parte'); os.rename(p + '.parte', p); break
            except Exception as e: print('BAIXA tentativa', i, e, flush=True); time.sleep(5)
        print('BAIXOU', p, os.path.getsize(p) // 1024, 'kB em', round(time.time() - t), 's', flush=True)
    return p

def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene

def traz(nome, solda=1e-5):
    """importa um escaneamento, tira o cubo de calibração, junta os pedaços e solda os pontos repetidos"""
    bpy.ops.import_scene.gltf(filepath=baixa(ARQUIVO[nome])); bpy.context.view_layer.update()
    M = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in M: print('MALHA', o.name, len(o.data.vertices), 'v', len(o.data.polygons), 'f', [round(v, 3) for v in o.dimensions], [m and m.name for m in o.data.materials], flush=True)
    for i in bpy.data.images: print('IMAGEM', i.name, tuple(i.size), i.colorspace_settings.name)
    bons = [o for o in M if len(o.data.vertices) > 100]; ruins = [o for o in M if o not in bons]
    for o in ruins: print('FORA', o.name, 'canto do cubo', [tuple(round(c, 4) for c in o.matrix_world @ v.co) for v in o.data.vertices][:8]); bpy.data.objects.remove(o)
    for o in bons: mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix()
    for o in list(bpy.data.objects):
        if o.type != 'MESH': bpy.data.objects.remove(o)
    sel(bons); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = nome
    n0 = len(o.data.vertices); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=solda); bpy.ops.object.mode_set(mode='OBJECT')
    if o.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    o.data.polygons.foreach_set('use_smooth', np.ones(len(o.data.polygons), bool)); o.data.update()
    print('JUNTO', n0, '->', len(o.data.vertices), 'v', len(o.data.polygons), 'f', flush=True); return o

def sel(objs):
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]

def pontos(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)

def triangulos(o):
    o.data.calc_loop_triangles(); n = len(o.data.loop_triangles); a = np.empty(n * 3, np.int32); o.data.loop_triangles.foreach_get('vertices', a); return a.reshape(-1, 3)

# ---------- material de olhar: cor chapada, barro ou com luz
def prepara_pele(o, aspero=.5):
    """troca o material sem luz do arquivo por um que alterna entre cor chapada e casca com luz"""
    for m in {m for m in o.data.materials if m}:
        nt = m.node_tree; t = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        e = nt.nodes.new('ShaderNodeEmission'); e.name = 'chapado'; b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.name = 'casca'; b.inputs['Roughness'].default_value = aspero
        if t: nt.links.new(t.outputs['Color'], e.inputs['Color']); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); t.interpolation = 'Cubic'
        nt.links.new(b.outputs[0], out.inputs['Surface']); m.surface_render_method = 'DITHERED'

def modo(o, qual):
    vl = bpy.context.view_layer; sc = bpy.context.scene; vl.material_override = None; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'None'
    fundo = (.42, .46, .52)
    if qual in ('barro', 'buraco'):
        m = bpy.data.materials.get(qual) or novo_material(qual); vl.material_override = m
        if qual == 'buraco': fundo = (1, 0, 1); sc.view_settings.view_transform = 'Standard'
    else:
        for m in {m for m in o.data.materials if m}:
            nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(nt.nodes['chapado' if qual == 'cor' else 'casca'].outputs[0], out.inputs['Surface'])
        if qual == 'cor': sc.view_settings.view_transform = 'Standard'; fundo = (1, 0, 1)
    w = sc.world.node_tree.nodes['Background']; w.inputs[0].default_value = (*fundo, 1); w.inputs[1].default_value = .8 if qual in ('luz', 'barro') else 1

def novo_material(nome):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    if nome == 'barro': b.inputs['Base Color'].default_value = (.5, .5, .5, 1); b.inputs['Roughness'].default_value = .75
    if nome == 'buraco':   # frente cinza com sombra de ângulo, verso vermelho, vazio magenta
        g = nt.nodes.new('ShaderNodeNewGeometry'); l = nt.nodes.new('ShaderNodeLayerWeight'); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = .9; r.inputs['To Max'].default_value = .05; nt.links.new(l.outputs['Facing'], r.inputs['Value'])
        x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; nt.links.new(g.outputs['Backfacing'], x.inputs[0]); nt.links.new(r.outputs[0], x.inputs[6]); x.inputs[7].default_value = (1, .05, 0, 1)
        e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(x.outputs[2], e.inputs[0]); nt.links.new(e.outputs[0], out.inputs['Surface'])
    return m

def estudio(sc, amostras=24):
    """mundo cinza, sol principal e contraluz: só para olhar a forma"""
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    for d, e, k in (((-.55, -.7, .8), 3.0, (1, .95, .88)), ((.7, .6, .3), 1.0, (.8, .9, 1))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = k; l.angle = .03; o = bpy.data.objects.new('s', l); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o)
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c
    r = sc.render; r.engine = 'CYCLES'; r.threads_mode = 'AUTO'; r.use_persistent_data = True; sc.cycles.samples = amostras; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92

def vista(nome, alvo, de, largura, res=(1920, 1080), orto=True, lente=100, am=None, cima=None):
    """foto de um lado: alvo = ponto no centro, de = direção de onde se olha, largura = quanto cabe de lado a lado"""
    sc = bpy.context.scene; c = sc.camera; d = Vector(de).normalized(); c.data.type = 'ORTHO' if orto else 'PERSP'; c.data.ortho_scale = largura; c.data.lens = lente
    dist = 12. if orto else largura * lente / 36; z = d; x = (Vector(cima) if cima else Vector((0, 0, 1))).cross(z)
    x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0)); y = z.cross(x); R = Matrix((x, y, z)).transposed(); c.matrix_world = Matrix.Translation(Vector(alvo) + d * dist) @ R.to_4x4()
    c.data.clip_start = .01; c.data.clip_end = 100; r = sc.render; r.resolution_x, r.resolution_y = res; r.filepath = os.path.join(SAIDA, nome + '.jpg'); a0 = sc.cycles.samples
    if am: sc.cycles.samples = am
    t = time.time(); bpy.ops.render.render(write_still=True); sc.cycles.samples = a0; print('FOTO', nome, round(time.time() - t, 1), 's', flush=True)
    return dict(nome=nome, alvo=list(alvo), x=list(x), y=list(y), largura=largura, res=list(res), orto=orto)

def furos(o, minimo=.02):
    """bordas abertas da malha: cada laço com perímetro, centro e caixa"""
    T = np.empty(len(o.data.polygons) * 3, np.int32); o.data.polygons.foreach_get('vertices', T); T = T.reshape(-1, 3); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); K = np.sort(E, 1); _, ix, n = np.unique(K, axis=0, return_index=True, return_counts=True)
    B = K[ix[n == 1]]; P = pontos(o); viz = {}
    for a, b in B: viz.setdefault(int(a), []).append(int(b)); viz.setdefault(int(b), []).append(int(a))
    L, visto = [], set()
    for s in viz:
        if s in visto: continue
        f, g = [s], []; visto.add(s)
        while f:
            v = f.pop(); g.append(v)
            for u in viz[v]:
                if u not in visto: visto.add(u); f.append(u)
        g = np.array(g); per = sum(float(np.linalg.norm(P[v] - P[u])) for v in g for u in viz[v]) / 2
        if per > minimo: L.append((per, len(g), P[g].mean(0), P[g].min(0), P[g].max(0)))
    return sorted(L, key=lambda t: -t[0]), len(B), int((n > 2).sum())

def pedacos(o):
    """componentes soltos da malha: rótulo por ponto e tamanho de cada um"""
    n = len(o.data.vertices); E = np.empty(len(o.data.edges) * 2, np.int32); o.data.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); r = np.arange(n)
    while True:
        m = np.minimum(r[E[:, 0]], r[E[:, 1]]); a = r.copy(); np.minimum.at(a, E[:, 0], m); np.minimum.at(a, E[:, 1], m); a = a[a]
        if (a == r).all(): break
        r = a
    u, inv, c = np.unique(r, return_inverse=True, return_counts=True); return inv, c
