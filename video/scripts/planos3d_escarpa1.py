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


def p_01a():  # As três escolhas se acendem em sequência na mesma língua de areia.
    lugar('praia', mar=True)
    caranguejo(-1.08, -.63, 270, .96, espiral_=True, rota=_rota_escarpa((0, -1.08, -.63, 270), (.12, -1.08, -.63, 270), (.38, -.76, -.63, 270), (1, -.76, -.63, 270)))
    pinguim(-.05, .69, 226, 1.12, faixa=True, penas_=False, rota=_rota_escarpa((0, -.05, .69, 226), (.30, -.05, .69, 226), (.57, -.05, .69, 267), (1, -.05, .69, 267)))
    p = polvo(.91, -.13, 248, .94, anel=True, perna=False)
    braco(p, 7, lambda q: Vector((.55, -.83, alt(.55, -.83) + .035 + .085 * math.sin(math.pi * vai(q, D * .64, D * .94)))), int(D * .57), int(D * .97))
    luz('chatgpt', -1.23, -.92, 1.35, lambda q: 155 * vai(q, D * .04, D * .25), .95, (-.78, -.63, .12))
    luz('gemini', -.22, .17, 2.06, lambda q: 180 * vai(q, D * .25, D * .48), 1.05, (-.05, .69, .65))
    luz('claude', 1.34, -.58, 1.52, lambda q: 165 * vai(q, D * .48, D * .72), 1.0, (.91, -.13, .25))
    camera([(1, (-.48, -3.35, .86), (0, -.03, .49), 32, 5.6), (D, (.08, -3.03, .73), (0, -.05, .47), 32, 5.0)])


def p_01c3():  # O azul abandona a neve e a formação se abre em cinco caminhos.
    lugar('escarpa', 'neve')
    for i, (x, y, g, u, v, h) in enumerate(((-.65, -.08, 248, -1.43, -.22, 190), (.65, -.08, 292, 1.43, -.22, 350), (-.36, .69, 175, -.94, 1.43, 128), (.36, .69, 12, .94, 1.43, 52), (0, -.52, 270, 0, -1.02, 270))):
        t = .19 + .045 * i
        pinguim(x, y, g, 1.04, penas_=False, rota=_rota_escarpa((0, x, y, g), (t, x, y, g), (t + .14, x, y, h), (1, u, v, h)))
    luz('gemini', .15, -.22, 2.35, lambda q: 190 * (1 - vai(q, D * .05, D * .46)), 2.1, (0, .12, .45))
    camera([(1, (1.03, -3.64, .73), (0, .12, .55), 36, 5.6), (D, (.25, -4.32, .84), (0, .09, .56), 35, 6.3)])


def p_02e():  # Os companheiros convergem e Orin se vira até a faixa encontrar o sol.
    lugar('escarpa', 'tarde')
    c = int(D * .49)
    for x, y, u, v, g in ((-1.36, .32, -.76, .18, 347), (1.36, .32, .76, .18, 193), (-.95, 1.45, -.43, 1.02, 320), (.95, 1.45, .43, 1.02, 220)):
        pinguim(x, y, g, 1.09, penas_=False, rota=_rota_escarpa((0, x, y, g), (.42, u, v, g), (.60, u, v, 270), (1, u, v, 270)))
    pinguim(0, -.24, 310, 1.29, faixa=True, penas_=False, rota=_rota_escarpa((0, 0, -.24, 310), (.40, 0, -.24, 310), (.72, 0, -.24, 252), (1, 0, -.24, 257)), faz=[('canta', int(D * .78), .8)])
    luz((1, .79, .48), -1.58, -2.15, 1.80, lambda q: 65 + 115 * vai(q, D * .44, D * .74), 1.65, (0, -.24, .77))
    luz((.72, .82, 1), 1.8, -2.4, 2.2, 85, 2.8, (0, .1, .55))
    camera([(1, (-1.45, -4.15, .82), (0, .30, .62), 36, 5.6), (c, (-.77, -3.84, .73), (0, .13, .64), 37, 4.5)],
           [(c + 1, (.42, -3.85, .72), (0, -.20, .66), 40, 3.5), (D, (-.28, -3.65, .69), (0, -.22, .67), 40, 3.2)])


