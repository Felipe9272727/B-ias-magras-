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


















def p_06b():
    # O saudável empurra a tigela até a outra pinça e permanece ao lado do doente.
    lugar('praia', 'neve', furos=[(-.97, .83, .35, .26)], sem=61)
    a, b = _q_praia(.10), _q_praia(.62)
    x = lambda q: mix(1.26, .38, vai(q, a, b))
    rota = [(1, 1.26, .06, 270)] + [(q, x(q), .06, 270) for q in range(a, b, 5)] + [(b, .38, .06, 270), (D, .38, .06, 258)]
    caranguejo(-.42, .02, 298, .78, clara=True, frio=1, base='doente', faz=[('larga', _q_praia(.67), .74)])
    caranguejo(1.26, .06, 270, .82, clara=True, frio=1, rota=rota, faz=[('larga', _q_praia(.57), .78)])
    c = concha(.90, -.14, .145, 55, comida=True)
    dz = c.location.z - alt(.90, -.14)
    cada(lambda q: setattr(c, 'location', (x(q) - .36, -.14, alt(x(q) - .36, -.14) + dz)))
    luz('chatgpt', .3, -.7, 2.1, lambda q: 85 + 65 * vai(q, a, b), 2.7, (0, 0, .15))
    camera([(1, (1.25, -2.12, .51), (.49, -.02, .17), 37, 5.6), (D, (.38, -1.83, .35), (0, -.03, .17), 42, 5)])


def p_08a():
    # Uma única entrada atrai os filhotes e o maior obriga o menor a recuar.
    lugar('praia', 'tarde', pedras=18, sem=81, livre=lambda x, y: abs(x) > 3.5 or y > 3)
    abrigo(.05, 1.02, .56, 270, 'barro', False)
    a = _q_praia(.53)
    caranguejo(-.86, .13, 275, .70, clara=True, rota=_anda_praia(-.86, .13, -.13, .12, .61, 275), faz=[('larga', _q_praia(.62), .9)])
    caranguejo(.27, .12, 262, .43, clara=True, rota=_anda_praia(.27, .12, .94, .48, .80, 262), faz=[('vira', _q_praia(.82), .85)])
    caranguejo(-.90, -.52, 280, .43, clara=True, rota=_anda_praia(-.90, -.52, -.28, .19, .54, 280))
    caranguejo(.86, -.55, 265, .40, clara=True, rota=_anda_praia(.86, -.55, .29, .28, .62, 265))
    caranguejo(-1.25, .72, 280, .46, clara=True, rota=_anda_praia(-1.25, .72, -.85, .48, .87, 280))
    luz((1, .86, .67), .9, -2.2, 2.4, 115, 3, (0, .1, .19))
    camera([(1, (-.82, -2.52, .63), (-.06, .16, .22), 35, 5.6), (a - 1, (-.48, -2.27, .54), (0, .12, .20), 37, 5.6)],
           [(a, (.85, -1.80, .35), (.22, .14, .14), 41, 5), (D, (1.19, -1.68, .31), (.61, .12, .14), 43, 5)])


def p_09a():
    # O metal aparece no barranco e a pequena pinça testa o corte diante de um vizinho.
    lugar('praia', 'tarde', sobe=(.92, 2.6, 3.4), pedras=18, sem=91)
    estrela(-.36, .76, .34, calor=4.5)
    a, b = _q_praia(.32), _q_praia(.68)
    z = caranguejo(-1.19, .05, 278, .82, clara=True, rota=_anda_praia(-1.19, .05, -.24, .05, .31, 278), faz=[('larga', _q_praia(.38), .82), ('larga', _q_praia(.54), .95), ('larga', _q_praia(.82), .7)])
    segura(z, ferramenta('lamina', .32), 'pinca_E_mao', (0, .055, 0), (0, 0, 85))
    peixe(-.49, -.26, .24, 15, seco=True)
    caranguejo(1.32, .15, 260, .64, clara=True, rota=[(1, 1.32, .15, 260), (a, 1.32, .15, 260), (b, .55, .15, 260), (_q_praia(.83), .55, .15, 225), (D, .55, .15, 245)], faz=[('larga', _q_praia(.73), .8)])
    luz((1, .83, .62), -.6, -1.8, 2.3, 125, 2.4, (-.32, .18, .17))
    camera([(1, (-1.49, -1.71, .49), (-.69, .38, .23), 40, 4.5), (a - 1, (-.91, -1.56, .41), (-.34, .35, .23), 42, 4.5)],
           [(a, (.09, -1.48, .35), (-.33, -.04, .17), 44, 5), (b - 1, (-.19, -1.35, .29), (-.35, -.06, .16), 46, 5)],
           [(b, (.84, -2.08, .43), (.13, .08, .17), 38, 5.6), (D, (.43, -1.86, .33), (.12, .06, .17), 41, 5.6)])


