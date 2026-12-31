# cena A PEDRA: blender -b -P esp_pedra.py -- <pasta> <saida> <quadros ex. 10,200 ou 1-120> [amostras]
# 60 qps. O bicho doente fica no buraco, em primeiro plano; a familia larga a concha na pedra e vai embora.
import bpy, sys, math, random
from mathutils import Vector, noise
P, S, Q, *_r = sys.argv[sys.argv.index('--') + 1:]; AM = int(_r[0]) if _r else 24
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; FPS = 60; sc.render.fps = FPS
s01 = lambda x: max(0, min(1, x)); suave = lambda x: s01(x) ** 3 * (s01(x) * (s01(x) * 6 - 15) + 10); vai = lambda t, a, b: suave((t - a) / (b - a)); mix = lambda a, b, k: a + (b - a) * k
# --- chao: areia com ondulacao, um buraco para o doente
BUR = Vector((0, 0)); PED = Vector((-2.35, 3.3))
def alt(x, y):
    h = .10 * noise.noise(Vector((x * .35, y * .35, 1))) + .028 * noise.noise(Vector((x * 1.3, y * 1.3, 5))) + .008 * noise.noise(Vector((x * 5, y * 5, 9)))
    d = math.hypot(x, y); h += -.16 * math.exp(-(d / .55) ** 4) + .05 * math.exp(-((d - .82) / .2) ** 2); return h
def chao():
    N = 420; T = 26; V = []; F = []
    for j in range(N + 1):
        for i in range(N + 1): a, b = 2 * i / N - 1, 2 * j / N - 1; x, y = T / 2 * (abs(a) ** 2.1) * (1 if a > 0 else -1), T / 2 * (abs(b) ** 2.1) * (1 if b > 0 else -1); V.append((x, y, alt(x, y)))
    for j in range(N):
        for i in range(N): k = j * (N + 1) + i; F.append((k, k + 1, k + N + 2, k + N + 1))
    m = bpy.data.meshes.new('chao'); m.from_pydata(V, [], F); m.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('chao', m); sc.collection.objects.link(o)
    M = bpy.data.materials.new('areia'); M.use_nodes = True; n = M.node_tree; b = n.nodes['Principled BSDF']; g = n.nodes.new('ShaderNodeNewGeometry')
    def im(s, esc, dado=True):
        mp = n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (esc,) * 3; n.links.new(g.outputs['Position'], mp.inputs['Vector']); t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{P}/sand_01_{s}.jpg', check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if dado else 'sRGB'; n.links.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    c1, c2 = im('cor', .62, False), im('cor', .17, False); mx = n.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['Factor'].default_value = .4; n.links.new(c1.outputs['Color'], mx.inputs['A']); n.links.new(c2.outputs['Color'], mx.inputs['B'])
    hs = n.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .85; hs.inputs['Value'].default_value = 1.05; n.links.new(mx.outputs['Result'], hs.inputs['Color']); n.links.new(hs.outputs['Color'], b.inputs['Base Color'])
    n.links.new(im('asp', .62).outputs['Color'], b.inputs['Roughness']); bp = n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .75; bp.inputs['Distance'].default_value = .03; n.links.new(im('alt', .62).outputs['Color'], bp.inputs['Height']); n.links.new(bp.outputs['Normal'], b.inputs['Normal']); m.materials.append(M)
chao()
def modelo(n):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{P}/{n}/{n}.gltf'); return [o for o in bpy.data.objects if o not in a and o.type == 'MESH']
def poe(o, p, esc, giro=0, afunda=.0):
    c = o.copy(); c.parent = None; sc.collection.objects.link(c); c.rotation_mode = 'XYZ'; c.rotation_euler = (o.rotation_euler if o.rotation_mode == 'XYZ' else o.rotation_quaternion.to_euler()); c.rotation_euler.z += giro; c.scale = [esc] * 3; c.location = (0, 0, 0); bpy.context.view_layer.update()
    B = [c.matrix_world @ Vector(q) for q in c.bound_box]; lo = Vector([min(q[i] for q in B) for i in range(3)]); hi = Vector([max(q[i] for q in B) for i in range(3)]); c.location = (p[0] - (lo.x + hi.x) / 2, p[1] - (lo.y + hi.y) / 2, alt(*p) - lo.z - afunda * (hi.z - lo.z)); return c, hi - lo
