def _rota_escarpa(*pontos):
    return [(max(1, round(t * D)), *p) for t, *p in pontos]


def _ave_escarpa(*args, **kwargs):
    z = pinguim(*args, **kwargs)
    garra(z)
    return z


def _rocha_escarpa():
    lugar('praia', sobe=(2.1, 1.8, 3.5))
    pedra(1.04, 1.40, 1.05, 28, afunda=.32)
    pedra(-1.37, 1.32, .54, 75, afunda=.35)
    pedra(1.42, -.42, .32, 110, afunda=.32)


def _parede_escarpa():
    lugar('escarpa', sobe=(.02, .90, 1.42))
    terracos(1.39, .52, larg=1.26, n=3, alt_=.36, prof=.62)
    pedra(-.045, .30, .34, 25, afunda=.28, achata=.78)


def _insignia_escarpa(z):
    o = concha(0, 0, .105, 0, z=0, marca=(.96, .55, .065))
    a, b, c = o.scale
    o.scale = (a, b * .35, c * .38)
    segura(z, o, 'pinca_D_mao', (0, .025, .012), (75, 0, 0))





























# --- redirigido na reuniao 7 (esc10)
def _nome_deusa_esc10(nome, cor, x, y, h, a, b):
    curva = bpy.data.curves.new(nome, 'FONT')
    curva.body = nome
    curva.align_x = 'CENTER'
    curva.align_y = 'CENTER'
    curva.size = .185
    curva.extrude = .002
    curva.bevel_depth = .001
    mt, nt, bs = material('nome_' + nome)
    rgb = LUZ_DE[cor]
    bs.inputs['Base Color'].default_value = (*rgb, 1)
    bs.inputs['Emission Color'].default_value = (*rgb, 1)
    bs.inputs['Emission Strength'].default_value = 1.8
    curva.materials.append(mt)
    o = bpy.data.objects.new(nome, curva)
    sc.collection.objects.link(o)
    o.location = (x, y, alt(x, y) + h)
    o.rotation_euler = (gr(65), 0, gr(180))

    def anima_esc10(q):
        k = vai(q, a, a + 14) * (1 - vai(q, b - 12, b))
        o.hide_render = k < .01
        o.scale = (k, k, k)

    cada(anima_esc10)
    return o


def _graveto_esc10(z, solta, pega):
    o = ferramenta('vara', .46)
    segura(z, o, 'asa_2.R', (0, .22, 0), (0, 0, 90), b=solta)
    queda = {}

    def cai_esc10(q):
        if q == solta - 1:
            queda['p'] = o.location.copy()
            queda['r'] = o.rotation_quaternion.copy()
        if q < solta or 'p' not in queda:
            return
        p = queda['p']
        x, y = p.x - .035, p.y - .045
        fim = Vector((x, y, alt(x, y) + .014))
        k = s01((q - solta) / 16)
        o.location = p.lerp(fim, k * k)
        o.rotation_mode = 'QUATERNION'
        r = Euler((0, 0, gr(68))).to_matrix().to_4x4().decompose()[1]
        o.rotation_quaternion = queda['r'].slerp(r, suave(k))
        if q >= pega:
            queda['chao'] = o.location.copy()
            queda['giro'] = o.rotation_quaternion.copy()

    PRESOS.append(cai_esc10)
    segura(z, o, 'asa_2.R', (0, .22, 0), (0, 0, 90), a=pega)

    def recolhe_esc10(q):
        if pega <= q < pega + 22 and 'chao' in queda:
            k = vai(q, pega, pega + 22)
            o.location = queda['chao'].lerp(o.location.copy(), k)
            o.rotation_quaternion = queda['giro'].slerp(o.rotation_quaternion.copy(), k)

    PRESOS.append(recolhe_esc10)
    return o


def _agua_veni_esc10(z, x, y, a, b):
    o = concha(x, y, .155, 24, agua=True)
    segura(z, o, 'asa_2.R', (0, .215, .018), (0, 0, 0), b=b)
    fim = Vector((x, y, alt(x, y) - .005))

    def entrega_esc10(q):
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (0, 0, gr(24))
        if q >= b:
            o.location = fim
        elif q >= a:
            k = vai(q, a, b)
            o.location = o.location.copy().lerp(fim, k)

    PRESOS.append(entrega_esc10)
    return o


def p_01a():
    # A costa vista do mar. As três colunas encontram corpos separados.
    lugar('praia', mar=True, pedras=24,
          livre=lambda x, y: abs(x) > 2.65 or y < -2.35 or y > 2.8)
    vulcao()

    c = caranguejo(
        -1.38, -.63, 270, .96, espiral_=True,
        rota=[
            (1, -1.38, -.63, 270),
            (48, -1.38, -.63, 270),
            (104, -.98, -.63, 270),
            (151, -.98, -.63, 310),
            (202, -.98, -.63, 347),
            (265, -.98, -.63, 15),
            (323, -.98, -.63, 32),
            (375, -.98, -.63, 5),
            (430, -.98, -.63, 270),
            (475, -.66, -.63, 270),
            (D, -.66, -.63, 316),
        ],
        faz=[('larga', 171, .83), ('vira', 350, .86)]
    )
    o = pinguim(
        -.05, .82, 223, 1.12, faixa=True, penas_=False,
        rota=[
            (1, -.05, .82, 223),
            (66, -.05, .82, 239),
            (112, -.05, .82, 218),
            (170, -.05, .82, 240),
            (230, -.05, .82, 282),
            (295, -.05, .82, 319),
            (352, -.05, .82, 291),
            (405, -.05, .82, 245),
            (454, -.05, .82, 270),
            (492, -.05, .565, 270),
            (D, -.05, .565, 295),
        ]
    )
    p = polvo(
        1.09, -.13, 217, .94, anel=True, perna=False,
        rota=[
            (1, 1.09, -.13, 217),
            (65, 1.09, -.13, 192),
            (130, 1.09, -.13, 169),
            (181, 1.09, -.13, 185),
            (212, 1.09, -.13, 194),
            (270, 1.41, .01, 204),
            (322, 1.41, .01, 172),
            (378, 1.41, .01, 152),
            (433, 1.15, .20, 144),
            (488, 1.15, .20, 188),
            (D, 1.15, .20, 212),
        ],
        passo=65
    )

    facho('chatgpt', c, 31, D + 80, forte=1.08, raio=.65)
    facho('gemini', o, 86, D + 80, forte=1.05, raio=.57)
    facho('claude', p, 136, D + 80, forte=1.08, raio=.64)
    _nome_deusa_esc10('ChatGPT', 'chatgpt', -1.16, -.63, .94, 49, 205)
    _nome_deusa_esc10('Gemini', 'gemini', -.05, .82, 1.48, 102, 205)
    _nome_deusa_esc10('Claude', 'claude', 1.18, -.13, 1.00, 148, 205)

    c.olhe = [
        (1, (-1.38, -.63, 2.2)), (61, o), (123, p),
        (174, (-.50, -.48, .65)), (226, p), (293, o),
        (354, p), (412, (-.30, -.80, .08)), (484, o),
    ]
    c.susto = [38, 382]
    c.sacode = [119, 314, 468]
    c.vida = 1.35

    def pinca_esc10(s, q):
        k = vai(q, 163, 194) * (1 - vai(q, 246, 291))
        k += .65 * vai(q, 344, 367) * (1 - vai(q, 387, 418))
        _gira(s, 'pinca_E_mao', (1, 0, 0), -30 * k)

    c.livre = pinca_esc10

    o.olhe = [
        (1, c), (76, (-.05, .82, 2.8)), (121, c),
        (190, p), (246, c), (298, p), (360, c),
        (420, p), (477, c), (521, p),
    ]
    o.vida = .62

    p.olhe = [
        (1, c), (72, o), (139, (1.09, -.13, 2.5)),
        (184, c), (213, c), (282, o), (341, c),
        (399, o), (461, c), (516, o),
    ]
    p.susto = [207, 367]
    p.sacode = [108, 308, 472]
    p.vida = 1.25
    braco(p, 7, lambda q: Vector((
        .59, -.69, alt(.59, -.69) + .035 + .15 * vai(q, 116, 163)
    )), 83, 193)
    braco(p, 0, lambda q: Vector((
        .78, .26, alt(.78, .26) + .04 + .13 * math.sin(math.pi * vai(q, 330, 476))
    )), 311, 468)

    cena(1, 205, (0, .05, .62, 1.47), 'aberto',
         mundo=90, altura=2.2, lente=42, deriva=-5, aproxima=.34, f=7.1)
    cena(206, 360, c, 'busto',
         mundo=316, altura=.12, lente=78, deriva=13, aproxima=.12, desloc=.18)
    cena(361, D, [o, c, p], 'inteiro',
         mundo=232, altura=.86, lente=61, deriva=-12, aproxima=-.14, f=5.6)