def p_02l():  # Duas fileiras fecham a passagem do vento em torno do pequeno.
    lugar('escarpa', 'neve')
    pinguim(0, -.32, 275, .61, penas_=False, rota=_rota_escarpa((0, 0, -.32, 275), (.34, 0, -.32, 275), (.75, 0, -.32, 235), (1, 0, -.32, 235)))
    for x, y, g in ((-.38, .61, 304), (.38, .61, 236)):
        pinguim(x, y, g, 1.13, penas_=False)
    for s in (-1, 1):
        g = 345 if s < 0 else 195
        pinguim(s * 1.12, -.07, g, 1.12, penas_=False, rota=_rota_escarpa((0, s * 1.12, -.07, g), (.73, s * .63, -.20, g), (1, s * .63, -.20, 270 + s * 26)))
    luz((.78, .86, 1), -.7, -2.3, 1.8, 100, 2.3, (0, -.25, .30))
    camera([(1, (.86, -3.42, .55), (0, -.05, .52), 37, 4.5), (D, (.39, -3.22, .49), (0, -.12, .51), 38, 4.0)])


def p_04g():  # A ponta da asa procura apoio, fecha os dedos e ergue o graveto diante do jovem.
    lugar('escarpa', 'neve')
    c, d = int(D * .34), int(D * .68)
    z = _ave_escarpa(-.19, -.08, 278, 1.27)
    z.fecha = lambda q: .06 + .91 * vai(q, D * .24, D * .43)
    poe_asa(z, lambda q: .12 + .32 * vai(q, D * .42, D * .65), lambda q: .12 - .12 * vai(q, D * .08, D * .22) + .53 * vai(q, D * .44, D * .69) - .16 * vai(q, D * .80, D * .96), so='R')
    segura(z, ferramenta('vara', .46), 'asa_2.R', (0, .22, 0), (0, 0, 90))
    _ave_escarpa(.80, .51, 220, .82, rota=_rota_escarpa((0, .80, .51, 220), (.57, .80, .51, 220), (.78, .80, .51, 200), (1, .80, .51, 200)))
    pedra(-1.27, .42, .40, 36, afunda=.38)
    luz((.82, .89, 1), -1.8, -2.15, 1.65, 115, 2.0, (-.48, -.08, .34))
    camera([(1, (-1.58, -3.54, .66), (.04, .08, .60), 36, 4.5), (c, (-1.16, -3.32, .58), (-.08, .03, .59), 36, 4.0)],
           [(c + 1, (-1.23, -1.45, .27), (-.50, -.10, .22), 42, 4.0), (d, (-.96, -1.58, .36), (-.52, -.08, .36), 43, 4.0)],
           [(d + 1, (-.30, -3.69, .69), (.06, .10, .61), 38, 4.5), (D, (.26, -3.53, .63), (.09, .08, .61), 37, 4.0)])


def p_04i():  # Ruti ensaia o pouso, recebe duas recusas e recua deixando os ovos expostos.
    lugar('escarpa', 'neve')
    c = int(D * .56)
    ninho(0, -.15, .30, 2)
    for i, (x, y, g) in enumerate(((-1.04, .65, 321), (1.04, .65, 219))):
        _ave_escarpa(x, y, g, 1.10, faz=[('nega', int(D * (.37 + .11 * i)), .82)])
    z = _ave_escarpa(-.43, .52, 267, 1.13, rota=_rota_escarpa((0, -.43, .52, 267, 1.46), (.32, -.05, -.12, 270, .91), (.48, 0, -.15, 270, .74), (.61, 0, -.15, 258, .94), (.78, -.14, .33, 165, 1.30), (1, -.30, 1.48, 100, 1.53)))
    z.inclina = .62
    poe_asa(z, lambda q: .93, lambda q: .28 + .51 * math.sin(q / FPS * 13.2))
    luz((.77, .87, 1), -.9, -2.7, 2.85, 125, 3.0, (0, 0, 1.12))
    camera([(1, (1.33, -4.77, 1.27), (0, .21, 1.27), 31, 5.6), (c, (.65, -4.05, 1.05), (0, .02, .97), 32, 5.0)],
           [(c + 1, (-1.13, -4.13, .87), (0, .10, 1.02), 30, 5.6), (D, (-.66, -4.55, .73), (0, .38, 1.16), 30, 6.3)])


