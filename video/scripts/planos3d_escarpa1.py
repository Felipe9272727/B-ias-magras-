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

# --- redirigido na 3 (esc10)
def _bloco_v3esc10(x, y, z, largura, fundo, altura, mt, sem, giro=0, irregular=.06):
    g = random.Random(sem)
    contorno = [
        (-.50, -.31), (-.39, -.48), (-.15, -.50),
        (.19, -.50), (.41, -.46), (.50, -.29),
        (.50, .27), (.39, .46), (.13, .50),
        (-.21, .49), (-.42, .43), (-.50, .24)
    ]
    n = len(contorno)
    V, F = [], []
    perfil = [(0, .84), (.12, .98), (.68, 1), (.91, .96), (1, .83)]
    desvios = [(g.uniform(-irregular, irregular),
                g.uniform(-irregular, irregular)) for _ in contorno]
    for j, (h, r) in enumerate(perfil):
        for i, (u, v) in enumerate(contorno):
            dx, dy = desvios[i]
            k = 0 if j == 4 else g.uniform(-.012, .012)
            V.append(((u + dx * .35 + k) * largura * r,
                      (v + dy * .35 - k) * fundo * r,
                      (h + (g.uniform(-.035, .035) if 0 < j < 4 else 0)) * altura))
    for j in range(len(perfil) - 1):
        for i in range(n):
            a = j * n + i
            b = j * n + (i + 1) % n
            F.append((a, b, b + n, a + n))
    F.append(tuple(range(n - 1, -1, -1)))
    F.append(tuple(range(4 * n, 5 * n)))
    o = malha_('pedra_lavrada', V, F, mt, False)
    o.location = (x, y, z)
    o.rotation_euler.z = gr(giro)
    m = o.modifiers.new('arestas_gastas', 'BEVEL')
    m.width = min(largura, fundo, altura) * .038
    m.segments = 3
    return o


def _ninho_v3esc10(x, y):
    h = alt(x, y)
    g = random.Random(714)
    mt = liso('basalto_ninho', (.024, .028, .035), (.105, .087, .076), .86, 24)
    mt2 = liso('seixos_ninho', (.068, .053, .048), (.19, .16, .125), .73, 33)
    V, F = [], []
    n = 64
    for j, (r, a) in enumerate(((.015, .038), (.19, .041), (.292, .057),
                                (.349, .115), (.401, .085), (.425, -.045))):
        for i in range(n):
            w = i * math.tau / n
            d = r * (1 + .035 * math.sin(5 * w) + .023 * math.cos(9 * w))
            V.append((d * math.cos(w), .89 * d * math.sin(w),
                      a + (.004 * math.sin(7 * w) if j > 1 else 0)))
    for j in range(5):
        for i in range(n):
            a = j * n + i
            b = j * n + (i + 1) % n
            F.append((a, a + n, b + n, b))
    F.append(tuple(range(n)))
    o = malha_('leito_escuro_do_ninho', V, F, mt)
    o.location = (x, y, h)
    for j in range(2):
        for i in range(21):
            w = math.tau * (i + .48 * j) / 21
            r = .363 - j * .030 + g.uniform(-.012, .012)
            _bloco_v3esc10(
                x + r * math.cos(w), y + .89 * r * math.sin(w),
                h + .010 + j * .044,
                g.uniform(.115, .148), g.uniform(.078, .101),
                g.uniform(.056, .084), mt if (i + j) % 3 else mt2,
                7100 + j * 31 + i, math.degrees(w) + 90, .09
            )
    ovo = liso('marfim_dos_ovos', (.70, .67, .55), (.98, .95, .82), .38, 48)
    for dx, dy, ang in ((-.108, .016, -19), (.107, -.014, 23)):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=48, ring_count=28, radius=1,
            location=(x + dx, y + dy, h + .124)
        )
        o = bpy.context.object
        o.name = 'ovo_de_ruti'
        o.scale = (.085, .119, .083)
        o.rotation_euler = (gr(6), gr(-4), gr(ang))
        o.data.materials.append(ovo)
        bpy.ops.object.shade_smooth()
    return h


def _voo_v3esc10(z):
    anterior = getattr(z, 'livre', None)

    def freio_v3esc10(q):
        return (vai(q, 105, 192) * (1 - vai(q, 238, 285))
                + vai(q, 326, 391) * (1 - vai(q, 429, 475))
                + vai(q, 477, 512) * (1 - vai(q, 531, 584)))

    def batida_v3esc10(q):
        t = q / FPS
        return math.sin(13.8 * t + .62 * math.sin(3.2 * t))

    def corpo_v3esc10(s, q):
        if anterior:
            anterior(s, q)
        k = freio_v3esc10(q)
        v = batida_v3esc10(q)
        s.inclina = .68 - .34 * k + .035 * v
        _gira(s, 'tronco', (1, 0, 0), 11 - 17 * k + 3 * v)
        _gira(s, 'pescoco_1', (1, 0, 0), 12 + 7 * k - 2 * v)
        _gira(s, 'pescoco_2', (1, 0, 0), -6 + 5 * k)
        for osso in s.arm.pose.bones:
            nome = osso.name.lower()
            if nome.startswith(('coxa', 'perna_1', 'femur')):
                _gira(s, osso.name, (1, 0, 0), -24 + 44 * k)
            elif nome.startswith(('canela', 'perna_2', 'tibia')):
                _gira(s, osso.name, (1, 0, 0), 25 - 42 * k)

    z.livre = corpo_v3esc10

    def ponta_v3esc10(q, sinal):
        x, y, g, *h = z.onde(q)
        a = h[0] if h else alt(x, y)
        k = freio_v3esc10(q)
        v = batida_v3esc10(q)
        lateral = z.esc * (.72 - .075 * v * v)
        frente = z.esc * (-.115 + .15 * k + .045 * v)
        return Vector((
            x + frente * math.cos(g) + sinal * lateral * math.sin(g),
            y + frente * math.sin(g) - sinal * lateral * math.cos(g),
            a + z.esc * (.535 + .26 * v + .065 * k)
        ))

    for lado, sinal in (('R', 1), ('L', -1)):
        _asa_alvo_esc11(z, lado, lambda q, s=sinal: ponta_v3esc10(q, s),
                        lambda q: 1.)
    garra(z, esc=.72)
    z.fecha = lambda q: .63 - .42 * freio_v3esc10(q)


def _canto_v3esc10(z):
    anterior = getattr(z, 'livre', None)
    nomes = [o.name for o in z.arm.pose.bones]
    mandibula = next((n for n in nomes if any(
        p in n.lower() for p in ('mandib', 'jaw', 'bico_inf', 'bico_baixo', 'lower_beak')
    )), None)

    def abertura_v3esc10(q):
        k = 0.
        for a, b, c, d in ((12, 34, 96, 126), (142, 169, 219, 246),
                            (255, 278, 315, 345), (363, 385, 410, 432)):
            k = max(k, vai(q, a, b) * (1 - vai(q, c, d)))
        return k * (.92 + .08 * math.sin(q * .25))

    def canta_v3esc10(s, q):
        if anterior:
            anterior(s, q)
        k = abertura_v3esc10(q)
        _gira(s, 'pescoco_1', (1, 0, 0), -9 * k)
        _gira(s, 'pescoco_2', (1, 0, 0), -7 * k)
        _gira(s, 'cabeca', (1, 0, 0), -6 * k)
        if mandibula:
            _gira(s, mandibula, (1, 0, 0), 23 * k)

    z.livre = canta_v3esc10
    if mandibula:
        return
    cabeca = z.arm.data.bones.get('cabeca')
    if cabeca is None:
        return
    for o in z.mal:
        if o.type != 'MESH' or o.name.lower().startswith(('pena', 'garra')):
            continue
        grupo = o.vertex_groups.get('cabeca')
        if grupo is None:
            continue
        W = z.arm.matrix_world.inverted() @ o.matrix_world
        pontos = []
        for v in o.data.vertices:
            if any(g.group == grupo.index and g.weight > .55 for g in v.groups):
                pontos.append((v.index, W @ v.co))
        if len(pontos) < 12:
            continue
        ymin = min(p.y for i, p in pontos)
        ymax = max(p.y for i, p in pontos)
        comprimento = ymax - ymin
        if comprimento < .025:
            continue
        frente = [(i, p) for i, p in pontos if p.y < ymin + .115 * comprimento]
        if len(frente) < 3:
            continue
        meio = sum(p.z for i, p in frente) / len(frente)
        inicio = ymin + .32 * comprimento
        deslocamentos = []
        for i, p in pontos:
            if p.y > inicio or p.z > meio + .008 * comprimento:
                continue
            u = s01((inicio - p.y) / (.24 * comprimento))
            v = s01((meio + .01 * comprimento - p.z) / (.045 * comprimento))
            if u * v <= .001:
                continue
            delta = Vector((0, .025 * comprimento * u * v,
                            -.135 * comprimento * u * v))
            deslocamentos.append((i, W.inverted().to_3x3() @ delta))
        if not deslocamentos:
            continue
        o.data = o.data.copy()
        if not o.data.shape_keys:
            o.shape_key_add(name='Basis', from_mix=False)
        chave = o.shape_key_add(name='canto_de_veni', from_mix=False)
        for i, delta in deslocamentos:
            chave.data[i].co += delta
        cada(lambda q, chave=chave: setattr(chave, 'value', abertura_v3esc10(q)))


def _pena_oca_v3esc10(z, lado, inicio):
    haste = liso('queratina_oca', (.46, .34, .19), (.89, .80, .58), .32, 55, 0, .18)
    interior = liso('interior_da_pena', (.014, .009, .006), (.085, .055, .025), .82, 31)
    barba = liso('barbas_de_deserto', (.085, .064, .039), (.40, .31, .19), .49, 70)
    borda = liso('borda_da_pena', (.56, .45, .28), (.95, .86, .64), .39, 64)
    raiz = bpy.data.objects.new('pena_ventilada', None)
    sc.collection.objects.link(raiz)
    n = 32
    V, F = [], []
    aneis = ((0, .013), (.085, .015), (.19, .017), (.272, .019),
             (.293, .022), (.299, .020), (.299, .0145),
             (.282, .014), (.235, .012), (.17, .009))
    for y, r in aneis:
        for i in range(n):
            w = math.tau * i / n
            V.append((r * math.cos(w), y, .042 * y * y + r * math.sin(w)))
    for j in range(len(aneis) - 1):
        for i in range(n):
            a = j * n + i
            b = j * n + (i + 1) % n
            F.append((a, a + n, b + n, b))
    F.append(tuple(range(9 * n, 10 * n)))
    o = malha_('calamo_aberto', V, F, haste)
    o.data.materials.append(interior)
    o.data.materials.append(borda)
    for p in o.data.polygons:
        if 5 * n <= p.index < 6 * n:
            p.material_index = 2
        elif p.index >= 6 * n:
            p.material_index = 1
    o.parent = raiz

    for sinal in (-1, 1):
        V, F = [], []
        for i in range(48):
            u = i / 47
            y = .008 + .241 * u
            largura = (.024 + .059 * math.sin(math.pi * u) ** .68) * (1 - .67 * u ** 5)
            comprimento = .018 + .028 * math.sin(math.pi * u)
            base = len(V)
            for j in range(6):
                t = j / 5
                x = sinal * (.009 + largura * t)
                Y = y + comprimento * t + .007 * t * t
                Z = .009 * math.sin(t * 2.7) + .006 * u + .0015 * math.sin(i * .87)
                V.extend(((x, Y, Z), (x, Y + .0049 * (1 - .60 * t), Z + .0008)))
            for j in range(5):
                a = base + j * 2
                F.append((a, a + 2, a + 3, a + 1))
        o = malha_('barbas_finas', V, F, barba)
        o.parent = raiz

    bo = z.arm.data.bones
    comprimento = (bo['asa_2.' + lado].head_local -
                   bo['asa_1.' + lado].head_local).length * 1.15 * .94

    def ventila_v3esc10(q):
        W = z.arm.matrix_world @ z.arm.pose.bones['asa_2.' + lado].matrix
        p = W @ Vector((0, comprimento * .76, 0))
        k = vai(q, inicio, inicio + 65)
        aberto = vai(q, inicio + 34, inicio + 100)
        ang = gr(-75 + 12 * aberto + 3.5 * math.sin(q * .105) * aberto)
        d = Vector((math.cos(ang), math.sin(ang),
                    -.21 + .24 * aberto + .065 * math.sin(q * .12)))
        raiz.location = p
        raiz.rotation_mode = 'QUATERNION'
        raiz.rotation_quaternion = d.normalized().to_track_quat('Y', 'Z')
        e = .001 + .999 * k
        raiz.scale = (e, e, e)
        raiz.hide_render = k < .005
        for filho in raiz.children:
            filho.hide_render = k < .005

    PRESOS.append(ventila_v3esc10)
    return raiz


