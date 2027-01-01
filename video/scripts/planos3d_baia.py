def _tempos_baia(*ts):
    return tuple(max(1, min(D, round(D * t))) for t in ts)

def _ponto_baia(x, y, h=.025):
    return Vector((x, y, alt(x, y) + h))

def _livre_baia(x, y):
    return abs(x) > 4.8 or y > 3.8 or y < -4.8

def _manto_baia(antes, pulso):
    novos = set(bpy.data.objects) - antes
    partes = [(o, tuple(o.scale)) for o in novos if o.parent not in novos and o.type in ('MESH', 'EMPTY', 'ARMATURE')]
    def _respira_baia(q):
        k = pulso(q)
        for o, (x, y, z) in partes:
            o.scale = (x * (1 + .45 * k), y * (1 + .45 * k), z * (1 + k))
    cada(_respira_baia)

def _entrega_baia(p, k, x, y, X, Y, a, b, agua=False, comida=False):
    o = concha(x, y, .135, 35, agua=agua, comida=comida, marca=(.72, .31, .08))
    z = o.location.z
    def _carga_baia(q):
        u = vai(q, a, b)
        return Vector((mix(x, X, u), mix(y, Y, u), z + mix(0, alt(X, Y) - alt(x, y), u) + .105 * math.sin(math.pi * u)))
    braco(p, k, lambda q: _carga_baia(q) + Vector((-.065 if k < 4 else .065, .055, .055)), max(1, a - int(D * .09)), min(D, b + int(D * .08)), sobra=.25)
    cada(lambda q: setattr(o, 'location', _carga_baia(q)))

def p_01c2():  # A última língua de água acaba nas rachaduras quando o âmbar abandona a margem.
    a, b, c = _tempos_baia(.16, .48, .86)
    fendas = [(-.23, -.36, -.48, -.51), (-.48, -.51, -.72, -.47), (-.48, -.51, -.57, -.76), (.12, -.48, .32, -.65), (.32, -.65, .59, -.59), (.32, -.65, .26, -.86), (.27, -.28, .54, -.32), (.54, -.32, .71, -.19)]
    lugar('baia', 'tarde', furos=[(-.035, -.27, .32, .075)], valas=[(*v, .018, .036) for v in fendas], livre=_livre_baia)
    p = polvo(.035, .48, 263, .86, perna=False)
    braco(p, 7, _ponto_baia(-.23, -.22), 1, b, sobra=.22)
    braco(p, 0, lambda q: _ponto_baia(.19, mix(-.24, .07, vai(q, a, c))), 1, c, sobra=.25)
    luz('claude', -.85, -.85, 1.45, lambda q: 185 * (1 - vai(q, a, c)), 1.7, (0, -.12, .08))
    luz((.86, .84, .76), 1.8, -1.5, 1.1, 72, 2.6, (0, 0, .1))
    camera([(1, (-.72, -2.23, .64), (0, .18, .235), 40, 5.6), (D, (-.28, -1.94, .83), (-.035, -.08, .145), 41, 6.3)])

def p_03c():  # O manto enche duas vezes, mas os braços que tentam erguer o corpo acabam espalmados.
    a, b, c, d = _tempos_baia(.13, .39, .62, .88)
    lugar('praia', mar=True, furos=[(-1.25, .85, .62, .22)], livre=_livre_baia)
    antes = set(bpy.data.objects)
    p = polvo(.04, .07, 280, .96, perna=False, tom=(1, .94, .91))
    _manto_baia(antes, lambda q: (.065 + .018 * math.sin(q / FPS * 4.1)) * (vai(q, 1, a) - vai(q, a, b) + vai(q, b, c) - vai(q, c, d)))
    for k, s in ((0, 1), (7, -1)):
        braco(p, k, lambda q, s=s: _ponto_baia(.04 + s * mix(.31, .59, vai(q, c, d)), mix(-.36, -.52, vai(q, b, d)), .024 + .115 * (vai(q, a, b) - vai(q, c, d))), a, D, sobra=.32)
    luz((1, .91, .76), 1.55, .36, 1.65, 125, 1.6, (0, 0, .32))
    luz((.77, .88, 1), -.7, -1.9, 1.15, 82, 2.5, (0, 0, .25))
    camera([(1, (1.13, -2.33, .46), (.06, .04, .28), 42, 4.5), (D, (.54, -2.15, .34), (.04, -.055, .24), 43, 5.6)])

