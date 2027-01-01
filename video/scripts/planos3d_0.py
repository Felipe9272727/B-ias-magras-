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

# --- redirigido na 3 (zero0)
# --- ajudantes da terceira passada (zero0)
def _braco_v3zero0(p, k, alvo, a=-100, b=10 ** 9, lado=1):
    """braço do polvo cuja PONTA toca alvo(q) exatamente: o que sobra do comprimento vira arco no alto, e nada se enrola em cima do objeto"""
    def curva_v3zero0(q, s, R0, d, T):
        w = vai(q, a, a + 45) * (1 - vai(q, b, b + 45))
        solto = R0 + d * (.60 * s.esc)
        solto = Vector((solto.x, solto.y, alt(solto.x, solto.y) + .025))
        F = solto.lerp(Vector(alvo(q)), w)
        v = F - R0
        u = Vector((v.x, v.y, 0))
        u = u.normalized() if u.length > .001 else d
        l = Vector((-u.y, u.x, 0)) * lado
        L = max(.02, v.length)
        cima = Vector((0, 0, 1))

        def arco(g):
            B1 = R0 + d * (.22 * L) + l * (.55 * g) + cima * (.05 * s.esc + .42 * g)
            B2 = F - u * (.16 * L) + l * (.30 * g) + cima * (.05 * s.esc + .60 * g)
            P = []
            for i in range(37):
                t = i / 36
                r = 1 - t
                P.append(R0 * r ** 3 + B1 * (3 * r * r * t) + B2 * (3 * r * t * t) + F * t ** 3)
            return P, sum((P[i + 1] - P[i]).length for i in range(36))

        lo, hi = 0., 1.6 * T
        for _ in range(13):
            g = (lo + hi) / 2
            if arco(g)[1] < T * .995:
                lo = g
            else:
                hi = g
        P = arco(lo)[0]
        for c in P[2:]:
            c.z = max(c.z, alt(c.x, c.y) + .012)
        return P

    p.extra[k] = curva_v3zero0


def _tinta_v3zero0():
    return liso('tinta_de_polvo_v3zero0', (.012, .009, .014), (.040, .026, .034), .42, 40, 0, .25)


def _traco_v3zero0(pontos, larg, pai=None, progresso=None):
    """um risco grosso sobre a superfície. pontos = [Vector]; progresso(q) 0..1 vai riscando"""
    n = len(pontos)
    V = []
    for i, c in enumerate(pontos):
        t = pontos[min(n - 1, i + 1)] - pontos[max(0, i - 1)]
        t = Vector((t.x, t.y, 0))
        t = t.normalized() if t.length > 1e-6 else Vector((1, 0, 0))
        l = Vector((-t.y, t.x, 0)) * larg * (.62 + .38 * math.sin(math.pi * (i + .6) / (n + .2)))
        V += [c - l, c + l]
    F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)]
    o = malha_('traco_de_tinta', [tuple(v) for v in V], F, _tinta_v3zero0())
    if pai is not None:
        o.parent = pai
    if progresso:
        def risca_v3zero0(q):
            k = s01(progresso(q)) * (n - 1)
            o.hide_render = k <= .01
            C = []
            for i in range(n):
                if i <= k:
                    a_, b_ = V[2 * i], V[2 * i + 1]
                else:
                    j = min(n - 2, int(k))
                    f = k - j
                    a_, b_ = V[2 * j].lerp(V[2 * j + 2], f), V[2 * j + 1].lerp(V[2 * j + 3], f)
                C.extend((*a_, *b_))
            o.data.vertices.foreach_set('co', C)
            o.data.update()
        cada(risca_v3zero0)
    return o


def _simbolo_v3zero0(tipo):
    """a marca de cada doente, em linhas de (u, v) entre -1 e 1: três riscos, círculo com ponto, cruz"""
    if tipo == 0:
        return [[(x, -.78 + 1.56 * i / 8) for i in range(9)] for x in (-.62, 0, .62)]
    if tipo == 1:
        return [[(.72 * math.cos(6.35 * i / 26 + 1.5), .72 * math.sin(6.35 * i / 26 + 1.5)) for i in range(27)],
                [(-.16 + .32 * i / 5, .02) for i in range(6)]]
    return [[(-.72 + 1.44 * i / 8, -.72 + 1.44 * i / 8) for i in range(9)],
            [(-.72 + 1.44 * i / 8, .72 - 1.44 * i / 8) for i in range(9)]]