def _fronteira_v3esc10():
    M = bpy.data.materials.get('chao')
    if not M or not M.use_nodes:
        return
    nt = M.node_tree
    b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b:
        return
    geo = no(nt, 'ShaderNodeNewGeometry')
    sep = no(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs[0])
    y = sep.outputs['Y']
    d = conta(nt, 'ADD', y, ruido(nt, 2.7, 5, -.18, .18))
    k = faixa_(nt, d, .17, -.42)
    areia_ = mistura(nt, ruido(nt, 17, 6, .12, .86),
                     (.30, .165, .073), (.67, .465, .253))
    co = cor_de(nt, b)
    nt.links.new(mistura(nt, k, co, areia_), b.inputs['Base Color'])


def _muralha_v3esc10():
    lugar('escarpa', sobe=(.48, 1.36, 3.52), pedras=26,
          livre=lambda x, y: abs(x) > 5.5 or y < -4.4 or y > 7.5)
    vulcao()
    _fronteira_v3esc10()
    g = random.Random(841)
    m = [
        liso('granito_da_divisa', (.081, .073, .065), (.235, .208, .18), .79, 19),
        liso('granito_ferroso', (.095, .068, .048), (.28, .208, .151), .81, 26),
        liso('xisto_da_divisa', (.052, .057, .064), (.173, .165, .155), .76, 30)
    ]
    mt = liso('miolo_do_paredao', (.043, .041, .039), (.125, .115, .104), .92, 14)
    alturas = (.55, 1.10, 1.68)
    for k, h in enumerate(alturas):
        inicio = .045 + 1.10 * k
        largura = 6.70 - .30 * k
        fundo = 3.82 - 1.10 * k
        base = -.34 if k == 0 else alturas[k - 1] - .085
        _bloco_v3esc10(0, inicio + fundo * .5 + .09, base, largura, fundo,
                        h - base - .036, mt, 800 + k, irregular=.012)
        for j in range(3):
            z0 = (h - .59) + j * .192
            x = -largura * .5 - (.15 if j % 2 else 0)
            i = 0
            while x < largura * .5:
                w = g.uniform(.39, .69)
                if x + w > largura * .5 + .24:
                    w = largura * .5 + .24 - x
                if w < .13:
                    break
                _bloco_v3esc10(
                    x + w * .5, inicio + .152 + g.uniform(-.018, .018),
                    z0, w + .042, .345 + g.uniform(-.022, .024),
                    .222, m[(i + j + k) % 3],
                    9000 + k * 300 + j * 73 + i, g.uniform(-2.4, 2.4), .035
                )
                x += w
                i += 1
        for j in range(2):
            x = -largura * .5
            i = 0
            while x < largura * .5 - .05:
                w = min(g.uniform(.56, .96), largura * .5 - x)
                _bloco_v3esc10(
                    x + w * .5, inicio + .294 + .55 * j,
                    h - .115, w + .055, .608, .115, m[(i + 2 * j + k) % 3],
                    12000 + 200 * k + 40 * j + i, irregular=.015
                )
                x += w
                i += 1
    for lado in (-1, 1):
        for j in range(4):
            for i in range(3):
                x = lado * (3.52 + .59 * i + .09 * j)
                y = .57 + j * .85 + g.uniform(-.12, .12)
                h = .86 + .47 * j + .24 * i + g.uniform(-.10, .16)
                _bloco_v3esc10(x, y, -.26, g.uniform(.98, 1.25),
                                g.uniform(1.10, 1.55), h + .26,
                                m[(i + j) % 3], 15900 + 120 * lado + j * 5 + i,
                                g.uniform(-13, 13), .14)
    _bloco_v3esc10(-.29, .012, .417, .38, .24, .133,
                    m[2], 18811, -2, .025)
    _bloco_v3esc10(-.29, -.043, .545, .29, .099, .047,
                    m[1], 18812, 1, .025)
    return alturas


def _garra_rocha_v3esc10(z):
    queratina = liso('unha_curva', (.016, .013, .010), (.145, .105, .068), .31, 48, 0, .27)
    pele = liso('dedos_fortes', (.17, .092, .037), (.44, .246, .093), .47, 35)
    n, segmentos = 12, 24
    bo = z.arm.data.bones
    L = (bo['asa_2.R'].head_local - bo['asa_1.R'].head_local).length * 1.15 * .94
    for j in (-1, 0, 1):
        V = [(0, 0, 0)] * ((segmentos + 1) * n)
        F = [(a * n + i, a * n + (i + 1) % n,
              (a + 1) * n + (i + 1) % n, (a + 1) * n + i)
             for a in range(segmentos) for i in range(n)]
        F.extend((tuple(range(n - 1, -1, -1)),
                  tuple(range(segmentos * n, (segmentos + 1) * n))))
        o = malha_('dedo_e_unha_curva', V, F, pele)
        o.data.materials.append(queratina)
        for p in o.data.polygons:
            if p.index >= 11 * n:
                p.material_index = 1

        def curva_v3esc10(q, o=o, j=j):
            W = z.arm.matrix_world @ z.arm.pose.bones['asa_2.R'].matrix
            raiz = W @ Vector((j * .014, L * .95, 0))
            k = vai(q, 157, 201) * (1 - vai(q, 282, 337))
            trava = vai(q, 199, 229) * (1 - vai(q, 270, 308))
            x, y, ang, *h = z.onde(q)
            frente = Vector((math.cos(ang), math.sin(ang), 0))
            lateral = Vector((math.sin(ang), -math.cos(ang), 0))
            cima = Vector((0, 0, 1))
            A = raiz
            B = raiz + frente * .062 + lateral * (.014 * j) + cima * .027
            C = raiz + frente * .117 + lateral * (.024 * j) + cima * (.041 - .023 * z.fecha(q))
            E = raiz + frente * .143 + lateral * (.027 * j) - cima * (.027 + .048 * z.fecha(q))
            B = B.lerp(Vector((-.29 + j * .036, -.103, .641)), k)
            C = C.lerp(Vector((-.29 + j * .047, .015, .664 - .013 * trava)), k)
            E = E.lerp(Vector((-.29 + j * .046, .036, .630 - .072 * trava)), k)
            pts = []
            for a in range(segmentos + 1):
                u = a / segmentos
                v = 1 - u
                p = A * v ** 3 + B * (3 * v * v * u) + C * (3 * v * u * u) + E * u ** 3
                d = ((B - A) * (3 * v * v) + (C - B) * (6 * v * u)
                     + (E - C) * (3 * u * u)).normalized()
                normal = d.cross(lateral)
                if normal.length < .0001:
                    normal = d.cross(cima)
                normal.normalize()
                largura = normal.cross(d).normalized()
                r = (.0175 - .004 * u) * (1 - .96 * s01((u - .48) / .52) ** 1.45)
                for i in range(n):
                    w = math.tau * i / n
                    pts.append(tuple(p + largura * (r * math.cos(w))
                                     + normal * (.84 * r * math.sin(w))))
            o.data.vertices.foreach_set('co', np.array(pts, np.float32).ravel())
            o.data.update()

        PRESOS.append(curva_v3esc10)


def p_01c3():
    lugar('escarpa', 'neve', pedras=34,
          livre=lambda x, y: abs(x) > 3.4 or y < -2.65 or y > 3.1)
    vulcao()

    ponta = pinguim(esc=1.07, penas_=False, rota=[
        (1, 0, -.39, 320), (42, 0, -.39, 349),
        (83, 0, -.39, 314), (119, 0, -.39, 284),
        (148, 0, -.39, 236), (181, 0, -.39, 269),
        (242, 0, -.78, 270), (D, 0, -1.17, 270)
    ])
    esq = pinguim(esc=1.01, penas_=False, rota=[
        (1, -1.18, -.10, 341), (48, -1.18, -.10, 15),
        (89, -1.18, -.10, 328), (124, -1.18, -.10, 264),
        (157, -1.18, -.10, 192),
        (228, -1.60, -.19, 192), (D, -2.04, -.285, 192)
    ])
    dir_ = pinguim(esc=1.03, penas_=False, rota=[
        (1, 1.18, -.10, 199), (43, 1.18, -.10, 166),
        (90, 1.18, -.10, 210), (134, 1.18, -.10, 263),
        (176, 1.18, -.10, 348),
        (239, 1.56, -.18, 348), (D, 1.95, -.263, 348)
    ])
    fundo_e = pinguim(esc=.96, penas_=False, rota=[
        (1, -.61, .69, 299), (51, -.61, .69, 264),
        (92, -.61, .69, 311), (127, -.61, .69, 224),
        (161, -.61, .69, 133),
        (230, -.88, .98, 133), (D, -1.17, 1.29, 133)
    ])
    fundo_d = pinguim(esc=1.02, penas_=False, rota=[
        (1, .61, .69, 239), (46, .61, .69, 208),
        (97, .61, .69, 262), (145, .61, .69, 169),
        (187, .61, .69, 54),
        (246, .82, .982, 54), (D, 1.025, 1.264, 54)
    ])
    ultimo = pinguim(esc=.92, penas_=False, rota=[
        (1, -1.82, .78, 329), (58, -1.82, .78, 356),
        (105, -1.82, .78, 304), (141, -1.82, .78, 225),
        (174, -1.82, .78, 150),
        (239, -2.13, .96, 150), (D, -2.436, 1.137, 150)
    ])

    facho('gemini', ponta, 1, 126, forte=2.65, raio=.91)
    ponta.frio = .73
    ponta.susto = [126, 182]
    ponta.sacode = [61, 155, 247]
    ponta.olhe = [
        (1, (0, -.39, 3.6)), (39, dir_), (74, (-.12, -.34, 2.8)),
        (112, (0, -.39, 4.9)), (137, esq), (164, dir_),
        (195, (0, -.39, 3.8)), (231, (-1.8, -.20, .84)),
        (274, (.45, -1.85, .18))
    ]
    estado(ponta, 'medo', 127, 262, .68)
    tomba(ponta, [(1, 0), (41, -5), (78, 3), (122, 0),
                  (140, -12), (167, -4), (192, 6), (231, 0),
                  (269, -5), (D, -2)])

    esq.olhe = [(1, ponta), (44, (0, -.39, 2.7)), (86, fundo_e),
                (116, ponta), (144, (0, -.39, 4.2)), (179, ultimo),
                (219, (-2.7, -.30, .25)), (267, None)]
    dir_.olhe = [(1, ponta), (53, fundo_d), (93, ponta),
                 (132, (0, -.39, 3.4)), (159, esq), (194, ponta),
                 (232, (2.8, -.45, .3)), (283, None)]
    fundo_e.olhe = [(1, esq), (37, ponta), (86, (0, -.39, 3.3)),
                    (123, ponta), (153, ultimo), (197, fundo_d),
                    (246, (-1.9, 2.3, .3)), (289, None)]
    fundo_d.olhe = [(1, ponta), (44, dir_), (83, ponta),
                    (119, (0, -.39, 3.1)), (159, fundo_e), (198, dir_),
                    (242, (1.5, 2.45, .12)), (286, None)]
    ultimo.olhe = [(1, fundo_e), (49, ponta), (92, esq),
                   (136, (0, -.39, 3.1)), (166, fundo_e),
                   (214, (-2.75, 1.3, .1)), (270, None)]
    for z, t, sinal in ((esq, 143, -1), (fundo_e, 150, 1),
                        (dir_, 162, 1), (ultimo, 169, -1), (fundo_d, 180, 1)):
        z.frio = .58
        z.susto = [t]
        z.sacode = [t - 84, t + 39, t + 109]
        estado(z, 'medo', t, t + 94, .49)
        tomba(z, [(1, 0), (t - 82, 4 * sinal), (t - 36, 0),
                  (t, 0), (t + 18, 9 * sinal), (t + 54, 2 * sinal),
                  (t + 93, -4 * sinal), (D, 0)])

    cena(1, 151, (0, .06, .90, 1.20), 'aberto',
         mundo=_lado_sol_esc11(262, 278), altura=.54, lente=55,
         deriva=5, aproxima=.14, desloc=0, f=7.1)
    cena(152, D, (-.19, .06, .40, 2.72), 'inteiro',
         mundo=_lado_sol_esc11(225, 315), altura=2.15, lente=52,
         deriva=-14, aproxima=-.24, desloc=0, f=9)


