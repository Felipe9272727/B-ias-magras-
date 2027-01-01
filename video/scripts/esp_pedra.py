# cena A PEDRA: blender -b -P esp_pedra.py -- <pasta> <saida> <quadros ex. 10,200 ou 1-120> [amostras]
# 60 qps. O bicho doente fica no buraco, em primeiro plano; a familia larga a concha na pedra e vai embora.
import bpy, sys, math, random
from mathutils import Vector, noise
P, S, Q, *_r = sys.argv[sys.argv.index('--') + 1:]; AM = int(_r[0].split(':')[0]) if _r else 24; REB = int(_r[0].split(':')[1]) if _r and ':' in _r[0] else 4; GIRO = float(_r[1]) if len(_r) > 1 else 4.8
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; FPS = 60; sc.render.fps = FPS
s01 = lambda x: max(0, min(1, x)); suave = lambda x: s01(x) ** 3 * (s01(x) * (s01(x) * 6 - 15) + 10); vai = lambda t, a, b: suave((t - a) / (b - a)); mix = lambda a, b, k: a + (b - a) * k
# --- chao: areia com ondulacao, um buraco para o doente
BUR = Vector((0, 0)); PED = Vector((-2.35, 3.3))
def alt(x, y):
    h = .10 * noise.noise(Vector((x * .35, y * .35, 1))) + .028 * noise.noise(Vector((x * 1.3, y * 1.3, 5))) + .008 * noise.noise(Vector((x * 5, y * 5, 9)))
    d = math.hypot(x, y); h += -.085 * math.exp(-(d / .62) ** 4) + .022 * math.exp(-((d - .9) / .2) ** 2); return h
def chao():
    N = 420; T = 26; V = []; F = []
    for j in range(N + 1):
        for i in range(N + 1): a, b = 2 * i / N - 1, 2 * j / N - 1; x, y = T / 2 * (abs(a) ** 2.1) * (1 if a > 0 else -1), T / 2 * (abs(b) ** 2.1) * (1 if b > 0 else -1); V.append((x, y, alt(x, y)))
    for j in range(N):
        for i in range(N): k = j * (N + 1) + i; F.append((k, k + 1, k + N + 2, k + N + 1))
    m = bpy.data.meshes.new('chao'); m.from_pydata(V, [], F); m.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('chao', m); sc.collection.objects.link(o)
    M = bpy.data.materials.new('areia'); M.use_nodes = True; n = M.node_tree; b = n.nodes['Principled BSDF']; g = n.nodes.new('ShaderNodeNewGeometry')
    def im(s, esc, dado=True, tex='sand_01'):
        mp = n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (esc,) * 3; n.links.new(g.outputs['Position'], mp.inputs['Vector']); t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{P}/{tex}_{s}.jpg', check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if dado else 'sRGB'; n.links.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    c1, c2 = im('cor', .62, False), im('cor', .17, False); mx = n.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['Factor'].default_value = .4; n.links.new(c1.outputs['Color'], mx.inputs['A']); n.links.new(c2.outputs['Color'], mx.inputs['B'])
    hs = n.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.05; hs.inputs['Value'].default_value = .62
    ru = n.nodes.new('ShaderNodeTexNoise'); ru.inputs['Scale'].default_value = .9; ru.inputs['Detail'].default_value = 7; n.links.new(g.outputs['Position'], ru.inputs['Vector']); ra = n.nodes.new('ShaderNodeMapRange'); ra.inputs['From Min'].default_value = .42; ra.inputs['From Max'].default_value = .66; ra.inputs['To Max'].default_value = .8; n.links.new(ru.outputs['Fac'], ra.inputs['Value'])
    m2 = n.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; n.links.new(ra.outputs['Result'], m2.inputs['Factor']); n.links.new(mx.outputs['Result'], m2.inputs['A']); n.links.new(im('cor', .77, False, 'brown_mud_dry').outputs['Color'], m2.inputs['B']); n.links.new(m2.outputs['Result'], hs.inputs['Color']); n.links.new(hs.outputs['Color'], b.inputs['Base Color'])
    n.links.new(im('asp', .62).outputs['Color'], b.inputs['Roughness']); bp = n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = .05; gr = n.nodes.new('ShaderNodeTexNoise'); gr.inputs['Scale'].default_value = 95; gr.inputs['Detail'].default_value = 5; n.links.new(g.outputs['Position'], gr.inputs['Vector']); b2 = n.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .55; b2.inputs['Distance'].default_value = .008; n.links.new(gr.outputs['Fac'], b2.inputs['Height']); n.links.new(b2.outputs['Normal'], bp.inputs['Normal'])
    h2 = n.nodes.new('ShaderNodeMix'); n.links.new(ra.outputs['Result'], h2.inputs['Factor']); n.links.new(im('alt', .62).outputs['Color'], h2.inputs[2]); n.links.new(im('alt', .77, True, 'brown_mud_dry').outputs['Color'], h2.inputs[3]); n.links.new(h2.outputs[0], bp.inputs['Height']); n.links.new(bp.outputs['Normal'], b.inputs['Normal']); m.materials.append(M)
