# MATERIAL: mod:coastal_cliff_01 mod:rock_09 mod:namaqualand_boulder_02 tex:rock_face_03 hdri:snow_field_2_puresky
# A escarpa dos pinguins. plano "voo": ano 100, corre, salta do paredão e voa. 60 qps
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'esp_base.py'), encoding='utf-8').read())
PLANO = _r[1] if len(_r) > 1 else 'voo'; AR = (.56, .68, .84)
def alt(x, y):
    b = .55 * nz(x, 0, .45, 2) + .18 * nz(x, 0, 1.7, 5); d = y - .9 - b; pl = .05 * nz(x, y, .5, 1) + .012 * nz(x, y, 2.3, 5) - .10 * s01(d + .6) ** 2
    if d <= 0: return pl
    q = 15.5 * suave(d / 6.5) ** .8 if d < 6.5 else 15.5; r = .9 * nz(x, y, .8, 9) + .45 * nz(x, y * .6, 1.9, 3) + .15 * nz(x, y, 5, 3); w = s01(d / .8) * s01((9 - d) / 4); return pl - q + r * w + (1 - w) * (.9 * nz(x, y, .12, 6) + .12 * nz(x, y, .7, 2)) * s01(d / 6) + max(0, y - 34) * .16 * (1 + .8 * nz(x, y, .05, 7))
