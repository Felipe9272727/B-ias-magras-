def _q_praia(t):
    return max(1, min(D, round(D * t)))


def _anda_praia(x, y, destino, a, b, olhar=270):
    return [(1, x, y, olhar), (_q_praia(a), x, y, olhar), (_q_praia(b), destino, y, olhar), (D, destino, y, olhar)]


def _pedra_praia(comida):
    pedra(.31, -.04, .64, .5, afunda=.13, achata=.38)
    return concha(.31, -.04, .145, 60, z=topo(.31, -.04), comida=comida)


def _nome_praia(o):
    nomes = [o.name, getattr(o.data, 'name', '')]
    nomes.extend(m.name for m in getattr(o.data, 'materials', ()) if m)
    return ' '.join(nomes).lower()


def _emite_praia(o):
    for m in getattr(o.data, 'materials', ()):
        if not m or not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            if n.type == 'EMISSION':
                return True
            if n.type == 'BSDF_PRINCIPLED':
                e = n.inputs.get('Emission Strength')
                if e and (e.is_linked or e.default_value > .01):
                    return True
    return False


def _some_praia(antes, a, b, tipo, tigela=None):
    for o in tuple(bpy.data.objects):
        if o in antes or o == tigela:
            continue
        nome = _nome_praia(o)
        if tipo == 'fogo' and o.type == 'LIGHT':
            energia = o.data.energy
            cada(lambda q, o=o, e=energia: setattr(o.data, 'energy', e * (1 - vai(q, a, b)) * (1 + .08 * math.sin(q * .31))))
            continue
        if o.type not in ('MESH', 'CURVE', 'SURFACE', 'META', 'VOLUME'):
            continue
        if tipo == 'fogo':
            if not (_emite_praia(o) or any(s in nome for s in ('chama', 'flame', 'faisca', 'faísca', 'brasa', 'fumac', 'fumaç'))):
                continue
        elif tipo == 'agua':
            if not (o.parent == tigela or any(s in nome for s in ('agua', 'água', 'water', 'liquid'))):
                continue
        elif tipo == 'espiral':
            if not (any(s in nome for s in ('espiral', 'spiral', 'taru', 'ouro', 'dourad', 'gold', 'marca')) or o.type == 'CURVE'):
                continue
            if o.type == 'MESH' and len(o.data.materials) > 2:
                continue
        escala = tuple(o.delta_scale)
        desloc = tuple(o.delta_location)
        espessura = getattr(o.data, 'bevel_depth', 0)
        def _anima_praia(q, o=o, escala=escala, desloc=desloc, espessura=espessura):
            k = vai(q, a, b)
            o.hide_render = k >= .999
            if tipo == 'agua':
                o.delta_location = (desloc[0], desloc[1], desloc[2] - .055 * k)
                o.delta_scale = (escala[0] * (1 - .92 * k), escala[1] * (1 - .92 * k), escala[2])
            elif tipo == 'espiral' and espessura:
                o.data.bevel_depth = espessura * (1 - k)
            else:
                o.delta_scale = tuple(v * max(.001, 1 - k) for v in escala)
        cada(_anima_praia)


def _taru_praia(x, y, olhar, esc, a, b, **opcoes):
    z = caranguejo(x, y, olhar, esc, espiral_=True, **opcoes)
    apaga_espiral(z, a, b)
    return z


def _tocha_praia(x, y, alto, tam, a, b):
    antes = set(bpy.data.objects)
    tocha(x, y, alto, tam)
    _some_praia(antes, _q_praia(a), _q_praia(b), 'fogo')


def _batida_praia(x, y, giro, t):
    c = concha(x, y, .135, giro)
    g = c.rotation_euler.z
    a = _q_praia(t)
    cada(lambda q: setattr(c.rotation_euler, 'z', g + .095 * math.sin(max(0, q - a) * .55) * math.exp(-max(0, q - a) * .085)))



































# --- redirigido na reuniao 7 (praia0)
def p_00c():
    lugar('praia', 'tarde', furos=[(-.78, .76, .32, .26)], sem=17,
          livre=lambda x, y: abs(x) > 2.8 or y > 2.5)
    vulcao()
    c = _pedra_praia(True)
    h = c.location.z - alt(.31, -.04)

    doente = caranguejo(
        -.78, .76, 324, .52, clara=True, base='doente',
        rota=[(1, -.78, .76, 314),
              (62, -.78, .76, 326),
              (136, -.78, .76, 326),
              (212, -.78, .76, 319),
              (D, -.78, .76, 317)],
        faz=[('larga', 142, .62)])
    estado(doente, 'doente', 1, D + 60, .95)
    estado(doente, 'caido', 191, D + 60, .48)
    doente.vida = .36
    doente.frio = .28
    doente.olhe = [(1, None), (39, (.31, -.04, h + .09)),
                   (117, (.31, -.04, h + .12)),
                   (173, (.31, -.04, h + .04)),
                   (224, None)]
    tomba(doente, [(1, 8), (43, 8), (86, 2), (129, 3),
                   (157, 9), (181, 6), (208, 16), (D, 17)])

    ultimo = caranguejo(
        -1.21, 1.16, 334, .52, clara=True,
        rota=[(1, -1.21, 1.16, 334),
              (69, -1.09, 1.40, 334),
              (143, -.96, 1.66, 334),
              (217, -.83, 1.92, 334),
              (D, -.70, 2.19, 334)])
    ultimo.olhe = [(1, (-.65, 2.4, .12)), (73, None)]
    ultimo.vida = .65

    luz((1, .86, .69), -.8, -1.8, 1.7, 95, 2.5, (0, 0, .16))

    # A borda da concha fica entre a câmera e os olhos no fundo da toca.
    cena(1, D, (.255, .005, h + .076, .39), 'inteiro',
         mundo=340, altura=1.98, lente=86, deriva=-9,
         aproxima=.12, desloc=0, f=13)


def p_02i():
    lugar('praia', mar=True, pedras=18,
          livre=lambda x, y: abs(x) > 6.5 or y > 3.4, sem=21)
    vulcao()

    pai = pinguim(
        -.46, .37, 270, 1.08, faixa=True, penas_=False,
        rota=[(1, -.46, .37, 270),
              (51, -.46, .05, 270),
              (91, -.46, .05, 218),
              (155, -.46, .05, 239),
              (226, -.46, .05, 263),
              (298, -.46, .05, 240),
              (D, -.46, .05, 226)],
        faz=[('canta', 30, 1.18), ('nega', 217, .72)])
    filho = pinguim(
        -1.20, -.58, 55, .55, faixa=True, penas_=False,
        rota=[(1, -1.20, -.58, 55),
              (51, -1.20, -.58, 55),
              (117, -1.08, -.40, 55),
              (174, -.97, -.25, 55),
              (234, -.97, -.25, 28),
              (302, -.97, -.25, 61),
              (D, -.97, -.25, 45)],
        faz=[('canta', 115, 1.32)])
    pai.olhe = [(1, (-.75, -.52, .12)), (31, filho),
                (105, None), (161, filho), (232, None), (301, filho)]
    filho.olhe = [(1, (-.72, -.25, .1)), (53, pai),
                  (134, None), (196, pai), (269, None), (319, pai)]
    pai.sacode = [18, 148]
    filho.susto = [56]
    filho.sacode = [137]

    p = polvo(
        .43, .12, 251, .91, anel=True, perna=False,
        rota=[(1, .43, .12, 251),
              (68, .43, .12, 271),
              (111, .43, .12, 305),
              (167, .43, .12, 331),
              (239, .43, .12, 304),
              (307, .43, .12, 280),
              (D, .43, .12, 297)])
    pequeno = polvo(
        1.49, -.51, 144, .40, anel=True, perna=False,
        passo=54, alto=.07,
        rota=[(1, 1.49, -.51, 144),
              (77, 1.49, -.51, 144),
              (119, 1.29, -.37, 144),
              (159, 1.10, -.23, 144),
              (221, 1.10, -.23, 171),
              (291, 1.10, -.23, 139),
              (D, 1.10, -.23, 155)])
    p.olhe = [(1, (-.1, -.4, .12)), (78, pequeno),
              (145, (.85, -.20, .15)), (198, pequeno),
              (265, None), (320, pequeno)]
    pequeno.olhe = [(1, None), (100, p), (156, (.85, -.20, .15)),
                    (222, p), (284, None), (328, p)]
    p.sacode = [82, 249]
    pequeno.susto = [105]
    braco(p, 7, Vector((.86, -.20, alt(.86, -.20) + .15)),
          78, 166, .35)
    braco(pequeno, 0, Vector((.88, -.22, alt(.88, -.22) + .135)),
          103, 184, .22)

    taru = _taru_praia(
        4.02, .04, 270, .89, 275, 326,
        rota=[(1, 3.62, .04, 270),
              (61, 3.62, .04, 270),
              (121, 3.80, .04, 270),
              (155, 4.02, .04, 270),
              (198, 4.02, .04, 285),
              (239, 4.02, .04, 304),
              (271, 4.02, .04, 281),
              (317, 4.02, .04, 272),
              (D, 4.02, .04, 272)],
        faz=[('vira', 65, .83), ('larga', 261, .72)])
    cria = caranguejo(
        5.18, -.04, 270, .39,
        rota=[(1, 5.18, -.04, 270),
              (72, 5.18, -.04, 288),
              (140, 5.18, -.04, 270),
              (183, 4.98, -.04, 270),
              (242, 4.81, -.04, 270),
              (292, 4.67, -.04, 270),
              (D, 4.67, -.04, 230)])
    taru.olhe = [(1, None), (68, cria), (142, None),
                 (191, cria), (232, (4.26, -.20, .28)),
                 (278, cria), (314, (4.25, -.22, .035))]
    cria.olhe = [(1, taru), (76, None), (145, taru),
                 (213, (4.26, -.20, .28)),
                 (266, taru), (302, (4.25, -.22, .04))]
    taru.sacode = [199]
    cria.susto = [223, 294]
    tomba(taru, [(1, 0), (73, 3), (140, 0), (202, -3),
                 (235, -9), (253, 4), (266, -7), (281, 7),
                 (302, 3), (329, 10), (D, 9)])

    luz((1, .89, .73), .2, 1.6, 3.5, 165, 5, (0, 0, .25))

    # O arco contínuo passa da faixa ao anel quando os braços se encontram.
    cena(1, 190, (-.015, .015, .46, 1.03), 'busto',
         mundo=236, altura=.69, lente=74, deriva=58,
         aproxima=.09, desloc=0, f=8)
    cena(191, D, (4.20, -.125, .245, .64), 'inteiro',
         mundo=307, altura=.42, lente=105, deriva=-12,
         aproxima=.28, desloc=0, f=5.6)


