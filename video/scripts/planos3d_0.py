# planos de teste e da abertura. D = duração em quadros
def p_14x():   # a faixa na ferreira
    lugar('escarpa', 'tarde'); z = pinguim(0, 0, 255, 1.4, faixa=True); garra(z); segura(z, ferramenta('martelo', .5), 'asa_2.R', (0, .22, 0), (0, 0, 90)); pinguim(1.2, 1.4, 240, 1.2); pinguim(-1.1, 1.9, 290, 1.15); camera([(1, (-.7, -1.7, .8), (0, 0, .75), 50), (D, (-.25, -1.6, .8), (0, 0, .78), 56)])
def p_14y():   # a pedra, a concha vazia, o vento apaga a espiral
    lugar('praia', 'tarde', furos=[(-1.3, .6, .42, .3)]); pedra(.75, .55, .62, .5, afunda=.15); concha(.72, .45, .13, 60, z=topo(.72, .45)); espiral_chao(-.25, -.45, .34, apaga=(D * .35, D * .95)); camera([(1, (-.9, -1.9, .85), (0, -.05, .1), 38), (D, (-.5, -1.55, .7), (0, -.05, .12), 38)])

# --- redirigido na reuniao 7 (zero0)
def p_01c1():
    lugar('praia', mar=True, pedras=24, livre=lambda x, y: abs(x) > 2.7 or y < -1.6 or y > 2.2)
    vulcao()
    taru = caranguejo(esc=.9, espiral_=True, rota=[
        (1, -.38, .1, 270), (43, -.1, .1, 270),
        (91, -.1, .1, 270), (137, -.1, .1, 249),
        (185, -.1, .1, 249), (228, -.1, .1, 271),
        (265, -.1, .1, 292), (D, -.1, .1, 305)],
        faz=[('vira', 43, 1.25), ('larga', 139, .85), ('vira', 239, .8)])
    vizinho = caranguejo(esc=.6, rota=[
        (1, 1.63, .9, 270), (35, 1.48, .9, 270),
        (71, 1.48, .9, 270), (103, 1.48, .9, 291),
        (167, 1.21, .796, 291), (235, .925, .687, 291),
        (283, .723, .609, 291), (D, .723, .609, 263)],
        faz=[('larga', 1, 1.4), ('vira', 70, 1.1), ('larga', 270, .85)])
    outro = caranguejo(esc=.55, rota=[
        (1, -2.04, 1, 270), (61, -1.793, 1, 270),
        (93, -1.793, 1, 302), (157, -1.793, 1, 302),
        (186, -1.793, 1, 270), (264, -1.475, 1, 270),
        (D, -1.475, 1, 308)], faz=[('larga', 15, .95), ('vira', 181, .9)])
    facho('chatgpt', taru, 40, forte=1.18, raio=.58)
    taru.susto = [47]
    taru.sacode = [112, 204]
    taru.olhe = [(1, (-.25, -.38, .03)), (47, (-.1, .1, 2.4)),
                 (105, (.13, -.18, .26)), (160, (-.08, -.2, .37)),
                 (213, vizinho), (267, (-.1, .1, 1.7))]
    vizinho.susto = [70]
    vizinho.olhe = [(1, (1.52, .55, .01)), (70, taru),
                    (145, (-.1, .1, 1.5)), (193, taru), (267, (.1, -.15, .25))]
    outro.olhe = [(1, (-1.8, .6, .01)), (91, taru), (165, vizinho), (225, taru)]
    outro.sacode = [99, 238]
    tomba(taru, [(1, 0), (43, 0), (54, -9), (80, -3), (105, 0),
                 (138, 2), (163, -12), (188, -6), (208, 0),
                 (245, 0), (261, 7), (286, 0)])
    cena(1, 151, (0, .48, .32, 1.12), 'aberto', mundo=247, altura=.12,
         lente=43, deriva=9, aproxima=.15, desloc=0)
    cena(152, D, taru, 'busto', lado=-38, altura=.53, lente=92,
         deriva=-11, aproxima=.12, desloc=.16, f=5.6)


def p_05d():
    lugar('baia', 'turvo',
          furos=[(-1.1, .5, .75, .25), (1.2, .8, .8, .25), (.1, 2.6, 1.0, .25)],
          pedras=22, livre=lambda x, y: abs(x) > 2.3 or y < -1.5 or y > 3.9)
    marcas = ((.75, .30, .08), (.10, .34, .55), (.55, .10, .16))
    concha(-.55, -.55, .17, 20, agua=True, marca=marcas[0])
    concha(.05, -.75, .15, 80, agua=True, marca=marcas[1])
    concha(.62, -.5, .17, 200, agua=True, marca=marcas[2])
    sapru = polvo(esc=.9, tom=(1, 1, 1), rota=[
        (1, -.24, .34, 247), (49, -.17, .25, 259),
        (93, -.17, .25, 279), (144, -.17, .25, 304),
        (182, -.17, .25, 275), (231, -.17, .25, 245),
        (286, -.17, .25, 232), (D, -.17, .25, 265)])
    esquerda = polvo(esc=.75, palido=.5, passo=94, alto=.065, rota=[
        (1, -1.32, .75, 293), (62, -1.24, .61, 297),
        (124, -1.24, .61, 312), (172, -1.24, .61, 298),
        (233, -1.11, .39, 300), (284, -1.11, .39, 289),
        (D, -1.11, .39, 307)])
    direita = polvo(esc=.8, palido=.5, passo=97, alto=.06, rota=[
        (1, 1.3, .94, 242), (75, 1.23, .8, 244),
        (128, 1.23, .8, 221), (189, 1.14, .63, 239),
        (251, 1.14, .63, 251), (309, 1.14, .63, 233), (D, 1.14, .63, 246)])
    fundo = polvo(esc=.72, palido=.5, passo=100, alto=.055, rota=[
        (1, .09, 2.73, 275), (76, .09, 2.55, 269),
        (149, .09, 2.55, 251), (213, .09, 2.38, 273),
        (273, .09, 2.38, 286), (D, .09, 2.38, 266)])
    estado(esquerda, 'doente', forte=.85)
    estado(direita, 'doente', forte=.93)
    estado(fundo, 'doente', forte=.75)
    facho('claude', sapru, forte=.82, raio=.53)
    sapru.olhe = [(1, esquerda), (42, (-.55, -.55, .07)),
                  (84, (.05, -.75, .07)), (127, direita),
                  (164, (.62, -.5, .08)), (201, (-.44, -.27, .01)),
                  (264, esquerda), (313, (-.55, -.55, .06))]
    esquerda.olhe = [(1, sapru), (62, (-.55, -.55, .08)), (121, sapru),
                     (196, (-.44, -.27, .02)), (250, (-.55, -.55, .07)), (320, sapru)]
    direita.olhe = [(1, (.62, -.5, .07)), (95, sapru),
                    (151, (.62, -.5, .08)), (227, esquerda), (292, sapru)]
    fundo.olhe = [(1, sapru), (80, (.05, -.75, .08)), (156, direita),
                  (229, sapru), (298, (.05, -.75, .08))]
    esquerda.susto = [65, 245]
    direita.sacode = [155, 290]
    fundo.sacode = [108, 246]
    braco(sapru, 1, (-.55, -.52, alt(-.55, -.52) + .085), 10, 66)
    braco(sapru, 0, (.05, -.72, alt(.05, -.72) + .075), 47, 107)
    braco(sapru, 7, (.62, -.48, alt(.62, -.48) + .085), 92, 156)
    espiral_chao(-.44, -.27, .115, voltas=1.65, desenha=(203, 282), giro=20)

    def risco_zero0(q):
        u = vai(q, 203, 282)
        a = gr(20) + 1.65 * 6.283 * u
        r = .115 * (.06 + .94 * u)
        x, y = -.44 + r * math.cos(a), -.27 + r * math.sin(a)
        return Vector((x, y, alt(x, y) + .012 + .09 * (1 - vai(q, 176, 203))))

    braco(sapru, 2, risco_zero0, 151, 287)
    braco(esquerda, 7, (-.67, -.45, alt(-.67, -.45) + .075), 223, 324)
    braco(direita, 0, (.78, -.38, alt(.78, -.38) + .05), 142, 217)
    braco(fundo, 1, (.08, 1.83, alt(.08, 1.83) + .035), 92, 180)
    cena(1, 168, (-.02, .78, .13, 1.36), 'aberto', mundo=281, altura=2.2,
         lente=48, deriva=-13, aproxima=.18, desloc=0, f=7.1)
    cena(169, D, (-.59, -.24, .085, .62), 'inteiro', mundo=222, altura=1.15,
         lente=96, deriva=12, aproxima=.18, desloc=.02, f=8)