def _marca_v3zero0(o, r, tipo):
    """pinta a marca grossa e escura no fundo da concha"""
    for linha in _simbolo_v3zero0(tipo):
        P = []
        for u, v in linha:
            x, y = .48 * r * u + .05 * r, .48 * r * v
            t = math.hypot(x, y) / r
            P.append(Vector((x, y, r * .62 * t ** 2.1 + .060 * r)))
        _traco_v3zero0(P, .062 * r, o)


def _casca_v3zero0(x, y, r):
    """casca grande e clara, quase plana, virada para cima: a folha onde o Sapru escreve. Devolve (objeto, ponto(u, v))"""
    n, K = 96, 18
    def fundo(d):
        return .018 * r + .17 * r * d ** 2.6
    V, F = [], []
    for j in range(K + 1):
        d = j / K
        for i in range(n):
            w = math.tau * i / n
            R = r * d * (1 + .05 * math.cos(w - 1.57) + .012 * math.cos(w * 17) * d ** 3)
            V.append((1.12 * R * math.cos(w), R * math.sin(w),
                      fundo(d) + .010 * r * math.cos(w * 17) * d ** 5))
    for j in range(K):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    o = malha_('casca_de_anotar', V, F,
               liso('nacar_v3zero0', (.70, .63, .50), (.92, .87, .74), .34, 7, 0, .30))
    o.modifiers.new('g', 'SOLIDIFY').thickness = .05 * r
    h = max(alt(x + .6 * r * math.cos(k), y + .6 * r * math.sin(k)) for k in range(7))
    o.location = (x, y, h + .012)
    o.rotation_euler = (gr(7), 0, 0)

    def ponto(u, v):
        X, Y = r * u, r * v
        return Vector((X, Y, fundo(math.hypot(X / 1.12, Y) / r) + .016 * r))
    return o, ponto


def _asa_v3zero0(z, lado, alvo, peso):
    """leva a ponta da asa (onde fica a garra) até alvo(q), dobrando ombro e cotovelo. Chamar antes de garra() e segura()"""
    def move_v3zero0(q):
        k = s01(peso(q))
        if k < .003:
            return
        PB, bo = z.arm.pose.bones, z.arm.data.bones
        na, nb = 'asa_1.' + lado, 'asa_2.' + lado
        W = z.arm.matrix_world.copy()
        Wi = W.inverted()
        A, B = W @ PB[na].matrix, W @ PB[nb].matrix
        p, e = A.translation.copy(), B.translation.copy()
        L = (bo[nb].head_local - bo[na].head_local).length * 1.15 * .94
        ponta = B @ Vector((0, L, 0))
        t = ponta.lerp(Vector(alvo(q)), k)
        l1, l2 = (e - p).length, (ponta - e).length
        v = t - p
        if min(l1, l2, v.length) < 1e-4:
            return
        d = v.normalized()
        dist = min((l1 + l2) * .995, max(abs(l1 - l2) + 1e-3, v.length))
        t = p + d * dist
        x, y, g = z.onde(q)[:3]
        fora = Vector((math.sin(g), -math.cos(g), 0)) * (1 if lado == 'R' else -1) + Vector((0, 0, .15))
        u = (e - p).lerp(fora * l1, .6)
        u = u - d * u.dot(d)
        if u.length < 1e-4:
            u = d.cross(Vector((0, 0, 1)))
        h = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
        novo = p + d * h + u.normalized() * math.sqrt(max(0, l1 * l1 - h * h))
        M1 = (Wi @ Matrix.Translation(p) @ (e - p).rotation_difference(novo - p).to_matrix().to_4x4()
              @ Matrix.Translation(-p) @ A)
        M2 = (Wi @ Matrix.Translation(novo) @ (ponta - e).rotation_difference(t - novo).to_matrix().to_4x4()
              @ Matrix.Translation(-e) @ B)
        ra, rb = bo[na], bo[nb]
        PB[na].matrix_basis = (PB[na].parent.matrix @ ra.parent.matrix_local.inverted() @ ra.matrix_local).inverted() @ M1
        PB[nb].matrix_basis = (M1 @ ra.matrix_local.inverted() @ rb.matrix_local).inverted() @ M2
        bpy.context.view_layer.update()
    PRESOS.append(move_v3zero0)


