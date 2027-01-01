def _tempos_praia(*fracs):
    return tuple(1 + round((D - 1) * t) for t in fracs)


def _entrega_praia(x, y, a, b):
    h = topo(x, y)
    o = concha(x, y, .115, 35, z=h, comida=True)
    origem = o.location.copy()
    def _desliza_praia(q):
        k = 1 - vai(q, a, b)
        dx, dy = .065 * k, .035 * k
        o.location = origem + Vector((dx, dy, topo(x + dx, y + dy) - h))
    cada(_desliza_praia)


def _salto_praia(x, a, b):
    h = alt(x, .88)
    rota = [(1, x, -1.32, 90, 0), (a, x, .88, 90, 0)]
    for q in range(a + 1, D + 1):
        t = (q - a) / (D - a)
        y = mix(.88, 3.35, t)
        z = h + .51 * vai(q, a, b) - .18 * vai(q, b, D)
        rota.append((q, x, y, 90, max(0, z - alt(x, y))))
    return rota


def _asa_praia(q):
    k = vai(q, D * .43, D * .65)
    t = max(0, q - D * .62) / FPS
    batida = .24 * k + vai(q, D * .62, D * .77) * .49 * math.sin(2 * math.pi * 4.8 * t)
    return (k, batida)

# --- redirigido na reuniao 7 (marco0)




def p_02h():
    lugar('fundo', pedras=19,
          livre=lambda x, y: abs(x) > 3.8 or y > 2.45)
    for i, (x, y, h) in enumerate(((-3.25, 1.1, 2.25),
                                   (-1.53, 1.85, 1.65),
                                   (.68, 2.12, 2.4),
                                   (2.85, 1.65, 2.1),
                                   (3.48, -.48, 1.42))):
        alga(x, y, h, 6, 18 + i)

    t = polvo(
        esc=.94, anel=True, perna=False, nada=.25,
        rota=[(1, -.78, -.125, 320),
              (65, -.43, -.265, 338),
              (122, -.19, -.37, 302),
              (174, -.19, -.37, 264),
              (228, -.055, -.325, 326),
              (279, .075, -.29, 350),
              (305, .075, -.29, 12),
              (335, .075, -.29, 12),
              (364, .075, -.29, 306),
              (395, .075, -.29, 219),
              (454, -.245, -.425, 203),
              (514, -.57, -.565, 203),
              (574, -.895, -.705, 203),
              (D, -1.18, -.83, 203)])
    v = polvo(
        esc=.83, perna=False, nada=.43,
        rota=[(1, 3.095, .265, 182),
              (71, 2.69, .25, 182),
              (141, 2.285, .235, 182),
              (211, 1.88, .22, 182),
              (274, 1.515, .205, 182),
              (322, 1.24, .195, 182),
              (352, 1.24, .195, 174),
              (383, 1.075, .235, 166),
              (444, .73, .32, 166),
              (505, .385, .405, 166),
              (566, .04, .49, 166),
              (D, -.305, .575, 166)])
    distante = polvo(
        esc=.59, perna=False,
        rota=[(1, 2.32, 1.58, 242),
              (78, 2.12, 1.39, 220),
              (150, 1.91, 1.38, 180),
              (222, 1.78, 1.49, 142),
              (294, 1.58, 1.57, 160),
              (366, 1.35, 1.55, 185),
              (438, 1.18, 1.61, 162),
              (510, 1.04, 1.69, 150),
              (582, .84, 1.73, 168),
              (D, .69, 1.68, 195)])

    def _sonda_marco0(q):
        x = -.29 + .22 * vai(q, 48, 112) - .14 * vai(q, 140, 194)
        y = -.79 - .105 * math.sin(q * .033)
        return Vector((x, y, alt(x, y) + .025))

    def _recolhe_marco0(q):
        k = vai(q, 281, 307)
        x = mix(.52, .17, k)
        y = mix(-.49, -.335, k)
        return Vector((x, y, alt(x, y) + .04 + .21 * k))

    braco(t, 1, _sonda_marco0, 5, 166, .32)
    braco(t, 7, _recolhe_marco0, 182, 306, .26)
    braco(v, 1, (.84, .025, alt(.84, .025) + .16), 255, 325, .33)
    braco(distante, 6, (1.67, 1.19, alt(1.67, 1.19) + .025),
          148, 222, .34)

    t.olhe = [(1, (-.53, -.77, .05)),
              (64, (-.17, -.86, .035)),
              (127, (-.3, -.79, .02)),
              (186, (.3, -.67, .055)),
              (243, (.52, -.49, .06)),
              (284, v),
              (337, (-.56, -.78, .36)),
              (388, (-1.65, -1.05, .44)),
              (451, (-1.96, -.8, .31)),
              (521, (-2.16, -1.28, .55)),
              (586, (-2.77, -1.48, .49))]
    v.olhe = [(1, (1.68, .28, .26)),
              (75, (1.22, .14, .18)),
              (145, (.94, .22, .35)),
              (214, (.51, .025, .33)),
              (264, t),
              (333, (.17, .49, .22)),
              (395, (-.65, .71, .36)),
              (461, (-1.04, .58, .32)),
              (534, (-1.65, .86, .29)),
              (602, (-2.13, .91, .41))]
    distante.olhe = [(1, (1.6, 1.1, .1)),
                     (76, (1.65, 1.24, .05)),
                     (149, (1.67, 1.19, .025)),
                     (227, (1.32, 1.6, .1)),
                     (303, (.9, 1.46, .06)),
                     (380, (.83, 1.8, .08)),
                     (458, (.52, 1.59, .05)),
                     (536, (.35, 1.83, .09)),
                     (604, (.16, 1.61, .12))]
    t.susto = [284]
    v.susto = [310]
    t.sacode = [354]
    v.sacode = [368]
    cada(lambda q: setattr(t, 'vida',
                           1.05 - .99 * vai(q, 283, 305)
                           * (1 - vai(q, 335, 356))))

    luz((.76, .88, 1), -1.7, -2.1, 2.3, 125, 2.8, (-.4, 0, .46))

    cena(1, 155, t, 'aberto',
         mundo=252, altura=.38, lente=62, deriva=12,
         aproxima=.17, desloc=.13, f=5.6)
    # O braço do visitante entra no espaço que Tuma examinava.
    cena(156, 305, [t, v], 'inteiro',
         mundo=275, altura=.82, lente=82, deriva=-5,
         aproxima=.13, desloc=.02, f=5)
    # Meio segundo de imobilidade antes de escolher a saída.
    cena(306, 463, t, 'busto',
         mundo=319, altura=.9, lente=94, deriva=-18,
         aproxima=.08, desloc=.08, f=4.5)
    cena(464, D, [t, v], 'inteiro',
         mundo=245, altura=1.85, lente=68, deriva=12,
         aproxima=-.16, desloc=.03, f=6.3)








