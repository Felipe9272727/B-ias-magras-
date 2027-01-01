# MATERIAL: mod:rock_09 mod:namaqualand_boulder_02 mod:coast_rocks_02 mod:coast_rocks_05 mod:coastal_cliff_01 mod:lambis_shell tex:sand_01 tex:damp_beach_sand tex:mud_cracked_dry_riverbed_002 tex:low_tide_rocks tex:coast_sand_01 tex:rock_face_03 hdri:goegap hdri:kloofendal_43d_clear_puresky hdri:ivy_beach_tidal_pools hdri:snow_field_2_puresky
"""Motor do filme das espécies. Argumentos: <pasta> <saida> <quadros> <amostras> <plano>[:duração em quadros]
Cada plano é uma função p_<id>() num arquivo planos3d_*.py desta pasta. Ângulos em graus: 0 = +x, 90 = para o fundo (+y), 270 = para a câmera (-y). 'olhar' é para onde a CARA aponta.
Unidades: caranguejo ~0,6 de largura com esc 1 (usar .6 a .95); pinguim ~0,9 de altura com esc 1 (usar 1 a 1.7); polvo ~1 de diâmetro com esc .9. O quadro começa em 1, 60 por segundo; D = duração em quadros."""
import os, sys, glob
AQUI = os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(AQUI, 'esp_base.py'), encoding='utf-8').read())
PLANO, D = (_r[1].split(':') + ['600'])[:2] if len(_r) > 1 else ('teste', '600'); D = int(D); NR = int(_r[1].split(':')[2]) if len(_r) > 1 and _r[1].count(':') > 1 else D   # NR = duração de verdade (voz gravada); D = duração para a qual a cena foi coreografada
def desenho(q): return q if NR == D else 1 + (q - 1) * (D - 1) / max(1, NR - 1)
gr = math.radians; GEO = {}; TODO = []; CLIMA = {}; PRESOS = []; alt = lambda x, y: GEO['f'](x, y)
cada = lambda f: (TODO.append(f), f)[1]   # f(q) é chamada em todo quadro
_mod = {}
def modelo_(n): _mod[n] = _mod.get(n) or modelo(n); return _mod[n]
# ---------- chão
def areia(t1, t2, e1, e2, val, mancha=(.44, .62), esp=.05):
    M, nt, b = material('chao'); f = ruido(nt, .9, 7, *mancha); c1 = mistura(nt, .4, imagem(nt, t1, 'cor', e1, False), imagem(nt, t1, 'cor', e1 * .28, False)); c2 = imagem(nt, t2, 'cor', e2, False); hs = no(nt, 'ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = val; nt.links.new(mistura(nt, f, c1, c2), hs.inputs['Color']); nt.links.new(hs.outputs['Color'], b.inputs['Base Color']); nt.links.new(imagem(nt, t1, 'asp', e1), b.inputs['Roughness']); bp = no(nt, 'ShaderNodeBump'); bp.inputs['Distance'].default_value = esp; nt.links.new(mistura(nt, f, imagem(nt, t1, 'alt', e1), imagem(nt, t2, 'alt', e2)), bp.inputs['Height']); b2 = no(nt, 'ShaderNodeBump'); b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .007; nt.links.new(ruido(nt, 95, 5, .2, .8), b2.inputs['Height']); nt.links.new(bp.outputs['Normal'], b2.inputs['Normal']); nt.links.new(b2.outputs['Normal'], b.inputs['Normal']); return M
def rocha_chao(tex, esc, sat, val, tinta, bump=.05, molhado=0):
    M, nt, b = material('chao'); c = mistura(nt, .45, imagem(nt, tex, 'cor', esc, False), imagem(nt, tex, 'cor', esc * .31, False)); h = no(nt, 'ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; nt.links.new(c, h.inputs['Color']); nt.links.new(mistura(nt, 1, h.outputs['Color'], tinta, 'MULTIPLY'), b.inputs['Base Color']); bp = no(nt, 'ShaderNodeBump'); bp.inputs['Distance'].default_value = bump; nt.links.new(imagem(nt, tex, 'alt', esc), bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if molhado: nt.links.new(mistura(nt, ruido(nt, 1.1, 6, .42, .6), (.30,) * 3, (.68,) * 3), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .08; b.inputs['Coat Roughness'].default_value = .08
    else: nt.links.new(imagem(nt, tex, 'asp', esc), b.inputs['Roughness'])
    return M
def neve_chao(rocha=True):
    M, nt, b = material('chao'); branco = (.80, .85, .92)
    if rocha: g = no(nt, 'ShaderNodeNewGeometry'); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'], z.inputs[0]); f = faixa_(nt, conta(nt, 'ADD', z.outputs['Z'], conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', ruido(nt, 1.7, 9, 0, 1), .5), .5)), .60, .74); nt.links.new(mistura(nt, f, mistura(nt, 1, imagem(nt, 'rock_face_03', 'cor', .22, False), (.62, .64, .70), 'MULTIPLY'), branco), b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*branco, 1)
    b.inputs['Roughness'].default_value = .62; b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Radius'].default_value = (.06, .09, .14); b.inputs['Subsurface Scale'].default_value = .4; bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .022; nt.links.new(ruido(nt, 30, 9, .2, .8), bp.inputs['Height']); b2 = no(nt, 'ShaderNodeBump'); b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .004; nt.links.new(ruido(nt, 240, 4, .2, .8), b2.inputs['Height']); nt.links.new(bp.outputs['Normal'], b2.inputs['Normal']); nt.links.new(b2.outputs['Normal'], b.inputs['Normal']); return M