def p_05a():  # Um braço toca a água comum e, do outro lado do canal, outro perde a força.
    a, b, c, d, e = _tempos_baia(.12, .34, .48, .68, .89)
    lugar('baia', 'turvo', furos=[(-1.12, -.12, .48, .21), (.12, .18, .44, .2), (1.32, .49, .5, .22)], valas=[(-1.12, -.12, .12, .18, .135, .13), (.12, .18, 1.32, .49, .135, .13)], livre=_livre_baia)
    p = polvo(-1.12, .68, 274, .83, anel=True)
    r = polvo(.12, 1.02, 265, .74, palido=.32)
    s = polvo(1.37, 1.34, 257, .81, palido=.65)
    braco(p, 0, _ponto_baia(-.88, .09), a, b, sobra=.28)
    braco(r, 7, _ponto_baia(-.08, .43), b, d, sobra=.24)
    braco(s, 7, lambda q: _ponto_baia(mix(1.17, .94, vai(q, d, e)), .81, .025 + .11 * (1 - vai(q, d, e))), c, D, sobra=.3)
    luz('claude', 1.3, -.55, 2.15, lambda q: 145 * vai(q, d, e), 2.2, (1.25, .78, .18))
    camera([(1, (-1.82, -2.05, 1.06), (-.86, .28, .16), 36, 6.3), (c, (-.55, -1.92, .91), (.08, .44, .17), 36, 6.3)], [(c + 1, (2.24, -1.42, .59), (1.03, .94, .22), 40, 5), (D, (1.73, -1.17, .48), (1.24, 1.03, .225), 43, 5)])

def p_05c():  # Sapru recua da água compartilhada, escuta a luz e leva uma tigela separada ao doente.
    a, b, c, d, e, f = _tempos_baia(.09, .28, .42, .57, .69, .91)
    lugar('baia', 'turvo', furos=[(-1.21, -.32, .48, .22), (1.31, -.32, .4, .19)], livre=_livre_baia)
    p = polvo(-.02, .15, 272, .91)
    polvo(-1.52, .83, 295, .74, palido=.46)
    s = polvo(1.48, .79, 242, .78, palido=.68)
    braco(p, 7, lambda q: _ponto_baia(mix(-.77, -.48, vai(q, b, c)), -.27, .045 + .25 * (vai(q, a, b) - vai(q, c, d))), a, d, sobra=.31)
    braco(s, 7, _ponto_baia(1.16, .16), b, e, sobra=.3)
    luz('claude', -.48, -.93, 1.75, lambda q: 53 + 125 * vai(q, b, d), 1.9, (0, .02, .31))
    _entrega_baia(p, 0, .15, -.59, .77, -.27, e, f, agua=True)
    braco(s, 6, _ponto_baia(.89, -.14, .08), f, D, sobra=.24)
    camera([(1, (-1.13, -2.78, .7), (-.32, .25, .24), 34, 5.6), (c, (-.68, -2.51, .59), (-.22, .16, .26), 38, 5)], [(c + 1, (.8, -2.18, .4), (-.02, .12, .3), 45, 4.5), (e, (.46, -2.08, .46), (.035, .01, .255), 44, 4.5)], [(e + 1, (-.12, -2.34, .78), (.44, -.04, .17), 39, 5.6), (D, (.56, -2.15, .61), (.85, .02, .17), 40, 5.6)])