def p_05e():  # Veni cruza o espaço de isolamento, alcança as provisões e canta para a rocha.
    _rocha_escarpa()
    c = int(D * .48)
    concha(-.27, -.62, .155, 24, agua=True)
    concha(.15, -.61, .15, 102, comida=True)
    peixe(.48, -.54, .24, 34)
    z = _ave_escarpa(-1.40, -.49, 28, 1.18, rota=_rota_escarpa((0, -1.40, -.49, 28), (.13, -1.40, -.49, 28), (.49, -.78, -.16, 28), (.66, -.78, -.16, -22), (.81, -.78, -.16, 8), (1, -.78, -.16, 8)), faz=[('canta', int(D * .76), .85)])
    d1 = _ave_escarpa(.78, .11, 238, 1.02, faz=[('nega', int(D * .20), .58)])
    _ave_escarpa(.16, .94, 222, .95, rota=_rota_escarpa((0, .16, .94, 222), (.68, .16, .94, 222), (.94, .16, .94, 202), (1, .16, .94, 202)))
    luz('gemini', -.83, -.81, 2.34, lambda q: 95 + 66 * vai(q, D * .08, D * .40), 2.2, (-.38, .08, .50))
    cena(1, D * .30, z, 'busto', lado=-40, altura=.72, deriva=7, aproxima=.12)   # a curandeira olha de longe
    cena(D * .30 + 1, D * .62, [z, d1], 'inteiro', lado=70, altura=.45, lente=60, deriva=-8, aproxima=.08)   # atravessa o espaço vazio
    cena(D * .62 + 1, D, z, 'olhos', lado=28, altura=.80, deriva=6, aproxima=.14)   # canta


def p_05f():  # O canto traz os dois de volta e o sol atravessa as penas abertas de Veni.
    _rocha_escarpa()
    c = int(D * .60)
    concha(-.27, -.62, .155, 24)
    z = _ave_escarpa(-.78, -.16, 8, 1.18, rota=_rota_escarpa((0, -.78, -.16, 8), (.35, -.78, -.16, 8), (.68, -.78, -.16, -58), (1, -.78, -.16, -72)), faz=[('canta', int(D * .04), .85)])
    _ave_escarpa(.78, .11, 238, 1.02, rota=_rota_escarpa((0, .78, .11, 238), (.17, .78, .11, 238), (.33, .78, .11, 262), (.73, .67, -.65, 262), (1, .67, -.65, 239)))
    _ave_escarpa(.16, .94, 222, .95, rota=_rota_escarpa((0, .16, .94, 222), (.29, .16, .94, 222), (.42, .16, .94, 257), (.81, .03, .37, 257), (1, .03, .37, 277)))
    poe_asa(z, lambda q: .08 + .65 * vai(q, D * .56, D * .82), lambda q: .19 + .12 * math.sin(q / FPS * 3.8), so='R')
    luz((1, .78, .48), -1.65, .63, 2.55, lambda q: 95 + 90 * vai(q, D * .49, D * .81), 1.7, (-.86, -.16, .58))
    luz((.83, .90, 1), .45, -2.65, 2.30, 105, 2.7, (-.25, 0, .50))
    camera([(1, (.87, -3.76, .80), (-.04, .12, .54), 37, 5.0), (c, (.31, -3.58, .64), (-.05, -.05, .54), 36, 4.5)],
           [(c + 1, (-1.55, -3.36, .70), (-.48, -.09, .59), 38, 4.0), (D, (-1.15, -3.19, .62), (-.53, -.12, .59), 38, 3.5)])