def agua_plana(z, tinta=(.72, .86, .88), y0=-6):
    A, nt, b = material('agua'); b.inputs['Base Color'].default_value = (*tinta, 1); b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.33; b.inputs['Roughness'].default_value = .02; w = no(nt, 'ShaderNodeValue'); g = no(nt, 'ShaderNodeNewGeometry'); r = no(nt, 'ShaderNodeTexNoise', noise_dimensions='4D'); r.inputs['Scale'].default_value = 5; r.inputs['Detail'].default_value = 3; nt.links.new(g.outputs['Position'], r.inputs['Vector']); nt.links.new(w.outputs[0], r.inputs['W']); bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .02; nt.links.new(r.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    m = bpy.data.meshes.new('agua'); m.from_pydata([(-26, y0, z), (26, y0, z), (26, 60, z), (-26, 60, z)], [], [(0, 1, 2, 3)]); m.materials.append(A); o = bpy.data.objects.new('agua', m); sc.collection.objects.link(o); o.visible_shadow = False; v = w.outputs[0]; cada(lambda q: setattr(v, 'default_value', q / FPS * .5)); return o
def mar_aberto(z):
    A, nt, b = material('agua'); b.inputs['Base Color'].default_value = (.60, .84, .86, 1); b.inputs['Transmission Weight'].default_value = .92; b.inputs['IOR'].default_value = 1.33; b.inputs['Roughness'].default_value = .03; n = 240; X = np.linspace(-1, 1, n); X = np.sign(X) * np.abs(X) ** 1.9 * 40; Y = .3 + np.linspace(0, 1, n) ** 2.3 * 60; V = [(x, y, z) for y in Y for x in X]; i = np.arange(n * n).reshape(n, n); m = bpy.data.meshes.new('mar'); m.from_pydata(V, [], np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist()); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.materials.append(A); o = bpy.data.objects.new('mar', m); sc.collection.objects.link(o); o.visible_shadow = False; XY = np.array(V, np.float32)
    def onda(q): t = q / FPS; x, y = XY[:, 0], XY[:, 1]; k = np.clip((y - .3) / 6, .12, 1); XY[:, 2] = z + .012 * math.sin(t * .9) + k * (.030 * np.sin(y * 1.9 + .35 * np.sin(x * .6) + t * 1.5) + .016 * np.sin(y * 3.7 - x * .9 + t * 2.1) + .010 * np.sin(x * 2.9 + y * 1.3 - t * 1.7) + .005 * np.sin(x * 7.1 - y * 6.3 + t * 3.1)); m.vertices.foreach_set('co', XY.ravel()); m.update()
    cada(onda)
# ---------- luz e ar de cada clima: (céu, sol(direção, força, cor, ângulo), névoa(cor, perto, longe, máximo), exposição)
ARES = {
 'praia':    (('kloofendal_43d_clear_puresky', .75, 0), ((-.85, -.30, .42), 4.2, (1, .80, .56), .02), ((.60, .68, .74), 14, 70, .8), .05),
 'seca':     (('goegap', .55, 4.8), ((-.90, .22, .40), 4.8, (1, .78, .52), .02), ((.66, .58, .50), 12, 60, .6), .75),
 'baia':     (('ivy_beach_tidal_pools', .75, 2.2), ((-.55, -.35, .62), 3.2, (1, .84, .64), .02), ((.62, .66, .70), 9, 46, .7), -.05),
 'escarpa':  (('snow_field_2_puresky', .85, .6), ((-.62, -.10, .62), 3.6, (1, .86, .68), .01), ((.56, .68, .84), 12, 95, .86), .1),
 'nevasca':  (((.34, .42, .55), (.44, .51, .61), .68), ((-.80, .52, .30), 3.6, (1, .84, .66), .06), ((.44, .51, .61), 3.8, 17, 1.), .12),
 'neve':     (((.44, .52, .64), (.56, .62, .70), .95), ((-.6, -.3, .5), 2.3, (1, .88, .74), .10), ((.56, .62, .70), 7, 40, .95), .25),
 'cinza':    (((.15, .12, .11), (.42, .27, .19), .85), ((.45, .85, .20), 2.6, (1, .50, .24), .06), ((.34, .25, .21), 4, 26, .95), .75),
 'noite':    (((.010, .018, .045), (.035, .055, .10), 1.), ((-.5, .55, .62), .65, (.55, .70, 1), .03), ((.030, .045, .075), 8, 50, .9), 1.15),
 'turvo':    (((.40, .45, .41), (.55, .60, .52), .9), ((.3, -.5, .75), 1.6, (.95, 1, .85), .25), ((.52, .57, .48), 4, 26, .9), .2),
 'tarde':    (('kloofendal_43d_clear_puresky', .45, 0), ((.80, .55, .16), 4.4, (1, .56, .28), .02), ((.62, .46, .36), 9, 60, .8), .75),
 'fundo':    (((.10, .42, .55), (.010, .115, .185), .75), ((-.25, .30, .92), 3.4, (.62, .90, 1), .12), ((.010, .115, .185), 1.8, 12, 1.), .55)}
def _blocos(r):
    """pedras grandes do fundo: dois ou três grupos, com vão aberto entre eles, diferentes a cada século"""
    L = []; lado = r.choice((-1, 1))
    for k in range(3):
        a = math.radians(90 + lado * (r.uniform(28, 62) if k == 0 else -r.uniform(30, 75) if k == 1 else r.uniform(100, 170))); d = r.uniform(8, 15) if k < 2 else r.uniform(9, 14)
        for j in range(r.randint(1, 3)): L.append((d * math.cos(a) + r.uniform(-2.2, 2.2) * (j > 0), d * math.sin(a) + r.uniform(-1.5, 2.5) * (j > 0), r.uniform(2.2, 6.2) * (.55 if j else 1), r.uniform(0, 6.28)))
    return L
def lugar(onde, clima=None, furos=(), valas=(), mar=False, beira=None, sobe=None, pedras=30, livre=None, sem=7, fundo=True, T=44, N=420):
    """monta chão, pedras, céu e ar. onde: praia | baia | escarpa | fundo. clima: uma chave de ARES (sem clima = o do lugar).
    furos = [(x, y, raio, profundidade)] buracos/poças; valas = [(x1, y1, x2, y2, largura, prof)] canais; mar = água no fundo da praia; beira = y onde a escarpa despenca; sobe = (y, altura, comprimento) encosta que sobe no fundo; livre(x, y) -> False onde não pode pedra"""
    clima = clima or onde; CLIMA.update(nome=clima, onde=onde, neve=clima in ('nevasca', 'neve') or onde == 'escarpa')
    def f(x, y):
        if onde == 'escarpa': h = .16 * nz(x, y, .25, 1) + .05 * nz(x + .4 * y, y, .9, 5) + .014 * nz(x * .5 + y, y * 2.2, 2.2, 9) + max(0, y - 7) * .09
        elif onde == 'baia': h = .05 + .07 * nz(x, y, .35, 3) + .028 * nz(x, y, 1.3, 7) + .010 * nz(x, y, 4.5, 1) - .03 * max(0, y - 6)
        elif onde == 'fundo': h = .30 * nz(x, y, .16, 3) + .09 * nz(x, y, .6, 7) + .020 * math.sin((x * .5 + y) * 7 + 2.5 * nz(x, y, .8, 2)) * (.5 + .5 * nz(x, y, .5, 4)) + .09 * max(0, y - 4)
        else: h = .08 * nz(x, y, .35, 1) + .022 * nz(x, y, 1.3, 5) + .006 * nz(x, y, 5, 9) + ((.10 - .13 * suave((y - .9 - .25 * nz(x, 0, .6, 4)) / 2.6) - .05 * max(0, y - 3.5)) if mar else 0)
        for a, b, r, p in furos: d = math.hypot(x - a, (y - b) * 1.15) / r * (1 + .16 * nz(x, y, 1.4, 9)); h -= p * math.exp(-d ** 5) - (.10 * p if onde != 'baia' else 0) * math.exp(-((d - 1.35) / .28) ** 2)
        for a, b, c, d_, l, p in valas: vx, vy = c - a, d_ - b; t = s01(((x - a) * vx + (y - b) * vy) / (vx * vx + vy * vy)); d = math.hypot(x - a - vx * t, y - b - vy * t) / l * (1 + .25 * nz(x, y, 1.7, 3)); h -= p * math.exp(-d ** 4)
        if sobe: u = s01((y - sobe[0] - .5 * nz(x, 0, .5, 4)) / sobe[2]); h += sobe[1] * u * u * (3 - 2 * u) + .25 * sobe[1] / 2 * u * (nz(x, y, .8, 9) + .5 * nz(x, y, 2, 2))
        if beira is not None:
            d = y - beira - .5 * nz(x, 0, .45, 2) - .16 * nz(x, 0, 1.7, 5)
            if d > 0: w = s01(d / .8) * s01((9 - d) / 4); h += -15.5 * suave(min(1, d / 6.5)) ** .8 + w * (.9 * nz(x, y, .8, 9) + .45 * nz(x, y * .6, 1.9, 3)) + max(0, y - beira - 34) * .16
        return h
    GEO['f'] = f; GEO['mar'] = mar; GEO['onde'] = onde; sec = int(PLANO[:2]) if PLANO[:2].isdigit() else 0; fx = random.Random(1000 + sec * 13 + len(onde))
    if onde == 'escarpa': M = neve_chao()
    elif onde == 'baia': M = rocha_chao('low_tide_rocks', .42, 1.1, .74, (1, .93, .84), .05, 1)
    elif onde == 'fundo': M = rocha_chao('coast_sand_01', .5, .75, .95, (.80, .95, 1), .06)
    elif clima == 'seca': M = areia('mud_cracked_dry_riverbed_002', 'sand_01', .40, .62, .80, (.50, .68), .06)
    else: M = areia('sand_01', 'damp_beach_sand', .62, .5, .74)
    if onde != 'escarpa' and clima in ('nevasca', 'neve'): cobre_de_neve(M, .62)
    if clima == 'cinza': b = next(x for x in M.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); M.node_tree.links.new(mistura(M.node_tree, .72, cor_de(M.node_tree, b), mistura(M.node_tree, ruido(M.node_tree, 2, 8, .3, .7), (.10, .095, .09), (.20, .185, .17))), b.inputs['Base Color'])
    if onde in ('praia',) and mar:
        nt = M.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); g = no(nt, 'ShaderNodeNewGeometry'); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], z.inputs[0]); mo = faixa_(nt, conta(nt, 'ADD', z.outputs['Z'], conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', ruido(nt, 1.4, 5, 0, 1), .5), .05)), .075, .040); nt.links.new(mistura(nt, mo, cor_de(nt, b), mistura(nt, 1, cor_de(nt, b), (.46, .43, .42), 'MULTIPLY')), b.inputs['Base Color']); nt.links.new(mistura(nt, mo, b.inputs['Roughness'].links[0].from_socket, (.18,) * 3), b.inputs['Roughness']); mar_aberto(.030)
    terreno(alt, M, T=T, N=N, exp=2.1)
    if beira is not None: terreno(alt, M, T=120, N=220, exp=1.3, centro=(0, 30))
    if onde == 'baia' and clima not in ('seca',): agua_plana(-.055)
    random.seed(sem * 31 + sec); R9, B2 = modelo_('rock_09'), modelo_('namaqualand_boulder_02' if onde in ('praia', 'escarpa') else 'coast_rocks_05')
    if CLIMA['neve']: [cobre_de_neve(m, .50) for m in {m for o in R9 + B2 for m in o.data.materials if m}]
    if fundo and beira is None: [poe(B2[0], (x, y), t, g, .2, 1, alt) for x, y, t, g in _blocos(fx)]
    for i in range(pedras):
        r, a = random.uniform(1.4, 8), random.uniform(0, 6.28); x, y = r * math.cos(a), r * math.sin(a)
        if (livre(x, y) if livre else not (abs(x) < 1.6 and -2.5 < y < 1.6)) and not any(math.hypot(x - u[0], y - u[1]) < u[2] * 1.5 for u in furos) and (beira is None or y < beira - .6): poe(R9[0], (x, y), random.uniform(.05, .34), random.uniform(0, 6), .32, 1, alt)
    ceu, so, nev, ex = ARES[clima]; CLIMA.update(nevoa=nev, expo=ex); horizonte(onde, clima, sec * 7 + len(onde))
    if isinstance(ceu[0], str): ds, la = ceu_foto(ceu[0], ceu[1], ceu[2], 0); la.data.energy = so[1]; la.data.color = so[2]; la.data.angle = so[3]; la.rotation_euler = Vector(so[0]).to_track_quat('Z', 'Y').to_euler()
    else: ceu_liso(*ceu); sol(so[0], so[1], so[2], so[3])
    if clima == 'nevasca': CLIMA['ar'] = [(Flocos(7000, (9, 9, 5), (-5.2, -1.6, -1.1), .0042, (.92, .95, 1), .30, 5, 2.4), 4.2), (Flocos(9000, (16, 16, 7), (-5.4, -1.6, -.9), .0055, (.88, .92, 1), .22, 6, 2.2), 9.), (Flocos(90, (2.2, 2.2, 1.6), (-5.6, -1.7, -1.0), .0022, (.95, .97, 1), .3, 9, 5.), 1.5)]
    elif clima == 'neve': CLIMA['ar'] = [(Flocos(2200, (9, 9, 5), (-.7, -.3, -.75), .0060, (.92, .95, 1), .45, 5, 1.2), 4.4)]
    elif clima == 'cinza': CLIMA['ar'] = [(Flocos(1800, (9, 9, 5), (-.35, .1, -.42), .0070, (.10, .095, .09), 0, 5, 1.), 4.2)]
    elif clima == 'fundo': CLIMA['ar'] = [(Flocos(900, (7, 7, 4), (.05, .03, -.035), .0042, (.55, .80, .90), .10, 7, 1.), 2.6)]
    elif clima == 'seca': CLIMA['ar'] = [(Flocos(260, (6, 6, 3), (.9, .2, .05), .0034, (.72, .58, .42), .12, 7, 1.), 3.)]
# ---------- bichos
exec(compile(open(os.path.join(AQUI, 'esp_pena.py'), encoding='utf-8').read(), 'esp_pena.py', 'exec'))
exec(compile(open(os.path.join(AQUI, 'esp_polvo_pele.py'), encoding='utf-8').read(), 'esp_polvo_pele.py', 'exec'))
_esp = {}; PASSO = {'caranguejo': .133, 'pinguim': .36}
def especie(n):
    if n not in _esp:
        _esp[n] = E = Especie(n, {'caranguejo': math.pi, 'polvo': 0}.get(n, -math.pi / 2))
        if n == 'pinguim_faixa':
            for m in {m for o in E.mal for m in o.data.materials if m and 'faixa' in m.name}: n_ = m.node_tree; b_ = next(x for x in n_.nodes if x.type == 'BSDF_PRINCIPLED'); [n_.links.remove(l) for k in ('Base Color', 'Emission Color') for l in list(b_.inputs[k].links)]; n_.links.new(mistura(n_, ruido(n_, 60, 8, .3, .75), (.30, .155, .018), (.56, .34, .07)), b_.inputs['Base Color']); b_.inputs['Emission Strength'].default_value = 0; b_.inputs['Metallic'].default_value = 0; b_.inputs['Roughness'].default_value = .6
        if n == 'polvo':   # pele viva: anel menos aceso, brilho molhado irregular, papilas
            for m in {m for o in E.mal for m in o.data.materials if m}:
                nt = m.node_tree; b_ = next((x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                if not b_: continue
                i = b_.inputs['Base Color']
                if i.links: h = no(nt, 'ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = .70; nt.links.new(i.links[0].from_socket, h.inputs['Color']); nt.links.new(mistura(nt, ruido(nt, 3.5, 7, .35, .65, 'Object'), h.outputs['Color'], mistura(nt, 1, h.outputs['Color'], (.62, .50, .44), 'MULTIPLY')), i)
                [nt.links.remove(l) for l in list(b_.inputs['Emission Strength'].links)]; b_.inputs['Emission Strength'].default_value *= .45; nt.links.new(mistura(nt, ruido(nt, 9, 6, .3, .7, 'Object'), (.16,) * 3, (.46,) * 3), b_.inputs['Roughness']); b_.inputs['Subsurface Weight'].default_value = .12; b_.inputs['Subsurface Scale'].default_value = .04
                bp = no(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .004; nt.links.new(ruido(nt, 70, 5, .35, .7, 'Object'), bp.inputs['Height']); nl = b_.inputs['Normal']; nl.links and nt.links.new(nl.links[0].from_socket, bp.inputs['Normal']); nt.links.new(bp.outputs['Normal'], nl)
        if n.startswith('pinguim'): empluma(E)
        if n == 'polvo': costura(E)
    return _esp[n]
def tomba(z, pts):
    """o bicho tomba de lado e volta: pts = [(quadro, graus), ...]; cai rápido, levanta devagar"""
    def f(q): i = max([0] + [k for k in range(len(pts) - 1) if pts[k][0] <= q]); a, b = pts[i], pts[min(i + 1, len(pts) - 1)]; k = s01((q - a[0]) / max(1, b[0] - a[0])); z.tombo = mix(a[1], b[1], k * k if abs(b[1]) > abs(a[1]) else suave(k))
    cada(f); return z
def apaga_espiral(z, a, b):
    """o ouro da espiral some da pinça entre os quadros a e b"""
    cada(lambda q: [setattr(v, 'default_value', 1 - vai(q, a, b)) for v in z.forca])
def rota(pts, giro=0):
    """pts = [(quadro, x, y, olhar em graus[, z])]: passa por todos, macio na saída e na chegada"""
    pts = sorted(pts); an = [pts[0][3]]
    for p in pts[1:]: an.append(an[-1] + (p[3] - an[-1] + 180) % 360 - 180)
    def f(q):
        i = max([0] + [k for k in range(len(pts) - 1) if pts[k][0] <= q]); a, b = pts[i], pts[min(i + 1, len(pts) - 1)]; k = s01((q - a[0]) / max(1, b[0] - a[0])); k = k * k * (3 - 2 * k) * .35 + k * .65; g = gr(mix(an[i], an[min(i + 1, len(pts) - 1)], k) + giro); r = (mix(a[1], b[1], k), mix(a[2], b[2], k), g); return r + ((mix(a[4], b[4], k),) if len(a) > 4 and len(b) > 4 else ())
    return f
_n = [0]; AQUECE = []
def _bicho(E, nome, x, y, olhar, esc, rot, faz, tom, neve, giro, base):
    _n[0] += 1; i = _n[0]; pts = rot or [(1, x, y, olhar)]; z = E.nasce(f'{nome}{i}', esc, tom, neve, rota(pts, giro)); dur = lambda a: E.ac[a].frame_range[1] - E.ac[a].frame_range[0]; z.faz(base, 1 - 47 * i % 200 - 30, .8 + .05 * (i % 5), (D + 400) / dur(base), 0, True)
    for a, b in zip(pts, pts[1:]):
        d = math.hypot(b[1] - a[1], b[2] - a[2])
        if d > .03 and (len(a) < 5 or max(a[4], b[4]) < .01): n = b[0] - a[0]; v = d / (esc * PASSO[nome]) / (n / dur('anda')); z.faz('anda', a[0] - 5, max(.3, v), (n + 10) / (dur('anda') / max(.3, v)), 8)
        elif abs((b[3] - a[3] + 180) % 360 - 180) > 12 and (len(a) < 5 or max(a[4], b[4]) < .01): n = b[0] - a[0]; z.faz('anda', a[0], .8, n * .8 / dur('anda'), 8)
    for a, ini, *r in faz: v = r[0] if r else 1; rep = r[1] if len(r) > 1 else 1; z.faz(a, ini, v, rep, 14, rep == 1)
    return z
def caranguejo(x=0, y=0, olhar=270, esc=.7, rota=None, faz=(), base='parado', clara=False, espiral_=False, asa=False, frio=0, tom=None):
    """ações: parado, anda (automática na rota; ele anda DE LADO, então o olhar deve ficar a ~90 graus do caminho), larga (larga o que tem na pinça e recolhe), doente (encolhido), vira. faz = [(ação, quadro, velocidade, repetições)]"""
    z = _bicho(especie('caranguejo'), 'caranguejo', x, y, olhar, esc, rota, faz, tom or ((.72, .80, .95) if frio else None), frio, -90, base)
    if clara: casca_clara(z)
    if espiral_: espiral(z)
    if asa: asas_car(z); cada(lambda q: bate(z, 0, .2)) if asa is True else cada(lambda q: bate(z, *asa(q)))
    return z
def pinguim(x=0, y=0, olhar=270, esc=1.3, rota=None, faz=(), base='parado', faixa=False, neve=None, penas_=True, tom=None):
    """ações: parado, anda (automática na rota, sempre de frente), abriga (inclina e abre a asa como abrigo, 152 quadros, segura), nega (vira a cara), canta"""
    z = _bicho(especie('pinguim_faixa' if faixa else 'pinguim'), 'pinguim', x, y, olhar, esc, rota, faz, tom, (.12 if CLIMA.get('nome') == 'nevasca' else 0) if neve is None else neve, 0, base)
    if esc < .8 or PLUMA[0] != 'perto': veste(z, 'filhote' if esc < .8 else PLUMA[0], .12 if CLIMA.get('nome') == 'nevasca' else 0)
    if penas_: pn = penas(z); pn.data.shape_keys.key_blocks['fechada'].value = 1; pn.hide_render = True
    return z
PERNA = {0: 1.5, 2: 1.45, 5: 1.5, 7: 1.45}
def polvo(x=0, y=0, olhar=270, esc=.9, rota=None, anel=False, perna=True, palido=0, tom=None, passo=70, alto=.135, nada=0):
    """oito braços calculados; anda sozinho seguindo a rota. perna = quatro braços grossos (do ano 200 em diante); palido = .9 a partir do ano 600; nada > 0 = altura nadando"""
    _n[0] += 1; i = _n[0]; f = globals()['rota'](rota or [(1, x, y, olhar)]); z = Octo(especie('polvo'), f'polvo{i}', esc, f, tom=tom or ((1, 1, 1), (.90, .82, .80), (.82, .80, .92), (.95, .90, .78))[i % 4], anel=anel, grosso=PERNA if perna else None, passo=passo, alto=alto, fase=(i * .37) % 1, palido=palido, nada=nada)
    c = _esp['polvo'].barriga.copy(); c.hide_render = False; sc.collection.objects.link(c); c.parent = z.arm; c.modifiers[0].object = z.arm; z.b.mal.append(c); return z
def braco(p, k, alvo, a=1, b=10 ** 9, sobra=.5):
    """leva o braço k (0 a 7; 0,1 = frente direita, 6,7 = frente esquerda) do polvo p até alvo(q) -> Vector (ou ponto fixo) entre os quadros a e b; a ponta enrola no alvo"""
    f = alvo if callable(alvo) else (lambda q, v=Vector(alvo): v)
    def curva(q, s, R0, d, T):
        w = vai(q, a, a + 50) * (1 - vai(q, b, b + 50)); al = f(q); chao_ = R0 + d * (.55 * s.esc); chao_.z = alt(chao_.x, chao_.y) + .03; F = chao_.lerp(al, w); v = F - R0; L = v.length; B1 = R0 + d * (.30 * L) + Vector((0, 0, .18 * s.esc * (1 - .5 * w))); B2 = F - Vector((v.x, v.y, 0)).normalized() * (.25 * L) + Vector((0, 0, .10 * s.esc)); pts = [R0 * (1 - u) ** 3 + B1 * (3 * (1 - u) ** 2 * u) + B2 * (3 * (1 - u) * u * u) + F * u ** 3 for u in [i / 24 for i in range(25)]]; c = sum((pts[i + 1] - pts[i]).length for i in range(24)); r = max(0, T - c); an = math.atan2(v.y, v.x); p_ = pts[-1].copy(); n = 40
        for i in range(n): u = i / n; an += (.10 + .22 * u) * 1.3; ra = r / n; p_ = p_ + Vector((math.cos(an) * .8, math.sin(an) * .8, -.25 * math.cos(an * .5) * w)) * ra; p_.z = max(p_.z, alt(p_.x, p_.y) + .012); pts.append(p_.copy())
        return pts
    p.extra[k] = curva
def poe_asa(z, k=lambda q: 1, sobe=lambda q: .2, so=None):
    """abre as asas calculadas do pinguim: k(q) 0..1 quanto abre, sobe(q) ângulo em rad"""
    ps = next((o for o in z.mal if o.name.startswith('penas')), None); an = z.livre
    def f(s, q): (an and an(s, q)); v = s._abre = k(q); asas(s, v, sobe(q)); ps and (setattr(ps.data.shape_keys.key_blocks['fechada'], 'value', 1 - v), setattr(ps, 'hide_render', v < .04))
    z.livre = f
def segura(z, o, osso, desloc=(0, 0, 0), giro=(0, 0, 0), a=1, b=10 ** 9):
    """prende o objeto o no osso do bicho entre os quadros a e b (pinguim: 'asa_2.R' ou 'asa_2.L'; caranguejo: 'pinca_E_mao' grande, 'pinca_D_mao'); desloc no eixo do osso (y = ao longo)"""
    if osso.startswith('asa_2'): bo = z.arm.data.bones; L_ = (bo[osso].head_local - bo['asa_1' + osso[5:]].head_local).length * 1.15; desloc = (desloc[0], desloc[1] / .22 * L_ * .94, desloc[2])   # .22 = ponta da asa
    R = Matrix.Translation(Vector(desloc)) @ Euler([gr(v) for v in giro]).to_matrix().to_4x4(); e = o.scale.copy(); m0 = o.matrix_world.copy() if b < 10 ** 8 or a > 1 else None
    def f(q):
        if a <= q < b: m = z.arm.matrix_world @ z.arm.pose.bones[osso].matrix @ R; l, r, _ = m.decompose(); o.rotation_mode = 'QUATERNION'; o.location = l; o.rotation_quaternion = r; o.scale = e; f.u = (l.copy(), r.copy())
        elif q >= b and hasattr(f, 'u'): l, r = f.u; o.location = (l.x, l.y, mix(l.z, alt(l.x, l.y) + .02, s01((q - b) / 14) ** 2)); o.rotation_quaternion = r
    if b < 10 ** 8: AQUECE.append(int(b) - 1)
    PRESOS.append(f); return o
# ---------- objetos
def malha_(nome, V, F, mt, liso_=True): m = bpy.data.meshes.new(nome); m.from_pydata(V, [], F); m.polygons.foreach_set('use_smooth', [liso_] * len(F)); m.materials.append(mt); o = bpy.data.objects.new(nome, m); sc.collection.objects.link(o); return o
def _mat(nome, faz):
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    M, nt, b = material(nome); faz(nt, b); return M
def liso(nome, c1, c2, asp=.5, esc=14, metal=0, casaco=0):
    def f(nt, b): nt.links.new(mistura(nt, ruido(nt, esc, 6, .3, .7, 'Object'), c1, c2), b.inputs['Base Color']); b.inputs['Roughness'].default_value = asp; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = casaco
    return _mat(nome, f)
def METAL(): return liso('metal', (.30, .31, .33), (.52, .53, .56), .28, 22, .95)
def MADEIRA(): return liso('madeira', (.20, .12, .07), (.34, .22, .13), .75, 30)
def brasa(nome, cor, forca): 
    def f(nt, b): v = ruido(nt, 9, 7, .42, .62, 'Object'); nt.links.new(mistura(nt, v, (.03, .028, .03), (.12, .10, .10)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .45; r = no(nt, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); r.inputs['Scale'].default_value = 7; c = no(nt, 'ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'], r.inputs['Vector']); nt.links.new(mistura(nt, faixa_(nt, r.outputs['Distance'], .05, .0), (0, 0, 0), cor), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = forca
    return _mat(nome, f)
def concha(x, y, r=.15, giro=0, z=None, agua=False, comida=False, orvalho=False, marca=None):
    """concha de leque aberta (tigela). Devolve o objeto da concha; água e comida vão presas nela"""
    N, K = 231, 20; V, F = [], []; g = random.Random(x * 31 + y * 7)
    for j in range(K + 1):
        for i in range(N): t = j / K; w = i / N * 2 * math.pi; rr = r * t * (1 + .022 * math.cos(w * 21) * t ** 2) * (1 + .15 * math.cos(w)); V.append((rr * math.cos(w), rr * math.sin(w), r * .62 * t ** 2.1 + .022 * r * math.cos(w * 21) * t ** 1.5))
    for j in range(K):
        for i in range(N): F.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
    o = malha_('concha', V, F, liso('casca', (.78, .62, .50), (.52, .32, .24), .32, 14, 0, .35)); o.modifiers.new('g', 'SOLIDIFY').thickness = .045 * r; o.location = (x, y, (alt(x, y) if z is None else z) - .005); o.rotation_euler = (g.uniform(-.06, .06), g.uniform(-.06, .06), gr(giro)); AG = None
    def filho(c): c.parent = o; return c
    if agua or orvalho:
        def ma(nt, b): b.inputs['Base Color'].default_value = (.85, .95, .96, 1); b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.33; b.inputs['Roughness'].default_value = .01
        AG = _mat('orvalho', ma)
    if agua: bpy.ops.mesh.primitive_circle_add(vertices=48, radius=r * .80, fill_type='NGON', location=(.1 * r, 0, r * .36)); c = bpy.context.object; c.data.materials.append(AG); c.visible_shadow = False; filho(c)
    if orvalho:
        for i in range(12): w, u = g.uniform(0, 6.28), g.uniform(.86, .97); t = .0025 + .0045 * g.random(); bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=t, location=(r * u * (1 + .15 * math.cos(w)) * math.cos(w), r * u * (1 + .15 * math.cos(w)) * math.sin(w), r * .62 * u ** 2.1 + t * .4)); c = bpy.context.object; c.scale.z = .7; c.visible_shadow = False; c.data.materials.append(AG); filho(c)
    if comida:
        for i in range(9): w, u = g.uniform(0, 6.28), g.uniform(0, .6); c = peixe(0, 0, .55 * r, solto=True) if i < 3 else None; c = c or malha_('naco', *_bola(.16 * r * g.uniform(.7, 1.2), 8, g), liso('naco', (.46, .16, .09), (.62, .34, .20), .5)); c.location = (r * u * math.cos(w), r * u * math.sin(w), r * (.28 + .10 * g.random())); c.rotation_euler = (g.uniform(-.4, .4), g.uniform(-.4, .4), g.uniform(0, 6)); filho(c)
    if marca: c = malha_('marca', [(r * .5 * math.cos(w) * (1 + .15 * math.cos(w)), r * .5 * math.sin(w), r * .22) for w in [i / 24 * 6.283 for i in range(24)]] + [(r * .62 * math.cos(w) * (1 + .15 * math.cos(w)), r * .62 * math.sin(w), r * .30) for w in [i / 24 * 6.283 for i in range(24)]], [(i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i) for i in range(24)], liso('marca', marca, marca, .5)); filho(c)
    return o
def _bola(r, n, g): 
    V = [(0, 0, r)]; F = []
    for j in range(1, n): V += [(r * math.sin(math.pi * j / n) * math.cos(6.283 * i / n) * g.uniform(.85, 1.1), r * math.sin(math.pi * j / n) * math.sin(6.283 * i / n) * g.uniform(.85, 1.1), r * math.cos(math.pi * j / n)) for i in range(n)]
    V.append((0, 0, -r)); F += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]; F += [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, n - 1) for i in range(n)]; F += [(len(V) - 1, 1 + (n - 2) * n + (i + 1) % n, 1 + (n - 2) * n + i) for i in range(n)]; return V, F
def peixe(x, y, c=.22, giro=0, z=None, solto=False, seco=False):
    N, K = 14, 16; V, F = [], []
    for j in range(K + 1):
        t = j / K; h = .17 * math.sin(math.pi * min(1, t * 1.12) ** .72) ** .9 * (1 - .15 * t) if t < .86 else .035 + .16 * ((t - .86) / .14) ** 1.3; l = h * (.46 if t < .82 else .46 * max(.06, 1 - (t - .82) * 7))
        for i in range(N): w = 6.283 * i / N; V.append(((t - .5) * c, l * c * math.cos(w), h * c * math.sin(w) * .9))
    for j in range(K): F += [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for i in range(N)]
    F.append(tuple(range(N))[::-1]); o = malha_('peixe', V, F, liso('peixe_seco', (.36, .22, .12), (.58, .42, .26), .55, 40 / c * .2) if seco else liso('peixe', (.34, .40, .44), (.66, .70, .70), .25, 40 / c * .2, .25, .3)); o.rotation_euler = (1.35, 0, gr(giro))
    if not solto: o.location = (x, y, (alt(x, y) if z is None else z) + .045 * c)
    return o
def ferramenta(tipo='martelo', esc=.5):
    """martelo | enxada | lamina | vara. Nasce na origem com o cabo no eixo y (ponta em +y); use segura() para pôr na asa/pinça, ou mude .location/.rotation_euler"""
    def cil(r0, r1, y0, y1, n=14, cx=0, cz=0): return [(cx + r * math.cos(6.283 * i / n), y, cz + r * math.sin(6.283 * i / n)) for r, y in ((r0, y0), (r1, y1)) for i in range(n)], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)] + [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    o = bpy.data.objects.new(tipo, None); sc.collection.objects.link(o)
    def p(V, F, mt, bis=.006): c = malha_('peca', [Vector(v) * esc for v in V], F, mt, False); m = c.modifiers.new('b', 'BEVEL'); m.width = bis * esc; m.segments = 2; c.parent = o; return c
    def cubo(x, y, z, a, b, c_): V = [(x + sx * a, y + sy * b, z + sz * c_) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; return V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    if tipo != 'lamina': p(*cil(.022, .018, -.25, .55), MADEIRA())
    if tipo == 'martelo': p(*cubo(0, .55, 0, .16, .065, .065), METAL(), .012)
    if tipo == 'enxada': V, F = cubo(.11, .55, 0, .13, .012, .09); p([(x, y - (.05 if x > .1 else 0), z * (1.25 if x > .1 else .6)) for x, y, z in V], F, METAL())
    if tipo == 'lamina': p([(0, 0, .03), (0, 0, -.03), (.008, .05, .05), (.008, .05, -.05), (0, .50, 0), (-.008, .05, .05), (-.008, .05, -.05), (0, .30, .045), (0, .30, -.045)], [(0, 1, 3, 2), (1, 0, 5, 6), (2, 3, 8, 4, 7), (6, 5, 7, 4, 8), (2, 7, 5, 0), (3, 1, 6, 8)], METAL(), .002)
    return o
def fogo(x, y, tam=.35, z=None, lenha=True, forca=26):
    """chama viva com luz que treme; tam = altura"""
    z = alt(x, y) if z is None else z; nt_ = []
    def ma(nt, b):
        o = next(k for k in nt.nodes if k.type == 'OUTPUT_MATERIAL'); c = no(nt, 'ShaderNodeTexCoord'); s = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(c.outputs['Generated'], s.inputs[0]); h = s.outputs['Z']; lw = no(nt, 'ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35; fa = conta(nt, 'SUBTRACT', 1, lw.outputs['Facing']); al = conta(nt, 'MULTIPLY', conta(nt, 'POWER', fa, 1.6), faixa_(nt, h, 1.0, .25)); e = no(nt, 'ShaderNodeEmission'); nt.links.new(mistura(nt, faixa_(nt, conta(nt, 'ADD', h, conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', .7, fa), .5)), .15, .75), (1, .46, .10), (1, .11, .012)), e.inputs['Color']); e.inputs['Strength'].default_value = 2.1; t = no(nt, 'ShaderNodeBsdfTransparent'); x_ = no(nt, 'ShaderNodeMixShader'); nt.links.new(al, x_.inputs[0]); nt.links.new(t.outputs[0], x_.inputs[1]); nt.links.new(e.outputs[0], x_.inputs[2]); nt.links.new(x_.outputs[0], o.inputs['Surface'])
    M = _mat('chama', ma); L = []; N, K = 16, 16; g = random.Random(x * 13 + y)
    for c in range(5):
        a = g.uniform(0, 6.28); d = 0 if c == 0 else tam * .20; e = 1 if c == 0 else g.uniform(.5, .8); V = [(0, 0, 0)] * (N * (K + 1)); F = [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(K) for i in range(N)]; o = malha_('chama', V, F, M); o.location = (x + d * math.cos(a), y + d * math.sin(a), z + .01); o.visible_shadow = False; L.append((o, e, g.uniform(0, 50)))
    lu = bpy.data.objects.new('luz', bpy.data.lights.new('luz', 'POINT')); lu.data.color = (1, .50, .20); lu.data.shadow_soft_size = tam * .3; lu.location = (x, y, z + tam * .75); sc.collection.objects.link(lu); viva = {'k': lambda q: 1}
    def f(q):
        t = q / FPS; k = max(.0001, viva['k'](q)); lu.data.energy = forca * tam / .35 * k * (1 + .16 * math.sin(t * 11) + .12 * math.sin(t * 17.3 + 1) + .08 * math.sin(t * 29))
        for o, e, s in L:
            P_ = []
            for j in range(K + 1):
                v = j / K; r = tam * .21 * e * k * math.sin(math.pi * min(1, .16 + .84 * v) ** .75) ** 1.1 * (1 - v ** 3 * .9); ox = tam * .20 * v ** 1.4 * nz(s, v * 1.6 - t * 1.9, 1.3, 1); oy = tam * .20 * v ** 1.4 * nz(s, v * 1.6 - t * 1.9, 1.3, 7); hh = tam * e * k * v * (1 + .22 * nz(s, t * 2.2, 1, 3)); P_ += [(ox + r * math.cos(6.283 * i / N), oy + r * math.sin(6.283 * i / N), hh) for i in range(N)]
            o.data.vertices.foreach_set('co', np.array(P_, np.float32).ravel()); o.data.update()
    cada(f)
    if lenha:
        for i in range(6): a = i * 1.05 + g.uniform(-.2, .2); c = malha_('lenha', *(lambda n, L_, r_: ([(t_ * L_, r_ * math.cos(6.283 * k / n), r_ * math.sin(6.283 * k / n)) for t_ in (-.1, 1) for k in range(n)], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]))(9, tam * .62, tam * .055), MADEIRA()); c.location = (x + math.cos(a) * tam * .5, y + math.sin(a) * tam * .5, z + .02); c.rotation_euler = (0, gr(-16), a + math.pi)
    return viva   # viva['k'] = lambda q: 0..1 apaga ou acende