def p_05g():  # O polvo deposita o remédio junto ao peixe e só depois da retirada o pinguim se aproxima.
    a, b, c, d, e = _tempos_baia(.07, .24, .34, .57, .91)
    lugar('praia', mar=True, livre=_livre_baia)
    peixe(.24, -.48, .285, 22)
    p = polvo(-.58, .22, 288, .83, rota=[(1, -.58, .22, 288), (c, -.58, .22, 288), (d, -1.27, .38, 168), (D, -2.68, .64, 168)])
    _entrega_baia(p, 0, -.64, -.43, -.17, -.47, a, b, comida=True)
    z = pinguim(2.55, .69, 196, 1.18, rota=[(1, 2.55, .69, 196), (d, 2.55, .69, 196), (e, .64, .12, 196), (D, .64, .12, 236)])
    garra(z)
    poe_asa(z, lambda q: .12 + .25 * vai(q, e, D), lambda q: -.15)
    luz((1, .91, .78), -.75, -2.2, 2.35, 95, 3, (0, .1, .38))
    camera([(1, (.65, -2.54, .62), (-.4, .02, .25), 39, 5.6), (d, (.21, -3.02, .67), (0, -.03, .39), 32, 6.3), (D, (-.38, -3.32, .72), (.38, .02, .54), 34, 5.6)])

def p_07d():  # A luz parte, o polvo pesado chega às últimas portas e as pinças fecham a passagem.
    a, b, c, d, e, f = _tempos_baia(.13, .32, .47, .61, .76, .91)
    lugar('praia', 'cinza', livre=_livre_baia)
    for y in (-.63, .73, 2.09): abrigo(1.84, y, .57, 183, 'barro', False)
    for i, y in enumerate((-.59, .66, 1.91)):
        caranguejo(1.02, y, 183, .74, clara=True, rota=[(1, 1.02, y, 183), (c, 1.02, y, 183), (e, 1.02, y - .23, 183), (D, 1.02, y - .23, 183)], faz=[('larga', d + i * int(D * .045), .65)])
    p = polvo(-1.77, .03, 0, 1.09, passo=88, alto=.13, rota=[(1, -1.77, .03, 0), (a, -1.77, .03, 0), (d, -.19, .03, 0), (e, -.19, .03, -22), (D, -.24, .03, -68)])
    braco(p, 0, lambda q: _ponto_baia(mix(.53, .17, vai(q, e, f)), -.23, .035 + .13 * (1 - vai(q, e, f))), d, f, sobra=.28)
    luz('claude', -1.58, -.84, 1.73, lambda q: 157 * (1 - vai(q, 1, b)), 1.9, (-1.48, 0, .3))
    luz((1, .87, .71), -.2, -2.1, 2.25, 155, 3.2, (0, .2, .3))
    camera([(1, (-2.42, -2.54, .51), (-1.71, .02, .32), 42, 5), (b, (-1.54, -2.46, .54), (-1.1, .03, .31), 41, 5)], [(b + 1, (-2.68, -2.11, .82), (.2, .32, .28), 33, 6.3), (e, (-2.02, -2.25, .68), (.48, .23, .26), 35, 6.3)], [(e + 1, (.54, -2.67, .46), (-.05, .04, .32), 43, 5), (D, (.18, -2.44, .39), (-.19, .01, .3), 44, 5)])

