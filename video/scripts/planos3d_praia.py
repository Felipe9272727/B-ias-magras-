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


def p_00c():
    # A comida ocupa a pedra enquanto a pinça doente se recolhe atrás dela.
    lugar('praia', 'tarde', furos=[(-.78, .76, .32, .26)], sem=17)
    _pedra_praia(True)
    caranguejo(-.40, .20, 300, .80, clara=True, base='doente', faz=[('larga', _q_praia(.20), .72), ('doente', _q_praia(.60), .85)])
    luz((1, .86, .69), -.8, -1.8, 1.7, 95, 2.5, (0, 0, .16))
    camera([(1, (.84, -1.54, .48), (.18, .01, .19), 47, 4), (D, (.48, -1.64, .43), (-.025, .10, .17), 43, 5.6)])


def p_02i():
    # Três heranças no mesmo litoral, terminando na espiral que perde o ouro.
    lugar('praia', mar=True, pedras=18, livre=lambda x, y: abs(x) > 6.5 or y > 3.4, sem=21)
    a, b = _q_praia(.33), _q_praia(.65)
    pinguim(-4, .08, 292, 1.18, faixa=True, penas_=False, faz=[('canta', _q_praia(.055), 1.1)])
    p = polvo(0, .10, 260, .93, anel=True, perna=False)
    braco(p, 1, Vector((-.39, -.35, alt(-.39, -.35) + .13)), a, b - 1, .35)
    _taru_praia(4, .04, 255, .89, _q_praia(.85), _q_praia(.98), faz=[('larga', _q_praia(.68), .85)])
    luz((1, .89, .73), 0, -2.2, 3.5, 165, 5, (0, 0, .25))
    camera([(1, (-3.48, -2.80, .63), (-4, .08, .52), 34, 4), (a - 1, (-3.78, -2.63, .61), (-4, .08, .53), 35, 4)],
           [(a, (-.63, -2.12, .46), (0, .03, .26), 40, 4), (b - 1, (-.32, -1.95, .41), (0, .02, .26), 42, 4)],
           [(b, (4.42, -1.68, .32), (3.98, .03, .19), 46, 4), (D, (4.12, -1.57, .29), (3.94, .02, .19), 49, 4)])


def p_03d():
    # A carapaça gira até devolver o reflexo do sol e segue para a areia seca.
    lugar('praia', mar=True, pedras=20, sem=31)
    caranguejo(-.35, .05, 210, .88, clara=True, rota=[(1, -.35, .05, 210), (_q_praia(.37), -.35, .05, 260), (_q_praia(.63), -.35, .05, 282), (D, .50, .05, 278)])
    luz((1, .88, .63), 1.5, -.85, 2.8, lambda q: 90 + 85 * vai(q, 1, D * .48), 1.6, (0, .05, .18))
    camera([(1, (-1.25, -1.65, .48), (-.32, .05, .19), 43, 4.5), (_q_praia(.52), (-.60, -1.63, .37), (-.28, .05, .19), 45, 4.5), (D, (.05, -1.83, .32), (.42, .05, .18), 43, 4.5)])


def p_03g():
    # A última água baixa na concha antes de a fila atravessar o limite da praia.
    lugar('praia', 'tarde', pedras=16, sem=32, sobe=(2.2, .65, 4))
    antes = set(bpy.data.objects)
    c = concha(.02, -.42, .18, 25, agua=True)
    _some_praia(antes, _q_praia(.08), _q_praia(.40), 'agua', c)
    caranguejo(.25, -.04, 265, .76, clara=True, rota=_anda_praia(.25, -.04, 1.38, .40, .89, 265), faz=[('larga', _q_praia(.07), .85)])
    for i, (x, y, esc) in enumerate(((-.54, .09, .71), (-1.27, .26, .65))):
        caranguejo(x, y, 276, esc, clara=True, rota=_anda_praia(x, y, x + 1.12, .47 + .065 * i, .91 + .07 * i, 276))
    luz((1, .82, .62), -1.5, -2.2, 2.4, 105, 3, (.1, .1, .18))
    camera([(1, (.62, -1.76, .67), (.03, -.22, .14), 43, 5), (_q_praia(.42), (.18, -1.90, .56), (.02, -.13, .15), 39, 5), (D, (-.12, -2.22, .40), (.62, .04, .18), 35, 5.6)])