def p_04f():
    lugar('praia', furos=[(.99, .52, .49, .33)],
          pedras=22, livre=lambda x, y: abs(x) > 2.55 or y > 1.9)
    vulcao()

    conchas = []
    for x, y, r, g in ((.34, -.54, .145, 15),
                       (.71, -.64, .155, 65),
                       (1.09, -.53, .14, 128),
                       (1.36, -.23, .135, 195),
                       (.61, -.22, .12, 310)):
        conchas.append(concha(x, y, r, g, orvalho=True))

    receptora = conchas[0]
    gotas = list(receptora.children)
    if gotas:
        gota = max(gotas, key=lambda o: o.location.z)
        origem = gota.location.copy()
        escala = gota.scale.copy()

        def _orvalho_marco0(q):
            junta = vai(q, 113, 173)
            cai = vai(q, 173, 193)
            repousa = vai(q, 193, 217)
            x = mix(origem.x, .02, cai)
            y = mix(origem.y, -.015, cai)
            z = mix(origem.z + .012 * junta, .012, cai * cai)
            gota.location = (x, y, z)
            k = 1 + 1.85 * junta
            gota.scale = (escala.x * k * (1 + .36 * repousa),
                          escala.y * k * (1 + .36 * repousa),
                          escala.z * k * (1 + .48 * math.sin(math.pi * cai))
                          * (1 - .6 * repousa))

        cada(_orvalho_marco0)

    z = caranguejo(
        esc=.79, clara=True, asa=_asa_praia,
        rota=[(1, 1.43, -1.135, 90, 0),
              (52, 1.13, -1.135, 90, 0),
              (108, .80, -1.135, 90, 0),
              (156, .515, -1.135, 90, 0),
              (193, .30, -1.135, 90, 0),
              (230, .30, -1.135, 65, 0),
              (267, .30, -1.135, 90, 0),
              (303, .105, -1.135, 90, 0),
              (343, .105, -1.135, 126, 0),
              (384, .105, -1.135, 83, 0),
              (431, .105, -1.135, 111, 0),
              (478, .105, -1.135, 90, 0),
              (514, -.05, -1.135, 90, 0),
              (534, -.065, -1.125, 92, .035),
              (565, -.105, -1.085, 98, .17),
              (602, -.16, -1.025, 108, .31),
              (638, -.215, -.955, 121, .355),
              (D, -.295, -.87, 132, .40)],
        faz=[('larga', 126, 1.12, 1),
             ('vira', 273, .91, 1)])

    cavador = caranguejo(
        esc=.51, clara=True,
        rota=[(1, 1.84, .84, 270),
              (59, 1.69, .84, 270),
              (113, 1.69, .84, 237),
              (175, 1.69, .84, 270),
              (238, 1.83, .84, 270),
              (291, 1.83, .84, 232),
              (347, 1.83, .84, 257),
              (401, 1.83, .84, 225),
              (449, 1.83, .84, 270),
              (492, 1.98, .84, 270),
              (545, 1.98, .84, 224),
              (611, 1.98, .84, 209),
              (D, 1.98, .84, 229)],
        faz=[('larga', 7, .88, 1),
             ('larga', 111, .93, 1),
             ('larga', 222, .94, 1)])
    outro = caranguejo(
        esc=.47, clara=True,
        rota=[(1, -.195, .355, 270),
              (57, -.025, .355, 270),
              (114, -.025, .355, 307),
              (174, -.025, .355, 270),
              (228, -.175, .355, 270),
              (279, -.175, .355, 301),
              (333, -.175, .355, 276),
              (384, -.175, .355, 293),
              (422, -.175, .355, 270),
              (465, -.325, .355, 270),
              (516, -.325, .355, 290),
              (567, -.325, .355, 264),
              (626, -.325, .355, 285),
              (D, -.325, .355, 265)],
        faz=[('larga', 32, .94, 1),
             ('larga', 143, .86, 1),
             ('larga', 244, 1.02, 1)])

    z.olhe = [(1, (1.36, -.23, .055)),
              (45, (1.09, -.53, .045)),
              (89, (.71, -.64, .05)),
              (132, (.61, -.22, .04)),
              (163, (.34, -.54, .09)),
              (194, (.34, -.54, .015)),
              (227, (.34, -.54, .045)),
              (268, (-.16, -1.25, .26)),
              (306, (-.33, -1.14, .43)),
              (346, (-.22, -1.29, .38)),
              (386, (.39, -1.24, .42)),
              (427, outro),
              (473, (-.59, -.57, .29)),
              (509, (-.37, -.31, .64)),
              (553, (-.63, -.24, .85)),
              (607, (-.88, -.11, 1.03)),
              (659, (-1.24, .17, 1.15))]
    cavador.olhe = [(1, (1.32, .57, .015)),
                    (65, (1.38, .37, .025)),
                    (129, (1.22, .47, .015)),
                    (193, (.34, -.54, .025)),
                    (251, (1.29, .39, .01)),
                    (312, z),
                    (370, (1.25, .38, .015)),
                    (437, z),
                    (495, outro),
                    (541, z),
                    (605, z),
                    (658, (-.295, -.87, .73))]
    outro.olhe = [(1, (.52, .46, .025)),
                  (61, (.46, .35, .015)),
                  (121, (.61, -.22, .025)),
                  (181, (.34, -.54, .055)),
                  (212, z),
                  (263, (.47, .37, .01)),
                  (318, z),
                  (373, (.105, -1.135, .41)),
                  (417, z),
                  (476, cavador),
                  (526, z),
                  (585, (-.16, -1.025, .58)),
                  (643, z)]

    z.susto = [207, 289]
    z.sacode = [67, 146, 277, 369, 448]
    cavador.susto = [215, 461, 555]
    cavador.sacode = [98, 285, 513]
    outro.susto = [209, 322, 439, 543]
    outro.sacode = [112, 260, 485]
    estado(outro, 'medo', 431, 518, .57)
    estado(cavador, 'medo', 455, 530, .42)

    tomba(z, [(1, 0), (43, -5), (87, 4), (131, -4),
              (170, 8), (196, 11), (222, 2), (264, 0),
              (295, -7), (328, 5), (369, -5), (404, 4),
              (442, 0), (474, -4), (504, 8), (526, 0),
              (560, -6), (603, 3), (646, -3), (D, 0)])
    tomba(outro, [(1, 0), (67, 6), (119, 1),
                  (176, 7), (222, 0), (274, 5),
                  (322, -4), (368, 1), (425, 0),
                  (445, -11), (488, -4), (532, 0),
                  (577, -6), (631, 1), (D, 0)])

    facho('chatgpt', z, 234, 449, forte=.9, raio=.49)
    luz((1, .93, .81), -1.65, -1.35, 2.55, 105, 2.3, (.18, -.82, .28))

    # A fila de conchas e a cisterna cabem no mesmo eixo.
    cena(1, 161, (.74, -.33, .095, .98), 'aberto',
         mundo=232, altura=1.95, lente=58, deriva=-15,
         aproxima=.16, desloc=.02, f=6.3)
    # A gota atravessa a borda, a pinça interrompe a busca.
    cena(162, 315, (.315, -.64, .075, .64), 'busto',
         mundo=346, altura=.24, lente=99, deriva=9,
         aproxima=.11, desloc=.02, f=5.6)
    # Por cima da casca, os cavadores veem as asas se soltarem.
    cena(316, 492, z, 'inteiro',
         lado=157, altura=1.32, lente=73, deriva=-24,
         aproxima=.13, desloc=.08, f=5.6)
    # O mesmo movimento contém a compressão das patas e os quarenta centímetros de voo.
    cena(493, D, z, 'aberto',
         lado=-76, altura=.14, lente=68, deriva=17,
         aproxima=.21, desloc=.11, f=5.6)