def p_08d():  # A última fileira atravessa a areia seca e deixa o quadro vazio.
    a, b, c = _tempos_baia(.24, .53, .87)
    lugar('praia', 'cinza', livre=lambda x, y: abs(x) > 6.8 or y > 4.1 or y < -4.7, pedras=22)
    for i in range(3):
        x, y = 1.06 - i * 1.43, .43 - i * .24
        polvo(x, y, 9, .76, palido=.9, passo=62 + i * 4, alto=.155, rota=[(1, x, y, 9), (b, x + 2.08, y + .33, 9), (D, x + 4.12, y + .64, 9)])
    luz((1, .88, .7), -.8, -1.9, 2.6, 140, 3.5, (.6, .15, .25))
    camera([(1, (1.32, -2.48, .42), (-.23, .2, .24), 37, 5.6), (b, (2.27, -2.27, .37), (1.01, .47, .22), 39, 5.6)], [(b + 1, (-.62, -2.13, .4), (.42, .35, .22), 41, 5.6), (D, (-.27, -2.02, .35), (.47, .49, .17), 43, 6.3)])

def p_08e():  # O sol acende a pele clara quando o morador da última toca vem defender a entrada.
    a, b, c, d = _tempos_baia(.18, .43, .68, .9)
    lugar('praia', 'tarde', livre=_livre_baia)
    abrigo(-1.19, 1.15, .64, 299, 'barro', False)
    abrigo(-2.55, 1.48, .59, 306, 'barro', False)
    caranguejo(-1.52, .24, 272, .75, clara=True, rota=[(1, -1.52, .24, 272), (a, -1.52, .24, 272), (c, -.77, .24, 272), (D, -.77, .24, 302)], faz=[('larga', c, .7)])
    caranguejo(-2.22, .54, 286, .66, clara=True, faz=[('vira', b, .7)])
    p = polvo(.79, -.04, 213, .93, palido=.9, rota=[(1, .79, -.04, 213), (b, .53, -.09, 194), (c, .53, -.09, 194), (D, .53, -.09, 246)])
    braco(p, 7, _ponto_baia(-.12, -.35), b, d, sobra=.27)
    luz((1, .88, .66), 1.65, -.66, 2.15, lambda q: 90 + 68 * vai(q, a, b), 2.2, (.5, 0, .3))
    camera([(1, (1.82, -2.31, .41), (.73, -.05, .27), 43, 4.5), (b, (.96, -2.42, .53), (.32, .02, .26), 39, 5.6), (D, (.14, -2.63, .63), (-.15, .22, .25), 35, 6.3)])

def p_08i():  # O professor desenha duas poças enquanto os visitantes repartem o peixe e retomam o caminho.
    a, b, c, d, e, f = _tempos_baia(.07, .27, .44, .59, .72, .94)
    lugar('praia', 'cinza', livre=lambda x, y: abs(x) > 5.8 or y > 4.2 or y < -4.8)
    p = polvo(-.91, .19, 307, .87, palido=.9)
    for x, y, k, u, v in ((-.86, -.49, 7, a, b), (-.31, -.28, 0, b, c)):
        espiral_chao(x, y, .19, voltas=1.12, desenha=(u, v))
        braco(p, k, lambda q, x=x, y=y, u=u, v=v: _ponto_baia(x + .17 * math.cos(7.04 * vai(q, u, v)), y + .17 * math.sin(7.04 * vai(q, u, v))), u, v, sobra=.23)
    horta(-1.46, .96, fil=2, col=3, passo=.18, alto=.105)
    for i, (x, y) in enumerate(((.43, .47), (1.43, .62))):
        peixe(x - .08, y - .36, .235, 26 + 113 * i)
        z = pinguim(x, y, 231, 1.16, rota=[(1, x, y, 231), (d, x, y, 231), (e, x, y, 374), (D, x + 2.15, y + .53, 374)], faz=[('canta', c + i * int(D * .05), 1.25)])
        garra(z); poe_asa(z, lambda q: .12 + .34 * (vai(q, c, d) - vai(q, d, e)), lambda q: .06)
    luz((1, .91, .79), -.3, -2.4, 2.4, 160, 3.5, (0, .3, .45))
    camera([(1, (-1.84, -2.17, .78), (-.82, -.04, .21), 40, 5.6), (c, (-1.23, -2.04, .69), (-.64, -.12, .175), 41, 5.6)], [(c + 1, (1.54, -3.03, .78), (.45, .38, .54), 32, 6.3), (f, (.55, -3.13, .71), (.53, .47, .49), 33, 6.3), (D, (.37, -3.14, .68), (.42, .45, .46), 33, 6.3)])