def _bloco_v3zero0(x, y, z, lx, ly, lz, mt, giro=0, sem=1, bis=.02):
    """pedra lavrada de topo plano, com quinas gastas"""
    g = random.Random(sem)
    n = 16
    V, F = [], []
    for h, k in ((0, 1.05), (.25, 1.03), (.8, 1.0), (1, .96)):
        for i in range(n):
            a = math.tau * i / n
            c, s = math.cos(a), math.sin(a)
            f = 1 / max(abs(c), abs(s)) ** .72
            V.append((lx / 2 * c * f * k * g.uniform(.95, 1.04), ly / 2 * s * f * k * g.uniform(.95, 1.04), lz * h))
    for j in range(3):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    F.append(tuple(range(n))[::-1])
    F.append(tuple(range(3 * n, 4 * n)))
    o = malha_('pedra_lavrada', V, F, mt, False)
    o.location = (x, y, z)
    o.rotation_euler = (0, 0, gr(giro))
    m = o.modifiers.new('b', 'BEVEL')
    m.width = bis
    m.segments = 3
    return o


def _brasa_v3zero0(nome, forca):
    def faz(nt, b):
        v = ruido(nt, 16, 5, .3, .7, 'Object')
        nt.links.new(mistura(nt, v, (.25, .04, .01), (.55, .16, .03)), b.inputs['Base Color'])
        nt.links.new(mistura(nt, v, (1, .13, .008), (1, .42, .06)), b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = forca
        b.inputs['Roughness'].default_value = .5
    return _mat(nome, faz)


def _martelo_v3zero0(mao, angulo, mostra, comp=.33):
    """martelo de ferreiro: cabo preso na garra (mao(q)), cabeça na outra ponta; angulo(q) em graus acima do chão, batendo para +x"""
    raiz = bpy.data.objects.new('martelo_v3zero0', None)
    sc.collection.objects.link(raiz)
    n = 14
    V = [(.0125 * (1 + .18 * math.cos(math.tau * i / n * 2)) * math.cos(math.tau * i / n), y,
          .0145 * math.sin(math.tau * i / n)) for y in (-.085, .10, comp) for i in range(n)]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)]
    F += [tuple(range(n)), tuple(range(3 * n - 1, 2 * n - 1, -1))]
    partes = [malha_('cabo', V, F, MADEIRA())]
    V = [(sx * .078, comp + sy * .036, sz * .036) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    cab = malha_('cabeca_de_ferro', V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], METAL(), False)
    m = cab.modifiers.new('b', 'BEVEL')
    m.width = .009
    m.segments = 3
    partes.append(cab)
    for c in partes:
        c.parent = raiz

    def empunha_v3zero0(q):
        a = gr(angulo(q))
        y_ = Vector((math.cos(a), 0, math.sin(a)))      # cabo
        x_ = Vector((-math.sin(a), 0, math.cos(a)))     # face de cima da cabeça
        raiz.location = Vector(mao(q))
        raiz.rotation_mode = 'QUATERNION'
        raiz.rotation_quaternion = Matrix((x_, y_, x_.cross(y_))).transposed().to_quaternion()
        for c in partes:
            c.hide_render = not mostra(q)
    PRESOS.append(empunha_v3zero0)
    return raiz


def _fagulhas_v3zero0(x, y, z, golpes, n=22):
    g = random.Random(77)
    mt = _brasa_v3zero0('fagulha_v3zero0', 14)
    for i in range(n):
        o = malha_('fagulha', *_bola(g.uniform(.0035, .0075), 6, g), mt)
        o.visible_shadow = False
        a, v, vz, vida_ = g.uniform(0, 6.28), g.uniform(.5, 1.5), g.uniform(.5, 1.9), g.uniform(14, 30)

        def voa_v3zero0(q, o=o, a=a, v=v, vz=vz, vida_=vida_):
            dt = min([q - t for t in golpes if q >= t] + [999.])
            o.hide_render = dt > vida_
            t = min(dt, vida_) / FPS
            o.location = (x + v * t * math.cos(a), y + v * t * math.sin(a), z + vz * t - 4.9 * t * t)
            k = 1 - .7 * s01(dt / vida_)
            o.scale = (k, k, k)
        cada(voa_v3zero0)