def p_06a():
    lugar('baia', 'neve', furos=[(-2.2, 1.6, 1.0, .25), (2.4, 2.0, 1.1, .25)],
          pedras=24, livre=lambda x, y: abs(x) > 3.9 or y < -2.7 or y > 3.5)
    chama = fogo(0, .1, .42)
    chama['k'] = lambda q: .86 + .14 * vai(q, 365, 495) - .13 * vai(q, 805, 850) + .13 * vai(q, 850, 910)
    luz((.28, .40, .62), -2.5, 2.4, 3.1, 48, 3.8, (0, .1, .1))
    oeste = polvo(esc=.75, rota=[
        (1, -.85, .15, 2), (72, -.85, .15, 345),
        (139, -.85, .15, 12), (196, -.85, .15, 330),
        (269, -.85, .15, 351), (339, -.85, .15, 16),
        (406, -.85, .15, 355), (482, -.85, .15, 342),
        (558, -.85, .15, 5), (633, -.85, .15, 350),
        (705, -.85, .15, 7), (778, -.85, .15, 335),
        (851, -.85, .15, 354), (926, -.85, .15, 10), (D, -.85, .15, 357)])
    leste = polvo(esc=.75, rota=[
        (1, .85, .35, 189), (74, .85, .35, 202), (152, .85, .35, 187),
        (227, .85, .35, 211), (302, .85, .35, 194), (375, .85, .35, 179),
        (449, .85, .35, 197), (516, .85, .35, 218), (597, .85, .35, 193),
        (673, .85, .35, 180), (749, .85, .35, 197), (820, .85, .35, 215),
        (893, .85, .35, 192), (D, .85, .35, 183)])
    norte = polvo(esc=.75, rota=[
        (1, .15, 1.05, 270), (81, .15, 1.05, 254), (151, .15, 1.05, 273),
        (221, .15, 1.05, 285), (296, .15, 1.05, 263), (367, .15, 1.05, 250),
        (445, .15, 1.05, 274), (519, .15, 1.05, 259), (598, .15, 1.05, 276),
        (674, .15, 1.05, 258), (745, .15, 1.05, 279), (816, .15, 1.05, 249),
        (891, .15, 1.05, 265), (D, .15, 1.05, 277)])
    sul = polvo(esc=.75, rota=[
        (1, -.35, -.75, 75), (67, -.35, -.75, 60), (139, -.35, -.75, 81),
        (204, -.35, -.75, 27), (268, -.35, -.75, 10),
        (345, -.35, -.75, 63), (421, -.35, -.75, 82), (498, -.35, -.75, 55),
        (574, -.35, -.75, 72), (647, -.35, -.75, 85), (725, -.35, -.75, 62),
        (797, -.35, -.75, 41), (866, -.35, -.75, 71), (939, -.35, -.75, 83),
        (D, -.35, -.75, 72)])
    ultimo = polvo(esc=.65, passo=79, alto=.095, rota=[
        (1, 1.74, -2.42, 125), (79, 1.485, -2.05, 125),
        (157, 1.23, -1.68, 125), (220, 1.02, -1.383, 125),
        (287, .799, -1.067, 125), (350, .602, -.775, 124),
        (412, .602, -.775, 151), (473, .602, -.775, 119),
        (537, .602, -.775, 100), (612, .602, -.775, 126),
        (691, .602, -.775, 111), (764, .602, -.775, 135),
        (808, .602, -.775, 124), (820, .5964, -.7667, 124),
        (882, .5964, -.7667, 111), (936, .5964, -.7667, 128),
        (D, .5964, -.7667, 124)])
    facho('claude', oeste, 350, 551, forte=.78, raio=.48)
    centro = (0, .1, .21)
    for i, z in enumerate((oeste, leste, norte, sul, ultimo)):
        z.frio = .55 + .055 * i
        z.vida = .82
        cada(lambda q, z=z, i=i: setattr(z, 'frio', (.55 + .055 * i) *
             (1 - .48 * vai(q, 365 + 12 * i, 510 + 12 * i) - .31 * vai(q, 807, 920))))
    oeste.olhe = [(1, centro), (78, norte), (143, centro), (216, ultimo),
                  (287, sul), (353, (0, .1, 1.5)), (412, ultimo), (484, centro),
                  (558, norte), (630, centro), (701, ultimo), (770, centro),
                  (841, ultimo), (902, centro)]
    sul.olhe = [(1, centro), (83, oeste), (157, ultimo), (226, (.53, -.76, .02)),
                (302, ultimo), (370, oeste), (436, centro), (508, ultimo),
                (580, centro), (652, oeste), (726, centro), (797, ultimo),
                (866, centro), (938, ultimo)]
    leste.olhe = [(1, centro), (76, oeste), (153, centro), (179, ultimo),
                  (252, centro), (325, ultimo), (397, oeste), (469, centro),
                  (536, ultimo), (605, centro), (681, norte), (750, centro),
                  (833, ultimo), (898, centro)]
    norte.olhe = [(1, centro), (83, leste), (159, centro), (229, sul),
                  (298, ultimo), (371, oeste), (443, centro), (517, ultimo),
                  (591, centro), (663, leste), (735, centro), (811, ultimo),
                  (885, centro), (950, oeste)]
    ultimo.olhe = [(1, centro), (73, sul), (145, centro), (183, sul),
                   (256, (.56, -.74, .03)), (322, centro), (395, oeste),
                   (467, centro), (542, sul), (617, centro), (694, oeste),
                   (763, centro), (826, (0, .1, .32)), (896, sul), (949, centro)]
    ultimo.sacode = [98, 335, 785]
    sul.susto = [157]
    leste.susto = [180]
    braco(sul, 7, (.17, -.59, alt(.17, -.59) + .035), 12, 157)
    braco(sul, 1, (-.63, -.46, alt(-.63, -.46) + .075), 171, 343)
    braco(leste, 0, (.77, -.19, alt(.77, -.19) + .14), 199, 310)
    braco(oeste, 7, (-.39, .06, alt(-.39, .06) + .105), 348, 534)
    braco(ultimo, 0, (.29, -.32, alt(.29, -.32) + .10), 765, 891)
    braco(norte, 1, (.07, .56, alt(.07, .56) + .075), 824, 935)
    braco(sul, 6, (.085, -.55, alt(.085, -.55) + .065), 845, 930)

    gelo = liso('gelo_enseada', (.36, .55, .65), (.74, .86, .91), .29, 18, 0, .25)
    V, F = [], []
    for i in range(36):
        a = i * 6.283 / 36
        r = .88 + .035 * math.sin(7 * a)
        for h in (-.043, -.012):
            V.append((-2.2 + r * math.cos(a), 1.6 + r * .82 * math.sin(a),
                      h + .004 * math.sin(5 * a)))
    for i in range(36):
        j = (i + 1) % 36
        F.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    F += [tuple(range(0, 72, 2))[::-1], tuple(range(1, 72, 2))]
    malha_('gelo', V, F, gelo, False)
    luz((.29, .58, .73), -2.04, 1.56, -.103, 2.4, .7, (-2.2, 1.6, -.19))
    mergulho = polvo(esc=.205, passo=58, alto=.025, rota=[
        (1, -2.52, 1.62, 10), (535, -2.52, 1.62, 10),
        (593, -2.45, 1.62, 5), (644, -2.29, 1.62, 0),
        (696, -2.12, 1.62, 0), (747, -2.00, 1.62, 28),
        (807, -2.00, 1.62, 53), (D, -2.00, 1.62, 62)])
    par = polvo(esc=.19, passo=62, alto=.025, rota=[
        (1, -1.92, 1.91, 220), (602, -1.92, 1.91, 220),
        (666, -1.92, 1.91, 196), (723, -1.98, 1.87, 245),
        (784, -1.98, 1.87, 265), (D, -1.98, 1.87, 245)])
    pequeno = polvo(esc=.17, passo=66, alto=.022, rota=[
        (1, -2.54, 1.91, 320), (585, -2.54, 1.91, 320),
        (656, -2.42, 1.91, 348), (724, -2.28, 1.91, 335),
        (790, -2.28, 1.91, 319), (D, -2.28, 1.91, 340)])
    mergulho.olhe = [(1, par), (611, pequeno), (656, par), (718, (-1.98, 1.78, .035))]
    par.olhe = [(1, pequeno), (629, mergulho), (698, (-2.01, 1.76, .03)), (747, mergulho)]
    pequeno.olhe = [(1, par), (653, mergulho), (716, par)]
    par.susto = [631]
    braco(mergulho, 7, (-2.01, 1.76, alt(-2.01, 1.76) + .035), 657, 742)
    braco(par, 0, (-2.01, 1.76, alt(-2.01, 1.76) + .035), 682, 751)
    cena(1, 190, (0, .28, .18, 1.15), 'geral', mundo=235, altura=1.72,
         lente=40, deriva=14, aproxima=.21, desloc=0, f=6.3)
    cena(191, 368, [sul, ultimo], 'inteiro', mundo=306, altura=.21,
         lente=62, deriva=-18, aproxima=.15, desloc=.06)
    cena(369, 593, oeste, 'busto', lado=-46, altura=.64, lente=85,
         deriva=12, aproxima=.10, desloc=.14)
    cena(594, 756, mergulho, 'inteiro', mundo=267, altura=.18, lente=24,
         deriva=6, aproxima=.05, desloc=.12, f=7.1)
    cena(757, D, [ultimo, sul, oeste, norte, leste], 'aberto', mundo=300,
         altura=1.58, lente=60, deriva=30, aproxima=-.13, desloc=0, f=6.3)