def p_06c():  # O último reflexo azul se retira dos peitos e ninguém abandona a posição.
    lugar('escarpa', 'neve')
    for i, (x, y, g) in enumerate(((-.73, .04, 288), (0, -.22, 270), (.73, .04, 252), (-.39, .85, 285), (.39, .85, 255))):
        z = _ave_escarpa(x, y, g, 1.10, faixa=i == 1)
        if i == 1:
            poe_asa(z, lambda q: .28 * (1 - vai(q, D * .29, D * .76)), lambda q: .14)
    luz('gemini', .51, -.69, 2.22, lambda q: 190 * (1 - vai(q, D * .10, D * .70)), 1.8, (0, 0, .54))
    camera([(1, (.92, -3.74, .81), (0, .09, .56), 40, 5.0), (D, (.55, -3.55, .71), (0, .05, .55), 40, 4.5)])


def p_07h():  # Na cinza, os dois sobreviventes das pontas encostam no terceiro e recolhem as asas.
    lugar('escarpa', 'cinza', sobe=(3.5, 2.8, 5))
    z = _ave_escarpa(0, .12, 269, 1.19, faixa=True, faz=[('canta', int(D * .59), .72)])
    for s in (-1, 1):
        g = 349 if s < 0 else 191
        a = _ave_escarpa(s * 1.32, -.04, g, 1.09, rota=_rota_escarpa((0, s * 1.32, -.04, g), (.12, s * 1.32, -.04, g), (.60, s * .65, -.17, g), (.84, s * .65, -.17, 270 - s * 19), (1, s * .65, -.17, 270 - s * 19)))
        poe_asa(a, lambda q: .19 * (1 - vai(q, D * .19, D * .53)), lambda q: .12)
    luz((1, .84, .65), -1.70, -2.40, 2.50, 185, 2.8, (0, 0, .63))
    luz((.72, .82, 1), 1.52, -2.05, 1.68, 115, 2.4, (0, 0, .46))
    camera([(1, (-1.23, -3.92, .65), (0, 0, .55), 35, 5.0), (D, (-.35, -3.38, .58), (0, -.02, .57), 38, 4.0)])


def p_08g():  # Com a pedra numa asa, o escalador trava a outra na saliência e vence a subida até os terraços.
    _parede_escarpa()
    c = int(D * .51)
    z = _ave_escarpa(-.55, -.79, 90, 1.13, rota=_rota_escarpa((0, -.55, -.79, 90), (.32, -.55, .11, 90), (.49, -.55, .11, 90), (.79, -.55, .87, 90), (1, -.55, 1.36, 90)))
    z.fecha = lambda q: .54 + .44 * vai(q, D * .28, D * .41) - .28 * vai(q, D * .53, D * .66)
    poe_asa(z, lambda q: .18 + .49 * vai(q, D * .14, D * .33) - .44 * vai(q, D * .50, D * .70), lambda q: .12 + .22 * vai(q, D * .19, D * .38), so='R')
    segura(z, pedra(0, 0, .16, 15, z=0, afunda=0, achata=.77), 'asa_2.L', (0, .19, 0))
    caranguejo(.72, -.65, 190, .72, clara=True, faz=[('vira', int(D * .55), .72)])
    luz((.84, .91, 1), -1.47, -1.88, 2.83, 145, 2.5, (-.45, .31, .80))
    camera([(1, (-2.06, -3.14, .66), (-.48, -.42, .55), 35, 4.5), (c, (-1.60, -3.03, .55), (-.35, .13, .56), 37, 4.0)],
           [(c + 1, (1.39, -3.38, .83), (.05, .40, .67), 31, 5.6), (D, (.82, -3.14, 1.04), (.13, .82, .68), 32, 5.0)])


