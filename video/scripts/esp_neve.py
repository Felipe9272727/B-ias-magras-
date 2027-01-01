# MATERIAL: mod:rock_09 mod:namaqualand_boulder_02
# ANO 400, a primeira conversão: três pinguins chegam na nevasca, abrem a asa e os caranguejos entram embaixo. 60 qps.
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'esp_base.py'), encoding='utf-8').read())
AR = (.50, .57, .66); S1, S2, S3, FIM = 1, 300, 600, 960
def alt(x, y): return .22 * nz(x, y, .22, 1) + .05 * nz(x + .4 * y, y, .9, 5) + .018 * nz(x * .5 + y, y * 2.2, 2.2, 9) + .004 * nz(x, y, 9, 3) - .035 * math.exp(-((math.hypot(x, y)) / .9) ** 4) + max(0, (y - 5) * .10)
M, nt, b = material('neve'); b.inputs['Base Color'].default_value = (.78, .83, .90, 1); b.inputs['Roughness'].default_value = .62; b.inputs['Subsurface Weight'].default_value = .18; b.inputs['Subsurface Radius'].default_value = (.06, .09, .14); b.inputs['Subsurface Scale'].default_value = .5
bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .02; nt.links.new(ruido(nt, 34, 9, .2, .8), bp.inputs['Height']); b2 = no(nt, 'ShaderNodeBump'); b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .004; nt.links.new(ruido(nt, 260, 4, .2, .8), b2.inputs['Height']); nt.links.new(bp.outputs['Normal'], b2.inputs['Normal']); nt.links.new(b2.outputs['Normal'], b.inputs['Normal'])
terreno(alt, M, T=40, N=460, exp=2.2)
RO, BO = modelo('rock_09'), modelo('namaqualand_boulder_02')
for m in {m for o in RO + BO for m in o.data.materials if m}: cobre_de_neve(m, .52)
random.seed(4)
for x, y, t, g in ((-7.5, 11, 7, .4), (-1.5, 15, 9, 2.1), (6.5, 12, 8, 3.7), (12, 9, 6, 5.0), (-12, 6, 5, 1.0)): poe(BO[0], (x, y), t, g, .15, 1.25, alt)
for i in range(12):
    r, a = random.uniform(5.5, 11), random.uniform(0, 6.28); x, y = r * math.cos(a), r * math.sin(a)
    if not (abs(x) < 2.4 and y < 3): poe(RO[0], (x, y), random.uniform(.5, 1.3), random.uniform(0, 6), .35, 1, alt)
CA, PI_, PF = Especie('caranguejo', math.pi), Especie('pinguim', -math.pi / 2), Especie('pinguim_faixa', -math.pi / 2)
for m in {m for o in PF.mal for m in o.data.materials if m and 'faixa' in m.name}:
    n_ = m.node_tree; b_ = next(x for x in n_.nodes if x.type == 'BSDF_PRINCIPLED'); [n_.links.remove(l) for k in ('Base Color', 'Emission Color') for l in list(b_.inputs[k].links)]; n_.links.new(mistura(n_, ruido(n_, 60, 8, .3, .75), (.30, .155, .018), (.56, .34, .07)), b_.inputs['Base Color']); b_.inputs['Emission Strength'].default_value = 0; b_.inputs['Metallic'].default_value = 0; b_.inputs['Roughness'].default_value = .6
rnd = random.Random(8); FRIO = (.72, .80, .95)
def anda(p0, p1, q0, q1, g=None):
    """de p0 a p1 entre os quadros, com o nariz no rumo do caminho; g = rumo final"""
    r = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    def f(q):
        k = s01((q - q0) / (q1 - q0)); k = k * k * (3 - 2 * k) * .3 + k * .7; w = r if g is None else r + ((g - r + math.pi) % (2 * math.pi) - math.pi) * vai(q, q1 - 40, q1 + 25); return mix(p0[0], p1[0], k), mix(p0[1], p1[1], k), w
    return f
