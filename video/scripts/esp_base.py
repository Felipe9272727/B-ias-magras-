# base das cenas das espécies: exec(open(.../esp_base.py).read()) no começo de cada cena. Argumentos: <pasta> <saida> <quadros> [amostras[:rebatidas]]
import bpy, sys, math, random, os
import numpy as np
from mathutils import Vector, noise
P, S, Q, *_r = sys.argv[sys.argv.index('--') + 1:]; AM = int(_r[0].split(':')[0]) if _r else 8; REB = int(_r[0].split(':')[1]) if _r and ':' in _r[0] else 4
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; FPS = 60; sc.render.fps = FPS
s01 = lambda x: max(0, min(1, x)); suave = lambda x: s01(x) ** 3 * (s01(x) * (s01(x) * 6 - 15) + 10); vai = lambda t, a, b: suave((t - a) / (b - a)); mix = lambda a, b, k: a + (b - a) * k
nz = lambda x, y, e, s=0: noise.noise(Vector((x * e, y * e, s)))
def no(nt, tipo, **k):
    n = nt.nodes.new(tipo)
    for a, v in k.items(): setattr(n, a, v)
    return n
def imagem(nt, tex, s, esc, dado=True):
    g = no(nt, 'ShaderNodeNewGeometry'); m = no(nt, 'ShaderNodeMapping'); m.inputs['Scale'].default_value = (esc,) * 3; nt.links.new(g.outputs['Position'], m.inputs['Vector']); t = no(nt, 'ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{P}/{tex}_{s}.jpg', check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if dado else 'sRGB'; nt.links.new(m.outputs['Vector'], t.inputs['Vector']); return t.outputs['Color']
def ruido(nt, esc, det=6, de=.4, ate=.6, coord='Position'):
    g = no(nt, 'ShaderNodeNewGeometry') if coord == 'Position' else no(nt, 'ShaderNodeTexCoord'); r = no(nt, 'ShaderNodeTexNoise'); r.inputs['Scale'].default_value = esc; r.inputs['Detail'].default_value = det; nt.links.new(g.outputs[coord], r.inputs['Vector']); m = no(nt, 'ShaderNodeMapRange'); m.inputs['From Min'].default_value = de; m.inputs['From Max'].default_value = ate; nt.links.new(r.outputs['Fac'], m.inputs['Value']); return m.outputs['Result']
def mistura(nt, f, a, b, modo='MIX'):
    m = no(nt, 'ShaderNodeMix', data_type='RGBA', blend_type=modo)
    for k, v in (('Factor', f), ('A', a), ('B', b)):
        if isinstance(v, (int, float)): m.inputs[k].default_value = v
        elif isinstance(v, tuple): m.inputs[k].default_value = (*v, 1)[:4]
        else: nt.links.new(v, m.inputs[k])
    return m.outputs['Result']
def conta(nt, op, a, b=0):
    m = no(nt, 'ShaderNodeMath', operation=op)
    for k, v in enumerate((a, b)):
        if isinstance(v, (int, float)): m.inputs[k].default_value = v
        else: nt.links.new(v, m.inputs[k])
    return m.outputs[0]
def cobre_de_neve(mt, quanto=.5, dureza=.18, cor=(.80, .86, .93)):
    """neve pousada no que está virado para cima, com borda irregular"""
    nt = mt.node_tree; b = next((x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'), None)
    if not b: return
    g = no(nt, 'ShaderNodeNewGeometry'); s = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'], s.inputs[0]); r = no(nt, 'ShaderNodeTexNoise'); r.inputs['Scale'].default_value = 7; r.inputs['Detail'].default_value = 8; nt.links.new(g.outputs['Position'], r.inputs['Vector']); v = conta(nt, 'ADD', s.outputs['Z'], conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', r.outputs['Fac'], .5), .9)); m = no(nt, 'ShaderNodeMapRange'); m.inputs['From Min'].default_value = 1 - quanto - dureza; m.inputs['From Max'].default_value = 1 - quanto + dureza; nt.links.new(v, m.inputs['Value']); f = m.outputs['Result']
    for nome, novo in (('Base Color', cor), ('Roughness', (.75,) * 3)):
        i = b.inputs[nome]; a = i.links[0].from_socket if i.links else (tuple(i.default_value)[:3] if nome == 'Base Color' else (i.default_value,) * 3); nt.links.new(mistura(nt, f, a, novo), i)