def p_04i():
    lugar('escarpa', 'neve', pedras=27,
          livre=lambda x, y: abs(x) > 3.4 or y > 3.6 or y < -2.7)
    vulcao()
    h = _ninho_v3esc10(0, -.15)
    ovos = (0, -.15, .125)

    irmao = pinguim(esc=1.09, penas_=False, rota=[
        (1, -1.12, .43, 334), (50, -1.12, .43, 300),
        (99, -1.12, .43, 251), (133, -1.12, .43, 200),
        (190, -1.47, .303, 200), (239, -1.47, .303, 264),
        (289, -1.47, .303, 321), (343, -1.47, .303, 349),
        (394, -1.47, .303, 312), (435, -1.47, .303, 248),
        (493, -1.47, .303, 289), (551, -1.47, .303, 336),
        (605, -1.47, .303, 316), (D, -1.47, .303, 345)
    ], faz=[('nega', 195, .91), ('nega', 393, .84)])
    outro = pinguim(esc=1.04, penas_=False, rota=[
        (1, 1.14, .53, 208), (57, 1.14, .53, 246),
        (112, 1.14, .53, 200), (160, 1.14, .53, 284),
        (201, 1.14, .53, 338), (254, 1.447, .406, 338),
        (306, 1.447, .406, 267), (365, 1.447, .406, 208),
        (412, 1.447, .406, 235), (470, 1.447, .406, 279),
        (524, 1.447, .406, 225), (580, 1.447, .406, 183),
        (D, 1.447, .406, 212)
    ], faz=[('nega', 270, .90), ('nega', 420, .87)])
    garra(irmao, esc=.74)
    garra(outro, esc=.74)

    ruti = pinguim(esc=1.13, penas_=False, rota=[
        (1, -.22, .44, 281, h + 1.19),
        (43, -.17, .28, 286, h + 1.05),
        (79, -.10, .127, 290, h + .83),
        (118, -.041, -.024, 279, h + .64),
        (158, 0, -.134, 270, h + .48),
        (190, .008, -.15, 259, h + .349),
        (212, .008, -.15, 247, h + .322),
        (233, .006, -.15, 234, h + .39),
        (263, .026, -.127, 246, h + .69),
        (293, .067, -.085, 277, h + .81),
        (324, .081, -.092, 303, h + .68),
        (357, .052, -.134, 298, h + .526),
        (391, .018, -.15, 286, h + .369),
        (414, .01, -.15, 300, h + .33),
        (437, .032, -.13, 318, h + .51),
        (465, .058, -.088, 295, h + .68),
        (493, .024, -.123, 267, h + .48),
        (516, 0, -.15, 246, h + .37),
        (534, -.018, -.13, 218, h + .46),
        (558, -.061, -.063, 170, h + .72),
        (584, -.132, .093, 126, h + .91),
        (613, -.196, .329, 106, h + 1.12),
        (D, -.25, .63, 100, h + 1.29)
    ])
    _voo_v3esc10(ruti)
    estado(ruti, 'medo', 118, 596, .82)
    ruti.frio = .28
    ruti.susto = [217, 414, 529]
    ruti.sacode = [88, 276, 363, 465, 573]
    ruti.olhe = [
        (1, ovos), (42, irmao), (81, ovos), (126, irmao),
        (163, ovos), (195, ovos), (216, irmao), (251, ovos),
        (289, outro), (327, ovos), (363, outro), (390, ovos),
        (410, outro), (445, irmao), (474, ovos), (506, ovos),
        (529, irmao), (553, ovos), (586, ovos), (621, None)
    ]
    tomba(ruti, [(1, -7), (43, 4), (88, -5), (133, 2),
                 (187, 0), (218, -11), (252, -4), (294, 6),
                 (345, 2), (399, 0), (422, 12), (453, 3),
                 (498, -3), (530, -13), (567, -5), (606, 5), (D, 1)])

    irmao.olhe = [
        (1, ruti), (47, ovos), (86, ruti), (125, ovos),
        (157, ruti), (194, ruti), (225, (-1.6, -.45, .1)),
        (263, ovos), (305, outro), (349, ruti), (390, ovos),
        (417, (-1.68, -.35, .08)), (461, ruti), (505, ovos),
        (549, ruti), (597, ovos), (630, ruti)
    ]
    outro.olhe = [
        (1, ovos), (55, ruti), (96, irmao), (143, ruti),
        (180, ovos), (221, irmao), (256, ruti), (291, ovos),
        (337, ruti), (380, ovos), (405, ruti),
        (439, (1.7, -.30, .06)), (481, irmao), (521, ruti),
        (564, ovos), (607, ruti)
    ]
    for z, t, sinal in ((irmao, 136, -1), (outro, 160, 1)):
        z.frio = .43
        z.susto = [t, 239 + (t - 136), 435 + (t - 136), 549 + (t - 136)]
        z.sacode = [68 + t - 136, 214 + t - 136, 348 + t - 136, 505 + t - 136, 605 + t - 136]
        estado(z, 'medo', t, 573, .52)
        tomba(z, [(1, 0), (t - 66, 3 * sinal), (t, 0),
                  (t + 19, 9 * sinal), (t + 67, 3 * sinal),
                  (t + 122, -3 * sinal), (t + 180, 5 * sinal),
                  (t + 239, 0), (t + 290, 8 * sinal),
                  (t + 345, 2 * sinal), (t + 409, -4 * sinal),
                  (t + 457, 1 * sinal), (D, 0)])

    for i, (x, y, g, e) in enumerate((
        (-2.12, 1.57, 326, .92), (-.68, 2.12, 285, .96),
        (.83, 2.28, 249, .89), (2.18, 1.64, 219, .95)
    )):
        t = 12 * i
        z = pinguim(esc=e, penas_=False, rota=[
            (1, x, y, g), (64 + t, x, y, g - 18),
            (127 + t, x, y, g + 7), (192 + t, x, y, g + 29),
            (258 + t, x, y, g - 13), (328 + t, x, y, g + 8),
            (393 + t, x, y, g - 21), (463 + t, x, y, g + 11),
            (533 + t, x, y, g - 16), (600 + t, x, y, g + 8)
        ])
        z.olhe = [(1, ruti), (73 + t, ovos), (142 + t, irmao),
                  (216 + t, ruti), (291 + t, ovos), (366 + t, outro),
                  (438 + t, ruti), (511 + t, ovos), (582 + t, ruti)]
        z.susto = [154 + t, 432 + t]
        z.sacode = [96 + t, 273 + t, 484 + t]
        z.frio = .36
        estado(z, 'medo', 155 + t, 566, .32)

    luz((1, .89, .70), -.65, -.86, 1.48, 48, 1.35, (0, -.15, h + .12))
    luz((.74, .84, 1), 1.72, .80, 3.15, 91, 2.4, (0, -.15, h + 1.14))

    cena(1, 158, ruti, 'aberto',
         mundo=_lado_sol_esc11(254, 286), altura=.28, lente=52,
         deriva=-7, aproxima=.09, desloc=.015, f=7.1)
    cena(159, 317, (0, -.15, .266, .70), 'inteiro',
         mundo=238, altura=.83, lente=87, deriva=9,
         aproxima=.13, desloc=0, f=6.3)
    cena(318, 475, ruti, 'busto',
         mundo=332, altura=1.24, lente=91, deriva=-10,
         aproxima=.08, desloc=.09, f=5.6)
    cena(476, D, ruti, 'aberto',
         mundo=213, altura=.15, lente=66, deriva=12,
         aproxima=-.14, desloc=.025, f=8)


def p_05f():
    lugar('praia', sobe=(2.1, 1.8, 3.5), pedras=28,
          livre=lambda x, y: abs(x) > 3.65 or y > 4.5 or y < -2.8)
    vulcao()
    pedra(1.04, 1.40, 1.05, 28, afunda=.32)
    pedra(-1.37, 1.32, .54, 75, afunda=.35)
    pedra(1.84, -.94, .32, 110, afunda=.32)

    basalto = liso('rocha_do_canto', (.068, .047, .035), (.25, .17, .105), .82, 21)
    estrato = liso('estrato_do_canto', (.115, .072, .043), (.39, .263, .157), .76, 25)
    x, y = -1.16, -.05
    h = alt(x, y) + .64
    _bloco_v3esc10(x - .025, y + .05, h - .81, 1.25, 1.09, .53,
                    basalto, 5101, -9, .11)
    _bloco_v3esc10(x + .023, y, h - .37, 1.12, .94, .25,
                    estrato, 5102, 7, .085)
    _bloco_v3esc10(x, y, h - .18, 1.02, .88, .18,
                    basalto, 5103, -4, .035)
    _bloco_v3esc10(-1.68, .18, alt(-1.68, .18) - .07, .49, .57, .39,
                    estrato, 5104, 24, .095)

    veni = pinguim(esc=1.18, faixa=True, penas_=False, rota=[
        (1, x, y, 351, h), (48, x, y, 8, h),
        (105, x, y, 18, h), (139, x, y, 4, h),
        (196, x, y, 351, h), (249, x, y, 16, h),
        (302, x, y, 4, h), (352, x, y, 348, h),
        (396, x, y, 2, h), (441, x, y, 348, h),
        (482, x, y, 350, h), (531, x, y, 345, h),
        (570, x, y, 355, h), (D, x, y, 350, h)
    ], faz=[('canta', 6, .97), ('canta', 138, 1.03),
            ('canta', 251, 1.07), ('canta', 354, 1.13)])
    _canto_v3esc10(veni)
    veni.vida = 1.12

    a = pinguim(esc=1.02, penas_=False, rota=[
        (1, 1.46, -.38, 214), (41, 1.46, -.38, 191),
        (81, 1.46, -.38, 176), (116, 1.46, -.38, 178),
        (181, 1.063, -.366, 178), (246, .665, -.352, 178),
        (311, .268, -.338, 178), (376, -.129, -.324, 178),
        (414, -.361, -.316, 178), (457, -.361, -.316, 156),
        (509, -.361, -.316, 181), (557, -.361, -.316, 151),
        (D, -.361, -.316, 171)
    ])
    b = pinguim(esc=.95, penas_=False, rota=[
        (1, 1.65, .43, 153), (52, 1.65, .43, 188),
        (99, 1.65, .43, 214), (140, 1.65, .43, 184),
        (204, 1.286, .405, 184), (268, .922, .379, 184),
        (332, .558, .354, 184), (396, .194, .328, 184),
        (451, -.119, .306, 184), (493, -.119, .306, 205),
        (546, -.119, .306, 182), (D, -.119, .306, 200)
    ])

    for z, atraso in ((a, 0), (b, 24)):
        estado(z, 'doente', -60, 108 + atraso, .66)
        z.frio = .22
        z.vida = .94
        cada(lambda q, z=z, t=atraso:
             setattr(z, 'frio', .22 * (1 - vai(q, 54 + t, 119 + t))))
        tomba(z, [(1, -8), (42 + atraso, -11), (80 + atraso, -4),
                  (117 + atraso, 0), (184 + atraso, 4),
                  (249 + atraso, -3), (314 + atraso, 3),
                  (374 + atraso, -4), (431 + atraso, 0),
                  (493 + atraso, -5), (559 + atraso, 1), (D + atraso, 0)])

    a.olhe = [
        (1, (1.27, -.47, .05)), (34, veni), (78, b), (111, veni),
        (158, b), (186, veni), (235, (.23, -.34, .08)),
        (276, veni), (328, b), (371, veni), (410, (x, y, 1.54)),
        (453, veni), (491, (x, -.56, .99)), (548, b), (582, veni)
    ]
    b.olhe = [
        (1, (1.41, .35, .09)), (56, a), (91, veni), (131, a),
        (167, veni), (208, a), (253, veni), (303, (.27, .30, .1)),
        (347, a), (395, veni), (440, a), (476, veni),
        (523, (x, -.56, .99)), (562, a), (594, veni)
    ]
    a.sacode = [64, 174, 285, 407, 505]
    b.sacode = [87, 202, 313, 435, 533]
    a.susto = [46, 363]
    b.susto = [69, 386]

    veni.olhe = [
        (1, a), (28, (1.87, -.09, 2.65)), (78, (2.2, .22, 2.84)),
        (117, b), (158, (2.07, .4, 2.58)), (203, a),
        (240, b), (270, (1.7, .05, 2.76)), (311, a),
        (354, b), (386, (1.4, .02, 2.38)), (425, a),
        (459, (x + .06, -.58, .95)), (497, (x + .18, -.72, 1.14)),
        (542, (x + .28, -.80, 1.09)), (579, a)
    ]
    veni.sacode = [129, 244, 338, 443, 569]
    tomba(veni, [(1, 0), (43, -5), (93, 1), (128, 0),
                 (181, 5), (230, 0), (287, -5), (331, 0),
                 (391, 4), (431, -2), (483, -7),
                 (526, -3), (565, 3), (D, 0)])

    def abre_v3esc10(q):
        return (.28 * vai(q, 19, 53) * (1 - vai(q, 91, 128))
                + .23 * vai(q, 153, 187) * (1 - vai(q, 219, 250))
                + .27 * vai(q, 266, 293) * (1 - vai(q, 312, 346))
                + .94 * vai(q, 379, 458))

    def asa_veni_v3esc10(q):
        k = vai(q, 451, 518)
        return (x + .075 + .041 * k,
                y - .52 - .058 * k,
                h + .49 + .052 * k + .018 * math.sin(q * .103))

    _asa_alvo_esc11(veni, 'R', asa_veni_v3esc10, abre_v3esc10)
    _asa_alvo_esc11(veni, 'L', (x + .045, y + .54, h + .51),
                    lambda q: .63 * abre_v3esc10(q))
    _pena_oca_v3esc10(veni, 'R', 433)
    for z, t, px, py in ((a, 478, -.361, -.316), (b, 502, -.119, .306)):
        _asa_alvo_esc11(z, 'L', (px - .04, py - .35, alt(px, py) + .43),
                        lambda q, t=t: .42 * vai(q, t, t + 47)
                        * (1 - vai(q, t + 66, t + 113)))

    for i, (px, py, g, e) in enumerate((
        (-2.47, .91, 315, .88), (-2.72, 1.91, 330, .96),
        (-.54, 1.77, 257, .91), (.24, 2.25, 244, .87),
        (1.98, 1.87, 215, .93), (2.55, .87, 188, .97)
    )):
        t = i * 7
        z = pinguim(esc=e, penas_=False, rota=[
            (1, px, py, g), (53 + t, px, py, g - 14),
            (122 + t, px, py, g + 12), (190 + t, px, py, g - 18),
            (254 + t, px, py, g + 11), (321 + t, px, py, g - 8),
            (388 + t, px, py, g + 17), (455 + t, px, py, g - 11),
            (521 + t, px, py, g + 9), (590 + t, px, py, g - 4)
        ])
        z.olhe = [(1, veni), (63 + t, a), (131 + t, veni),
                  (202 + t, b), (267 + t, veni), (334 + t, a),
                  (402 + t, veni), (470 + t, (x, -.57, 1.08)),
                  (538 + t, veni)]
        z.sacode = [98 + t, 285 + t, 470 + t]

    facho('gemini', veni, 321, 552, forte=1.41, raio=.74)
    luz((1, .63, .29), -1.62, .83, 2.68,
        lambda q: 112 + 69 * vai(q, 205, 366) + 46 * vai(q, 433, 529),
        1.65, (x, y, h + .46))
    luz((1, .81, .56), .60, -2.30, 2.07,
        lambda q: 59 + 31 * vai(q, 430, 511),
        2.4, (x, -.54, h + .50))

    cena(1, 150, veni, 'inteiro',
         mundo=286, altura=.26, lente=74, deriva=9,
         aproxima=.12, desloc=.14, f=5.6)
    cena(151, 300, a, 'busto',
         mundo=230, altura=.80, lente=83, deriva=-8,
         aproxima=-.09, desloc=.16, f=5.6)
    cena(301, 450, [veni, a, b], 'aberto',
         mundo=_lado_sol_esc11(245, 284), altura=.58, lente=60,
         deriva=8, aproxima=.14, desloc=.025, f=7.1)
    cena(451, D, (x + .12, -.69, h + .50 - alt(x + .12, -.69), .48),
         'busto', mundo=304, altura=1.13, lente=106,
         deriva=-9, aproxima=.19, desloc=0, f=8)