def _punhado_v3zero0(mao, chao_, q0, solta):
    """a neve que a garra apanha: um bolo irregular preso entre os dedos, e grãos que escorrem"""
    g = random.Random(41)
    M = liso('neve_na_mao_v3zero0', (.80, .86, .93), (.95, .97, 1), .8, 60)
    bolos = []
    for i in range(7):
        o = malha_('punhado_de_neve', *_bola(g.uniform(.020, .034), 11, g), M)
        bolos.append((o, Vector((g.uniform(-.032, .032), g.uniform(-.026, .026), g.uniform(-.030, .012)))))
    graos = []
    for i in range(46):
        o = malha_('grao_de_neve', *_bola(g.uniform(.0035, .010), 7, g), M)
        graos.append((o, g.uniform(q0 + 4, solta), g.uniform(-.03, .03), g.uniform(-.03, .03), g.uniform(.0, .25)))

    def leva_v3zero0(q):
        m = Vector(mao(q))
        k = vai(q, q0 - 8, q0 + 14) * (1 - .72 * vai(q, q0 + 60, solta))
        for o, d in bolos:
            o.hide_render = k < .03
            o.location = m + d * (.6 + .4 * k) + Vector((0, 0, -.018))
            o.scale = (max(.01, k),) * 3
        for o, t0, dx, dy, vx in graos:
            t = (q - t0) / FPS
            o.hide_render = t < 0
            c = Vector(mao(t0))
            tt = max(0, t)
            o.location = (c.x + dx + vx * tt, c.y + dy, max(chao_ + .004, c.z - .035 - 3.2 * tt * tt))
    PRESOS.append(leva_v3zero0)