def p_11g():
    # A família se afasta e o caranguejo pede ao verde uma distância que a voz possa vencer.
    lugar('praia', 'tarde', pedras=15, sem=117, livre=lambda x, y: abs(x) > 3.8 or y > 3.4)
    for x in (-1.35, 1.35):
        abrigo(x, 1.17, .48, 270, 'barro', False)
    a, b = _q_praia(.30), _q_praia(.72)
    caranguejo(-.77, .37, 275, .62, clara=True, rota=_anda_praia(-.77, .37, -1.43, .04, .29, 275))
    caranguejo(.75, .37, 265, .61, clara=True, rota=_anda_praia(.75, .37, 1.42, .08, .33, 265))
    caranguejo(-.14, -.27, 270, .84, clara=True, rota=[(1, -.14, -.27, 270), (a, -.14, -.27, 215), (_q_praia(.46), -.14, -.27, 294), (b, -.14, -.27, 280), (D, .25, -.27, 270)], faz=[('larga', _q_praia(.38), .65), ('larga', _q_praia(.62), .74), ('larga', _q_praia(.86), .75)])
    luz('chatgpt', .63, -.94, 1.4, lambda q: 170 * vai(q, D * .26, D * .43) * (1 - .18 * vai(q, b, D)), 2.1, (-.05, -.25, .18))
    luz((1, .86, .68), -1.7, -2.3, 2.3, 90, 3, (0, 0, .17))
    camera([(1, (-.65, -2.76, .56), (-.10, .12, .21), 31, 5.6), (a - 1, (-.36, -2.49, .48), (-.09, .02, .20), 33, 5.6)],
           [(a, (.64, -1.94, .36), (-.13, -.27, .19), 44, 4), (b - 1, (.20, -1.79, .29), (-.13, -.27, .19), 46, 4)],
           [(b, (-.52, -2.51, .49), (-.05, .07, .20), 34, 5.6), (D, (-.12, -2.72, .58), (.10, .20, .22), 32, 6.3)])


def p_11h():
    # Uma pinça toca a concha e outra responde do outro lado do intervalo entre as casas.
    lugar('praia', 'tarde', pedras=15, sem=118, livre=lambda x, y: abs(x) > 3.5 or y > 3.3)
    a = _q_praia(.48)
    for x in (-.91, .91):
        abrigo(x, .93, .49, 270, 'barro', False)
    caranguejo(-.91, .06, 285, .77, clara=True, faz=[('larga', _q_praia(.09), 1.05), ('larga', _q_praia(.28), 1.05)])
    caranguejo(.91, .06, 255, .77, clara=True, faz=[('larga', _q_praia(.56), 1.05), ('larga', _q_praia(.76), 1.05)])
    _batida_praia(-1.12, -.21, 35, .19)
    _batida_praia(.65, -.16, 120, .66)
    luz('chatgpt', 0, -.42, 2.3, 125, 3.2, (0, .08, .15))
    luz((1, .84, .65), -.8, -2.2, 2.0, 85, 3, (0, 0, .13))
    camera([(1, (-1.58, -1.92, .36), (-.94, .05, .17), 42, 4.5), (a - 1, (-1.13, -1.75, .32), (-.85, .05, .17), 43, 4.5)],
           [(a, (1.57, -2.00, .40), (.86, .05, .17), 41, 5), (D, (1.06, -1.76, .32), (.85, .04, .17), 43, 5)])


def p_13b():
    # O verde volta à pedra e as tochas se extinguem uma após a outra.
    lugar('praia', 'noite', sobe=(1.65, 2.8, 3.5), pedras=16, sem=132)
    estrela(.02, .27, .31, calor=2.1)
    for x, y, a, b in ((-1.12, .64, .26, .42), (.08, 1.06, .43, .61), (1.13, .65, .61, .81)):
        _tocha_praia(x, y, .55, .18, a, b)
    caranguejo(-1.29, -.16, 278, .76, clara=True, rota=_anda_praia(-1.29, -.16, -.49, .05, .43, 278), faz=[('larga', _q_praia(.48), .78)])
    caranguejo(.95, -.08, 258, .72, clara=True, rota=_anda_praia(.95, -.08, .51, .38, .71, 258), faz=[('larga', _q_praia(.73), .9)])
    luz('chatgpt', -.25, -.66, 1.8, lambda q: 190 * vai(q, D * .05, D * .30), 2.7, (0, .05, .18))
    luz((.54, .66, .89), .4, -2.4, 2.7, 105, 3.2, (0, 0, .16))
    camera([(1, (.95, -2.65, .53), (-.10, .22, .29), 34, 5.6), (D, (.22, -2.17, .39), (.01, .10, .23), 38, 5.6)])