def p_03d():
    lugar('praia', mar=True, pedras=20, sem=31,
          livre=lambda x, y: abs(x) > 2.9 or y > 2.5)
    vulcao()
    pedra(-2.22, .65, .89, 1.2, afunda=.19, achata=1.14)

    claro = caranguejo(
        -.35, .05, 205, .88, clara=True,
        rota=[(1, -.35, .05, 205),
              (53, -.35, .05, 248),
              (94, -.35, .05, 292),
              (131, -.35, .05, 257),
              (172, -.35, .05, 302),
              (213, -.35, .05, 270),
              (269, .02, .05, 270),
              (323, .38, .05, 270),
              (D, .70, .05, 270)],
        faz=[('vira', 36, .82), ('vira', 132, 1.05)])
    vizinho = caranguejo(
        -1.12, .51, 270, .68,
        rota=[(1, -1.12, .51, 270),
              (62, -1.12, .51, 270),
              (111, -1.37, .51, 270),
              (154, -1.59, .51, 270),
              (203, -1.59, .51, 311),
              (264, -1.59, .51, 284),
              (327, -1.59, .51, 243),
              (D, -1.59, .51, 230)],
        faz=[('vira', 197, .74)])
    outro = caranguejo(
        .42, 1.13, 270, .61,
        rota=[(1, .42, 1.13, 270),
              (79, .42, 1.13, 270),
              (140, .14, 1.13, 270),
              (204, -.15, 1.13, 270),
              (262, -.41, 1.13, 270),
              (319, -.41, 1.13, 226),
              (D, -.41, 1.13, 195)])

    claro.olhe = [(1, (-.9, .3, .1)), (34, (1.5, -.85, 2.8)),
                  (90, vizinho), (132, (1.5, -.85, 2.8)),
                  (191, (2.8, .05, .12)), (247, None),
                  (302, (3.5, .05, .18)), (351, None)]
    vizinho.olhe = [(1, claro), (62, (-2.22, .65, .24)),
                    (134, None), (189, claro), (257, None),
                    (313, (-2.22, .65, .15))]
    outro.olhe = [(1, None), (85, claro), (157, None),
                  (215, vizinho), (276, (-2.22, .65, .1)), (341, None)]
    vizinho.susto = [60]
    vizinho.sacode = [153, 293]
    outro.susto = [88]
    claro.sacode = [118, 208, 330]
    tomba(claro, [(1, 2), (39, -4), (73, -13), (99, -5),
                  (127, 6), (150, -9), (178, -15),
                  (211, 0), (255, 3), (306, -2), (D, 1)])
    tomba(vizinho, [(1, 0), (59, 0), (76, 11),
                    (113, 5), (161, 9), (221, 2), (D, 1)])

    luz((1, .88, .63), 1.5, -.85, 2.8,
        lambda q: 90 + 85 * vai(q, 22, 92) - 38 * vai(q, 103, 128)
        + 42 * vai(q, 136, 177), 1.6, (-.35, .05, .18))

    cena(1, 185, claro, 'busto', lado=-78, altura=3.8,
         lente=40, deriva=37, aproxima=.13, desloc=.025, f=7.1)
    cena(186, D, claro, 'aberto', mundo=238, altura=.14,
         lente=68, deriva=11, aproxima=-.13, desloc=.20, f=8)


def p_03g():
    lugar('praia', 'tarde', pedras=16, sem=32, sobe=(2.2, .65, 4),
          livre=lambda x, y: abs(x) > 2.8 or y > 2.1)
    vulcao()

    antes = set(bpy.data.objects)
    c = concha(.02, -.42, .18, 25, agua=True)
    _some_praia(antes, 28, 146, 'agua', c)
    giro = c.rotation_euler.z
    cada(lambda q: setattr(
        c, 'location',
        (.02 - .29 * vai(q, 131, 195),
         -.42 - .13 * vai(q, 131, 195),
         alt(.02 - .29 * vai(q, 131, 195),
             -.42 - .13 * vai(q, 131, 195)) - .005)))
    cada(lambda q: setattr(
        c.rotation_euler, 'z',
        giro - .31 * vai(q, 131, 195)
        + .04 * math.sin(max(0, q - 195) * .43)
        * math.exp(-max(0, q - 195) * .09)))

    lider = caranguejo(
        .43, .08, 270, .76, clara=True,
        rota=[(1, .43, .08, 270),
              (39, .22, .08, 270),
              (84, .22, .08, 244),
              (124, .22, .08, 236),
              (164, .22, .08, 270),
              (224, .56, .08, 270),
              (292, .95, .08, 270),
              (360, 1.34, .08, 270),
              (D, 1.74, .08, 270)],
        faz=[('larga', 56, .88), ('vira', 134, 1.08)])
    meio = caranguejo(
        -.54, .15, 270, .71, clara=True,
        rota=[(1, -.54, .15, 270),
              (58, -.54, .15, 297),
              (115, -.54, .15, 311),
              (161, -.54, .15, 270),
              (186, -.54, .15, 270),
              (250, -.20, .15, 270),
              (314, .14, .15, 270),
              (378, .48, .15, 270),
              (D, .76, .15, 270)],
        faz=[('vira', 87, .86)])
    ultimo = caranguejo(
        -1.27, .26, 270, .65, clara=True,
        rota=[(1, -1.27, .26, 270),
              (72, -1.27, .26, 294),
              (140, -1.27, .26, 303),
              (190, -1.27, .26, 270),
              (211, -1.27, .26, 270),
              (274, -.96, .26, 270),
              (306, -.96, .26, 233),
              (339, -.96, .26, 270),
              (385, -.74, .26, 270),
              (D, -.52, .26, 270)],
        faz=[('vira', 285, .92)])

    lider.olhe = [(1, (.02, -.42, .09)), (64, meio),
                  (96, (.02, -.42, .04)), (142, (-.24, -.54, .02)),
                  (171, (2.7, .08, .1)), (226, meio),
                  (284, (3.1, .08, .1)), (345, None),
                  (398, (3.8, .08, .16))]
    meio.olhe = [(1, lider), (75, (.02, -.42, .06)),
                 (148, lider), (194, ultimo), (236, lider),
                 (297, ultimo), (354, lider), (410, None)]
    ultimo.olhe = [(1, meio), (81, (.02, -.42, .06)),
                   (137, None), (188, meio), (247, (-.55, .1, .01)),
                   (282, (-.27, -.55, .035)), (328, meio),
                   (375, lider), (417, None)]
    lider.sacode = [122, 240, 378]
    meio.susto = [153]
    meio.sacode = [218, 330]
    ultimo.susto = [208, 283]
    ultimo.sacode = [335]
    tomba(lider, [(1, 0), (42, 4), (84, 9), (111, 5),
                  (144, 12), (168, -5), (202, 0), (D, 0)])
    tomba(ultimo, [(1, 0), (213, 0), (270, 3), (291, 10),
                   (314, 7), (335, -3), (369, 0), (D, 0)])

    luz((1, .82, .62), -1.5, 1.8, 2.4, 105, 3, (.1, .1, .18))

    cena(1, 171, (.065, -.285, .125, .36), 'busto',
         mundo=278, altura=.39, lente=17, deriva=-13,
         aproxima=.055, desloc=0, f=9)
    cena(172, D, [ultimo, lider], 'inteiro',
         mundo=227, altura=.48, lente=72, deriva=12,
         aproxima=-.12, desloc=.12, f=8)


def p_04c():
    lugar('praia', 'tarde', pedras=14, sem=41, sobe=(2.5, 1.2, 5),
          livre=lambda x, y: abs(x) > 2.7 or y > 2.1)
    vulcao()

    c = concha(.02, -.15, .145, 75, comida=True)
    nacos = [o for o in c.children if 'naco' in _nome_praia(o)]
    for o in c.children:
        o.hide_render = o not in nacos[:2]

    # Duas metades encostadas atravessam a tigela. Uma volta.
    for i, o in enumerate(nacos[:2]):
        o.parent = None
        o.scale = (.87, .87, .87)
        cada(lambda q, o=o, i=i: setattr(
            o, 'location',
            (.02 - .060 + .125 * vai(q, 104, 166)
             - (.130 * vai(q, 235, 294) if i else 0)
             + .002 * math.sin(q * .73) * vai(q, 96, 116)
             * (1 - vai(q, 155, 171)),
             -.15 + (.019 if i else -.019),
             c.location.z + .026
             + .023 * ((-.060 + .125 * vai(q, 104, 166)
                        - (.130 * vai(q, 235, 294) if i else 0)) / .065) ** 2
             + .009 * math.sin(math.pi * vai(q, 104, 166))
             + (.009 * math.sin(math.pi * vai(q, 235, 294)) if i else 0))))

    oferece = caranguejo(
        -.91, .04, 270, .80, clara=True,
        rota=[(1, -.91, .04, 270),
              (46, -.64, .04, 270),
              (86, -.40, .04, 270),
              (119, -.40, .04, 315),
              (158, -.40, .04, 327),
              (207, -.40, .04, 304),
              (260, -.40, .04, 319),
              (318, -.40, .04, 291),
              (D, -.40, .04, 312)],
        faz=[('larga', 98, .83), ('vira', 277, .75)])
    recebe = caranguejo(
        .53, .09, 223, .69, clara=True,
        rota=[(1, .53, .09, 223),
              (57, .53, .09, 252),
              (108, .53, .09, 212),
              (145, .53, .09, 225),
              (189, .53, .09, 225),
              (210, .53, .09, 270),
              (228, .44, .09, 270),
              (251, .44, .09, 216),
              (298, .44, .09, 207),
              (345, .44, .09, 236),
              (D, .44, .09, 215)],
        faz=[('larga', 229, .88)])
    espera = caranguejo(
        -.17, 1.02, 270, .51, clara=True,
        rota=[(1, -.17, 1.02, 270),
              (62, .07, 1.02, 270),
              (117, .07, 1.02, 239),
              (180, .07, 1.02, 280),
              (242, .07, 1.02, 302),
              (307, .07, 1.02, 270),
              (D, -.22, 1.02, 270)])

    estado(oferece, 'fome', 1, 91, .78)
    estado(oferece, 'fome', 304, D + 50, .65)
    estado(recebe, 'fome', 1, 114, .85)
    estado(recebe, 'medo', 133, 203, .53)
    estado(espera, 'fome', 1, D + 50, .88)

    oferece.olhe = [(1, recebe), (57, (.02, -.15, .055)),
                    (110, (-.04, -.15, .045)), (151, recebe),
                    (211, (.085, -.15, .05)), (267, recebe),
                    (302, (-.045, -.15, .05)), (355, recebe)]
    recebe.olhe = [(1, None), (46, oferece),
                   (94, (.02, -.15, .055)), (135, (.53, .09, 2.5)),
                   (178, oferece), (213, (.085, -.15, .055)),
                   (258, oferece), (296, (-.045, -.15, .045)),
                   (341, oferece)]
    espera.olhe = [(1, oferece), (74, recebe), (137, None),
                   (161, recebe), (230, (.02, -.15, .04)),
                   (299, oferece), (354, None)]

    oferece.sacode = [83, 185, 290]
    recebe.susto = [134]
    recebe.sacode = [203, 317]
    espera.susto = [157]
    tomba(oferece, [(1, 3), (55, 7), (86, 4), (104, 9),
                    (114, 5), (126, 10), (139, 6), (151, 11),
                    (169, 3), (211, 6), (250, 4), (278, -3),
                    (307, 7), (344, 3), (D, 5)])
    tomba(recebe, [(1, 3), (70, 6), (113, 2), (137, -7),
                   (171, -6), (202, 0), (230, 5), (253, 11),
                   (283, 4), (307, 1), (351, 4), (D, 2)])

    facho('chatgpt', recebe, 111, forte=.93, raio=.48)
    luz((1, .84, .68), -1.9, 1.7, 1.9, 85, 2.8, (0, 0, .15))

    cena(1, 158, (-.055, -.095, .115, .67), 'busto',
         mundo=292, altura=1.92, lente=68, deriva=-19,
         aproxima=.17, desloc=0, f=8)
    cena(159, D, recebe, 'inteiro', lado=34, altura=.29,
         lente=76, deriva=-14, aproxima=-.54, desloc=.18, f=6.3)