def p_08j():  # A pinça oferece o orvalho e permanece estendida enquanto as duas costas se afastam.
    _parede_escarpa()
    z = caranguejo(-.92, -1.24, 22, .95, clara=True, rota=_rota_escarpa((0, -.92, -1.24, 22), (.13, -.92, -1.24, 22), (.39, -1.02, -.99, 22), (.68, -1.02, -.99, 10), (1, -1.02, -.99, 10)))
    segura(z, concha(0, 0, .125, 0, z=0, orvalho=True), 'pinca_E_mao', (0, .065, .025))
    for i, (x, y, v) in enumerate(((-.52, -.19, 1.35), (.40, .06, 1.49))):
        _ave_escarpa(x, y, 90, 1.01, rota=_rota_escarpa((0, x, y, 90), (.06 + .10 * i, x, y, 90), (.86 + .11 * i, x, v, 90), (1, x, v, 90)))
    luz((.88, .94, 1), -.55, -1.94, 2.35, 130, 2.1, (-.73, -.82, .24))
    camera([(1, (-.61, -3.13, .44), (-.28, -.22, .55), 31, 5.6), (D, (-.82, -2.65, .36), (-.40, -.15, .48), 29, 5.0)])


def p_08k():  # O peixe seco atrai três vizinhos e cada um traz ao peito a insígnia dourada de Orin.
    lugar('escarpa', 'tarde')
    c = int(D * .46)
    terracos(-1.27, .83, larg=1.05, n=3, alt_=.29, prof=.62)
    z = _ave_escarpa(-1.20, .04, 325, 1.07, faixa=True, faz=[('canta', int(D * .09), .9)])
    poe_asa(z, lambda q: .13 + .35 * vai(q, D * .10, D * .32) - .31 * vai(q, D * .42, D * .65), lambda q: .24, so='L')
    peixe(-.77, -.48, .28, 34, seco=True)
    peixe(-.49, -.60, .25, 78, seco=True)
    for i, x in enumerate((-.35, .46, 1.27)):
        abrigo(x, 1.05, .37, 270, 'barro', False)
        a = caranguejo(x, .02, 224, .66, clara=True, rota=_rota_escarpa((0, x, .02, 224), (.32 + .12 * i, x, .02, 224), (.56 + .12 * i, x, .02, 270), (1, x, .02, 270)))
        _insignia_escarpa(a)
    luz((1, .82, .51), .41, -1.83, 1.72, lambda q: 85 + 92 * vai(q, D * .40, D * .81), 2.3, (.42, .02, .16))
    camera([(1, (1.07, -3.67, .71), (-.10, .12, .46), 34, 5.0), (c, (.45, -3.35, .60), (-.08, .04, .46), 34, 4.5)], [(c + 1, (-.63, -2.14, .39), (.33, .04, .21), 33, 4.5), (D, (.38, -2.17, .33), (.49, .04, .20), 34, 4.5)])


def p_09d():  # Três conchas diferentes avançam, recebem uma negativa e refazem intactas o caminho de volta.
    lugar('escarpa', 'tarde')
    terracos(1.14, 1.22, larg=1.25, n=3, alt_=.31, prof=.61)
    _ave_escarpa(.99, .57, 231, 1.08, faixa=True, faz=[('nega', int(D * .40), .87)], rota=_rota_escarpa((0, .99, .57, 231), (.63, .99, .57, 231), (.83, .99, .57, 132), (1, .99, .57, 132)))
    for i, (x, y, cor) in enumerate(((-1.29, -.10, (.78, .21, .09)), (-.45, -.53, (.12, .35, .65)), (.39, -.96, (.63, .12, .30)))):
        t = .045 * i
        z = caranguejo(x, y, 270, .68, clara=True, rota=_rota_escarpa((0, x, y, 270), (.32 + t, x + .61, y, 270), (.55 + t, x + .61, y, 270), (.90 + t, x, y, 270), (1, x, y, 270)))
        segura(z, concha(0, 0, .105, 22 + i * 47, z=0, marca=cor), 'pinca_E_mao', (0, .055, .022))
    luz((1, .87, .67), -.84, -2.12, 1.82, 145, 2.5, (0, -.42, .22))
    camera([(1, (-.72, -3.39, .62), (-.08, -.14, .43), 34, 5.6), (int(D * .48), (-.08, -3.22, .57), (.25, -.10, .43), 34, 5.0), (D, (.31, -3.47, .52), (-.09, -.20, .41), 34, 5.0)])