def p_08g():
    h1, h2, h3 = _muralha_v3esc10()
    x = -.60
    y0 = -.315
    base = alt(x, y0)
    apoio = (-.29, -.114, .614)
    encontro = (-1.072, .482, h1 + .485)
    destino = (-1.30, 1.207, h2 + .073)

    z = pinguim(esc=1.13, penas_=False, rota=[
        (1, x, -1.235, 90), (68, x, -.781, 90),
        (137, x, y0, 90), (170, x, y0, 82),
        (201, x, y0, 87), (233, x, y0, 90),
        (258, x, y0, 90, base),
        (277, x, y0, 90, base + .052),
        (302, x, y0, 90, base + .248),
        (327, x, y0, 90, h1 + .037),
        (351, x, -.155, 90, h1 + .072),
        (378, x, .026, 90, h1 + .057),
        (407, x, .221, 90, h1 + .019),
        (432, x, .390, 90, h1),
        (461, x, .390, 114, h1),
        (499, x, .390, 138, h1),
        (539, x, .390, 127, h1),
        (576, x, .390, 110, h1),
        (615, x, .390, 91, h1),
        (D, x, .390, 108, h1)
    ])
    parceiro = pinguim(esc=1.05, faixa=True, penas_=False, rota=[
        (1, -1.55, .65, 307, h1), (59, -1.55, .65, 325, h1),
        (116, -1.55, .65, 299, h1), (173, -1.55, .65, 323, h1),
        (221, -1.55, .65, 342, h1), (269, -1.55, .65, 314, h1),
        (324, -1.55, .65, 333, h1), (377, -1.55, .65, 349, h1),
        (422, -1.55, .65, 19, h1), (469, -1.55, .65, 42, h1),
        (511, -1.55, .65, 50, h1), (548, -1.55, .65, 62, h1),
        (592, -1.55, .65, 85, h1), (623, -1.55, .65, 96, h1),
        (D, -1.55, .65, 70, h1)
    ])
    vigia = caranguejo(esc=.72, clara=True, rota=[
        (1, 2.03, -1.13, 90), (67, 1.674, -1.13, 90),
        (132, 1.323, -1.13, 90), (181, 1.058, -1.13, 90),
        (222, 1.058, -1.13, 118), (271, 1.058, -1.13, 145),
        (325, 1.058, -1.13, 117), (379, 1.058, -1.13, 90),
        (442, 1.398, -1.13, 90), (505, 1.738, -1.13, 90),
        (552, 1.738, -1.13, 123), (603, 1.738, -1.13, 140),
        (D, 1.738, -1.13, 113)
    ], faz=[('vira', 234, .91), ('vira', 548, .80)])

    z.olhe = [
        (1, (-.60, -.37, .10)), (48, apoio), (96, parceiro),
        (133, apoio), (172, apoio), (211, (-.29, -.04, .57)),
        (248, parceiro), (284, (-.61, .31, .75)),
        (328, apoio), (363, (-.59, .48, .60)),
        (401, parceiro), (440, encontro), (477, parceiro),
        (509, encontro), (545, parceiro), (581, destino),
        (615, parceiro), (640, (0, 2.31, 1.71))
    ]
    z.sacode = [91, 244, 398, 563]
    z.frio = .13
    z.vida = 1.16
    z.fecha = lambda q: (.28 - .20 * vai(q, 137, 180)
                         + .90 * vai(q, 199, 229)
                         - .62 * vai(q, 270, 307)
                         + .31 * vai(q, 443, 486)
                         - .46 * vai(q, 509, 540))

    anterior = getattr(z, 'livre', None)

    def escalada_v3esc10(s, q):
        if anterior:
            anterior(s, q)
        alcanca = vai(q, 122, 192) * (1 - vai(q, 276, 350))
        puxa = vai(q, 224, 277) * (1 - vai(q, 310, 355))
        entrega = vai(q, 434, 486) * (1 - vai(q, 515, 567))
        _gira(s, 'tronco', (1, 0, 0), 13 * alcanca + 10 * puxa + 8 * entrega)
        _gira(s, 'pescoco_1', (1, 0, 0), -10 * alcanca - 12 * puxa)
        _gira(s, 'peito', (0, 0, 1), -5 * alcanca + 6 * entrega)
        for osso in s.arm.pose.bones:
            nome = osso.name.lower()
            direita = nome.endswith(('.r', '_r', '.d', '_d'))
            t = 0 if direita else 33
            dobra = vai(q, 222 + t, 260 + t) * (1 - vai(q, 287 + t, 332 + t))
            passo = vai(q, 304 + t, 335 + t) * (1 - vai(q, 364 + t, 394 + t))
            if nome.startswith(('coxa', 'perna_1', 'femur')):
                _gira(s, osso.name, (1, 0, 0), 28 * dobra + 31 * passo)
            elif nome.startswith(('canela', 'perna_2', 'tibia')):
                _gira(s, osso.name, (1, 0, 0), -34 * dobra - 37 * passo)

    z.livre = escalada_v3esc10
    tomba(z, [(1, 0), (67, -4), (127, 2), (175, 7),
              (208, 5), (235, 9), (269, 3), (311, -6),
              (352, -2), (395, 4), (433, 0), (478, -7),
              (510, -3), (546, 1), (601, 4), (D, 0)])
    dur = z.E.ac['anda'].frame_range[1] - z.E.ac['anda'].frame_range[0]
    z.faz('anda', 323, dur / 60, 1.88, 9)

    def mao_direita_v3esc10(q):
        k = vai(q, 258, 305)
        return (-.29, -.126 + .021 * k, .619 + .016 * k)

    def mao_esquerda_v3esc10(q):
        X, Y, g, *H = z.onde(q)
        a = H[0] if H else alt(X, Y)
        p = Vector((X - .365 * math.sin(g) + .055 * math.cos(g),
                    Y + .365 * math.cos(g) + .055 * math.sin(g),
                    a + .445 + .022 * math.sin(q * .104)))
        return p.lerp(Vector((encontro[0] + .069, encontro[1] - .026,
                              encontro[2] - .009)), vai(q, 434, 483))

    _asa_alvo_esc11(z, 'R', mao_direita_v3esc10,
                    lambda q: vai(q, 127, 190) * (1 - vai(q, 274, 330)))
    _asa_alvo_esc11(z, 'L', mao_esquerda_v3esc10,
                    lambda q: .96 * (1 - vai(q, 516, 574)))
    garra(z, lados='L', esc=.86)
    _garra_rocha_v3esc10(z)

    parceiro.olhe = [
        (1, z), (55, vigia), (107, z), (156, apoio),
        (204, z), (239, apoio), (277, z), (313, apoio),
        (352, z), (397, encontro), (438, z), (469, encontro),
        (505, z), (539, destino), (573, encontro),
        (609, destino), (636, z)
    ]
    parceiro.susto = [231, 341]
    parceiro.sacode = [75, 259, 416, 568, 630]
    parceiro.fecha = lambda q: (.38 - .27 * vai(q, 409, 458)
                                + .83 * vai(q, 480, 509)
                                - .84 * vai(q, 583, 608))
    tomba(parceiro, [(1, 0), (58, -4), (118, 4), (176, -2),
                     (230, -9), (270, -2), (325, 5), (384, 1),
                     (434, 7), (478, 10), (511, 3), (544, -5),
                     (586, -9), (620, -2), (D, 0)])

    def recebe_v3esc10(q):
        p = Vector((encontro[0] - .073, encontro[1] + .018, encontro[2]))
        k = vai(q, 516, 588)
        p = p.lerp(Vector((destino[0] - .035, destino[1] - .065, destino[2] + .012)), k)
        p.z += .112 * math.sin(math.pi * k)
        return p

    _asa_alvo_esc11(parceiro, 'R', recebe_v3esc10,
                    lambda q: vai(q, 399, 464) * (1 - vai(q, 599, 642)))
    garra(parceiro, esc=.86)

    mt = liso('pedra_transportada', (.125, .074, .038), (.42, .276, .135), .81, 28)
    carga = _bloco_v3esc10(0, 0, 0, .243, .183, .146, mt, 8201, 12, .10)
    for v in carga.data.vertices:
        v.co.z -= .073
    segura(z, carga, 'asa_2.L', (0, .216, .012), b=505)
    segura(parceiro, carga, 'asa_2.R', (0, .218, .010), a=505, b=603)

    def pedra_na_mao_v3esc10(q):
        if q < 444:
            return
        if q < 505:
            k = vai(q, 444, 488)
            p = carga.location.copy().lerp(Vector(encontro), k)
        elif q < 542:
            p = Vector(encontro).lerp(carga.location.copy(), vai(q, 509, 542))
        elif q < 603:
            p = carga.location.copy().lerp(Vector(destino), vai(q, 548, 599))
        else:
            p = Vector(destino)
        carga.location = p
        if q >= 474:
            carga.rotation_mode = 'QUATERNION'
            r = Euler((0, 0, gr(13))).to_quaternion()
            carga.rotation_quaternion = carga.rotation_quaternion.slerp(r, vai(q, 474, 499))

    PRESOS.append(pedra_na_mao_v3esc10)

    vigia.olhe = [
        (1, z), (56, (-.60, -.52, .10)), (111, z), (155, apoio),
        (202, z), (240, apoio), (282, parceiro), (325, z),
        (363, (-.60, .24, .65)), (410, z), (457, encontro),
        (506, parceiro), (549, destino), (589, parceiro),
        (628, (1.25, 2.38, 1.74))
    ]
    vigia.susto = [243, 359, 522]
    vigia.sacode = [98, 289, 468, 615]
    estado(vigia, 'medo', 242, 332, .38)
    tomba(vigia, [(1, 0), (76, -4), (144, 3), (203, 0),
                  (247, -9), (281, -3), (349, 4), (414, 0),
                  (480, -4), (534, 5), (591, -2), (D, 0)])

    ajudante = pinguim(esc=.99, penas_=False, rota=[
        (1, 1.48, .36, 90, h1), (67, 1.48, .36, 119, h1),
        (132, 1.48, .36, 91, h1), (193, 1.48, .36, 78, h1),
        (245, 1.48, .36, 90, h1), (308, 1.48, .734, 90, h1),
        (353, 1.48, .805, 90, h1), (386, 1.48, .805, 90, h1 + .15),
        (424, 1.48, .805, 90, h2 + .045),
        (476, 1.48, 1.114, 90, h2 + .045),
        (534, 1.48, 1.458, 90, h2),
        (580, 1.48, 1.458, 126, h2),
        (619, 1.48, 1.458, 157, h2), (D, 1.48, 1.458, 172, h2)
    ])
    ajudante.olhe = [(1, z), (61, parceiro), (126, z),
                      (183, (1.48, 1.18, 1.13)), (243, z),
                      (302, (1.48, 1.18, 1.13)), (357, parceiro),
                      (399, (1.48, 1.48, 1.15)), (456, z),
                      (515, parceiro), (564, destino), (622, z)]
    ajudante.sacode = [115, 263, 433, 594]
    ajudante.fecha = lambda q: .76 - .27 * vai(q, 555, 612)
    _asa_alvo_esc11(ajudante, 'R', (1.76, 1.043, h2 + .067),
                    lambda q: vai(q, 288, 345) * (1 - vai(q, 398, 451)))
    garra(ajudante, esc=.83)
    carga2 = _bloco_v3esc10(0, 0, 0, .213, .166, .14, mt, 8222, 8, .09)
    for v in carga2.data.vertices:
        v.co.z -= .07
    segura(ajudante, carga2, 'asa_2.L', (0, .218, .012))
    dur2 = ajudante.E.ac['anda'].frame_range[1] - ajudante.E.ac['anda'].frame_range[0]
    ajudante.faz('anda', 239, dur2 / 60, 1.32, 8)
    ajudante.faz('anda', 419, dur2 / 60, 2.04, 8)

    for i, (px, py, g, H) in enumerate((
        (-2.48, 1.64, 307, h2), (-.34, 1.73, 263, h2),
        (2.48, 1.68, 218, h2), (-1.63, 2.72, 296, h3),
        (.49, 2.80, 249, h3), (2.07, 2.76, 235, h3)
    )):
        t = i * 6
        z_ = pinguim(esc=.88 + .025 * (i % 3), penas_=False, rota=[
            (1, px, py, g, H), (60 + t, px, py, g + 16, H),
            (126 + t, px, py, g - 10, H), (193 + t, px, py, g + 14, H),
            (260 + t, px, py, g - 19, H), (327 + t, px, py, g + 9, H),
            (393 + t, px, py, g - 12, H), (459 + t, px, py, g + 14, H),
            (526 + t, px, py, g - 9, H), (593 + t, px, py, g + 13, H),
            (D, px, py, g, H)
        ])
        z_.olhe = [(1, z), (69 + t, ajudante), (137 + t, parceiro),
                   (208 + t, apoio), (274 + t, z), (346 + t, ajudante),
                   (412 + t, z), (480 + t, encontro),
                   (548 + t, parceiro), (612 + t, destino)]
        z_.sacode = [112 + t, 307 + t, 485 + t]
        garra(z_, esc=.74)

    multidao('pinguim', [
        (-3.03 + .83 * i + .23 * j, 4.39 + .92 * j + .08 * (i % 2),
         250 + 9 * ((i * 3 + j) % 5))
        for j in range(2) for i in range(8)
    ], esc=.83, moldes=3, penas_=False)
    multidao('caranguejo', [
        (2.88 + .83 * i, -1.99 - .78 * j, 103 + 11 * ((i + j) % 3))
        for j in range(2) for i in range(3)
    ], esc=.62, moldes=2, clara=True)

    luz((1, .79, .53), 1.05, -2.30, 2.45, 95, 2.1, (-.29, 0, .52))
    luz((.74, .84, 1), -2.17, .86, 3.47, 106, 2.8, (-.60, .43, 1.05))

    cena(1, 154, z, 'inteiro',
         mundo=211, altura=.23, lente=67, deriva=8,
         aproxima=.12, desloc=.12, f=6.3)
    cena(155, 304, (-.29, -.033, .60 - alt(-.29, -.033), .56), 'busto',
         mundo=330, altura=.94, lente=105, deriva=-8,
         aproxima=.16, desloc=0, f=8)
    cena(305, 474, [z, parceiro], 'inteiro',
         mundo=285, altura=.48, lente=71, deriva=-13,
         aproxima=.09, desloc=.025, f=7.1)
    cena(475, D, (0, .93, .98, 2.03), 'aberto',
         mundo=_lado_sol_esc11(252, 285), altura=1.89, lente=53,
         deriva=10, aproxima=-.17, desloc=0, f=9)