def p_09g():  # A lâmina sai do braseiro, abre o sulco e encontra uma segunda forja sob a luz azul.
    a, b, c, d, e, f = _tempos_baia(.12, .29, .45, .62, .76, .94)
    lugar('baia', furos=[(.84, 1.4, .58, .23), (2.18, -.69, .56, .22)], valas=[(-1.21, -.86, -.62, -.86, .062, .058), (-1.21, -1.04, -.62, -1.04, .062, .058)], livre=_livre_baia)
    abrigo(-1.22, 1.66, .72, 275, 'pedra', False); fogo(-1.33, .32, .32)
    abrigo(2.43, 1.83, .69, 252, 'pedra', False); fogo(2.17, .78, .31)
    z = pinguim(-.68, .43, 254, 1.2, rota=[(1, -.68, .43, 254), (b, -.68, .43, 254), (c, -.7, -.32, 269), (D, -.7, -.32, 284)])
    garra(z); z.fecha = lambda q: .94; segura(z, ferramenta('enxada', .5), 'asa_2.R', (0, .21, 0), (0, 0, 90))
    poe_asa(z, lambda q: .56, lambda q: -.28 + .62 * (vai(q, a, b) - vai(q, b, c)) + .52 * abs(math.sin((q - c) * .04)) * (vai(q, b, c) - vai(q, d, e)))
    p = polvo(.61, .08, 202, .8, palido=.9, anel=True, rota=[(1, .61, .08, 202), (d, .61, .08, 202), (e, .61, .08, 40), (D, 1.21, .48, 34)])
    r = polvo(1.34, 1.86, 285, .69, palido=.9); braco(r, 0, _ponto_baia(1.76, 1.29, .12), e, D, sobra=.27)
    luz('claude', .55, -.66, 2, lambda q: 115 * (1 - vai(q, d, f))); luz('gemini', 1.7, -.55, 2.25, lambda q: 170 * vai(q, e, f), 2.4, (1.5, .68, .32))
    camera([(1, (-2.22, -2.94, .81), (-.8, .29, .55), 35, 5.6), (c, (-1.76, -3.48, .73), (-.82, -.19, .53), 34, 5.6), (d, (-1.53, -3.54, .71), (-.77, -.31, .51), 34, 5.6)], [(d + 1, (2.54, -2.18, .53), (.86, .38, .24), 38, 5.6), (D, (2.07, -1.92, .63), (1.58, .79, .28), 40, 6.3)])

def p_10c():  # O professor termina o desenho e recebe como resposta apenas outra mastigada.
    a, b, c, d = _tempos_baia(.1, .43, .56, .88)
    lugar('praia', mar=True, livre=_livre_baia)
    p = polvo(-.67, -.08, 315, .84, palido=.9)
    espiral_chao(-.24, -.58, .19, voltas=1.25, desenha=(a, b))
    braco(p, 0, lambda q: _ponto_baia(-.24 + .17 * math.cos(7.85 * vai(q, a, b)), -.58 + .17 * math.sin(7.85 * vai(q, a, b)), .025 + .17 * vai(q, b, c)), a, d, sobra=.25)
    z = pinguim(.63, .18, 239, 1.19, faz=[('canta', b, 1.65, 2)])
    garra(z); z.fecha = lambda q: .8
    segura(z, peixe(0, 0, .21, 0), 'asa_2.R', (0, .17, 0), (0, 0, 72))
    poe_asa(z, lambda q: .39, lambda q: .12 + .43 * (vai(q, a, b) - vai(q, c, d)))
    camera([(1, (-1.03, -3.08, .74), (-.17, .02, .47), 34, 5.6), (D, (-.46, -3.02, .64), (.14, .06, .51), 35, 5.6)])