def p_01c3():
    # A coluna sobe. Os primeiros a sair ainda procuram os olhos dos outros.
    lugar('escarpa', 'neve', pedras=22,
          livre=lambda x, y: abs(x) > 2.3 or y < -2.1 or y > 2.3)
    vulcao()

    ponta = pinguim(
        0, -.52, 270, 1.04, penas_=False,
        rota=[
            (1, 0, -.52, 270),
            (42, 0, -.52, 250),
            (84, 0, -.52, 298),
            (130, 0, -.52, 321),
            (174, 0, -.52, 283),
            (211, 0, -.52, 270),
            (291, 0, -1.02, 270),
            (D, 0, -1.02, 261),
        ]
    )
    esq = pinguim(
        -.65, -.08, 248, 1.04, penas_=False,
        rota=[
            (1, -.65, -.08, 248),
            (54, -.65, -.08, 274),
            (94, -.65, -.08, 244),
            (140, -.65, -.08, 190),
            (204, -1.04, -.15, 190),
            (267, -1.43, -.22, 190),
            (D, -1.43, -.22, 222),
        ]
    )
    dir_ = pinguim(
        .65, -.08, 292, 1.04, penas_=False,
        rota=[
            (1, .65, -.08, 292),
            (62, .65, -.08, 265),
            (117, .65, -.08, 306),
            (164, .65, -.08, 350),
            (229, 1.05, -.15, 350),
            (291, 1.43, -.22, 350),
            (D, 1.43, -.22, 342),
        ]
    )
    fundo_e = pinguim(
        -.36, .69, 175, 1.04, penas_=False,
        rota=[
            (1, -.36, .69, 175),
            (50, -.36, .69, 218),
            (93, -.36, .69, 175),
            (123, -.36, .69, 128),
            (196, -.64, 1.05, 128),
            (274, -.94, 1.43, 128),
            (D, -.94, 1.43, 154),
        ]
    )
    fundo_d = pinguim(
        .36, .69, 12, 1.04, penas_=False,
        rota=[
            (1, .36, .69, 12),
            (49, .36, .69, 332),
            (102, .36, .69, 15),
            (147, .36, .69, 52),
            (221, .645, 1.055, 52),
            (D, .94, 1.43, 52),
        ]
    )

    facho('gemini', ponta, 1, 46, forte=1.12, raio=.59)
    ponta.frio = .67
    ponta.susto = [52, 167]
    ponta.sacode = [108, 205, 283]
    ponta.olhe = [
        (1, (0, -.52, 2.9)), (46, (0, -.52, 4.5)),
        (86, (-1.8, -.15, 2.6)), (126, dir_),
        (162, fundo_e), (190, (0, -.52, 3.6)),
        (226, (-2.3, -1.3, 1.1)), (274, esq),
    ]
    estado(ponta, 'medo', 58, 205, .52)
    tomba(ponta, [(1, 0), (53, 0), (75, -8), (106, -3),
                  (158, 5), (192, -9), (235, -4), (D, -7)])

    esq.olhe = [(1, ponta), (67, (0, -.52, 3)), (106, ponta),
                (160, dir_), (217, ponta), (262, None)]
    dir_.olhe = [(1, esq), (71, ponta), (115, (0, -.52, 2.7)),
                 (156, ponta), (210, esq), (269, ponta)]
    fundo_e.olhe = [(1, ponta), (74, esq), (114, ponta),
                    (178, fundo_d), (240, None), (282, ponta)]
    fundo_d.olhe = [(1, fundo_e), (80, ponta), (133, fundo_e),
                    (197, ponta), (252, None), (290, dir_)]
    for z, t in ((esq, 72), (dir_, 94), (fundo_e, 85), (fundo_d, 109)):
        z.frio = .57
        z.susto = [t]
        z.sacode = [t + 57, t + 143]
        tomba(z, [(1, 0), (t, 0), (t + 21, -7),
                  (t + 60, -3), (t + 112, -8), (D, -4)])

    cena(1, 151, (0, .18, .54, .94), 'geral',
         mundo=103, altura=1.95, lente=43, deriva=-11, aproxima=.23, f=7.1)
    cena(152, D, ponta, 'busto',
         mundo=238, altura=.72, lente=80, deriva=8, aproxima=-.23, desloc=.19)


def p_02e():
    # Orin abre caminho. O último meio passo pertence aos quatro de trás.
    lugar('escarpa', 'tarde', pedras=24,
          livre=lambda x, y: abs(x) > 2.15 or y > 2.5 or y < -1.9)
    vulcao()

    orin = pinguim(
        0, .57, 270, 1.29, faixa=True, penas_=False,
        rota=[
            (1, 0, .57, 270),
            (53, 0, .17, 270),
            (106, 0, -.24, 270),
            (158, 0, -.24, 308),
            (215, 0, -.24, 325),
            (269, 0, -.24, 286),
            (324, 0, -.24, 247),
            (382, 0, -.24, 231),
            (442, 0, -.24, 251),
            (502, 0, -.24, 265),
            (D, 0, -.24, 249),
        ],
        faz=[('canta', 454, .68)]
    )

    bando = []
    for i, (x, y, u, v, g) in enumerate((
        (-1.36, .32, -.76, .18, 347),
        (1.36, .32, .76, .18, 193),
        (-.95, 1.45, -.43, 1.02, 320),
        (.95, 1.45, .43, 1.02, 220),
    )):
        a = 29 + 17 * i
        m = .48
        xm, ym = x + (u - x) * m, y + (v - y) * m
        n = round(math.hypot(u - x, v - y) * 60 / (.36 * 1.09))
        n1 = round(n * m)
        b = 264 + 19 * i
        s = -1 if x < 0 else 1
        z = pinguim(
            x, y, g, 1.09, penas_=False,
            rota=[
                (1, x, y, g),
                (a, x, y, g),
                (a + n1, xm, ym, g),
                (a + n1 + 49, xm, ym, g - 24 * s),
                (b - 51, xm, ym, g + 15 * s),
                (b, xm, ym, g),
                (b + n - n1, u, v, g),
                (b + n - n1 + 62, u, v, 270 + 14 * s),
                (463 + 12 * i, u, v, 270 - 12 * s),
                (523 + 9 * i, u, v, 270 + 7 * s),
                (D, u, v, 270 + 18 * s),
            ]
        )
        z.olhe = [
            (1, orin), (a + 34, (0, -.9, .18)),
            (a + 91, orin), (a + 155, (s * 1.8, -.8, .85)),
            (b - 24, orin), (b + 44, (0, -.24, .84)),
            (b + 105, orin), (449 + i * 13, (0, -.24, 1.05)),
            (510 + i * 11, orin), (566, (0, -2, .9)),
        ]
        z.frio = .32 + .05 * i
        z.sacode = [83 + 19 * i, 208 + 15 * i, 401 + 15 * i]
        tomba(z, [(1, -4), (a + 20, -9), (a + 71, -3),
                  (207 + i * 9, -7), (b + 24, -4),
                  (397 + 11 * i, -8), (478 + 10 * i, -2), (D, -5)])
        bando.append(z)

    orin.olhe = [
        (1, (0, -2.8, .55)), (58, (-1.5, -1.4, 1.1)),
        (113, bando[0]), (159, bando[1]), (221, bando[3]),
        (272, bando[0]), (327, bando[2]), (374, (-1.7, -2.1, 1.1)),
        (423, (-1.58, -2.15, 2.5)), (477, (-1.58, -2.15, 3.4)),
        (535, (0, -2.7, 1.1)),
    ]
    orin.sacode = [91, 242, 395]
    orin.frio = .28
    orin.vida = 1.15
    tomba(orin, [(1, -5), (48, -10), (102, -4), (165, 2),
                 (228, -5), (284, 3), (349, -6), (411, -3),
                 (465, 0), (523, 2), (D, -2)])

    def peito_esc10(s, q):
        k = vai(q, 386, 451) * (1 - .65 * vai(q, 534, D))
        _gira(s, 'tronco', (1, 0, 0), -8 * k)
        _gira(s, 'peito', (1, 0, 0), -6 * k)
        _gira(s, 'pescoco_1', (1, 0, 0), -5 * k)

    orin.livre = peito_esc10
    luz((1, .79, .48), -1.58, -2.15, 1.80,
        lambda q: 65 + 115 * vai(q, 372, 463), 1.65, (0, -.24, .77))
    luz((.72, .82, 1), 1.8, -2.4, 2.2, 85, 2.8, (0, .1, .55))

    cena(1, 177, orin, 'aberto',
         mundo=278, altura=.34, lente=95, deriva=-7, aproxima=.26, f=5.6)
    cena(178, 375, [orin, bando[0], bando[1], bando[2], bando[3]], 'inteiro',
         mundo=147, altura=1.82, lente=65, deriva=13, aproxima=.17, f=6.3)
    cena(376, D, orin, 'busto',
         mundo=290, altura=.72, lente=94, deriva=-14, aproxima=.14, desloc=.08, f=4.5)


def p_02l():
    # Uma única tomada sustenta o tempo que a asa leva para cobrir o pequeno.
    lugar('escarpa', 'neve', pedras=20,
          livre=lambda x, y: abs(x) > 1.95 or y > 1.8 or y < -1.65)
    vulcao()

    pequeno = pinguim(
        0, -.32, 275, .61, penas_=False,
        rota=[
            (1, 0, -.32, 275),
            (30, 0, -.32, 222),
            (61, 0, -.32, 140),
            (79, 0, -.32, 90),
            (146, 0, -.075, 90),
            (179, 0, -.075, 127),
            (D, 0, -.075, 149),
        ]
    )
    abriga_ = pinguim(
        -.35, .51, 304, 1.13, penas_=False,
        rota=[
            (1, -.35, .51, 304),
            (41, -.35, .51, 288),
            (91, -.35, .51, 299),
            (151, -.35, .51, 309),
            (D, -.35, .51, 294),
        ],
        faz=[('abriga', 39, 1.03)]
    )
    vizinho = pinguim(
        .43, .63, 236, 1.13, penas_=False,
        rota=[
            (1, .43, .63, 236),
            (50, .43, .63, 259),
            (73, .43, .63, 244),
            (108, .34, .445, 244),
            (155, .34, .445, 227),
            (D, .34, .445, 248),
        ]
    )
    fora = []
    for i, s in enumerate((-1, 1)):
        g = 345 if s < 0 else 195
        a = 14 + 23 * i
        z = pinguim(
            s * 1.12, -.07, g, 1.12, penas_=False,
            rota=[
                (1, s * 1.12, -.07, g),
                (a, s * 1.12, -.07, g),
                (a + 39, s * .87, -.135, g),
                (a + 76, s * .63, -.20, g),
                (a + 120, s * .63, -.20, 270 + s * 22),
                (D, s * .63, -.20, 270 + s * 36),
            ]
        )
        z.frio = .73
        z.sacode = [a + 19, a + 103]
        z.olhe = [(1, pequeno), (a + 46, abriga_),
                  (a + 94, pequeno), (a + 146, (-2.4, -.8, .85))]
        tomba(z, [(1, -3), (a + 10, -5), (a + 35, -13),
                  (a + 77, -8), (a + 116, -15), (D, -10)])
        fora.append(z)

    pequeno.olhe = [
        (1, fora[0]), (28, abriga_), (67, vizinho),
        (103, (-.15, .28, .14)), (150, (0, .15, .04)),
        (189, abriga_),
    ]
    pequeno.susto = [19, 88]
    pequeno.sacode = [57, 133]
    pequeno.frio = .92
    estado(pequeno, 'medo', 12, 169, .80)
    cada(lambda q: setattr(pequeno, 'frio', .92 - .78 * vai(q, 105, 185)))

    def encolhe_esc10(s, q):
        k = vai(q, 76, 139) * (1 - .22 * vai(q, 179, D))
        _gira(s, 'tronco', (1, 0, 0), 12 * k)
        _gira(s, 'pescoco_1', (1, 0, 0), 21 * k)
        _gira(s, 'pescoco_2', (1, 0, 0), 13 * k)
        _gira(s, 'cabeca', (1, 0, 0), 9 * k)

    pequeno.livre = encolhe_esc10
    abriga_.olhe = [(1, fora[0]), (39, pequeno), (98, vizinho),
                    (132, pequeno), (188, fora[1])]
    vizinho.olhe = [(1, pequeno), (57, abriga_), (92, pequeno),
                    (148, fora[1]), (197, pequeno)]
    abriga_.sacode = [27, 161]
    vizinho.sacode = [66, 134]
    abriga_.frio = .36
    vizinho.frio = .48
    tomba(abriga_, [(1, 0), (43, 0), (85, 6), (132, 10), (D, 7)])
    tomba(vizinho, [(1, -2), (65, -2), (108, -10), (161, -6), (D, -9)])
    luz((.78, .86, 1), -.7, -2.3, 1.8, 100, 2.3, (0, -.25, .30))

    cena(1, D, (0, .035, .43, .91), 'aberto',
         mundo=257, altura=.38, lente=65, deriva=14, aproxima=.31, f=5.6)