def tocha(x, y, alto=.5, tam=.16, z=None):
    z = alt(x, y) if z is None else z; c = ferramenta('vara', alto / .8); c.location = (x, y, z + alto * .31); c.rotation_euler = (gr(90), 0, 0); return fogo(x, y, tam, z + alto * .98, False, 9)
def pedra(x, y, tam=.5, giro=0, z=None, afunda=.25, achata=1, tipo='rock_09'): return poe(modelo_(tipo)[0], (x, y) if z is None else (x, y, z), tam, giro, afunda, achata, alt if z is None else None)
def estrela(x, y, tam=.4, z=None, calor=2.5):
    """pedaço da estrela: metal escuro com poucas rachaduras acesas (calor 0 = fria)"""
    def ma(nt, b):
        nt.links.new(mistura(nt, ruido(nt, 26, 8, .3, .7), (.035, .034, .038), (.20, .19, .20)), b.inputs['Base Color']); b.inputs['Metallic'].default_value = .8; b.inputs['Roughness'].default_value = .42; n = no(nt, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 7; g = no(nt, 'ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'], n.inputs['Vector']); f = faixa_(nt, conta(nt, 'ABSOLUTE', conta(nt, 'SUBTRACT', n.outputs['Fac'], .5)), .020, .002); m = ruido(nt, 3, 3, .40, .50); nt.links.new(mistura(nt, conta(nt, 'MULTIPLY', f, m), (0, 0, 0), (1, .30, .05)), b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = calor * 3; bp = no(nt, 'ShaderNodeBump'); bp.inputs['Distance'].default_value = .03; nt.links.new(ruido(nt, 14, 9, .2, .8), bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    o = poe(modelo_('namaqualand_boulder_02' if CLIMA['onde'] in ('praia', 'escarpa') else 'coast_rocks_05')[0], (x, y, alt(x, y) if z is None else z), tam, 1.1, .12, 1.15); o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(_mat('estrela', ma)); return o
def abrigo(x, y, r=.8, giro=270, mt='pedra', porta=True):
    """casa baixa em cúpula: 'pedra' = pedras empilhadas (pinguim: forja, ninho alto); 'barro' = monte de barro (caranguejo, polvo). giro = para onde a entrada olha. Devolve a laje da porta (ou None): porta.fecha(q0, q1) anima"""
    g = random.Random(x * 17 + y * 3); z0 = alt(x, y); ab = .50
    def dentro(w, h): w = abs((w + math.pi) % 6.2832 - math.pi); return w < ab and h < .58 * (1 - (w / ab) ** 2.5) ** .5
    N, K = 120, 34; V, F = [], []; R = r * (.93 if mt == 'pedra' else 1)
    for a in range(K + 1):
        for i in range(N): w = 6.2832 * i / N; v = a / K; n_ = noise.noise(Vector((math.cos(w) * 1.6 + x, math.sin(w) * 1.6, v * 2))) + .4 * noise.noise(Vector((math.cos(w) * 5, math.sin(w) * 5 + x, v * 6))); rr = R * math.cos(v * 1.5) ** .62 * (1 + (.05 if mt == 'pedra' else .10) * n_); V.append((rr * math.cos(w), rr * math.sin(w), R * (.95 if mt == 'pedra' else .80) * math.sin(v * 1.5)))
    for a in range(K):
        for i in range(N):
            if not dentro((i + .5) / N * 6.2832, math.sin((a + .5) / K * 1.5) * .95): F.append((a * N + i, a * N + (i + 1) % N, (a + 1) * N + (i + 1) % N, (a + 1) * N + i))
    F.append(tuple(K * N + i for i in range(N)))
    def ma(nt, b): te = 'rock_face_03' if mt == 'pedra' else 'mud_cracked_dry_riverbed_002'; nt.links.new(mistura(nt, 1, imagem(nt, te, 'cor', .7, False), (.34, .32, .31) if mt == 'pedra' else (.92, .82, .72), 'MULTIPLY'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; bp = no(nt, 'ShaderNodeBump'); bp.inputs['Distance'].default_value = .05; nt.links.new(imagem(nt, te, 'alt', .7), bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    novo = ('casa_' + mt) not in bpy.data.materials; M = _mat('casa_' + mt, ma); novo and CLIMA['neve'] and mt != 'pedra' and cobre_de_neve(M, .40); o = malha_('casa', V, F, M); o.modifiers.new('g', 'SOLIDIFY').thickness = .12 * r; o.location = (x, y, z0 - .06); o.rotation_euler.z = gr(giro)
    if mt == 'pedra':
        nf = 9
        for a in range(nf):
            v = (a + .35) / nf; cr = r * math.cos(v * 1.5) ** .62; n = max(3, int(6.2832 * cr / (r * .27)))
            for i in range(n):
                w = 6.2832 * (i + .5 * (a % 2)) / n + g.uniform(-.05, .05); h = math.sin(v * 1.5) * .95
                if dentro(w, h - .03): continue
                W_2 = w + gr(giro); q = poe(modelo_('rock_09')[0], (x + cr * math.cos(W_2), y + cr * math.sin(W_2), z0 - .03 + r * h - .06 * r), r * g.uniform(.34, .46), W_2 + 1.57 + g.uniform(-.25, .25), 0, g.uniform(1.0, 1.35)); q.rotation_euler.x += g.uniform(-.12, .12)
    else:
        for i in range(9): w = g.uniform(.9, 5.4); v = g.uniform(.25, .8); cr = R * math.cos(v * 1.5) ** .62; W_2 = w + gr(giro); c = poe(modelo_('lambis_shell')[0], (x + cr * math.cos(W_2), y + cr * math.sin(W_2), z0 + R * .80 * math.sin(v * 1.5) - .05), r * .20, g.uniform(0, 6), 0)
    if not porta: return None
    L = pedra(x, y, r * .86, 0, alt(x, y), 0, 1); L.rotation_euler = (L.rotation_euler.x, L.rotation_euler.y + gr(90), gr(giro)); dx, dy = math.cos(gr(giro)), math.sin(gr(giro)); ab_ = Vector((x + dx * r * 1.02 - dy * r * .85, y + dy * r * 1.02 + dx * r * .85, alt(x, y) + .30 * r)); fe = Vector((x + dx * r * 1.02, y + dy * r * 1.02, alt(x, y) + .30 * r)); L.location = ab_
    class Porta:
        def fecha(s, q0, q1): cada(lambda q: setattr(L, 'location', ab_.lerp(fe, vai(q, q0, q1))))
        def fechada(s): L.location = fe
    return Porta()
def terracos(x, y, larg=3, n=3, alt_=.38, prof=.8):
    """degraus de pedra com neve, para a cidade dos pinguins, subindo para o fundo"""
    M = _mat('terraco', lambda nt, b: (nt.links.new(mistura(nt, 1, imagem(nt, 'rock_face_03', 'cor', .45, False), (.75, .76, .82), 'MULTIPLY'), b.inputs['Base Color']), setattr(b.inputs['Roughness'], 'default_value', .85))); CLIMA['neve'] and cobre_de_neve(M, .55)
    for k in range(n):
        N = 60; y0 = y + k * prof; z = alt(x, y) + (k + 1) * alt_; V = [(x + (i / N - .5) * larg * (1 - .10 * k), y0 + .10 * nz(i * .2, k, 1, 3) + d, z * (1 if h else 0) + (-.6 if not h else .02 * nz(i * .3, k, 1, 5))) for d, h in ((0, 0), (0, 1), (prof * 1.3, 1)) for i in range(N + 1)]; F = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(2) for i in range(N)]; o = malha_('terraco', V, F, M, False); o.modifiers.new('b', 'BEVEL').width = .03
    return lambda k: (y + k * prof + prof * .5, alt(x, y) + (k + 1) * alt_)   # (y, z) do meio do degrau k
def topo(x, y):
    """altura do que estiver em (x, y): pedra, degrau, chão. Use para pôr coisa em cima de pedra: concha(x, y, z=topo(x, y))"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); z = 12
    for _ in range(40):   # pula os moldes escondidos
        ok, p, _n_, _i, o, _m = sc.ray_cast(dg, Vector((x, y, z)), Vector((0, 0, -1)))
        if not ok: break
        if not o.hide_render: return p.z
        z = p.z - .002
    return alt(x, y)
def garra(z, lados='LR', esc=1.):
    """os três dedos com unha na ponta da asa do pinguim (do ano 200 em diante). Fecha com z.fecha = lambda q: 0..1"""
    M = liso('garra', (.035, .032, .035), (.11, .10, .10), .38, 30, 0, .3); z.fecha = getattr(z, 'fecha', lambda q: .35)
    for la in lados:
        for k in (-1, 0, 1):
            n_, K = 10, 9; V = [(0, 0, 0)] * (n_ * (K + 1)); F = [(a * n_ + i, a * n_ + (i + 1) % n_, (a + 1) * n_ + (i + 1) % n_, (a + 1) * n_ + i) for a in range(K) for i in range(n_)]; o = malha_('garra', V, F, M); segura(z, o, 'asa_2.' + la, (k * .011, .170, 0), (0, 0, -k * 20)); o.scale = (1, 1, 1)
            def f(q, o=o, k=k, e=z.esc * esc * .62):
                c = z.fecha(q); p = Vector((0, 0, 0)); P_ = []; a = .1
                for j_ in range(K + 1): u = j_ / K; r = .0125 * e * (1 - u) ** .75 * (1 + .25 * math.sin(u * 9)) + .0008; t_ = Vector((0, math.cos(a), math.sin(a))); n2 = Vector((0, -math.sin(a), math.cos(a))); P_ += [p + Vector((1, 0, 0)) * (r * math.cos(6.283 * i / n_)) + n2 * (r * math.sin(6.283 * i / n_)) for i in range(n_)]; p = p + t_ * (.0125 * e); a += .10 + .33 * c
                o.data.vertices.foreach_set('co', np.array([tuple(v) for v in P_], np.float32).ravel()); o.data.update()
            cada(f)
def ninho(x, y, r=.28, ovos=2, z=None):
    g = random.Random(x * 7 + y); z = alt(x, y) if z is None else z
    for i in range(26): a = 6.283 * i / 13 + g.uniform(-.1, .1); k = r * (1 + .10 * (i // 13)) * g.uniform(.92, 1.08); pedra(x + k * math.cos(a), y + k * math.sin(a), r * g.uniform(.24, .36), g.uniform(0, 6), z + .03 * (i // 13), .3)
    for i in range(ovos): bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=r * .30, location=(x + r * .30 * math.cos(i * 3.1 + .4), y + r * .30 * math.sin(i * 3.1 + .4), z + r * .24)); o = bpy.context.object; o.scale = (1, .78, .78); o.rotation_euler.z = g.uniform(0, 3); bpy.ops.object.shade_smooth(); o.data.materials.append(liso('ovo', (.80, .80, .74), (.66, .68, .62), .45, 30))
def horta(x, y, fil=3, col=6, passo=.22, alto=.16):
    """canteiro com mudas em fileiras"""
    M = _mat('muda', lambda nt, b: (setattr(b.inputs['Base Color'], 'default_value', (.07, .16, .03, 1)), setattr(b.inputs['Roughness'], 'default_value', .5))); g = random.Random(3); V, F = [], []
    for i in range(fil):
        for j in range(col):
            X, Y = x + (j - col / 2) * passo + g.uniform(-.02, .02), y + i * passo * 1.3; Z = alt(X, Y)
            for k in range(8):
                a = k * .8 + g.uniform(0, .4); L = alto * g.uniform(.6, 1.15); n = len(V); c, s_ = math.cos(a), math.sin(a); q = g.uniform(.55, 1.05)
                for u in range(7): v = u / 6; d = L * .8 * math.sin(v * q * 1.3); h = L * (math.sin(v * 2.2) * .62); w = .020 * L / .16 * math.sin(math.pi * (.10 + .88 * v)) ** .8; V += [(X + c * d - s_ * w, Y + s_ * d + c * w, Z + h + .25 * w), (X + c * d, Y + s_ * d, Z + h), (X + c * d + s_ * w, Y + s_ * d - c * w, Z + h + .25 * w)]
                F += [(n + u * 3 + e, n + u * 3 + e + 1, n + u * 3 + e + 4, n + u * 3 + e + 3) for u in range(6) for e in (0, 1)]
    return malha_('horta', V, F, M)
def alga(x, y, alto=2.6, n=7, sem=1):
    """moita de alga: talo mole com folhas dos dois lados, tudo na mesma corrente"""
    g = random.Random(sem)
    def ma(nt, b): nt.links.new(mistura(nt, ruido(nt, 5, 6, .3, .7), (.040, .052, .012), (.135, .120, .026)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .38; b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Scale'].default_value = .05
    M = _mat('alga', ma); K = 16; F, B_ = [], []; nv = 0
    for i in range(max(3, n - 2)):
        a, r, al, f = g.uniform(0, 6.28), g.uniform(.02, .20), alto * g.uniform(.5, 1.1), g.uniform(0, 6.28); X, Y = x + r * math.cos(a), y + r * math.sin(a); z0 = alt(X, Y) - .03
        for k in range(K + 1):   # talo de quatro lados
            w = .011 * (1 - .6 * k / K); B_ += [(X, Y, z0, al, f, a, k / K, w * math.cos(c), w * math.sin(c), 0.) for c in (0, 1.57, 3.14, 4.71)]
            if k: F += [(nv + (k - 1) * 4 + c, nv + (k - 1) * 4 + (c + 1) % 4, nv + k * 4 + (c + 1) % 4, nv + k * 4 + c) for c in range(4)]
        nv += (K + 1) * 4
        for k in range(2, K * 2):   # folhas
            u = k / (K * 2); la = k * 2.4 + f; co = .26 * g.uniform(.7, 1.2) * (1 - .55 * u); ca, sa = math.cos(la), math.sin(la)
            for j in range(7): v = j / 6; w = .030 * math.sin(math.pi * min(1, .12 + v * .88)) ** .7; h = co * (.55 * v - .62 * v * v); B_ += [(X, Y, z0, al, f, a, u, ca * co * v - sa * w * m, sa * co * v + ca * w * m, h) for m in (-1, 1)]
            F += [(nv + j * 2, nv + j * 2 + 1, nv + j * 2 + 3, nv + j * 2 + 2) for j in range(6)]; nv += 14
    B_ = np.array(B_, np.float32); o = malha_('alga', [(0, 0, 0)] * len(B_), F, M); C = np.zeros((len(B_), 3), np.float32); X, Y, z0, al, f, a, u, dx, dy, dz = B_.T
    def anda(q): t = q / FPS; b = al * u ** 1.5; ponta = np.hypot(dx, dy); C[:, 0] = X + b * (.24 * np.sin(t * .9 + X * .5 - u * 2.2) + .05 * np.sin(t * 1.7 + f)) + .14 * u * al * np.cos(a) + dx; C[:, 1] = Y + .16 * b * np.cos(t * .7 + X * .5 - u * 2) + .14 * u * al * np.sin(a) + dy; C[:, 2] = z0 + u * al * .96 + dz + ponta * .28 * np.sin(t * 1.5 + f - u * 3 - ponta * 8); o.data.vertices.foreach_set('co', C.ravel()); o.data.update()
    cada(anda)
def espiral_chao(x, y, r=.28, voltas=2.6, desenha=None, apaga=None, giro=0):
    """a espiral riscada na areia. desenha=(q0, q1) vai sendo riscada; apaga=(q0, q1) o vento alisa até sumir"""
    N = 260; V, F = [], []; P_ = [(-.030, .000), (-.018, .011), (-.008, .003), (0, -.004), (.008, .003), (.018, .011), (.030, .000)]; nP = len(P_)
    for i in range(N + 1):
        u = i / N; a = u * voltas * 6.283 + gr(giro); R = r * (.06 + .94 * u); g = 1 + .18 * nz(i * .07, x, 1, 3)
        for d, h in P_: X, Y = x + (R + d * r / .28 * 1.0) * math.cos(a), y + (R + d * r / .28) * math.sin(a); V.append((X, Y, alt(X, Y) + .003 + h * g * r / .28))
    for i in range(N): F += [(i * nP + k, i * nP + k + 1, (i + 1) * nP + k + 1, (i + 1) * nP + k) for k in range(nP - 1)]
    ch = bpy.data.materials['chao'].copy(); ch.name = 'risco'; nt = ch.node_tree; b = next(k for k in nt.nodes if k.type == 'BSDF_PRINCIPLED'); nt.links.new(mistura(nt, 1, cor_de(nt, b), (.52, .47, .42), 'MULTIPLY'), b.inputs['Base Color']); o = malha_('risco', V, F, ch); Z0 = np.array([v[2] for v in V]); B0 = np.array([alt(v[0], v[1]) for v in V]); C = np.array(V, np.float32); I = np.arange(len(V)) // nP / N
    def f(q):
        k = np.ones(len(V)); 
        if desenha: k = np.clip((vai(q, *desenha) * 1.03 - I) / .02, 0, 1)
        if apaga: w = np.array([.5 + .5 * nz(v[0], v[1], 3.1, 8) for v in V]) if not hasattr(f, 'w') else f.w; f.w = w; k = k * (1 - np.clip(s01((q - apaga[0]) / (apaga[1] - apaga[0])) * 1.6 - w * .6, 0, 1))
        C[:, 2] = B0 - .02 + (Z0 - B0 + .02) * k; o.data.vertices.foreach_set('co', C.ravel()); o.data.update()
    cada(f); return o
def luz(cor, x, y, z, forca, tam=2.4, alvo=None):
    """a luz de uma deusa. cor: 'chatgpt' verde | 'gemini' azul | 'claude' âmbar. forca = número ou função(q) (80 a 200)"""
    c = {'chatgpt': (.26, 1, .72), 'gemini': (.34, .58, 1), 'claude': (1, .62, .28)}.get(cor, cor); L = luz_deusa(c, (x, y, z), alvo or (0, 0, .1), tam); cada(lambda q: setattr(L.data, 'energy', (forca(q) if callable(forca) else forca) * .5 * (1 + .05 * math.sin(q * .05)))); return L
CAM = []
def camera(*cortes):
    """cada corte = [(quadro, (x, y, acima do chão), (alvo x, y, z acima do chão), lente mm, abertura f), ...]; 2+ chaves = a câmera viaja macio entre elas (sempre dar 2, para nunca parar). z conta a partir do chão"""
    for c in cortes: CAM.append(sorted(c, key=lambda k: k[0]))
def _camera(q):
    c = [k for k in CAM if k[0][0] <= q] or CAM[:1]; c = c[-1]; i = max([0] + [k for k in range(len(c) - 1) if c[k][0] <= q]); a, b = c[i], c[min(i + 1, len(c) - 1)]; k = s01((q - a[0]) / max(1, b[0] - a[0])); k = k if len(c) == 2 else mix(k, k * k * (3 - 2 * k), .5); ch = lambda v: Vector((v[0], v[1], v[2] + alt(v[0], v[1]))); p = ch(a[1]).lerp(ch(b[1]), k); t = ch(a[2]).lerp(ch(b[2]), k); t0 = q / FPS; p += Vector((math.sin(t0 * .7), math.sin(t0 * .53 + 1), math.sin(t0 * .61 + 2))) * .004; di = (t - p).length; t = t + Vector((math.sin(t0 * 1.9) + .5 * math.sin(t0 * 4.3 + 1), 0, .7 * math.sin(t0 * 2.3 + 2) + .4 * math.sin(t0 * 5.1))) * (di * .0026); olha(p, t, mix(a[3], b[3], k), t, mix(a[4] if len(a) > 4 else 2.8, b[4] if len(b) > 4 else 2.8, k))
exec(compile(open(os.path.join(AQUI, 'esp_estados.py'), encoding='utf-8').read(), 'esp_estados.py', 'exec'))
exec(compile(open(os.path.join(AQUI, 'esp_camera.py'), encoding='utf-8').read(), 'esp_camera.py', 'exec'))
for _f in sorted(glob.glob(os.path.join(AQUI, 'planos3d_*.py'))): exec(compile(open(_f, encoding='utf-8').read(), _f, 'exec'))
globals()['p_' + PLANO]()
if CLIMA['nome'] == 'fundo':
    for m in list(bpy.data.materials):
        if m.use_nodes: [cada(lambda q, w=w: setattr(w, 'default_value', q / FPS * .35)) for w in caustica(m, 2.6, 1.25)]
for m in list(bpy.data.materials):
    if m.use_nodes and m.name.split('.')[0] not in ('agua', 'orvalho', 'membrana', 'chama'): nevoa(m, *CLIMA['nevoa'])
exec(compile(open(os.path.join(AQUI, 'esp_vida.py'), encoding='utf-8').read(), 'esp_vida.py', 'exec')); prepara_vida(); pegadas()
def quadro(q):
    for f in TODO: f(q)
    assenta(q, alt); bpy.context.view_layer.update(); vida(q)
    for f in PRESOS: f(q)
    (camera_cena(q) or (CAM and _camera(q))); d = cam.matrix_world.to_3x3() @ Vector((0, 0, -1)); [n.vai(q, tuple(cam.location + d * k)) for n, k in CLIMA.get('ar', ())]
for _q in sorted(set(AQUECE)): sc.frame_set(_q); quadro(_q)   # render em pedaços: acha onde cada objeto foi largado
arma_camera()
filma(quadro, CLIMA['expo'])