L9 = modelo('rock_09'); LB = modelo('namaqualand_boulder_02'); LS = modelo('namaqualand_boulder_05')
def lado(L): return max(max(o.dimensions) for o in L)
bpy.context.view_layer.update()
pedra, dim = poe(LS[0], PED, 1.75 / lado(LS), .5, .16); bpy.context.view_layer.update()
random.seed(7)
for (x, y, e, g) in [(-6.5, 9.5, 5.0, .3), (5.6, 10.5, 6.0, 2.2), (9.5, 5.5, 3.4, 4.0), (-9.5, 4.2, 3.0, 1.2)]: poe(LB[0], (x, y), e / lado(LB), g, .12)
for i in range(46):
    r, a = random.uniform(1.25, 7.5), random.uniform(0, 6.28); x, y = r * math.cos(a), r * math.sin(a)
    if (Vector((x, y)) - PED).length < 1.25 or (abs(x + .3 * y) < .9 and y < 0): continue
    poe(L9[0], (x, y), random.uniform(.05, .26) * (1 if r > 2 else .5) / lado(L9), random.uniform(0, 6), .3)
for o in L9 + LB + LS: o.hide_render = True
# altura real da pedra debaixo de um ponto
def topo(x, y):
    dg = bpy.context.evaluated_depsgraph_get(); ok, p, *_ = sc.ray_cast(dg, Vector((x, y, 6)), Vector((0, 0, -1))); return p.z if ok else alt(x, y)