M, nt, b = material('neve'); gg = no(nt, 'ShaderNodeNewGeometry'); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(gg.outputs['Normal'], z.inputs[0]); r = no(nt, 'ShaderNodeTexNoise'); r.inputs['Scale'].default_value = 1.7; r.inputs['Detail'].default_value = 9; nt.links.new(gg.outputs['Position'], r.inputs['Vector']); mr = no(nt, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .60; mr.inputs['From Max'].default_value = .74; nt.links.new(conta(nt, 'ADD', z.outputs['Z'], conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', r.outputs['Fac'], .5), .5)), mr.inputs['Value']); f = mr.outputs['Result']
nt.links.new(mistura(nt, f, mistura(nt, 1, imagem(nt, 'rock_face_03', 'cor', .22, False), (.62, .64, .70), 'MULTIPLY'), (.80, .85, .92)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .6; bp.inputs['Distance'].default_value = .03; nt.links.new(ruido(nt, 22, 9, .2, .8), bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
def malha(x0, x1, y0, y1, nx, ny, px=1.):
    X = np.linspace(-1, 1, nx); X = (np.sign(X) * np.abs(X) ** px * (x1 - x0) + x0 + x1) / 2; Y = np.linspace(y0, y1, ny); V = [(x, y, alt(x, y)) for y in Y for x in X]; i = np.arange(nx * ny).reshape(ny, nx); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist(); m = bpy.data.meshes.new('chao'); m.from_pydata(V, [], F); m.polygons.foreach_set('use_smooth', [True] * len(F)); m.materials.append(M); o = bpy.data.objects.new('chao', m); sc.collection.objects.link(o)
malha(-60, 60, -7, 9.5, 520, 330, 2.6); malha(-90, 90, 9.5, 120, 300, 220)
RO, BO = modelo('rock_09'), modelo('namaqualand_boulder_02'); random.seed(6)
for m in {m for o in RO + BO for m in o.data.materials if m}: cobre_de_neve(m, .46)
for x, y, t, g in ((-3.6, -.6, 2.2, .5), (4.4, -.2, 2.8, 2.6), (-6.8, 0, 3.0, 4.0), (-5, 17, 5, 1), (7, 15, 6, 2), (1, 24, 7, 3.3), (-14, 22, 8, .7), (15, 27, 9, 5)): poe(BO[0], (x, y), t, g, .22, 1, alt)
for i in range(26): x, y = random.uniform(-7, 7), random.uniform(-5, .6); abs(x) > 1.1 and poe(RO[0], (x, y), random.uniform(.10, .45), random.uniform(0, 6), .35, 1, alt)
PI_, PF = Especie('pinguim', -math.pi / 2), Especie('pinguim_faixa', -math.pi / 2)
for m in {m for o in PF.mal for m in o.data.materials if m and 'faixa' in m.name}:
    n_ = m.node_tree; b_ = next(x for x in n_.nodes if x.type == 'BSDF_PRINCIPLED'); [n_.links.remove(l) for k in ('Base Color', 'Emission Color') for l in list(b_.inputs[k].links)]; n_.links.new(mistura(n_, ruido(n_, 60, 8, .3, .75), (.30, .155, .018), (.56, .34, .07)), b_.inputs['Base Color']); b_.inputs['Emission Strength'].default_value = 0; b_.inputs['Metallic'].default_value = 0; b_.inputs['Roughness'].default_value = .6
ESC = 1.0; SALTO = 92; Y0 = .42
def rumo(q):   # corre até a beira, cai um pouco, ganha vento e sobe
    if q < SALTO: u = q / SALTO; y = Y0 - 2.5 * (1 - u) ** 1.35; return 0, y, alt(0, y)
    t = (q - SALTO) / FPS; y = Y0 + 2.1 * t + 1.15 * t * t; z = alt(0, Y0) + 1.1 * t - 2.6 * t * t + 2.35 * max(0, t - .45) ** 2 * 1.0; return .55 * max(0, t - .5) ** 2, y, z
def voador(q):
    x, y, z = rumo(q); x2, y2, _ = rumo(q + 3); return x, y, math.atan2(y2 - y, x2 - x), z
VO = PF.nasce('voador', ESC, onde=voador); penas(VO)
def pose_voo(s, q):
    k = vai(q, SALTO - 34, SALTO + 8); v = vai(q, SALTO - 14, SALTO + 26); t = (q - SALTO) / FPS; s.inclina = mix(.14, 1.22 + .10 * math.sin(t * 1.6), v); [setattr(b, 'matrix_basis', Matrix()) for b in s.arm.pose.bones]; amostra(s, 'anda', q * 2.3, 1 - .8 * v)
    for n, a in (('pescoco_1', -.26), ('pescoco_2', -.26), ('pescoco_3', -.24), ('cabeca', -.22), ('perna.L', .5), ('perna.R', .5), ('pe.L', .75), ('pe.R', .75)):
        b = s.arm.pose.bones[n]; r = b.bone.matrix_local.to_quaternion(); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (r.inverted() @ Euler((a * v, 0, 0)).to_quaternion() @ r) @ b.rotation_quaternion
    am = mix(.75, .16, vai(t, .9, 1.9)); asas(s, k, .10 + am * math.sin(2 * math.pi * 2.6 * (t + .12)) * vai(q, SALTO - 16, SALTO)); s.penas.value = 1 - k
VO.livre = pose_voo
for i, (x, y, g, e) in enumerate(((1.05, -.35, 2.2, .95), (1.55, -1.05, 2.0, .88), (1.95, -.15, 2.5, .92), (-1.5, -2.6, 1.0, .9))): z = PI_.nasce(f'bando{i}', e, onde=lambda q, x=x, y=y, g=g: (x, y, g)); z.faz('parado', 1 - 60 * i, 1, 6, 0, True); penas(z).data.shape_keys.key_blocks['fechada'].value = 1
ds, lamp = ceu_foto('snow_field_2_puresky', .85, .6, 0); lamp.data.energy = 3.6; lamp.data.angle = .01; lamp.rotation_euler = Vector((-.62, -.10, .62)).to_track_quat('Z', 'Y').to_euler()
for m in list(bpy.data.materials):
    if m.use_nodes: nevoa(m, AR, 12, 95, .86)
def quadro(q):
    assenta(q, alt); x, y, z = rumo(q); k = vai(q, SALTO - 60, SALTO + 60); w = vai(q, SALTO, SALTO + 130); p = Vector((mix(-2.25, -2.9, k), mix(mix(-1.9, .9, k), 6.6, w), mix(mix(.55, .75, k), 1.35, w))); a = Vector((x, y + .25, z + mix(.55, -.15 if q > SALTO else .3, vai(q, SALTO, SALTO + 90)))); olha(p, a, mix(30, 40, vai(q, SALTO + 30, SALTO + 230)), Vector((x, y, z + .4)), 4)
filma(quadro, .1)
