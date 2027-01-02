"""Prova de imagem da praia: liga UMA correção por vez por cima do motor atual, sem mexer em cena nenhuma. Carregada pelo esp_filme só quando existe PROVA.
PROVA = lista separada por vírgula (vazia = exatamente como está hoje):
  luz     sai a caixa de estúdio; o sol vai para o lugar do sol do próprio céu, com a força que dá PONTOS de sombra
  lente   abertura calculada para o tamanho real do bicho
  ceu     troca o céu por um com sol baixo de verdade (CEU=nome do Poly Haven)
  fundo   sai a serra lisa e o vulcão de bolo; entra horizonte de mar e um cone com inclinação medida
  areia   malha fina com relevo de verdade e areia vulcânica grão a grão
  tralha  pedrinhas, cacos de concha, torrões e alga na linha de maré
  casca   brilho, poro e variação na pele do caranguejo
TOMADA = perto | medio | rosto (vazio = a câmera da cena). K = unidades por metro."""
PV = set(filter(None, os.environ.get('PROVA', '').split(','))); K = float(os.environ.get('K', '6.3')); E_ = os.environ.get
PONTOS = float(E_('PONTOS', '2.3')); CEU2 = E_('CEU', 'syferfontein_18d_clear_puresky'); AZ_SOL = float(E_('AZ_SOL', '125')); print('PROVA', sorted(PV), 'K', K, flush=True)
nz3 = lambda p, e, s=0: noise.noise(Vector((p[0] * e + s, p[1] * e - s * .7, p[2] * e + s * .3)))
def liga(nt, a, b): nt.links.new(a, b); return b
def rampa(nt, v, paradas, modo='CONSTANT'):
    r = no(nt, 'ShaderNodeValToRGB'); r.color_ramp.interpolation = modo; el = r.color_ramp.elements
    while len(el) < len(paradas): el.new(.5)
    for e, (p, c) in zip(el, paradas): e.position = p
    for e, (p, c) in zip(sorted(el, key=lambda e: e.position), paradas): e.color = (*c, 1)
    nt.links.new(v, r.inputs['Fac']); return r.outputs['Color']