def p_05i():
    lugar('praia', 'tarde', furos=[(-.78, .76, .32, .26)], sem=17,
          livre=lambda x, y: abs(x) > 5.5 or y > 3)
    vulcao()
    c = _pedra_praia(True)
    h = c.location.z - alt(.31, -.04)

    doente = caranguejo(
        -.78, .76, 324, .52, clara=True, base='doente',
        rota=[(1, -.78, .76, 317),
              (68, -.78, .76, 326),
              (139, -.78, .76, 317),
              (208, -.78, .76, 308),
              (276, -.78, .76, 324),
              (338, -.78, .76, 335),
              (403, -.78, .76, 318),
              (473, -.78, .76, 309),
              (549, -.78, .76, 318),
              (619, -.78, .76, 309),
              (692, -.78, .76, 320),
              (764, -.78, .76, 313),
              (837, -.78, .76, 322),
              (895, -.78, .76, 314),
              (D, -.78, .76, 311)],
        faz=[('larga', 82, .64), ('doente', 186, .68),
             ('doente', 378, .62), ('doente', 607, .58),
             ('doente', 801, .65)])
    estado(doente, 'doente', 1, D + 60, 1)
    estado(doente, 'caido', 379, D + 60, .54)
    doente.vida = .52
    doente.frio = .57
    cada(lambda q: setattr(doente, 'frio',
                           .57 + .39 * vai(q, 307, 394)))
    doente.olhe = [(1, (.31, -.04, h + .09)),
                   (64, (.31, -.04, h + .13)), (118, None),
                   (177, (-.78, .76, 2.6)), (239, (.31, -.04, h + .08)),
                   (302, (-.78, .76, 3.4)), (353, (-.78, .76, 4.8)),
                   (395, None), (456, (-1.51, -.62, .24)),
                   (529, None), (604, (.31, -.04, h + .06)),
                   (676, None), (742, (-1.51, -.62, .27)),
                   (815, None), (881, (.31, -.04, h + .04))]
    doente.susto = [331, 702]
    doente.sacode = [142, 281, 424, 562, 754, 856]
    tomba(doente, [(1, 8), (55, 3), (87, 6), (121, 13),
                   (164, 7), (221, 10), (270, 4), (312, 8),
                   (346, 2), (368, 15), (401, 10), (442, 19),
                   (506, 14), (566, 18), (631, 13), (688, 17),
                   (723, 12), (775, 19), (833, 14), (887, 20), (D, 18)])
    facho('chatgpt', doente, 1, 307, forte=1.05, raio=.34)

    novo = caranguejo(
        -2.76, -.62, 270, .88, clara=True, frio=1,
        rota=[(1, -2.76, -.62, 270),
              (62, -2.36, -.62, 270),
              (121, -2.36, -.62, 309),
              (175, -2.36, -.62, 270),
              (239, -1.94, -.62, 270),
              (291, -1.94, -.62, 270),
              (356, -1.51, -.62, 270),
              (392, -1.51, -.62, 316),
              (438, -1.51, -.62, 342),
              (493, -1.51, -.62, 303),
              (547, -1.51, -.62, 271),
              (608, -1.51, -.62, 247),
              (654, -1.51, -.62, 278),
              (697, -1.51, -.62, 321),
              (747, -1.51, -.62, 281),
              (795, -1.51, -.62, 241),
              (848, -1.51, -.62, 270),
              (886, -1.26, -.62, 270),
              (D, -.98, -.62, 270)],
        faz=[('vira', 89, .77), ('vira', 379, .84),
             ('larga', 647, .79), ('vira', 739, .85)])
    novo.vida = 1.18
    novo.frio = .10
    cada(lambda q: setattr(
        novo, 'frio', .10 + .19 * vai(q, 640, 690)
        - .25 * vai(q, 714, 786)))
    novo.olhe = [(1, (-1.51, -.62, .12)), (65, doente),
                 (132, None), (196, doente), (253, (-.78, .76, 2.8)),
                 (311, doente), (358, (-.78, .76, 4.6)),
                 (403, doente), (456, (-2.1, -1.45, .17)),
                 (514, (-1.4, -1.48, .15)), (574, None),
                 (628, (-1.32, -.83, .24)), (680, (-.2, .5, 2.5)),
                 (726, (-1.3, -.85, .23)), (781, None),
                 (822, doente), (863, (.5, -.62, .12)), (913, None)]
    novo.susto = [355]
    novo.sacode = [158, 286, 417, 570, 710, 810]
    tomba(novo, [(1, 0), (66, -3), (124, 2), (182, 0),
                 (246, 4), (308, 0), (355, -7), (387, -3),
                 (430, 3), (492, 0), (554, -3), (606, 1),
                 (643, 4), (670, -9), (696, -14), (726, 4),
                 (748, 10), (781, -7), (804, -3), (838, 0),
                 (883, 2), (D, 0)])

    crias = []
    for i, (x, y, esc) in enumerate(((-3.21, -1.43, .43),
                                      (-3.89, -1.37, .47),
                                      (-3.57, -1.94, .38))):
        v = .45 * esc / 60
        pts = [(1, x, y, 270)]
        for q in range(75, D, 75):
            pts.append((q, x + v * (q - 1), y, 270))
        pts.append((D, x + v * (D - 1), y, 270))
        z = caranguejo(x, y, 270, esc, clara=True, rota=pts)
        z.vida = 1.23
        z.olhe = [(1, None), (118 + 13 * i, novo),
                  (201 + 13 * i, None), (344 + 14 * i, doente),
                  (418 + 12 * i, None), (473 + 17 * i, novo),
                  (547 + 15 * i, None), (625 + 13 * i, novo),
                  (716 + 14 * i, None), (821 + 17 * i, novo)]
        z.susto = [378 + 16 * i]
        z.sacode = [179 + 17 * i, 498 + 19 * i,
                    692 + 21 * i, 854 + 13 * i]
        crias.append(z)

    luz((.77, .84, 1), -2.6, .85, 2.5, 90, 3, (-.78, .76, .16))
    luz((.64, .80, 1), -.35, .42, 2.2,
        lambda q: 68 + 57 * vai(q, 612, 692),
        2.6, (-1.51, -.62, .18))

    # A lembrança começa no fundo da toca, sem repetir a pedra em primeiro plano.
    cena(1, 156, doente, 'busto', lado=64, altura=1.30,
         lente=95, deriva=-14, aproxima=.13, desloc=.06, f=5)
    cena(157, 314, [novo, doente], 'inteiro', mundo=218,
         altura=1.68, lente=68, deriva=12, aproxima=.16, f=7.1)
    cena(315, 468, novo, 'olhos', mundo=252, altura=.73,
         lente=98, deriva=-10, aproxima=.08, desloc=.15, f=5.6)

    # A expansão atravessa o quadro enquanto o adulto continua no mesmo lugar.
    cena(469, 623, [novo, crias[0], crias[1], crias[2]], 'aberto',
         mundo=298, altura=.16, lente=55, deriva=-14,
         aproxima=.19, desloc=.05, f=8)
    cena(624, 778, novo, 'busto', lado=128, altura=2.15,
         lente=82, deriva=-25, aproxima=.18, desloc=.035, f=5.6)
    cena(779, D, novo, 'inteiro', mundo=244, altura=.34,
         lente=108, deriva=5, aproxima=-.12, desloc=.11, f=3.2)


def p_05j():
    lugar('praia', 'tarde', furos=[(-.78, .76, .32, .26)], sem=17,
          livre=lambda x, y: abs(x) > 2.8 or y > 2.5)
    vulcao()
    c = _pedra_praia(True)
    h = c.location.z - alt(.31, -.04)

    # O vento alcança a comida intacta.
    g = random.Random(517)
    areia_ = liso('poeira_da_concha', (.48, .32, .17),
                  (.78, .64, .43), .86, 34)
    for i in range(14):
        r = g.uniform(.0013, .0032)
        o = malha_('poeira', *_bola(r, 6, g), areia_)
        a = 133 + i * 13 + g.randrange(10)
        b = a + g.randrange(65, 105)
        y = g.uniform(-.073, .073)
        z = g.uniform(.092, .126)
        cada(lambda q, o=o, a=a, b=b, y=y, z=z: setattr(
            o, 'location',
            (.31 - .23 + .47 * vai(q, a, b),
             -.04 + y + .012 * math.sin(q * .12),
             c.location.z + z + .022 * math.sin(math.pi * vai(q, a, b))
             + .003 * math.sin(q * .39))))
        cada(lambda q, o=o, a=a, b=b: setattr(
            o, 'hide_render', q < a or q > b))

    luz((1, .86, .69), -.8, -1.8, 1.7, 95, 2.5, (0, 0, .16))

    cena(1, 153, (-.78, .76, .085, .45), 'inteiro',
         mundo=303, altura=2.35, lente=86, deriva=-9,
         aproxima=.15, desloc=0, f=9)
    cena(154, 306, (.31, -.04, h + .074, .43), 'busto',
         mundo=327, altura=.97, lente=105, deriva=8,
         aproxima=-.18, desloc=0, f=6.3)
    cena(307, D, (-.095, .235, .105, .76), 'aberto',
         mundo=330, altura=1.34, lente=55, deriva=-7,
         aproxima=-.21, desloc=0, f=13)