def p_07a():
    lugar('escarpa', 'cinza', sobe=(5, 2.1, 18), pedras=20,
          livre=lambda x, y: abs(x) > 3.7 or y < -2.8 or y > 4.8)
    vulcao(erupta=65, az=90, longe=92, alto=30)
    luz((1, .34, .10), 0, 16, 6.5,
        lambda q: 10800 * vai(q, 64, 76) *
        (1 - .42 * vai(q, 91, 141)) * (1 + .09 * math.sin(q * .28)),
        2.2, (0, 0, .35))
    luz((.55, .66, .85), -2.6, -3, 2.6, 94, 3, (.1, .5, .6))
    bando = []
    for i, (x, y, g) in enumerate(((-.5, .2, 85), (.3, .5, 94),
                                    (1.15, .12, 100), (-1.35, .68, 79),
                                    (1.97, .74, 103))):
        z = pinguim(esc=1.25, faixa=i == 0, rota=[
            (1, x, y, 252 + 7 * i), (39, x, y, 270),
            (89, x, y, 270), (113, x, y, 187),
            (143, x, y, g), (207, x, y, g),
            (244, x, y, g + (5 if i % 2 else -5)), (D, x, y, g)],
            faz=[('nega', 8 + 4 * i, 1.35)] if i == 2 else [])
        bando.append(z)
        z.vida = .65
        z.susto = [88]
        z.olhe = [(1, (x - .45, -1, .16)), (46, (x + .3, -.7, .3)),
                  (88, (0, 16, 6)), (143, (0, 92, 30)),
                  (209, (0, 16, 5)), (247, (0, 92, 30))]
        cada(lambda q, z=z: setattr(z, 'vida', .045 if 144 <= q <= 205 else .65))
    bando[0].olhe = [(1, bando[1]), (40, (-.3, -.8, .2)),
                     (67, (0, 16, 5)), (143, (0, 92, 30)),
                     (209, bando[1]), (244, (0, 92, 30))]
    bando[0].sacode = [68]
    bando[1].sacode = [230]
    for i, (x, y) in enumerate(((-3.85, 2.7), (-4.68, 3.25), (4.15, 3.1))):
        z = pinguim(esc=1.06, rota=[(1, x, y, 263), (106, x, y, 263),
                                    (160, x, y, 88), (D, x, y, 88)])
        z.susto = [106 + i * 3]
        z.olhe = [(1, bando[0]), (106, (0, 92, 30))]
    cena(1, D, (.22, .62, 1.42, 1.15), 'geral', mundo=270, altura=.28,
         lente=35, deriva=0, aproxima=0, desloc=0, f=11)