# --- redirigido na 3 (marco0)
# --- ajudantes da terceira passada (marco0)
class _Mira_v3marco0(tuple):
    """alvo de câmera preso num ponto do corpo (coordenada do bicho em repouso): a tomada segue a pinça, e não o centro do bicho"""
    def __new__(cls, z, osso, ponto, tam):
        m = super().__new__(cls, (0., 0., 0., tam))
        m.z, m.osso, m.ponto = z, osso, ponto
        return m

    def __getitem__(s, i):
        if i == 3:
            return tuple.__getitem__(s, 3)
        p = _ponto_v3marco0(s.z, s.osso, s.ponto)
        return p.z - alt(p.x, p.y) if i == 2 else (p.x, p.y)[i]


def _ponto_v3marco0(z, osso, ponto):
    b = z.arm.data.bones[osso]
    return (z.arm.matrix_world @ z.arm.pose.bones[osso].matrix
            @ b.matrix_local.inverted() @ Vector(ponto))


def _alcanca_v3marco0(z, alvo, peso, lado='E'):
    """leva a ponta da pinça até alvo(q) dobrando as três juntas; se for longe, o braço estica no limite e para ali"""
    nomes = [f'pinca_{lado}_{n}' for n in ('braco', 'antebraco', 'mao')]
    mao = .175 if lado == 'E' else .120

    def estica_v3marco0(q):
        k = s01(peso(q))
        if k < .003:
            return
        PB, bo = z.arm.pose.bones, z.arm.data.bones
        W = z.arm.matrix_world.copy()
        Wi = W.inverted()
        M0 = [W @ PB[n].matrix for n in nomes]
        P = [M.translation.copy() for M in M0]
        P.append(M0[2] @ Vector((0, mao, 0)))
        L = [(P[i + 1] - P[i]).length for i in range(3)]
        t = P[3].lerp(Vector(alvo(q)), k)
        d = t - P[0]
        maximo = sum(L) * .975
        if d.length > maximo:
            t = P[0] + d * (maximo / d.length)
        N = [p.copy() for p in P]
        for _ in range(16):
            N[3] = t.copy()
            for i in (2, 1, 0):
                N[i] = N[i + 1] + (N[i] - N[i + 1]).normalized() * L[i]
            N[0] = P[0].copy()
            for i in (0, 1, 2):
                N[i + 1] = N[i] + (N[i + 1] - N[i]).normalized() * L[i]
        Mp = PB[nomes[0]].parent.matrix.copy()
        for i, n in enumerate(nomes):
            R = (P[i + 1] - P[i]).rotation_difference(N[i + 1] - N[i]).to_matrix().to_4x4()
            M = Wi @ Matrix.Translation(N[i]) @ R @ Matrix.Translation(-P[i]) @ M0[i]
            r = bo[n]
            PB[n].matrix_basis = (Mp @ r.parent.matrix_local.inverted()
                                  @ r.matrix_local).inverted() @ M
            Mp = M
        bpy.context.view_layer.update()

    PRESOS.append(estica_v3marco0)


def _dedo_v3marco0(z, graus, lado='E'):
    """abre (+) e fecha a pinça, em qualquer posição do braço"""
    nome = f'pinca_{lado}_dedo'

    def abre_v3marco0(q):
        g = graus(q)
        if abs(g) < .05:
            return
        eixo = z.arm.data.bones[nome].matrix_local.to_3x3().transposed() @ Vector((1, 0, 0))
        b = z.arm.pose.bones[nome]
        b.matrix_basis = b.matrix_basis @ Matrix.Rotation(gr(g), 4, eixo)
        bpy.context.view_layer.update()

    PRESOS.append(abre_v3marco0)


def _assento_v3marco0(x, y, r=.07, busca=.08):
    """lugar mais plano no alto da pedra, para a concha não ficar equilibrada na ponta"""
    melhor = None
    for i in range(-2, 3):
        for j in range(-2, 3):
            X, Y = x + busca * i / 2, y + busca * j / 2
            H = [topo(X + r * math.cos(k * math.tau / 6), Y + r * math.sin(k * math.tau / 6))
                 for k in range(6)] + [topo(X, Y)]
            nota = (max(H) - min(H)) + .25 * (abs(i) + abs(j)) * busca / 2
            if melhor is None or nota < melhor[0]:
                melhor = (nota, X, Y, max(H) - .25 * (max(H) - min(H)))
    return melhor[1:]


def _torroes_v3marco0(x, y, golpes, rumo, n=9, cor=None, sem=5):
    """torrões que saltam do chão a cada golpe de escavação, no sentido rumo (graus), e ficam onde caem"""
    g = random.Random(sem)
    mt = liso('torrao_' + str(sem), *(cor or ((.13, .095, .065), (.27, .20, .14))), .9, 30)
    for i in range(n):
        for j, t0 in enumerate(golpes):
            r = g.uniform(.008, .021)
            o = malha_('torrao', *_bola(r, 7, g), mt)
            a = gr(rumo + g.uniform(-34, 34))
            v = g.uniform(.45, 1.0)
            vz = g.uniform(1.0, 1.9)
            x0, y0 = x + g.uniform(-.06, .06), y + g.uniform(-.06, .06)
            dur = 2 * vz / 6.2
            x1, y1 = x0 + math.cos(a) * v * dur, y0 + math.sin(a) * v * dur

            def voa_v3marco0(q, o=o, t0=t0 + g.uniform(0, 4), x0=x0, y0=y0, x1=x1, y1=y1, vz=vz, dur=dur, r=r, j=j):
                t = (q - t0) / FPS
                o.hide_render = t < 0
                u = s01(t / dur)
                h = mix(alt(x0, y0), alt(x1, y1), u)
                tt = min(max(t, 0), dur)
                o.location = (mix(x0, x1, u), mix(y0, y1, u),
                              h + r * .45 + vz * tt - 3.1 * tt * tt)
                o.rotation_euler = (9 * tt + j, 7 * tt, 5 * tt)

            cada(voa_v3marco0)