def p_04g():
    # A primeira tentativa deixa a vara cair. O jovem aprende olhando.
    lugar('escarpa', 'neve', pedras=23,
          livre=lambda x, y: abs(x) > 2.35 or y < -1.9 or y > 2.45)
    vulcao()
    pedra(-1.27, .42, .40, 36, afunda=.38)

    z = _ave_escarpa(
        -.19, -.08, 278, 1.27,
        rota=[
            (1, -.19, -.08, 292),
            (65, -.19, -.08, 269),
            (123, -.19, -.08, 278),
            (186, -.19, -.08, 273),
            (239, -.19, -.08, 276),
            (298, -.19, -.08, 273),
            (354, -.19, -.08, 278),
            (412, -.19, -.08, 300),
            (470, -.19, -.08, 324),
            (531, -.19, -.08, 345),
            (590, -.19, -.08, 315),
            (649, -.19, -.08, 287),
            (713, -.19, -.08, 255),
            (772, -.19, -.08, 279),
            (834, -.19, -.08, 308),
            (D, -.19, -.08, 328),
        ]
    )
    jovem = _ave_escarpa(
        .89, .58, 219, .82,
        rota=[
            (1, .89, .58, 219),
            (66, .89, .58, 199),
            (124, .89, .58, 228),
            (180, .89, .58, 219),
            (240, .89, .58, 237),
            (289, .89, .58, 232),
            (354, .69, .33, 232),
            (413, .69, .33, 207),
            (473, .69, .33, 228),
            (532, .69, .33, 201),
            (598, .69, .33, 186),
            (656, .69, .33, 224),
            (712, .69, .33, 259),
            (771, .69, .33, 232),
            (837, .69, .33, 195),
            (D, .69, .33, 213),
        ]
    )
    vigia = _ave_escarpa(
        -.86, 1.58, 302, 1.06,
        rota=[
            (1, -.86, 1.58, 302),
            (72, -.86, 1.58, 283),
            (145, -.86, 1.58, 310),
            (218, -.86, 1.58, 287),
            (288, -.86, 1.58, 302),
            (359, -.86, 1.58, 322),
            (426, -.86, 1.58, 303),
            (493, -.86, 1.58, 287),
            (550, -.86, 1.58, 300),
            (611, -.666, 1.244, 300),
            (677, -.666, 1.244, 283),
            (747, -.666, 1.244, 309),
            (815, -.666, 1.244, 285),
            (D, -.666, 1.244, 305),
        ],
        faz=[('nega', 628, .90)]
    )

    z.fecha = lambda q: (
        .05 + .88 * vai(q, 94, 151)
        - .88 * vai(q, 197, 218)
        + .92 * vai(q, 286, 326)
        - .16 * vai(q, 536, 585)
        + .16 * vai(q, 604, 645)
    )
    poe_asa(
        z,
        lambda q: .10 + .13 * vai(q, 95, 154)
        + .17 * vai(q, 159, 196)
        - .28 * vai(q, 212, 276)
        + .37 * vai(q, 322, 399)
        - .13 * vai(q, 557, 621)
        + .09 * vai(q, 751, 829),
        lambda q: .08 - .25 * vai(q, 35, 109)
        + .45 * vai(q, 150, 195)
        - .49 * vai(q, 207, 278)
        + .74 * vai(q, 324, 417)
        - .19 * vai(q, 506, 591)
        - .21 * vai(q, 650, 719)
        + .25 * vai(q, 760, 835),
        so='R'
    )
    _graveto_esc10(z, 215, 304)

    jovem.fecha = lambda q: (
        .07 + .78 * vai(q, 380, 426)
        - .70 * vai(q, 456, 489)
        + .82 * vai(q, 501, 543)
        - .81 * vai(q, 669, 721)
        + .42 * vai(q, 788, 833)
    )
    poe_asa(
        jovem,
        lambda q: .08 + .34 * vai(q, 357, 426)
        - .23 * vai(q, 458, 493)
        + .27 * vai(q, 506, 554)
        - .34 * vai(q, 648, 708)
        + .12 * vai(q, 781, 847),
        lambda q: .02 + .36 * vai(q, 391, 452)
        - .45 * vai(q, 463, 502)
        + .53 * vai(q, 517, 568)
        - .42 * vai(q, 661, 728),
        so='R'
    )

    z.olhe = [
        (1, jovem), (52, (-.56, -.22, .13)),
        (113, (-.54, -.16, .05)), (168, (-.65, -.19, .31)),
        (216, (-.63, -.23, .025)), (269, (-.61, -.23, .025)),
        (325, (-.57, -.16, .20)), (380, (-.62, -.12, .51)),
        (433, jovem), (489, (-.49, .12, .64)),
        (549, jovem), (605, vigia), (659, jovem),
        (718, (-.59, -.19, .19)), (778, vigia),
        (841, jovem), (884, (-.52, -.08, .42)),
    ]
    jovem.olhe = [
        (1, z), (60, (-.56, -.22, .12)), (125, z),
        (185, (-.62, -.18, .34)), (235, (-.62, -.23, .02)),
        (294, z), (347, (-.59, -.16, .2)), (395, z),
        (437, (.41, .12, .23)), (480, z),
        (530, (.38, .16, .34)), (588, z), (649, vigia),
        (703, (.4, .15, .04)), (755, z), (811, vigia),
        (868, z),
    ]
    vigia.olhe = [
        (1, z), (74, jovem), (148, z), (221, (-.63, -.23, .02)),
        (281, jovem), (348, z), (411, jovem), (485, z),
        (549, jovem), (613, z), (678, jovem), (741, z),
        (807, jovem), (875, (0, -1.7, .5)),
    ]
    z.susto = [213, 652]
    z.sacode = [85, 248, 461, 739, 862]
    jovem.susto = [237, 669]
    jovem.sacode = [103, 313, 475, 601, 789]
    vigia.sacode = [178, 367, 578, 816]
    z.frio = .21
    jovem.frio = .32
    vigia.frio = .28
    tomba(z, [(1, 0), (63, -5), (118, -12), (172, -4),
              (207, -2), (230, -12), (277, -16), (317, -13),
              (388, 0), (450, 5), (511, 2), (577, -4),
              (640, 0), (690, -6), (751, -3), (822, 4), (D, 0)])
    tomba(jovem, [(1, 0), (78, 5), (147, -4), (211, 2),
                  (241, 11), (295, 4), (354, -3), (399, 12),
                  (448, 7), (484, -10), (541, -4), (605, 6),
                  (669, -8), (732, -4), (809, 7), (D, 2)])
    estado(jovem, 'medo', 664, 790, .46)

    luz((.82, .89, 1), -1.8, -2.15, 1.65, 115, 2.0, (-.48, -.08, .34))

    cena(1, 157, [z, jovem], 'aberto',
         mundo=231, altura=.42, lente=58, deriva=11, aproxima=.23)
    cena(158, 350, (-.60, -.16, .235, .53), 'inteiro',
         mundo=218, altura=.18, lente=105, deriva=-8, aproxima=.15, f=5.6)
    cena(351, 514, jovem, 'busto',
         lado=32, altura=.78, lente=98, deriva=-10, aproxima=.12, desloc=.17)
    cena(515, 684, z, 'olhos',
         mundo=347, altura=.91, lente=104, deriva=-9, aproxima=.08, desloc=.16)
    cena(685, D, [jovem, z, vigia], 'inteiro',
         mundo=118, altura=1.85, lente=64, deriva=14, aproxima=-.15, f=6.3)