def p_12b():  # Duas fileiras de ventosas percorrem as faces expostas do fragmento.
    a, b, c, d = _tempos_baia(.12, .38, .63, .89)
    lugar('baia', 'noite', livre=_livre_baia)
    estrela(-.155, -.37, .245, calor=2.8); estrela(.16, -.34, .235, calor=2.1)
    p = polvo(.015, .35, 270, .88, palido=.9, anel=True)
    braco(p, 7, lambda q: _ponto_baia(mix(-.23, -.066, vai(q, a, b)), -.36, .135 + .044 * math.sin(math.pi * vai(q, b, c))), a, d, sobra=.19)
    braco(p, 0, lambda q: _ponto_baia(mix(.232, .068, vai(q, b, c)), -.325, .13 + .09 * vai(q, c, d)), b, D, sobra=.2)
    luz('claude', -.9, -.77, 1.47, lambda q: 97 + 47 * vai(q, b, d), 1.65, (0, -.25, .12))
    luz((.57, .74, 1), 1.16, -.61, 1.65, 91, 1.8, (0, .16, .27))
    camera([(1, (.83, -2.12, .62), (0, .04, .245), 43, 6.3), (D, (.29, -1.93, .53), (.01, -.065, .215), 45, 7.1)])

def p_12f():  # O anfitrião abre caminho junto à poça e os dois visitantes se acomodam para a demonstração.
    a, b, c, d, e, f = _tempos_baia(.11, .29, .44, .58, .73, .92)
    lugar('baia', furos=[(-1.28, -.48, .49, .21), (.12, -.55, .4, .18), (1.66, 1.82, .59, .24)], valas=[(-1.28, -.48, .12, -.55, .105, .12)], livre=_livre_baia)
    abrigo(-1.95, 1.76, .67, 300, 'barro', False); horta(-1.46, .92, fil=2, col=3, passo=.2, alto=.13)
    p = polvo(-.43, .22, 312, .85, palido=.9, anel=True, rota=[(1, -.43, .22, 312), (a, -.43, .22, 312), (b, -.91, .27, 326), (D, -.91, .27, 326)])
    braco(p, 0, lambda q: _ponto_baia(-.28, mix(.24, -.19, vai(q, b, c)), .08 + .24 * (vai(q, a, b) - vai(q, b, c))), a, d, sobra=.28)
    for i, (x, y) in enumerate(((.43, .35), (1.39, .53))):
        z = pinguim(x + 1.75, y + .38, 192, 1.16, rota=[(1, x + 1.75, y + .38, 192), (b, x + 1.75, y + .38, 192), (d + i * int(D * .07), x, y, 192), (e + i * int(D * .04), x, y, 230), (D, x, y, 230)])
        garra(z); poe_asa(z, lambda q, i=i: .1 + (.32 if not i else .17) * (vai(q, e, f) - vai(q, f, D)), lambda q: .06)
    braco(p, 7, _ponto_baia(-1.18, -.13, .06), e, D, sobra=.23)
    luz('claude', -.53, -1.15, 2.2, lambda q: 114 + 43 * vai(q, c, e), 2.7, (-.42, .06, .28))
    camera([(1, (-1.73, -2.16, .54), (-.56, .16, .24), 40, 5.6), (b, (-1.34, -2.14, .47), (-.76, .18, .245), 42, 5.6)], [(b + 1, (1.84, -3.24, .82), (.67, .45, .55), 32, 6.3), (e, (.95, -3.12, .73), (.29, .31, .51), 33, 6.3), (D, (.52, -3.03, .66), (.11, .22, .49), 33, 6.3)])

