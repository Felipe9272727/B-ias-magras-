# base das cenas das espécies: exec(open(.../esp_base.py).read()) no começo de cada cena. Argumentos: <pasta> <saida> <quadros> [amostras[:rebatidas]]
import bpy, sys, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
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
CONGELA = [False]   # True enquanto o render roda: ninguém mexe na pose
class Especie:
    def __init__(s, glb, frente):
        a0 = set(bpy.data.objects); c0 = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=f'{P}/{glb}.glb'); n = [o for o in bpy.data.objects if o not in a0]; s.arm = next(o for o in n if o.type == 'ARMATURE'); s.mal = [o for o in n if o.type == 'MESH' and o.find_armature() == s.arm]; s.ac = {a.name.split('_')[0].split('.')[0].lower(): a for a in bpy.data.actions if a not in c0}; s.frente = frente; print('ESPECIE', glb, {k: tuple(a.frame_range) for k, a in s.ac.items()}, flush=True)
        for o in n: o.hide_render = True
    def nasce(s, nome, esc, tom=None, neve=0, onde=None): return Bicho(s, nome, esc, tom, neve, onde)
class Bicho:
    """uma cópia com relógio próprio. onde(q) -> x, y, rumo (radianos, para onde o nariz aponta), z opcional"""
    todos = []
    def __init__(s, E, nome, esc, tom, neve, onde):
        s.E, s.esc, s.onde = E, esc, onde; s.arm = arm = E.arm.copy(); arm.name = nome; arm.hide_render = False; sc.collection.objects.link(arm); arm.animation_data_clear(); arm.animation_data_create(); arm.parent = None; s.eixo = bpy.data.objects.new(nome + '_eixo', None); sc.collection.objects.link(s.eixo); arm.parent = s.eixo; arm.matrix_parent_inverse.identity(); bpy.context.view_layer.update(); s.base = E.arm.matrix_world.copy() if E.arm.parent and abs(E.arm.matrix_world.to_scale().x - 1) > .01 else None
        if s.base: arm.matrix_basis = s.base   # o polvo vem dentro de um no com escala 0,028
        s.eixo.scale = [esc] * 3; s.mal = []; s.inclina = 0; s.livre = None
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
        if s.livre: s.livre(s, q)
        x, y, g, *z = s.onde(q); g = g - s.E.frente; b = s.arm.pose.bones['raiz']; d = (b.matrix @ b.bone.matrix_local.inverted()).translation; c, sn = math.cos(g), math.sin(g); s.eixo.location = (x - (c * d.x - sn * d.y) * s.esc, y - (sn * d.x + c * d.y) * s.esc, z[0] if z else alt(x, y)); s.eixo.rotation_euler = (s.inclina, 0, g)
    bpy.context.view_layer.update()
    for o in Octo.todos: o.pose(q, alt)
def amostra(s, acao, f, peso=1.):
    """põe no bicho a pose da ação no quadro f, sem trilha de animação (para misturar com pose calculada)"""
    a = s.E.ac[acao]; f0, f1 = a.frame_range; f = f0 + (f - f0) % (f1 - f0); L = {}
    for c in a.fcurves:
        if c.data_path.startswith('pose.bones["'): _, n, r = c.data_path.split('"'); L.setdefault((n, r[2:]), {})[c.array_index] = c.evaluate(f)
    for (n, k), v in L.items():
        b = s.arm.pose.bones.get(n)
        if not b: continue
        if k == 'rotation_quaternion': b.rotation_mode = 'QUATERNION'
        o = getattr(b, k); z = o.copy() if hasattr(o, 'copy') else Vector(o); nv = type(z)([v.get(i, z[i]) for i in range(len(z))]); setattr(b, k, z.slerp(nv, peso) if k == 'rotation_quaternion' else z.lerp(nv, peso))