def _cava_v3marco0(pocas):
    """poças que se abrem de verdade no chão seco. pocas = [(x, y, raio, fundura, q0, q1)]. O chão desce, a borda de lama sobe, e a água do subsolo aparece sozinha no fundo; patas e corpo acompanham"""
    f0 = GEO.get('f') or alt
    agora = {'q': 1.}

    def abertura(a, b):
        return 1. if b <= 1 else vai(agora['q'], a, b)

    def chao_v3marco0(x, y):
        h = f0(x, y)
        for X, Y, r, p, a, b in pocas:
            dx, dy = x - X, (y - Y) * 1.1
            if abs(dx) > 1.8 * r or abs(dy) > 1.8 * r:
                continue
            k = abertura(a, b)
            if k <= 0:
                continue
            d = math.hypot(dx, dy) / r * (1 + .13 * nz(x, y, 1.9, 4))
            h += k * (.026 * math.exp(-((d - 1.24) / .18) ** 2) - p * math.exp(-d ** 5))
        return h

    cada(lambda q: agora.__setitem__('q', q))
    GEO['f'] = chao_v3marco0
    chao = next((o for o in bpy.data.objects if o.name == 'chao'), None)
    if chao is None:
        return
    for X, Y, r, p, a, b in pocas:
        I = [v.index for v in chao.data.vertices
             if math.hypot(v.co.x - X, v.co.y - Y) < 1.62 * r]
        n, K = 84, 30
        V = [(0, 0, 0)] * (n * (K + 1))
        F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n)
             for j in range(K) for i in range(n)]
        o = malha_('poca_cavada', V, F, bpy.data.materials['chao'])
        XY = [(X + 1.58 * r * (j + .02) / K * math.cos(math.tau * i / n),
               Y + 1.58 * r * (j + .02) / K * math.sin(math.tau * i / n))
              for j in range(K + 1) for i in range(n)]
        feito = {'k': -1.}

        def molda_v3marco0(q, X=X, Y=Y, r=r, I=I, o=o, XY=XY, a=a, b=b, feito=feito, n=n, K=K):
            k = abertura(a, b)
            o.hide_render = k <= 0
            if abs(k - feito['k']) < 1e-4:
                return
            feito['k'] = k
            for i in I:
                v = chao.data.vertices[i]
                some = s01(5 - 3.2 * math.hypot(v.co.x - X, v.co.y - Y) / r)   # o chão grosso passa por baixo da malha fina e volta na beira
                v.co.z = chao_v3marco0(v.co.x, v.co.y) - .020 * min(1, 6 * k) * some
            C = []
            for i, (x, y) in enumerate(XY):
                j = i // n
                C.extend((x, y, chao_v3marco0(x, y) + .003 - .015 * s01((j - K + 4) / 4)))
            o.data.vertices.foreach_set('co', C)
            o.data.update()
            chao.data.update()

        cada(molda_v3marco0)


def _margem_v3marco0(x):
    """y onde a areia encontra a água, na linha x"""
    y = 1.3
    while y < 3.4:
        if alt(x, y) < .022:
            return max(1.75, min(2.75, y))
        y += .05
    return 2.3


def p_00a():
    lugar('praia', furos=[(-.46, -.45, .405, .17)],
          livre=lambda x, y: abs(x) > 3.6 or y > 3.2 or y < -3.4)
    vulcao()
    pedra(.64, .03, .44, .4, afunda=.10, achata=.82)
    px, py, ph = _assento_v3marco0(.63, .03)
    comida = concha(px, py, .145, 35, z=ph, comida=True)
    destino = Vector((px, py, ph + .004))
    chao_ = alt(.12, -.28)

    # O doente: arrasta o corpo até a parede do buraco e estica a pinça; nunca chega.
    z = caranguejo(
        esc=.57, clara=True, base='doente', tom=(.61, .54, .46),
        rota=[(1, -.43, -.43, 24), (12, -.43, -.43, 20),
              (66, -.23, -.375, 14), (150, -.23, -.375, 18),
              (196, -.205, -.365, 12), (246, -.205, -.365, 14),
              (284, -.33, -.405, 22), (318, -.31, -.40, 17),
              (352, -.38, -.42, 30), (D, -.38, -.42, 34)])
    estado(z, 'doente', 1, D + 60, .9)
    estado(z, 'caido', 334, D + 60, .8)
    z.vida = .5
    z.frio = .34
    z.susto = [251]
    z.olhe = [(1, (px, py, .30)), (318, (1.9, .6, .2)), (348, (-.05, -.40, .01))]
    tomba(z, [(1, -7), (40, 0), (150, 2), (200, -5), (246, -3), (268, 9), (316, 2), (348, -10), (D, -12)])
    # o corpo levanta a frente para escalar a borda, e cede
    cada(lambda q: setattr(z, 'inclina',
                           -.24 * vai(q, 14, 66) - .07 * vai(q, 156, 198)
                           + .29 * vai(q, 240, 268) - .14 * vai(q, 286, 314) + .16 * vai(q, 326, 352)))

    def _pedido_v3marco0(q):
        perto = Vector((-.12, -.44, chao_ + .07))
        longe = Vector((.10, -.25, chao_ + .25))
        solta = Vector((-.01, -.45, chao_ + .035))
        k = vai(q, 12, 56) - .30 * vai(q, 92, 120) + .30 * vai(q, 128, 152)
        k += -.34 * vai(q, 156, 172) + .34 * vai(q, 178, 204)
        p = perto.lerp(longe, s01(k))
        p = p.lerp(solta, vai(q, 240, 262))
        p = p.lerp(longe - Vector((.05, 0, .05)), .62 * vai(q, 286, 316) * (1 - vai(q, 326, 344)))
        t = 1 - vai(q, 246, 262)
        return p + Vector((0, .006 * math.sin(q * .83), .008 * math.sin(q * 1.07))) * t

    _alcanca_v3marco0(z, _pedido_v3marco0, lambda q: .15 + .85 * vai(q, 6, 34))
    _dedo_v3marco0(z, lambda q: (24 * vai(q, 30, 52)
                                 * (1 - .9 * sum(vai(q, t, t + 7) * (1 - vai(q, t + 9, t + 22))
                                                 for t in (76, 110, 168, 196, 222)))
                                 * (1 - vai(q, 244, 264))))

    # A mãe larga a concha de longe e vira as costas; ninguém olha para trás.
    passo = .0062
    rx, ry = math.cos(gr(28)), math.sin(gr(28))
    m = caranguejo(
        esc=.73, clara=True,
        rota=[(1, .97, .225, 206), (46, .97, .225, 206), (62, .97, .225, 176),
              (88, .97, .225, 118),
              (150, .97 + 62 * passo * rx, .225 + 62 * passo * ry, 118),
              (270, .97 + 182 * passo * rx, .225 + 182 * passo * ry, 116),
              (D, .97 + (D - 88) * passo * rx, .225 + (D - 88) * passo * ry, 118)])
    f = caranguejo(
        esc=.63, clara=True,
        rota=[(1, 1.70, .72, 128), (16, 1.70, .72, 120),
              (200, 1.70 + 184 * .0058 * rx, .72 + 184 * .0058 * ry, 118),
              (D, 1.70 + (D - 16) * .0058 * rx, .72 + (D - 16) * .0058 * ry, 118)])
    filho = caranguejo(
        esc=.36, clara=True,
        rota=[(1, 2.12, .38, 116), (26, 2.12, .38, 118),
              (200, 2.12 + 174 * .0056 * rx, .38 + 174 * .0056 * ry, 118),
              (D, 2.12 + (D - 26) * .0056 * rx, .38 + (D - 26) * .0056 * ry, 118)])
    m.olhe = [(1, (px, py, .30)), (44, (.9, 1.6, .25)), (90, (2.2, 3.4, .25)), (240, (3.8, 4.4, .25))]
    f.olhe = [(1, (1.4, 2.6, .25)), (120, (2.4, 3.8, .25)), (270, (3.6, 4.8, .25))]
    filho.olhe = [(1, f), (110, (2.9, 3.4, .2)), (230, f)]
    m.sacode = [60]
    m.vida = f.vida = .8

    def _entrega_v3marco0(q):
        alto = destino + Vector((.055, .045, .17))
        return alto.lerp(destino, vai(q, 6, 34))

    pega = Vector((.118, .058, .040))
    _alcanca_v3marco0(m, lambda q: _entrega_v3marco0(q) + pega + Vector((.05, .05, .07)) * vai(q, 42, 58),
                      lambda q: 1 - vai(q, 46, 78))
    _dedo_v3marco0(m, lambda q: 26 * vai(q, 33, 43) * (1 - vai(q, 62, 84)))

    def _concha_v3marco0(q):
        comida.location = _entrega_v3marco0(q)
        treme = .10 * math.exp(-max(0, q - 34) / 9) * math.sin(max(0, q - 34) * .8)
        comida.rotation_euler = (gr(9) + treme, gr(-7) + .6 * treme, gr(35))

    cada(_concha_v3marco0)
    luz((1, .91, .76), .65, -.95, 2.15, 80, 1.5, (.15, -.1, .15))

    # Tudo em um quadro: pinça à esquerda, comida no meio, costas indo embora à direita.
    cena(1, 148, (.50, .10, .17, 1.68), 'busto',
         mundo=256, altura=.92, lente=42, deriva=5, aproxima=.14, desloc=0, f=8)
    # De lado, rente: o vão entre a pinça aberta e a concha.
    cena(149, 272, (.22, -.17, .17, 1.42), 'olhos',
         mundo=285, altura=.70, lente=85, deriva=-7, aproxima=.16, desloc=0, f=7.1)
    # Por cima do ombro do doente: a pinça cai, a família já é pequena.
    cena(273, D, (.53, -.09, .17, 1.72), 'busto',
         mundo=239, altura=.98, lente=40, deriva=-5, aproxima=-.10, desloc=0, f=9)