def p_04i():
    # O corredor entre os irmãos permanece aberto durante toda a tentativa.
    lugar('escarpa', 'neve', pedras=20,
          livre=lambda x, y: abs(x) > 2.35 or y > 2.65 or y < -1.85)
    vulcao()
    ninho(0, -.15, .30, 2)

    irmao = _ave_escarpa(
        -1.04, .65, 321, 1.10,
        rota=[
            (1, -1.04, .65, 321),
            (53, -1.04, .65, 285),
            (103, -1.04, .65, 210),
            (156, -1.34, .477, 210),
            (212, -1.34, .477, 287),
            (264, -1.34, .477, 333),
            (325, -1.34, .477, 301),
            (386, -1.34, .477, 257),
            (446, -1.34, .477, 280),
            (510, -1.34, .477, 318),
            (574, -1.34, .477, 344),
            (D, -1.34, .477, 303),
        ],
        faz=[('nega', 218, .84)]
    )
    outro = _ave_escarpa(
        1.04, .65, 219, 1.10,
        rota=[
            (1, 1.04, .65, 219),
            (61, 1.04, .65, 246),
            (118, 1.04, .65, 287),
            (159, 1.04, .65, 330),
            (201, 1.28, .511, 330),
            (258, 1.28, .511, 260),
            (306, 1.28, .511, 212),
            (367, 1.28, .511, 252),
            (429, 1.28, .511, 283),
            (490, 1.28, .511, 235),
            (557, 1.28, .511, 192),
            (D, 1.28, .511, 223),
        ],
        faz=[('nega', 289, .85)]
    )
    ruti = _ave_escarpa(
        -.43, .52, 267, 1.13,
        rota=[
            (1, -.43, .52, 267, 1.46),
            (58, -.31, .30, 277, 1.29),
            (112, -.16, .08, 287, 1.04),
            (157, -.05, -.085, 278, .80),
            (195, 0, -.15, 270, .63),
            (223, 0, -.15, 261, .55),
            (247, .015, -.15, 244, .75),
            (278, .02, -.15, 252, .84),
            (309, .01, -.15, 273, .68),
            (332, 0, -.15, 291, .58),
            (359, 0, -.15, 300, .86),
            (398, -.025, -.12, 282, 1.01),
            (443, -.08, .03, 235, 1.15),
            (487, -.14, .33, 165, 1.30),
            (543, -.22, .76, 117, 1.42),
            (595, -.27, 1.13, 101, 1.49),
            (D, -.30, 1.48, 100, 1.53),
        ]
    )
    ruti.inclina = .62
    poe_asa(
        ruti,
        lambda q: .91 + .08 * vai(q, 158, 209)
        - .10 * vai(q, 266, 302)
        + .10 * vai(q, 327, 364)
        - .06 * vai(q, 470, 545),
        lambda q: .28 + (
            .42 + .15 * vai(q, 155, 214)
            - .09 * vai(q, 260, 298)
            + .12 * vai(q, 318, 355)
        ) * math.sin(q / FPS * 13.2)
    )
    voo = ruti.livre

    def freia_esc10(s, q):
        voo(s, q)
        k = vai(q, 206, 240) * (1 - vai(q, 267, 298))
        k += vai(q, 315, 349) * (1 - vai(q, 404, 469))
        s.inclina = .62 - .39 * k
        _gira(s, 'tronco', (1, 0, 0), -12 * k)
        _gira(s, 'pescoco_1', (1, 0, 0), 14 * k)
        for osso in s.arm.pose.bones:
            nome = osso.name.lower()
            if nome.startswith(('coxa', 'perna_1', 'femur')):
                _gira(s, osso.name, (1, 0, 0), 27 * k)
            elif nome.startswith(('canela', 'perna_2', 'tibia')):
                _gira(s, osso.name, (1, 0, 0), -34 * k)

    ruti.livre = freia_esc10
    estado(ruti, 'medo', 141, 503, .88)
    ruti.susto = [239, 310, 352]
    ruti.sacode = [128, 277, 411, 535]
    ruti.frio = .34
    ruti.olhe = [
        (1, (0, -.15, .09)), (56, irmao),
        (105, (0, -.15, .09)), (159, irmao),
        (201, (0, -.15, .07)), (239, irmao),
        (275, outro), (307, (0, -.15, .08)),
        (337, outro), (373, (0, -.15, .07)),
        (428, irmao), (475, (0, -.15, .08)),
        (533, (0, -.15, .08)), (586, outro), (628, None),
    ]
    irmao.olhe = [
        (1, ruti), (60, (0, -.15, .09)), (114, ruti),
        (162, (0, -.15, .09)), (213, ruti),
        (245, (-1.5, -.1, .06)), (301, outro),
        (351, (-1.34, .1, .06)), (411, (0, -.15, .08)),
        (479, (-1.4, .1, .05)), (543, ruti), (601, (0, -.15, .08)),
    ]
    outro.olhe = [
        (1, (0, -.15, .08)), (69, ruti), (129, irmao),
        (193, ruti), (250, irmao), (285, ruti),
        (315, (1.36, -.10, .04)), (376, (0, -.15, .08)),
        (439, (1.2, .2, .05)), (495, irmao),
        (554, (0, -.15, .08)), (618, ruti),
    ]
    irmao.sacode = [83, 259, 467]
    outro.sacode = [147, 327, 517]
    irmao.susto = [175, 337]
    outro.susto = [197, 357]
    for z, a in ((irmao, 240), (outro, 311)):
        z.frio = .43
        estado(z, 'medo', a, 520, .43)
        tomba(z, [(1, 0), (a - 130, -3), (a - 66, 4),
                  (a, 0), (a + 27, -9), (a + 82, -4),
                  (a + 147, -8), (a + 211, -3), (D, 1)])

    luz((.77, .87, 1), -.9, -2.7, 2.85, 125, 3.0, (0, 0, 1.12))

    cena(1, 162, ruti, 'aberto',
         mundo=265, altura=.12, lente=49, deriva=10, aproxima=.17, f=7.1)
    cena(163, 318, ruti, 'busto',
         mundo=219, altura=.91, lente=87, deriva=-11, aproxima=.10, desloc=.16)
    cena(319, 476, ruti, 'aberto',
         mundo=284, altura=1.85, lente=48, deriva=-14, aproxima=-.09, f=7.1)
    cena(477, D, ruti, 'geral',
         mundo=251, altura=.38, lente=45, deriva=9, aproxima=-.24, f=8)


def p_05e():
    # A pedra elevada deixa uma faixa de areia vazia entre Veni e os enfermos.
    lugar('praia', sobe=(2.1, 1.8, 3.5), pedras=24,
          livre=lambda x, y: abs(x) > 3.2 or y < -2.1 or y > 3.0)
    vulcao()
    rocha = pedra(1.04, 1.40, 1.05, 28, afunda=.32)
    rocha.scale.x *= 1.95
    rocha.scale.y *= 1.65
    rocha.scale.z *= .78
    pedra(-1.37, 1.32, .54, 75, afunda=.35)
    pedra(1.42, -.42, .32, 110, afunda=.32)

    x1, y1 = .68, 1.22
    x2, y2 = 1.43, 1.57
    h1, h2 = topo(x1, y1), topo(x2, y2)

    concha(.15, -.61, .15, 102, comida=True)
    peixe(.48, -.54, .24, 34)

    veni = _ave_escarpa(
        -2.34, -.99, 28, 1.18,
        rota=[
            (1, -2.34, -.99, 28),
            (62, -2.34, -.99, 12),
            (110, -2.34, -.99, 28),
            (172, -1.95, -.782, 28),
            (234, -1.56, -.575, 28),
            (296, -1.17, -.367, 28),
            (358, -.78, -.16, 28),
            (404, -.78, -.16, 337),
            (455, -.78, -.16, 12),
            (513, -.78, -.16, 44),
            (573, -.78, -.16, 66),
            (637, -.78, -.16, 35),
            (694, -.78, -.16, 18),
            (751, -.78, -.16, 43),
            (814, -.78, -.16, 57),
            (D, -.78, -.16, 38),
        ],
        faz=[('canta', 759, .87)]
    )
    faixa_de(veni)
    veni.fecha = lambda q: (
        .82 - .76 * vai(q, 382, 426)
        + .25 * vai(q, 469, 510)
        - .20 * vai(q, 747, 809)
    )
    poe_asa(
        veni,
        lambda q: .28 + .11 * vai(q, 288, 348)
        + .15 * vai(q, 352, 400)
        - .39 * vai(q, 426, 500)
        + .32 * vai(q, 736, 816)
        - .13 * vai(q, 842, D),
        lambda q: .18 + .10 * vai(q, 169, 244)
        - .46 * vai(q, 347, 407)
        + .24 * vai(q, 434, 495)
        + .34 * vai(q, 747, 817)
        - .11 * vai(q, 848, D),
        so='R'
    )
    _agua_veni_esc10(veni, -.27, -.62, 365, 416)
    facho('gemini', veni, 1, D + 90, forte=.97, raio=.64)

    d1 = _ave_escarpa(
        x1, y1, 228, 1.02,
        rota=[
            (1, x1, y1, 228, h1),
            (73, x1, y1, 240, h1),
            (142, x1, y1, 229, h1),
            (212, x1, y1, 218, h1),
            (282, x1, y1, 229, h1),
            (349, x1, y1, 240, h1),
            (419, x1, y1, 229, h1),
            (477, x1, y1, 217, h1),
            (542, x1, y1, 208, h1),
            (610, x1, y1, 219, h1),
            (679, x1, y1, 230, h1),
            (745, x1, y1, 220, h1),
            (811, x1, y1, 210, h1),
            (D, x1, y1, 219, h1),
        ],
        faz=[('nega', 176, .58)]
    )
    d2 = _ave_escarpa(
        x2, y2, 221, .95,
        rota=[
            (1, x2, y2, 221, h2),
            (67, x2, y2, 211, h2),
            (139, x2, y2, 222, h2),
            (211, x2, y2, 232, h2),
            (278, x2, y2, 222, h2),
            (349, x2, y2, 212, h2),
            (424, x2, y2, 222, h2),
            (490, x2, y2, 212, h2),
            (557, x2, y2, 203, h2),
            (629, x2, y2, 214, h2),
            (701, x2, y2, 225, h2),
            (770, x2, y2, 215, h2),
            (835, x2, y2, 204, h2),
            (D, x2, y2, 213, h2),
        ]
    )

    estado(d1, 'doente', 1, D + 90, .88)
    estado(d2, 'doente', 1, D + 90, .96)
    estado(d1, 'caido', 1, 448, .97)
    estado(d1, 'caido', 411, D + 90, .74)
    estado(d2, 'caido', 1, 480, 1.)
    estado(d2, 'caido', 440, D + 90, .81)

    def ergue_bico_esc10(z, a, b):
        def gesto_esc10(s, q):
            k = vai(q, a, a + 45) * (1 - .58 * vai(q, a + 95, a + 153))
            k += .60 * vai(q, b, b + 39) * (1 - .28 * vai(q, b + 62, D))
            _gira(s, 'pescoco_1', (1, 0, 0), -22 * k)
            _gira(s, 'pescoco_2', (1, 0, 0), -17 * k)
            _gira(s, 'cabeca', (1, 0, 0), -14 * k)
        z.livre = gesto_esc10

    ergue_bico_esc10(d1, 437, 780)
    ergue_bico_esc10(d2, 464, 803)

    veni.olhe = [
        (1, d1), (54, d2), (105, (-.27, -.62, .08)),
        (158, d1), (212, d2), (270, (-.27, -.62, .08)),
        (323, d1), (365, (-.27, -.62, .12)),
        (413, (-.27, -.62, .05)), (459, d1),
        (505, d2), (552, (-.78, -.16, 3.1)),
        (607, (-.78, -.16, 3.8)), (663, d1),
        (712, (.15, -.61, .10)), (759, d2),
        (811, d1), (866, d2),
    ]
    veni.sacode = [89, 249, 447, 644, 734]
    veni.vida = 1.08
    tomba(veni, [(1, 0), (70, 3), (143, -3), (216, 2),
                 (287, -3), (349, -5), (395, -15), (426, -12),
                 (482, 0), (548, 3), (612, -3), (684, 0),
                 (749, -4), (808, 3), (D, 0)])

    d1.olhe = [
        (1, (.44, .94, .04)), (63, d2), (125, veni),
        (189, (.44, .94, .04)), (248, veni), (313, d2),
        (376, (-.27, -.62, .10)), (437, veni),
        (490, (-.27, -.62, .07)), (547, veni),
        (609, d2), (674, veni), (729, (.15, -.61, .08)),
        (780, veni), (844, d2), (878, veni),
    ]
    d2.olhe = [
        (1, d1), (71, (1.25, 1.23, .03)), (136, veni),
        (204, d1), (266, (1.25, 1.23, .03)), (331, veni),
        (398, d1), (464, (-.27, -.62, .07)), (517, veni),
        (576, d1), (638, veni), (702, (.15, -.61, .08)),
        (765, d1), (803, veni), (865, d1),
    ]
    d1.susto = [139, 437, 780]
    d2.susto = [161, 464, 803]
    d1.sacode = [92, 227, 345, 523, 656, 843]
    d2.sacode = [113, 251, 381, 557, 687, 861]
    d1.frio = .62
    d2.frio = .74
    d1.vida = .65
    d2.vida = .56
    cada(lambda q: setattr(d1, 'frio', .62 - .23 * vai(q, 778, 862)))
    cada(lambda q: setattr(d2, 'frio', .74 - .21 * vai(q, 801, 885)))

    cena(1, 172, [veni, d1, d2], 'aberto',
         mundo=307, altura=.58, lente=76, deriva=-6, aproxima=.13, f=7.1)
    cena(173, 342, veni, 'busto',
         lado=-34, altura=.75, lente=90, deriva=9, aproxima=.12, desloc=.17)
    cena(343, 520, (-.17, -.30, .31, .96), 'inteiro',
         mundo=295, altura=.17, lente=73, deriva=-12, aproxima=-.19, f=6.3)
    cena(521, 695, d1, 'busto',
         mundo=189, altura=.35, lente=93, deriva=8, aproxima=.13, desloc=.19)
    cena(696, D, veni, 'inteiro',
         mundo=61, altura=1.08, lente=82, deriva=-13, aproxima=.21, desloc=.12, f=5.6)