chao()
def modelo(n):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{P}/{n}/{n}.gltf'); return [o for o in bpy.data.objects if o not in a and o.type == 'MESH']
def poe(o, p, esc, giro=0, afunda=.0, achata=1):
    c = o.copy(); c.parent = None; sc.collection.objects.link(c); c.rotation_mode = 'XYZ'; c.rotation_euler = (o.rotation_euler if o.rotation_mode == 'XYZ' else o.rotation_quaternion.to_euler()); c.rotation_euler.z += giro; c.scale = (esc, esc, esc * achata); c.hide_render = False; c.location = (0, 0, 0); bpy.context.view_layer.update()
    B = [c.matrix_world @ Vector(q) for q in c.bound_box]; lo = Vector([min(q[i] for q in B) for i in range(3)]); hi = Vector([max(q[i] for q in B) for i in range(3)]); c.location = (p[0] - (lo.x + hi.x) / 2, p[1] - (lo.y + hi.y) / 2, alt(*p) - lo.z - afunda * (hi.z - lo.z)); return c, hi - lo
L9 = modelo('rock_09'); LB = modelo('namaqualand_boulder_02'); LS = modelo('namaqualand_boulder_05')
def lado(L): return max(max(o.dimensions) for o in L)
bpy.context.view_layer.update()
pedra, dim = poe(LS[0], PED, 1.75 / lado(LS), .5, .66, .42); bpy.context.view_layer.update()
random.seed(7)
for (x, y, e, g) in [(-6.5, 9.5, 5.0, .3), (5.6, 10.5, 6.0, 2.2), (9.5, 5.5, 3.4, 4.0), (-9.5, 4.2, 3.0, 1.2)]: poe(LB[0], (x, y), e / lado(LB), g, .12)
for i in range(46):
    r, a = random.uniform(1.25, 7.5), random.uniform(0, 6.28); x, y = r * math.cos(a), r * math.sin(a)
    if (Vector((x, y)) - PED).length < 1.25 or (abs(x + .3 * y) < .9 and y < 0): continue
    poe(L9[0], (x, y), random.uniform(.05, .26) * (1 if r > 2 else .5) / lado(L9), random.uniform(0, 6), .3)
for i in range(260):
    r, a = random.uniform(.55, 5.5), random.uniform(0, 6.28); x, y = r * math.cos(a), r * math.sin(a)
    if (Vector((x, y)) - PED).length > 1.1: poe(L9[0], (x, y), random.uniform(.012, .05) / lado(L9), random.uniform(0, 6), .3, random.uniform(.6, 1))
for o in L9 + LB + LS: o.hide_render = True
# altura real da pedra debaixo de um ponto
def topo(x, y):
    dg = bpy.context.evaluated_depsgraph_get(); ok, p, *_ = sc.ray_cast(dg, Vector((x, y, 6)), Vector((0, 0, -1))); return p.z if ok else alt(x, y)