def p_02b():
    lugar('praia', mar=True, furos=[(1.55, 3.65, 1.43, .34)],
          valas=[(1.55, 3.65, 1.55, 6.4, .85, .32)],
          livre=lambda x, y: x < -2.6 or x > 3.2 or y > 6.2 or y < -3.2)
    vulcao()
    x = -.42   # linha de areia firme, longe do poço: entra andando, com a água nas patas
    yb = _margem_v3marco0(x)
    y0 = yb - 2.10
    z = caranguejo(
        esc=.85, espiral_=True,
        rota=[(1, x, y0, 0), (112, x, y0, 0),
              (230, x, y0 + .70, 0), (350, x, y0 + 1.42, 4),
              (466, x, yb, 0), (545, x, yb + .42, 0),
              (596, x, yb + .62, 0), (D, x, yb + .62, 8)])
    z.vida = 1.1
    z.sacode = [100]
    z.olhe = [(1, (1.4, y0 - .5, .4)), (92, (.5, yb, .05)), (236, (.6, y0 + 1.6, .1)),
              (300, (x + .2, y0 + .3, .05)), (372, (.4, yb + .8, .02)),
              (520, (.3, yb + 2.2, .05)), (590, (.9, yb - .5, .35))]
    tomba(z, [(1, 0), (112, 0), (440, 0), (478, 6), (520, -4), (560, 0), (D, 0)])

    def _ouro_v3marco0(q):
        k = 2.5 + .30 * math.sin(q * .046)
        k += 1.1 * vai(q, 20, 60) * (1 - vai(q, 110, 150)) + 1.3 * vai(q, 588, 630)
        for v in z.forca:
            v.default_value = k

    cada(_ouro_v3marco0)

    # A pinça grande fica do lado da câmera: sobe na abertura, mostra a mão no meio, volta no fim.
    def _mostra_v3marco0(q):
        px, py, g = z.onde(q)[:2] + (0,)
        k1 = vai(q, 16, 62) * (1 - vai(q, 96, 126))
        k2 = vai(q, 286, 318) * (1 - vai(q, 352, 384))
        k3 = vai(q, 574, 618)
        alto = .575 + .045 * k1 + .075 * k2 + .10 * k3
        return Vector((px + .07 + .03 * k2, py - .285 - .035 * k3, alt(px, py) + alto))

    _alcanca_v3marco0(z, _mostra_v3marco0,
                      lambda q: max(vai(q, 8, 50) * (1 - vai(q, 100, 130)),
                                    vai(q, 282, 314) * (1 - vai(q, 356, 388)), vai(q, 568, 610)))
    _dedo_v3marco0(z, lambda q: 22 * sum(vai(q, t, t + 10) * (1 - vai(q, t + 13, t + 30))
                                        for t in (44, 78, 300, 330, 622, 668)))

    filhotes = []
    for i, (dx, dy, s) in enumerate(((.10, .60, .29), (-.13, .90, .27), (.15, 1.19, .29),
                                     (-.10, 1.48, .27), (.12, 1.76, .28))):
        X = x + dx
        ini = 122 + 4 * i
        fim = 540 + 8 * i
        ya, yf = y0 - dy, yb - .10 - .31 * i
        p = caranguejo(
            esc=s,
            rota=[(1, X, ya, 350), (70 + 5 * i, X, ya, 350), (ini, X, ya, 0),
                  (mix(ini, fim, .5), X, mix(ya, yf, .5), 0), (fim, X, yf, 0),
                  (fim + 42, X, yf, 48), (D, X, yf, 56)])
        p.olhe = [(1, z), (250 + 8 * i, (X + .5, yf, .1)), (330 + 5 * i, z)]
        p.susto = [fim + 4] if i < 2 else []
        p.sacode = [210 + 11 * i, 430 + 9 * i]
        # no fim, cada um ergue a pinça como ele ergueu
        _alcanca_v3marco0(
            p, lambda q, p=p, s=s: Vector((p.onde(q)[0], p.onde(q)[1], alt(*p.onde(q)[:2])))
            + Vector((-.10 * s, -.10 * s, .84 * s + .03 * s * math.sin(q * .21))),
            lambda q, i=i: vai(q, 632 + 8 * i, 660 + 8 * i))
        filhotes.append(p)

    luz((1, .89, .68), x + .5, y0 - 1.6, 1.5, 70, 1.6, (x, y0 - .2, .35))

    # 1: a espiral, em close.
    cena(1, 116, _Mira_v3marco0(z, 'pinca_E_mao', (-.345, -.015, .495), .74), 'olhos',
         mundo=264, altura=.56, lente=100, deriva=9, aproxima=.24, desloc=0, f=5.6)
    # 2: as patas trabalhando, rente à areia.
    cena(117, 248, _Mira_v3marco0(z, 'corpo', (0, -.05, .20), 1.22), 'olhos',
         mundo=14, altura=.48, lente=75, deriva=-10, aproxima=.08, desloc=0, f=6.3)
    # 3: de cima, a mão que abre e a fila de filhotes atrás.
    cena(249, 392, _Mira_v3marco0(z, 'corpo', (-.72, -.05, .12), 2.15), 'busto',
         mundo=322, altura=1.18, lente=52, deriva=-13, aproxima=.14, desloc=0, f=9)
    # 4: da água, ele vem entrando; os pequenos param na areia molhada.
    cena(393, 560, _Mira_v3marco0(z, 'corpo', (-.10, -.05, .27), 1.50), 'busto',
         mundo=58, altura=.64, lente=62, deriva=14, aproxima=.12, desloc=0, f=7.1)
    # 5: o rosto, a espiral erguida contra o mar.
    cena(561, D, _Mira_v3marco0(z, 'pinca_E_mao', (-.27, -.05, .47), 1.05), 'busto',
         mundo=301, altura=.56, lente=85, deriva=-9, aproxima=.44, desloc=0, f=5.6)