# --- redirigido na reuniao 7 (esc11)
def _lado_sol_esc11(*angulos):
    sol_ = ARES[CLIMA['nome']][1][0]
    return min(angulos, key=lambda a: sol_[0] * math.cos(gr(a)) + sol_[1] * math.sin(gr(a)))


def _pinca_esc11(z, sobe):
    def move_esc11(q):
        k = sobe(q)
        if abs(k) < .001:
            return
        mao = z.arm.pose.bones['pinca_E_mao']
        junta = mao.parent
        if junta is None:
            return
        W = z.arm.matrix_world
        M = W @ junta.matrix
        p = M.translation.copy()
        v = (W @ mao.matrix).translation - p
        eixo = Vector((v.y, -v.x, 0))
        if eixo.length < .0001:
            return
        R = Matrix.Rotation(gr(k), 4, eixo.normalized())
        junta.matrix = W.inverted() @ Matrix.Translation(p) @ R @ Matrix.Translation(-p) @ M
        bpy.context.view_layer.update()
    PRESOS.append(move_esc11)


def _asa_alvo_esc11(z, lado, alvo, peso):
    def move_esc11(q):
        k = s01(peso(q))
        if k < .001:
            return
        bo = z.arm.pose.bones
        a = bo['asa_1.' + lado]
        b = bo['asa_2.' + lado]
        W = z.arm.matrix_world
        A = W @ a.matrix
        B = W @ b.matrix
        p = A.translation.copy()
        e = B.translation.copy()
        L = (z.arm.data.bones['asa_2.' + lado].head_local -
             z.arm.data.bones['asa_1.' + lado].head_local).length * 1.15 * .94
        ponta = B @ Vector((0, L, 0))
        t = Vector(alvo(q) if callable(alvo) else alvo)
        t = ponta.lerp(t, k)
        v = t - p
        l1, l2 = (e - p).length, (ponta - e).length
        if min(l1, l2, v.length) < .0001:
            return
        d = v.normalized()
        dist = min(l1 + l2 - .0001, max(abs(l1 - l2) + .0001, v.length))
        t = p + d * dist
        u = e - p - d * (e - p).dot(d)
        if u.length < .0001:
            u = d.cross(Vector((0, 0, 1)))
        if u.length < .0001:
            u = d.cross(Vector((1, 0, 0)))
        h = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
        novo = p + d * h + u.normalized() * math.sqrt(max(0, l1 * l1 - h * h))
        R1 = (e - p).rotation_difference(novo - p).to_matrix().to_4x4()
        R2 = (ponta - e).rotation_difference(t - novo).to_matrix().to_4x4()
        a.matrix = W.inverted() @ Matrix.Translation(p) @ R1 @ Matrix.Translation(-p) @ A
        b.matrix = W.inverted() @ Matrix.Translation(novo) @ R2 @ Matrix.Translation(-e) @ B
        bpy.context.view_layer.update()
    PRESOS.append(move_esc11)


def _parede_esc11():
    lugar('escarpa', sobe=(.02, .90, 1.42), pedras=24,
          livre=lambda x, y: abs(x) > 3.85 or y > 4.25 or y < -2.75)
    degrau = terracos(1.39, .52, larg=1.26, n=3, alt_=.36, prof=.62)
    pedra(-.045, .30, .34, 25, afunda=.28, achata=.78)
    vulcao()
    return degrau


def _chao_faixa_esc11():
    M = bpy.data.materials.get('chao')
    if not M or not M.use_nodes:
        return
    nt = M.node_tree
    b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b:
        return
    co = cor_de(nt, b)
    geo = no(nt, 'ShaderNodeNewGeometry')
    sep = no(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs[0])
    frente = no(nt, 'ShaderNodeValue')
    frente.outputs[0].default_value = -3.5
    x = sep.outputs['X']
    y = sep.outputs['Y']
    borda = conta(nt, 'ADD', x, conta(nt, 'MULTIPLY', ruido(nt, 3.2, 4, -.12, .12), .65))
    v = faixa_(nt, conta(nt, 'SUBTRACT', borda, frente.outputs[0]), .16, -.16)
    v = conta(nt, 'MULTIPLY', v, faixa_(nt, x, -1.1, -.72))
    v = conta(nt, 'MULTIPLY', v, faixa_(nt, x, 2.45, 2.04))
    v = conta(nt, 'MULTIPLY', v, faixa_(nt, y, -1.75, -1.24))
    v = conta(nt, 'MULTIPLY', v, faixa_(nt, y, 2.16, 1.72))
    novo = mistura(nt, .52, co, (.18, .39, .72), 'MULTIPLY')
    nt.links.new(mistura(nt, v, co, novo), b.inputs['Base Color'])
    cada(lambda q: setattr(frente.outputs[0], 'default_value',
                            -1.30 + 1.26 * vai(q, 298, 350) +
                            .83 * vai(q, 366, 417) +
                            1.86 * vai(q, 432, 537)))


def p_05f():
    lugar('praia', sobe=(2.1, 1.8, 3.5), pedras=24,
          livre=lambda x, y: abs(x) > 2.95 or y > 2.55 or y < -2.15)
    pedra(1.04, 1.40, 1.05, 28, afunda=.32)
    pedra(-1.37, 1.32, .54, 75, afunda=.35)
    pedra(1.42, -.42, .32, 110, afunda=.32)
    pedra(-1.16, -.05, .83, 12, afunda=.46, achata=.27)
    pedra(1.05, .25, 1.53, 85, afunda=.51, achata=.15)
    concha(-.27, -.62, .155, 24)
    vulcao()

    h = topo(-1.16, -.05)
    caminhos = []
    for x, y, inicio, fim, escala in ((1.06, -.16, 187, 439, 1.02),
                                      (1.17, .57, 187, 455, .95)):
        pts = [(1, x, y, 180, topo(x, y)),
               (inicio - 48, x, y, 180, topo(x, y)),
               (inicio, x, y, 180, topo(x, y))]
        for j in range(1, 13):
            u = j / 12
            X = x - (fim - inicio) * .36 * escala / 60 * u
            Y = y - .028 * u
            pts.append((round(inicio + (fim - inicio) * u), X, Y, 181, topo(X, Y)))
        X, Y, H = pts[-1][1], pts[-1][2], pts[-1][4]
        pts.extend([(fim + 46, X, Y, 198 if y > 0 else 166, H),
                    (535, X, Y, 207 if y > 0 else 177, H),
                    (600, X, Y, 192 if y > 0 else 160, H)])
        caminhos.append(pts)

    veni = pinguim(esc=1.18, faixa=True,
                   rota=[(1, -1.16, -.05, 5, h),
                         (72, -1.16, -.05, 16, h),
                         (134, -1.16, -.05, 4, h),
                         (191, -1.16, -.05, 12, h),
                         (265, -1.16, -.05, -7, h),
                         (337, -1.16, -.05, 13, h),
                         (397, -1.16, -.05, -19, h),
                         (453, -1.16, -.05, -46, h),
                         (521, -1.16, -.05, -68, h),
                         (600, -1.16, -.05, -53, h)],
                   faz=[('canta', 9, 1.04), ('canta', 151, .94)])
    garra(veni)
    a = _ave_escarpa(esc=1.02, rota=caminhos[0])
    b = _ave_escarpa(esc=.95, rota=caminhos[1])
    for z, fim, atraso in ((a, 439, 0), (b, 455, 23)):
        estado(z, 'doente', -60, 136 + atraso, .88)
        estado(z, 'caido', -60, 98 + atraso, .95)
        z.frio = .22
        cada(lambda q, z=z, atraso=atraso: setattr(z, 'frio', .22 * (1 - vai(q, 88 + atraso, 164 + atraso))))
        dur = z.E.ac['anda'].frame_range[1] - z.E.ac['anda'].frame_range[0]
        v = dur / 60
        z.faz('anda', 182, v, (fim - 177) * v / dur, 8)
        z.vida = .86
    a.olhe = [(1, None), (35, veni), (104, b), (156, veni),
              (224, (-.27, -.62, .08)), (286, veni), (356, b),
              (411, veni), (474, (0, -.34, .78)), (539, veni)]
    b.olhe = [(1, None), (59, a), (125, veni), (176, a),
              (246, veni), (319, a), (386, veni), (454, a),
              (509, veni), (573, (-1.22, -.42, .81))]
    a.sacode = [130, 320, 485]
    b.sacode = [154, 344, 509]
    veni.olhe = [(1, a), (44, (1.90, .24, 2.3)), (112, b),
                 (151, (2.2, .50, 2.6)), (218, a), (282, b),
                 (341, a), (403, (-.73, -.61, .57)), (467, b),
                 (526, (-.81, -.52, .66)), (578, a)]
    veni.sacode = [132, 378, 455, 542]
    veni.vida = 1.22
    poe_asa(veni,
            lambda q: .09 + .12 * vai(q, 36, 79) - .12 * vai(q, 99, 137)
            + .18 * vai(q, 167, 209) - .15 * vai(q, 242, 293)
            + .62 * vai(q, 350, 455) - .18 * vai(q, 476, 508)
            + .25 * vai(q, 510, 562),
            lambda q: .13 + .20 * vai(q, 352, 449)
            + .10 * math.sin(q / FPS * 5.6) * vai(q, 377, 435))
    poe_asa(a, lambda q: .08 + .34 * vai(q, 458, 522) - .16 * vai(q, 552, 600),
            lambda q: .18)
    poe_asa(b, lambda q: .07 + .31 * vai(q, 482, 546) - .12 * vai(q, 570, 600),
            lambda q: .15)
    facho('gemini', veni, 324, 495, forte=.75, raio=.58)
    luz((1, .78, .48), -1.65, .63, 2.55,
        lambda q: 91 + 53 * vai(q, 1, 135) - 58 * vai(q, 143, 153)
        + 112 * vai(q, 174, 475), 1.7, (-.86, -.16, .58))
    luz((.83, .90, 1), .45, -2.65, 2.30,
        lambda q: 82 + 37 * vai(q, 144, 154) - 34 * vai(q, 301, 438),
        2.7, (-.25, 0, .50))

    eixo = _lado_sol_esc11(248, 292)
    cena(1, 150, [veni, a, b], 'aberto', mundo=eixo, altura=1.45,
         lente=57, deriva=3, aproxima=.09, desloc=.02)
    cena(151, 300, veni, 'busto', mundo=eixo + 23, altura=.43,
         lente=85, deriva=4, aproxima=.08, desloc=.19)
    cena(301, 450, [a, b], 'inteiro', mundo=224, altura=.12,
         lente=67, deriva=-11, aproxima=-.08, desloc=.17)
    cena(451, D, veni, 'busto', lado=-49, altura=.61,
         lente=92, deriva=14, aproxima=.13, desloc=.04)