def penas(s, n=13, comp=.27):
    """asa de voo: penas longas presas na borda de trás da nadadeira, com chave 'fechada' para quando a asa está recolhida"""
    bo = s.arm.data.bones; V, F, G, K = [], [], [], []; sd = random.Random(2)
    for lado in 'LR':
        b1, b2 = bo['asa_1.' + lado], bo['asa_2.' + lado]; p1, p2 = b1.head_local, b2.head_local; t2 = (p2 - p1).normalized(); pt = p2 + t2 * ((p2 - p1).length * 1.15); y = Vector((0, 1, 0))
        for i in range(n * 2):
            u = i / (n * 2 - 1); seg = b1 if u < .42 else b2; c = p1.lerp(pt, .10 + .88 * u); tt = t2; yy = (y - tt * y.dot(tt)).normalized(); nn = tt.cross(yy); ab = yy.lerp(tt, .12 + .95 * u ** 2.2).normalized(); fe = (tt + yy * .10).normalized(); L = comp * (.62 + .55 * math.sin(min(1, u * 1.15) * 1.75)) * sd.uniform(.95, 1.05); la = .024 * (1 + .25 * (1 - u)); k0 = len(V); off = nn * (.004 * (i % 2) + .002 * (i % 3)); c = c + yy * .012
            for j in range(9):
                v = j / 8; w = la * (1 - max(0, (v - .55) / .45) ** 2.2) ** .5 * (.55 + .45 * min(1, v * 5)) if v < 1 else .001
                for m in (-1, 0, 1):
                    for lst, d, cu in ((V, ab, 1), (K, fe, .04)): sd_ = nn.cross(d).normalized(); lst.append(c + off + d * (L * v * cu) + sd_ * (w * m * (.5 + .5 * cu)) + cu * nn * (.10 * L * v * v * (-1) + (.004 if m == 0 else 0)))
                    G.append(seg.name)
            for j in range(8):
                for m in range(2): a = k0 + j * 3 + m; F.append((a, a + 1, a + 4, a + 3))
    me = bpy.data.meshes.new('penas'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('penas', me); sc.collection.objects.link(o); o.parent = s.arm
    for g in set(G): vg = o.vertex_groups.new(name=g); vg.add([i for i, x in enumerate(G) if x == g], 1, 'REPLACE')
    o.shape_key_add(name='aberta'); k = o.shape_key_add(name='fechada'); [setattr(k.data[i], 'co', v) for i, v in enumerate(K)]; md = o.modifiers.new('a', 'ARMATURE'); md.object = s.arm
    M, nt, b = material('pena'); nt.links.new(mistura(nt, ruido(nt, 9, 6, .3, .7, 'Object'), (.020, .021, .026), (.075, .070, .070)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; me.materials.append(M); s.penas = k; s.mal.append(o); return o
def asas(s, k, sobe, ext=1.55, corda=1.25, recuo=.12):
    """abre as duas asas de lado (k de 0 a 1), com a batida no ângulo sobe (rad, para as costas)"""
    PB, bo = s.arm.pose.bones, s.arm.data.bones; bpy.context.view_layer.update()
    for sg, lado in ((1, 'L'), (-1, 'R')):
        a, b = 'asa_1.' + lado, 'asa_2.' + lado; sg = 1 if bo[a].head_local.x > 0 else -1; pai = PB[a].parent; Mp = pai.matrix.copy(); DP = Mp @ pai.bone.matrix_local.inverted(); q = None
        for i, n in enumerate((a, b)):
            r = bo[n]; t0 = r.matrix_local.to_3x3().col[1].normalized(); c0 = Vector((0, 1, 0)); c0 = (c0 - t0 * c0.dot(t0)).normalized(); f = sobe * (1 if i == 0 else 1.55) - (.0 if i == 0 else .10); t1 = Vector((sg * math.cos(f), math.sin(f), -recuo * (1 if i == 0 else 2.4))).normalized(); c1 = Vector((0, 0, -1)); c1 = (c1 - t1 * c1.dot(t1)).normalized(); R = Matrix((t1, c1, t1.cross(c1))).transposed() @ Matrix((t0, c0, t0.cross(c0))); R = Matrix.Identity(3).to_quaternion().slerp(R.to_quaternion(), k).to_matrix(); e, c = mix(1, ext, k), mix(1, corda, k); F0 = Matrix((t0, c0, t0.cross(c0))).transposed(); S_ = F0 @ Matrix.Diagonal((e, c, c)) @ F0.transposed(); p = r.head_local; A = R @ S_; q = p if q is None else q; M = DP @ Matrix.Translation(q) @ A.to_4x4() @ Matrix.Translation(-p) @ r.matrix_local; PB[n].matrix_basis = (Mp @ r.parent.matrix_local.inverted() @ r.matrix_local).inverted() @ M; Mp = M
            if i == 0: q = q + A @ (bo[b].head_local - p)
def repouso(s):
    """guarda em cada vértice a posição de descanso, para pintar marcas que acompanham o corpo"""
    for c in s.mal:
        if c.data.users > 1: c.data = c.data.copy()
        if 'repouso' not in c.data.attributes: a = c.data.attributes.new('repouso', 'FLOAT_VECTOR', 'POINT'); co = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get('co', co); a.data.foreach_set('vector', co)
        for i, mt in enumerate(c.data.materials):
            if mt and mt.users > 1: c.data.materials[i] = mt.copy()
    return [(mt.node_tree, next(x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')) for c in s.mal for mt in c.data.materials if mt]
def eixos(nt): a = no(nt, 'ShaderNodeAttribute', attribute_name='repouso'); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(a.outputs['Vector'], z.inputs[0]); return a.outputs['Vector'], z.outputs['X'], z.outputs['Y'], z.outputs['Z']
def faixa_(nt, v, a, b): m = no(nt, 'ShaderNodeMapRange'); m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b; nt.links.new(v, m.inputs['Value']); return m.outputs['Result']
def cor_de(nt, b): i = b.inputs['Base Color']; return i.links[0].from_socket if i.links else tuple(i.default_value)[:3]
def espiral(s, cor=(.90, .55, .08)):
    """a marca do Taru: espiral dourada na face de fora da pinça grande"""
    for nt, b in repouso(s):
        v, x, y, z = eixos(nt); r = no(nt, 'ShaderNodeTexNoise'); r.inputs['Scale'].default_value = 45; nt.links.new(v, r.inputs['Vector']); w = conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', r.outputs['Fac'], .5), .009); Y, Z = conta(nt, 'ADD', conta(nt, 'SUBTRACT', y, -.005), w), conta(nt, 'SUBTRACT', z, .475); R = conta(nt, 'SQRT', conta(nt, 'ADD', conta(nt, 'MULTIPLY', Y, Y), conta(nt, 'MULTIPLY', Z, Z))); A = conta(nt, 'DIVIDE', conta(nt, 'ARCTAN2', Z, Y), 2 * math.pi); u = conta(nt, 'SUBTRACT', conta(nt, 'DIVIDE', R, .0275), A); d = conta(nt, 'ABSOLUTE', conta(nt, 'SUBTRACT', conta(nt, 'FRACT', u), .5)); f = conta(nt, 'MULTIPLY', conta(nt, 'MULTIPLY', faixa_(nt, d, .19, .13), faixa_(nt, R, .074, .066)), faixa_(nt, x, -.325, -.338)); fo_ = no(nt, 'ShaderNodeValue'); fo_.outputs[0].default_value = 1; s.forca = getattr(s, 'forca', []) + [fo_.outputs[0]]; f = conta(nt, 'MULTIPLY', conta(nt, 'MULTIPLY', f, faixa_(nt, R, .006, .010)), fo_.outputs[0]); nt.links.new(mistura(nt, f, cor_de(nt, b), cor), b.inputs['Base Color']); nt.links.new(mistura(nt, f, (0, 0, 0), (.34, .18, .015)), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
def casca_clara(s, k=.75):
    for nt, b in repouso(s): v, x, y, z = eixos(nt); f = conta(nt, 'MULTIPLY', conta(nt, 'MULTIPLY', faixa_(nt, z, .34, .40), faixa_(nt, conta(nt, 'ABSOLUTE', x), .215, .19)), k); c = cor_de(nt, b); nt.links.new(mistura(nt, conta(nt, 'MULTIPLY', f, ruido(nt, 7, 8, .25, .5, 'Object')), c, mistura(nt, .30, (.80, .74, .62), c)), b.inputs['Base Color'])
def asas_car(s, comp=.62):
    """asa dobrável do caranguejo: dois leques de membrana com nervuras, saindo da borda de trás da casca"""
    R = []; osso = s.arm.data.bones['corpo']
    for sg in (1, -1):
        N, K = 28, 14; V = []; F = []
        for i in range(N + 1):
            a = i / N; an = mix(-.30, 1.35, a); L = comp * (.55 + .45 * math.sin(math.pi * (.18 + .74 * a)))
            for j in range(K + 1): r = j / K; V.append((sg * L * r * math.cos(an), L * r * math.sin(an), (.016 * math.cos(a * math.pi * 14)) * r + .10 * r * (1 - r)))
        for i in range(N):
            for j in range(K): k = i * (K + 1) + j; F.append((k, k + 1, k + K + 2, k + K + 1))
        me = bpy.data.meshes.new('asa'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); uv = me.uv_layers.new(); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', np.stack([(li // (K + 1)) / N, (li % (K + 1)) / K], -1).astype(np.float32).ravel()); o = bpy.data.objects.new('asa', me); sc.collection.objects.link(o); o.shape_key_add(name='aberta'); k_ = o.shape_key_add(name='fechada')
        for i, v in enumerate(V): a = (i // (K + 1)) / N; r = (i % (K + 1)) / K; k_.data[i].co = (sg * (.02 + .10 * r * (1 - a)), .30 * r * (.8 + .2 * a), .004 * a + .012 * r * (1 - r))
        M = bpy.data.materials.new('membrana'); M.use_nodes = True; nt = M.node_tree; b = nt.nodes['Principled BSDF']; t = no(nt, 'ShaderNodeTexCoord'); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(t.outputs['UV'], z.inputs[0]); n1 = conta(nt, 'ABSOLUTE', conta(nt, 'SUBTRACT', conta(nt, 'FRACT', conta(nt, 'MULTIPLY', z.outputs['X'], 14)), .5)); ve = faixa_(nt, n1, .075, .03); q = conta(nt, 'ABSOLUTE', conta(nt, 'SUBTRACT', conta(nt, 'FRACT', conta(nt, 'ADD', conta(nt, 'MULTIPLY', z.outputs['Y'], 7), conta(nt, 'MULTIPLY', z.outputs['X'], 3))), .5)); ve = conta(nt, 'MAXIMUM', ve, conta(nt, 'MULTIPLY', faixa_(nt, q, .045, .015), .6)); nt.links.new(mistura(nt, ve, (.62, .33, .16), (.16, .055, .025)), b.inputs['Base Color']); nt.links.new(conta(nt, 'ADD', conta(nt, 'MULTIPLY', ve, .5), .38), b.inputs['Alpha']); b.inputs['Roughness'].default_value = .25; tl = no(nt, 'ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = (.85, .42, .18, 1); ms = no(nt, 'ShaderNodeMixShader'); ms.inputs[0].default_value = .35; ou = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); tp = no(nt, 'ShaderNodeBsdfTransparent'); m2 = no(nt, 'ShaderNodeMixShader'); nt.links.new(conta(nt, 'ADD', conta(nt, 'MULTIPLY', ve, .35), .55), m2.inputs[0]); nt.links.new(tp.outputs[0], m2.inputs[1]); nt.links.new(tl.outputs[0], m2.inputs[2]); nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(m2.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], ou.inputs['Surface']); me.materials.append(M)
        o.parent = s.arm; R.append((o, k_, sg))
    s.asas = R
def bate(s, k, ang):
    """k = quanto a asa está aberta; ang = batida"""
    bpy.context.view_layer.update(); D = s.arm.pose.bones['corpo']; D = D.matrix @ D.bone.matrix_local.inverted()
    for o, c, sg in s.asas: c.value = 1 - k; o.matrix_local = D @ Matrix.Translation((sg * .055, .085, .435)) @ Euler((mix(.05, .25, k), -sg * ang * k, 0)).to_matrix().to_4x4(); o.hide_render = k < .02
def luz_deusa(cor, pos, alvo, tam=3.):
    o = bpy.data.objects.new('deusa', bpy.data.lights.new('deusa', 'AREA')); o.data.color = cor; o.data.size = tam; o.data.energy = 0; o.location = pos; o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); return o
class Octo:
    """polvo com os oito braços calculados: ponta presa no chão enquanto o corpo anda, ou braço solto na água. onde(q) -> x, y, rumo"""
    todos = []; BR = [('Bone168_0163', 20), ('Bone126_0122', 21), ('Bone080_078', 23), ('Bone032_031', 24), ('Bone008_06', 24), ('Bone057_055', 23), ('Bone105_0101', 21), ('Bone148_0143', 20)]
    def __init__(s, E, nome, esc, onde, tom=None, anel=False, grosso=None, passo=70, alto=.30, leve=0, nada=0, fase=0, palido=0):
        Bicho.todos and None; b = Bicho(E, nome, esc, tom, 0, onde); Bicho.todos.remove(b); s.b, s.arm, s.eixo, s.esc, s.onde, s.passo, s.alto, s.nada, s.fase = b, b.arm, b.eixo, esc, onde, passo, alto, nada, fase; s.grosso = grosso or {}; Octo.todos.append(s); s.arm.animation_data_clear(); s.extra = {}; s.tilt = 0; s.rnd = random.Random(nome)
        for pb in s.arm.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.matrix_basis.identity()
        for c in s.b.mal:
            c.data = c.data.copy() if not (tom or 0) else c.data
            if anel or palido:
                a = c.data.attributes.new('repouso', 'FLOAT_VECTOR', 'POINT'); co = np.empty(len(c.data.vertices) * 3, np.float32); c.data.vertices.foreach_get('co', co); B_ = np.array(b.base or Matrix(), np.float32); co = (co.reshape(-1, 3) @ B_[:3, :3].T + B_[:3, 3]).astype(np.float32).ravel(); a.data.foreach_set('vector', co)
                for i, mt in enumerate(c.data.materials):
                    mt = mt.copy(); c.data.materials[i] = mt; nt = mt.node_tree; bs = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); at = no(nt, 'ShaderNodeAttribute', attribute_name='repouso')
                    if palido: nt.links.new(mistura(nt, conta(nt, 'MULTIPLY', ruido(nt, 6 * (b.base.to_scale().x if b.base else 1), 5, .25, .6, 'Object'), palido * .74), bs.inputs['Base Color'].links[0].from_socket, mistura(nt, ruido(nt, 17 * (b.base.to_scale().x if b.base else 1), 7, .36, .64, 'Object'), (.30, .205, .145), (.60, .48, .365))), bs.inputs['Base Color'])
                    if anel:
                        d = no(nt, 'ShaderNodeVectorMath', operation='DISTANCE'); d.inputs[1].default_value = (.092, 0, .672); nt.links.new(at.outputs['Vector'], d.inputs[0]); r = no(nt, 'ShaderNodeTexNoise'); r.inputs['Scale'].default_value = 60; nt.links.new(at.outputs['Vector'], r.inputs['Vector']); x = conta(nt, 'ABSOLUTE', conta(nt, 'SUBTRACT', conta(nt, 'ADD', d.outputs['Value'], conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', r.outputs['Fac'], .5), .012)), .050)); m = no(nt, 'ShaderNodeMapRange'); m.inputs['From Min'].default_value = .012; m.inputs['From Max'].default_value = .008; nt.links.new(x, m.inputs['Value']); f = m.outputs['Result']; nt.links.new(mistura(nt, f, bs.inputs['Base Color'].links[0].from_socket, (.85, .50, .06)), bs.inputs['Base Color']); nt.links.new(mistura(nt, f, bs.inputs['Emission Color'].links[0].from_socket if bs.inputs['Emission Color'].links else (0, 0, 0), (.32, .17, .015)), bs.inputs['Emission Color'])
        s.eixo.rotation_euler = (0, 0, 0); s.eixo.location = (0, 0, 0); bpy.context.view_layer.update(); W = s.arm.matrix_world.copy(); s.W0 = W; s.cad = []; bo = s.arm.data.bones; s.raiz = W @ bo['_rootJoint'].children[0].children[0].head_local if False else None
        for nome_, n in s.BR:
            k = bo[nome_]; L = [k]
            while k.children: k = k.children[0]; L.append(k)
            s.cad.append([x.name for x in L])
        s.rep = []; C = sum(((W @ bo[c[0]].head_local) for c in s.cad), Vector()) / 8; s.C = C
        for c in s.cad:
            p = [W @ bo[x].head_local for x in c]; p.append(p[-1] + (p[-1] - p[-2]) * .8); h = Vector((p[4].x - C.x, p[4].y - C.y, 0)).normalized(); s.rep.append((p, s.molduras(p, h), [(p[i + 1] - p[i]).length for i in range(len(p) - 1)], math.atan2(h.y, h.x)))
        print('POLVO', nome, 'base', bool(b.base), 'raiz', tuple(round(v, 2) for v in C), 'compr', [round(sum(r[2]), 2) for r in s.rep], 'azim', [round(math.degrees(r[3])) for r in s.rep], flush=True)
    @staticmethod
    def molduras(p, h):
        """tangente, lado e barriga (ventosas) em cada ponto, sem torcer ao longo do braço"""
        b = Vector((0, 0, 1)).cross(h).normalized(); R = []; ta = None
        for i in range(len(p) - 1):
            t = p[i + 1] - p[i]; t = t.normalized() if t.length > 1e-7 else ta
            if ta is not None: b = ta.rotation_difference(t) @ b
            b = (b - t * b.dot(t)).normalized(); n = b.cross(t); R.append(Matrix((t, b, n)).transposed()); ta = t
        return R
    def corpo(s, q): x, y, g = s.onde(q)[:3]; return x, y, g
    def pe(s, k, q, alt):
        """onde a ponta do braço k está pisando no quadro q: parada no chão ou no meio do passo"""
        az = s.rep[k][3]; fa = (k * 3 % 8) / 8 + s.fase; u = q / s.passo + fa; n = math.floor(u); f = u - n; dz = .22 * math.sin(az * 0 + k * 2.4)
        def pisa(m):
            c = (m - fa + .62) * s.passo; x, y, g = s.corpo(c); a = az + math.pi / 2 + g + dz; r = s.esc * (.62 + .09 * math.sin(k * 1.7 + m * 2.1)); X, Y = x + r * math.cos(a), y + r * math.sin(a); return Vector((X, Y, alt(X, Y)))
        a, b = pisa(n - 1), pisa(n); w = suave(f / .42); d = (b - a).length; p = a.lerp(b, w); p.z = max(p.z, alt(p.x, p.y)) + math.sin(math.pi * w) * min(.16 * s.esc, d * .55); return p, math.sin(math.pi * w) * s01(d / (.12 * s.esc))
    def pose(s, q, alt):
        x, y, g = s.corpo(q); x1, y1, _ = s.corpo(q + 6); vel = math.hypot(x1 - x, y1 - y) / 6; t = q / FPS; e = s.esc; h = s.alto * e * (1 + .035 * math.sin(t * 1.9 + s.fase * 6)); hc = sum(alt(x + .3 * e * math.cos(a), y + .3 * e * math.sin(a)) for a in (0, 1.57, 3.14, 4.71)) / 4; z = hc + h + s.nada * e + (.03 * e * math.sin(t * 1.3) if s.nada else 0); rz = g + math.pi / 2
        s.eixo.rotation_euler = (s.tilt + .03 * math.sin(t * 1.1 + s.fase), .02 * math.sin(t * .8), rz); s.eixo.location = Vector((x, y, z)) - s.eixo.rotation_euler.to_matrix() @ s.C; bpy.context.view_layer.update(); W = s.arm.matrix_world.copy(); Wi = W.inverted(); D = W @ s.W0.inverted(); RD = D.to_3x3(); bo = s.arm.data.bones; PB = s.arm.pose.bones
        for k, c in enumerate(s.cad):
            P0, M0, L, az = s.rep[k]; T = sum(L); R0 = D @ P0[0]; a = az + rz; d = Vector((math.cos(a), math.sin(a), 0)); esp = lambda u: e * (.040 * (1 - u) ** .8 + .003); ex = s.extra.get(k)
            if ex: pts = ex(q, s, R0, d, T)
            elif s.nada:   # solto na água: onda que corre da raiz para a ponta
                pts = [R0]; n_ = 60; ph = k * 1.3 + s.fase * 5; x0, y0, _ = s.corpo(max(1, q - 14)); mv = Vector((x1 - x0, y1 - y0)) / 20; jato = s01((mv.length / e - .0035) / .009); re = math.atan2(-mv.y, -mv.x) if jato > 0 else a; df = (re + .16 * (k - 3.5) / 3.5 * 2 - a + math.pi) % (2 * math.pi) - math.pi
                for i in range(n_):   # parado: o braço abre como guarda-chuva, cai e a ponta enrola para cima; andando a jato: todos escorrem para trás
                    u = i / n_; on = math.sin(5.2 * u - t * 1.5 + ph); th = (mix(-.90, -.02, s01(u / .16)) - 1.25 * s01((u - .14) / .42) ** 1.2) + (.06 + .52 * u) * on + 3.4 * max(0, u - .52) ** 1.25 * (1 + .35 * math.sin(t * .8 + ph)); a_ = a + (.55 * math.sin(3.4 * u - t * 1.0 + ph * 1.7) + .9 * (1 if k % 2 else -1) * max(0, u - .6)) * u
                    th = mix(th, mix(-.90, -.06, s01(u / .24)) + .20 * math.sin(6 * u - t * 3.2 + ph) * u, jato * .9); a_ = a_ + df * jato * suave(s01((u - .05) / .40)); pts.append(pts[-1] + Vector((math.cos(a_) * math.cos(th), math.sin(a_) * math.cos(th), math.sin(th))) * (T / n_ * 1.02))
                for p in pts: p.z = max(p.z, alt(p.x, p.y) + esp(.6))
            else:
                F, ar = s.pe(k, q, alt); v = F - R0; hv = Vector((v.x, v.y, 0)); lh = max(hv.length, 1e-3); hd = hv / lh; B1 = R0 + (d * .5 + hd * .5) * (.36 * e) + Vector((0, 0, .045 * e)); B2 = F - hd * min(.34 * e, .62 * lh) + Vector((0, 0, .030 * e + .10 * e * ar)); F = F + Vector((0, 0, esp(.45))); pts = []
                for i in range(25): u = i / 24; w = 1 - u; pts.append(R0 * w ** 3 + B1 * (3 * w * w * u) + B2 * (3 * w * u * u) + F * u ** 3)
                aa = math.atan2(hd.y, hd.x); p = pts[-1].copy(); ph = k * 2.1; sg = 1 if k % 2 else -1; resto = max(0, T - .95 * sum((pts[i + 1] - pts[i]).length for i in range(24))); n_ = 36; ds = max(.001, resto / n_) * 1.06; z_ = 0
                for i in range(n_): u = i / n_; aa += sg * ds / e * (1.1 + 7.5 * u ** 2.2 + 1.3 * math.sin(t * .9 + ph + u * 4)); p = p + Vector((math.cos(aa), math.sin(aa), 0)) * ds; z_ = ar * .16 * e * math.sin(min(1, u * 1.6) * 1.57) + .02 * e * u * (1 + math.sin(t * 1.4 + ph)); p.z = alt(p.x, p.y) + esp(.45 + .55 * u) + z_; pts.append(p.copy())
                for _ in range(5):   # tornozelo redondo, sem quina
                    pts[17:36] = [pts[i].lerp((pts[i - 1] + pts[i + 1]) * .5, .8) for i in range(17, 36)]
                for i in range(17, 36): pts[i].z = max(pts[i].z, alt(pts[i].x, pts[i].y) + esp(.45))
            # reparte a curva no comprimento dos ossos
            ac = [0]
            for i in range(len(pts) - 1): ac.append(ac[-1] + (pts[i + 1] - pts[i]).length)
            q_ = []; j = 0; pos = 0
            for l in [0] + L:
                pos += l
                while j < len(ac) - 2 and ac[j + 1] < pos: j += 1
                q_.append(pts[j].lerp(pts[j + 1], (pos - ac[j]) / max(1e-6, ac[j + 1] - ac[j])))
            M1 = s.molduras(q_, d); pai = PB[c[0]].parent; Mp = pai.bone.matrix_local.copy(); Mp0 = Mp
            for i, nome in enumerate(c):
                R = M1[i] @ M0[i].transposed(); gr = s.grosso.get(k, 1) if isinstance(s.grosso, dict) else 1; gr = 1 + (gr - 1) * min(1, i / 3) * (1 - i / len(c)) ** .5; A = Matrix.Translation(q_[i]) @ (R * gr).to_4x4() @ Matrix.Translation(-P0[i]); M = Wi @ A @ s.W0 @ bo[nome].matrix_local; r = bo[nome]; PB[nome].matrix_basis = (Mp @ r.parent.matrix_local.inverted() @ r.matrix_local).inverted() @ M; Mp = M
        k = .5 + .5 * math.sin(t * 2.3 + s.fase * 7)
        for i, nome in enumerate(('Bone004_02', 'Bone005_03')): PB[nome].scale = (1 + .035 * k,) * 3
        PB['Bone003_01'].rotation_quaternion = Euler((.05 * math.sin(t * 1.1), 0, .06 * math.sin(t * .7 + 1))).to_quaternion()
        bpy.context.view_layer.update()
def caustica(mt, forca=1.6, esc=1.5):
    """luz da água dançando em tudo que está virado para cima"""
    nt = mt.node_tree; b = next((x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'), None)
    if not b: return []
    g = no(nt, 'ShaderNodeNewGeometry'); w = no(nt, 'ShaderNodeValue'); r = no(nt, 'ShaderNodeTexNoise', noise_dimensions='4D'); r.inputs['Scale'].default_value = esc * .8; nt.links.new(g.outputs['Position'], r.inputs['Vector']); nt.links.new(w.outputs[0], r.inputs['W']); a = no(nt, 'ShaderNodeVectorMath', operation='ADD'); nt.links.new(g.outputs['Position'], a.inputs[0]); e = no(nt, 'ShaderNodeVectorMath', operation='SCALE'); nt.links.new(r.outputs['Color'], e.inputs[0]); e.inputs['Scale'].default_value = .55; nt.links.new(e.outputs[0], a.inputs[1]); m = no(nt, 'ShaderNodeVectorMath', operation='MULTIPLY'); nt.links.new(a.outputs[0], m.inputs[0]); m.inputs[1].default_value = (1, 1, .15); v = no(nt, 'ShaderNodeTexVoronoi', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = esc; v.inputs['Smoothness'].default_value = .35; nt.links.new(m.outputs[0], v.inputs['Vector']); p = conta(nt, 'POWER', conta(nt, 'MULTIPLY', v.outputs['Distance'], 1.25), 3.4); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'], z.inputs[0]); f = conta(nt, 'MULTIPLY', p, conta(nt, 'MAXIMUM', conta(nt, 'ADD', z.outputs['Z'], .15), 0)); k = conta(nt, 'ADD', .72, conta(nt, 'MULTIPLY', f, forca)); s = b.inputs['Base Color']; c = s.links[0].from_socket if s.links else tuple(s.default_value)[:3]; vv = no(nt, 'ShaderNodeCombineXYZ'); [nt.links.new(k, i) for i in vv.inputs]; x = no(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); x.inputs['Factor'].default_value = 1; nt.links.new(vv.outputs[0], x.inputs['B'])
    if isinstance(c, tuple): x.inputs['A'].default_value = (*c, 1)
    else: nt.links.new(c, x.inputs['A'])
    nt.links.new(x.outputs['Result'], s); return [w.outputs[0]]
def ceu_foto(nome, forca, giro=0, lampada=3., cor=(1, .86, .68), ang=.02):
    """céu fotografado; devolve a direção do sol achada no próprio céu, com uma lâmpada no mesmo lugar"""
    w = bpy.data.worlds.new('ceu'); sc.world = w; w.use_nodes = True; nt = w.node_tree; e = no(nt, 'ShaderNodeTexEnvironment'); im = bpy.data.images.load(f'{P}/{nome}.hdr'); e.image = im; W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); lu = a.reshape(H, W, 4)[..., :3].sum(-1); lu = lu[:, :W // 4 * 4].reshape(H, -1, 4).mean(-1); j, i = np.unravel_index(lu.argmax(), lu.shape); th = (j + .5) / H * math.pi - math.pi / 2; ph = -((i + .5) / lu.shape[1] * 2 * math.pi) + math.pi + giro; ph = math.pi - (i + .5) / lu.shape[1] * 2 * math.pi + math.pi + giro if False else ph
    m = no(nt, 'ShaderNodeMapping'); m.inputs['Rotation'].default_value = (0, 0, -giro); c = no(nt, 'ShaderNodeTexCoord'); nt.links.new(c.outputs['Generated'], m.inputs['Vector']); nt.links.new(m.outputs['Vector'], e.inputs['Vector']); cl = mistura(nt, 1, e.outputs['Color'], (6, 6, 6), 'DARKEN'); nt.links.new(cl, nt.nodes['Background'].inputs['Color']); nt.nodes['Background'].inputs['Strength'].default_value = forca; d = Vector((math.cos(ph) * math.cos(th), math.sin(ph) * math.cos(th), math.sin(th))); print('SOL DO CEU', nome, tuple(round(v, 2) for v in d), 'altura', round(math.degrees(th)), flush=True); return d, sol(d, lampada, cor, ang)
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
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 960, 540; c = sc.cycles; c.samples = AM; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; [hasattr(c, k_) and setattr(c, k_, v_) for k_, v_ in (('denoising_use_gpu', bool(os.environ.get('GPU'))), ('denoising_prefilter', 'FAST'), ('denoising_quality', 'BALANCED'))]; c.max_bounces = REB; c.diffuse_bounces = c.glossy_bounces = min(2, REB); c.transmission_bounces = min(4, REB); c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
    if os.environ.get('GPU'):   # placa de vídeo do Colab
        pf = bpy.context.preferences.addons['cycles'].preferences
        for tp in ('OPTIX', 'CUDA'):
            try: pf.compute_device_type = tp; pf.get_devices(); usa = [d for d in pf.devices if d.type == tp]
            except TypeError: continue
            if usa: break
        for d in pf.devices: d.use = d.type == pf.compute_device_type
        c.device = 'GPU'; r.use_persistent_data = False; print('GPU', pf.compute_device_type, [d.name for d in usa], flush=True)
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = look; sc.view_settings.exposure = expo; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95; L = []
    for x in Q.split(','): x, *pa = x.split('/'); a, *b = x.split('-'); L += range(int(a), int(b[0]) + 1, int(pa[0]) if pa else 1) if b else [int(a)]
    arms = [z.arm for z in Bicho.todos + Octo.todos]; pior = [0, '']; certo = {}; feitas = [0]
    def confere(cena, dg=None):   # o render avalia o quadro de novo: a pose dele tem que ser a mesma que foi calculada
        if not CONGELA[0] or dg is None: return
        for a in arms:
            e = a.evaluated_get(dg)
            for n, m in certo.get(a.name, {}).items():
                feitas[0] += 1; v = max(abs(x - y) for l, k in zip(e.pose.bones[n].matrix, m) for x, y in zip(l, k)); v > pior[0] and pior.__setitem__(slice(None), [v, f'{a.name}/{n}'])
    bpy.app.handlers.frame_change_post.append(confere)
    for o_ in bpy.data.objects:   # brilho de pele ou neblina em malha grande nao e lampada: sem isto a conta das luzes leva 22 s por quadro
        if o_.type == 'MESH' and len(o_.data.polygons) > 3000:
            for m_ in o_.data.materials:
                if m_ and hasattr(m_, 'cycles'): m_.cycles.emission_sampling = 'NONE'
    import time; TP = [0, 0]
    for q in L:
        t0 = time.time()
        for a in arms:
            if a.animation_data: a.animation_data.use_nla = True
        CONGELA[0] = False; d_ = globals().get('desenho', lambda v: v)(q); sc.frame_set(int(d_), subframe=d_ - int(d_)); quadro(d_)
        for a in arms:
            if a.animation_data: a.animation_data.use_nla = False
        CONGELA[0] = True; bpy.context.view_layer.update(); certo.clear(); certo.update({a.name: {b.name: b.matrix.copy() for b in a.pose.bones} for a in arms}); t1 = time.time()
        r.filepath = f'{S}/{q:05d}.jpg'; 'antes_de_gravar' in globals() and antes_de_gravar(q); bpy.ops.render.render(write_still=True); TP[0] += t1 - t0; TP[1] += time.time() - t1
    print('TEMPO por quadro: conta', round(TP[0] / max(1, len(L)), 2), 's, imagem', round(TP[1] / max(1, len(L)), 2), 's', flush=True)
    print('POSE NO RENDER: maior diferença', round(pior[0], 5), pior[1], 'em', feitas[0], 'ossos', flush=True); assert pior[0] < .02 and (feitas[0] or not arms), 'a pose do render não é a calculada'