def p_05l():
    lugar('praia', 'tarde', pedras=15, sem=54, sobe=(2.6, .9, 5),
          livre=lambda x, y: abs(x) > 3.9 or y > 2.4)
    vulcao()

    krabu = _taru_praia(
        -1.05, .02, 270, .83, 302, 404, clara=True,
        rota=[(1, -1.05, .02, 270),
              (68, -.63, .02, 270),
              (135, -.215, .02, 270),
              (199, .18, .02, 270),
              (214, .275, .02, 270),
              (249, .275, .02, 293),
              (284, .275, .02, 310),
              (317, .275, .02, 287),
              (344, .275, .02, 270),
              (410, .685, .02, 270),
              (474, 1.085, .02, 270),
              (496, 1.22, .02, 270),
              (515, 1.22, .02, 252),
              (538, 1.22, .02, 270),
              (599, 1.60, .02, 270),
              (662, 1.99, .02, 270),
              (726, 2.39, .02, 270),
              (D, 2.74, .02, 270)],
        faz=[('vira', 222, .79), ('larga', 298, .69)])

    krabu.vida = .77
    krabu.olhe = [(1, (1.9, .02, .12)),
                  (63, None), (126, (2.8, .02, .15)),
                  (188, (.48, -.22, .19)),
                  (226, (.48, -.22, .27)),
                  (267, (-1.65, .11, .14)),
                  (304, (.46, -.23, .10)),
                  (348, (3.2, .02, .12)),
                  (412, None), (466, (3.6, .02, .16)),
                  (498, (-1.6, .2, .18)),
                  (536, (4.2, .02, .15)),
                  (603, None), (671, (4.8, .02, .12)),
                  (744, None)]
    krabu.sacode = [95, 205, 329, 520]
    tomba(krabu, [(1, 1), (64, -3), (128, 2), (182, -2),
                  (214, -5), (245, -11), (270, -7),
                  (291, -12), (305, 3), (318, 9),
                  (335, 5), (360, 1), (412, -2),
                  (469, 2), (496, 6), (514, 4), (539, 0),
                  (603, -2), (665, 1), (726, -1), (D, 0)])

    espiral_chao(.46, -.245, r=.115, voltas=2.25,
                 desenha=(280, 351), apaga=(611, 683), giro=32)

    luz((1, .81, .55), -.7, 1.7, 2.0,
        lambda q: 115 - 31 * vai(q, 344, 675),
        2.2, (.35, 0, .18))

    cena(1, 201, krabu, 'aberto', mundo=249, altura=.17,
         lente=105, deriva=8, aproxima=.27, desloc=.19, f=6.3)
    cena(202, 377, (.435, -.155, .235, .61), 'busto',
         mundo=313, altura=.57, lente=112, deriva=-12,
         aproxima=.11, desloc=0, f=5.6)

    # A teleobjetiva fica para trás. Krabu atravessa sozinho a margem do quadro.
    cena(378, 632, (.455, .02, .215, .33), 'inteiro',
         mundo=237, altura=.62, lente=118, deriva=4,
         aproxima=-.17, desloc=0, f=6.3)
    cena(633, D, (.46, -.245, .018, .49), 'busto',
         mundo=296, altura=2.5, lente=80, deriva=-5,
         aproxima=-.13, desloc=0, f=11)

# --- redirigido na reuniao 7 (praia1)
def _pinca_praia1(z, lado, alvo, peso):
    osso = z.arm.pose.bones['pinca_' + lado + '_mao']
    n = 1
    pai = osso.parent
    while pai and pai.name != 'corpo' and n < 3:
        n += 1
        pai = pai.parent
    guia = bpy.data.objects.new('guia_pinca', None)
    sc.collection.objects.link(guia)
    guia.empty_display_size = .025
    ik = osso.constraints.new('IK')
    ik.target = guia
    ik.chain_count = n
    ik.use_tail = True
    ik.use_stretch = False
    def _move_praia1(q):
        guia.location = alvo(q)
        ik.influence = s01(peso(q))
    cada(_move_praia1)
    return guia


def _toques_praia1(z, x, y, giro, tempos, lado='D'):
    c = concha(x, y, .135, giro)
    rx, ry, rz = tuple(c.rotation_euler)
    h = alt(x, y)
    def _pulso_praia1(q):
        return sum(vai(q, t - 15, t) * (1 - vai(q, t, t + 10)) for t in tempos)
    def _ponta_praia1(q):
        k = _pulso_praia1(q)
        return Vector((x + .022 * (1 - k), y + .036, h + .185 - .113 * k))
    def _vibra_praia1(q):
        v = sum(math.sin((q - t) * .76) * math.exp(-(q - t) * .105)
                for t in tempos if q >= t)
        c.rotation_euler = (rx + .048 * v, ry - .032 * v, rz + .095 * v)
    _pinca_praia1(z, lado, _ponta_praia1,
                  lambda q: vai(q, tempos[0] - 39, tempos[0] - 17) *
                  (1 - vai(q, tempos[-1] + 13, tempos[-1] + 43)))
    cada(_vibra_praia1)
    return c


def _corte_praia1(x, y, t):
    h = alt(x, y)
    mt = liso('pedra_cortada', (.19, .17, .15), (.43, .39, .34), .76, 32)
    original = peixe(x, y, .39, 0, seco=True)
    original.hide_render = True
    original.hide_viewport = True
    material_peixe = original.data.materials[0]
    N = 14
    V = [tuple(v.co) for v in original.data.vertices]
    for lado in (-1, 1):
        contorno = [(0, -.087), (.123, -.105), (.193, -.058),
                    (.201, .042), (.137, .098), (0, .083)]
        contorno = [(lado * u, v) for u, v in contorno]
        if lado < 0:
            contorno.reverse()
        vertices = [(u, v, w) for w in (.004, .087) for u, v in contorno]
        faces = [tuple(range(5, -1, -1)), tuple(range(6, 12))]
        faces += [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]
        bloco = malha_('pedra_partida', vertices, faces, mt, False)
        bis = bloco.modifiers.new('aresta', 'BEVEL')
        bis.width = .003
        bis.segments = 2
        j0, j1 = (0, 10) if lado < 0 else (10, 20)
        verts = V[j0 * N:(j1 + 1) * N]
        faces = [(j * N + i, j * N + (i + 1) % N,
                  (j + 1) * N + (i + 1) % N, (j + 1) * N + i)
                 for j in range(j1 - j0) for i in range(N)]
        faces += [tuple(range(N - 1, -1, -1)),
                  tuple(range((j1 - j0) * N, (j1 - j0 + 1) * N))]
        metade = malha_('meio_peixe', verts, faces, material_peixe)
        def _cai_praia1(q, lado=lado, bloco=bloco, metade=metade):
            k = vai(q, t, t + 29)
            u = vai(q, t + 3, t + 39)
            v = max(0, q - t - 29)
            ressalto = .013 * abs(math.sin(v * .34)) * math.exp(-v * .105) if v else 0
            dx = lado * (.079 * k + .017 * u)
            dy = (.034 if lado < 0 else -.026) * k
            base = mix(h, alt(x + dx, y + dy), k)
            bloco.location = (x + dx, y + dy, base + .027 * math.sin(math.pi * k) + ressalto)
            bloco.rotation_euler = (.045 * k, lado * .055 * k, lado * .17 * k)
            fx = x + lado * (.106 * k + .055 * u)
            fy = y - .112 * u + lado * .038 * k
            metade.location = (fx, fy, mix(h + .116, alt(fx, fy) + .024, u)
                                + .074 * math.sin(math.pi * u) + ressalto)
            metade.rotation_euler = (1.35 + lado * .39 * u, lado * .13 * u, lado * .32 * k)
        cada(_cai_praia1)


def _chama_praia1(x, y, alto, tam, cor, a, b, lenha=False):
    antes = set(bpy.data.objects)
    viva = fogo(x, y, tam, forca=17) if lenha else tocha(x, y, alto, tam)
    viva['k'] = lambda q: .002 + .998 * vai(q, a, b)
    mt = None
    for o in tuple(bpy.data.objects):
        if o in antes:
            continue
        if o.type == 'LIGHT':
            o.data.color = cor
        elif o.type == 'MESH' and o.name.startswith('chama') and o.data.materials:
            if mt is None:
                mt = o.data.materials[0].copy()
                nt = mt.node_tree
                em = next((n for n in nt.nodes if n.type == 'EMISSION'), None)
                if em:
                    entrada = em.inputs['Color']
                    if entrada.links:
                        fonte = entrada.links[0].from_socket
                        nt.links.new(mistura(nt, .86, fonte, cor), entrada)
                    else:
                        entrada.default_value = (*cor, 1)
            o.data.materials[0] = mt
    return viva


def _concha_final_praia1():
    c = _pedra_praia(False)
    c.data.materials[0] = liso('concha_branca', (.73, .69, .61), (.98, .94, .85),
                               .31, 18, 0, .28)
    return c


def _vento_praia1(a, b, quantidade=32):
    g = random.Random(1417)
    mt = liso('graos_de_areia', (.43, .29, .16), (.79, .63, .44), .8, 25)
    for i in range(quantidade):
        inicio = a + g.uniform(0, (b - a) * .65)
        fim = min(b, inicio + g.uniform(24, 52))
        x = g.uniform(-.89, -.56)
        y = g.uniform(-.61, -.12)
        d = g.uniform(.52, .87)
        dz = g.uniform(.004, .022)
        o = malha_('grao', *_bola(g.uniform(.0011, .0028), 4, g), mt)
        def _sopra_praia1(q, o=o, inicio=inicio, fim=fim, x=x, y=y, d=d, dz=dz):
            o.hide_render = q < inicio or q >= fim
            if not o.hide_render:
                k = s01((q - inicio) / max(1, fim - inicio))
                X = x + d * k
                Y = y + .045 * k + .012 * math.sin(k * 7)
                o.location = (X, Y, alt(X, Y) + .003 + dz * abs(math.sin(k * 8)))
        cada(_sopra_praia1)