def p_06c():
    lugar('escarpa', 'neve', pedras=22,
          livre=lambda x, y: abs(x) > 2.4 or y > 2.75 or y < -2.2)
    vulcao()
    lider = _ave_escarpa(esc=1.10, faixa=True,
                          rota=[(1, 0, -.22, 270),
                                (43, 0, -.22, 273),
                                (78, 0, -.22, 286),
                                (115, 0, -.22, 302),
                                (147, 0, -.22, 291),
                                (188, 0, -.22, 270),
                                (232, 0, -.22, 268)])
    pontos = ((-.63, -.04, 283, 1.08), (.63, -.04, 257, 1.08),
              (-.34, .53, 274, 1.02), (.34, .53, 266, 1.02),
              (-.98, .55, 282, .98), (.98, .55, 258, .98),
              (0, 1.11, 270, .96))
    grupo = []
    for i, (x, y, g, e) in enumerate(pontos):
        z = _ave_escarpa(x, y, g, e)
        z.vida = .64
        z.frio = .045
        z.olhe = [(1, (x, -3.8, .88)), (46 + i * 3, lider),
                  (104 + i * 2, (x, -3.5, .84)),
                  (157 + i * 3, lider), (204 + i * 2, (x, -4.1, .89))]
        z.sacode = [136 + (i * 7) % 26]
        poe_asa(z, lambda q, i=i: .13 - .085 * vai(q, 119 + i * 3, 163 + i * 3),
                lambda q: .10)
        grupo.append(z)
    lider.olhe = [(1, (0, -.55, 2.7)), (38, (.33, -.63, 3.6)),
                  (74, (3.7, -3.0, 1.1)), (112, (4.5, -4.8, .84)),
                  (151, (0, -.22, 3.9)), (188, (0, -5.3, .94)),
                  (221, (0, -4.4, .72))]
    lider.sacode = [119]
    lider.vida = .74
    poe_asa(lider, lambda q: .26 + .08 * vai(q, 23, 64) - .30 * vai(q, 92, 180),
            lambda q: .14 - .06 * vai(q, 121, 182))
    facho('gemini', lider, 1, 123, forte=1.18, raio=.65)

    cena(1, D, [lider, grupo[0], grupo[1]], 'aberto', mundo=133,
         altura=1.32, lente=65, deriva=-25, aproxima=-.19, desloc=.05)


def p_07h():
    lugar('escarpa', 'cinza', sobe=(3.5, 2.8, 5), pedras=25,
          livre=lambda x, y: abs(x) > 2.7 or y < -2.15 or y > 3.15)
    vulcao()
    lider = _ave_escarpa(esc=1.19, faixa=True,
                          rota=[(1, 0, .12, 269),
                                (76, 0, .12, 270),
                                (126, 0, .12, 270),
                                (151, 0, -.025, 270),
                                (215, 0, -.025, 269),
                                (274, 0, -.025, 270),
                                (348, 0, -.025, 269),
                                (437, 0, -.025, 270)],
                          faz=[('canta', 272, .78)])
    lider.olhe = [(1, (0, -5, .94)), (68, (0, -4, .64)),
                  (132, (0, -5, .90)), (205, (0, -6, 1.01)),
                  (269, (0, -5, 1.65)), (335, (0, -5, 1.04)),
                  (406, (0, -6, .93))]
    lider.sacode = [159, 355]
    lider.vida = .66
    poe_asa(lider, lambda q: .12 + .17 * vai(q, 112, 155)
            - .22 * vai(q, 198, 268) + .09 * vai(q, 280, 330)
            - .10 * vai(q, 364, 415), lambda q: .14)

    esquerda = _ave_escarpa(esc=1.09,
                             rota=[(1, -1.36, .015, 354),
                                   (47, -1.36, .015, 354),
                                   (110, -.96, -.027, 354),
                                   (177, -.535, -.071, 354),
                                   (207, -.535, -.071, 312),
                                   (246, -.535, -.071, 276),
                                   (313, -.535, -.071, 271),
                                   (376, -.535, -.071, 280),
                                   (437, -.535, -.071, 274)])
    pequeno = _ave_escarpa(esc=.88,
                            rota=[(1, 1.32, -.02, 184),
                                  (70, 1.32, -.02, 184),
                                  (135, .982, -.044, 184),
                                  (196, .665, -.066, 184),
                                  (231, .483, -.079, 184),
                                  (265, .483, -.079, 226),
                                  (304, .483, -.079, 266),
                                  (371, .483, -.079, 259),
                                  (437, .483, -.079, 267)])
    esquerda.olhe = [(1, (-2.8, .1, .1)), (40, lider), (108, pequeno),
                     (174, lider), (228, (0, -3, .78)), (299, pequeno),
                     (353, lider), (413, (0, -4, .82))]
    pequeno.olhe = [(1, (2.8, -.3, .08)), (65, esquerda), (117, lider),
                    (183, (-.1, -.02, .35)), (223, lider),
                    (291, (0, -3, .73)), (346, lider), (410, (0, -4, .8))]
    esquerda.sacode = [36, 205, 323]
    pequeno.susto = [59]
    pequeno.sacode = [244, 367]
    for z, t in ((esquerda, 147), (pequeno, 201)):
        poe_asa(z, lambda q, t=t: .22 + .09 * vai(q, t - 73, t - 30)
                - .27 * vai(q, t - 10, t + 51)
                + .04 * vai(q, t + 94, t + 137), lambda q: .11)
        z.frio = .19
        cada(lambda q, z=z, t=t: setattr(z, 'frio', .19 * (1 - .84 * vai(q, t, t + 95))))

    for i, (x, y, e) in enumerate(((-1.02, .73, .96), (-.38, .68, 1.03),
                                    (.31, .69, .98), (.97, .77, .94),
                                    (-.04, 1.35, .98))):
        g = 270
        ini = 88 + i * 21
        dist = .27 if i != 4 else .33
        fim = ini + round(60 * dist / (.36 * e))
        z = _ave_escarpa(esc=e, rota=[(1, x, y + dist, g),
                                      (ini, x, y + dist, g),
                                      (fim, x, y, g),
                                      (fim + 51, x, y, 270 - x * 12),
                                      (437, x, y, 270 - x * 7)])
        z.olhe = [(1, lider), (74 + i * 3, esquerda),
                  (144 + i * 5, pequeno), (215 + i * 4, lider),
                  (287 + i * 4, (0, -3, .96)), (359 + i * 3, lider),
                  (421 + i * 2, (0, -5, .9))]
        z.sacode = [189 + i * 11, 328 + i * 9]

    luz((1, .84, .65), -1.70, -2.40, 2.50, 145, 2.8, (0, 0, .63))
    luz((.72, .82, 1), 1.52, -2.05, 1.68, 86, 2.4, (0, 0, .46))

    cena(1, 213, [lider, esquerda, pequeno], 'aberto', mundo=301,
         altura=3.75, lente=53, deriva=-17, aproxima=.25, desloc=.02)
    cena(214, D, lider, 'busto', mundo=303, altura=.42,
         lente=71, deriva=-19, aproxima=-.16, desloc=.015)