def p_03e():
    lugar('escarpa', beira=1.2, pedras=18,
          livre=lambda x, y: x < -4.2 or x > 3.4 or y < -6.5)
    vulcao()

    x = .62
    borda = 1.2 + .5 * nz(x, 0, .45, 2) + .16 * nz(x, 0, 1.7, 5)
    partida = borda - .20
    a = 82   # as patas largam a pedra
    h = alt(x, partida)
    r = [(1, x, partida - .16, 90, 0), (44, x, partida - .16, 90, 0),
         (70, x, partida, 90, 0), (a, x, partida, 90, 0)]
    for q in range(a + 4, D + 1, 4):
        t = (q - a) / FPS
        y = partida + 1.25 * t + .42 * t * t
        # salta, afunda um pouco, a asa pega o ar e ele sobe
        z_ = h + .85 * t - 1.05 * t * t + .46 * t ** 3
        r.append((q, x + .10 * t * t, y, 90 - 3 * t, max(.011, z_ - alt(x, y)) + alt(x, y)))
    # com altura própria o motor lê a cota do mundo
    r = [(p[0], p[1], p[2], p[3], alt(p[1], p[2])) if p[4] == 0 else p for p in r]

    z = pinguim(esc=1.28, faixa=True, rota=r, neve=0, faz=[('anda', 40, .8, .55)])
    z.olhe = [(1, (x, borda + 1.0, .1)), (26, (x + 1.2, partida, .9)),
              (56, (x, borda + 3.2, 1.1)), (a, (x, borda + 9., 17.))]
    z.vida = .8

    cada(lambda q: setattr(z, 'inclina',
                           .34 * vai(q, 52, 72) - .12 * vai(q, 74, 84)
                           + .78 * vai(q, 84, 116) - .18 * vai(q, 128, 168)))

    def _abre_v3marco0(q):
        return .03 + .97 * vai(q, 10, 46)

    def _bate_v3marco0(q):
        # exibe a asa aberta, arma lá em cima, desce no salto; depois bate largo e plana
        arma = .50 * vai(q, 52, 72) - 1.02 * vai(q, 76, 92) + .62 * vai(q, 92, 106)
        voo = vai(q, 96, 112) * (1 - .55 * vai(q, 176, D))
        return -.20 + .32 * vai(q, 12, 46) + .05 * math.sin(q * .11) + arma \
            + voo * (.10 + .50 * math.sin((q - 100) / FPS * 2 * math.pi * 1.9))

    poe_asa(z, _abre_v3marco0, _bate_v3marco0)

    bando = []
    for i, (px, s) in enumerate(((-.95, 1.17), (-1.75, 1.10), (-2.55, 1.05))):
        limite = 1.2 + .5 * nz(px, 0, .45, 2) + .16 * nz(px, 0, 1.7, 5)
        chegada = limite - .50
        ini = 88 + 11 * i
        fim = ini + 62
        d = .40 * s * 62 / FPS
        p = pinguim(
            esc=s, neve=0,
            rota=[(1, px, chegada - d, 24 - 6 * i), (40 + 6 * i, px, chegada - d, 30),
                  (ini, px, chegada - d, 84), (fim, px, chegada, 88), (D, px, chegada, 72)])
        p.olhe = [(1, z)]
        p.susto = [88 + 6 * i]
        p.sacode = [30 + 8 * i, 172 + 8 * i]
        p.vida = 1.2
        bando.append(p)

    luz((.88, .93, 1), 3.15, 3.4, 3.3, 130, 3.4, (.5, .9, .72))

    # A câmera fica no ar, do lado de fora do penhasco: nada entre ela e ele.
    # 1: de frente, a asa comprida se abre inteira.
    cena(1, 70, (x, partida, .74, 2.25), 'busto',
         mundo=104, altura=.50, lente=60, deriva=8, aproxima=.14, desloc=0, f=7.1)
    # 2: de lado, o salto da beira e a queda que vira subida.
    cena(71, 141, z, 'inteiro',
         mundo=58, altura=.34, lente=50, deriva=9, aproxima=-.06, desloc=.08, f=8)
    # 3: por trás, com o bando vendo ele ir contra o céu.
    cena(142, D, z, 'aberto',
         mundo=262, altura=-.10, lente=62, deriva=-7, aproxima=.10, desloc=.05, f=9)