def p_07f():
    lugar('escarpa', 'cinza', pedras=24,
          livre=lambda x, y: abs(x) > 3.4 or y < -1.5 or y > 3.8)
    vulcao()
    a = caranguejo(esc=.75, clara=True, rota=[
        (1, -.88, .22, 270), (77, -.455, .22, 270),
        (167, .05, .22, 270), (218, .05, .22, 258),
        (277, .05, .22, 282), (344, .05, .22, 270),
        (391, .05, .22, 323), (443, .05, .22, 48),
        (489, .05, .22, 90), (547, .05, .22, 108),
        (608, .05, .22, 87), (672, .05, .22, 90),
        (750, -.38, .22, 90), (D, -.38, .22, 102)],
        faz=[('larga', 145, 1.35), ('larga', 217, 1.28),
             ('larga', 294, 1.35), ('vira', 386, 1.2),
             ('larga', 461, 1.3), ('larga', 540, .8), ('vira', 653, .75)])
    b = caranguejo(esc=.62, clara=True, rota=[
        (1, 1.68, .35, 270), (79, 1.32, .35, 270), (163, .936, .35, 270),
        (182, .85, .35, 270), (238, .85, .35, 281),
        (305, .85, .35, 255), (368, .85, .35, 270),
        (423, .85, .35, 205), (480, .85, .35, 123),
        (539, .85, .35, 91), (612, .85, .35, 109),
        (677, .85, .35, 90), (752, 1.194, .35, 90),
        (D, 1.194, .35, 104)],
        faz=[('larga', 169, 1.4), ('larga', 246, 1.25),
             ('larga', 323, 1.3), ('vira', 412, 1.1),
             ('larga', 493, 1.15), ('vira', 584, .9), ('larga', 650, .8)])
    espiral_chao(.05, -.35, .30, desenha=(174, 358), giro=82)
    espiral_chao(.85, -.18, .235, voltas=2.35, desenha=(199, 379), giro=105)
    tomba(a, [(1, 0), (139, 0), (172, -11), (201, -5), (231, -16),
              (258, -4), (283, -15), (309, -3), (343, -12),
              (379, 0), (445, 0), (465, 10), (503, 0),
              (557, 0), (578, -8), (626, 0), (681, 0), (719, 6), (D, 0)])
    tomba(b, [(1, 0), (167, 0), (199, -9), (230, -3), (255, -14),
              (282, -5), (311, -13), (342, -4), (371, -11), (405, 0),
              (482, 0), (510, 9), (555, 0), (621, -7), (667, 0), (D, 0)])
    peixe(-.55, 1.1, .3, 30)
    peixe(-.3, 1, .28, 80)
    esquerda = pinguim(esc=1.25, rota=[
        (1, -1.23, 1.57, 303), (61, -1.23, 1.57, 290),
        (131, -1.23, 1.57, 317), (207, -1.23, 1.57, 304),
        (279, -1.23, 1.57, 284), (348, -1.23, 1.57, 312),
        (425, -1.23, 1.57, 322), (490, -1.23, 1.57, 282),
        (551, -1.23, 1.57, 330), (598, -.925, 1.394, 330),
        (649, -.925, 1.394, 319), (706, -.925, 1.394, 336),
        (D, -.925, 1.394, 322)], faz=[('nega', 491, .97)])
    chefe = pinguim(esc=1.25, faixa=True, rota=[
        (1, .1, 1.9, 272), (66, .1, 1.9, 249), (132, .1, 1.9, 270),
        (203, .1, 1.9, 286), (274, .1, 1.9, 266),
        (347, .1, 1.9, 283), (408, .1, 1.9, 268),
        (470, .1, 1.9, 254), (523, .1, 1.9, 218),
        (570, .1, 1.9, 246), (638, -.107, 1.434, 246),
        (703, -.107, 1.434, 229), (D, -.107, 1.434, 249)],
        faz=[('nega', 466, .9)])
    direita = pinguim(esc=1.25, rota=[
        (1, 1.36, 1.7, 246), (70, 1.36, 1.7, 267),
        (140, 1.36, 1.7, 244), (218, 1.36, 1.7, 255),
        (287, 1.36, 1.7, 237), (362, 1.36, 1.7, 258),
        (431, 1.36, 1.7, 242), (503, 1.36, 1.7, 225),
        (562, 1.36, 1.7, 203), (638, .836, 1.478, 203),
        (691, .47, 1.323, 203), (747, .47, 1.323, 218), (D, .47, 1.323, 207)],
        faz=[('nega', 516, .95)])
    a.olhe = [(1, chefe), (76, (.05, -.35, .01)), (147, b),
              (174, (.05, -.35, .01)), (245, (.22, -.36, .01)),
              (317, (-.12, -.45, .01)), (379, chefe), (447, esquerda),
              (490, chefe), (552, direita), (617, chefe),
              (677, (-.3, 1, .04)), (742, b)]
    b.olhe = [(1, a), (68, chefe), (133, a), (199, (.85, -.18, .01)),
              (273, (.99, -.16, .01)), (342, (.71, -.22, .01)),
              (401, chefe), (472, direita), (533, a), (596, chefe),
              (667, (-.55, 1.1, .03)), (731, a)]
    a.susto = [493, 660]
    b.susto = [519]
    a.sacode = [134, 402, 571]
    b.sacode = [162, 429, 607]
    for i, z in enumerate((chefe, esquerda, direita)):
        z.olhe = [(1, (-.55, 1.1, .03)), (37 + i * 21, a),
                  (108 + i * 17, b), (191 + i * 14, (.05, -.35, .01)),
                  (264 + i * 10, (.85, -.18, .01)), (336 + i * 8, a),
                  (397 + i * 11, b), (461 + i * 15, a),
                  (502 + i * 19, (-.55, 1.1, .03)),
                  (577 + i * 12, (-.3, 1, .03)),
                  (650 + i * 9, (-.55, 1.1, .03)),
                  (719 + i * 9, (-.3, 1, .03))]
        z.sacode = [492 + i * 25, 661 + i * 20, 738 + i * 12]
    for i, (x, y, g) in enumerate(((-2.25, 2.58, 310), (.14, 3.15, 268), (2.25, 2.71, 227))):
        z = pinguim(x, y, g, 1.07, faz=[('nega', 533 + i * 17, .9)])
        z.olhe = [(1, a), (199 + 13 * i, b), (405 + 11 * i, chefe),
                  (552 + 17 * i, (-.55, 1.1, .03))]
    cena(1, 173, (.12, .54, .37, 1.35), 'aberto', mundo=244, altura=.23,
         lente=48, deriva=11, aproxima=.17, desloc=0)
    cena(174, 367, (.39, -.13, .055, .96), 'inteiro', mundo=271, altura=5.1,
         lente=68, deriva=-15, aproxima=.07, desloc=0, f=8)
    cena(368, 547, chefe, 'olhos', lado=-32, altura=.81,
         lente=100, deriva=9, aproxima=.09, desloc=.13)
    cena(548, D, [esquerda, chefe, direita], 'inteiro', mundo=208, altura=.35,
         lente=70, deriva=-14, aproxima=-.13, desloc=.04, f=6.3)