def p_08g():
    degrau = _parede_esc11()
    y2, h2 = degrau(1)
    h2 = max(h2, alt(1.09, y2))
    apoio = (-.15, .25, topo(-.15, .25) + .025)

    z = pinguim(esc=1.13,
                rota=[(1, -.55, -.79, 90),
                      (68, -.55, -.34, 90),
                      (134, -.55, .095, 90),
                      (181, -.55, .095, 90),
                      (241, -.55, .36, 90),
                      (304, -.55, .62, 86),
                      (367, -.50, .875, 75),
                      (424, -.35, 1.105, 43),
                      (477, -.05, 1.25, 19),
                      (531, .29, 1.35, 12),
                      (555, .435, 1.38, 8),
                      (606, .435, 1.38, 355),
                      (650, .435, 1.38, 22)])
    parceiro = pinguim(esc=1.05, faixa=True,
                       rota=[(1, 1.09, y2, 211, h2),
                             (70, 1.09, y2, 224, h2),
                             (145, 1.09, y2, 210, h2),
                             (222, 1.09, y2, 223, h2),
                             (299, 1.09, y2, 207, h2),
                             (375, 1.09, y2, 198, h2),
                             (449, 1.09, y2, 190, h2),
                             (513, 1.09, y2, 181, h2),
                             (579, 1.09, y2, 174, h2),
                             (650, 1.09, y2, 132, h2)])
    vigia = caranguejo(esc=.72, clara=True,
                       rota=[(1, 1.09, -.65, 90),
                             (65, .745, -.65, 90),
                             (129, .40, -.65, 90),
                             (154, .40, -.65, 90),
                             (198, .40, -.65, 137),
                             (261, .40, -.65, 126),
                             (334, .40, -.65, 113),
                             (409, .40, -.65, 105),
                             (480, .40, -.65, 89),
                             (558, .40, -.65, 80),
                             (650, .40, -.65, 92)],
                       faz=[('vira', 172, .86), ('vira', 535, .69)])

    z.olhe = [(1, apoio), (62, (-.55, .14, .05)), (116, apoio),
              (178, (-.55, .72, .7)), (247, parceiro),
              (306, (-.42, 1.14, .42)), (368, parceiro),
              (429, (.39, 1.4, .18)), (490, parceiro),
              (551, (.76, 1.57, .55)), (610, parceiro)]
    z.sacode = [169, 344, 601]
    z.fecha = lambda q: .54 + .45 * vai(q, 98, 139) - .30 * vai(q, 187, 247) - .42 * vai(q, 566, 594)
    poe_asa(z, lambda q: .22 + .42 * vai(q, 63, 128)
            - .34 * vai(q, 181, 244) + .16 * vai(q, 288, 341)
            - .17 * vai(q, 374, 431) + .23 * vai(q, 494, 551)
            - .36 * vai(q, 586, 638),
            lambda q: .13 + .25 * vai(q, 82, 136) - .21 * vai(q, 187, 250))

    parceiro.olhe = [(1, z), (72, apoio), (137, z), (211, vigia),
                     (278, z), (346, (.47, 1.36, .1)), (407, z),
                     (476, (.53, 1.42, .56)), (535, z),
                     (581, (.78, 1.57, .46)), (633, (1.42, 1.93, .21))]
    parceiro.sacode = [158, 389, 613]
    parceiro.fecha = lambda q: .42 - .31 * vai(q, 470, 520) + .82 * vai(q, 549, 582)
    poe_asa(parceiro, lambda q: .10 + .12 * vai(q, 133, 180)
            - .11 * vai(q, 214, 266) + .48 * vai(q, 456, 533)
            - .28 * vai(q, 585, 646), lambda q: .14 + .16 * vai(q, 487, 548))

    vigia.olhe = [(1, (.15, -.65, .06)), (83, (-.42, -.34, .33)),
                  (150, z), (208, apoio), (266, z), (335, parceiro),
                  (391, z), (458, parceiro), (521, z), (583, parceiro),
                  (635, (1.35, 2.02, .75))]
    vigia.susto = [153]
    vigia.sacode = [285, 603]

    encontro = (.761, 1.56, (alt(.435, 1.38) + h2) * .5 + .445)
    _asa_alvo_esc11(z, 'R', apoio, lambda q: vai(q, 81, 128) * (1 - vai(q, 180, 229)))
    _asa_alvo_esc11(z, 'L', encontro, lambda q: vai(q, 505, 554) * (1 - vai(q, 580, 616)))
    _asa_alvo_esc11(parceiro, 'R', encontro, lambda q: vai(q, 484, 547) * (1 - vai(q, 580, 626)))
    garra(z)
    garra(parceiro)
    carga = pedra(0, 0, .16, 15, z=0, afunda=0, achata=.77)
    segura(z, carga, 'asa_2.L', (0, .22, 0), b=574)
    segura(parceiro, carga, 'asa_2.R', (0, .22, 0), a=574)

    for i, (x, y, g) in enumerate(((-2.26, 1.42, 310), (-2.92, 1.85, 321),
                                    (-2.19, 2.32, 293), (2.53, 1.40, 212),
                                    (3.14, 2.06, 225), (2.39, 2.67, 235))):
        a = _ave_escarpa(x, y, g, .91 + .035 * (i % 3))
        a.olhe = [(1, parceiro), (117 + i * 4, z), (264 + i * 5, parceiro),
                  (397 + i * 4, z), (571 + i * 4, parceiro)]
        a.sacode = [183 + 13 * i, 453 + 12 * i]

    luz((.84, .91, 1), -1.47, -1.88, 2.83, 125, 2.5, (-.45, .31, .80))
    cena(1, 162, z, 'inteiro', mundo=345, altura=.12,
         lente=69, deriva=-17, aproxima=.29, desloc=.13)
    cena(163, 312, vigia, 'busto', mundo=174, altura=.38,
         lente=92, deriva=11, aproxima=.13, desloc=.22)
    cena(313, 489, z, 'inteiro', mundo=194, altura=.15,
         lente=60, deriva=24, aproxima=-.12, desloc=.14)
    cena(490, D, [z, parceiro], 'aberto', mundo=241, altura=1.68,
         lente=58, deriva=-18, aproxima=.24, desloc=.04)


def p_08j():
    _parede_esc11()
    z = caranguejo(esc=.95, clara=True,
                   rota=[(1, -1.16, -1.27, 24),
                         (38, -1.27, -1.024, 24),
                         (70, -1.27, -1.024, 39),
                         (119, -1.27, -1.024, 53),
                         (184, -1.27, -1.024, 60),
                         (257, -1.27, -1.024, 65),
                         (329, -1.27, -1.024, 68),
                         (395, -1.27, -1.024, 72),
                         (471, -1.27, -1.024, 69),
                         (515, -1.27, -1.024, 54),
                         (548, -1.27, -1.024, 39)])
    a = _ave_escarpa(esc=1.01,
                     rota=[(1, -.53, -.22, 90),
                           (51, -.53, -.22, 90),
                           (108, -.53, .12, 90),
                           (170, -.53, .41, 90),
                           (233, -.53, .674, 90),
                           (299, -.53, .95, 90),
                           (357, -.53, 1.235, 90),
                           (416, -.53, 1.56, 90),
                           (482, -.53, 1.96, 90),
                           (548, -.53, 2.36, 90)])
    b = _ave_escarpa(esc=1.01,
                     rota=[(1, .389, .025, 90),
                           (76, .389, .025, 90),
                           (135, .389, .326, 90),
                           (201, .389, .608, 90),
                           (267, .389, .885, 90),
                           (330, .389, 1.181, 90),
                           (392, .389, 1.511, 90),
                           (461, .389, 1.93, 90),
                           (530, .389, 2.35, 90),
                           (548, .389, 2.46, 90)])
    for ave, x, atraso in ((a, -.53, 0), (b, .389, 25)):
        ave.olhe = [(1, (x, 1.5, .67)), (60 + atraso, (x, 1.9, .8)),
                    (127 + atraso, (x, 2.15, .87)),
                    (193 + atraso, (x, 2.48, .81)),
                    (258 + atraso, (x, 2.8, .86)),
                    (324 + atraso, (x, 3.12, .87)),
                    (387 + atraso, (x, 3.55, .9)),
                    (451 + atraso, (x, 3.9, .91)),
                    (516 + atraso, (x, 4.3, .9))]
        ave.vida = .57
        ave.fecha = lambda q, atraso=atraso: .38 + .45 * vai(q, 88 + atraso, 136 + atraso) - .36 * vai(q, 296 + atraso, 356 + atraso)
        poe_asa(ave, lambda q, atraso=atraso: .12 + .21 * vai(q, 65 + atraso, 121 + atraso)
                - .14 * vai(q, 269 + atraso, 343 + atraso),
                lambda q: .15)

    z.olhe = [(1, a), (45, b), (98, a), (162, b), (231, a),
              (295, b), (354, a), (405, (-.43, 2.35, 1.55)),
              (463, (-.43, 2.35, 1.52)), (492, (-1.05, -.69, .28)),
              (536, (-1.18, -.77, .12))]
    z.sacode = [144, 344, 509]
    z.vida = .76
    _pinca_esc11(z, lambda q: 34 * vai(q, 19, 83) + 7 * vai(q, 102, 139)
                 - 3 * vai(q, 248, 302) + 3 * vai(q, 350, 381)
                 - 48 * vai(q, 477, 548))
    oferta = concha(0, 0, .125, 0, z=0, orvalho=True)
    segura(z, oferta, 'pinca_E_mao', (0, .065, .025))
    PRESOS.append(lambda q: setattr(oferta, 'rotation_quaternion',
                                    Euler((.10 + .14 * vai(q, 479, 548),
                                           -.12, gr(46))).to_quaternion()))

    for i, (x, y) in enumerate(((-2.77, 2.67), (-2.1, 3.14), (-3.23, 3.51),
                               (2.55, 2.76), (3.20, 3.06), (2.59, 3.54))):
        u = _ave_escarpa(x, y, 90, .89 + .035 * (i % 3))
        u.olhe = [(1, (x, 4.7, .74)), (169 + i * 5, (x, 5.2, .85)),
                  (339 + i * 6, (x, 5.8, .72)), (488 + i * 4, (x, 6.1, .9))]
        u.sacode = [114 + i * 14, 386 + i * 12]

    luz((.88, .94, 1), -.55, -1.94, 2.35, 113, 2.1, (-.73, -.82, .24))
    cena(1, 168, [z, a, b], 'aberto', mundo=211, altura=.15,
         lente=49, deriva=13, aproxima=.20, desloc=.035)
    cena(169, 389, [a, b], 'inteiro', mundo=251, altura=.12,
         lente=68, deriva=9, aproxima=-.15, desloc=.06)
    cena(390, D, z, 'busto', mundo=334, altura=.23,
         lente=87, deriva=-5, aproxima=.065, desloc=.22)