def p_04b():
    lugar('baia',
          furos=[(-2.24, .36, .74, .24),
                 (0, .06, .72, .23),
                 (2.24, -.24, .75, .25)],
          pedras=23, livre=lambda x, y: abs(x) > 3.9 or y > 2.6 or y < -2.6)
    # quatro poças de antes (três do chão e a do sul) e quatro cavadas na seca
    N1, N2, N3, N4 = (-1.13, .20), (-1.13, -.86), (.10, -1.22), (1.13, -.14)
    _cava_v3marco0([(-2.20, -1.12, .46, .22, 1, 1),
                    (*N1, .30, .22, 566, 634), (*N2, .33, .22, 742, 812),
                    (*N3, .36, .22, 872, 948), (*N4, .30, .22, 904, 984)])

    p = polvo(
        esc=.91, perna=True, passo=56, alto=.15,
        rota=[(1, -2.34, .40, 352), (96, -2.30, .40, 330), (150, -2.30, .40, 8),
              (262, -2.24, .38, 350), (392, -2.02, .345, 352),
              (470, -1.86, .32, 352), (556, -1.66, .285, 352),
              (632, -1.64, .28, 352), (684, -1.16, .21, 345),
              (716, -1.13, .17, 300), (744, -1.13, -.20, 272),
              (806, -1.13, -.26, 272), (868, -1.13, -.80, 272),
              (D, -1.13, -.85, 250)])
    s = polvo(
        esc=.74, perna=True, passo=62, alto=.13,
        rota=[(1, -2.85, 1.05, 310), (120, -2.85, 1.05, 338), (300, -2.85, 1.05, 318),
              (480, -2.85, 1.05, 318), (640, -2.16, .50, 330),
              (742, -1.74, .30, 352), (770, -1.74, .30, 352),
              (872, -1.16, .20, 352), (D, -1.13, .20, 335)])
    t = polvo(
        esc=.66, perna=True, passo=66, alto=.12,
        rota=[(1, -2.20, -1.12, 40), (150, -2.20, -1.12, 62), (330, -2.20, -1.12, 34),
              (560, -2.20, -1.12, 58), (800, -2.20, -1.12, 20), (D, -2.20, -1.12, 44)])
    u = polvo(
        esc=.80, perna=True, passo=60, alto=.13,
        rota=[(1, .02, .10, 200), (300, .02, .10, 178), (560, .02, .10, 192),
              (760, .02, .05, 262), (860, .07, -.54, 272), (950, .07, -.58, 272),
              (1022, .10, -1.10, 272), (D, .10, -1.18, 262)])
    w = polvo(
        esc=.76, perna=True, passo=64, alto=.13,
        rota=[(1, 2.26, -.22, 172), (400, 2.26, -.22, 196), (800, 2.20, -.22, 178),
              (890, 1.74, -.18, 176), (986, 1.72, -.18, 176),
              (1052, 1.20, -.14, 176), (D, 1.14, -.14, 186)])

    for bicho, inicio in ((p, 398), (s, 440), (t, 470), (u, 450), (w, 460)):
        if isinstance(getattr(bicho, 'grosso', None), dict):
            bicho.grosso = dict(PERNA)

            def _engrossa_v3marco0(q, bicho=bicho, inicio=inicio):
                k = vai(q, inicio, inicio + 84)
                for indice, espessura in PERNA.items():
                    bicho.grosso[indice] = mix(.92, espessura + (.16 if bicho is p else 0), k)
                bicho.alto = mix(.105, .165 if bicho is p else .14, k)   # fica em pé nas quatro

            cada(_engrossa_v3marco0)

    def _raspa_v3marco0(cx, cy, r, a, b, rumo, lado):
        """a ponta entra no chão, puxa a lama para fora, volta"""
        c_, s_ = math.cos(gr(rumo)), math.sin(gr(rumo))

        def alvo(q):
            f = ((q - a) / 23 + (.5 if lado > 0 else 0)) % 1
            k = vai(f, 0, .62) - vai(f, .68, 1)
            fora = .55 * r - 1.35 * r * k
            X = cx + c_ * fora - s_ * lado * r * .42
            Y = cy + s_ * fora + c_ * lado * r * .42
            return Vector((X, Y, alt(X, Y) + .012 + .11 * math.sin(math.pi * s01((f - .62) / .38))))
        return alvo

    # p estica o braço para o seco, encosta, firma
    def _testa_v3marco0(q):
        k = vai(q, 268, 312)
        X, Y = mix(-1.86, -1.42, k), .16
        return Vector((X, Y, alt(X, Y) + .02 + .17 * math.sin(math.pi * k) + .04 * vai(q, 318, 328) * (1 - vai(q, 330, 342))))

    braco(p, 0, _testa_v3marco0, 226, 392, .2)
    for k, lado in ((1, -1), (6, 1)):
        alvo1 = _raspa_v3marco0(*N1, .30, 566, 634, 352, lado)
        alvo2 = _raspa_v3marco0(*N2, .33, 742, 812, 272, lado)
        braco(p, k, alvo1, 520, 626, .2)
        primeira = p.extra[k] if hasattr(p, 'extra') else None
        braco(p, k, alvo2, 700, 806, .2)
        segunda = p.extra[k] if hasattr(p, 'extra') else None
        if primeira and segunda:
            p.extra[k] = lambda q, *r, c1=primeira, c2=segunda: (c1 if q < 688 else c2)(q, *r)
    for bicho, alvo, r, a, b, rumo in ((u, N3, .36, 872, 948, 272), (w, N4, .30, 904, 984, 176)):
        for k, lado in ((1, -1), (6, 1)):
            braco(bicho, k, _raspa_v3marco0(*alvo, r, a, b, rumo, lado), a - 46, b - 4, .2)

    _torroes_v3marco0(*N1, [574, 586, 597, 609, 620], 172, 4, sem=11)
    _torroes_v3marco0(*N2, [750, 762, 773, 785, 798], 92, 4, sem=12)
    _torroes_v3marco0(*N3, [880, 903, 926], 92, 4, sem=13)
    _torroes_v3marco0(*N4, [912, 935, 958], 356, 4, sem=14)

    facho('claude', p, 128, 392, forte=1.3, raio=.62)
    p.olhe = [(1, (-1.5, .25, .1)), (130, (-2.2, .4, 3.)), (246, (-1.42, .16, .02)),
              (520, (*N1, 0)), (700, (*N2, 0)), (900, u)]
    s.olhe = [(1, p), (745, (*N1, .0)), (900, p)]
    t.olhe = [(1, p), (880, u)]
    u.olhe = [(1, p), (780, (*N3, 0)), (980, w)]
    w.olhe = [(1, u), (860, (*N4, 0)), (1030, u)]
    p.susto = [132]
    s.susto = [330]
    p.sacode = [660]
    luz((1, .9, .74), -.5, -2.8, 3.3, 95, 3.6, (0, 0, .18))

    # Câmera sempre de costas para o mar e olhando para baixo: o que se vê é pedra seca.
    # 1: as quatro poças e um polvo em cada uma.
    cena(1, 126, (-.30, -.36, 0, .57), 'geral',
         mundo=97, altura=7.9, lente=28, deriva=7, aproxima=.14, desloc=0, f=11)
    # 2: o escolhido ergue os olhos para a luz.
    cena(127, 244, p, 'inteiro',
         mundo=14, altura=1.45, lente=80, deriva=-9, aproxima=.12, desloc=.04, f=5.6)
    # 3: o braço sai da água e testa o seco.
    cena(245, 390, (-1.64, .22, .06, 1.25), 'busto',
         mundo=80, altura=1.08, lente=70, deriva=10, aproxima=.14, desloc=0, f=7.1)
    # 4: rente ao chão, quatro braços engrossam e levantam o corpo.
    cena(391, 556, p, 'inteiro',
         mundo=60, altura=.34, lente=78, deriva=-10, aproxima=.14, desloc=.05, f=7.1)
    # 5: a poça abre embaixo dos braços, e a água aparece.
    cena(557, 690, (-1.36, .22, .04, 1.40), 'busto',
         mundo=104, altura=1.22, lente=66, deriva=12, aproxima=.16, desloc=0, f=8)
    # 6: cava outra, enquanto o segundo entra na primeira.
    cena(691, 862, (-1.20, -.30, .03, 2.45), 'busto',
         mundo=75, altura=1.20, lente=56, deriva=-10, aproxima=.10, desloc=0, f=9)
    # 7: do alto, quatro viram oito.
    cena(863, D, (-.02, -.42, 0, .60), 'geral',
         mundo=93, altura=8.0, lente=29, deriva=-6, aproxima=.08, desloc=0, f=11)