def p_06b():
    lugar('praia', 'neve', furos=[(-.97, .83, .35, .26)], sem=61,
          livre=lambda x, y: abs(x) > 3.3 or y > 3.2)
    vulcao()
    doente = caranguejo(-.42, .02, 294, .78, clara=True, frio=1,
                        base='doente',
                        rota=[(1, -.42, .02, 288), (68, -.42, .02, 277),
                              (134, -.42, .02, 291), (194, -.42, .02, 303),
                              (246, -.42, .02, 292), (306, -.42, .02, 286),
                              (D, -.42, .02, 294)])
    cuidador = caranguejo(1.26, .06, 270, .82, clara=True, frio=1,
                          rota=[(1, 1.26, .06, 270), (19, 1.26, .06, 270),
                                (86, .853, .06, 270), (155, .432, .06, 270),
                                (169, .36, .06, 270), (212, .36, .06, 251),
                                (271, .36, .06, 240), (324, .36, .06, 253),
                                (D, .36, .06, 256)],
                          faz=[('larga', 205, .78)])
    estado(doente, 'doente', 1, D + 60, .93)
    doente.frio = .92
    cuidador.frio = .34
    doente.vida = .75
    cuidador.vida = 1.15
    doente.olhe = [(1, (-.60, -.24, .02)), (45, cuidador),
                   (103, (.45, -.17, .08)), (166, (.01, -.17, .09)),
                   (192, cuidador), (211, (-.066, -.17, .09)),
                   (264, cuidador), (310, (-.10, -.16, .10))]
    cuidador.olhe = [(1, doente), (56, (.61, -.17, .08)), (113, doente),
                     (149, (.03, -.17, .09)), (185, doente),
                     (238, (-.08, -.17, .10)), (283, doente), (328, None)]
    doente.susto = [184]
    cuidador.sacode = [35, 252]
    tomba(doente, [(1, 9), (57, 15), (89, 10), (145, 14),
                   (184, 18), (213, 12), (259, 7), (302, 9), (D, 6)])
    c = concha(.90, -.17, .145, 55, comida=True)
    def _tigela_praia1(q):
        x = cuidador.onde(q)[0] - .36 - .093 * vai(q, 199, 243)
        y = -.17 + .026 * vai(q, 215, 253)
        h = alt(x, y) + .012 + .023 * vai(q, 118, 166) + .041 * vai(q, 199, 242)
        return Vector((x, y, h))
    def _entrega_praia1(q):
        c.location = _tigela_praia1(q)
        c.rotation_euler.y = -.06 * vai(q, 124, 165) + .085 * vai(q, 200, 241)
        doente.frio = .92 - .53 * vai(q, 216, 302)
    cada(_entrega_praia1)
    _pinca_praia1(cuidador, 'D',
                  lambda q: _tigela_praia1(q) + Vector((.105, .027, .069)),
                  lambda q: .96 * (1 - vai(q, 207, 241)))
    _pinca_praia1(doente, 'E',
                  lambda q: _tigela_praia1(q) + Vector((-.103, .023, .068)),
                  lambda q: vai(q, 198, 224))
    facho('chatgpt', cuidador, 1, 256, forte=.83, raio=.48)
    for i, (x, y, g, e) in enumerate(((-1.88, .21, 312, .59),
                                      (-1.74, 1.33, 298, .53),
                                      (-.43, 1.65, 264, .62),
                                      (.42, 1.32, 250, .57),
                                      (1.32, 1.54, 235, .63),
                                      (2.02, .64, 247, .52))):
        z = caranguejo(x, y, g, e, clara=True, frio=.45)
        z.frio = .32
        z.olhe = [(1, None), (61 + i * 9, cuidador), (198 + i * 7, doente)]
        z.sacode = [96 + 12 * i, 268 + 6 * i]
    cena(1, 165, [cuidador, doente], 'inteiro', mundo=304, altura=1.65,
         lente=64, deriva=-12, aproxima=.19, desloc=.04, f=5.6)
    cena(166, D, doente, 'busto', lado=24, altura=.32, lente=76,
         deriva=-8, aproxima=.09, desloc=.23, f=5.6)


def p_08a():
    lugar('praia', 'tarde', pedras=18, sem=81,
          livre=lambda x, y: abs(x) > 3.5 or y > 3)
    vulcao()
    abrigo(.05, 1.02, .56, 270, 'barro', False)
    pequeno = caranguejo(.05, -.58, 0, .43, clara=True,
                         rota=[(1, .05, -.58, 0), (57, .05, -.401, 0),
                               (127, .05, -.176, 0), (197, .05, .049, 0),
                               (260, .05, .251, 0), (321, .05, .448, 0),
                               (345, .05, .478, 0), (371, .05, .449, 0),
                               (426, .05, .267, 0), (497, .05, .040, 0),
                               (552, .05, -.137, 0), (D, .05, -.137, 318)],
                         faz=[('larga', 282, .85), ('vira', 523, .83)])
    maior = caranguejo(-.99, .02, 270, .70, clara=True,
                       rota=[(1, -.99, .02, 270), (63, -.99, .02, 270),
                             (129, -.645, .02, 270), (175, -.41, .02, 270),
                             (221, -.41, .02, 309), (296, -.41, .02, 338),
                             (363, -.41, .02, 303), (425, -.41, .02, 270),
                             (492, -.758, .02, 270), (553, -.758, .02, 301),
                             (D, -.758, .02, 318)],
                       faz=[('larga', 161, .83), ('vira', 393, .9)])
    irmao = caranguejo(-.158, .821, 270, .35, clara=True,
                       rota=[(1, -.158, .821, 270), (85, -.158, .821, 284),
                             (153, -.158, .821, 270), (223, -.158, .821, 270),
                             (268, -.118, .821, 270), (338, -.118, .821, 270),
                             (389, -.118, .821, 284), (461, -.118, .821, 269),
                             (539, -.118, .821, 279), (D, -.118, .821, 268)],
                       faz=[('larga', 230, .93), ('vira', 414, .84)])
    irma = caranguejo(.258, .821, 270, .35, clara=True,
                      rota=[(1, .258, .821, 270), (74, .258, .821, 256),
                            (146, .258, .821, 270), (238, .258, .821, 270),
                            (282, .218, .821, 270), (349, .218, .821, 270),
                            (408, .218, .821, 252), (478, .218, .821, 270),
                            (546, .218, .821, 258), (D, .218, .821, 270)],
                      faz=[('vira', 254, .86), ('larga', 447, .85)])
    fundo = caranguejo(.05, 1.178, 270, .34, clara=True)
    fundo.olhe = [(1, irmao), (83, irma), (168, pequeno), (247, irmao),
                  (316, pequeno), (389, irma), (470, pequeno), (549, irmao)]
    fundo.sacode = [115, 306, 493]
    pequeno.olhe = [(1, maior), (60, (.05, .49, .09)), (124, irmao),
                    (193, irma), (249, fundo), (310, irmao), (358, irma),
                    (402, maior), (469, (.05, .43, .07)), (535, maior),
                    (583, (.05, -.44, .02))]
    maior.olhe = [(1, pequeno), (77, irmao), (147, pequeno), (212, irma),
                  (277, pequeno), (345, irmao), (398, pequeno),
                  (460, (.05, .45, .08)), (527, pequeno), (590, None)]
    irmao.olhe = [(1, irma), (64, pequeno), (132, maior), (201, pequeno),
                  (268, irma), (328, pequeno), (394, fundo),
                  (459, pequeno), (531, irma), (587, None)]
    irma.olhe = [(1, fundo), (70, irmao), (137, pequeno), (219, irmao),
                 (280, pequeno), (350, irmao), (407, fundo),
                 (470, pequeno), (548, irmao), (591, None)]
    irmao.susto = [240]
    irma.susto = [259]
    pequeno.susto = [348]
    maior.sacode = [97, 368, 508]
    estado(pequeno, 'medo', 338, 486, .75)
    tomba(pequeno, [(1, 0), (173, 0), (216, -7), (260, 2), (317, 9),
                    (347, 5), (368, 27), (392, 16), (419, 23),
                    (455, 8), (493, 0), (547, -6), (D, 0)])
    tomba(irmao, [(1, 0), (217, 0), (249, -10), (294, -5),
                  (338, -9), (381, -4), (432, 0)])
    tomba(irma, [(1, 0), (237, 0), (267, 12), (315, 6),
                 (364, 10), (408, 4), (452, 0)])
    for i, (x, y, e, dx) in enumerate(((-1.47, -.65, .43, .62),
                                        (.98, -.59, .40, -.52),
                                        (-1.62, .72, .46, .57),
                                        (1.54, .44, .48, -.55),
                                        (1.91, 1.12, .45, -.57))):
        a = 28 + 28 * i
        b = a + round(abs(dx) * 60 / (.45 * e))
        z = caranguejo(x, y, 270, e, clara=True,
                       rota=[(1, x, y, 270), (a, x, y, 270),
                             (b, x + dx, y, 270), (b + 61, x + dx, y, 288),
                             (D, x + dx, y, 263)])
        z.olhe = [(1, mayor) for mayor in (maior,)] + [(a + 53, pequeno),
                  (304 + i * 8, irmao), (407 + i * 9, pequeno), (547, None)]
        z.sacode = [174 + 13 * i, 464 + 10 * i]
    luz((1, .86, .67), .9, -2.2, 2.4, 115, 3, (0, .1, .19))
    cena(1, 190, [maior, pequeno, irmao, irma], 'aberto', mundo=237,
         altura=2.2, lente=51, deriva=11, aproxima=.22, f=6.3)
    cena(191, 374, (.05, .408, .105, .23), 'inteiro', mundo=90,
         altura=.53, lente=19, deriva=0, aproxima=.04, desloc=0, f=8)
    cena(375, D, [pequeno, maior], 'busto', mundo=309, altura=.12,
         lente=70, deriva=-9, aproxima=-.18, desloc=.08, f=5.6)