# --- redirigido na 3 (esc11)
def _asas_v3esc11(z, direita=None, esquerda=None):
    # A asa gira inteira a partir do ombro. O cotovelo conserva o comprimento dos ossos.
    ossos = z.arm.data.bones
    pose = z.arm.pose.bones
    lateral = (ossos['asa_1.L'].head_local - ossos['asa_1.R'].head_local).normalized()
    cima = ossos['pescoco_1'].head_local - ossos['tronco'].head_local
    cima -= lateral * cima.dot(lateral)
    if cima.length < .0001:
        cima = ossos['tronco'].tail_local - ossos['tronco'].head_local
        cima -= lateral * cima.dot(lateral)
    cima.normalize()
    frente = lateral.cross(cima).normalized()
    anterior = getattr(z, 'livre', None)
    asas_ = []
    for lado, sinal, gesto in (('R', -1, direita), ('L', 1, esquerda)):
        n1, n2 = 'asa_1.' + lado, 'asa_2.' + lado
        a, b = ossos[n1], ossos[n2]
        v1 = (b.head_local - a.head_local).normalized()
        v2 = (b.tail_local - b.head_local).normalized()
        r1 = a.matrix_local.to_quaternion()
        r2 = b.matrix_local.to_quaternion()
        asas_.append((pose[n1], pose[n2], v1, v2, r1, r2, sinal, gesto))

    def dobra_v3esc11(s, q):
        if anterior:
            anterior(s, q)
        for a, b, v1, v2, r1, r2, sinal, gesto in asas_:
            k = s01(gesto(q)) if gesto else 0.
            ang = gr(-9 + 82 * k)
            lado = lateral * sinal
            u = (lado * (.33 + .32 * k) + frente * math.sin(ang)
                 - cima * math.cos(ang)).normalized()
            v = (lado * (.085 + .35 * k) + frente * math.sin(ang - .16)
                 - cima * math.cos(ang - .16)).normalized()
            A = v1.rotation_difference(u)
            B = v2.rotation_difference(v)
            a.matrix_basis = (r1.inverted() @ A @ r1).to_matrix().to_4x4()
            b.matrix_basis = (r2.inverted() @ A.inverted() @ B @ r2).to_matrix().to_4x4()

    z.livre = dobra_v3esc11
    return z


def _rocha_doentes_v3esc11(x, y, largura, profundidade, h):
    # Uma única laje com patamar plano, borda lascada e estratos na face exposta.
    g = random.Random(517)
    N = 64
    perfil = []
    for i in range(N):
        a = 2 * math.pi * i / N
        c, s = math.cos(a), math.sin(a)
        u = math.copysign(abs(c) ** .43, c)
        v = math.copysign(abs(s) ** .43, s)
        irregular = 1 + .022 * math.sin(5 * a + .7) + g.uniform(-.012, .012)
        perfil.append((u * largura * .5 * irregular, v * profundidade * .5 * irregular,
                       g.uniform(-.025, .025)))
    V, F, indices = [], [], []
    camadas = ((1.015, -.23), (1.045, .06), (1.025, .19),
               (1.035, .245), (1.005, .275), (.995, .385),
               (.968, .445), (.925, .47))
    for j, (r, altura_) in enumerate(camadas):
        for i, (u, v, ruido_) in enumerate(perfil):
            k = 1 + .009 * math.sin(i * 1.7 + j * .9)
            Z = h + (altura_ - .47) * 1.12
            if j == 0:
                Z = min(Z, alt(x + u, y + v) - .16)
            elif j < len(camadas) - 1:
                Z += ruido_ * (1.1 if j < 6 else .43)
            V.append((x + u * r * k, y + v * r * k, Z))
        if j:
            for i in range(N):
                a = (j - 1) * N + i
                b = (j - 1) * N + (i + 1) % N
                F.append((a, b, b + N, a + N))
                indices.append((0, 0, 1, 0, 2, 0, 2)[j - 1])
    F.append(tuple(range((len(camadas) - 1) * N, len(camadas) * N)))
    indices.append(2)
    F.append(tuple(range(N - 1, -1, -1)))
    indices.append(0)
    o = malha_('rocha_dos_doentes', V, F,
               liso('basalto_veni', (.065, .072, .080), (.22, .235, .23), .84, 8), False)
    o.data.materials.append(liso('estrato_veni', (.20, .155, .115), (.40, .32, .235), .86, 17))
    o.data.materials.append(liso('laje_veni', (.17, .19, .20), (.38, .37, .32), .8, 13))
    for pol, indice in zip(o.data.polygons, indices):
        pol.material_index = indice
    bis = o.modifiers.new('arestas_gastas', 'BEVEL')
    bis.width = .012
    bis.segments = 3
    return o


def _agua_v3esc11(z, x, y, h, a, b):
    r = .225
    o = concha(x, y, r, 18, z=h, agua=True, orvalho=True)
    N = 64
    V = [(.1 * r, 0, .345 * r)]
    V += [(.1 * r + .775 * r * math.cos(i * 2 * math.pi / N),
           .775 * r * math.sin(i * 2 * math.pi / N), .345 * r) for i in range(N)]
    F = [(0, i + 1, (i + 1) % N + 1) for i in range(N)]
    fundo = malha_('reflexo_da_agua', V, F,
                   liso('agua_azul_veni', (.045, .23, .28), (.24, .57, .62), .12, 6, .08, .7))
    fundo.parent = o
    brilhos = []
    for j, (raio, inicio, fim) in enumerate(((.62, .32, 2.44), (.43, 3.38, 5.31))):
        V, F = [], []
        for i in range(33):
            u = i / 32
            w = inicio + (fim - inicio) * u
            for lado in (-1, 1):
                R = r * (raio + lado * .014 * math.sin(math.pi * u))
                V.append((r * .1 + R * math.cos(w), R * math.sin(w), r * .366))
            if i:
                F.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        c = malha_('reflexo_ondulado', V, F,
                   liso('reflexo_veni', (.58, .84, .89), (.90, .97, .98), .08, 14, .12, .8))
        c.parent = o
        brilhos.append(c)
    segura(z, o, 'asa_2.R', (0, .207, .012))
    fim = Vector((x, y, h - .005))

    def pousa_v3esc11(q):
        k = vai(q, a, b)
        p = o.location.copy()
        p.z = max(p.z, h + .055)
        p = p.lerp(fim, k)
        p.z += .066 * math.sin(math.pi * k)
        o.location = p
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (0, 0, gr(18))
        onda = vai(q, b - 11, b + 5) * (1 - vai(q, b + 12, b + 61))
        for j, c in enumerate(brilhos):
            v = 1 + .075 * onda * math.sin((q - b) * .25 + j * 2.6)
            c.scale = (v, v, 1)
            c.rotation_euler.z = .12 * onda * math.sin((q - b) * .19 + j)

    PRESOS.append(pousa_v3esc11)
    return o