# --- caranguejos: cada um e uma copia com o seu proprio relogio
a0 = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{P}/caranguejo.glb'); novos = [o for o in bpy.data.objects if o not in a0]; ARM = next(o for o in novos if o.type == 'ARMATURE'); MAL = [o for o in novos if o.type == 'MESH' and o.find_armature() == ARM]
AC = {k: next(a for a in bpy.data.actions if a.name.split('_')[0].split('.')[0].lower() == k) for k in ('parado', 'anda', 'larga', 'doente', 'vira')}; print('ACOES', {k: tuple(a.frame_range) for k, a in AC.items()})
def bicho(nome, esc, tom=(1, 1, 1)):
    arm = ARM.copy(); arm.name = nome; arm.hide_render = False; sc.collection.objects.link(arm); arm.animation_data_clear(); arm.animation_data_create(); arm.parent = None
    eixo = bpy.data.objects.new(nome + '_eixo', None); sc.collection.objects.link(eixo); arm.parent = eixo; arm.matrix_parent_inverse.identity(); eixo.scale = [esc] * 3
    for m in MAL:
        c = m.copy(); c.hide_render = False; sc.collection.objects.link(c); c.parent = arm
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
    a = AC[acao]; tr = arm.animation_data.nla_tracks.new(); st = tr.strips.new(f'{acao}{ini}', int(ini), a); st.extrapolation = 'NOTHING' ; st.repeat = rep; st.scale = 1 / vel; st.blend_in = mist; st.use_auto_blend = False
    if hasattr(st, 'action_slot') and st.action_slot is None and getattr(a, 'slots', None): st.action_slot = a.slots[0]
    return st
ANDAM = []
def raiz(arm):
    b = arm.pose.bones['raiz']; d = b.matrix @ b.bone.matrix_local.inverted(); return d.translation.copy(), d.to_euler().z
def assenta(q):
    """a acao de andar desloca a raiz e volta a cada ciclo: tira esse vaivem e poe o bicho no lugar certo do caminho"""
    for e, arm, esc, onde in ANDAM:
        x, y, g, livre = onde(q); d, w = raiz(arm); g = g if livre else g - w; c, sn = math.cos(g), math.sin(g); dx, dy = d.x * esc, d.y * esc
        e.location = (x - (c * dx - sn * dy), y - (sn * dx + c * dy), alt(x, y)); e.rotation_euler = (0, 0, g)
    bpy.context.view_layer.update()
def trilha(x, y, esc, vel, q0, q, g0, g1, dur, sentido):
    """soma os passos (0,125 do tamanho por ciclo de 1 s) com o rumo mudando aos poucos"""
    for k in range(q0, max(q0, int(q))): g = mix(g0, g1, vai(k, q0, q0 + dur)); p = .125 * esc * vel / FPS * sentido; x += p * math.cos(g); y += p * math.sin(g)
    return x, y, mix(g0, g1, vai(q, q0, q0 + dur))