def p_09a():
    lugar('praia', 'tarde', sobe=(.92, 2.6, 3.4), pedras=18, sem=91,
          livre=lambda x, y: abs(x) > 3.6 or y > 3.5)
    vulcao()
    estrela(-.36, .76, .34, calor=4.5)
    operador = caranguejo(-1.19, .05, 270, .82, clara=True,
                          rota=[(1, -1.19, .05, 270), (29, -1.19, .05, 270),
                                (99, -.76, .05, 270), (169, -.33, .05, 270),
                                (188, -.224, .05, 270), (249, -.224, .05, 277),
                                (314, -.224, .05, 285), (363, -.224, .05, 272),
                                (426, -.224, .05, 297), (496, -.224, .05, 318),
                                (546, -.224, .05, 295), (605, -.224, .05, 280),
                                (671, -.224, .05, 270), (741, -.654, .05, 270),
                                (793, -.654, .05, 296), (D, -.654, .05, 310)],
                          faz=[('larga', 201, .73), ('larga', 487, .81),
                               ('vira', 625, .8)])
    vizinho = caranguejo(1.32, .15, 270, .64, clara=True,
                         rota=[(1, 1.32, .15, 270), (53, 1.32, .15, 270),
                               (124, .98, .15, 270), (197, .63, .15, 270),
                               (224, .53, .15, 270), (280, .53, .15, 241),
                               (337, .53, .15, 251), (365, .53, .15, 270),
                               (427, .827, .15, 270), (487, .827, .15, 235),
                               (557, .827, .15, 214), (628, .827, .15, 237),
                               (692, .827, .15, 270), (756, .52, .15, 270),
                               (D, .52, .15, 239)],
                         faz=[('vira', 372, 1.08), ('larga', 735, .84)])
    operador.olhe = [(1, (-.36, .76, .24)), (67, vizinho),
                     (121, (-.36, .76, .22)), (179, (0, -.285, .13)),
                     (240, (.02, -.25, .34)), (296, (0, -.285, .12)),
                     (342, (0, -.285, .025)), (399, vizinho),
                     (459, (.04, -.18, .28)), (522, (.08, -.16, .30)),
                     (582, (0, -.285, .04)), (644, vizinho),
                     (706, (0, -.285, .04)), (777, vizinho), (824, None)]
    vizinho.olhe = [(1, operador), (79, (-.36, .76, .22)), (148, operador),
                    (209, (0, -.285, .13)), (270, (.02, -.23, .29)),
                    (330, (0, -.285, .105)), (365, operador),
                    (410, (.14, -.40, .03)), (475, operador),
                    (543, (.05, -.20, .28)), (609, operador),
                    (673, (0, -.285, .05)), (737, operador),
                    (791, (-.14, -.37, .035)), (830, None)]
    operador.sacode = [107, 442, 598, 804]
    vizinho.susto = [365]
    vizinho.sacode = [257, 482, 663]
    estado(vizinho, 'medo', 363, 527, .95)
    tomba(vizinho, [(1, 0), (327, 0), (365, -3), (380, -19),
                    (412, -11), (452, -4), (485, 0), (702, 0), (739, 6), (784, 0)])
    _corte_praia1(0, -.285, 338)
    lamina = ferramenta('lamina', .62)
    segura(operador, lamina, 'pinca_E_mao', (0, .055, 0), (0, 0, 85))
    def _golpe_praia1(q):
        return (vai(q, 304, 340) * (1 - vai(q, 356, 416)))
    def _cabo_praia1(q):
        k = _golpe_praia1(q)
        u = vai(q, 423, 495)
        return Vector((.008 + .074 * u, -.167 + .047 * u,
                       alt(0, -.285) + .375 - .104 * k + .038 * u))
    _pinca_praia1(operador, 'E', _cabo_praia1,
                  lambda q: vai(q, 182, 236) * (1 - vai(q, 586, 655)))
    def _fio_praia1(q):
        w = vai(q, 210, 275) * (1 - vai(q, 433, 497))
        if w <= 0:
            return
        origem = _cabo_praia1(q)
        ponta = Vector((0, -.285, alt(0, -.285) + .006 + .104 * (1 - _golpe_praia1(q))))
        direcao = (ponta - origem).normalized()
        rot = direcao.to_track_quat('Y', 'X')
        lamina.location = lamina.location.lerp(origem, w)
        lamina.rotation_quaternion = lamina.rotation_quaternion.slerp(rot, w)
    PRESOS.append(_fio_praia1)
    multidao('caranguejo',
             [(x, y, 255 + 12 * (i % 4))
              for i, (x, y) in enumerate(((-3.1, .32), (-2.53, .69),
                                           (-1.98, 1.33), (-2.82, 1.63),
                                           (-1.31, 1.91), (1.48, 1.42),
                                           (2.12, .82), (2.75, .45),
                                           (2.53, 1.52), (3.13, 1.23),
                                           (1.91, 2.11), (3.21, 2.04)))],
             esc=.49, clara=True)
    luz((1, .83, .62), -.6, -1.8, 2.3, 125, 2.4, (-.32, .18, .17))
    cena(1, 181, [operador, vizinho], 'aberto', mundo=247, altura=.25,
         lente=56, deriva=12, aproxima=.21, f=6.3)
    cena(182, 365, (0, -.285, .127, .38), 'inteiro', mundo=315,
         altura=1.25, lente=96, deriva=-7, aproxima=.17, desloc=0, f=8)
    cena(366, 519, vizinho, 'olhos', lado=38, altura=.69, lente=105,
         deriva=-6, aproxima=-.12, desloc=.14, f=4.5)
    cena(520, 679, operador, 'busto', lado=-42, altura=.42, lente=84,
         deriva=9, aproxima=.11, desloc=.18, f=5.6)
    cena(680, D, (0, -.215, .075, .73), 'inteiro', mundo=245,
         altura=2.45, lente=66, deriva=11, aproxima=-.25, desloc=0, f=8)


def p_11g():
    lugar('praia', 'tarde', pedras=15, sem=117,
          livre=lambda x, y: abs(x) > 3.8 or y > 3.4)
    vulcao()
    for x in (-1.35, 1.35):
        abrigo(x, 1.17, .48, 270, 'barro', False)
    familia = caranguejo(-.77, .37, 270, .62, clara=True,
                         rota=[(1, -.77, .37, 270), (24, -.77, .37, 270),
                               (93, -1.09, .37, 270), (164, -1.42, .37, 270),
                               (226, -1.42, .37, 301), (290, -1.42, .37, 334),
                               (365, -1.42, .37, 311), (433, -1.42, .37, 290),
                               (504, -1.42, .37, 316), (581, -1.42, .37, 338),
                               (653, -1.42, .37, 307), (726, -1.42, .37, 288),
                               (795, -1.42, .37, 270), (D, -1.42, .37, 293)],
                         faz=[('vira', 203, .78), ('larga', 746, .72)])
    vizinho = caranguejo(.75, .37, 270, .61, clara=True,
                         rota=[(1, .75, .37, 270), (48, .75, .37, 270),
                               (119, 1.075, .37, 270), (193, 1.41, .37, 270),
                               (251, 1.41, .37, 233), (315, 1.41, .37, 258),
                               (392, 1.41, .37, 223), (461, 1.41, .37, 249),
                               (533, 1.41, .37, 217), (585, 1.41, .37, 196),
                               (633, 1.41, .37, 222), (697, 1.41, .37, 202),
                               (770, 1.41, .37, 236), (836, 1.41, .37, 214),
                               (D, 1.41, .37, 228)],
                         faz=[('vira', 232, .78), ('larga', 609, .8),
                              ('larga', 767, .77)])
    chama = caranguejo(-1.29, -.27, 270, .84, clara=True,
                       rota=[(1, -1.29, -.27, 270), (66, -.882, -.27, 270),
                             (129, -.485, -.27, 270), (174, -.202, -.27, 270),
                             (219, -.202, -.27, 231), (273, -.202, -.27, 280),
                             (325, -.202, -.27, 325), (375, -.202, -.27, 355),
                             (441, -.202, -.27, 330), (506, -.202, -.27, 355),
                             (564, -.202, -.27, 12), (617, -.202, -.27, 343),
                             (671, -.202, -.27, 300), (693, -.202, -.27, 270),
                             (755, -.592, -.27, 270), (820, -1.002, -.27, 270),
                             (D, -1.34, -.27, 270)],
                       faz=[('vira', 184, .76), ('larga', 298, .7),
                            ('larga', 430, .75), ('larga', 566, .78),
                            ('vira', 657, .83)])
    chama.olhe = [(1, familia), (61, vizinho), (121, familia),
                  (173, (-1.35, .70, .16)), (217, vizinho),
                  (263, (-.20, -.22, 2.6)), (318, familia),
                  (359, (-.18, -.25, 2.8)), (419, vizinho),
                  (477, familia), (538, vizinho), (574, (.16, -.25, 1.9)),
                  (627, vizinho), (681, familia), (739, vizinho),
                  (802, familia), (852, vizinho)]
    familia.olhe = [(1, chama), (75, (-1.35, .72, .16)), (143, chama),
                    (207, vizinho), (274, chama), (342, (-1.35, .73, .14)),
                    (413, chama), (488, vizinho), (551, chama),
                    (620, vizinho), (693, chama), (759, vizinho),
                    (824, chama), (862, None)]
    vizinho.olhe = [(1, familia), (69, (1.35, .72, .14)), (137, chama),
                    (211, (1.87, .28, .16)), (254, familia), (315, chama),
                    (383, (1.35, .72, .14)), (445, familia), (512, chama),
                    (557, (1.8, .08, .09)), (584, chama), (642, familia),
                    (696, chama), (754, familia), (811, chama), (862, familia)]
    chama.sacode = [156, 245, 489, 708]
    familia.susto = [199]
    vizinho.susto = [211, 584]
    vizinho.sacode = [278, 421, 663]
    estado(chama, 'medo', 166, 351, .64)
    tomba(chama, [(1, 0), (138, 0), (175, 7), (203, -8), (241, 5),
                   (285, -5), (334, 0), (407, 3), (464, -4),
                   (528, 2), (581, -5), (637, 0), (701, 4), (753, 0)])
    facho('chatgpt', chama, 234, 698, forte=.91, raio=.52)
    _pinca_praia1(vizinho, 'D',
                  lambda q: Vector((1.16, .17, alt(1.16, .17) + .19
                                    + .115 * vai(q, 603, 631) * (1 - vai(q, 650, 682))
                                    + .075 * vai(q, 750, 771) * (1 - vai(q, 784, 816)))),
                  lambda q: vai(q, 586, 611) * (1 - vai(q, 812, 839)))
    multidao('caranguejo',
             [(s * (2.19 + .57 * j), .44 + .74 * k, 270 - s * (17 + 6 * j))
              for s in (-1, 1) for k in range(3) for j in range(3)],
             esc=.47, clara=True)
    luz((1, .86, .68), -1.7, -2.3, 2.3, 90, 3, (0, 0, .17))
    cena(1, 169, [chama, familia, vizinho], 'inteiro', mundo=296, altura=1.92,
         lente=55, deriva=-9, aproxima=.17, f=6.3)
    cena(170, 353, chama, 'busto', mundo=310, altura=.26, lente=85,
         deriva=-11, aproxima=.17, desloc=.15, f=4.5)
    cena(354, 559, chama, 'olhos', mundo=267, altura=.84, lente=105,
         deriva=5, aproxima=.09, desloc=.16, f=4)
    cena(560, 713, vizinho, 'busto', lado=43, altura=.46, lente=92,
         deriva=-9, aproxima=-.06, desloc=.22, f=5)
    cena(714, D, (0, .48, .19, 1.48), 'aberto', mundo=270, altura=1.25,
         lente=56, deriva=0, aproxima=-.18, desloc=0, f=8)