def p_05d():
    lugar('baia', 'turvo',
          furos=[(-1.1, .5, .75, .25), (1.2, .8, .8, .25), (.1, 2.6, 1.0, .25)],
          pedras=22, livre=lambda x, y: abs(x) > 2.9 or y < -2.9 or y > 3.9)

    sapru = polvo(esc=.9, tom=(1, 1, 1), rota=[
        (1, 0, .42, 250), (40, 0, .42, 290), (78, 0, .42, 262),
        (120, 0, .42, 236), (168, 0, .34, 268), (250, 0, .34, 274),
        (322, 0, .34, 268), (D, 0, .34, 290)])
    esquerda = polvo(esc=.75, palido=.5, passo=94, alto=.065, rota=[
        (1, -1.20, .46, 318), (90, -1.20, .46, 300), (150, -1.14, .38, 306),
        (250, -1.14, .38, 318), (D, -1.14, .38, 330)])
    direita = polvo(esc=.8, palido=.5, passo=97, alto=.06, rota=[
        (1, 1.28, .78, 232), (80, 1.24, .74, 226), (160, 1.24, .74, 238),
        (262, 1.24, .74, 222), (D, 1.22, .71, 214)])
    fundo = polvo(esc=.72, palido=.5, passo=100, alto=.055, rota=[
        (1, .10, 2.52, 268), (120, .10, 2.46, 256), (D, .10, 2.44, 274)])
    estado(esquerda, 'doente', forte=.95)
    estado(direita, 'doente', forte=.95)
    estado(fundo, 'doente', forte=.85)
    facho('claude', sapru, forte=1.5, raio=.60)   # a mesma luz do começo ao fim

    # uma concha por doente, na borda da poça dele, cada uma com a sua marca
    c1 = Vector((-.66, -.16, alt(-.66, -.16) + .006))
    c2 = Vector((.72, .02, alt(.72, .02) + .006))
    c3 = Vector((.10, 1.38, alt(.10, 1.38) + .006))
    conchas = []
    for i, (c, r) in enumerate(((c1, .17), (c2, .17), (c3, .16))):
        o = concha(c.x, c.y, r, 0)
        o.rotation_euler = (gr(15), 0, gr((8, -10, 0)[i]))
        _marca_v3zero0(o, r, i)
        conchas.append(o)

    def _leva1_v3zero0(q):
        k = vai(q, 6, 44)
        p = Vector((-.34, -.12, c1.z + .26)).lerp(c1, k)
        puxa = vai(q, 132, 162)
        return p + Vector((-.055 * puxa, .035 * puxa, .05 * math.sin(math.pi * k)))

    def _leva2_v3zero0(q):
        k = vai(q, 34, 74)
        return Vector((.36, -.06, c2.z + .28)).lerp(c2, k) + Vector((0, 0, .05 * math.sin(math.pi * k)))

    cada(lambda q: (setattr(conchas[0], 'location', _leva1_v3zero0(q)),
                    setattr(conchas[1], 'location', _leva2_v3zero0(q))))
    _braco_v3zero0(sapru, 1, lambda q: _leva1_v3zero0(min(q, 112)) + Vector((.135, .065, .085))
                   + Vector((.10, .10, .16)) * vai(q, 112, 150), lado=-1)
    _braco_v3zero0(sapru, 6, lambda q: _leva2_v3zero0(q) + Vector((-.135, .065, .085))
                   + Vector((-.16, .12, .14)) * vai(q, 82, 120), lado=1)
    # o doente estende o braço, encosta na beira e puxa a concha para perto
    _braco_v3zero0(esquerda, 7, lambda q: Vector((-.90, .10, alt(-.90, .10) + .04)).lerp(
        _leva1_v3zero0(q) + Vector((-.105, .105, .075)), vai(q, 92, 128)), lado=1)
    _braco_v3zero0(direita, 0, lambda q: Vector((.98, .32, alt(.98, .32) + .04)).lerp(
        c2 + Vector((.11, .10, .075)), vai(q, 84, 124)), lado=-1)

    # a casca onde ele anota: uma linha por doente, a marca e o que curou
    casca, folha = _casca_v3zero0(0, -.34, .27)
    linhas = []
    for i, v in enumerate((.46, 0, -.46)):
        for linha in _simbolo_v3zero0(i):
            linhas.append([(-.54 + .17 * a_, v + .17 * b_) for a_, b_ in linha])
        linhas.append([(-.18 + .76 * k / 20, v + .075 * math.sin(k * .95)) for k in range(21)])
    tam = [max(.20, sum(math.hypot(c[0] - a_[0], c[1] - a_[1]) for a_, c in zip(L, L[1:]))) for L in linhas]
    ini, fim = 182, D - 20
    salto = 5.
    util = (fim - ini - salto * len(linhas)) / sum(tam)
    agenda, q_ = [], float(ini)
    for L, t in zip(linhas, tam):
        agenda.append((q_, q_ + t * util, L))
        q_ += t * util + salto
    for a_, b_, L in agenda:
        _traco_v3zero0([folha(u, v) + Vector((0, 0, .003)) for u, v in L], .0085, casca,
                       lambda q, a_=a_, b_=b_: (q - a_) / max(1, b_ - a_))

    def _pena_v3zero0(q):
        """a ponta do braço está sempre em cima do risco que nasce"""
        ant = None
        for a_, b_, L in agenda:
            if q < a_:
                p = folha(*L[0])
                if ant is None:
                    return p + Vector((.03, .03, .035 + .10 * (1 - vai(q, 150, ini))))
                k = s01((q - ant[0]) / max(1, a_ - ant[0]))
                return ant[1].lerp(p, k) + Vector((0, 0, .012 + .035 * math.sin(math.pi * k)))
            if q <= b_:
                f = s01((q - a_) / max(1, b_ - a_)) * (len(L) - 1)
                i = min(len(L) - 2, int(f))
                return folha(*L[i]).lerp(folha(*L[i + 1]), f - i) + Vector((0, 0, .010))
            ant = (b_, folha(*L[-1]))
        return ant[1] + Vector((0, .02, .012 + .07 * vai(q, ant[0], ant[0] + 16)))

    inclina = Matrix.Rotation(gr(7), 4, 'X')
    base = Vector(casca.location)
    _braco_v3zero0(sapru, 7, lambda q: base + (inclina @ _pena_v3zero0(q)), lado=1)
    _braco_v3zero0(sapru, 0, lambda q: base + Vector((-.29, .03, .05 + .006 * math.sin(q * .06))), lado=-1)   # segura a casca

    sapru.olhe = [(1, esquerda), (40, direita), (84, (-.66, -.16, .05)), (160, (0, -.34, .03)), (326, direita)]
    esquerda.olhe = [(1, sapru), (90, (-.66, -.16, .05)), (176, sapru)]
    direita.olhe = [(1, sapru), (74, (.72, .02, .05)), (200, sapru)]
    fundo.olhe = [(1, sapru), (100, (.10, 1.38, .05)), (230, sapru)]
    esquerda.susto = [46]
    direita.susto = [76]
    direita.sacode = [292]
    luz((1, .93, .82), -.9, -1.9, 1.9, 42, 1.6, (0, -.1, .05))

    # 1: de cima, três doentes, três conchas chegando.
    cena(1, 88, (.03, .52, .02, 2.25), 'busto',
         mundo=262, altura=1.80, lente=42, deriva=8, aproxima=.12, desloc=0, f=10)
    # 2: a concha com a marca, e o doente que a puxa para si.
    cena(89, 172, (-.74, .0, .05, 1.0), 'busto',
         mundo=302, altura=1.90, lente=72, deriva=-9, aproxima=.14, desloc=0, f=8)
    # 3: bem em cima da casca, o risco nascendo na ponta do braço.
    cena(173, 264, (0, -.33, .04, .80), 'busto',
         mundo=250, altura=2.90, lente=50, deriva=8, aproxima=.10, desloc=0, f=9)
    # 4: ele inteiro sobre a casca cheia, na mesma luz.
    cena(265, D, (.02, -.03, .15, 1.22), 'busto',
         mundo=296, altura=1.50, lente=60, deriva=-10, aproxima=.14, desloc=0, f=9)