for o in novos: o.hide_render = True
# quem ficou para tras: no buraco, de frente para a camera, palido
doe, ad = bicho('doente', .74, (.86, .88, .92)); doe.location = (0, 0, alt(0, 0) - .03); doe.rotation_euler = (.0, .04, .35); s = faixa(ad, 'doente', 1, .55, 8, mist=0); s.extrapolation = 'HOLD'
# a mae: chega de lado, larga a concha, vira, olha para ele e vai embora
mae, am = bicho('mae', .92); EM = .92; T = dict(chega=246, larga=250, desce=292, sobe=330, vira=374, foge=466); VE, VS = 2.5, 3.0
ANDAM.append((mae, am, EM, lambda q: (0, 0, math.pi, True)))
faixa(am, 'parado', 1, 1, 6, mist=0).extrapolation = 'HOLD'; faixa(am, "anda", 1, VE, 10.2, mist=0); LG = faixa(am, 'larga', T['larga']); vi = faixa(am, 'vira', T['vira'], 1.0); vi.extrapolation = 'HOLD_FORWARD'; fg = faixa(am, 'anda', T['foge'], VS, 24, mist=8); fg.use_reverse = True
MAO = []
def ponta():
    bpy.context.view_layer.update()
    if not MAO:  # a pinca que a acao de largar abaixa: a grande
        q0 = sc.frame_current; sc.frame_set(T['larga'] + 60); b = [x.name for x in am.pose.bones if x.name.startswith('pinca') and x.name.endswith('_mao')]; MAO.append(max(b, key=lambda n: (am.matrix_world @ am.pose.bones[n].tail).y)); sc.frame_set(q0); bpy.context.view_layer.update(); print('PINCA QUE CARREGA', MAO)
    return am.matrix_world @ am.pose.bones[MAO[0]].tail
bpy.context.view_layer.update()
def topo(x, y):
    dg = bpy.context.evaluated_depsgraph_get(); ok, p, nn, _, ob, _ = sc.ray_cast(dg, Vector((x, y, 6)), Vector((0, 0, -1))); return (p.z, nn.z) if ok else (alt(x, y), 1)
XP = PED.x + .3; perfil = [(k * .03, *topo(XP, PED.y - 1.3 + k * .03)) for k in range(60)]; mx_ = max(z for _, z, _ in perfil); sobe_ = next(d for d, z, nz in perfil if z > .6 * mx_ and nz > .7); CP = Vector((XP, PED.y - 1.3 + sobe_ + .13)); zt = topo(*CP)[0]; print('PEDRA perfil', [round(z, 2) for _, z, _ in perfil][::4], 'CP', CP, zt)
# ate onde a pinca pode descer sem entrar na pedra
melhor = None
for f in range(0, 63, 3):
    sc.frame_set(T['larga'] + f); assenta(0); v = ponta(); print('PINCA', f, tuple(round(c, 3) for c in v))
    if f > 8 and melhor is None and v.z < zt + .075 or f == 60 and melhor is None: melhor = (f, v.copy())
FD, D = melhor; PM = Vector((CP.x - D.x, CP.y - D.y)); print('PARA EM', FD, 'mae em', PM)
LG.use_animated_time = True; LG.action_frame_end = 120
for q, v in ((T['larga'], 0), (T['desce'], FD), (T['desce'] + 14, FD), (T['sobe'] + 24, 0)): LG.strip_time = v; LG.keyframe_insert('strip_time', frame=q)
def onde_mae(q):
    if q < T['chega']: x, y, g = trilha(0, 0, EM, VE, 0, q, math.pi, math.pi, 1, 1); fx, fy, _ = trilha(0, 0, EM, VE, 0, T['chega'], math.pi, math.pi, 1, 1); return PM.x + x - fx, PM.y + y - fy, g, True
    if q < T['foge']: return PM.x, PM.y, math.pi, True
    return (*trilha(PM.x, PM.y, EM, VS, T['foge'], q, math.pi * 2, math.pi * 2 + .5, 60, -1), False)
ANDAM[0] = (mae, am, EM, onde_mae)
# dois da familia, mais longe, que nem chegam perto
def irmao(i, x, y, g, e, v):
    b, a = bicho(f'irmao{i}', e); sai = 500 + 40 * i; faixa(a, 'parado', 1 - 40 * i, 1, 6, mist=0).extrapolation = 'HOLD'; faixa(a, 'anda', sai, v, 30).use_reverse = True
    ANDAM.append((b, a, e, lambda q: (x, y, g, True) if q < sai else (*trilha(x, y, e, v, sai, q, g, g - .5, 80, -1), False)))