# --- caranguejos: cada um e uma copia com o seu proprio relogio
a0 = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{P}/caranguejo.glb'); novos = [o for o in bpy.data.objects if o not in a0]; ARM = next(o for o in novos if o.type == 'ARMATURE'); MAL = [o for o in novos if o.type == 'MESH' and o.find_armature() == ARM]
AC = {k: next(a for a in bpy.data.actions if a.name.split('_')[0].split('.')[0].lower() == k) for k in ('parado', 'anda', 'larga', 'doente', 'vira')}; print('ACOES', {k: tuple(a.frame_range) for k, a in AC.items()})
def bicho(nome, esc, tom=(1, 1, 1)):
    arm = ARM.copy(); arm.name = nome; sc.collection.objects.link(arm); arm.animation_data_clear(); arm.animation_data_create(); arm.parent = None
    eixo = bpy.data.objects.new(nome + '_eixo', None); sc.collection.objects.link(eixo); arm.parent = eixo; arm.matrix_parent_inverse.identity(); eixo.scale = [esc] * 3
    for m in MAL:
        c = m.copy(); sc.collection.objects.link(c); c.parent = arm
        for md in c.modifiers:
            if md.type == 'ARMATURE': md.object = arm
        if tom != (1, 1, 1):
            c.data = m.data.copy()
            for i, mt in enumerate(c.data.materials):
                if not mt: continue
                mt = mt.copy(); c.data.materials[i] = mt; b = next((x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                if b and b.inputs['Base Color'].links: l = b.inputs['Base Color'].links[0]; s = l.from_socket; mu = mt.node_tree.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1; mu.inputs['B'].default_value = (*tom, 1); mt.node_tree.links.new(s, mu.inputs['A']); mt.node_tree.links.new(mu.outputs['Result'], b.inputs['Base Color'])
    return eixo, arm
def faixa(arm, acao, ini, vel=1.0, rep=1.0, corte=0, mist=9):
    """toca a acao a partir do quadro ini (60 qps); as acoes foram feitas a 30, entao escala 2/vel"""
    a = AC[acao]; tr = arm.animation_data.nla_tracks.new(); st = tr.strips.new(f'{acao}{ini}', int(ini), a); st.extrapolation = 'NOTHING' ; st.repeat = rep; st.scale = 2 / vel; st.blend_in = mist; st.use_auto_blend = False
    if hasattr(st, 'action_slot') and st.action_slot is None and getattr(a, 'slots', None): st.action_slot = a.slots[0]
    return st
def rota(e, C):
    """C: lista (quadro, x, y, giro) ; z acompanha a areia"""
    for q, x, y, g in C: e.location = (x, y, alt(x, y)); e.rotation_euler = (0, 0, g); e.keyframe_insert('location', frame=q); e.keyframe_insert('rotation_euler', frame=q)
    for f in e.animation_data.action.fcurves:
        for k in f.keyframe_points: k.interpolation = 'LINEAR'
for o in novos: o.hide_render = True
# quem ficou para tras: no buraco, de frente para a camera, palido
doe, ad = bicho('doente', .62, (.86, .88, .92)); doe.location = (0, 0, alt(0, 0) + .012); doe.rotation_euler = (.0, .04, .35); s = faixa(ad, 'doente', 1, .55, 8, mist=0); s.extrapolation = 'HOLD'
# a mae: chega de lado, larga a concha, vira, vai embora
dp = Vector((.62, -1.02)); PM = PED + dp
mae, am = bicho('mae', .92)
PASSO = .25 * .92  # quanto a raiz anda por segundo de ciclo em velocidade 1 (conferido pelo relatorio do rig: 0,125 por ciclo de meio passo)
T = dict(larga=250, solta=330, vira=395, foge=490)
rota(mae, [(1, PM.x + 1.15, PM.y - .12, math.pi), (T['larga'] - 8, PM.x, PM.y, math.pi), (T['foge'] + 4, PM.x, PM.y, math.pi), (1300, PM.x - 3.6, PM.y + 2.2, math.pi)])
faixa(am, 'anda', 1, 1.6, 7, mist=0).extrapolation = 'HOLD'; faixa(am, 'larga', T['larga']); faixa(am, 'vira', T['vira'], 1.05); faixa(am, 'anda', T['foge'], 2.0, 14).extrapolation = 'HOLD_FORWARD'
# dois da familia, mais longe, que nem chegam perto
for i, (x, y, g, e, v) in enumerate([(-4.3, 5.2, 2.7, .8, 1.7), (-4.9, 4.3, 3.4, .55, 2.1)]):
    b, a = bicho(f'irmao{i}', e); st = faixa(a, 'parado', 1 - 40 * i, 1, 6, mist=0); st.extrapolation = 'HOLD'; faixa(a, 'anda', 520 + 30 * i, v, 14).extrapolation = 'HOLD_FORWARD'; rota(b, [(1, x, y, g), (520 + 30 * i, x, y, g), (1300, x - 2.6, y + 2.3, g)])
# --- a concha com a comida
def concha():
    V, F, N, R = [], [], 40, 16
    for r in range(R + 1):
        for a in range(N): t = r / R; w = a / N * 2 * math.pi; rr = .15 * t * (1 + .05 * math.cos(w * 11) * t) * (1 + .18 * math.cos(w)); V.append((rr * math.cos(w), rr * math.sin(w), .075 * t ** 2.1 + .004 * math.cos(w * 22) * t))
    for r in range(R):
        for a in range(N): F.append((r * N + a, r * N + (a + 1) % N, (r + 1) * N + (a + 1) % N, (r + 1) * N + a))
    m = bpy.data.meshes.new('concha'); m.from_pydata(V, [], F); m.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('concha', m); sc.collection.objects.link(o); md = o.modifiers.new('g', 'SOLIDIFY'); md.thickness = .012; o.modifiers.new('s', 'SUBSURF').render_levels = 1
    M = bpy.data.materials.new('concha'); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.78, .62, .5, 1); b.inputs['Roughness'].default_value = .32; b.inputs['Coat Weight'].default_value = .35; m.materials.append(M)
    A = bpy.data.materials.new('alga'); A.use_nodes = True; b = A.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.07, .14, .035, 1); b.inputs['Roughness'].default_value = .28; b.inputs['Coat Weight'].default_value = .6
    random.seed(3)
    for i in range(16):
        cu = bpy.data.curves.new('alga', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .006; cu.extrude = .010; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(3); w = random.uniform(0, 6.28)
        for k, pt in enumerate(sp.bezier_points): rr = random.uniform(.02, .1); w += random.uniform(.6, 1.8); pt.co = (rr * math.cos(w), rr * math.sin(w), .035 + random.uniform(0, .05)); pt.handle_left_type = pt.handle_right_type = 'AUTO'
        c = bpy.data.objects.new('alga', cu); cu.materials.append(A); sc.collection.objects.link(c); c.parent = o
    return o
con = concha(); bpy.context.view_layer.update(); CP = PED + Vector((.34, -.42)); zt = topo(*CP); print('TOPO DA PEDRA', zt, 'dim', tuple(dim))
def mao(q):  # ponta da pinca grande no quadro q
    sc.frame_set(q); bpy.context.view_layer.update(); b = [x for x in am.pose.bones if 'pinca' in x.name.lower() or 'mao' in x.name.lower()]; b = max(b, key=lambda x: (am.matrix_world @ x.tail - am.matrix_world.translation).length) if b else None; return (am.matrix_world @ b.tail) if b else None
h = mao(T['solta']); print('PINCA AO SOLTAR', h, [b.name for b in am.pose.bones][:40])
con.location = (CP.x, CP.y, zt + .01); con.rotation_euler = (.05, -.06, .4)
# --- luz: ceu de verdade + sol baixo no mesmo lugar do ceu
w = bpy.data.worlds.new('ceu'); sc.world = w; w.use_nodes = True; n = w.node_tree; e = n.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{P}/goegap.hdr'); mp = n.nodes.new('ShaderNodeMapping'); tc = n.nodes.new('ShaderNodeTexCoord'); n.links.new(tc.outputs['Generated'], mp.inputs['Vector']); n.links.new(mp.outputs['Vector'], e.inputs['Vector']); n.links.new(e.outputs['Color'], n.nodes['Background'].inputs['Color']); mp.inputs['Rotation'].default_value = (0, 0, 1.2); n.nodes['Background'].inputs['Strength'].default_value = .55
sol = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); sol.data.energy = 4.6; sol.data.angle = .012; sol.data.color = (1, .74, .47); sol.rotation_euler = Vector((-.86, -.62, .34)).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(sol)
# poeira no ar, so de longe
nb = bpy.data.objects.new('ar', bpy.data.meshes.new('ar'))
# --- camera: tres planos continuos
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.dof.use_dof = True; cam.data.sensor_width = 36
def olha(q, p, a, lente, foco, f):
    cam.location = p; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y'); cam.data.lens = lente; cam.data.dof.focus_distance = foco; cam.data.dof.aperture_fstop = f
