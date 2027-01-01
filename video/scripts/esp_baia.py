# MATERIAL: mod:coast_rocks_02 mod:coast_rocks_05 mod:rock_09 mod:lambis_shell tex:low_tide_rocks tex:coast_sand_01 hdri:ivy_beach_tidal_pools
# A baía dos polvos. plano "fundo": Tuma sozinha no fundo do mar, outro polvo chega e ela vai embora. plano "pocas": quatro braços viram perna, de poça em poça. 60 qps
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'esp_base.py'), encoding='utf-8').read())
PLANO = _r[1] if len(_r) > 1 else 'fundo'; PV = Especie('polvo', 0); W_ = []
def chao_mat(tex, esc, sat, val, tinta, bump=.06, molhado=0):
    M, nt, b = material(tex); c = mistura(nt, .45, imagem(nt, tex, 'cor', esc, False), imagem(nt, tex, 'cor', esc * .31, False)); h = no(nt, 'ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; nt.links.new(c, h.inputs['Color']); nt.links.new(mistura(nt, 1, h.outputs['Color'], tinta, 'MULTIPLY'), b.inputs['Base Color'])
    bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = bump; nt.links.new(imagem(nt, tex, 'alt', esc), bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if molhado: nt.links.new(mistura(nt, ruido(nt, 1.1, 6, .42, .6), (.34,) * 3, (.74,) * 3), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .05; b.inputs['Coat Roughness'].default_value = .08
    else: nt.links.new(imagem(nt, tex, 'asp', esc), b.inputs['Roughness'])
    return M
def alga(x, y, alto, n, sem, base):
    """tufo de kelp: fitas que balançam com a água (chaves de forma)"""
    g = random.Random(sem); L = []
    for i in range(n):
        cu = bpy.data.curves.new('alga', 'CURVE'); cu.dimensions = '3D'; cu.extrude = .028 * g.uniform(.6, 1.3); cu.bevel_depth = .002; cu.resolution_u = 6; sp = cu.splines.new('NURBS'); sp.points.add(8); sp.use_endpoint_u = True; sp.order_u = 4; a = g.uniform(0, 6.28); r = g.uniform(0, .16); al = alto * g.uniform(.55, 1.1); sp.points[0].co = (0, 0, 0, 1)
        cu.materials.append(ALGA); o = bpy.data.objects.new('alga', cu); sc.collection.objects.link(o); X, Y = x + r * math.cos(a), y + r * math.sin(a); o.location = (X, Y, base(X, Y) - .03); o.rotation_euler.z = g.uniform(0, 6.28); L.append((cu, al, g.uniform(0, 6.28), a - o.rotation_euler.z))
    return L
ALGA, nt, b = material('alga'); b.inputs['Base Color'].default_value = (.055, .075, .018, 1); b.inputs['Roughness'].default_value = .35; b.inputs['Subsurface Weight'].default_value = .2; TUFOS = []
def balanca_alga(q):
    t = q / FPS
    for cu, al, f, a in TUFOS:
        for i, p in enumerate(cu.splines[0].points): u = i / 8; s = .30 * al * u ** 1.5; p.co = (s * math.sin(t * .9 + f - u * 2.2) + .12 * u * al * math.cos(a), s * .6 * math.cos(t * .7 + f * 1.7 - u * 2) + .12 * u * al * math.sin(a), u * al, 1)
if PLANO == 'fundo':
    AR = (.010, .115, .185)
    def alt(x, y): return .30 * nz(x, y, .16, 3) + .09 * nz(x, y, .6, 7) + .020 * math.sin((x * .5 + y) * 7 + 2.5 * nz(x, y, .8, 2)) * (.5 + .5 * nz(x, y, .5, 4)) + .006 * nz(x, y, 7, 1) + .09 * max(0, y - 4)
    M = chao_mat('coast_sand_01', .5, .75, .95, (.80, .95, 1)); terreno(alt, M, T=44, N=440, exp=2.1); R2, R5, R9, CO = modelo('coast_rocks_02'), modelo('coast_rocks_05'), modelo('rock_09'), modelo('lambis_shell'); random.seed(3)
    for o, x, y, t, g in ((R5[0], -4.2, 4.6, 4.4, .6), (R2[0], 3.9, 5.6, 5.2, 2.4), (R5[0], 7.6, 3.4, 4.0, 3.9), (R2[0], -7.8, 2.0, 3.8, 1.2), (R9[0], -2.6, 1.3, .8, 2.0), (R9[0], 2.7, 2.3, .9, 4.4), (R2[0], .4, 9.5, 6.5, 5.1)): poe(o, (x, y), t, g, .2, 1.1, alt)
    for i in range(40):
        r, a = random.uniform(1.6, 7), random.uniform(0, 6.28); x, y = r * math.cos(a), r * math.sin(a)
        if y > -2.2 and not (abs(y - .1) < .8 and abs(x) < 2.6): poe(R9[0], (x, y), random.uniform(.05, .24), random.uniform(0, 6), .3, 1, alt)
    poe(CO[0], (-.95, -.75), .26, 2.2, .12, 1, alt)
    for i, (x, y, h, n) in enumerate(((-3.3, 3.1, 2.6, 7), (-5.3, 5.6, 3.6, 9), (3.0, 4.0, 2.8, 8), (5.4, 5.0, 3.4, 9), (-1.3, 6.8, 3.2, 8), (1.9, 7.6, 3.6, 8), (-6.5, .8, 2.4, 6), (6.4, 1.6, 2.6, 6))): TUFOS += alga(x, y, h, n, i, alt)
    def tuma(q):   # vem devagar, para quando o outro aparece, vira as costas e sai
        x = mix(-.55, .18, vai(q, -200, 620)); y = mix(.25, .0, vai(q, -200, 620)); g = mix(-1.05, -.85, vai(q, 0, 500)); k = vai(q, 800, 1230); g = mix(g, -2.9, vai(q, 745, 930)); return x - 1.55 * k, y + .12 * k, g
    def outro(q): k = vai(q, 420, 800); return mix(4.0, 1.75, k), mix(2.5, 1.05, k), mix(3.55, 3.75, k)
    T1 = Octo(PV, 'tuma', .95, tuma, anel=True, passo=84, alto=.165); T2 = Octo(PV, 'outro', .85, outro, tom=(.82, .78, .88), passo=66, alto=.17, fase=.37)
    ceu_liso((.10, .42, .55), AR, .75); sol((-.25, .30, .92), 3.4, (.62, .90, 1), .12); sol((.7, .8, .35), .9, (.25, .65, 1), .3)
    for m in list(bpy.data.materials):
        if m.use_nodes: W_ += caustica(m, 2.6, 1.25); nevoa(m, AR, 1.8, 12)
    PO = Flocos(900, (7, 7, 4), (.05, .03, -.035), .0042, (.55, .80, .90), .10, 7, 1.)
    def quadro(q):
        t = q / FPS; balanca_alga(q); [setattr(w, 'default_value', t * .35) for w in W_]; assenta(q, alt); x, y, _ = tuma(q); k = vai(q, 1, 1230)
        p = Vector((mix(-.62, -.30, k), mix(-2.35, -2.75, k), alt(-.5, -2.4) + mix(.42, .62, k))); olha(p, (mix(x + .10, .35, vai(q, 380, 760)), .1, mix(.42, .40, k)), mix(46, 36, vai(q, 330, 760)), Vector((x, y - .15, .4)), 2.4); PO.vai(q, tuple(p + Vector((0, 2.6, .5))))
    filma(quadro, .55)
else:
    AR = (.62, .66, .70); POCAS = [(-2.2, .2, 1.15), (1.9, .55, 1.0), (-.2, 3.6, 1.5), (3.9, 3.0, 1.2), (-4.6, 2.9, 1.3)]; AG = -.055
    def alt(x, y):
        h = .05 + .07 * nz(x, y, .35, 3) + .028 * nz(x, y, 1.3, 7) + .010 * nz(x, y, 4.5, 1)
        for a, b_, r in POCAS: d = math.hypot(x - a, (y - b_) * 1.25) / r * (1 + .22 * nz(x, y, 1.1, 9)); h -= .24 * math.exp(-d ** 4)
        return h - .03 * max(0, y - 5)
    M = chao_mat('low_tide_rocks', .42, 1.15, .62, (1, .90, .76), .05, 1); terreno(alt, M, T=40, N=460, exp=2.1)
    A, nt, b = material('agua'); b.inputs['Base Color'].default_value = (.72, .86, .88, 1); b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.33; b.inputs['Roughness'].default_value = .02; w = no(nt, 'ShaderNodeValue'); W_ = [w.outputs[0]]; g = no(nt, 'ShaderNodeNewGeometry'); r = no(nt, 'ShaderNodeTexNoise', noise_dimensions='4D'); r.inputs['Scale'].default_value = 5; r.inputs['Detail'].default_value = 3; nt.links.new(g.outputs['Position'], r.inputs['Vector']); nt.links.new(w.outputs[0], r.inputs['W']); bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .02; nt.links.new(r.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    m = bpy.data.meshes.new('agua'); m.from_pydata([(-24, -6, AG), (24, -6, AG), (24, 60, AG), (-24, 60, AG)], [], [(0, 1, 2, 3)]); m.materials.append(A); o = bpy.data.objects.new('agua', m); sc.collection.objects.link(o); o.visible_shadow = False
    R2, R5, R9, CO = modelo('coast_rocks_02'), modelo('coast_rocks_05'), modelo('rock_09'), modelo('lambis_shell'); random.seed(5)
    for o, x, y, t, g in ((R5[0], -5.4, 6.4, 3.6, .6), (R2[0], 4.9, 7.4, 4.6, 2.4), (R5[0], 8.5, 4.6, 3.2, 3.9), (R2[0], -9, 4.0, 3.4, 1.2)): poe(o, (x, y), t, g, .3, 1, alt)
    for i in range(46):
        r, a = random.uniform(1.5, 8), random.uniform(0, 6.28); x, y = r * math.cos(a), r * math.sin(a)
        if y > -2 and not (abs(y - .3) < .75 and abs(x) < 2.6): poe(R9[0], (x, y), random.uniform(.05, .30), random.uniform(0, 6), .35, 1, alt)
    poe(CO[0], (.55, -.85), .24, .8, .1, 1, alt); poe(CO[0], (2.9, -.35), .2, 3.1, .1, 1, alt)
    def anda(q): k = s01((q + 30) / 1030); k = k * k * (3 - 2 * k) * .35 + k * .65; return mix(-2.3, 1.75, k), mix(.15, .45, k) + .06 * math.sin(k * 9), mix(.10, .02, k)
    def atras(q): k = s01((q - 260) / 1100); return mix(-2.5, -.35, k), mix(.35, 1.05, k), .25
    G = {0: 1.5, 2: 1.45, 5: 1.5, 7: 1.45}; T1 = Octo(PV, 'andador', .95, anda, grosso=G, passo=64, alto=.215); T2 = Octo(PV, 'segundo', .8, atras, tom=(.90, .82, .80), grosso=G, passo=58, alto=.205, fase=.41)
    ds, _ = ceu_foto('ivy_beach_tidal_pools', .75, 2.2, 3.2)
    for m in list(bpy.data.materials):
        if m.use_nodes and m.name != 'agua': nevoa(m, AR, 9, 46, .7)
    def quadro(q):
        t = q / FPS; W_[0].default_value = t * .5; assenta(q, alt); x, y, _ = anda(q); k = vai(q, 1, 1000); p = Vector((mix(-1.5, 1.05, k), mix(-2.30, -2.05, k), alt(0, -2.1) + mix(.34, .46, k))); olha(p, (x + mix(.25, .05, k), y, mix(.27, .25, k)), 44, Vector((x, y - .2, .25)), 2.2)
    filma(quadro, -.15)