def p_09c():
    lugar('baia', furos=[(-1.6, 1.0, .9, .25), (2.0, 1.8, 1.0, .25)],
          pedras=26, livre=lambda x, y: abs(x) > 3.8 or y < -2.4 or y > 5.4)
    mestre = polvo(esc=.9, rota=[
        (1, .74, .62, 231), (66, .63, .56, 237),
        (133, .54, .55, 248), (202, .42, .55, 241),
        (272, .27, .55, 251), (330, .15, .55, 239),
        (383, .15, .55, 211), (443, .15, .55, 187),
        (491, .15, .55, 237), (550, -.01, .55, 251),
        (614, -.18, .55, 243), (D, -.36, .55, 257)])
    aprendiz = polvo(esc=.75, rota=[
        (1, -1.32, .89, 313), (76, -1.2, .73, 312),
        (145, -1.12, .57, 296), (218, -1.12, .57, 315),
        (294, -1.12, .57, 288), (362, -1.12, .57, 316),
        (433, -1.12, .57, 346), (501, -1.12, .57, 305),
        (568, -1.12, .57, 285), (634, -1.12, .57, 303), (D, -1.12, .57, 319)])
    aluno = polvo(esc=.68, rota=[
        (1, .84, -1.48, 120), (72, .63, -1.28, 132),
        (140, .45, -1.16, 143), (213, .33, -1.15, 105),
        (282, .19, -1.15, 103), (351, .03, -1.15, 110),
        (420, .03, -1.15, 79), (487, .03, -1.15, 106),
        (551, -.16, -1.15, 125), (620, -.35, -1.15, 115),
        (D, -.51, -1.15, 96)])
    facho('claude', mestre, 1, 344, forte=.88, raio=.59)
    multidao('polvo', [(-3.2 + j * 1.03, 3.4 + i * .95 + .14 * (j % 2),
                        247 + 8 * (j % 5)) for i in range(2) for j in range(7)],
             esc=.65, moldes=3)
    mestre.olhe = [(1, (.5, .1, .3)), (68, aprendiz), (129, (.43, .05, .025)),
                   (196, (.29, .05, .025)), (263, (.13, .05, .025)),
                   (324, aluno), (380, (-.7, -.35, .08)), (431, aprendiz),
                   (482, (.02, -.35, .08)), (538, (-.24, .05, .02)),
                   (604, (-.43, .05, .02)), (666, aluno)]
    aprendiz.olhe = [(1, mestre), (72, (.48, .05, .02)), (144, mestre),
                     (208, (.25, .05, .03)), (273, aluno),
                     (339, (-.72, -.35, .03)), (402, mestre),
                     (465, (-.67, -.10, .03)), (532, mestre),
                     (598, (-.67, .05, .025)), (662, aluno)]
    aluno.olhe = [(1, mestre), (87, (.44, .05, .03)), (151, mestre),
                  (228, (.32, -.35, .04)), (290, (.10, -.35, .04)),
                  (361, mestre), (425, (-.12, -.35, .07)),
                  (493, mestre), (558, (-.34, -.35, .035)),
                  (624, (-.56, -.35, .035)), (680, mestre)]
    aprendiz.susto = [146]
    aluno.sacode = [245, 403, 606]
    mestre.sacode = [367, 490]
    enxada = ferramenta('enxada', .55)
    golpes = [(104, 146, 179, .45), (182, 218, 249, .26),
              (253, 289, 323, .07), (480, 514, 545, -.13),
              (548, 580, 611, -.33), (614, 646, 680, -.55)]

    def golpe_zero0(q):
        x, h, inclinacao = .45, .29, -29
        anterior = 1
        for a, b, c, destino in golpes:
            inicio = max(anterior, a - 36)
            x = mix(x, destino, vai(q, inicio, a))
            if q < a:
                break
            if q <= c:
                baixa = vai(q, a, b)
                sobe_ = vai(q, b, c)
                h = .29 - .305 * baixa + .305 * sobe_
                inclinacao = -29 - 40 * baixa + 40 * sobe_
                break
            anterior = c
        y = .055 + .055 * vai(q, 324, 369) * (1 - vai(q, 437, 479))
        ang = Euler((gr(inclinacao), 0, gr(164)), 'XYZ')
        ponta = Vector((x, y, alt(x, y) + h))
        cabo = ponta - ang.to_matrix() @ Vector((.11 * .55, .50 * .55, 0))
        return cabo, ang

    def mover_enxada_zero0(q):
        pos, ang = golpe_zero0(q)
        enxada.location = pos
        enxada.rotation_euler = ang

    cada(mover_enxada_zero0)
    braco(mestre, 0, lambda q: golpe_zero0(q)[0], 1, D + 20)
    braco(mestre, 1, lambda q: golpe_zero0(q)[0] +
          golpe_zero0(q)[1].to_matrix() @ Vector((0, -.095, 0)), 34, D + 20)
    braco(mestre, 7, (-.32, -.23, alt(-.32, -.23) + .095), 336, 428)
    terra = liso('sulco_umido', (.052, .043, .031), (.135, .111, .074), .88, 31)
    V, F, tempos = [], [], []
    for i in range(73):
        x = .54 - 1.19 * i / 72
        y = .055 + .007 * math.sin(i * .63)
        j = min(5, i // 12)
        q0 = golpes[j][1] - 7 + i % 12
        for dy, dz in ((-.068, .001), (-.039, .023), (0, .006), (.039, .025), (.068, .001)):
            V.append((x, y + dy, alt(x, y + dy) + dz))
            tempos.append(q0)
        if i:
            F.extend([(5 * (i - 1) + k, 5 * i + k, 5 * i + k + 1,
                       5 * (i - 1) + k + 1) for k in range(4)])
    sulco = malha_('sulco', V, F, terra)

    def abrir_sulco_zero0(q):
        for v, (x, y, z), t in zip(sulco.data.vertices, V, tempos):
            v.co.z = mix(alt(x, y) - .04, z, vai(q, t, t + 11))
        sulco.data.update()

    cada(abrir_sulco_zero0)
    for i, x in enumerate((.45, .26, .07, -.13, -.33, -.55)):
        for j, y in enumerate((-.35, -.15)):
            muda = horta(x + .11, y, fil=1, col=1, passo=.22, alto=.16)
            t = (213, 272, 328, 542, 605, 660)[i] + 8 * j
            z0 = alt(x, y)
            cada(lambda q, muda=muda, t=t, z0=z0: (
                setattr(muda, 'hide_render', q < t),
                setattr(muda.scale, 'z', .1 + .9 * vai(q, t, t + 18)),
                setattr(muda.location, 'z', .9 * z0 * (1 - vai(q, t, t + 18)))))
    braco(aluno, 7, (.45, -.35, alt(.45, -.35) + .036), 163, 220)
    braco(aluno, 0, (.26, -.35, alt(.26, -.35) + .035), 222, 276)
    braco(aluno, 6, (.07, -.35, alt(.07, -.35) + .037), 278, 344)
    braco(aluno, 1, (-.13, -.35, alt(-.13, -.35) + .034), 492, 553)
    braco(aluno, 2, (-.33, -.35, alt(-.33, -.35) + .035), 555, 618)
    braco(aprendiz, 7, (-.55, -.15, alt(-.55, -.15) + .035), 607, 675)
    braco(aprendiz, 0, (-.72, .12, alt(-.72, .12) + .10), 357, 449)
    cena(1, 172, mestre, 'busto', lado=46, altura=.48, lente=82,
         deriva=-9, aproxima=.13, desloc=.13)
    cena(173, 336, (.18, .055, .085, .47), 'inteiro', mundo=193, altura=.12,
         lente=82, deriva=8, aproxima=.12, desloc=0, f=7.1)
    cena(337, 499, mestre, 'olhos', lado=-41, altura=.86, lente=96,
         deriva=11, aproxima=.09, desloc=.15)
    cena(500, D, [mestre, aprendiz, aluno], 'aberto', mundo=308, altura=1.85,
         lente=58, deriva=-18, aproxima=-.11, desloc=0, f=7.1)


def p_09e():
    lugar('escarpa', 'neve', pedras=22,
          livre=lambda x, y: abs(x) > 4.2 or y < -2.5 or y > 5.6)
    vulcao()
    porta = abrigo(.9, 1.5, 1.0, 250)
    porta.fecha(558, 703)
    pedra(.15, .05, .55, 1, afunda=.1)
    fogo(.95, .25, .4)
    bancada = topo(.15, .05)
    lamina = ferramenta('lamina', .5)
    lamina.location = (.15, .05, bancada + .022)
    lamina.rotation_euler = (0, gr(90), gr(70))
    ferreiro = pinguim(esc=1.35, faixa=True, penas_=False, rota=[
        (1, -.51, .01, 69), (65, -.51, .01, 86), (132, -.51, .01, 66),
        (203, -.51, .01, 82), (269, -.51, .01, 70),
        (335, -.51, .01, 87), (401, -.51, .01, 69),
        (463, -.51, .01, 126), (520, -.51, .01, 183),
        (573, -.51, .01, 201), (628, -.51, .01, 181),
        (694, -.51, .01, 143), (750, -.51, .01, 176), (D, -.51, .01, 188)],
        faz=[('nega', 464, .94)])
    garra(ferreiro)
    ferreiro.fecha = lambda q: (.15 + .70 * vai(q, 47, 86)
                                 - .61 * vai(q, 114, 159)
                                 + .72 * vai(q, 177, 207)
                                 - .24 * vai(q, 506, 558)
                                 + .22 * vai(q, 588, 638))
    batidas = ((215, 255, 270), (281, 320, 335), (346, 385, 400), (411, 450, 465))

    def martelada_zero0(q):
        return sum(vai(q, a, b) * (1 - vai(q, b, c)) for a, b, c in batidas)

    def abertura_zero0(q):
        return .19 + .23 * vai(q, 25, 80) + .23 * vai(q, 153, 193) - .40 * vai(q, 462, 525)

    def eleva_zero0(q):
        return -.56 + .37 * vai(q, 29, 100) + .37 * vai(q, 162, 211) + .54 * martelada_zero0(q) - .46 * vai(q, 463, 523)

    poe_asa(ferreiro, abertura_zero0, eleva_zero0)
    martelo = ferramenta('martelo', .55)
    martelo.location = (-.18, -.42, alt(-.18, -.42) + .04)
    martelo.rotation_euler = (0, gr(90), gr(39))
    segura(ferreiro, martelo, 'asa_2.R', (0, .22, 0), (0, 0, 90), a=179)

    def acerto_zero0(q):
        if q < 179 or q > 494:
            return
        k = max([0] + [vai(q, b - 4, c) * (1 - vai(q, c, c + 15))
                       for a, b, c in batidas])
        if k <= 0:
            return
        mao = martelo.location.copy()
        alvo = Vector((.105, .066, bancada + .047))
        d = alvo - mao
        if d.length < .001:
            return
        rot = martelo.rotation_quaternion.copy()
        eixo = rot @ Vector((0, 1, 0))
        martelo.rotation_quaternion = rot.slerp(eixo.rotation_difference(d.normalized()) @ rot, k)
        martelo.location = mao.lerp(alvo - d.normalized() * (.55 * .55), k)

    PRESOS.append(acerto_zero0)
    guarda = pinguim(esc=1.22, rota=[
        (1, -1.04, 1.34, 309), (69, -1.04, 1.34, 287),
        (144, -1.04, 1.34, 312), (219, -1.04, 1.34, 294),
        (284, -1.04, 1.34, 320), (354, -1.04, 1.34, 295),
        (412, -1.04, 1.34, 331), (471, -.665, 1.13, 331),
        (533, -.27, .91, 331), (571, -.067, .796, 331),
        (619, -.067, .796, 262), (678, -.067, .796, 206),
        (736, -.067, .796, 225), (D, -.067, .796, 210)])
    garra(guarda)
    poe_asa(guarda, lambda q: .08 + .40 * vai(q, 512, 564) - .28 * vai(q, 686, 740),
            lambda q: -.23 + .43 * vai(q, 525, 600))
    guarda.fecha = lambda q: .29 + .53 * vai(q, 547, 608) - .35 * vai(q, 688, 742)
    familia = pinguim(esc=1.24, rota=[
        (1, -2.64, -.29, 10), (79, -2.31, -.23, 10),
        (154, -2.31, -.23, 23), (228, -2.31, -.23, 6),
        (302, -2.31, -.23, 21), (370, -2.31, -.23, 6),
        (429, -1.88, -.185, 6), (493, -1.417, -.136, 6),
        (550, -1.417, -.136, 28), (609, -1.417, -.136, 4),
        (675, -1.417, -.136, 33), (735, -1.417, -.136, 9),
        (D, -1.417, -.136, 23)],
        faz=[('canta', 491, 1.10), ('nega', 648, .87)])
    garra(familia)
    poe_asa(familia, lambda q: .07 + .54 * vai(q, 481, 521) - .44 * vai(q, 590, 657),
            lambda q: .12 + .30 * vai(q, 498, 537))
    jovem = pinguim(esc=.88, rota=[
        (1, -2.99, -.98, 23), (78, -2.70, -.855, 23),
        (153, -2.70, -.855, 45), (230, -2.70, -.855, 21),
        (305, -2.70, -.855, 42), (375, -2.70, -.855, 15),
        (446, -2.34, -.759, 15), (519, -1.97, -.66, 15),
        (585, -1.97, -.66, 35), (655, -1.97, -.66, 54),
        (723, -1.97, -.66, 24), (D, -1.97, -.66, 43)])
    garra(jovem)
    multidao('pinguim', [(-3.7 + .84 * j, 3.62 + i * .91 + .13 * (j % 2),
                          246 + 8 * (j % 6)) for i in range(2) for j in range(10)],
             esc=1.08, moldes=3)
    ferreiro.olhe = [(1, (-.26, -.25, .03)), (57, (-.17, -.35, .12)),
                     (126, (-.18, -.42, .05)), (178, (.15, .05, bancada + .04)),
                     (250, (.15, .05, bancada + .04)), (310, guarda),
                     (345, (.15, .05, bancada + .04)), (415, familia),
                     (462, (.15, .05, bancada + .04)), (510, familia),
                     (569, guarda), (636, familia), (702, (.56, .54, .42)),
                     (758, familia)]
    guarda.olhe = [(1, ferreiro), (78, (.56, .54, .3)), (149, familia),
                   (225, ferreiro), (293, (.15, .05, .3)), (359, familia),
                   (436, ferreiro), (481, familia), (542, (.56, .54, .3)),
                   (595, familia), (660, (.56, .54, .35)), (714, ferreiro), (762, familia)]
    familia.olhe = [(1, (.56, .54, .42)), (80, ferreiro), (151, jovem),
                    (222, ferreiro), (292, (.15, .05, .3)), (363, guarda),
                    (429, ferreiro), (491, guarda), (561, (.56, .54, .3)),
                    (624, ferreiro), (688, guarda), (753, jovem)]
    jovem.olhe = [(1, familia), (79, ferreiro), (155, familia), (227, guarda),
                  (302, ferreiro), (378, familia), (447, (.15, .05, .3)),
                  (513, familia), (586, guarda), (651, (.56, .54, .3)),
                  (714, familia), (762, guarda)]
    ferreiro.sacode = [98, 432, 715]
    guarda.sacode = [438, 701]
    familia.susto = [489, 586]
    jovem.susto = [510, 608]
    jovem.sacode = [688]
    cena(1, 178, (-.22, -.22, .27, .57), 'inteiro', mundo=227, altura=.12,
         lente=98, deriva=7, aproxima=.12, desloc=0, f=6.3)
    cena(179, 389, ferreiro, 'busto', lado=63, altura=.61, lente=78,
         deriva=-12, aproxima=.13, desloc=.17)
    cena(390, 566, familia, 'olhos', lado=-35, altura=.88,
         lente=100, deriva=8, aproxima=.1, desloc=.14)
    cena(567, D, [familia, ferreiro, guarda], 'aberto', mundo=236, altura=1.12,
         lente=58, deriva=-12, aproxima=-.16, desloc=.03, f=7.1)


def p_11e():
    lugar('baia',
          furos=[(-2, 1, .9, .28), (.2, .2, 1.0, .28), (2.3, 1.4, .9, .28),
                 (-.6, 3.2, 1.0, .28), (1.8, 3.9, 1.0, .28)],
          valas=[(-2, 1, .2, .2, .22, .16), (.2, .2, 2.3, 1.4, .22, .16),
                 (.2, .2, -.6, 3.2, .22, .16), (2.3, 1.4, 1.8, 3.9, .22, .16)],
          pedras=30, livre=lambda x, y: abs(x) > 5.5 or y < -2.8 or y > 7.5)
    for x, y, r in ((-2.9, 2.0, .7), (3.2, 2.4, .75), (.9, 4.9, .8)):
        abrigo(x, y, r, 260, 'barro', False)
    caminho = [
        (1, -1.93, .975, 340), (70, -1.55, .836, 340),
        (143, -1.15, .691, 340), (215, -.755, .547, 340),
        (288, -.355, .402, 340), (361, .045, .256, 340),
        (390, .2, .2, 4), (425, .365, .294, 30),
        (500, .745, .511, 30), (575, 1.125, .729, 30),
        (650, 1.505, .946, 30), (725, 1.885, 1.163, 30),
        (773, 2.128, 1.302, 30), (D, 2.128, 1.302, 320)]
    mensageiro = polvo(esc=.62, rota=caminho, passo=69, alto=.07, palido=.9)
    origem = polvo(esc=.7, palido=.9, rota=[
        (1, -1.2, -.14, 117), (67, -1.2, -.14, 97), (135, -1.2, -.14, 70),
        (209, -1.2, -.14, 47), (285, -1.2, -.14, 28), (361, -1.2, -.14, 16),
        (433, -1.2, -.14, 37), (511, -1.2, -.14, 56), (585, -1.2, -.14, 25),
        (662, -1.2, -.14, 43), (735, -1.2, -.14, 19), (D, -1.2, -.14, 35)])
    margem = polvo(esc=.7, palido=.9, rota=[
        (1, 1.1, -.2, 150), (79, 1.1, -.2, 166), (153, 1.1, -.2, 143),
        (229, 1.1, -.2, 162), (302, 1.1, -.2, 140), (379, 1.1, -.2, 157),
        (453, 1.1, -.2, 124), (524, 1.1, -.2, 96), (595, 1.1, -.2, 76),
        (672, 1.1, -.2, 55), (745, 1.1, -.2, 36), (D, 1.1, -.2, 52)])
    outra = polvo(esc=.7, palido=.9, rota=[
        (1, .9, 1.56, 250), (70, .9, 1.56, 229), (144, .9, 1.56, 253),
        (221, .9, 1.56, 224), (298, .9, 1.56, 244), (373, .9, 1.56, 218),
        (448, .9, 1.56, 239), (517, .9, 1.56, 267), (591, .9, 1.56, 292),
        (666, .9, 1.56, 319), (740, .9, 1.56, 341), (D, .9, 1.56, 318)])
    escola = polvo(esc=.7, palido=.9, rota=[
        (1, -1.4, 2.4, 300), (80, -1.4, 2.4, 281),
        (155, -1.4, 2.4, 310), (229, -1.4, 2.4, 327),
        (301, -1.4, 2.4, 306), (377, -1.4, 2.4, 324),
        (451, -1.4, 2.4, 298), (526, -1.4, 2.4, 321),
        (600, -1.4, 2.4, 341), (677, -1.4, 2.4, 317),
        (751, -1.4, 2.4, 298), (D, -1.4, 2.4, 322)])
    destino = polvo(esc=.7, palido=.9, rota=[
        (1, 2.9, .6, 180), (76, 2.9, .6, 158), (150, 2.9, .6, 180),
        (227, 2.9, .6, 162), (302, 2.9, .6, 188), (379, 2.9, .6, 168),
        (447, 2.9, .6, 191), (514, 2.9, .6, 168), (582, 2.9, .6, 189),
        (648, 2.9, .6, 162), (706, 2.9, .6, 142),
        (755, 2.77, .744, 132), (D, 2.77, .744, 148)])
    multidao('polvo', [(-4.55 + .86 * j, 6.15 + .86 * i + .1 * (j % 2),
                        248 + 7 * (j % 7)) for i in range(2) for j in range(11)],
             esc=.63, palido=.9, moldes=3)
    mensageiro.olhe = [(1, origem), (71, (-1.2, .71, .05)), (140, escola),
                       (210, (.2, .2, .03)), (281, margem), (352, outra),
                       (415, (1.1, .72, .055)), (487, margem), (555, outra),
                       (618, destino), (686, (2.3, 1.4, .05)), (748, destino),
                       (794, (2.46, 1.035, .17))]
    origem.olhe = [(1, mensageiro), (80, escola), (143, mensageiro),
                   (223, (.2, .2, .03)), (297, mensageiro), (374, outra),
                   (445, mensageiro), (520, escola), (597, mensageiro),
                   (671, destino), (748, mensageiro)]
    destino.olhe = [(1, margem), (80, outra), (153, (2.3, 1.4, .04)),
                    (226, margem), (303, mensageiro), (381, outra),
                    (450, mensageiro), (520, (.2, .2, .04)),
                    (588, mensageiro), (653, outra), (706, mensageiro),
                    (762, (2.46, 1.035, .17)), (805, mensageiro)]
    for i, z in enumerate((margem, outra, escola)):
        z.olhe = [(1, origem), (66 + 9 * i, mensageiro), (139 + 9 * i, origem),
                  (215 + 7 * i, mensageiro), (288 + 9 * i, (.2, .2, .02)),
                  (358 + 8 * i, mensageiro), (432 + 8 * i, destino),
                  (506 + 8 * i, mensageiro), (579 + 8 * i, destino),
                  (651 + 9 * i, mensageiro), (726 + 8 * i, destino),
                  (790 + 7 * i, mensageiro)]
    escola.sacode = [93, 385, 752]
    origem.sacode = [47, 321, 770]
    margem.susto = [413]
    outra.susto = [435]
    destino.sacode = [606, 785]
    braco(origem, 7, (-1.46, .37, alt(-1.46, .37) + .12), 1, 80)
    braco(escola, 1, (-1.18, 1.91, alt(-1.18, 1.91) + .14), 86, 170)
    braco(margem, 0, (.67, .018, alt(.67, .018) + .14), 393, 475)
    braco(outra, 7, (.79, 1.13, alt(.79, 1.13) + .15), 418, 516)
    trajeto = rota(caminho)
    recado = concha(-1.93, .975, .081, 35, marca=(.55, .10, .16))

    def recado_zero0(q):
        x, y, g = trajeto(q)
        u = vai(q, 714, 775)
        v = vai(q, 776, 815)
        x = mix(x + .19 * math.cos(g) - .11 * math.sin(g), 2.46, u)
        y = mix(y + .19 * math.sin(g) + .11 * math.cos(g), 1.035, u)
        x, y = mix(x, 2.57, v), mix(y, .95, v)
        return Vector((x, y, alt(x, y) + .19 + .018 * math.sin(q * .076) + .055 * u))

    cada(lambda q: setattr(recado, 'location', recado_zero0(q)))
    braco(mensageiro, 7, recado_zero0, 1, 780)
    braco(destino, 0, recado_zero0, 721, D + 20)
    braco(destino, 7, (2.38, 1.12, alt(2.38, 1.12) + .14), 683, 762)
    cena(1, 190, [origem, mensageiro], 'inteiro', mundo=197, altura=1.85,
         lente=67, deriva=-14, aproxima=.12, desloc=.05)
    cena(191, 398, mensageiro, 'busto', mundo=277, altura=.19, lente=72,
         deriva=8, aproxima=.08, desloc=.18, f=5.6)
    cena(399, 601, [mensageiro, outra], 'inteiro', mundo=335, altura=.48,
         lente=62, deriva=-19, aproxima=.10, desloc=.07)
    cena(602, D, (.15, 1.99, .13, 1.34), 'geral', mundo=255, altura=3.7,
         lente=37, deriva=22, aproxima=-.32, desloc=0, f=9)


def p_12d():
    lugar('praia', 'noite', sobe=(1.6, 3.2, 3), pedras=23,
          livre=lambda x, y: abs(x) > 4.1 or y < -3 or y > 6.2)
    vulcao()
    esquerda = tocha(-1.3, .5, .55, .2)
    direita = tocha(1.2, .7, .55, .2)
    alta = tocha(-.3, 1.2, .55, .2)
    esquerda['k'] = lambda q: vai(q, 99, 121) * (.94 + .06 * math.sin(q * .14))
    direita['k'] = lambda q: vai(q, 139, 174)
    alta['k'] = lambda q: vai(q, 239, 270)
    estrela(.1, .15, .62, calor=5)
    companheiro = caranguejo(esc=.6, clara=True, rota=[
        (1, -1.65, -.12, 0), (65, -1.65, .165, 0),
        (101, -1.65, .165, 29), (153, -1.65, .165, 47),
        (216, -1.65, .165, 18), (283, -1.65, .165, 38),
        (342, -1.65, .165, 9), (412, -1.65, .165, 33),
        (485, -1.65, .165, 12), (557, -1.65, .165, 38),
        (628, -1.65, .165, 12), (D, -1.65, .165, 35)],
        faz=[('larga', 41, .85), ('vira', 122, .9), ('larga', 198, .8),
             ('vira', 327, .78), ('larga', 407, .9), ('vira', 532, .75),
             ('larga', 612, .78)])
    guarda = caranguejo(esc=.75, clara=True, rota=[
        (1, .85, -.15, 180), (72, .85, .248, 180),
        (119, .85, .505, 180), (162, .85, .505, 141),
        (218, .85, .505, 188), (282, .85, .505, 153),
        (351, .85, .505, 182), (419, .85, .505, 156),
        (494, .85, .505, 185), (566, .85, .505, 154),
        (639, .85, .505, 179), (D, .85, .505, 154)],
        faz=[('larga', 96, .85), ('vira', 177, .92), ('larga', 249, .8),
             ('vira', 330, .83), ('larga', 410, .9),
             ('vira', 488, .82), ('larga', 569, .85), ('vira', 644, .8)])
    pontos = [(1, -.78, .055, 0), (65, -.78, .415, 0),
              (105, -.78, .415, 33), (147, -.78, .415, 0),
              (211, -.78, .775, 0), (275, -.78, 1.135, 0),
              (337, -.78, 1.484, 0)]
    x, y = -.78, 1.484
    for a in range(337, D, 24):
        b = min(D, a + 24)
        distancia = .45 * .75 * (b - a) / 60
        lo, hi = y, y + distancia
        for i in range(14):
            v = (lo + hi) * .5
            if math.hypot(v - y, alt(x, v) - alt(x, y)) < distancia:
                lo = v
            else:
                hi = v
        y = (lo + hi) * .5
        pontos.append((b, x, y, 0))
    escalador = caranguejo(esc=.75, clara=True, rota=pontos,
                            faz=[('larga', 60, .83), ('vira', 135, .94),
                                 ('larga', 213, .86), ('vira', 286, .82)])
    percurso = rota(pontos)
    facho('chatgpt', escalador, 1, 168, forte=.83, raio=.41)
    escalador.olhe = [(1, companheiro), (59, (-1.3, .5, .63)),
                      (117, (-1.3, .5, .68)), (165, (-.78, .6, 1.75)),
                      (226, (-.3, 1.2, .57)), (280, (-.3, 1.2, .72)),
                      (336, (-.78, 1.79, .08)), (402, (-.78, 2.08, .08)),
                      (472, (-.78, 2.34, .08)), (540, (-.78, 2.54, .08)),
                      (609, (-.78, 2.78, .08)), (673, (-.78, 3.01, .15))]
    companheiro.olhe = [(1, (-1.3, .5, .55)), (64, escalador),
                        (99, (-1.3, .5, .65)), (160, (.1, .15, .31)),
                        (221, (-1.3, .5, .71)), (283, (-.3, 1.2, .68)),
                        (350, (.1, .15, .31)), (418, (-1.3, .5, .65)),
                        (489, escalador), (560, (-.3, 1.2, .65)),
                        (629, (.1, .15, .32)), (680, escalador)]
    guarda.olhe = [(1, (.1, .15, .28)), (72, companheiro),
                   (122, (-1.3, .5, .67)), (159, (1.2, .7, .64)),
                   (220, (.1, .15, .32)), (264, (-.3, 1.2, .69)),
                   (338, (1.2, .7, .7)), (412, (.1, .15, .32)),
                   (484, escalador), (551, (-.3, 1.2, .65)),
                   (625, (1.2, .7, .7)), (677, escalador)]
    escalador.susto = [119, 194]
    escalador.sacode = [144, 310]
    companheiro.susto = [126]
    guarda.susto = [145, 285]
    guarda.sacode = [355, 560]
    tomba(companheiro, [(1, 0), (45, 0), (76, -12), (103, -16),
                         (139, -4), (169, 0), (222, 0), (248, -6), (279, 0),
                         (345, 0), (371, -5), (413, 0), (481, 0),
                         (510, -6), (550, 0), (615, 0), (648, -4), (D, 0)])
    inclinacoes = [(1, 0), (64, 0), (88, 9), (116, 6), (151, 0),
                   (215, 0), (242, -8), (275, 0), (323, 0)]
    for q, x, y, g in pontos[6:]:
        ang = math.degrees(math.atan2(alt(x, y + .055) - alt(x, y - .055), .11))
        inclinacoes.append((q, max(-7, min(54, ang))))
    tomba(escalador, inclinacoes)

    base_tocha = alt(-1.3, .5) + .55 * .98
    reserva = concha(-1.5, .5, .17, 0, z=base_tocha + .245)
    oleo = liso('oleo_reserva', (.12, .052, .009), (.47, .235, .036), .16, 29, .12, .4)
    disco = malha_('oleo', [(.135 * math.cos(i * 6.283 / 48),
                            .135 * math.sin(i * 6.283 / 48), .06) for i in range(48)],
                   [tuple(range(48))], oleo)
    disco.parent = reserva

    def inclina_zero0(q):
        return .94 * vai(q, 43, 81) * (1 - vai(q, 132, 175))

    def reserva_zero0(q):
        k = vai(q, 8, 62) * (1 - vai(q, 152, 209))
        reserva.location = (-1.58 + .08 * k, .30 + .20 * k,
                            mix(alt(-1.58, .30) + .15, base_tocha + .245, k))
        reserva.rotation_euler = (0, inclina_zero0(q), 0)
        v = 1 - .72 * vai(q, 77, 145)
        disco.scale = (v, v, v)
        disco.location.z = -.018 * vai(q, 77, 145)

    cada(reserva_zero0)
    V, F = [], []
    for j in range(19):
        for i in range(10):
            V.append((0, 0, 0))
            if j:
                F.append(((j - 1) * 10 + i, (j - 1) * 10 + (i + 1) % 10,
                          j * 10 + (i + 1) % 10, j * 10 + i))
    fio = malha_('fio_de_oleo', V, F, oleo)

    def derrama_zero0(q):
        w = vai(q, 72, 84) * (1 - vai(q, 127, 145))
        fio.hide_render = w < .01
        a = inclina_zero0(q)
        origem = Vector((reserva.location.x + .195 * math.cos(a) + .105 * math.sin(a),
                         reserva.location.y,
                         reserva.location.z - .195 * math.sin(a) + .105 * math.cos(a)))
        fim = Vector((-1.3, .5, base_tocha + .012))
        for j in range(19):
            u = j / 18
            t = u * vai(q, 72, 94)
            p = Vector((mix(origem.x, fim.x, t) + .014 * math.sin(math.pi * t),
                        mix(origem.y, fim.y, t) + .002 * math.sin(q * .22 + t * 5),
                        mix(origem.z, fim.z, t * t)))
            r = .009 * w * (1 - .34 * t) * (1 + .11 * math.sin(q * .31 - 12 * u))
            for i in range(10):
                a_ = 6.283 * i / 10
                fio.data.vertices[j * 10 + i].co = p + Vector((r * math.cos(a_), r * math.sin(a_), 0))
        fio.data.update()

    cada(derrama_zero0)
    braseiro = fogo(-1.33, .5, .085, z=base_tocha + .123, lenha=False, forca=6)
    braseiro['k'] = lambda q: vai(q, 102, 115) * (1 - vai(q, 135, 154))

    unha = liso('garra_escalada', (.095, .045, .024), (.42, .24, .105), .31, 38, .18, .3)
    for lado, fase in ((-1, 0), (1, 35)):
        V, F = [], []
        for j in range(15):
            for i in range(9):
                V.append((0, 0, 0))
                if j:
                    F.append(((j - 1) * 9 + i, (j - 1) * 9 + (i + 1) % 9,
                              j * 9 + (i + 1) % 9, j * 9 + i))
        garra_nova = malha_('garra_escalada', V, F, unha)

        def escala_zero0(q, lado=lado, fase=fase, o=garra_nova):
            x, y, g = percurso(q)
            mostra = vai(q, 280, 333)
            o.hide_render = mostra < .01
            ciclo = (q - 337 + fase) / 70
            k = math.floor(ciclo)
            u = ciclo - k
            a = 337 + k * 70 - fase
            y0 = percurso(max(1, a + 36))[1] + .19
            y1 = percurso(max(1, a + 106))[1] + .19
            troca = vai(u, .56, .98)
            py = mix(y0, y1, troca)
            px = x + lado * .195
            apoio = Vector((px, py, alt(px, py) + .009 +
                            .087 * math.sin(math.pi * troca)))
            raiz = Vector((x + lado * .16, y + .075,
                           alt(x + lado * .16, y + .075) + .105))
            meio = raiz.lerp(apoio, .55) + Vector((lado * .042, .055, .13))
            gancho = apoio + Vector((lado * .014, .048, .095))
            for j in range(15):
                t = j / 14
                p = (raiz * (1 - t) ** 3 + meio * (3 * (1 - t) ** 2 * t) +
                     gancho * (3 * (1 - t) * t * t) + apoio * t ** 3)
                p = raiz.lerp(p, mostra)
                r = (.026 * (1 - t) ** .72 + .001) * mostra
                for i in range(9):
                    w = 6.283 * i / 9
                    o.data.vertices[j * 9 + i].co = p + Vector((r * math.cos(w),
                                                                 .56 * r * math.sin(w),
                                                                 r * math.sin(w)))
            o.data.update()

        cada(escala_zero0)
    multidao('caranguejo',
             [(-3.85 + j * .72, -2.0 - .69 * i, 68 + 6 * (j % 7))
              for i in range(2) for j in range(12)],
             esc=.61, clara=True, moldes=3)
    cena(1, 165, (-1.31, .49, .62, .48), 'inteiro', mundo=245, altura=.43,
         lente=93, deriva=-8, aproxima=.13, desloc=0, f=7.1)
    cena(166, 327, escalador, 'busto', lado=-43, altura=.55,
         lente=87, deriva=13, aproxima=.14, desloc=.15)
    cena(328, 494, escalador, 'inteiro', lado=79, altura=.16,
         lente=75, deriva=-12, aproxima=.16, desloc=.14, f=6.3)
    cena(495, D, escalador, 'aberto', mundo=214, altura=1.86,
         lente=52, deriva=18, aproxima=-.27, desloc=.06, f=7.1)