for i, c in enumerate([(-3.75, 4.9, .25, .8, 2.6), (-4.6, 4.1, .6, .55, 3.0)]): irmao(i, *c)
# --- a concha com a comida
def concha():
    V, F, N, R = [], [], 40, 16
    for r in range(R + 1):
        for a in range(N): t = r / R; w = a / N * 2 * math.pi; rr = .125 * t * (1 + .05 * math.cos(w * 11) * t) * (1 + .18 * math.cos(w)); V.append((rr * math.cos(w), rr * math.sin(w), .075 * t ** 2.1 + .004 * math.cos(w * 22) * t))
    for r in range(R):
        for a in range(N): F.append((r * N + a, r * N + (a + 1) % N, (r + 1) * N + (a + 1) % N, (r + 1) * N + a))
    m = bpy.data.meshes.new('concha'); m.from_pydata(V, [], F); m.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('concha', m); sc.collection.objects.link(o); md = o.modifiers.new('g', 'SOLIDIFY'); md.thickness = .012; o.modifiers.new('s', 'SUBSURF').render_levels = 1
    M = bpy.data.materials.new('concha'); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.78, .62, .5, 1); b.inputs['Roughness'].default_value = .32; b.inputs['Coat Weight'].default_value = .35; m.materials.append(M)
    A = bpy.data.materials.new('alga'); A.use_nodes = True; b = A.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.022, .042, .010, 1); b.inputs['Roughness'].default_value = .28; b.inputs['Coat Weight'].default_value = .6
    random.seed(3)
    for i in range(16):
        cu = bpy.data.curves.new('alga', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .006; cu.extrude = .010; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(3); w = random.uniform(0, 6.28)
        for k, pt in enumerate(sp.bezier_points): rr = random.uniform(.01, .08); w += random.uniform(.6, 1.8); pt.co = (rr * math.cos(w), rr * math.sin(w), .035 + random.uniform(0, .05)); pt.handle_left_type = pt.handle_right_type = 'AUTO'
        c = bpy.data.objects.new('alga', cu); cu.materials.append(A); sc.collection.objects.link(c); c.parent = o
    return o
con = concha(); POUSO = Vector((CP.x, CP.y, zt - .012))
def leva(q):
    """a concha vai pendurada na pinca ate a hora de soltar"""
    k = vai(q, T['desce'], T['desce'] + 9); v = ponta() - Vector((0, 0, .075)); con.location = v.lerp(POUSO, k); con.rotation_euler = (mix(.25, .05, k), mix(-.2, -.06, k), .4)
# --- luz: ceu de verdade + sol baixo no mesmo lugar do ceu
w = bpy.data.worlds.new('ceu'); sc.world = w; w.use_nodes = True; n = w.node_tree; e = n.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{P}/goegap.hdr'); mp = n.nodes.new('ShaderNodeMapping'); tc = n.nodes.new('ShaderNodeTexCoord'); n.links.new(tc.outputs['Generated'], mp.inputs['Vector']); n.links.new(mp.outputs['Vector'], e.inputs['Vector']); n.links.new(e.outputs['Color'], n.nodes['Background'].inputs['Color']); mp.inputs['Rotation'].default_value = (0, 0, GIRO); n.nodes['Background'].inputs['Strength'].default_value = .55
sol = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); sol.data.energy = 4.6; sol.data.angle = .012; sol.data.color = (1, .74, .47); sol.rotation_euler = Vector((-.9, .22, .36)).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(sol)
# poeira no ar, so de longe
nb = bpy.data.objects.new('ar', bpy.data.meshes.new('ar'))
# --- camera: tres planos continuos
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.dof.use_dof = True; cam.data.sensor_width = 36
def olha(q, p, a, lente, foco, f):
    cam.location = p; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (Vector(a) - Vector(p)).to_track_quat('-Z', 'Y'); cam.data.lens = lente; cam.data.dof.focus_distance = foco; cam.data.dof.aperture_fstop = f