Z0 = alt(0, 0)
def camera(q):
    t = q / FPS
    if q <= 245:   # 1. por cima do doente, a familia la no fundo; o foco sai dele e vai para a mae
        k = vai(t, 0, 4.1); p = Vector((mix(1.05, .86, k), mix(-2.15, -1.98, k), Z0 + mix(.42, .5, k))); a = Vector((mix(-.28, -.75, k), mix(.6, 1.5, k), Z0 + .16)); olha(q, p, a, 40, mix(2.2, 5.6, vai(t, 1.6, 2.7)), .35)
    elif q <= 560: # 2. a pedra: solta a concha, vira as costas
        k = (q - 246) / 314; p = Vector((PED.x + mix(2.15, 1.9, k), PED.y - mix(1.75, 1.95, k), zt + mix(.42, .5, k))); a = Vector((PED.x + .28, PED.y - .55, zt + .02)); olha(q, p, a, 46, (Vector((CP.x, CP.y, zt)) - p).length, .5)
    else:          # 3. o doente olha a comida que nao alcanca
        k = (q - 561) / 340; p = Vector((mix(-.78, -.66, k), mix(-1.28, -1.2, k), Z0 + mix(.26, .3, k))); a = Vector((.02, 0, Z0 + .13)); olha(q, p, a, 58, (Vector((0, -.12, Z0 + .15)) - p).length, .45)
# --- render
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 960, 540; sc.cycles.samples = AM; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 1; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; r.use_persistent_data = True; r.use_motion_blur = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -.1; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95
L = []
for x in Q.split(','): a, *b = x.split('-'); L += range(int(a), int(b[0]) + 1) if b else [int(a)]
for q in L: sc.frame_set(q); camera(q); r.filepath = f'{S}/{q:05d}.jpg'; bpy.ops.render.render(write_still=True)