def p_12h():  # Rimva responde com a asa, vira o bico e deixa o professor à margem.
    a, b, c = _tempos_baia(.19, .4, .58)
    lugar('baia', furos=[(-.77, -.59, .43, .19)], livre=_livre_baia)
    p = polvo(-.97, .16, 325, .77, palido=.9, anel=True)
    braco(p, 0, _ponto_baia(-.39, -.055, .19), 1, c, sobra=.27)
    z = pinguim(.34, .09, 226, 1.2, rota=[(1, .34, .09, 226), (b, .34, .09, 226), (c, .34, .09, 372), (D, 1.27, .29, 372)])
    garra(z); poe_asa(z, lambda q: .11 + .42 * (vai(q, 1, a) - vai(q, a, b)), lambda q: .16)
    luz((1, .92, .8), .35, -2, 2.4, 96, 2.8, (0, .1, .5))
    camera([(1, (-.86, -3.07, .69), (.06, .1, .54), 35, 5.6), (D, (-.37, -3.03, .64), (.45, .17, .53), 35, 5.6)])

def p_13e():  # As crias cercam o professor e a outra margem revela dois velhos procurando comida nas tigelas vazias.
    a, b, c, d, e, f = _tempos_baia(.09, .27, .43, .56, .71, .9)
    lugar('baia', furos=[(-.13, -.41, .41, .17), (6.53, -.5, .48, .2)], livre=lambda x, y: x < -4.6 or x > 11 or y > 4.2 or y < -4.8)
    p = polvo(-.96, .02, 313, .84, palido=.9, anel=True)
    braco(p, 0, lambda q: _ponto_baia(-.48, -.31 + .13 * math.sin(q * .044), .035 + .085 * abs(math.sin(q * .044))), a, d, sobra=.25)
    for i, (x, y) in enumerate(((.36, -.06), (.92, .05), (.16, .56), (.72, .69), (1.28, .73))):
        t = a + i * int(D * .035); z = pinguim(x + .65, y + .29, 204, .53 + .025 * (i % 3), rota=[(1, x + .65, y + .29, 204), (t, x + .65, y + .29, 204), (t + int(D * .16), x, y, 204), (c, x, y, 220), (D, x, y, 220)])
        garra(z); poe_asa(z, lambda q, i=i: .14 + .34 * abs(math.sin(q * .043 + i)) * (vai(q, b, c) - vai(q, c, d)), lambda q: -.08)
    for i, x in enumerate((5.69, 7.37)):
        abrigo(x, 1.42, .67, 270, 'barro', False); concha(x + .08, -.46, .15, 35 + i * 95)
        r = polvo(x, .23, 275 - i * 12, .77, palido=.9, passo=105); braco(r, 0, lambda q, x=x, i=i: _ponto_baia(x + .08, mix(-.41, -.14, vai(q, f, D)), .066 + .055 * math.sin(math.pi * vai(q, e, f))), d + i * int(D * .09), D, sobra=.24)
    luz('claude', -.64, -.9, 2.25, 145, 2.4, (0, 0, .22)); luz((.75, .83, .94), 6.5, -1.25, 2.2, 88, 3, (6.5, .15, .23))
    camera([(1, (1.63, -2.66, .73), (.28, .29, .25), 36, 6.3), (b, (.92, -2.43, .59), (.05, .17, .24), 37, 6.3)], [(b + 1, (-1.87, -2.19, .68), (-.43, -.02, .2), 39, 6.3), (d, (-1.38, -2.11, .58), (-.38, -.09, .19), 40, 6.3)], [(d + 1, (5.58, -2.93, .64), (6.52, .29, .25), 35, 6.3), (D, (6.28, -2.56, .46), (6.51, .07, .215), 36, 6.3)])