Z0 = alt(0, 0); S4, S5, S6, FIM = 1005, 1245, 1470, 1740
# a deusa: um halo no ceu, so aparece no ultimo plano
CEU = Vector((-9, 60, 37)); hal = bpy.data.objects.new('halo', bpy.data.meshes.new('halo')); hal.data.from_pydata([(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(hal); hal.location = CEU; hal.rotation_euler = (0, 0, 0); hal.visible_shadow = hal.visible_diffuse = False
HM = bpy.data.materials.new('halo'); HM.use_nodes = True; hn = HM.node_tree; hn.nodes.clear(); L_ = hn.links.new; N_ = hn.nodes.new
def conta(op, a, b=None):
    m = N_('ShaderNodeMath'); m.operation = op
    for k, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[k].default_value = v
        else: L_(v, m.inputs[k])
    return m.outputs[0]
co = N_('ShaderNodeTexCoord'); sx = N_('ShaderNodeSeparateXYZ'); L_(co.outputs['Object'], sx.inputs[0]); X, Z = sx.outputs['X'], sx.outputs['Z']; RR = conta('SQRT', conta('ADD', conta('MULTIPLY', X, X), conta('MULTIPLY', Z, Z)))
def anel(r0, l, f): d = conta('DIVIDE', conta('SUBTRACT', RR, r0), l); return conta('MULTIPLY', conta('EXPONENT', conta('MULTIPLY', conta('MULTIPLY', d, d), -1)), f)
fil = N_('ShaderNodeTexNoise'); fil.noise_dimensions = '4D'; fil.inputs['Scale'].default_value = 3.2; fil.inputs['Detail'].default_value = 6; dir_ = N_('ShaderNodeVectorMath'); dir_.operation = 'NORMALIZE'; L_(co.outputs['Object'], dir_.inputs[0]); L_(dir_.outputs[0], fil.inputs['Vector'])
raios = conta('MULTIPLY', conta('MULTIPLY', conta('POWER', fil.outputs['Fac'], 3), 5), conta('EXPONENT', conta('MULTIPLY', RR, -.13)))
forca = conta('ADD', conta('ADD', conta('ADD', anel(11, .55, 1.0), anel(11.6, 2.6, .22)), conta('ADD', anel(0, 1.6, 2.2), anel(0, 5, .35))), conta('ADD', raios, anel(20, .9, .16)))
abre_ = N_('ShaderNodeValue'); borda = conta('MULTIPLY', conta('SUBTRACT', 1, conta('MINIMUM', conta('DIVIDE', RR, 29), 1)), conta('MAXIMUM', conta('MINIMUM', conta('MULTIPLY', conta('ADD', Z, 21), .16), 1), 0)); tot = conta('MULTIPLY', conta('MULTIPLY', forca, abre_.outputs[0]), borda)
em = N_('ShaderNodeEmission'); em.inputs['Color'].default_value = (.12, .95, .72, 1); L_(conta('MULTIPLY', tot, 2.4), em.inputs['Strength']); tr = N_('ShaderNodeBsdfTransparent'); ad_ = N_('ShaderNodeAddShader'); L_(em.outputs[0], ad_.inputs[0]); L_(tr.outputs[0], ad_.inputs[1]); ou = N_('ShaderNodeOutputMaterial'); L_(ad_.outputs[0], ou.inputs['Surface']); hal.data.materials.append(HM)
FAMILIA = [o for e, a, *_ in ANDAM for o in a.children_recursive if o.type == 'MESH']
AZ, EL = math.atan2(.22, -.9), math.asin(.36 / math.sqrt(.9 ** 2 + .22 ** 2 + .36 ** 2))
def luz(q):
    '''o sol fica parado, menos no seculo que passa: ai ele da a volta varias vezes em cima da pedra'''
    az, el, b, ceu = AZ, EL, 1, .55
    if S4 <= q < S5:
        w = 2 * math.pi * 2 * vai(q, S4 + 14, S5 - 14); al = math.sin(w + .42); az = AZ - w; el = max(.03, .9 * al); b = suave((al + .25) / .75); ceu = .16 + .39 * b
    v = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); sol.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); sol.data.energy = 4.6 * b; n.nodes['Background'].inputs['Strength'].default_value = ceu; mp.inputs['Rotation'].default_value = (0, 0, GIRO)
    k = vai(q, S6 + 45, S6 + 130); abre_.outputs[0].default_value = k * (1 + .06 * math.sin(q * .05)); fil.inputs['W'].default_value = q * .006; hal.hide_render = k <= 0
    
    for o in FAMILIA: o.hide_render = q >= S4
def camera(q):
    t = q / FPS
    if q <= 245:   # 1. por cima do doente, a familia la no fundo; o foco sai dele e vai para a mae
        k = vai(t, 0, 4.1); p = Vector((mix(1.05, .86, k), mix(-1.95, -1.72, k), Z0 + mix(.5, .6, k))); a = Vector((mix(-.28, -.75, k), mix(.6, 1.5, k), Z0 + .26)); olha(q, p, a, 40, mix(2.2, 4.6, vai(t, 1.6, 2.7)), 1.1)
    elif q <= 560: # 2. a pedra: solta a concha, vira as costas
        k = (q - 246) / 314; p = Vector((PED.x + mix(1.75, 1.95, k), PED.y - mix(2.1, 1.95, k), zt + mix(.34, .42, k))); a = Vector((PED.x + mix(.25, .4, k), PED.y - .3, zt + .24)); olha(q, p, a, 46, (Vector((CP.x, CP.y, zt)) - p).length, 1.6)
    elif q >= S6:   # 6. sobe do bicho para o ceu
        k = vai(q, S6, S6 + 150); p = Vector((.62, -2.1, Z0 + .5)); a = Vector((0, 0, Z0 + .15)).lerp(CEU + Vector((0, 0, -5)), 0); d0 = (a - p).normalized(); d1 = (CEU + Vector((0, 0, -4)) - p).normalized(); d = d0.lerp(d1, k); olha(q, p, p + d * 10, mix(42, 34, k), mix(2.1, 40, vai(q, S6 + 10, S6 + 70)), 1.4)
    elif q >= S5:   # 5. sozinho, visto de cima, a camera subindo devagar
        k = (q - S5) / (S6 - S5); p = Vector((mix(.5, .9, k), mix(-1.5, -2.3, k), Z0 + mix(1.9, 3.3, k))); olha(q, p, Vector((-.1, .25, Z0)), 40, p.length, 3)
    elif q >= S4:   # 4. cem anos na mesma pedra, camera parada
        k = (q - S4) / (S5 - S4); p = Vector((PED.x + mix(1.5, 1.42, k), PED.y - mix(2.0, 1.92, k), zt + .36)); olha(q, p, Vector((PED.x + .28, PED.y, zt + .2)), 42, (Vector((CP.x, CP.y, zt)) - p).length, 1.8)
    else:          # 3. o doente olha a comida que nao alcanca
        k = (q - 561) / (S4 - 561); p = Vector((mix(1.02, .92, k), mix(-1.3, -1.18, k), Z0 + mix(.3, .38, k))); a = Vector((mix(-.03, -.12, k), mix(0, .12, k), Z0 + .2)); f = mix((Vector((0, -.12, Z0 + .15)) - p).length, (Vector((CP.x, CP.y, zt)) - p).length, vai(q, 800, 880)); olha(q, p, a, 50, f, 1.0)
# --- render
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 960, 540; sc.cycles.samples = AM; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.max_bounces = REB; sc.cycles.diffuse_bounces = min(2, REB); sc.cycles.glossy_bounces = min(2, REB); sc.cycles.transmission_bounces = 1; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; r.use_persistent_data = True; r.use_motion_blur = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -.1; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95
L = []
for x in Q.split(','): a, *b = x.split('-'); L += range(int(a), int(b[0]) + 1) if b else [int(a)]
for q in L: sc.frame_set(q); assenta(q); leva(q); luz(q); camera(q); r.filepath = f'{S}/{q:05d}.jpg'; bpy.ops.render.render(write_still=True)