def p_11h():
    lugar('praia', 'tarde', pedras=15, sem=118,
          livre=lambda x, y: abs(x) > 3.5 or y > 3.3)
    vulcao()
    for x in (-1.35, 1.35):
        abrigo(x, 1.17, .48, 270, 'barro', False)
    esquerdo = caranguejo(-1.35, .30, 270, .77, clara=True,
                          rota=[(1, -1.35, .30, 292), (41, -1.35, .30, 270),
                                (104, -1.35, .30, 266), (151, -1.35, .30, 276),
                                (193, -1.35, .30, 310), (249, -1.35, .30, 333),
                                (305, -1.35, .30, 312), (354, -1.35, .30, 288),
                                (403, -1.35, .30, 270), (463, -1.56, .30, 270),
                                (D, -1.56, .30, 313)])
    direito = caranguejo(1.35, .30, 270, .77, clara=True,
                         rota=[(1, 1.35, .30, 249), (68, 1.35, .30, 274),
                               (109, 1.35, .30, 243), (158, 1.35, .30, 210),
                               (195, 1.35, .30, 242), (218, 1.35, .30, 270),
                               (271, 1.35, .30, 274), (319, 1.35, .30, 262),
                               (371, 1.35, .30, 220), (424, 1.35, .30, 270),
                               (479, 1.55, .30, 270), (D, 1.55, .30, 226)])
    a, b, c, d = 62, 134, 232, 304
    _toques_praia1(esquerdo, -1.56, .024, 35, (a, b), 'D')
    _toques_praia1(direito, 1.14, .024, 120, (c, d), 'D')
    esquerdo.olhe = [(1, direito), (32, (-1.56, .024, .07)),
                     (86, direito), (109, (-1.56, .024, .07)),
                     (153, direito), (214, (1.35, .68, .16)),
                     (251, direito), (282, (1.14, .024, .07)),
                     (328, direito), (389, (-1.56, .024, .07)),
                     (449, direito), (512, (-1.35, .72, .13))]
    direito.olhe = [(1, (1.35, .71, .14)), (83, esquerdo),
                    (114, (1.14, .024, .07)), (155, esquerdo),
                    (207, (1.14, .024, .07)), (254, esquerdo),
                    (280, (1.14, .024, .07)), (325, esquerdo),
                    (387, (1.35, .68, .12)), (447, esquerdo), (505, None)]
    direito.susto = [83]
    direito.sacode = [157, 367]
    esquerdo.susto = [252]
    esquerdo.sacode = [328, 486]
    estado(esquerdo, 'medo', 145, 329, .72)
    tomba(esquerdo, [(1, 0), (46, -3), (62, 6), (76, 0),
                      (118, -3), (134, 6), (150, 0), (190, -8),
                      (241, -5), (263, -9), (315, -4), (354, 0)])
    tomba(direito, [(1, 0), (85, 5), (122, 0), (159, 8), (203, 0),
                     (216, -3), (232, 6), (246, 0), (288, -3),
                     (304, 6), (321, 0), (376, 4), (414, 0)])
    facho('chatgpt', esquerdo, 1, 353, forte=.65, raio=.45)
    multidao('caranguejo',
             [(s * (2.49 + .55 * j), .68 + .73 * k, 270 - s * 24)
              for s in (-1, 1) for k in range(3) for j in range(2)],
             esc=.45, clara=True)
    luz((1, .84, .65), -.8, -2.2, 2.0, 85, 3, (0, 0, .13))
    cena(1, 181, (-1.48, .122, .135, .51), 'busto', mundo=236,
         altura=.46, lente=88, deriva=7, aproxima=.12, desloc=0, f=6.3)
    cena(182, 350, direito, 'inteiro', mundo=307, altura=.17,
         lente=82, deriva=-8, aproxima=.19, desloc=.08, f=6.3)
    cena(351, D, (0, .56, .18, .79), 'geral', mundo=270,
         altura=1.52, lente=45, deriva=0, aproxima=-.12, desloc=0, f=8)


def p_13b():
    lugar('praia', 'noite', sobe=(1.65, 2.8, 3.5), pedras=16, sem=132,
          livre=lambda x, y: abs(x) > 3.7 or y > 3.8)
    vulcao()
    estrela(.02, .27, .31, calor=2.1)
    for x, y, a, b in ((-1.12, .64, 92, 148),
                       (.08, 1.06, 184, 242),
                       (1.13, .65, 282, 348)):
        viva = tocha(x, y, .55, .18)
        viva['k'] = lambda q, a=a, b=b: 1 - vai(q, a, b)
    guarda = caranguejo(-1.29, -.16, 270, .76, clara=True,
                        rota=[(1, -1.29, -.16, 270), (28, -1.29, -.16, 270),
                              (83, -1.19, -.16, 270), (131, -1.19, -.16, 322),
                              (174, -1.19, -.16, 270), (238, -.826, -.16, 270),
                              (299, -.48, -.16, 270), (345, -.48, -.16, 237),
                              (389, -.48, -.16, 270), (D, -.93, -.16, 270)],
                        faz=[('larga', 76, .86), ('larga', 217, .73),
                             ('vira', 365, .77)])
    vizinho = caranguejo(.95, -.08, 270, .72, clara=True,
                          rota=[(1, .95, -.08, 250), (66, .95, -.08, 228),
                                (125, .95, -.08, 258), (174, .95, -.08, 270),
                                (220, .702, -.08, 270), (258, .51, -.08, 270),
                                (305, .51, -.08, 299), (354, .51, -.08, 270),
                                (417, .85, -.08, 270), (D, 1.125, -.08, 270)],
                          faz=[('vira', 164, .85), ('larga', 269, .84),
                               ('larga', 357, .71)])
    concha(.71, -.442, .143, 112)
    guarda.olhe = [(1, (-1.12, .64, .63)), (57, (.02, .27, .20)),
                   (91, (-1.12, .64, .61)), (149, vizinho),
                   (202, (.08, 1.06, .60)), (246, vizinho),
                   (301, (1.13, .65, .59)), (351, vizinho),
                   (403, (-1.67, -.35, .04)), (455, None)]
    vizinho.olhe = [(1, (.02, .27, .19)), (59, guarda),
                    (121, (-1.12, .64, .60)), (166, guarda),
                    (211, (.08, 1.06, .60)), (261, (.71, -.442, .04)),
                    (304, (1.13, .65, .62)), (350, (.71, -.442, .03)),
                    (393, guarda), (439, (1.85, -.22, .04))]
    guarda.sacode = [52, 187, 329, 423]
    vizinho.susto = [165]
    vizinho.sacode = [255, 373]
    facho('chatgpt', guarda, 17, 322, forte=1.08, raio=.51)
    _pinca_praia1(guarda, 'E',
                  lambda q: Vector((guarda.onde(q)[0] + .21, -.27,
                                    alt(guarda.onde(q)[0] + .21, -.27)
                                    + .31 - .205 * vai(q, 137, 185))),
                  lambda q: .85 * (1 - vai(q, 188, 226)))
    _pinca_praia1(vizinho, 'D',
                  lambda q: Vector((.70, -.38, alt(.70, -.38)
                                    + .235 - .16 * vai(q, 251, 292))),
                  lambda q: vai(q, 217, 253) * (1 - vai(q, 318, 363)))
    multidao('caranguejo',
             [(s * (1.91 + .59 * j), .21 + .73 * k, 270 - s * 27)
              for s in (-1, 1) for k in range(3) for j in range(3)],
             esc=.51, clara=True)
    luz((.54, .66, .89), .4, -2.4, 2.7, 105, 3.2, (0, 0, .16))
    cena(1, 156, [guarda, vizinho], 'aberto', mundo=203, altura=.52,
         lente=58, deriva=10, aproxima=.18, f=6.3)
    cena(157, 312, vizinho, 'busto', lado=44, altura=.75,
         lente=82, deriva=-8, aproxima=.08, desloc=.18, f=5.6)
    cena(313, D, (.08, .33, .255, 1.48), 'inteiro', mundo=297,
         altura=1.86, lente=58, deriva=-11, aproxima=-.24, desloc=0, f=8)