def _peixe_seco_v3esc11(z):
    # O peixe fica de perfil, preso pela cauda, com o olho e as nadadeiras livres.
    c = .61
    o = peixe(0, 0, c, solto=True, seco=True)
    mt = liso('barbatana_seca', (.26, .105, .035), (.63, .35, .12), .70, 35)
    for lado in (-1, 1):
        for j, (a, b, d, altura_) in enumerate(((-.15, .02, .10, .195),
                                                 (-.04, .12, .19, -.166))):
            V = [(a * c, lado * .025 * c, .075 * c * (1 if j == 0 else -1)),
                 (b * c, lado * .018 * c, altura_ * c),
                 (d * c, lado * .022 * c, .064 * c * (1 if j == 0 else -1)),
                 ((a + d) * .5 * c, lado * .036 * c, .105 * c * (1 if j == 0 else -1))]
            barbatana = malha_('barbatana', V, [(0, 1, 3), (1, 2, 3), (2, 0, 3)], mt)
            barbatana.parent = o
            barbatana.modifiers.new('espessura', 'SOLIDIFY').thickness = .003
        for r, desloc, cor, nome in ((.024, .052, (.72, .53, .25), 'aro_olho_seco'),
                                     (.014, .058, (.026, .017, .012), 'olho_seco')):
            olho = malha_('olho_do_peixe', *_bola(r * c, 12, random.Random(73)),
                          liso(nome, cor, cor, .38, 35))
            olho.parent = o
            olho.location = (-.345 * c, lado * desloc * c, .032 * c)
            olho.scale.y = .48
        V, F = [], []
        for i in range(17):
            t = i / 16
            w = (t - .5) * 2.2
            x = c * (-.258 + .042 * math.cos(w))
            h = c * .112 * math.sin(w)
            y = lado * c * (.070 - .024 * abs(math.sin(w)))
            V.extend(((x - .003, y, h), (x + .003, y, h)))
            if i:
                F.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        guelra = malha_('guelra_seca', V, F,
                        liso('guelra_escura', (.115, .045, .016), (.24, .105, .038), .64, 20))
        guelra.parent = o

    segura(z, o, 'asa_2.L', (0, .211, .009))

    def mostra_v3esc11(q):
        k = vai(q, 37, 100) * (1 - vai(q, 157, 230))
        k += .54 * vai(q, 274, 326) * (1 - vai(q, 435, 514))
        giro = Euler((gr(3), gr(-24 + 17 * k + 2 * math.sin(q * .043)),
                      gr(187 + 7 * k)), 'XYZ')
        ponta = o.location.copy()
        o.rotation_mode = 'XYZ'
        o.rotation_euler = giro
        o.location = ponta - giro.to_matrix() @ Vector((.405 * c, 0, 0))

    PRESOS.append(mostra_v3esc11)
    return o