# pinguins: o do meio tem a faixa do Orin. Param em volta do grupo e abrem a asa
for i, (E, p0, p1, g, e, q0) in enumerate(((PF, (1.5, 6.4), (.28, .95), -1.75, 1.75, 1), (PI_, (3.2, 6.9), (1.55, .55), -2.35, 1.62, 14), (PI_, (-.6, 7.2), (-1.2, .85), -1.05, 1.68, 26))):
    d = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); q1 = 262 + 12 * i; z = E.nasce(f'ping{i}', e, neve=.16, onde=anda(p0, p1, q0, q1, g)); z.estica('asa_1.L', 1.28).estica('asa_1.R', 1.28)
    z.faz('parado', 1 - 50 * i, 1, 8, 0, True).faz('anda', q0 - 7 * i, 1.0 + .06 * i, 6, 6).faz('abriga', S2 + 24 + 16 * i, .62, 1, 14, True)
# caranguejos: encolhidos no frio; três entram embaixo da asa, os outros ficam juntos
for i, (p, g, e, dest, q0) in enumerate((((-.30, -.30), 1.3, .72, (.02, .42), 430), ((.62, -.42), 2.0, .66, (.62, .40), 470), ((.18, -.95), 1.6, .60, (.34, .02), 520), ((-1.05, -.45), .8, .64, (-.92, .30), 500), ((1.35, -.62), 2.4, .58, (1.30, .02), 545), ((-.55, -1.15), 1.1, .55, None, 0))):
    f = anda(p, dest, q0, q0 + 150, None) if dest else (lambda q, p=p, g=g: (*p, g)); h = (lambda q, f=f, g=g, q0=q0: (lambda r: (r[0], r[1], g + ((r[2] - g + math.pi) % (2 * math.pi) - math.pi) * vai(q, q0 - 45, q0)))(f(q))) if dest else f
    z = CA.nasce(f'car{i}', e, FRIO, .34, h); z.faz('doente', 1 - 37 * i, .5, 14, 0, True)
    if dest: z.faz('anda', q0 - 40, 1.7, 190 / 60 * 1.7, 14, tras=False)
NV = Flocos(6000, (9, 9, 5), (-5.2, -1.6, -1.1), .0060, (.92, .95, 1), .45, 5, 1.9); N2 = Flocos(500, (2.2, 2.2, 1.6), (-5.6, -1.7, -1.0), .0036, (.95, .97, 1), .5, 9, 4.)
ceu_liso((.42, .50, .62), AR, .95); sol((.55, .75, .42), 2.1, (1, .86, .70), .10)
for m in bpy.data.materials:
    if m.use_nodes: nevoa(m, AR, 3.6, 15)
def quadro(q):
    assenta(q, alt)
    if q < S2: k = (q - S1) / (S2 - S1); p = Vector((mix(-1.25, -.75, k), mix(-3.75, -3.45, k), alt(-1, -3.6) + mix(.40, .50, k))); olha(p, (mix(.35, .25, k), 1.0, mix(.86, .74, k)), 40, mix(6.2, 4.4, vai(q, 60, 260)), 1.8)
    elif q < S3: k = (q - S2) / (S3 - S2); p = Vector((mix(-1.75, -1.15, k), mix(-2.55, -2.35, k), alt(-1.5, -2.5) + mix(.42, .50, k))); olha(p, (mix(.25, .2, k), .6, mix(.80, .72, k)), 31, (.2, .7, .8), 2.2)
    else: k = (q - S3) / (FIM - S3); p = Vector((mix(-.62, -.34, k), mix(-1.62, -1.22, k), alt(-.45, -1.4) + mix(.17, .23, k))); olha(p, (mix(.16, .22, k), .55, mix(.40, .43, k)), 31, (.1, .30, .25), 2.0)
    d = cam.matrix_world.to_3x3() @ Vector((0, 0, -1)); NV.vai(q, tuple(cam.location + d * 4.2)); N2.vai(q, tuple(cam.location + d * 1.4))
filma(quadro, .32)