def nevoa(mt, cor, d0, d1, maximo=1.):
    """ar cheio de neve ou cinza: o material vai virando a cor do ar conforme a distância da câmera (sem volume, sem chiado)"""
    nt = mt.node_tree; o = next((x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL' and x.inputs['Surface'].links), None)
    if not o or nt.get('nevoa'): return
    nt['nevoa'] = 1; s = o.inputs['Surface'].links[0].from_socket; c = no(nt, 'ShaderNodeCameraData'); m = no(nt, 'ShaderNodeMapRange'); m.inputs['From Min'].default_value = d0; m.inputs['From Max'].default_value = d1; m.inputs['To Max'].default_value = maximo; m.interpolation_type = 'SMOOTHSTEP'; nt.links.new(c.outputs['View Distance'], m.inputs['Value']); lp = no(nt, 'ShaderNodeLightPath'); f = conta(nt, 'MULTIPLY', m.outputs['Result'], lp.outputs['Is Camera Ray']); e = no(nt, 'ShaderNodeEmission'); e.inputs['Color'].default_value = (*cor, 1); x = no(nt, 'ShaderNodeMixShader'); nt.links.new(f, x.inputs[0]); nt.links.new(s, x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs['Surface'])
def terreno(alt, mt, T=26, N=420, exp=2.1, centro=(0, 0)):
    l = np.linspace(-1, 1, N + 1); l = T / 2 * np.abs(l) ** exp * np.sign(l); V = [(x + centro[0], y + centro[1], alt(x + centro[0], y + centro[1])) for y in l for x in l]; i = np.arange((N + 1) ** 2).reshape(N + 1, N + 1); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist()
    m = bpy.data.meshes.new('chao'); m.from_pydata(V, [], F); m.polygons.foreach_set('use_smooth', [True] * len(F)); m.materials.append(mt); o = bpy.data.objects.new('chao', m); sc.collection.objects.link(o); return o
def material(nome):
    M = bpy.data.materials.new(nome); M.use_nodes = True; return M, M.node_tree, M.node_tree.nodes['Principled BSDF']
def modelo(n):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{P}/{n}/{n}.gltf'); L = [o for o in bpy.data.objects if o not in a and o.type == 'MESH']; bpy.context.view_layer.update()
    for o in L: o.hide_render = True
    return L
lado = lambda L: max(max(o.dimensions) for o in L)
def poe(o, p, tam, giro=0, afunda=.0, achata=1, alt=None, inclina=0):
    e = tam / max(o.dimensions); c = o.copy(); c.parent = None; sc.collection.objects.link(c); c.rotation_mode = 'XYZ'; c.rotation_euler = (o.rotation_euler if o.rotation_mode == 'XYZ' else o.rotation_quaternion.to_euler()); c.rotation_euler.z += giro; c.rotation_euler.x += inclina; c.scale = (e, e, e * achata); c.hide_render = False; c.location = (0, 0, 0); bpy.context.view_layer.update()
    B = [c.matrix_world @ Vector(q) for q in c.bound_box]; lo = Vector([min(q[i] for q in B) for i in range(3)]); hi = Vector([max(q[i] for q in B) for i in range(3)]); c.location = (p[0] - (lo.x + hi.x) / 2, p[1] - (lo.y + hi.y) / 2, (alt(*p) if alt else (p[2] if len(p) > 2 else 0)) - lo.z - afunda * (hi.z - lo.z)); return c
class Especie:
    def __init__(s, glb, frente):
        a0 = set(bpy.data.objects); c0 = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=f'{P}/{glb}.glb'); n = [o for o in bpy.data.objects if o not in a0]; s.arm = next(o for o in n if o.type == 'ARMATURE'); s.mal = [o for o in n if o.type == 'MESH' and o.find_armature() == s.arm]; s.ac = {a.name.split('_')[0].split('.')[0].lower(): a for a in bpy.data.actions if a not in c0}; s.frente = frente; print('ESPECIE', glb, {k: tuple(a.frame_range) for k, a in s.ac.items()}, flush=True)
        for o in n: o.hide_render = True
    def nasce(s, nome, esc, tom=None, neve=0, onde=None): return Bicho(s, nome, esc, tom, neve, onde)
class Bicho:
    """uma cópia com relógio próprio. onde(q) -> x, y, rumo (radianos, para onde o nariz aponta), z opcional"""
    todos = []
    def __init__(s, E, nome, esc, tom, neve, onde):
        s.E, s.esc, s.onde = E, esc, onde; s.arm = arm = E.arm.copy(); arm.name = nome; arm.hide_render = False; sc.collection.objects.link(arm); arm.animation_data_clear(); arm.animation_data_create(); arm.parent = None; s.eixo = bpy.data.objects.new(nome + '_eixo', None); sc.collection.objects.link(s.eixo); arm.parent = s.eixo; arm.matrix_parent_inverse.identity(); s.eixo.scale = [esc] * 3; s.mal = []; s.inclina = 0
        for m in E.mal:
            c = m.copy(); c.hide_render = False; sc.collection.objects.link(c); c.parent = arm; s.mal.append(c)
            for md in c.modifiers:
                if md.type == 'ARMATURE': md.object = arm
            if tom or neve:
                c.data = m.data.copy()
                for i, mt in enumerate(c.data.materials):
                    if not mt: continue
                    mt = mt.copy(); c.data.materials[i] = mt; b = next((x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                    if b and tom and b.inputs['Base Color'].links: mt.node_tree.links.new(mistura(mt.node_tree, 1, b.inputs['Base Color'].links[0].from_socket, tom, 'MULTIPLY'), b.inputs['Base Color'])
                    if neve: cobre_de_neve(mt, neve, .12)
        Bicho.todos.append(s)
    def faz(s, acao, ini, vel=1., rep=1., mistura_=9, segura=False, tras=False):
        """vel 1 = velocidade natural (as ações foram importadas já em 60 qps)"""
        a = s.E.ac[acao]; st = s.arm.animation_data.nla_tracks.new().strips.new(f'{acao}{ini}', int(ini), a); st.extrapolation = 'HOLD' if segura else 'NOTHING'; st.repeat = rep; st.scale = 1 / vel; st.blend_in = mistura_; st.use_auto_blend = False; st.use_reverse = tras
        if hasattr(st, 'action_slot') and st.action_slot is None and getattr(a, 'slots', None): st.action_slot = a.slots[0]
        return s
    def estica(s, osso, k):
        c = s.arm.pose.bones[osso].constraints.new('LIMIT_SCALE'); c.use_min_y = True; c.min_y = k; c.owner_space = 'LOCAL'; return s
def assenta(q, alt):
    """tira o vaivém da raiz das ações de andar e põe cada bicho no seu lugar do caminho"""
    bpy.context.view_layer.update()
    for s in Bicho.todos:
        x, y, g, *z = s.onde(q); g = g - s.E.frente; b = s.arm.pose.bones['raiz']; d = (b.matrix @ b.bone.matrix_local.inverted()).translation; c, sn = math.cos(g), math.sin(g); s.eixo.location = (x - (c * d.x - sn * d.y) * s.esc, y - (sn * d.x + c * d.y) * s.esc, z[0] if z else alt(x, y)); s.eixo.rotation_euler = (s.inclina, 0, g)
    bpy.context.view_layer.update()
class Flocos:
    """neve, cinza ou poeira: milhares de grãos numa malha só, levados pelo vento e dando a volta na caixa"""
    def __init__(s, n, caixa, vento, tam, cor, brilho=0, sem=5, risco=1.):
        g = np.random.default_rng(sem); s.c = np.array(caixa, float); s.v = np.array(vento, float); s.p = g.random((n, 3)); s.t = tam * (.45 + g.random(n) ** 2.2 * 1.6); s.f = g.random((n, 3)) * 6.28; s.w = .5 + g.random(n); d = s.v / np.linalg.norm(s.v); u = np.cross(d, (0, 0, 1.)); u /= np.linalg.norm(u); w = np.cross(u, d); o_ = (1 + 5 ** .5) / 2; I = np.array([(-1, o_, 0), (1, o_, 0), (-1, -o_, 0), (1, -o_, 0), (0, -1, o_), (0, 1, o_), (0, -1, -o_), (0, 1, -o_), (o_, 0, -1), (o_, 0, 1), (-o_, 0, -1), (-o_, 0, 1)]) / 1.9; s.F = I[:, :1] * d * risco + I[:, 1:2] * u + I[:, 2:] * w; m = bpy.data.meshes.new('flocos'); f = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]); m.from_pydata(np.zeros((n * 12, 3)).tolist(), [], (f[None] + np.arange(n)[:, None, None] * 12).reshape(-1, 3).tolist()); m.polygons.foreach_set('use_smooth', [True] * n * 20); M, nt, b = material('floco'); b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Emission Color'].default_value = (*cor, 1); b.inputs['Emission Strength'].default_value = brilho; m.materials.append(M); s.o = bpy.data.objects.new('flocos', m); sc.collection.objects.link(s.o); s.o.visible_shadow = False; s.mt = M
    def vai(s, q, centro):
        t = q / FPS; p = s.p + (s.v * t)[None] / s.c * s.w[:, None] ** .5; p = p + .02 * np.sin(s.f + t * 2.1 * s.w[:, None]); p = (p - np.array(centro) / s.c) % 1 - .5; v = (p * s.c + np.array(centro))[:, None] + s.F[None] * s.t[:, None, None]; s.o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); s.o.data.update()
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.dof.use_dof = True; cam.data.sensor_width = 36
def olha(p, a, lente, foco, f):
    cam.location = p; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y'); cam.data.lens = lente; cam.data.dof.focus_distance = foco if isinstance(foco, (int, float)) else (Vector(foco) - Vector(p)).length; cam.data.dof.aperture_fstop = f; bpy.context.view_layer.update()