def p_09e():
    lugar('escarpa', 'neve', pedras=22,
          livre=lambda x, y: (abs(x) > 5.4 or y < -4.2 or y > 5.6))
    vulcao()
    corta = 240   # a garra na neve vira a garra no martelo

    # ---- a forja, com fogo lá dentro
    porta = abrigo(.9, 1.5, 1.0, 250)
    porta.fecha(612, 738)
    fogo(.80, 1.18, .46, forca=40)
    brasa_ = luz((1, .40, .10), .70, .92, .42,
                 lambda q: 36 * (1 - .96 * vai(q, 650, 736)) * (1 + .10 * math.sin(q * .31)), .5, (.35, -.05, .05))

    # ---- a bigorna de pedra com o ferro em brasa
    bx, by = -.40, -.22
    bz = alt(bx, by)
    _bloco_v3zero0(bx, by, bz - .05, .50, .36, .35,
                   liso('basalto_v3zero0', (.055, .055, .062), (.19, .18, .175), .78, 15), 8, 3)
    topo_ = bz + .30
    ferro = _bloco_v3zero0(bx + .02, by, topo_ - .002, .30, .062, .030, _brasa_v3zero0('ferro_em_brasa_v3zero0', 5.5), 4, 9, .006)
    golpes = [268, 312, 356, 400, 444]

    # ---- 1. a garra do ano 200: outro pinguim, na neve aberta
    ax, ay = 4.10, -1.55
    antigo = pinguim(esc=1.30, penas_=False, rota=[
        (1, ax, ay, 0), (132, ax, ay, 0), (corta, ax, ay, 14), (D, ax, ay, 90)])
    cada(lambda q: setattr(antigo, 'inclina', .74 * (1 - .78 * vai(q, 78, 142))))
    neve_ = alt(ax + .42, ay - .24)

    def _mao_antiga_v3zero0(q):
        baixo = Vector((ax + .42, ay - .26, neve_ + .035))
        cima = Vector((ax + .36, ay - .15, neve_ + .60))
        p = baixo + Vector((-.03, -.02, .14)) * (1 - vai(q, 8, 36))
        p = p + Vector((-.035, 0, 0)) * vai(q, 38, 62)   # raspa
        return p.lerp(cima, vai(q, 76, 146)) + Vector((0, 0, .008 * math.sin(q * .08) * vai(q, 140, 160)))

    _asa_v3zero0(antigo, 'R', _mao_antiga_v3zero0, lambda q: 1 - vai(q, corta + 20, corta + 60))
    antigo.fecha = lambda q: .06 + .80 * vai(q, 40, 70) - .22 * vai(q, 158, 182) + .34 * vai(q, 206, 230)
    garra(antigo, esc=1.5)
    _punhado_v3zero0(lambda q: _mao_antiga_v3zero0(q) + Vector((.015, 0, -.02)), neve_, 60, 236)
    antigo.olhe = [(1, (ax + .42, ay - .26, .05)), (150, (ax + .36, ay - .15, .60)), (corta, None)]
    antigo.sacode = [186]
    montinho = malha_('neve_revolvida', *_bola(.085, 15, random.Random(8)),
                      liso('neve_solta_v3zero0', (.78, .84, .92), (.93, .96, 1), .85, 45))
    montinho.location = (ax + .47, ay - .27, neve_ - .035)

    # ---- 2. quinhentos anos depois: a mesma garra, o mesmo gesto, um martelo
    fx, fy = -1.05, -.02
    ferreiro = pinguim(esc=1.35, faixa=True, penas_=False, rota=[
        (1, fx, fy, 4), (300, fx, fy, 0), (470, fx, fy, 2), (520, fx, fy, 40),
        (610, fx, fy, 24), (700, fx, fy, 14), (D, fx, fy, 30)])

    def _sobe_v3zero0(q):
        return sum(vai(q, t - 28, t - 11) * (1 - vai(q, t - 9, t)) for t in golpes) \
            + .10 * sum(vai(q, t + 1, t + 6) * (1 - vai(q, t + 6, t + 15)) for t in golpes)

    hx, hz = bx - .33, topo_ + .030 + .080
    def _mao_ferreiro_v3zero0(q):
        k = _sobe_v3zero0(q)
        fim = vai(q, 456, 500)
        return Vector((hx - .05 * k - .02 * fim, by, hz + .145 * k + .03 * fim))

    cada(lambda q: setattr(ferreiro, 'inclina', .16 - .12 * _sobe_v3zero0(q) - .08 * vai(q, 470, 520)))
    _asa_v3zero0(ferreiro, 'R', _mao_ferreiro_v3zero0, lambda q: 1)
    ferreiro.fecha = lambda q: .92
    garra(ferreiro, esc=1.5)
    _martelo_v3zero0(_mao_ferreiro_v3zero0, lambda q: 66 * _sobe_v3zero0(q), lambda q: True)
    _fagulhas_v3zero0(bx, by, topo_ + .035, golpes)
    luz((1, .36, .08), bx, by, topo_ + .30,
        lambda q: 9 + 26 * max([0.] + [math.exp(-(q - t) / 7) for t in golpes if q >= t]), .25, (bx, by, topo_))
    ferreiro.olhe = [(1, (bx, by, .33)), (500, (.55, .5, .4))]

    # ---- 3. a família que esconde a lâmina: entre duas pedras, com neve por cima
    ex, ey = -1.98, -1.62
    ez = alt(ex, ey)
    pedra(ex - .17, ey - .01, .33, .5, afunda=.10, achata=1.0)
    pedra(ex + .19, ey + .02, .31, 2.1, afunda=.10, achata=.95)
    mae = pinguim(esc=1.24, penas_=False, rota=[
        (1, -2.45, -1.38, 0), (480, -2.45, -1.38, 352), (516, -2.45, -1.38, 10),
        (560, -2.45, -1.38, 0), (606, -2.45, -1.38, 30), (D, -2.45, -1.38, 42)])
    filho = pinguim(esc=.84, rota=[
        (1, -2.62, -.72, 20), (500, -2.62, -.72, 60), (560, -2.62, -.72, 12), (D, -2.62, -.72, 48)])

    def _mao_mae_v3zero0(q):
        alto = Vector((ex - .03, ey, ez + .50))
        fundo_ = Vector((ex - .01, ey, ez + .245))
        neve1 = Vector((ex - .17, ey - .02, ez + .30))
        neve2 = Vector((ex + .03, ey + .01, ez + .225))
        p = alto.lerp(fundo_, vai(q, 502, 544))
        p = p.lerp(neve1, vai(q, 548, 562))
        p = p.lerp(neve2, vai(q, 564, 582))
        return p.lerp(alto + Vector((-.10, .10, 0)), vai(q, 604, 650))

    cada(lambda q: setattr(mae, 'inclina', .34 * vai(q, 494, 540) * (1 - vai(q, 596, 640))))
    _asa_v3zero0(mae, 'R', _mao_mae_v3zero0, lambda q: 1)
    mae.fecha = lambda q: .90 - .75 * vai(q, 542, 552) + .30 * vai(q, 600, 630)
    garra(mae, esc=1.4)
    lamina = ferramenta('lamina', .62)

    def _lamina_v3zero0(q):
        m = _mao_mae_v3zero0(min(q, 544))
        desce = .085 * vai(q, 544, 556)
        lamina.location = m + Vector((0, 0, .025 - desce))
        lamina.rotation_euler = (gr(-90), gr(0), gr(8 + 12 * math.sin(q * .05) * (1 - vai(q, 500, 530))))

    PRESOS.append(_lamina_v3zero0)
    tampa = malha_('neve_que_cobre', *_bola(.105, 17, random.Random(12)),
                   liso('neve_solta_v3zero0', (.78, .84, .92), (.93, .96, 1), .85, 45))

    def _cobre_v3zero0(q):
        k = vai(q, 562, 584)
        tampa.hide_render = k < .01
        tampa.location = Vector((ex - .15, ey - .02, ez + .22)).lerp(Vector((ex + .005, ey, ez + .165)), k)
        tampa.scale = (1.15 * max(.02, k), .95 * max(.02, k), .62 * max(.02, k))
    cada(_cobre_v3zero0)
    mae.olhe = [(1, None), (478, (.2, -.2, .9)), (506, (ex, ey, .2)), (584, (.4, .1, .9))]
    filho.olhe = [(440, mae), (488, (-.9, .1, .9)), (540, (ex, ey, .2)), (590, mae)]
    mae.susto = [482]
    filho.susto = [486]

    # ---- 4. o bando empurra a laje e fecha a boca da forja
    ux, uy = -math.cos(gr(-20)), -math.sin(gr(-20))   # sentido em que a laje corre
    bando = []
    for i, (x0, y0, s, g_) in enumerate(((2.06, -.02, 1.24, 160), (2.60, -.20, 1.16, 161))):
        anda_ = .80 if i == 0 else .76
        p = pinguim(esc=s, rota=[
            (1, x0 + .55, y0 - .20, g_), (540, x0 + .55, y0 - .20, g_), (606, x0, y0, g_),
            (738, x0 + ux * anda_, y0 + uy * anda_, g_), (D, x0 + ux * anda_, y0 + uy * anda_, g_)])
        cada(lambda q, p=p: setattr(p, 'inclina', .30 * vai(q, 594, 622) * (1 - vai(q, 738, 764))))
        poe_asa(p, lambda q: .10 + .30 * vai(q, 590, 620) * (1 - vai(q, 738, 764)), lambda q: -.35)
        p.olhe = [(1, None), (590, (.55, .54, .4))]
        p.sacode = [744 + 6 * i]
        bando.append(p)
    vigia = pinguim(esc=1.18, rota=[
        (1, -1.85, 1.30, 318), (420, -1.85, 1.30, 300), (640, -1.85, 1.30, 338), (D, -1.85, 1.30, 330)])
    vigia.olhe = [(1, ferreiro), (600, bando[0]), (730, (.55, .54, .4))]
    vigia.susto = [738]
    ferreiro.sacode = [742]
    multidao('pinguim', [(-3.4 + .88 * j, 3.72 + i * .95 + .15 * (j % 2), 250 + 8 * (j % 5))
                         for i in range(2) for j in range(9)], esc=1.08, moldes=3)

    # 1: a garra desce, fecha na neve e leva um punhado.
    cena(1, 126, (ax + .41, ay - .24, .17, .98), 'olhos',
         mundo=272, altura=.62, lente=80, deriva=7, aproxima=.16, desloc=0, f=8)
    # 2: o punhado na altura do rosto; a garra fecha.
    cena(127, corta - 1, (ax + .32, ay - .12, .74, 1.14), 'busto',
         mundo=292, altura=.44, lente=80, deriva=-7, aproxima=.34, desloc=0, f=7.1)
    # 3: corte no gesto: a mesma garra, agora com o martelo.
    cena(corta, 340, (bx - .17, by, .54, 1.20), 'olhos',
         mundo=274, altura=.60, lente=80, deriva=6, aproxima=-.10, desloc=0, f=8)
    # 4: o ferreiro inteiro batendo, a forja acesa atrás.
    cena(341, 462, (-.42, .0, .52, 2.10), 'busto',
         mundo=251, altura=.66, lente=52, deriva=9, aproxima=.10, desloc=0, f=8)
    # 5: a lâmina some entre as pedras.
    cena(463, 604, (-2.08, -1.54, .42, 1.42), 'busto',
         mundo=299, altura=.72, lente=70, deriva=-9, aproxima=.20, desloc=0, f=8)
    # 6: a laje corre, a luz da forja se apaga.
    cena(605, D, (.66, .40, .50, 2.50), 'busto',
         mundo=257, altura=.62, lente=46, deriva=-7, aproxima=.14, desloc=0, f=9)