def p_04e():
    lugar('praia', furos=[(0, .04, .64, .265)],
          pedras=22, livre=lambda x, y: abs(x) > 3.0 or y > 2.9 or y < -3.0)
    vulcao()

    z = caranguejo(
        esc=.84, clara=True, espiral_=True,
        rota=[(1, .05, .06, 262), (70, .05, .06, 238), (132, .05, .06, 296),
              (186, .05, .06, 244), (240, .05, .06, 292), (296, .05, .06, 270),
              (352, .05, .06, 262), (398, .05, .06, 236), (448, -.24, .02, 244),
              (548, -.24, .02, 246), (616, -.06, .05, 290), (676, -.02, .05, 282),
              (D, -.02, .05, 276)])
    u = caranguejo(   # o que não passa de amanhã
        esc=.36, clara=True, base='doente', tom=(.75, .69, .6),
        rota=[(1, -1.02, -.17, 4), (512, -1.02, -.17, 4), (556, -.965, -.17, 0), (D, -.965, -.17, 2)])
    dx, dy = math.cos(gr(-14)), math.sin(gr(-14))
    v = caranguejo(   # o forte
        esc=.52, clara=True,
        rota=[(1, 1.00, -.16, 184), (120, 1.00, -.16, 172), (300, 1.00, -.16, 186),
              (574, 1.00, -.16, 180), (600, 1.00, -.16, 130), (622, 1.00, -.16, 76),
              (700, 1.00 + .46 * dx, -.16 + .46 * dy, 76),
              (D, 1.00 + 1.28 * dx, -.16 + 1.28 * dy, 76)])
    forte2 = caranguejo(
        esc=.46, clara=True,
        rota=[(1, .78, .94, 226), (200, .78, .94, 232), (596, .78, .94, 226),
              (640, .78, .94, 78), (720, .78 + .42 * dx, .94 + .42 * dy, 78),
              (D, .78 + 1.05 * dx, .94 + 1.05 * dy, 78)])
    velho = caranguejo(
        esc=.40, clara=True,
        rota=[(1, -.62, .94, 300), (240, -.62, .94, 312), (620, -.62, .94, 300), (D, -.62, .94, 308)])

    estado(z, 'fome', 1, 340, .30)
    estado(u, 'doente', 1, D + 60, .85)
    estado(u, 'caido', 1, 520, .78)
    estado(v, 'fome', 1, 560, .2)
    estado(forte2, 'fome', 1, 580, .25)
    estado(velho, 'velho', 1, D + 60, .8)
    u.vida = .45
    u.frio = .30
    tomba(u, [(1, 4), (200, 9), (380, 5), (520, 6), (566, -3), (D, 0)])
    tomba(z, [(1, 0), (70, -5), (132, 5), (186, -6), (240, 6), (296, 0), (D, 0)])

    # A única concha de comida: na pinça dele, indecisa, e depois na frente do doente.
    lugar_u = Vector((-.72, -.15, alt(-.72, -.15) + .004))
    tigela = concha(lugar_u.x, lugar_u.y, .115, 24, comida=True)
    beira = alt(0, -.95)

    def _tigela_v3marco0(q):
        balanca = (.13 * vai(q, 84, 124) - .13 * vai(q, 148, 186)
                   + .13 * vai(q, 206, 240) - .13 * vai(q, 262, 300))
        ergue = .03 * vai(q, 346, 372) * (1 - vai(q, 420, 448)) + .010 * math.sin(q * .09)
        mao = Vector((-.20 + balanca - .22 * vai(q, 398, 448), -.27 + .25 * abs(balanca), beira + .175 + ergue))
        k = vai(q, 448, 514)
        return mao.lerp(lugar_u, k) + Vector((0, 0, .07 * math.sin(math.pi * k)))

    def _pega_v3marco0(q):
        k = vai(q, 448, 500)
        return _tigela_v3marco0(q) + Vector((.02, .088, .045)).lerp(Vector((.10, .02, .05)), k)

    golpes = [694, 724, 754, 784, 814]

    def _escava_v3marco0(q):
        alto = sum(vai(q, t - 20, t - 8) * (1 - vai(q, t - 6, t)) for t in golpes)
        X, Y = -.27 + .05 * alto, -.24 - .02 * alto
        return Vector((X, Y, alt(X, Y) + .03 + .34 * alto))

    def _alvo_v3marco0(q):
        return _pega_v3marco0(min(q, 516)) + Vector((.07, .06, .06)) * vai(q, 520, 540) if q < 640 else _escava_v3marco0(q)

    _alcanca_v3marco0(z, _alvo_v3marco0,
                      lambda q: 1 - vai(q, 534, 570) + vai(q, 652, 676))
    _dedo_v3marco0(z, lambda q: 24 * vai(q, 514, 526) * (1 - vai(q, 560, 590)))
    _torroes_v3marco0(-.27, -.24, golpes, 262, 7, ((.24, .17, .10), (.44, .32, .20)), 21)

    nacos = list(tigela.children)

    def _come_v3marco0(q):
        tigela.location = _tigela_v3marco0(q)
        tigela.rotation_euler = (gr(10) * (1 - vai(q, 470, 514)), gr(5), gr(24))
        for i, c in enumerate(nacos):
            c.hide_render = q > 566 + 17 * i and i < 6

    cada(_come_v3marco0)
    # o doente se arrasta, a pinça alcança a concha e leva à boca
    def _boca_v3marco0(q):
        f = ((q - 548) / 34) % 1
        k = vai(f, .1, .45) - vai(f, .6, .95)
        return Vector((-.822, -.19, alt(-.82, -.18) + .055)).lerp(
            Vector((-.865, -.18, alt(-.87, -.18) + .145)), k)

    _alcanca_v3marco0(u, _boca_v3marco0, lambda q: vai(q, 524, 552))
    # o forte ergue a pinça: entendeu a ordem
    _alcanca_v3marco0(v, lambda q: Vector((v.onde(q)[0] - .12, v.onde(q)[1] + .06, alt(*v.onde(q)[:2]) + .42)),
                      lambda q: vai(q, 560, 582) * (1 - vai(q, 604, 634)))

    z.olhe = [(1, u), (76, u), (126, v), (184, u), (238, v), (292, (-.1, -1.2, .1)),
              (344, (.05, -.3, 3.)), (412, u), (574, v), (668, (-.27, -.24, .0))]
    u.olhe = [(1, z), (300, (-.72, -.15, .05)), (430, z), (500, (-.72, -.15, .03))]
    v.olhe = [(1, (-.1, -.3, .2)), (150, z), (346, z), (430, u), (560, z), (606, (3., -.6, .2))]
    forte2.olhe = [(1, z), (170, u), (300, z), (610, (3., .8, .2))]
    velho.olhe = [(1, z), (130, v), (290, z), (460, u), (640, z)]
    z.susto = [342]
    u.susto = [352]
    v.susto = [350]
    velho.susto = [356]
    v.sacode = [212, 560]
    forte2.sacode = [226, 586]
    velho.sacode = [520, 744]

    # a deusa: coluna estreita sobre ele e o verde batendo forte na casca
    facho('chatgpt', z, 322, D + 120, forte=2.5, raio=.50)
    luz((.10, 1, .48), .0, .20, 1.15,
        lambda q: 72 * vai(q, 330, 378) * (1 + .06 * math.sin(q * .07)), .30, (-.03, .04, -.05))
    luz((1, .9, .78), 1.4, -1.9, 2.25, 55, 2.4, (0, 0, 0))

    # 1: de cima, todo mundo em volta do buraco e uma concha só.
    cena(1, 138, (-.01, .34, .05, 2.05), 'busto',
         mundo=262, altura=1.42, lente=48, deriva=-9, aproxima=.12, desloc=0, f=10)
    # 2: a dúvida, no rosto: a concha vai para um, volta para o outro.
    cena(139, 318, _Mira_v3marco0(z, 'corpo', (-.04, -.14, .47), 1.52), 'olhos',
         mundo=289, altura=1.02, lente=82, deriva=9, aproxima=.14, desloc=0, f=7.1)
    # 3: a luz desce na casca.
    cena(319, 440, _Mira_v3marco0(z, 'corpo', (0, .02, .44), 1.34), 'busto',
         mundo=240, altura=1.25, lente=62, deriva=-10, aproxima=.20, desloc=0, f=8)
    # 4: a concha chega em quem não passa de amanhã.
    cena(441, 590, (-.66, -.15, .07, 1.62), 'olhos',
         mundo=277, altura=.98, lente=72, deriva=9, aproxima=.18, desloc=0, f=8)
    # 5: os fortes viram as costas e vão pescar.
    cena(591, 690, (1.02, .22, .10, 2.0), 'busto',
         mundo=228, altura=1.00, lente=52, deriva=8, aproxima=.08, desloc=0, f=9)
    # 6: dentro do buraco, ele cava na luz verde.
    cena(691, D, (-.10, .15, .08, 1.50), 'busto',
         mundo=294, altura=1.42, lente=56, deriva=-11, aproxima=.14, desloc=0, f=9)