def sol(dir_, forca, cor, ang):
    o = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); o.data.energy = forca; o.data.angle = ang; o.data.color = cor; o.rotation_euler = Vector(dir_).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o); return o
def ceu_liso(alto, baixo, forca):
    w = bpy.data.worlds.new('ceu'); sc.world = w; w.use_nodes = True; nt = w.node_tree; c = no(nt, 'ShaderNodeTexCoord'); s = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(c.outputs['Generated'], s.inputs[0]); m = no(nt, 'ShaderNodeMapRange'); m.inputs['From Max'].default_value = .6; nt.links.new(s.outputs['Z'], m.inputs['Value']); nt.links.new(mistura(nt, m.outputs['Result'], baixo, alto), nt.nodes['Background'].inputs['Color']); nt.nodes['Background'].inputs['Strength'].default_value = forca
def filma(quadro, expo=-.1, look='AgX - Medium High Contrast'):
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 960, 540; c = sc.cycles; c.samples = AM; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = REB; c.diffuse_bounces = c.glossy_bounces = min(2, REB); c.transmission_bounces = min(4, REB); c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = look; sc.view_settings.exposure = expo; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95; L = []
    for x in Q.split(','): a, *b = x.split('-'); L += range(int(a), int(b[0]) + 1) if b else [int(a)]
    for q in L: sc.frame_set(q); quadro(q); r.filepath = f'{S}/{q:05d}.jpg'; bpy.ops.render.render(write_still=True)