def suave_(nt, v, a, b): m = no(nt, 'ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHSTEP'; m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b; nt.links.new(v, m.inputs['Value']); return m.outputs['Result']
def ruido_em(nt, vetor, esc, det=6, de=.4, ate=.6, estica=None):
    if estica: m = no(nt, 'ShaderNodeMapping'); m.inputs['Scale'].default_value = estica; nt.links.new(vetor, m.inputs['Vector']); vetor = m.outputs['Vector']
    r = no(nt, 'ShaderNodeTexNoise'); r.inputs['Scale'].default_value = esc; r.inputs['Detail'].default_value = det; nt.links.new(vetor, r.inputs['Vector']); return faixa_(nt, r.outputs['Fac'], de, ate)
def relevo_(nt, altura, dist, normal=None, forca=1.):
    b = no(nt, 'ShaderNodeBump'); b.inputs['Distance'].default_value = dist; nt.links.new(altura, b.inputs['Height']); normal and nt.links.new(normal, b.inputs['Normal'])
    if isinstance(forca, (int, float)): b.inputs['Strength'].default_value = forca
    else: nt.links.new(forca, b.inputs['Strength'])
    return b.outputs['Normal']
# ---------- luz
if 'luz' in PV:
    def luz(cor, x, y, z, forca, tam=2.4, alvo=None): L = luz_deusa((1, 1, 1), (x, y, z), alvo or (0, 0, .1), tam); L.hide_render = True; return L
def sol_do_ceu():
    """acha o sol dentro da foto do céu, gira céu e sol juntos para a contraluz lateral e dosa a lâmpada pela sombra pedida"""
    nt = sc.world.node_tree; e = next(n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT'); mp = next(n for n in nt.nodes if n.type == 'MAPPING'); forca = nt.nodes['Background'].inputs['Strength'].default_value
    if 'ceu' in PV: e.image = bpy.data.images.load(f'{P}/{CEU2}.hdr')
    W, H = e.image.size; a = np.empty(W * H * 4, np.float32); e.image.pixels.foreach_get(a); a = a.reshape(H, W, 4)[..., :3]; lu = a @ np.array([.2126, .7152, .0722], np.float32); th = (np.arange(H) + .5) / H * math.pi - math.pi / 2
    br = lu > lu.max() * .3; jj, ii = np.nonzero(br); w = lu[br]; j0, i0 = np.unravel_index(lu.argmax(), lu.shape); perto = (np.abs(jj - j0) < H / 60) & (np.abs(ii - i0) < W / 60); J = (jj[perto] * w[perto]).sum() / w[perto].sum(); I = (ii[perto] * w[perto]).sum() / w[perto].sum(); alt_ = (J + .5) / H * math.pi - math.pi / 2; az = math.pi - (I + .5) / W * 2 * math.pi
    dO = np.cos(th) * (math.pi / H) * (2 * math.pi / W); cima = th > 0; ceu = float((np.minimum(lu, 6) * forca * (np.sin(th) * dO)[:, None])[cima].sum()); real = float((np.maximum(lu - 6, 0) * forca * (np.sin(th) * dO)[:, None])[cima].sum()); cr = a[max(0, j0 - 2):j0 + 3, max(0, i0 - 2):i0 + 3].reshape(-1, 3).mean(0); cr = cr / cr.max()
    c = ([k for k in sorted(CENAS, key=lambda c: c['a']) if 'az' in k] or [dict(az=gr(270))])[0]; alvo = c['az'] + gr(AZ_SOL); g = alvo - az; mp.inputs['Rotation'].default_value = (0, 0, -g); d = Vector((math.cos(alvo) * math.cos(alt_), math.sin(alvo) * math.cos(alt_), math.sin(alt_)))
    o = next(o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'); o.data.angle = .0093; o.data.energy = (2 ** PONTOS - 1) * ceu / math.sin(alt_); cor = tuple(float(mix(1, v, .8)) for v in cr); o.data.color = cor; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    print('SOL: altura', round(math.degrees(alt_), 1), 'giro', round(math.degrees(g)), 'ceu no chao', round(ceu, 2), 'sol da foto', round(real, 2), 'pontos da foto', round(math.log2(1 + real / max(1e-6, ceu)), 2), 'lampada', round(o.data.energy, 2), 'cor', [round(v, 2) for v in cor], flush=True)
# ---------- lente: f real / K, com a folga que o quadro pequeno permite
ABRE = {'geral': 2.4, 'aberto': 2.2, 'inteiro': 2.0, 'busto': 1.6, 'olhos': 2.5}
# ---------- fundo
if 'fundo' in PV:
    def horizonte(onde, clima, sem): pass
    def vulcao(erupta=None, az=64, longe=900, alto=150):
        """cone com a inclinação medida nos vulcões de verdade: uns 33 graus no alto, 20 no meio, 5 na base"""
        a = gr(az); cx, cy = longe * math.cos(a), longe * math.sin(a); n, KK = 220, 90; r0 = alto / math.tan(gr(33)); boca = .085 * alto / .65; V = []
        for k in range(KK + 1):
            r = boca + (4.2 * r0 - boca) * (k / KK) ** 1.7; h0 = alto * math.exp(-(r - boca) / r0)
            for i in range(n):
                w = 6.2832 * i / n; cw, sw = math.cos(w), math.sin(w); sulco = nz(cw * 9 + r * .002, sw * 9, 1, 3) * .6 + nz(cw * 23, sw * 23 + r * .004, 1, 5) * .35; f = math.sin(math.pi * min(1, k / KK * 1.15)) ; V.append((cx + r * cw, cy + r * sw, h0 * (1 + .05 * nz(cw * 2, sw * 2, 1, 8)) + sulco * alto * .035 * f + (alto * .03 * nz(cw * 3, sw * 3, 1, 2) if k < 3 else 0) - 2))
        M, nt, b = material('vulcao'); nt['nevoa'] = 1; g = no(nt, 'ShaderNodeNewGeometry'); pos = g.outputs['Position']; c = mistura(nt, ruido_em(nt, pos, .020, 9, .35, .65), (.040, .034, .032), (.115, .082, .062)); c = mistura(nt, conta(nt, 'MULTIPLY', ruido_em(nt, pos, .045, 8, .52, .62), .6), c, (.085, .095, .045)); b.inputs['Roughness'].default_value = .95; nt.links.new(c, b.inputs['Base Color']); nt.links.new(relevo_(nt, ruido_em(nt, pos, .06, 9, .2, .8), 5.), b.inputs['Normal'])
        e = no(nt, 'ShaderNodeEmission'); e.inputs['Color'].default_value = (.50, .60, .72, 1); e.inputs['Strength'].default_value = .62; x = no(nt, 'ShaderNodeMixShader'); z = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(pos, z.inputs[0]); nt.links.new(faixa_de_valor(nt, z.outputs['Z'], 0, alto, .80, .52), x.inputs[0]); nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], next(n_ for n_ in nt.nodes if n_.type == 'OUTPUT_MATERIAL').inputs['Surface'])
        o = malha_('vulcao', V, [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(KK) for i in range(n)], M); o.visible_shadow = False
def faixa_de_valor(nt, v, a, b, c, d): m = no(nt, 'ShaderNodeMapRange'); [setattr(m.inputs[k], 'default_value', x) for k, x in (('From Min', a), ('From Max', b), ('To Min', c), ('To Max', d))]; nt.links.new(v, m.inputs['Value']); return m.outputs['Result']
# ---------- chão
def micro(x, y):
    """relevo que só um bicho de 6 cm percebe: torrões de milímetros, marca de onda em manchas"""
    man = s01(.5 + 1.6 * nz(x, y, .55, 41)); return .020 * nz(x, y, 2.3, 21) + .009 * nz(x, y, 6.5, 23) + .0045 * nz(x, y, 17, 29) + .007 * man * math.sin(6.2832 * (y + .10 * nz(x, y, 1.1, 33) + .02 * x) / .34)
_terreno, _areia = terreno, areia; COVAS = []
def areia2():
    """areia vulcânica sal e pimenta: cada grão (0,55 mm) tem a cor do seu mineral; molha perto da água"""
    M, nt, b = material('chao'); g = no(nt, 'ShaderNodeNewGeometry'); pos = g.outputs['Position']; s = no(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(pos, s.inputs[0]); cd = no(nt, 'ShaderNodeCameraData')
    def graos(mm, paradas):
        v = no(nt, 'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 1 / (mm * .001 * K); nt.links.new(pos, v.inputs['Vector']); q = no(nt, 'ShaderNodeSeparateColor'); nt.links.new(v.outputs['Color'], q.inputs[0]); return rampa(nt, q.outputs[0], paradas), v.outputs['Distance'], q.outputs[1]
    BAS, MED, OLI, CON = (.052, .049, .050), (.125, .105, .088), (.24, .20, .125), (.62, .56, .48)
    c1, d1, _ = graos(.55, [(0, BAS), (.50, MED), (.76, OLI), (.91, CON)]); c2, d2, s2 = graos(1.5, [(0, BAS), (.42, (.15, .085, .060)), (.62, OLI), (.80, CON)])
    gr_ = conta(nt, 'MULTIPLY', conta(nt, 'GREATER_THAN', s2, .90), conta(nt, 'LESS_THAN', d2, .42)); c = mistura(nt, gr_, c1, c2)
    faixa = ruido_em(nt, pos, 1.3, 7, .36, .64, (.35, 2.6, 1)); c = mistura(nt, 1, c, mistura(nt, faixa, (.66, .65, .66), (1.30, 1.25, 1.16)), 'MULTIPLY'); c = mistura(nt, 1, c, mistura(nt, ruido_em(nt, pos, 7, 8, .3, .7), (.84,) * 3, (1.14,) * 3), 'MULTIPLY')
    um = suave_(nt, conta(nt, 'ADD', s.outputs['Z'], conta(nt, 'MULTIPLY', conta(nt, 'SUBTRACT', ruido_em(nt, pos, 1.2, 6, 0, 1), .5), .045)), .135, .070); c = mistura(nt, um, c, mistura(nt, 1, c, (.50, .47, .46), 'MULTIPLY')); nt.links.new(c, b.inputs['Base Color']); nt.links.new(mistura(nt, um, (.95,) * 3, (.42,) * 3), b.inputs['Roughness'])
    nt.links.new(suave_(nt, um, .55, .95), b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .10; b.inputs['Coat IOR'].default_value = 1.33
    longe = suave_(nt, cd.outputs['View Distance'], 7, 2.5); n1 = relevo_(nt, ruido_em(nt, pos, 20, 8, .15, .85), .012); nt.links.new(n1, b.inputs['Coat Normal']); n2 = relevo_(nt, ruido_em(nt, pos, 75, 5, .15, .85), .0045, n1); inv = conta(nt, 'SUBTRACT', 1, d1); n3 = relevo_(nt, conta(nt, 'ADD', inv, conta(nt, 'MULTIPLY', gr_, 1.6)), .0016, n2, conta(nt, 'MULTIPLY', longe, conta(nt, 'SUBTRACT', 1, conta(nt, 'MULTIPLY', um, .55)))); nt.links.new(n3, b.inputs['Normal']); return M
if 'areia' in PV:
    def areia(*a, **k): return areia2()
    def terreno(alt, mt, T=26, N=420, exp=2.1, centro=(0, 0)):
        if centro != (0, 0): return _terreno(alt, mt, T, N, exp, centro)
        f0 = GEO['f']; GEO['f'] = lambda x, y: f0(x, y) + micro(x, y); passo = .0075; l = list(np.arange(0, 1.7, passo)); d = passo
        while l[-1] < T / 2: d *= 1.045; l.append(l[-1] + d)
        l = np.array([-v for v in l[:0:-1]] + l); n = len(l); Z = np.array([[alt(x, y) for x in l] for y in l]); g = random.Random(5)
        for _ in range(420):   # covinhas de pata e de pingo, fora do alcance do bicho
            x, y, r = g.uniform(-2.2, 2.2), g.uniform(-1.9, 1.3), g.uniform(.014, .030); i0, i1 = np.searchsorted(l, (x - 3 * r, x + 3 * r)); j0, j1 = np.searchsorted(l, (y - 3 * r, y + 3 * r)); q = np.hypot(l[None, i0:i1] - x, l[j0:j1, None] - y) / r; Z[j0:j1, i0:i1] += -.42 * r * np.exp(-q ** 4) + .14 * r * np.exp(-((q - 1.25) / .35) ** 2)
        V = np.stack([np.repeat(l[None], n, 0), np.repeat(l[:, None], n, 1), Z], -1).reshape(-1, 3); i = np.arange(n * n).reshape(n, n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); m = bpy.data.meshes.new('chao'); m.from_pydata(V.tolist(), [], F.tolist()); m.polygons.foreach_set('use_smooth', [True] * len(F)); m.materials.append(mt); o = bpy.data.objects.new('chao', m); sc.collection.objects.link(o); print('CHAO', len(V), 'vertices', flush=True); return o
# ---------- tralha de praia, tudo numa malha por tipo
def bolota(n, k, sem, amassa, rug):
    V = [(0, 0, 1)] + [(math.sin(math.pi * i / k) * math.cos(6.2832 * j / n), math.sin(math.pi * i / k) * math.sin(6.2832 * j / n), math.cos(math.pi * i / k)) for i in range(1, k) for j in range(n)] + [(0, 0, -1)]; u = lambda i, j: 1 + (i - 1) * n + j % n
    F = [(0, u(1, j), u(1, j + 1)) for j in range(n)] + [(u(i, j), u(i + 1, j), u(i + 1, j + 1), u(i, j + 1)) for i in range(1, k - 1) for j in range(n)] + [(len(V) - 1, u(k - 1, j + 1), u(k - 1, j)) for j in range(n)]
    return np.array([[c * a * (1 + rug * nz3(v, 1.3, sem) + .45 * rug * nz3(v, 3.1, sem + 4)) for c, a in zip(v, amassa)] for v in V]), F
def caco(sem, n=12, k=6):
    """pedaço de concha: casca curva, com costela e borda quebrada, dos dois lados"""
    V, F = [], []; g = random.Random(sem); ang = g.uniform(.5, .95)
    for lado_ in (0, 1):
        for i in range(k + 1):
            for j in range(n + 1):
                v, w = i / k, (j / n - .5) * 2; r = (.25 + .75 * v) * (1 + .22 * nz(w * 2.2, sem, 1, 5) * v); a = w * ang; h = .42 * math.cos(w * 1.35) * math.sin(math.pi * min(1, .25 + .62 * v)) + .020 * math.cos(w * ang * 26) * v - .055 * lado_; V.append((r * math.sin(a), r * math.cos(a) - .55, h))
    N_ = (k + 1) * (n + 1); q = lambda l, i, j: l * N_ + i * (n + 1) + j
    for i in range(k):
        for j in range(n): F += [(q(0, i, j), q(0, i, j + 1), q(0, i + 1, j + 1), q(0, i + 1, j)), (q(1, i, j), q(1, i + 1, j), q(1, i + 1, j + 1), q(1, i, j + 1))]
    F += [(q(0, k, j), q(0, k, j + 1), q(1, k, j + 1), q(1, k, j)) for j in range(n)] + [(q(0, i, 0), q(0, i + 1, 0), q(1, i + 1, 0), q(1, i, 0)) for i in range(k)] + [(q(0, i + 1, n), q(0, i, n), q(1, i, n), q(1, i + 1, n)) for i in range(k)]; return np.array(V), F
def planta(nome, moldes, itens, mt):
    VV, FF, TT = [], [], []; base = 0
    for i, (V, F) in enumerate(moldes):
        L = [t for t in itens if t[0] == i]
        if not L: continue
        R = np.array([[list(r) for r in Euler(t[2]).to_matrix()] for t in L]); S_ = np.array([t[3] for t in L]); T = np.array([t[1] for t in L]); VV.append((np.einsum('nij,nkj->nki', R, V[None] * S_[:, None, :]) + T[:, None, :]).reshape(-1, 3)); k = len(V); TT.append(np.repeat([t[4] for t in L], k)); FF += [tuple(v + base + a * k for v in f) for a in range(len(L)) for f in F]; base += len(L) * k
    o = malha_(nome, np.concatenate(VV).tolist(), FF, mt); at = o.data.attributes.new('tom', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.concatenate(TT).astype(np.float32)); print('TRALHA', nome, len(itens), 'itens', len(FF), 'faces', flush=True); return o
def tralha():
    g = random.Random(11); nev = lambda M: (M.node_tree.__setitem__('nevoa', 1), M)[1]; fila = [z.onde(q)[:2] for z in Bicho.todos for q in range(1, D + 1, 12)]; raio = [.50 * z.esc for z in Bicho.todos for q in range(1, D + 1, 12)]; ce = []
    for c in CENAS:
        if 'az' in c: ce += [tuple(_monta_tomada(c, q, c['az'], c['dist'])[0]) for q in np.linspace(c['a'], c['b'], 5)]
    def pode(x, y, h): return not (h > .010 and any(math.hypot(x - a, y - b) < r + h for (a, b), r in zip(fila, raio))) and not any(math.hypot(x - a, y - b) < .30 + 2 * h for a, b, _ in ce)
    mare = lambda x: .74 + .20 * nz(x, 0, .8, 31) + .05 * nz(x, 0, 3.1, 37); tom = lambda M, par, modo='LINEAR': (lambda nt: rampa(nt, no(nt, 'ShaderNodeAttribute', attribute_name='tom').outputs['Fac'], par, modo))(M.node_tree)
    def sorteia(n, t0, t1, pot, zona, moldes, achata, enterra):
        L = []
        while len(L) < n:
            n -= 0; x = g.uniform(-4.2, 4.2); y = g.uniform(-2.4, 2.0) if zona == 'solta' else mare(x) + g.gauss(0, .10 if zona == 'linha' else .30); t = t0 + (t1 - t0) * g.random() ** pot
            if zona == 'linha' and nz(x, 0, 1.7, 51) < -.05 and g.random() < .8: continue
            if not pode(x, y, t * 2): sorteia.falhas = getattr(sorteia, 'falhas', 0) + 1; continue
            e = (t * g.uniform(.75, 1.2), t * g.uniform(.75, 1.2), t * achata * g.uniform(.8, 1.2)); L.append((g.randrange(moldes), (x, y, alt(x, y) + e[2] * (1 - 2 * g.uniform(*enterra))), (g.gauss(0, .22), g.gauss(0, .22), g.uniform(0, 6.28)), e, g.random()))
        return L
    PE = [bolota(12, 8, s, (1, .82, .70), .55) for s in range(6)]; M, nt, b = material('seixo'); nev(M); tx = no(nt, 'ShaderNodeNewGeometry').outputs['Position']; c = tom(M, [(0, (.038, .036, .038)), (.45, (.078, .070, .066)), (.70, (.150, .075, .050)), (.86, (.19, .165, .13)), (1, (.48, .43, .37))]); nt.links.new(mistura(nt, 1, c, mistura(nt, ruido_em(nt, tx, 30, 8, .3, .7), (.60,) * 3, (1.35,) * 3), 'MULTIPLY'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .78; nt.links.new(relevo_(nt, ruido_em(nt, tx, 90, 7, .2, .8), .004), b.inputs['Normal'])
    planta('seixos', PE, sorteia(150, .030, .115, 2.6, 'solta', 6, .72, (.15, .45)) + sorteia(1500, .007, .020, 1.6, 'solta', 6, .8, (.05, .4)) + sorteia(900, .007, .026, 1.8, 'larga', 6, .8, (.05, .4)), M)
    CC = [caco(s) for s in range(9)]; M, nt, b = material('caco'); nev(M); tx = no(nt, 'ShaderNodeNewGeometry').outputs['Position']; c = tom(M, [(0, (.66, .59, .50)), (.35, (.72, .66, .58)), (.58, (.50, .33, .25)), (.78, (.30, .20, .15)), (1, (.60, .52, .50))]); nt.links.new(mistura(nt, 1, c, mistura(nt, ruido_em(nt, tx, 40, 6, .3, .7), (.72, .70, .66), (1.08,) * 3), 'MULTIPLY'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .38; b.inputs['Subsurface Weight'].default_value = .08; b.inputs['Subsurface Scale'].default_value = .01; nt.links.new(relevo_(nt, ruido_em(nt, tx, 120, 5, .2, .8), .0015), b.inputs['Normal'])
    planta('cacos', CC, sorteia(230, .018, .085, 2.2, 'linha', 9, .9, (.10, .45)) + sorteia(90, .014, .055, 2., 'solta', 9, .9, (.15, .5)), M)
    TO = [bolota(9, 6, s + 20, (1, .9, .8), .40) for s in range(5)]; planta('torroes', TO, sorteia(700, .008, .030, 2., 'solta', 5, .8, (.10, .45)), bpy.data.materials['chao'])
    M, nt, b = material('alga'); nev(M); tx = no(nt, 'ShaderNodeNewGeometry').outputs['Position']; nt.links.new(mistura(nt, ruido_em(nt, tx, 9, 6, .35, .65), (.030, .019, .009), (.085, .060, .018)), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42; nt.links.new(relevo_(nt, ruido_em(nt, tx, 60, 6, .2, .8), .004), b.inputs['Normal']); V, F = [], []
    for _ in range(46):
        x = g.uniform(-3.8, 3.8); y = mare(x) + g.gauss(0, .07); a = g.uniform(-.5, .5) + (math.pi if g.random() < .5 else 0); w0 = g.uniform(.010, .030); n = g.randint(26, 64); k0 = len(V); f = g.uniform(0, 6)
        for i in range(n + 1):
            u = i / n; w = w0 * (math.sin(math.pi * min(1, .15 + u * .85)) ** .5) * (1 + .3 * math.sin(i * 1.1 + f)); a += g.gauss(0, .16); x += .020 * math.cos(a); y += .020 * math.sin(a); h = .004 + .010 * abs(math.sin(i * .45 + f)) + .012 * abs(nz(i * .2, f, 1, 3))
            for s_ in (-1, 0, 1): X, Y = x - s_ * w * math.sin(a), y + s_ * w * math.cos(a); V.append((X, Y, alt(X, Y) + h * (1 if s_ == 0 else .55 + .45 * math.sin(i * .9 + s_ + f))))
        F += [(k0 + i * 3 + s_, k0 + i * 3 + s_ + 1, k0 + i * 3 + s_ + 4, k0 + i * 3 + s_ + 3) for i in range(n) for s_ in (0, 1)]
    o = malha_('algas', V, F, M); o.modifiers.new('grossura', 'SOLIDIFY').thickness = .004; print('ALGAS', len(F), flush=True)
# ---------- pele
def casca2():
    for z in Bicho.todos:
        if z.tipo != 'caranguejo': continue
        for nt, b in repouso(z):
            v = eixos(nt)[0]; c = cor_de(nt, b); nt.links.new(mistura(nt, 1, c, mistura(nt, ruido_em(nt, v, 26, 7, .3, .7), (.74, .72, .70), (1.16, 1.14, 1.10)), 'MULTIPLY'), b.inputs['Base Color']); nt.links.new(mistura(nt, ruido_em(nt, v, 14, 6, .35, .65), (.30,) * 3, (.56,) * 3), b.inputs['Roughness']); b.inputs['Coat Weight'].default_value = .30; b.inputs['Coat Roughness'].default_value = .16
            vo = no(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 105; nt.links.new(v, vo.inputs['Vector']); nt.links.new(relevo_(nt, conta(nt, 'SUBTRACT', 1, vo.outputs['Distance']), .0011, relevo_(nt, ruido_em(nt, v, 46, 8, .2, .8), .0030), .8), b.inputs['Normal'])
# ---------- ganchos
_plano, _arma = globals()['p_' + PLANO], arma_camera
def _com_tomada():
    _plano(); t = E_('TOMADA', '')
    if t: CENAS.clear(); z = Bicho.todos[0]; mu = float(E_('MUNDO', '292')); cena(1, D, z, *dict(perto=('inteiro',), medio=('aberto',), rosto=('olhos',))[t], mundo=mu, altura=dict(perto=.42, medio=.30, rosto=.62)[t], lente=dict(perto=75, medio=45, rosto=100)[t], deriva=8, aproxima=.10, desloc=.10 if t != 'rosto' else .02)
globals()['p_' + PLANO] = _com_tomada
def arma_camera():
    _arma()
    if 'luz' in PV: sol_do_ceu()
    if 'lente' in PV:
        for c in CENAS: c['fst'] = ABRE[c['enq']] * float(E_('ABRE', '1'))
    if 'fundo' in PV and 'agua' in bpy.data.materials: malha_('mar_longe', [(-4000, 58, .030), (4000, 58, .030), (4000, 6000, .030), (-4000, 6000, .030)], [(0, 1, 2, 3)], bpy.data.materials['agua']).visible_shadow = False
    if 'casca' in PV: casca2()
    if 'tralha' in PV: tralha()
_medido = [False]
def antes_de_gravar(q):
    """exposição por alvo: mede um rascunho e acerta a mediana; e o foco vai para o rosto"""
    if not _medido[0]:
        r = sc.render; W, H = (int(v) for v in E_('RES', '960x540').split('x')); c = sc.cycles; am = c.samples; c.denoising_prefilter = 'ACCURATE'; c.denoising_quality = 'HIGH'; c.adaptive_min_samples = min(16, am); c.sample_clamp_indirect = 3; c.use_animated_seed = True
        def mede(arq):
            im = bpy.data.images.load(arq); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return (a.reshape(-1, 4)[:, :3] @ np.array([.2126, .7152, .0722], np.float32)) * 255
        if 'luz' in PV:
            guarda = r.filepath; r.resolution_x, r.resolution_y = 240, 135; c.samples = 8; alvo = float(E_('MEDIANA', '92'))
            for _ in range(4):
                r.filepath = f'{S}/_tom.jpg'; bpy.ops.render.render(write_still=True); md = float(np.median(mede(r.filepath)))
                if abs(md - alvo) < 4: break
                sc.view_settings.exposure += max(-2, min(2, (alvo - md) / 34))
            print('EXPOSICAO', round(sc.view_settings.exposure, 2), 'mediana', round(md), flush=True); os.remove(r.filepath); r.filepath = guarda; c.samples = am
        r.resolution_x, r.resolution_y = W, H; _medido[0] = True
    if 'lente' in PV and Bicho.todos:
        c = ([x for x in sorted(CENAS, key=lambda c: c['a']) if x['a'] <= q] or CENAS[:1])
        if c and not isinstance(c[-1]['L'][0], tuple): f = _corpo(c[-1]['L'][0])[0]; eixo = cam.matrix_world.to_3x3() @ Vector((0, 0, -1)); cam.data.dof.focus_distance = (f - cam.location).dot(eixo) - .07 * c[-1]['L'][0].esc