def p_13f():  # O convite recebe dois risos e a concha vazia segue com os adultos na direção do ninho.
    a, b, c, d, e, f, g = _tempos_baia(.07, .22, .35, .48, .59, .73, .91)
    lugar('praia', mar=True, furos=[(-.27, -.47, .43, .19)], livre=lambda x, y: abs(x) > 6 or y > 4.5 or y < -4.8)
    p = polvo(-1.07, .075, 318, .83, palido=.9, anel=True)
    braco(p, 0, lambda q: _ponto_baia(-.61 + .075 * math.sin(q * .055), -.33, .035 + .07 * abs(math.sin(q * .055))), a, b, sobra=.23)
    braco(p, 7, lambda q: _ponto_baia(-.52, .16, .06 + .29 * (vai(q, b, c) - vai(q, d, e))), b, e, sobra=.28)
    ninho(3.77, 1.71, .3, ovos=2)
    for i, (x, y) in enumerate(((.31, .36), (1.36, .53))):
        z = pinguim(x, y, 216, 1.19, rota=[(1, x, y, 216), (e, x, y, 216), (f, x, y, 379), (D, x + 2.18, y + .75, 379)], faz=[('canta', c + i * int(D * .045), 1.55, 2)])
        garra(z); z.fecha = lambda q: .82; poe_asa(z, lambda q: .15 + .23 * (vai(q, c, d) - vai(q, d, e)), lambda q: .04)
        if i == 0: segura(z, concha(.03, .045, .135, 55), 'asa_2.R', (0, .19, 0), (0, 0, 72), a=e)
    luz('claude', -1.3, -.84, 2.22, 128, 2.5, (-.8, 0, .27)); luz((1, .92, .8), 2.8, -1.7, 2.7, 103, 3, (1.9, .68, .52))
    camera([(1, (-2.04, -2.29, .73), (-.85, -.08, .215), 40, 5.6), (b, (-1.48, -2.19, .56), (-.77, -.055, .235), 41, 5.6)], [(b + 1, (1.66, -3.08, .74), (.29, .31, .55), 33, 6.3), (e - 1, (.96, -3.01, .67), (.2, .25, .53), 34, 6.3)], [(e, (-.49, -3.21, .72), (.73, .46, .54), 34, 5.6), (f, (.05, -3.15, .68), (.96, .53, .53), 35, 5.6), (D, (2.05, -2.47, .65), (2.93, 1.14, .52), 36, 5.6)])

def p_14d():  # O aluno repete o gesto do professor sem abandonar a margem que dá acesso ao seu ninho.
    a, b, c, d, e = _tempos_baia(.1, .32, .5, .7, .9)
    lugar('baia', 'tarde', furos=[(-.03, -.43, .42, .18)], valas=[(-.03, -.43, .04, -1.46, .085, .07)], livre=_livre_baia)
    ninho(1.39, 1.31, .29, ovos=2); horta(-1.43, .95, fil=2, col=3, passo=.19, alto=.14)
    p = polvo(-.78, .06, 313, .91, palido=.9, anel=True)
    braco(p, 0, lambda q: _ponto_baia(-.34, mix(-.18, -.53, vai(q, a, b)), .025 + .15 * (vai(q, 1, a) - vai(q, a, b))), 1, d, sobra=.23)
    z = pinguim(.83, .31, 228, 1.18, rota=[(1, .83, .31, 228), (b, .83, .31, 228), (c, .67, .14, 226), (e, .67, .14, 226), (D, .67, .14, 253)])
    garra(z); z.fecha = lambda q: .15 + .65 * (vai(q, c, d) - vai(q, d, e))
    poe_asa(z, lambda q: .14 + .42 * (vai(q, b, c) - vai(q, d, e)), lambda q: .21 - .53 * (vai(q, c, d) - vai(q, d, e)))
    luz('claude', -1.45, -.94, 1.97, 133, 2.4, (-.65, .03, .28)); luz((.84, .91, 1), 1.45, -1.75, 2.18, 112, 2.7, (.65, .14, .53))
    camera([(1, (1.61, -3.19, .79), (.09, .12, .48), 34, 6.3), (D, (.69, -2.99, .66), (.015, .025, .46), 34, 6.3)])