def p_14a():
    lugar('praia', 'noite', mar=True, pedras=22, sem=141,
          livre=lambda x, y: abs(x) > 8.5 or y > 3.4 or y < -4.8)
    vulcao()
    verde = (.26, 1, .72)
    azul = (.34, .58, 1)
    ambar = (1, .62, .28)
    _chama_praia1(-1.67, 1.35, .62, .16, ambar, 21, 52)
    _chama_praia1(.47, 1.59, .61, .16, azul, 44, 75)
    _chama_praia1(1.75, .64, .54, .16, azul, 93, 123)
    _chama_praia1(-1.37, -.47, .48, .16, verde, 67, 98)
    _chama_praia1(.04, .53, 0, .38, ambar, 105, 143, True)
    pontos_car = []
    pontos_pin = []
    pontos_pol = []
    for i in range(24):
        linha, coluna = divmod(i, 8)
        x = -7.0 + 2.0 * coluna + .21 * math.sin(i * 1.8)
        y = -3.66 + 1.84 * linha + .16 * math.cos(i * 2.3)
        if linha == 2 and abs(x) < 2.35:
            y = 1.12
            x = -2.64 if x < 0 else 2.64
        tipo = (coluna + 2 * linha) % 3
        cor = (verde, azul, ambar)[tipo]
        a = 1 + (i * 23) % 121
        _chama_praia1(x, y, .41 + .08 * (i % 3), .14 + .015 * (i % 4),
                        cor, a, a + 31)
        ponto = (x + .42, y - .34, 143 if tipo != 0 else 270)
        (pontos_car, pontos_pin, pontos_pol)[tipo].append(ponto)
    multidao('caranguejo', pontos_car, esc=.53, clara=True)
    multidao('pinguim', pontos_pin, esc=.73, faixa=True)
    multidao('polvo', pontos_pol, esc=.53, palido=.9)
    c = caranguejo(-.60, -.84, 270, .88, clara=True,
                   rota=[(1, -.60, -.84, 270), (62, -.982, -.84, 270),
                         (106, -.982, -.84, 232), (157, -.982, -.84, 270),
                         (221, -.56, -.84, 270), (284, -.144, -.84, 270),
                         (352, .304, -.84, 270), (396, .304, -.84, 298),
                         (D, .304, -.84, 319)],
                   faz=[('larga', 60, .9), ('vira', 193, .8),
                        ('larga', 339, .83)])
    z = pinguim(1.10, 1.12, 235, 1.14, faixa=True,
                rota=[(1, 1.10, 1.12, 210), (47, 1.10, 1.12, 144),
                      (97, 1.10, 1.12, 112), (153, 1.10, 1.12, 70),
                      (204, 1.10, 1.12, 352), (259, 1.10, 1.12, 322),
                      (323, 1.44, .85, 322), (373, 1.44, .85, 302),
                      (D, 1.44, .85, 322)],
                faz=[('canta', 173, .8)])
    garra(z)
    z.fecha = lambda q: .28 + .60 * vai(q, 187, 239) * (1 - vai(q, 319, 366))
    poe_asa(z, lambda q: .12 + .53 * vai(q, 168, 222) * (1 - vai(q, 286, 344)),
            lambda q: .10 + .26 * vai(q, 190, 243) - .30 * vai(q, 246, 309))
    p = polvo(-1.02, .64, 305, .79, anel=True, palido=.9,
              rota=[(1, -1.02, .64, 133), (51, -1.02, .64, 168),
                    (116, -1.02, .64, 227), (174, -1.02, .64, 288),
                    (231, -.72, .506, 336), (289, -.72, .506, 320),
                    (349, -.72, .506, 346), (403, -.72, .506, 309),
                    (D, -.72, .506, 327)], passo=68)
    braco(p, 0, lambda q: Vector((-.29, .37, alt(-.29, .37) + .07
                                   + .11 * vai(q, 228, 269) *
                                   (1 - vai(q, 286, 332)))),
          83, 348, .30)
    braco(p, 7, (-1.38, 1.04, alt(-1.38, 1.04) + .13), 1, 91, .28)
    c.olhe = [(1, (-1.37, -.47, .50)), (59, (-1.37, -.47, .20)),
              (118, (-1.37, -.47, .55)), (181, (-.68, -.84, .03)),
              (242, (.04, .53, .17)), (303, (.04, .53, .27)),
              (366, (.32, -.68, .03)), (411, (.04, .53, .24))]
    z.olhe = [(1, (.47, 1.59, .34)), (52, (.47, 1.59, .63)),
              (116, (.47, 1.59, .72)), (172, (1.75, .64, .22)),
              (234, (1.75, .64, .57)), (297, (1.75, .64, .17)),
              (352, (1.75, .64, .58)), (407, (1.75, .64, .41))]
    p.olhe = [(1, (-1.67, 1.35, .42)), (38, (-1.67, 1.35, .65)),
              (102, (-.57, .26, .08)), (157, (.04, .53, .23)),
              (216, (-.29, .37, .07)), (271, (.04, .53, .30)),
              (326, (-.29, .37, .09)), (387, (.04, .53, .23))]
    c.sacode = [135, 267, 389]
    z.sacode = [84, 257, 382]
    luz((.62, .75, 1), -.2, -2.4, 3.2, 175, 4, (0, .25, .37))
    cena(1, 218, (0, -1.05, .37, 1.67), 'geral', mundo=255,
         altura=5.7, lente=28, deriva=12, aproxima=.22, desloc=0, f=11)
    cena(219, D, [p, c, z], 'inteiro', mundo=292, altura=.24,
         lente=62, deriva=-10, aproxima=.13, desloc=.04, f=7.1)


def p_14g():
    lugar('praia', 'tarde', mar=True,
          furos=[(4.02, .24, 1.08, .095), (-.78, .76, .32, .26)],
          pedras=20, livre=lambda x, y: abs(x) > 6.8 or y > 3.6, sem=17)
    vulcao()
    z = pinguim(-4, .11, 292, 1.22, faixa=True,
                rota=[(1, -4, .11, 292), (65, -4, .11, 308),
                      (119, -4, .11, 286), (170, -4, .11, 269),
                      (228, -4, .11, 298), (291, -4, .11, 317),
                      (355, -4, .11, 293), (429, -4, .11, 307),
                      (498, -4, .11, 282), (566, -4, .11, 300),
                      (639, -4, .11, 316), (707, -4, .11, 291),
                      (D, -4, .11, 309)])
    garra(z)
    z.fecha = lambda q: .89 + .09 * math.sin(q * .057) ** 2
    segura(z, ferramenta('martelo', .47), 'asa_2.R', (0, .20, 0), (0, 0, 90))
    def _martelo_praia1(q):
        k = 1 - vai(q, 94, 135) * (1 - vai(q, 196, 242))
        return .12 + .48 * k * abs(math.sin((q + 13) * .044))
    poe_asa(z, lambda q: .52 - .25 * vai(q, 102, 147) *
            (1 - vai(q, 194, 239)), _martelo_praia1)
    pedra(-3.44, -.08, .40, 1, afunda=.14, achata=.57)
    fogo(-3.20, .66, .29)
    z.olhe = [(1, (-3.44, -.08, .15)), (52, (-3.56, -.13, .30)),
              (99, (-3.89, -.035, .65)), (143, (-4, -.035, .71)),
              (193, (-3.44, -.08, .15)), (247, (-3.20, .66, .25)),
              (309, (-3.44, -.08, .16)), (375, (-3.62, -.09, .28)),
              (444, (-3.44, -.08, .16)), (512, (-3.20, .66, .19)),
              (579, (-3.44, -.08, .15)), (646, (-3.61, -.15, .30)),
              (708, (-3.44, -.08, .15)), (761, (-3.20, .66, .23))]
    z.sacode = [83, 217, 358, 491, 628, 745]
    p = polvo(4.04, .26, 255, .91, anel=True, palido=.9,
              rota=[(1, 4.04, .26, 255), (68, 4.04, .26, 272),
                    (139, 4.04, .26, 246), (206, 4.04, .26, 268),
                    (256, 4.04, .26, 288), (306, 4.04, .26, 253),
                    (361, 4.04, .26, 238), (416, 4.04, .26, 261),
                    (466, 4.04, .26, 298), (521, 4.04, .26, 269),
                    (585, 4.04, .26, 247), (654, 4.04, .26, 274),
                    (719, 4.04, .26, 244), (D, 4.04, .26, 261)])
    aprendiz = polvo(5.12, -.27, 150, .48, palido=.9,
                     rota=[(1, 5.12, -.27, 150), (73, 5.12, -.27, 169),
                           (147, 5.12, -.27, 141), (219, 5.12, -.27, 163),
                           (287, 5.12, -.27, 143), (344, 5.12, -.27, 172),
                           (401, 5.12, -.27, 187), (456, 4.81, -.31, 187),
                           (510, 4.81, -.31, 152), (576, 4.81, -.31, 171),
                           (642, 4.81, -.31, 151), (712, 4.81, -.31, 177),
                           (D, 4.81, -.31, 158)], passo=58)
    concha(3.70, -.34, .13, 45, agua=True)
    braco(p, 1, lambda q: Vector((3.70, -.34, alt(3.70, -.34) + .048
                                   + .145 * (1 - vai(q, 298, 379))
                                   + .085 * vai(q, 444, 486))),
          247, 513, .32)
    braco(aprendiz, 0, lambda q: Vector((4.34, -.36, alt(4.34, -.36) + .052
                                          + .071 * (1 - vai(q, 437, 477)))),
          409, 528, .23)
    p.olhe = [(1, aprendiz), (69, (3.70, -.34, .06)), (141, aprendiz),
              (208, (3.70, -.34, .07)), (264, aprendiz),
              (302, (3.70, -.34, .12)), (354, (3.70, -.34, .045)),
              (406, aprendiz), (455, (4.34, -.36, .07)),
              (503, (3.70, -.34, .06)), (568, aprendiz),
              (635, (3.70, -.34, .04)), (698, aprendiz),
              (755, (3.70, -.34, .06))]
    aprendiz.olhe = [(1, p), (78, (3.70, -.34, .06)), (151, p),
                     (224, (3.70, -.34, .08)), (283, p),
                     (323, (3.70, -.34, .12)), (379, (3.70, -.34, .05)),
                     (405, p), (454, (4.34, -.36, .07)),
                     (497, p), (552, (3.70, -.34, .06)),
                     (619, p), (684, (3.70, -.34, .04)), (748, p)]
    aprendiz.sacode = [122, 277, 398, 534, 673]
    _concha_final_praia1()
    espiral_chao(-.24, -.34, .29, voltas=2.6, giro=20)
    _vento_praia1(597, 768, 25)
    multidao('pinguim', [(-6.35 + .61 * i, 1.69 + .26 * (i % 2), 242 + i * 8)
                         for i in range(5)], esc=.70, faixa=True)
    multidao('polvo', [(5.67 + .69 * (i % 2), .45 + .69 * (i // 2), 220 + 9 * i)
                       for i in range(6)], esc=.49, palido=.9)
    luz((1, .85, .69), -3.9, -2.1, 2.4, 135, 2.8, (-4, .1, .5))
    facho('claude', p, 243, 497, forte=.63, raio=.49)
    cena(1, 244, z, 'busto', lado=-42, altura=.54, lente=83,
         deriva=12, aproxima=.17, desloc=.13, f=5.6)
    cena(245, 396, p, 'olhos', lado=37, altura=.72, lente=104,
         deriva=-8, aproxima=.09, desloc=.13, f=4.5)
    cena(397, 548, [aprendiz, p], 'inteiro', lado=154, altura=1.65,
         lente=71, deriva=-11, aproxima=.13, desloc=.05, f=6.3)
    cena(549, D, (-.24, -.34, .015, .36), 'aberto', mundo=302,
         altura=2.35, lente=83, deriva=-4, aproxima=-.22, desloc=0, f=8)


def p_14h():
    lugar('praia', 'tarde', mar=True, furos=[(-.78, .76, .32, .26)], sem=17,
          livre=lambda x, y: abs(x) > 2.1 or y > 2.3)
    _concha_final_praia1()
    risco = espiral_chao(-.24, -.34, .29, voltas=2.6,
                         apaga=(17, 191), giro=20)
    cada(lambda q: setattr(risco, 'hide_render', q >= 192))
    _vento_praia1(12, 193, 47)
    luz((1, .86, .69), -.8, -1.8, 1.7, 85, 2.5, (0, 0, .12))
    cena(1, D, (-.012, -.176, .076, .79), 'inteiro', mundo=302,
         altura=1.38, lente=68, deriva=0, aproxima=0, desloc=0, gira=0, f=9)