def _faixa_peito_v3esc11(z, pontos, a, antiga=None):
    # A fita acompanha a carapaça pelo osso do corpo, sem usar nenhuma das pinças.
    N = 72
    linhas = (-.50, -.41, -.32, .32, .41, .50)
    V = [(0, 0, 0)] * (N * len(linhas))
    F = []
    for j in range(len(linhas) - 1):
        for i in range(N):
            k = j * N + i
            l = j * N + (i + 1) % N
            F.append((k, l, l + N, k + N))
    ouro = liso('faixa_peitoral_ouro', (.77, .29, .012), (1., .72, .065), .48, 110, .14, .16)
    borda = liso('faixa_peitoral_borda', (.115, .036, .006), (.29, .10, .012), .65, 80)
    fio = liso('faixa_peitoral_fio', (.91, .55, .085), (1., .87, .34), .40, 135, .12)
    o = malha_('faixa_no_peito', V, F, ouro)
    o.data.materials.append(borda)
    o.data.materials.append(fio)
    for i, face in enumerate(o.data.polygons):
        face.material_index = (1, 2, 0, 2, 1)[i // N]
    o.modifiers.new('tecido', 'SOLIDIFY').thickness = .004 * z.esc
    bis = o.modifiers.new('debrum', 'BEVEL')
    bis.width = .0018 * z.esc
    bis.segments = 2
    o.hide_render = True
    caminho = rota(pontos)
    cache = {}

    def veste_v3esc11(q):
        if antiga is not None:
            antiga.hide_render = True
        o.hide_render = q < a
        if q < a:
            return
        osso = z.arm.pose.bones['corpo']
        M = z.arm.matrix_world @ osso.matrix
        if not cache:
            x, y, g = caminho(q)[:3]
            frente = Vector((math.cos(g), math.sin(g), 0))
            lado = Vector((-math.sin(g), math.cos(g), 0))
            cima = Vector((0, 0, 1))
            origem = Vector((x, y, alt(x, y)))
            amostras = []
            dg = bpy.context.evaluated_depsgraph_get()
            for obj in z.mal:
                if obj.type != 'MESH':
                    continue
                grupo = obj.vertex_groups.get('corpo')
                if grupo is None:
                    continue
                ev = obj.evaluated_get(dg)
                mal = ev.data
                W = ev.matrix_world
                for vert in mal.vertices:
                    if not any(p.group == grupo.index and p.weight > .62 for p in vert.groups):
                        continue
                    p = W @ vert.co - origem
                    amostras.append((p.dot(lado), p.dot(frente), p.z))
            if len(amostras) >= 18:
                A = np.asarray(amostras, dtype=float)
                baixo, alto = np.percentile(A, [1, 99], axis=0)
                centro = (baixo + alto) * .5
                rx = max(.075 * z.esc, (alto[0] - baixo[0]) * .5)
                ry = max(.065 * z.esc, (alto[1] - baixo[1]) * .5)
                altura_ = max(.095 * z.esc, alto[2] - baixo[2])
                cx, cy, cz = centro
                secao = A[np.abs(A[:, 2] - cz) < .34 * altura_]
                if len(secao) < 12:
                    secao = A
                contorno = []
                for i in range(N):
                    w = 2 * math.pi * i / N
                    u, v = math.sin(w), math.cos(w)
                    proj = (secao[:, 0] - cx) * u / rx + (secao[:, 1] - cy) * v / ry
                    pesos = np.exp(44 * (proj - proj.max()))
                    px, py = np.average(secao[:, :2], axis=0, weights=pesos)
                    contorno.append((px + u * .012 * z.esc, py + v * .012 * z.esc))
            else:
                cx, cy, cz = 0., 0., .208 * z.esc
                rx, ry, altura_ = .235 * z.esc, .181 * z.esc, .155 * z.esc
                contorno = [(rx * math.sin(i * 2 * math.pi / N),
                             ry * math.cos(i * 2 * math.pi / N)) for i in range(N)]
            largura = max(.076 * z.esc, min(.112 * z.esc, altura_ * .49))
            local = M.inverted()
            base = []
            for j, t in enumerate(linhas):
                for i, (px, py) in enumerate(contorno):
                    w = 2 * math.pi * i / N
                    h = cz + altura_ * .105 * math.sin(w) + largura * t
                    p = origem + lado * px + frente * py + cima * h
                    base.append(tuple(local @ p))
            cache['base'] = np.asarray(base, dtype=np.float32)
            o.data.vertices.foreach_set('co', cache['base'].ravel())
            o.data.update()
        o.matrix_world = M

    PRESOS.append(veste_v3esc11)
    return o


def _converte_peito_v3esc11(z, pontos, q):
    antes = {o.as_pointer() for o in sc.objects}
    converte(z, 'chatgpt', 'gemini', q)
    antiga = next((o for o in sc.objects
                   if o.as_pointer() not in antes and o.name.startswith('fibra')), None)
    if antiga is not None:
        antiga.hide_render = True
    return _faixa_peito_v3esc11(z, pontos, q + 70, antiga)


def p_02l():
    lugar('escarpa', 'neve', pedras=20,
          livre=lambda x, y: abs(x) > 2.45 or y > 2.3 or y < -2.25)
    vulcao()
    CLIMA['ar'] = [
        (Flocos(3600, (8, 8, 4.5), (-3.9, 2.1, -.73), .0046,
                (.93, .96, 1), .24, 5, 1.9), 4.1),
        (Flocos(2400, (14, 14, 6), (-4.5, 2.4, -.88), .0062,
                (.83, .89, .96), .22, 5, 2.1), 7.5),
        (Flocos(62, (2.7, 2.7, 1.6), (-4.8, 2.5, -.83), .0026,
                (.97, .98, 1), .18, 7, 2.5), 1.7),
    ]

    pequeno = pinguim(
        esc=.58, penas_=False,
        rota=[(1, .005, .135, 271),
              (30, .005, .135, 269),
              (73, .002, -.012, 269),
              (107, .002, -.012, 282),
              (143, .002, -.012, 267),
              (178, .002, -.012, 258),
              (D, .002, -.012, 274)]
    )
    _asas_v3esc11(pequeno)
    pequeno.vida = .73
    pequeno.frio = .92
    pequeno.susto = [17, 111]
    pequeno.sacode = [60, 155]
    estado(pequeno, 'medo', 8, 157, .83)
    cada(lambda q: setattr(pequeno, 'frio', .92 - .79 * vai(q, 101, 184)))
    tomba(pequeno, [(1, 0), (17, 2), (28, -8), (56, -3),
                    (88, -5), (112, -9), (139, -4), (176, -1), (D, 0)])

    frente_e = pinguim(
        esc=1.10, penas_=False,
        rota=[(1, -.615, -.272, 308),
              (21, -.615, -.272, 300),
              (53, -.513, -.449, 300),
              (85, -.513, -.449, 288),
              (122, -.513, -.449, 301),
              (164, -.513, -.449, 314),
              (D, -.513, -.449, 297)]
    )
    frente_d = pinguim(
        esc=1.13, penas_=False,
        rota=[(1, .675, -.235, 232),
              (36, .675, -.235, 232),
              (70, .535, -.414, 232),
              (98, .535, -.414, 260),
              (132, .535, -.414, 282),
              (173, .535, -.414, 303),
              (D, .535, -.414, 290)]
    )
    fundo_e = pinguim(
        esc=1.16, penas_=False,
        rota=[(1, -.525, .708, 290),
              (19, -.525, .708, 290),
              (57, -.438, .469, 290),
              (91, -.438, .469, 307),
              (126, -.438, .469, 289),
              (166, -.438, .469, 304),
              (D, -.438, .469, 294)]
    )
    fundo_d = pinguim(
        esc=1.08, penas_=False,
        rota=[(1, .548, .735, 250),
              (43, .548, .735, 250),
              (83, .460, .493, 250),
              (114, .460, .493, 272),
              (149, .460, .493, 295),
              (181, .460, .493, 308),
              (D, .460, .493, 298)]
    )
    adultos = [frente_e, frente_d, fundo_e, fundo_d]
    vento = (3.7, -2.6, 1.22)
    for i, z in enumerate(adultos):
        _asas_v3esc11(z)
        z.vida = .67 + .055 * i
        z.frio = .37 + .055 * i
        z.sacode = [34 + 13 * i, 124 + 14 * i]
        z.olhe = [(1, vento), (26 + 7 * i, pequeno),
                  (65 + 5 * i, vento), (107 + 6 * i, pequeno),
                  (145 + 7 * i, vento), (187 + 4 * i, pequeno)]
        tomba(z, [(1, -3), (14 + 4 * i, -4), (34 + 4 * i, -10),
                  (65 + 3 * i, -5), (94 + 4 * i, -7),
                  (115 + 4 * i, -12), (145 + 4 * i, -6),
                  (176 + 4 * i, -9), (D, -5)])

        anterior = z.livre

        def resiste_v3esc11(s, q, anterior=anterior, i=i):
            anterior(s, q)
            k = .30 + .66 * vai(q, 10 + 4 * i, 35 + 4 * i)
            k -= .42 * vai(q, 52 + 4 * i, 81 + 4 * i)
            k += .57 * vai(q, 91 + 4 * i, 119 + 4 * i)
            k -= .46 * vai(q, 143 + 4 * i, 182 + 4 * i)
            _gira(s, 'tronco', (1, 0, 0), 10 * k)
            _gira(s, 'pescoco_1', (1, 0, 0), 8 * k)
            _gira(s, 'cabeca', (1, 0, 0), -7 * k)

        z.livre = resiste_v3esc11

    pequeno.olhe = [(1, (1.3, -2.4, .8)), (26, frente_e),
                    (54, frente_d), (80, (.08, -1.3, .32)),
                    (111, (.22, -1.8, .45)), (135, frente_d),
                    (163, frente_e), (189, (.06, -1.35, .47))]
    luz((.82, .89, 1), -.85, -1.7, 1.55, 54, 2.1, (0, 0, .28))

    cena(1, 98, (0, .035, .42, .97), 'aberto',
         mundo=_lado_sol_esc11(232, 312), altura=3.15, lente=59,
         deriva=-12, aproxima=.16, desloc=0, f=8)
    cena(99, D, pequeno, 'busto',
         mundo=271, altura=.72, lente=94,
         deriva=-4, aproxima=.105, desloc=.015, f=6.3)


def p_05e():
    lugar('praia', sobe=(2.1, 1.8, 3.5), pedras=24,
          livre=lambda x, y: abs(x) > 4.35 or y < -2.7 or y > 3.55)
    vulcao()
    h = max(alt(x, y) for x, y in ((-.50, .5), (1.04, 1.40),
                                    (2.55, .5), (2.55, 2.20))) + .405
    _rocha_doentes_v3esc11(1.04, 1.40, 3.92, 2.40, h)
    pedra(-1.54, 1.64, .55, 75, afunda=.35)
    pedra(3.27, .37, .36, 110, afunda=.32)

    x1, y1 = .13, 1.61
    x2, y2 = 1.97, 1.69
    agua_ = (-.035, .545, h + .085 - alt(-.035, .545))
    comida_ = (.555, .545, h + .095 - alt(.555, .545))
    prato = concha(.555, .545, .245, 196, z=h, comida=True)
    inteiro = peixe(0, 0, .31, solto=True)
    inteiro.parent = prato
    inteiro.location = (.006, -.022, .105)
    inteiro.rotation_euler = (1.12, -.06, gr(21))

    veni = pinguim(
        esc=1.18, penas_=False,
        rota=[(1, -2.48, -1.085, 36),
              (43, -2.48, -1.085, 19),
              (109, -2.037, -.932, 19),
              (175, -1.594, -.779, 19),
              (241, -1.151, -.626, 19),
              (307, -.708, -.473, 19),
              (337, -.507, -.404, 19),
              (383, -.507, -.404, 48),
              (437, -.507, -.404, 69),
              (494, -.507, -.404, 56),
              (549, -.507, -.404, 77),
              (609, -.507, -.404, 86),
              (665, -.507, -.404, 76),
              (709, -.507, -.404, 62),
              (759, -.507, -.404, 42),
              (816, -.507, -.404, 68),
              (857, -.507, -.404, 54),
              (D, -.507, -.404, 48)],
        faz=[('canta', 754, .94)]
    )
    _asas_v3esc11(
        veni,
        direita=lambda q: .33 + .10 * vai(q, 276, 341)
        + .43 * vai(q, 552, 631) - .68 * vai(q, 676, 741)
        + .09 * vai(q, 766, 816) - .10 * vai(q, 842, D),
        esquerda=lambda q: .06 + .12 * vai(q, 569, 629)
        - .14 * vai(q, 670, 735) + .12 * vai(q, 763, 817)
        - .10 * vai(q, 840, D)
    )
    garra(veni)
    faixa_de(veni)
    veni.fecha = lambda q: (.78 - .68 * vai(q, 631, 680)
                             + .21 * vai(q, 718, 765)
                             - .12 * vai(q, 790, 836))
    _agua_v3esc11(veni, -.035, .545, h, 602, 682)
    facho('gemini', veni, 1, D + 90, forte=1.12, raio=.58)

    d1 = pinguim(
        esc=1.01, penas_=False,
        rota=[(1, x1, y1, 247, h),
              (68, x1, y1, 235, h),
              (136, x1, y1, 245, h),
              (202, x1, y1, 232, h),
              (270, x1, y1, 243, h),
              (333, x1, y1, 251, h),
              (391, x1, y1, 239, h),
              (452, x1, y1, 248, h),
              (516, x1, y1, 237, h),
              (584, x1, y1, 250, h),
              (647, x1, y1, 259, h),
              (707, x1, y1, 246, h),
              (769, x1, y1, 236, h),
              (829, x1, y1, 248, h),
              (D, x1, y1, 241, h)],
        faz=[('nega', 173, .62)]
    )
    d2 = pinguim(
        esc=.94, penas_=False,
        rota=[(1, x2, y2, 231, h),
              (72, x2, y2, 219, h),
              (142, x2, y2, 229, h),
              (207, x2, y2, 216, h),
              (276, x2, y2, 225, h),
              (344, x2, y2, 236, h),
              (407, x2, y2, 224, h),
              (469, x2, y2, 216, h),
              (530, x2, y2, 229, h),
              (591, x2, y2, 219, h),
              (658, x2, y2, 231, h),
              (722, x2, y2, 222, h),
              (783, x2, y2, 211, h),
              (844, x2, y2, 224, h),
              (D, x2, y2, 217, h)]
    )

    for z in (d1, d2):
        _asas_v3esc11(z)
        garra(z)
        z.fecha = lambda q: .23
    estado(d1, 'doente', 1, D + 90, .88)
    estado(d2, 'doente', 1, D + 90, .96)
    estado(d1, 'caido', 1, 449, .95)
    estado(d1, 'caido', 406, D + 90, .70)
    estado(d2, 'caido', 1, 480, .98)
    estado(d2, 'caido', 439, D + 90, .79)

    for z, atraso in ((d1, 0), (d2, 26)):
        anterior = z.livre

        def ergue_v3esc11(s, q, anterior=anterior, atraso=atraso):
            anterior(s, q)
            k = vai(q, 374 + atraso, 418 + atraso)
            k *= 1 - .72 * vai(q, 451 + atraso, 509 + atraso)
            k += .54 * vai(q, 647 + atraso, 691 + atraso)
            k -= .34 * vai(q, 709 + atraso, 752 + atraso)
            k += .69 * vai(q, 775 + atraso, 817 + atraso)
            k -= .21 * vai(q, 844 + atraso, 885 + atraso)
            _gira(s, 'pescoco_1', (1, 0, 0), -21 * k)
            _gira(s, 'pescoco_2', (1, 0, 0), -16 * k)
            _gira(s, 'cabeca', (1, 0, 0), -12 * k)

        z.livre = ergue_v3esc11

    anterior = veni.livre

    def oferece_v3esc11(s, q, anterior=anterior):
        anterior(s, q)
        k = vai(q, 559, 633) * (1 - vai(q, 682, 747))
        _gira(s, 'tronco', (1, 0, 0), 17 * k)
        _gira(s, 'pescoco_1', (1, 0, 0), 11 * k)
        _gira(s, 'cabeca', (1, 0, 0), -7 * k)

    veni.livre = oferece_v3esc11
    veni.olhe = [(1, d1), (47, d2), (98, agua_),
                 (143, d1), (194, d2), (244, agua_),
                 (288, d1), (332, d2), (378, d1),
                 (426, d2), (470, d1), (515, (-.50, -.40, 3.1)),
                 (556, (-.50, -.40, 3.8)), (590, agua_),
                 (631, agua_), (676, comida_), (706, d1),
                 (748, d2), (788, d1), (836, d2), (875, d1)]
    veni.sacode = [75, 227, 352, 493, 731, 853]
    veni.vida = .91
    tomba(veni, [(1, 0), (55, 3), (122, -2), (182, 2),
                 (249, -3), (315, 1), (370, -3), (429, 2),
                 (486, -2), (539, 1), (600, -4), (648, -8),
                 (683, -6), (739, 0), (788, 3), (842, -2), (D, 0)])

    d1.olhe = [(1, (.06, 1.12, .15)), (62, d2), (119, veni),
               (176, (.12, 1.03, .12)), (232, veni), (295, d2),
               (349, veni), (394, veni), (446, d2),
               (502, agua_), (555, veni), (611, agua_),
               (661, agua_), (705, comida_), (754, veni),
               (789, veni), (840, d2), (877, veni)]
    d2.olhe = [(1, d1), (66, (1.76, 1.16, .11)), (130, veni),
               (190, d1), (248, veni), (309, (1.80, 1.08, .12)),
               (368, d1), (413, veni), (464, d1),
               (518, veni), (572, comida_), (630, veni),
               (686, agua_), (730, d1), (779, veni),
               (811, veni), (857, d1)]
    d1.susto = [86, 374, 666, 778]
    d2.susto = [110, 399, 690, 803]
    d1.sacode = [151, 267, 434, 564, 712, 850]
    d2.sacode = [171, 289, 456, 589, 735, 870]
    d1.vida, d2.vida = .60, .52
    d1.frio, d2.frio = .62, .74
    cada(lambda q: setattr(d1, 'frio', .62 - .27 * vai(q, 778, 860)))
    cada(lambda q: setattr(d2, 'frio', .74 - .24 * vai(q, 803, 884)))
    luz((1., .91, .76), .18, -.62, 2.65, 62, 1.65, (.26, .55, h + .08))

    cena(1, 166, (.14, .62, .65, 1.46), 'aberto',
         mundo=285, altura=1.52, lente=57, deriva=-5,
         aproxima=.07, desloc=0, f=9)
    cena(167, 337, veni, 'busto',
         mundo=324, altura=.84, lente=87, deriva=-9,
         aproxima=.09, desloc=.085, f=6.3)
    cena(338, 528, (1.08, 1.53, h + .33 - alt(1.08, 1.53), 1.32), 'inteiro',
         mundo=292, altura=1.72, lente=79, deriva=-7,
         aproxima=.045, desloc=0, f=9)
    cena(529, 719, (.252, .526, h + .105 - alt(.252, .526), .98), 'busto',
         mundo=304, altura=2.65, lente=82, deriva=-12,
         aproxima=.10, desloc=0, f=9)
    cena(720, D, veni, 'inteiro',
         mundo=338, altura=.48, lente=78, deriva=-13,
         aproxima=.15, desloc=.11, f=7.1)


def p_06c():
    lugar('escarpa', 'neve', pedras=22,
          livre=lambda x, y: abs(x) > 3.45 or y > 3.8 or y < -2.6)
    vulcao()
    CLIMA['expo'] -= .85
    for obj in sc.objects:
        if obj.type == 'LIGHT' and obj.data.type == 'SUN':
            obj.data.energy *= .48
    if sc.world and sc.world.use_nodes:
        for no_ in sc.world.node_tree.nodes:
            if no_.type == 'BACKGROUND' and not no_.inputs['Strength'].is_linked:
                no_.inputs['Strength'].default_value *= .57

    lider = pinguim(
        esc=1.13, faixa=True, penas_=False,
        rota=[(1, 0, -.66, 283),
              (34, 0, -.66, 300),
              (68, 0, -.66, 312),
              (104, 0, -.66, 290),
              (138, 0, -.66, 275),
              (169, 0, -.66, 296),
              (202, 0, -.66, 280),
              (D, 0, -.66, 269)]
    )
    _asas_v3esc11(lider, direita=lambda q: .08 + .14 * vai(q, 37, 74)
                  - .19 * vai(q, 126, 172))
    garra(lider)
    lider.fecha = lambda q: .29 + .22 * vai(q, 115, 148) - .28 * vai(q, 163, 201)
    lider.vida = .77
    lider.frio = .025
    lider.sacode = [61, 165]
    lider.olhe = [(1, (.14, -.90, 3.5)), (33, (.58, -.80, 4.1)),
                  (67, (3.4, -2.4, 1.1)), (104, (.04, -.75, 3.9)),
                  (137, (.04, -.72, 4.5)), (164, (.1, -.76, 2.7)),
                  (190, (.08, -2.8, .80)), (218, (-1.8, -2.9, .95))]
    tomba(lider, [(1, -1), (42, 3), (76, 0), (111, -3),
                  (141, -5), (173, 2), (204, 0), (D, -2)])

    pontos = ((-.99, -.24, 303, 1.04),
              (1.06, -.075, 239, 1.075),
              (-1.76, .61, 314, .95),
              (-.46, .73, 282, 1.09),
              (.72, .94, 251, .97),
              (1.79, .77, 229, 1.015),
              (-.08, 1.78, 267, .91))
    grupo = []
    for i, (x, y, g, e) in enumerate(pontos):
        sinal = 1 if x < 0 else -1
        atraso = (i * 5) % 24
        z = pinguim(
            esc=e, penas_=False,
            rota=[(1, x, y, g - sinal * 8),
                  (37 + atraso, x, y, g + sinal * 10),
                  (77 + atraso, x, y, g - sinal * 4),
                  (116 + atraso, x, y, g + sinal * 13),
                  (159 + atraso, x, y, g - sinal * 8),
                  (198 + atraso, x, y, g + sinal * 5),
                  (D, x, y, g - sinal * 3)]
        )
        _asas_v3esc11(z)
        garra(z)
        z.fecha = lambda q, i=i: .19 + .035 * (i % 4)
        z.vida = .48 + .075 * (i % 5)
        z.frio = .025 + .008 * (i % 3)
        z.olhe = [(1, (x, -2.9, .90)),
                  (26 + atraso, lider),
                  (66 + atraso, (.08, -.66, 3.4)),
                  (105 + atraso, lider),
                  (148 + atraso, (.08, -.66, 3.8)),
                  (182 + atraso, lider),
                  (215 + atraso // 2, (x + sinal * .28, -3.9, .74))]
        z.sacode = [48 + atraso, 153 + atraso]
        tomba(z, [(1, -sinal * 2), (44 + atraso, sinal * 3),
                  (89 + atraso, -sinal * 2), (133 + atraso, sinal * 4),
                  (173 + atraso, -sinal * 3), (D, 0)])
        grupo.append(z)

    facho('gemini', lider, 1, 133, forte=2.55, raio=.57)
    luz((.82, .87, .94), -1.6, -2.8, 2.3, 28, 3.1, (0, .24, .50))

    cena(1, 112, lider, 'busto',
         mundo=252, altura=.70, lente=89, deriva=11,
         aproxima=.105, desloc=.055, f=6.3)
    cena(113, D, (.015, .50, .48, 1.28), 'aberto',
         mundo=278, altura=3.65, lente=55, deriva=-14,
         aproxima=-.24, desloc=0, f=9)


def p_08k():
    lugar('escarpa', 'tarde', pedras=23,
          sobe=(2.65, .95, 2.05),
          livre=lambda x, y: abs(x) > 5.5 or y > 6.4 or y < -3.1)
    vulcao()
    degrau = terracos(-1.55, .155, larg=1.48, n=3, alt_=.265, prof=.765)
    y0, h0 = degrau(0)
    y1, h1 = degrau(1)
    peixe(-1.73, y1 - .12, .345, 16, z=h1 + .008, seco=True)

    z = pinguim(
        esc=1.09, faixa=True, penas_=False,
        rota=[(1, -1.49, y0, 289, h0),
              (42, -1.49, y0, 303, h0),
              (89, -1.49, y0, 319, h0),
              (135, -1.49, y0, 334, h0),
              (179, -1.49, y0, 315, h0),
              (231, -1.49, y0, 337, h0),
              (280, -1.49, y0, 319, h0),
              (335, -1.49, y0, 341, h0),
              (388, -1.49, y0, 329, h0),
              (442, -1.49, y0, 350, h0),
              (493, -1.49, y0, 331, h0),
              (D, -1.49, y0, 316, h0)],
        faz=[('canta', 16, .98)]
    )
    _asas_v3esc11(
        z,
        direita=lambda q: .07 + .21 * vai(q, 19, 57) - .19 * vai(q, 84, 144)
        + .13 * vai(q, 366, 408) - .14 * vai(q, 450, 503),
        esquerda=lambda q: .18 + .76 * vai(q, 34, 96)
        - .71 * vai(q, 151, 226) + .42 * vai(q, 269, 324)
        - .40 * vai(q, 438, 510)
    )
    garra(z)
    z.fecha = lambda q: .78 + .10 * vai(q, 35, 83) - .12 * vai(q, 161, 220)
    _peixe_seco_v3esc11(z)
    z.vida = .91
    z.sacode = [149, 261, 364, 482]
    tomba(z, [(1, 0), (48, -4), (93, 3), (143, 0),
              (196, -3), (249, 2), (309, -4), (369, 1),
              (418, 4), (470, -2), (D, 0)])

    chefes, familias = [], []
    oferta = (-.78, .23, h0 + .58 - alt(-.78, .23))
    dados = ((.20, 1.48, .51, .77, 232, -.53, 262),
             (1.62, 1.64, .55, .70, 319, -.35, 282),
             (3.06, 1.44, .50, .735, 399, -.60, 248))
    for i, (x, y, r, e, momento, Y, gfinal) in enumerate(dados):
        abrigo(x, y, r, 270 + (-6, 5, -3)[i], 'barro', False)
        X = x + (.015, -.035, .025)[i]
        inicio = (54, 96, 137)[i]
        y_ini = (.245, .335, .235)[i]
        dur = round((y_ini - Y) * 60 / (.45 * e))
        chegada = inicio + dur
        meio = inicio + dur // 2
        pontos = [(1, X, y_ini, 208 + 7 * i),
                  (inicio - 23, X, y_ini, 193),
                  (inicio, X, y_ini, 180),
                  (meio, X, (y_ini + Y) * .5, 180),
                  (chegada, X, Y, 180),
                  (chegada + 24, X, Y, 219),
                  (momento + 14, X, Y, 250 + i * 4),
                  (momento + 53, X, Y, gfinal),
                  (momento + 88, X, Y, gfinal + (12, -15, 19)[i]),
                  (momento + 126, X, Y, gfinal - (8, 5, -7)[i])]
        ultimo = pontos[-1][0]
        while ultimo + 61 < D:
            ultimo += 61
            pontos.append((ultimo, X, Y, gfinal + (9 if len(pontos) % 2 else -11)))
        if pontos[-1][0] < D:
            pontos.append((D, X, Y, gfinal + (3, -12, 8)[i]))
        pontos.sort(key=lambda p: p[0])

        a = caranguejo(
            esc=e, clara=True, rota=pontos,
            faz=[('vira', momento - 29, .88 + .07 * i)]
        )
        a.vida = .84 + .13 * i
        a.olhe = [(1, z), (36 + 14 * i, oferta),
                  (85 + 16 * i, z), (132 + 21 * i, oferta),
                  (184 + 19 * i, z), (momento - 18, oferta),
                  (momento + 5, (X, Y, 2.4)),
                  (momento + 45, (X, Y, 3.45)),
                  (momento + 78, (X, Y - .24, .12)),
                  (momento + 111, z)]
        if i == 0:
            a.olhe += [(389, (1.60, -.35, .28)), (445, (3.08, -.60, .27)),
                       (497, z), (532, (X, y - .5, .23))]
        elif i == 1:
            a.olhe += [(461, (3.08, -.60, .27)), (511, z)]
        else:
            a.olhe += [(282, (1.60, -.35, .25)), (348, z), (531, (X, y - .5, .20))]
        a.olhe.sort(key=lambda p: p[0])
        a.sacode = [75 + i * 31, 175 + i * 48]
        a.susto = [48 + i * 29]
        _pinca_esc11(
            a, lambda q, m=momento, i=i:
            (17 + 3 * i) * vai(q, m - 40, m - 8)
            + (25 - 4 * i) * vai(q, m + 17, m + 54)
            - (29 - 2 * i) * vai(q, m + 83, m + 125)
            + 9 * vai(q, m + 141, m + 176)
        )
        _converte_peito_v3esc11(a, pontos, momento)
        tomba(a, [(1, 0), (inicio, 3 - 2 * i),
                  (meio, -4 + i), (chegada, 2),
                  (momento + 3, -7 + i), (momento + 38, 1),
                  (momento + 73, 5 - i), (momento + 112, 0),
                  (D, 2 - 2 * i)])
        chefes.append(a)

        parentes = []
        for j, dx in enumerate((-.305, .305)):
            xx = x + dx
            esc = .375 + .025 * ((i + 2 * j) % 3)
            yi = y - r - .265 - .025 * j
            yf = .19 + .095 * j + .055 * (i % 2)
            ini = 166 + 43 * i + 22 * j
            n = round((yi - yf) * 60 / (.45 * esc))
            fim = ini + n
            rota_u = [(1, xx, yi, 223 + 13 * j),
                      (52 + 8 * i, xx, yi, 206 - 8 * j),
                      (117 + 13 * i, xx, yi, 193),
                      (ini, xx, yi, 180),
                      (ini + n // 2, xx, (yi + yf) * .5, 180),
                      (fim, xx, yf, 180),
                      (fim + 35, xx, yf, 225 + 8 * j),
                      (fim + 72, xx, yf, 262 + 11 * j)]
            ultimo = rota_u[-1][0]
            while ultimo + 63 < D:
                ultimo += 63
                rota_u.append((ultimo, xx, yf, 267 + (-1 if j else 1) * (8 + i * 4)))
            if rota_u[-1][0] < D:
                rota_u.append((D, xx, yf, 259 + j * 16 - 3 * i))
            u = caranguejo(esc=esc, clara=True, rota=rota_u)
            u.vida = .76 + .11 * j + .035 * i
            u.olhe = [(1, a), (60 + 11 * i + 8 * j, z),
                      (119 + 13 * i + 12 * j, oferta),
                      (174 + 16 * i + 9 * j, a),
                      (232 + 22 * i + 11 * j, z),
                      (momento + 23 + j * 14, a),
                      (momento + 81 + j * 12, (xx, yf, 2.2)),
                      (momento + 116 + j * 12, z)]
            if i < 2:
                u.olhe += [(404 + 19 * i + 12 * j, chefes[0]),
                           (467 + 13 * j, a), (520 + 8 * j, z)]
            u.olhe.sort(key=lambda p: p[0])
            u.susto = [momento + 22 + 14 * j]
            u.sacode = [105 + 17 * i + 19 * j, momento + 102 + 13 * j]
            _pinca_esc11(
                u, lambda q, m=momento, j=j:
                (23 + 8 * j) * vai(q, m + 49 + 15 * j, m + 90 + 15 * j)
                - (14 + 4 * j) * vai(q, m + 115 + 15 * j, m + 155 + 15 * j)
            )
            _faixa_peito_v3esc11(u, rota_u, momento + 91 + 17 * j)
            parentes.append(u)
        familias.append(parentes)

    z.olhe = [(1, chefes[0]), (42, chefes[2]), (78, oferta),
              (119, chefes[0]), (164, chefes[1]), (213, chefes[0]),
              (257, chefes[0]), (305, chefes[1]), (351, familias[1][0]),
              (395, chefes[2]), (439, chefes[2]), (481, familias[2][0]),
              (529, chefes[0])]

    fundo = [(-2.65, 3.63, 301), (-1.89, 3.88, 292),
             (-1.12, 3.65, 280), (-.35, 3.96, 286),
             (.44, 3.68, 265), (1.24, 3.94, 251),
             (2.08, 3.69, 254), (2.91, 3.92, 240),
             (3.73, 3.63, 247), (4.48, 3.98, 231),
             (-2.27, 4.65, 294), (-.76, 4.69, 276),
             (.82, 4.71, 261), (2.46, 4.69, 248),
             (4.05, 4.72, 239)]
    multidao('caranguejo', fundo, esc=.48, moldes=3, clara=True)
    _chao_faixa_esc11()
    luz((1, .88, .66), .50, -2.15, 2.20,
        lambda q: 69 + 53 * vai(q, 218, 433), 2.5, (.82, -.30, .22))

    cena(1, 181, (-1.13, .38, h0 + .56 - alt(-1.13, .38), 1.87), 'busto',
         mundo=296, altura=.76, lente=78, deriva=-10,
         aproxima=.105, desloc=.01, f=7.1)
    cena(182, 365, (.215, -.53, .185, .83), 'inteiro',
         mundo=274, altura=.42, lente=93, deriva=-7,
         aproxima=.17, desloc=0, f=7.1)
    cena(366, D, (.73, 1.02, .51, 1.60), 'aberto',
         mundo=271, altura=2.74, lente=54, deriva=7,
         aproxima=-.17, desloc=0, f=10)