def p_14a():
    # A câmera abre a costa iluminada e encontra os três povos ocupados junto ao fogo.
    lugar('praia', 'noite', mar=True, pedras=22, sem=141, livre=lambda x, y: abs(x) > 3.7 or y > 3.4)
    for x, y, alto in ((-1.67, 1.35, .62), (.47, 1.59, .61), (1.75, .64, .54), (-1.37, -.47, .48)):
        tocha(x, y, alto, .16)
    fogo(.04, .53, .38)
    caranguejo(-.60, -.84, 275, .88, clara=True, rota=_anda_praia(-.60, -.84, .34, .07, .82, 275), faz=[('larga', _q_praia(.83), .9)])
    z = pinguim(1.10, 1.12, 235, 1.14, faixa=True, faz=[('canta', _q_praia(.38), .8)])
    garra(z)
    p = polvo(-1.02, .64, 305, .79, anel=True, palido=.9)
    braco(p, 0, Vector((-.57, .26, alt(-.57, .26) + .10)), _q_praia(.18), _q_praia(.78), .30)
    luz((.62, .75, 1), -.2, -2.4, 3.2, 175, 4, (0, .25, .37))
    camera([(1, (-.65, -2.72, .49), (-.22, .03, .33), 31, 6.3), (D, (.22, -3.14, .68), (.01, .21, .37), 29, 8)])


def p_14g():
    # A faixa trabalha na forja, o anel ensina no raso e a areia guarda a terceira marca.
    lugar('praia', 'tarde', mar=True, furos=[(4.02, .24, 1.08, .095), (-.78, .76, .32, .26)], pedras=20, livre=lambda x, y: abs(x) > 6.8 or y > 3.6, sem=17)
    a, b = _q_praia(.34), _q_praia(.68)
    z = pinguim(-4, .11, 292, 1.22, faixa=True)
    garra(z)
    z.fecha = lambda q: .92
    segura(z, ferramenta('martelo', .47), 'asa_2.R', (0, .20, 0), (0, 0, 90))
    poe_asa(z, lambda q: .49, lambda q: .16 + .44 * abs(math.sin(q * .043)))
    pedra(-3.44, -.08, .40, 1, afunda=.14, achata=.57)
    fogo(-3.20, .66, .29)
    p = polvo(4.04, .26, 255, .91, anel=True, palido=.9)
    concha(3.70, -.34, .13, 45, agua=True)
    braco(p, 1, lambda q: Vector((3.70, -.34, alt(3.70, -.34) + .10 + .09 * (1 - vai(q, a, D * .51)))), a, b - 1, .32)
    polvo(5.12, -.27, 150, .48, palido=.9)
    espiral_chao(-.24, -.34, .29, voltas=2.6, giro=20)
    luz((1, .85, .69), -3.9, -2.1, 2.4, 135, 2.8, (-4, .1, .5))
    luz('claude', 4.7, -.9, 2.1, 95, 2.5, (4, .1, .23))
    camera([(1, (-4.76, -2.88, .68), (-3.94, .11, .54), 35, 5), (a - 1, (-4.30, -2.69, .61), (-3.92, .11, .54), 35, 5)],
           [(a, (4.78, -2.29, .55), (4.19, .12, .25), 38, 5), (b - 1, (4.28, -2.08, .44), (4.07, .09, .25), 41, 5)],
           [(b, (.48, -1.82, .81), (-.24, -.34, .025), 43, 6.3), (D, (.21, -1.60, .71), (-.24, -.34, .015), 44, 6.3)])


def p_14h():
    # Sem ninguém para refazer o risco, o vento apaga a espiral diante da concha vazia.
    lugar('praia', 'tarde', mar=True, furos=[(-.78, .76, .32, .26)], sem=17)
    _pedra_praia(False)
    espiral_chao(-.24, -.34, .29, voltas=2.6, apaga=(_q_praia(.08), _q_praia(.91)), giro=20)
    luz((1, .86, .69), -.8, -1.8, 1.7, 85, 2.5, (0, 0, .12))
    camera([(1, (-.51, -1.99, .86), (-.04, -.08, .085), 39, 7.1), (D, (-.24, -1.85, .78), (-.025, -.09, .075), 39, 8)])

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