def p_08k():
    lugar('escarpa', 'tarde', pedras=23,
          livre=lambda x, y: abs(x) > 3.05 or y > 3.2 or y < -2.4)
    vulcao()
    terracos(-1.27, .83, larg=1.05, n=3, alt_=.29, prof=.62)
    z = pinguim(esc=1.07, faixa=True,
                rota=[(1, -1.20, .04, 337),
                      (68, -1.20, .04, 320),
                      (133, -1.20, .04, 307),
                      (189, -1.20, .04, 328),
                      (255, -1.20, .04, 344),
                      (324, -1.20, .04, 329),
                      (395, -1.20, .04, 345),
                      (469, -1.20, .04, 355),
                      (546, -1.20, .04, 340)],
                faz=[('canta', 19, .94)])
    peixe(-.77, -.48, .28, 34, seco=True)
    peixe(-.49, -.60, .25, 78, seco=True)
    prato = (-.77, -.48, alt(-.77, -.48) + .115)
    poe_asa(z, lambda q: .10 + .41 * vai(q, 37, 93)
            - .37 * vai(q, 141, 211), lambda q: .17)
    _asa_alvo_esc11(z, 'R', prato, lambda q: vai(q, 45, 94) * (1 - vai(q, 145, 205)))
    garra(z)
    z.fecha = lambda q: .47 - .34 * vai(q, 39, 89) + .27 * vai(q, 149, 209)

    chefes = []
    familias = []
    for i, (x, momento) in enumerate(((-.35, 234), (.46, 307), (1.27, 380))):
        abrigo(x, 1.05, .37, 270, 'barro', False)
        t = 103 + 35 * i
        X = x + .19
        Y = -.345
        a = caranguejo(esc=.66, clara=True,
                       rota=[(1, X, .18, 210),
                             (44 + 8 * i, X, .18, 202),
                             (t, X, .18, 180),
                             (t + 55, X, -.092, 180),
                             (t + 106, X, Y, 180),
                             (momento - 7, X, Y, 218),
                             (momento + 32, X, Y, 255),
                             (momento + 78, X, Y, 272),
                             (momento + 118, X, Y, 254),
                             (momento + 151, X, Y, 270),
                             (546, X, Y, 270)],
                       faz=[('vira', momento - 25, .84)])
        a.olhe = [(1, z), (48 + i * 9, (-.77, -.48, .06)),
                  (105 + i * 13, z), (170 + i * 12, (-.49, -.60, .05)),
                  (momento - 14, z), (momento + 8, (X, Y, 2.8)),
                  (momento + 56, (X, Y, 3.5)), (momento + 90, (X, Y - .26, .18)),
                  (momento + 136, z)]
        a.olhe.sort(key=lambda p: p[0])
        if i == 0:
            a.olhe.extend([(433, (1.46, -.345, .28)), (497, z)])
        elif i == 1:
            a.olhe.append((519, z))
        a.sacode = [81 + i * 25]
        a.susto = [66 + i * 24]
        converte(a, 'chatgpt', 'gemini', momento)
        _pinca_esc11(a, lambda q, m=momento: 13 * vai(q, m - 34, m + 8)
                     + 30 * vai(q, m + 26, m + 67)
                     - 19 * vai(q, m + 106, m + 149))
        insignia = concha(0, 0, .105, 0, z=0, marca=(.96, .55, .065))
        insignia.scale = (1, .35, .38)
        segura(a, insignia, 'pinca_D_mao', (0, .025, .012), (75, 0, 0))
        for obj in [insignia] + list(insignia.children):
            cada(lambda q, obj=obj, m=momento: setattr(obj, 'hide_render', q < m + 70))
        chefes.append(a)

        parentes = []
        for j, dx in enumerate((-.19, .19)):
            xx = X + dx
            ini = 163 + 36 * i + 18 * j
            fim = ini + 136
            u = caranguejo(esc=.405, clara=True,
                           rota=[(1, xx, .568, 214),
                                 (ini - 63, xx, .568, 202),
                                 (ini, xx, .568, 180),
                                 (ini + 68, xx, .361, 180),
                                 (fim, xx, .154, 180),
                                 (fim + 49, xx, .154, 231),
                                 (fim + 86, xx, .154, 270),
                                 (546, xx, .154, 267)])
            u.olhe = [(1, a), (86 + 7 * i + 12 * j, z),
                      (158 + 16 * i + 11 * j, a),
                      (228 + 21 * i + 14 * j, (-.77, -.48, .08)),
                      (momento + 36 + 13 * j, a),
                      (momento + 92 + 14 * j, (xx, .10, 1.8)),
                      (momento + 132 + 12 * j, z)]
            u.olhe.sort(key=lambda p: p[0])
            u.susto = [momento + 22 + 14 * j]
            u.sacode = [momento + 102 + 15 * j]
            faixa_de(u, momento + 89 + j * 18)
            _pinca_esc11(u, lambda q, m=momento, j=j:
                         32 * vai(q, m + 53 + j * 18, m + 93 + j * 18)
                         - 17 * vai(q, m + 125 + j * 18, m + 165 + j * 18))
            parentes.append(u)
        familias.append(parentes)

    z.olhe = [(1, chefes[0]), (47, chefes[2]), (82, (-.77, -.48, .05)),
              (142, chefes[0]), (213, chefes[1]), (277, chefes[0]),
              (346, chefes[1]), (412, chefes[2]), (474, familias[2][0]),
              (530, chefes[0])]
    z.sacode = [164, 359, 492]
    _chao_faixa_esc11()
    luz((1, .82, .51), .41, -1.83, 1.72,
        lambda q: 85 + 67 * vai(q, 218, 433), 2.3, (.42, .02, .16))

    cena(1, 183, [z, chefes[0]], 'aberto', mundo=125, altura=2.35,
         lente=55, deriva=-18, aproxima=.22, desloc=.06)
    cena(184, 353, chefes[0], 'busto', mundo=302, altura=.49,
         lente=93, deriva=-12, aproxima=.17, desloc=.045)
    cena(354, D, [chefes[0], chefes[1], chefes[2]], 'aberto',
         mundo=251, altura=2.05, lente=55, deriva=19, aproxima=-.25, desloc=.02)


def p_09d():
    lugar('escarpa', 'tarde', pedras=20,
          livre=lambda x, y: math.hypot(x, y) > 5.55)
    vulcao()
    abrigo(-.12, .06, 4.12, 270, 'pedra', False)
    terracos(1.14, 1.22, larg=1.25, n=3, alt_=.31, prof=.61)
    fogo(-1.79, .92, .48, forca=37)
    fogo(1.92, .44, .34, forca=24)
    martelo = ferramenta('martelo', .54)
    martelo.location = (-1.40, .79, alt(-1.40, .79) + .045)
    martelo.rotation_euler = (0, 0, gr(-68))
    pedra(-1.84, 1.36, .58, 24, afunda=.38, achata=.6)

    multidao('caranguejo',
             [(-2.61, 1.18, 310), (-2.53, 1.87, 315),
              (-2.01, 2.22, 299), (-1.51, 2.44, 290),
              (-.97, 2.53, 276), (-.46, 2.52, 270),
              (.07, 2.61, 258), (-1.11, 1.82, 288),
              (-.57, 1.87, 271), (-.03, 1.77, 249),
              (2.32, 1.29, 224), (2.54, .89, 215)],
             esc=.48, moldes=3, clara=True)

    ave = pinguim(esc=1.08, faixa=True,
                  rota=[(1, .99, .035, 211),
                        (63, .99, .035, 201),
                        (128, .99, .035, 190),
                        (191, .99, .035, 183),
                        (244, .99, .035, 180),
                        (301, .99, .035, 180),
                        (344, .99, .035, 140),
                        (386, .99, .035, 83),
                        (430, .99, .035, 25),
                        (457, .99, .035, 0),
                        (516, .99, .035, 0),
                        (579, .99, .035, 0)],
                  faz=[('nega', 222, .94)])
    poe_asa(ave, lambda q: .11 + .12 * vai(q, 92, 151)
            + .40 * vai(q, 206, 265) - .47 * vai(q, 303, 362)
            - .07 * vai(q, 418, 464),
            lambda q: .11 + .14 * vai(q, 225, 270) - .17 * vai(q, 311, 367))
    ave.fecha = lambda q: .44 - .35 * vai(q, 220, 251) + .29 * vai(q, 305, 352)

    fila = []
    conchas = []
    dados = ((-2.24, .47, (.78, .21, .09)),
             (-1.44, .25, (.12, .35, .65)),
             (-.64, .03, (.63, .12, .30)))
    for i, (x, y, cor) in enumerate(dados):
        espera = (2 - i) * 15
        chega = 188 + espera
        recua = 288 + espera
        volta = 357 + espera
        X = x + .94
        z = caranguejo(esc=.68, clara=True,
                       rota=[(1, x, y, 270),
                             (4 + espera, x, y, 270),
                             (65 + espera, x + .31, y, 270),
                             (127 + espera, x + .63, y, 270),
                             (chega, X, y, 270),
                             (recua, X, y, 270),
                             (recua + 27, X - .135, y, 270),
                             (volta, X - .135, y, 270),
                             (volta + 61, X - .445, y, 270),
                             (volta + 124, X - .765, y, 270),
                             (volta + 159, x, y, 270),
                             (579, x, y, 270)],
                       faz=[('vira', 137 + espera, .82),
                            ('vira', 322 + espera, .78)])
        z.olhe = [(1, ave), (45 + espera, (x + .47, y - .21, .24)),
                  (108 + espera, ave), (161 + espera, (X + .24, y - .18, .34)),
                  (220 + espera, ave), (282 + espera, (X + .24, y - .18, .34)),
                  (337 + espera, ave), (405 + espera, (X - .8, y, .23)),
                  (474 + espera, (x, y - .2, .22)), (542 + espera, ave)]
        z.susto = [287 + espera]
        z.sacode = [102 + espera, 348 + espera, 506 + espera]
        z.vida = .94
        _pinca_esc11(z, lambda q, e=espera:
                     12 * vai(q, 58 + e, 105 + e)
                     + 29 * vai(q, 127 + e, 191 + e)
                     - 18 * vai(q, 275 + e, 311 + e)
                     - 20 * vai(q, 330 + e, 385 + e)
                     + 8 * vai(q, 454 + e, 499 + e)
                     - 7 * vai(q, 516 + e, 564 + e))
        o = concha(0, 0, .105, 22 + i * 47, z=0, marca=cor)
        segura(z, o, 'pinca_E_mao', (0, .055, .022))
        PRESOS.append(lambda q, o=o, i=i, e=espera:
                      setattr(o, 'rotation_quaternion',
                              Euler((.28 + .23 * vai(q, 129 + e, 188 + e)
                                     - .25 * vai(q, 305 + e, 357 + e),
                                     -.09, gr(22 + i * 47))).to_quaternion()))
        fila.append(z)
        conchas.append(o)

    artesao = fila[2]
    aprendiz = fila[1]
    fila[0].olhe = [(1, aprendiz), (70, artesao), (131, aprendiz),
                    (202, ave), (271, artesao), (331, aprendiz),
                    (393, artesao), (467, (-2.24, .26, .14)),
                    (534, aprendiz)]
    aprendiz.olhe = [(1, artesao), (64, (-1.22, .06, .24)),
                      (121, artesao), (188, ave), (245, artesao),
                      (305, ave), (368, fila[0]), (432, artesao),
                      (499, (-1.5, .12, .15)), (563, fila[0])]
    ave.olhe = [(1, fila[0]), (52, aprendiz), (115, artesao),
                (177, (.52, -.17, .33)), (235, artesao),
                (270, (.51, -.18, .30)), (316, (.33, -.20, .24)),
                (365, (1.03, 2.42, .96)), (426, (3.24, .72, 1.03)),
                (467, (3.62, .035, .87)), (526, (3.62, .035, .85)),
                (569, (3.62, .035, .91))]
    ave.sacode = [205, 329, 486]
    ave.vida = .66
    facho('chatgpt', aprendiz, 1, 113, forte=.77, raio=.35)

    _asa_alvo_esc11(ave, 'L',
                    lambda q: conchas[2].location.copy() + Vector((.058, .018, .062)),
                    lambda q: vai(q, 213, 265) * (1 - vai(q, 309, 350)))
    garra(ave)
    luz((1, .70, .43), -.84, -1.55, 1.82, 64, 1.8, (0, -.18, .26))
    luz((.72, .79, .92), .37, -3.32, 1.33, 39, 1.5, (.38, .07, .44))

    cena(1, 204, [fila[0], artesao, ave], 'aberto', mundo=272,
         altura=.73, lente=45, deriva=-7, aproxima=.24, desloc=.02, f=5.6)
    cena(205, 363, ave, 'busto', mundo=232, altura=.29,
         lente=73, deriva=13, aproxima=-.14, desloc=.19, f=5.6)
    cena(364, D, [fila[0], aprendiz, artesao], 'inteiro', mundo=265,
         altura=.24, lente=63, deriva=12, aproxima=-.16, desloc=.08, f=5.6)