def p_04c():
    # A pinça oferece a última porção e a luz verde permanece sobre os dois.
    lugar('praia', 'tarde', pedras=14, sem=41, sobe=(2.5, 1.2, 5))
    concha(.02, -.15, .145, 75, comida=True)
    caranguejo(-.91, .04, 280, .80, clara=True, rota=_anda_praia(-.91, .04, -.40, .04, .36, 280), faz=[('larga', _q_praia(.39), .72)])
    caranguejo(.47, .09, 239, .69, clara=True, faz=[('larga', _q_praia(.62), .75)])
    luz('chatgpt', .35, -.86, 1.65, lambda q: 175 * vai(q, D * .22, D * .52), 2.1, (0, -.08, .13))
    luz((1, .84, .68), -1.9, -2.2, 1.9, 85, 2.8, (0, 0, .15))
    camera([(1, (1.04, -2.14, .42), (-.16, .01, .16), 37, 5), (D, (.40, -1.91, .35), (.01, -.02, .16), 41, 5)])


def p_05i():
    # O verde abandona o doente e a câmera encontra a nova couraça contra o frio.
    lugar('praia', 'tarde', furos=[(-.78, .76, .32, .26)], sem=17, livre=lambda x, y: abs(x) > 5.5 or y > 3)
    _pedra_praia(True)
    a, b = _q_praia(.35), _q_praia(.65)
    caranguejo(-.40, .20, 300, .80, clara=True, base='doente', faz=[('larga', _q_praia(.10), .66), ('doente', _q_praia(.32), .75), ('doente', _q_praia(.52), .65)])
    luz('chatgpt', -.38, -.66, 1.65, lambda q: 180 * (1 - vai(q, D * .34, D * .52)), 1.9, (-.38, .20, .17))
    luz((.77, .84, 1), -.7, -2.1, 2.5, 90, 3, (-.25, 0, .16))
    caranguejo(3.20, .06, 270, .88, clara=True, frio=1, rota=[(1, 3.20, .06, 270), (b, 3.20, .06, 270), (_q_praia(.83), 3.88, .06, 270), (D, 3.88, .06, 226)], faz=[('larga', _q_praia(.86), .74)])
    luz((.64, .80, 1), 4.6, -1.2, 2.2, 125, 2.6, (3.7, .06, .18))
    camera([(1, (.84, -1.54, .48), (.18, .01, .19), 47, 4), (a - 1, (.48, -1.64, .43), (-.025, .10, .17), 43, 5.6)],
           [(a, (-1.02, -1.57, .35), (-.36, .19, .17), 47, 4), (b - 1, (-.69, -1.42, .29), (-.39, .20, .15), 49, 4)],
           [(b, (3.90, -1.95, .45), (3.25, .06, .19), 42, 4.5), (D, (4.36, -1.62, .33), (3.83, .06, .20), 44, 4.5)])


def p_05j():
    # O recuo revela a pedra inteira, a comida intacta e a toca sem ninguém.
    lugar('praia', 'tarde', furos=[(-.78, .76, .32, .26)], sem=17)
    _pedra_praia(True)
    luz((1, .86, .69), -.8, -1.8, 1.7, 95, 2.5, (0, 0, .16))
    camera([(1, (.84, -1.54, .48), (.18, .01, .19), 47, 4), (_q_praia(.43), (.50, -1.74, .55), (.04, .12, .15), 43, 5.6), (D, (-.37, -2.19, .86), (-.15, .26, .08), 38, 8)])


def p_05l():
    # Krabu perde a espiral na última pausa e deixa dois segundos de areia vazia.
    lugar('praia', 'tarde', pedras=15, sem=54, sobe=(2.6, .9, 5))
    a = D - 2 * FPS
    rota = [(1, -1.05, .02, 275), (_q_praia(.39), -.17, .02, 275), (_q_praia(.51), -.17, .02, 250), (_q_praia(.61), -.17, .02, 270), (a, 1.50, .02, 270), (D, 1.50, .02, 270)]
    _taru_praia(-1.05, .02, 275, .83, _q_praia(.43), _q_praia(.61), clara=True, rota=rota, faz=[('larga', _q_praia(.40), .75)])
    luz((1, .81, .55), -.7, -1.7, 2.0, 115, 2.2, (-.2, 0, .18))
    camera([(1, (-1.61, -1.81, .36), (-1.02, .02, .18), 43, 4), (_q_praia(.39), (-.60, -1.58, .30), (-.18, .02, .18), 47, 4), (_q_praia(.62), (-.35, -1.53, .28), (-.15, .02, .18), 48, 4), (a, (-.08, -1.65, .31), (.13, .02, .16), 44, 5), (D, (.02, -1.73, .34), (.17, .02, .13), 42, 5.6)])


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
