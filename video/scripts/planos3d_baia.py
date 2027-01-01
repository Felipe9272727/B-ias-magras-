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


















# --- redirigido na reuniao 7 (baia0)
def _lado_baia0(*angulos):
    sol_ = ARES[CLIMA['nome']][1][0]
    return min(angulos, key=lambda a: sol_[0] * math.cos(gr(a)) + sol_[1] * math.sin(gr(a)))


def _lamina_baia0(nome, nx, ny, ponto, cor1, cor2, transmissao=.42):
    M = liso(nome, cor1, cor2, .115, 28, 0, .55)
    bs = next(n for n in M.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Transmission Weight'].default_value = transmissao
    bs.inputs['IOR'].default_value = 1.33
    uv = [(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + 1)]
    F = []
    for j in range(ny):
        for i in range(nx):
            k = j * (nx + 1) + i
            F.append((k, k + 1, k + nx + 2, k + nx + 1))
    o = malha_(nome, [ponto(1, u, v) for u, v in uv], F, M)
    o.visible_shadow = False

    def _move_baia0(q):
        V = np.array([ponto(q, u, v) for u, v in uv], dtype=np.float32)
        o.data.vertices.foreach_set('co', V.ravel())
        o.data.update()

    cada(_move_baia0)
    return o


def _mare_baia0(x, largura, inicio, fim, a, b):
    def _onda_baia0(q, u, v):
        X = x + largura * (u - .5)
        t = vai(q, a, b)
        borda = mix(inicio, fim, t)
        borda += .075 * math.sin(X * 4.6 + q * .027)
        borda += .035 * math.sin(X * 9.1 - q * .041)
        Y = mix(borda, 3.65, v)
        h = alt(X, Y)
        margem = suave(min(1, v * 35)) * suave(min(1, (1 - v) * 8))
        margem *= suave(min(1, min(u, 1 - u) * 12))
        ondula = .004 * math.sin(Y * 18 - q * .12 + X * 2.3)
        Z = mix(h - .009, max(.028, h + .013 + ondula), margem)
        return X, Y, Z

    return _lamina_baia0('refluxo_baia', 56, 30, _onda_baia0,
                         (.105, .235, .245), (.31, .48, .45), .72)


def _rastro_baia0(pontos, largura=.055):
    M = liso('rastro_baia', (.22, .16, .105), (.39, .30, .205), .92, 42)
    V, F, tempos = [], [], []
    for x, y, ang, q0 in pontos:
        ca, sa = math.cos(gr(ang)), math.sin(gr(ang))
        for lado in (-1, 1):
            cx = x - sa * lado * largura * 1.7
            cy = y + ca * lado * largura * 1.7
            n = len(V)
            V.append((cx, cy, alt(cx, cy) + .0035))
            tempos.append(q0)
            for j in range(10):
                w = 6.2832 * j / 10
                dx = largura * 1.48 * math.cos(w)
                dy = largura * .50 * math.sin(w)
                X = cx + dx * ca - dy * sa
                Y = cy + dx * sa + dy * ca
                V.append((X, Y, alt(X, Y) + .0025))
                tempos.append(q0)
            F.extend((n, n + 1 + j, n + 1 + (j + 1) % 10) for j in range(10))
    o = malha_('rastros', V, F, M)
    C = np.array(V, dtype=np.float32)
    Z = C[:, 2].copy()
    T = np.array(tempos, dtype=np.float32)

    def _imprime_baia0(q):
        C[:, 2] = Z - .026 * (1 - np.clip((q - T) / 9, 0, 1))
        o.data.vertices.foreach_set('co', C.ravel())
        o.data.update()

    cada(_imprime_baia0)
    return o


def p_01c2():
    a, b, c = _tempos_baia(.16, .48, .86)
    fendas = [
        (-.23, -.36, -.48, -.51), (-.48, -.51, -.72, -.47),
        (-.48, -.51, -.57, -.76), (.12, -.48, .32, -.65),
        (.32, -.65, .59, -.59), (.32, -.65, .26, -.86),
        (.27, -.28, .54, -.32), (.54, -.32, .71, -.19)
    ]
    antes = set(bpy.data.objects)
    lugar('baia', 'tarde', furos=[(-.035, -.27, .32, .075)],
          valas=[(*v, .018, .036) for v in fendas], livre=_livre_baia)
    bpy.context.view_layer.update()

    # A superfície da baía baixa junto com a última poça.
    for o in set(bpy.data.objects) - antes:
        if o.type != 'MESH' or o.hide_render:
            continue
        cantos = [o.matrix_world @ Vector(v) for v in o.bound_box]
        if (cantos and max(abs(v.z + .055) for v in cantos) < .003
                and max(v.x for v in cantos) - min(v.x for v in cantos) > 3):
            z0 = o.location.z
            cada(lambda q, o=o, z0=z0: setattr(
                o.location, 'z', z0 - .16 * vai(q, 24, 148)))

    centro = alt(-.035, -.27)
    nivel = max(centro + .072, alt(-.035, -.55) + .007)

    def _poca_baia0(q, u, v):
        k = vai(q, 18, 151)
        w = u * 6.2832
        r = (.425 - .344 * k) * v
        r *= 1 + .055 * math.cos(3 * w) + .035 * math.sin(7 * w)
        X = -.035 + .095 * k + r * math.cos(w)
        Y = -.27 - .035 * k + .87 * r * math.sin(w)
        Z = mix(nivel, centro - .048, k)
        Z += .0025 * math.sin(12 * v - q * .08) * (1 - k)
        Z -= .055 * suave(max(0, (v - .88) / .12))
        return X, Y, Z

    _lamina_baia0('ultima_poca', 72, 16, _poca_baia0,
                  (.075, .18, .17), (.32, .42, .32), .58)

    p = polvo(.035, .48, 263, .86, perna=False, passo=78,
              rota=[(1, .035, .55, 262), (34, .025, .36, 267),
                    (76, .025, .36, 245), (119, .025, .36, 281),
                    (151, .025, .36, 265), (184, .025, .36, 232),
                    (215, .025, .36, 258), (249, .025, .36, 273),
                    (279, .025, .36, 247), (D, .025, .36, 259)])
    vizinho = polvo(-1.06, .16, 331, .69, perna=False, passo=66,
                    rota=[(1, -1.06, .16, 331), (49, -1.06, .16, 350),
                          (85, -1.06, .16, 289), (111, -1.06, .16, 210),
                          (139, -1.06, .16, 156), (210, -1.44, .33, 156),
                          (268, -1.75, .47, 162), (D, -1.94, .53, 162)])
    outro = polvo(1.18, .91, 238, .61, perna=False,
                  rota=[(1, 1.18, .91, 238), (68, 1.18, .91, 218),
                        (110, 1.18, .91, 169), (151, 1.18, .91, 108),
                        (218, 1.06, 1.28, 108), (D, .91, 1.75, 108)])

    braco(p, 7, lambda q: _ponto_baia(
        mix(-.23, -.47, vai(q, 57, 116)),
        mix(-.22, -.49, vai(q, 57, 116)),
        .018 + .065 * (1 - vai(q, 25, 76))), 1, 137, sobra=.22)
    braco(p, 0, lambda q: _ponto_baia(
        mix(.19, .32, vai(q, 79, 148)),
        mix(-.24, -.62, vai(q, 79, 148)),
        .017 + .035 * (1 - vai(q, 32, 99))), 24, 197, sobra=.25)
    braco(p, 1, lambda q: _ponto_baia(
        mix(.22, .09, vai(q, 209, 256)),
        mix(-.31, .045, vai(q, 209, 256)), .019), 129, c, sobra=.24)
    braco(vizinho, 7, _ponto_baia(-.51, -.32, .021), 1, 80, sobra=.21)

    p.olhe = [(1, (-.035, -.27, .04)), (52, (-.23, -.36, .015)),
              (90, (-.48, -.51, .01)), (127, (.32, -.65, .012)),
              (163, vizinho), (194, (0, .32, 1.65)),
              (224, (.21, -.32, .013)), (267, (-.035, -.27, .01))]
    vizinho.olhe = [(1, p), (43, (-.23, -.36, .01)), (94, p),
                    (134, (-2.4, .69, .09)), (211, None)]
    outro.olhe = [(1, p), (103, vizinho), (160, None)]
    p.susto = [81, 205]
    vizinho.susto = [103]
    outro.susto = [126]
    p.sacode = [139, 253]
    vizinho.sacode = [122]
    estado(p, 'medo', 183, 251, .9)
    estado(p, 'fome', 217, D + 80, .85)
    tomba(p, [(1, 0), (72, 0), (87, 7), (113, 2), (169, 0),
              (201, 0), (216, 19), (242, 12), (274, 17), (D, 12)])
    facho('claude', p, 1, 162, forte=1.06, raio=.64)
    luz((.86, .84, .76), 1.8, -1.5, 1.1, 72, 2.6, (0, 0, .1))

    cena(1, 152, (-.18, -.045, .065, .79), 'aberto',
         mundo=262, altura=5.2, lente=57, deriva=-13, aproxima=.16, desloc=0)
    cena(153, D, p, 'busto', lado=-58, altura=.22, lente=92,
         deriva=11, aproxima=.17, desloc=.14)








def p_05g():
    a, b, c, d, e = _tempos_baia(.07, .24, .34, .57, .91)
    lugar('praia', mar=True, livre=_livre_baia)
    vulcao()
    _mare_baia0(-1.38, 4.8, 1.04, 2.72, 155, 306)

    peixe_ = peixe(.24, -.48, .285, 22)
    p = polvo(-.58, .22, 288, .83, passo=69,
              rota=[(1, -.58, .22, 288), (47, -.58, .22, 313),
                    (88, -.58, .22, 283), (125, -.58, .22, 303),
                    (164, -.58, .22, 292), (205, -.68, .43, 295),
                    (265, -.83, .74, 295), (326, -.98, 1.06, 295),
                    (393, -1.15, 1.41, 295), (457, -1.31, 1.75, 295),
                    (D, -1.48, 2.11, 295)])
    z = pinguim(.86, -.28, 254, 1.18,
                rota=[(1, .86, -.28, 254), (39, .86, -.28, 241),
                      (70, .86, -.28, 313), (102, .86, -.28, 15),
                      (157, 1.23, -.18, 15), (195, 1.49, -.11, 15),
                      (226, 1.49, -.11, 112), (255, 1.49, -.11, 187),
                      (289, 1.49, -.11, 211), (313, 1.49, -.11, 190),
                      (372, 1.08, -.18, 190), (431, .67, -.25, 190),
                      (470, .40, -.30, 190), (492, .40, -.30, 223),
                      (D, .40, -.30, 251)])
    vigia = polvo(-2.31, 2.26, 311, .68, passo=78,
                  rota=[(1, -2.31, 2.26, 311), (78, -2.31, 2.26, 329),
                        (150, -2.31, 2.26, 300), (226, -2.31, 2.26, 321),
                        (301, -2.31, 2.26, 289), (366, -2.31, 2.26, 314),
                        (440, -2.31, 2.26, 335), (D, -2.31, 2.26, 303)])

    garra(z)
    z.fecha = lambda q: (.24 + .62 * (1 - vai(q, 25, 43))
                         + .66 * vai(q, 480, 505))
    poe_asa(z, lambda q: (.12 + .44 * (1 - vai(q, 34, 74))
                           + .18 * (vai(q, 149, 175) - vai(q, 209, 239))
                           + .42 * vai(q, 441, 482) - .18 * vai(q, 501, D)),
            lambda q: -.39 + .27 * vai(q, 504, D))

    segura(z, peixe_, 'asa_2.R', (0, .215, 0), (72, 20, 32), b=34)
    destino_peixe = _ponto_baia(.24, -.48, .045 * .285)
    queda = {}

    def _peixe_baia0(q):
        if q == 33:
            queda['p'] = peixe_.location.copy()
            queda['r'] = peixe_.rotation_quaternion.copy()
        if q >= 34:
            u = vai(q, 34, 54)
            origem = queda.get('p', destino_peixe)
            peixe_.location = origem.lerp(destino_peixe, u)
            peixe_.location.z += .035 * math.sin(math.pi * u)
            if 'r' in queda:
                peixe_.rotation_quaternion = queda['r'].slerp(
                    Euler((1.35, 0, gr(22))).to_quaternion(), u)

    PRESOS.append(_peixe_baia0)

    tigela = concha(-.64, -.43, .135, 35, comida=True, marca=(.72, .31, .08))
    inicio = tigela.location.copy()
    fim = _ponto_baia(-.17, -.47, -.005)
    giro_tigela = tigela.rotation_euler.to_quaternion()

    def _remedio_baia0(q):
        u = vai(q, a, b)
        v = inicio.lerp(fim, u)
        v.z += .105 * math.sin(math.pi * u)
        return v

    braco(p, 0, lambda q: _remedio_baia0(q) + Vector((-.065, .055, .055)),
          1, 130, sobra=.25)
    braco(p, 7, lambda q: _ponto_baia(
        mix(.13, -.06, vai(q, 118, 163)),
        mix(-.43, -.25, vai(q, 118, 163)),
        .03 + .055 * (1 - vai(q, 116, 153))),
          42, 139, sobra=.24)
    cada(lambda q: setattr(tigela, 'location', _remedio_baia0(q)))
    segura(z, tigela, 'asa_2.R', (0, .215, 0), (7, -8, 29), a=483)

    def _recolhe_baia0(q):
        if q >= 483:
            u = vai(q, 483, 510)
            alvo = tigela.location.copy()
            giro = tigela.rotation_quaternion.copy()
            tigela.location = fim.lerp(alvo, u)
            tigela.rotation_quaternion = giro_tigela.slerp(giro, u)

    PRESOS.append(_recolhe_baia0)
    asas_antes = z.livre

    def _cheira_baia0(s, q):
        asas_antes(s, q)
        peso = ((vai(q, 414, 443) - vai(q, 446, 459))
                + .88 * (vai(q, 456, 473) - vai(q, 481, 509)))
        _gira(s, 'tronco', (1, 0, 0), 24 * peso)
        _gira(s, 'pescoco_1', (1, 0, 0), 26 * peso)
        _gira(s, 'pescoco_2', (1, 0, 0), 18 * peso)
        _gira(s, 'cabeca', (1, 0, 0), 12 * peso)

    z.livre = _cheira_baia0
    p.olhe = [(1, z), (38, (.24, -.48, .03)), (79, (-.42, -.45, .09)),
              (120, (-.17, -.47, .08)), (153, z), (211, (.24, -.48, .03)),
              (268, z), (330, (-.17, -.47, .08)), (391, z),
              (452, vigia), (500, z)]
    z.olhe = [(1, (.24, -.48, .03)), (49, p), (96, (-.17, -.47, .08)),
              (146, p), (195, (-.17, -.47, .08)), (237, p),
              (278, (-1.01, 1.18, .025)), (311, (-.17, -.47, .08)),
              (361, p), (401, (.24, -.48, .03)), (438, (.08, -.43, .01)),
              (468, (-.17, -.47, .07)), (513, p)]
    vigia.olhe = [(1, z), (94, p), (180, z), (258, p),
                  (331, z), (410, p), (489, z)]
    p.susto = [55, 324]
    z.susto = [146, 278]
    z.sacode = [85, 244, 307, 452, 515]
    p.sacode = [104, 189, 381]
    vigia.sacode = [165, 347]
    tomba(p, [(1, 0), (49, -4), (94, 6), (123, 11), (155, 2),
              (194, -5), (258, 0), (323, 5), (378, 0), (451, -4), (D, 0)])
    luz((1, .91, .78), -.75, -2.2, 2.35, 95, 3, (0, .1, .38))

    cena(1, 182, (.13, .16, .43, .94), 'geral', mundo=269,
         altura=.91, lente=46, deriva=0, aproxima=0, desloc=0)
    cena(183, 352, z, 'busto', lado=53, altura=.79, lente=99,
         deriva=-8, aproxima=.13, desloc=.16)
    cena(353, D, (.19, -.36, .24, .67), 'inteiro', mundo=245,
         altura=.16, lente=84, deriva=9, aproxima=.12, desloc=.04)







# --- redirigido na reuniao 7 (baia1)
def _contraluz_baia1(a, b):
    sol_ = ARES[CLIMA['nome']][1][0]
    return min((a, b), key=lambda g: sol_[0] * math.cos(gr(g)) + sol_[1] * math.sin(gr(g)))


def _inclina_baia1(z, gestos):
    anterior = getattr(z, 'livre', None)

    def _inclinacao_baia1(s, q):
        if anterior:
            anterior(s, q)
        v = sum(g * (vai(q, a, b) - vai(q, b, c)) for a, b, c, g in gestos)
        _gira(s, 'pescoco_1', (1, 0, 0), .38 * v)
        _gira(s, 'pescoco_2', (1, 0, 0), .34 * v)
        _gira(s, 'cabeca', (1, 0, 0), .28 * v)

    z.livre = _inclinacao_baia1


def _risco_baia1(p, k, x, y, r, voltas, a, b, fim, giro=0):
    espiral_chao(x, y, r, voltas=voltas, desenha=(a, b), giro=giro)

    def _ponta_baia1(q):
        u = vai(q, a, b)
        w = gr(giro) + 6.283 * voltas * u
        raio = r * (.06 + .94 * u)
        h = .014 + .125 * (1 - vai(q, a - 28, a)) + .175 * vai(q, b, b + 32)
        return _ponto_baia(x + raio * math.cos(w), y + raio * math.sin(w), h)

    braco(p, k, _ponta_baia1, max(1, a - 50), fim, sobra=.2)










def p_12f():
    lugar('baia', furos=[(-1.28, -.48, .49, .21), (.12, -.55, .4, .18),
                        (1.66, 1.82, .59, .24)],
          valas=[(-1.28, -.48, .12, -.55, .105, .12)], livre=_livre_baia)
    abrigo(-1.95, 1.76, .67, 300, 'barro', False)
    horta(-1.46, .92, fil=2, col=3, passo=.2, alto=.13)

    p = polvo(-.43, .22, 312, .85, palido=.9, anel=True, rota=[
        (1, -.43, .22, 312),
        (58, -.43, .22, 345),
        (111, -.43, .22, 13),
        (152, -.43, .22, 68),
        (194, -.67, .245, 125),
        (236, -.91, .27, 167),
        (283, -.91, .27, 91),
        (330, -.91, .27, 18),
        (397, -.91, .27, 350),
        (458, -.91, .27, 15),
        (521, -.91, .27, 331),
        (591, -.91, .27, 305),
        (655, -.91, .27, 329),
        (715, -.91, .27, 12),
        (770, -.91, .27, 345),
        (D, -.91, .27, 330)
    ])
    braco(p, 0, lambda q: _ponto_baia(
        -.28 - .19 * vai(q, 160, 240),
        .24 - .43 * vai(q, 235, 338),
        .075 + .26 * (vai(q, 64, 143) - vai(q, 236, 330))
    ), 37, 403, sobra=.28)

    braco(p, 7, lambda q: _ponto_baia(
        -1.18 + .21 * vai(q, 579, 664),
        -.13 - .22 * vai(q, 518, 601),
        .055 + .12 * (vai(q, 478, 540) - vai(q, 548, 606))
        + .09 * (vai(q, 630, 670) - vai(q, 670, 716))
    ), 444, 737, sobra=.23)

    braco(p, 1, lambda q: _ponto_baia(
        -.49 + .22 * vai(q, 596, 684), -.23,
        .075 + .23 * (vai(q, 597, 668) - vai(q, 684, 774))
    ), 564, 775, sobra=.24)

    alunos = []
    for i, (x, y) in enumerate(((.43, .35), (1.39, .53))):
        a = 196 + 34 * i
        b = a + 257
        X, Y = x + 1.75, y + .38
        z = pinguim(X, Y, 192, 1.16, rota=[
            (1, X, Y, 207),
            (66 + 12 * i, X, Y, 191),
            (125 + 16 * i, X, Y, 204),
            (a, X, Y, 192),
            (a + 64, X - .436, Y - .095, 192),
            (a + 128, X - .872, Y - .19, 192),
            (a + 192, X - 1.307, Y - .284, 192),
            (b, x, y, 192),
            (b + 52, x, y, 219),
            (b + 112, x, y, 240 - 11 * i),
            (b + 180, x, y, 215),
            (b + 248, x, y, 235 - 8 * i),
            (b + 301, x, y, 207),
            (D, x, y, 222)
        ])
        alunos.append(z)
        garra(z)
        poe_asa(z, lambda q, i=i: .095 + (.27 if not i else .18) * (
            vai(q, 510 + 26 * i, 588 + 26 * i) -
            vai(q, 628 + 26 * i, 710 + 26 * i)
        ), lambda q: .045)
        _inclina_baia1(z, [
            (90 + 22 * i, 115 + 22 * i, 147 + 22 * i, 8),
            (b - 17, b + 23, b + 54, 15),
            (543 + 24 * i, 581 + 24 * i, 626 + 24 * i, 21),
            (696 + 24 * i, 733 + 24 * i, 768 + 24 * i, 13)
        ])

    primeiro, segundo = alunos
    p.olhe = [
        (1, (-1.28, -.48, .025)), (54, primeiro), (116, segundo),
        (151, (-.73, .27, .04)), (209, primeiro), (268, segundo),
        (327, primeiro), (389, segundo), (446, primeiro),
        (508, (-1.18, -.13, .03)), (572, (.12, -.55, .025)),
        (631, primeiro), (687, segundo), (744, primeiro),
        (787, (.12, -.55, .025))
    ]
    primeiro.olhe = [
        (1, segundo), (46, p), (120, (-.28, .24, .23)),
        (173, p), (230, (.12, -.55, .025)), (286, p),
        (346, segundo), (386, p), (434, (.12, -.55, .02)),
        (495, p), (549, (-1.18, -.13, .03)), (614, p),
        (660, segundo), (708, (.12, -.55, .02)), (764, p)
    ]
    segundo.olhe = [
        (1, p), (83, primeiro), (145, p), (198, primeiro),
        (255, p), (312, (.12, -.55, .03)), (371, primeiro),
        (422, p), (473, (.12, -.55, .03)), (531, primeiro),
        (572, (-1.18, -.13, .03)), (640, p), (686, primeiro),
        (740, (.12, -.55, .03)), (791, p)
    ]
    primeiro.sacode = [172, 474]
    segundo.sacode = [198, 501]
    facho('claude', p, forte=.88, raio=.68)

    multidao('polvo', [
        (-4.31, 2.73, 325), (-3.58, 3.14, 313), (-2.81, 3.25, 294),
        (-2.02, 3.30, 282), (-1.21, 3.24, 273), (-.39, 3.36, 258),
        (.42, 3.25, 244), (1.21, 3.33, 247), (2.04, 3.27, 233),
        (2.85, 3.05, 224), (3.66, 2.87, 211), (4.34, 2.42, 202)
    ], esc=.58, palido=.9)

    cena(1, 202, (-.02, -.22, .22, 1.35), 'aberto',
         mundo=278, altura=.12, lente=49, deriva=-10,
         aproxima=.14, desloc=0)
    cena(203, 391, p, 'busto', mundo=316, altura=.64,
         lente=86, deriva=13, aproxima=.10, desloc=.14)
    cena(392, 552, primeiro, 'olhos', lado=38, altura=.88,
         lente=98, deriva=-6, aproxima=-.13, desloc=.13)
    cena(553, D, [p, primeiro, segundo], 'inteiro',
         mundo=_contraluz_baia1(233, 303), altura=1.85,
         lente=58, deriva=11, aproxima=-.16, desloc=.04)




def p_13e():
    lugar('baia', furos=[(-.13, -.41, .41, .17), (6.53, -.5, .48, .2)],
          livre=lambda x, y: x < -4.6 or x > 11 or y > 4.2 or y < -4.8)

    p = polvo(-.96, .02, 313, .84, palido=.9, anel=True, rota=[
        (1, -.96, .02, 353),
        (69, -.96, .02, 19),
        (132, -.96, .02, 346),
        (205, -.96, .02, 323),
        (272, -.96, .02, 351),
        (341, -.96, .02, 17),
        (402, -.96, .02, 339),
        (469, -.96, .02, 311),
        (535, -.96, .02, 326),
        (600, -.96, .02, 352),
        (672, -.96, .02, 327),
        (744, -.96, .02, 348),
        (814, -.96, .02, 8),
        (884, -.96, .02, 332),
        (955, -.96, .02, 316),
        (1025, -.96, .02, 346),
        (1097, -.96, .02, 12),
        (D, -.96, .02, 332)
    ])
    braco(p, 0, lambda q: _ponto_baia(
        -.48 + .055 * math.sin(q * .031),
        -.31 + .13 * math.sin(q * .044),
        .025 + .085 * abs(math.sin(q * .044))
    ), 91, D, sobra=.25)
    braco(p, 7, lambda q: _ponto_baia(
        -.39 + .10 * math.sin(q * .026), .28,
        .07 + .26 * (vai(q, 32, 107) - vai(q, 261, 348))
        + .135 * (vai(q, 391, 456) - vai(q, 496, 552))
        + .105 * (vai(q, 681, 734) - vai(q, 782, 853))
    ), 1, 887, sobra=.22)

    crias = []
    posicoes = (
        (.20, -.30), (.79, -.23), (.09, .34), (.66, .43), (1.23, .48)
    )
    for i, (x, y) in enumerate(posicoes):
        esc = .53 + .025 * (i % 3)
        t = 54 + 29 * i
        n = round(60 * math.hypot(.65, .29) / (.36 * esc))
        chegada = t + n
        pontos = [(1, x + .65, y + .29, 204)]
        if t > 90:
            pontos.append((t - 56, x + .65, y + .29, 218))
        pontos.append((t, x + .65, y + .29, 204))
        for j in range(1, 5):
            u = j / 4
            pontos.append((t + round(n * u), x + .65 * (1 - u), y + .29 * (1 - u), 204))
        for j, q in enumerate(range(chegada + 53, D, 67)):
            pontos.append((q, x, y, (220, 245, 207, 232)[(i + j) % 4]))
        pontos.append((D, x, y, 225 - 4 * i))
        z = pinguim(x + .65, y + .29, 204, esc, rota=pontos)
        crias.append(z)
        garra(z)
        poe_asa(z, lambda q, i=i, chegada=chegada: .13 + .34 *
                abs(math.sin(q * .043 + i * .89)) *
                (vai(q, chegada - 30, chegada + 47) - vai(q, 1034, 1148)),
                lambda q, i=i: -.11 + .20 * math.sin(q * .043 + i * .89))
        _inclina_baia1(z, [
            (q, q + 24, q + 54, 14 + 3 * (j % 3))
            for j, q in enumerate(range(chegada + 19, D - 54, 135 + 4 * i))
        ])
        z.sacode = [chegada + 34, 516 + 19 * i, 708 + 16 * i, 996 + 21 * i]
        z.olhe = [(1, p), (t + 24, (-.13, -.41, .025)), (t + 91, p)]
        z.olhe += [
            (q, (p, (-.48, -.31, .04), (-.13, -.41, .02))[(j + i) % 3])
            for j, q in enumerate(range(t + 154, D, 66))
        ]

    p.olhe = [
        (1, crias[0]), (58, crias[2]), (112, crias[1]), (179, crias[3]),
        (243, crias[0]), (299, crias[4]), (353, crias[2]),
        (417, (-.13, -.41, .02)), (482, crias[0]),
        (547, crias[1]), (607, crias[3]), (672, (-.48, -.31, .03)),
        (728, crias[0]), (793, crias[2]), (855, crias[1]),
        (921, (-.13, -.41, .02)), (985, crias[4]),
        (1051, crias[0]), (1114, crias[2])
    ]

    for i, (x, y, g) in enumerate(((-1.55, 1.37, 315), (1.92, 1.40, 221))):
        r = polvo(x, y, g, .72, palido=.9)
        r.olhe = [(q, crias[(j + 2 * i) % len(crias)])
                  for j, q in enumerate(range(1, D, 76))]
        braco(r, 0, lambda q, x=x, y=y, i=i: _ponto_baia(
            x + (.43 if not i else -.43), y - .35,
            .055 + .13 * abs(math.sin(q * .028 + i))
        ), 199 + 27 * i, D, sobra=.24)

    multidao('pinguim', [
        (-.58, .94, 251), (-.13, 1.01, 233), (.33, .99, 214),
        (.79, 1.06, 225), (1.26, 1.03, 208),
        (-.91, 1.63, 265), (-.42, 1.56, 249), (.06, 1.68, 240),
        (.55, 1.61, 234), (1.04, 1.70, 219), (1.47, 1.95, 212),
        (-.58, 2.17, 259), (-.07, 2.26, 246), (.45, 2.22, 231),
        (.96, 2.32, 216), (1.45, 2.52, 221)
    ], esc=.52, moldes=4)

    velhos = []
    for i, x in enumerate((5.69, 7.37)):
        abrigo(x, 1.42, .67, 270, 'barro', False)
        concha(x + .08, -.46, .15, 35 + i * 95)
        g = 275 - 12 * i
        r = polvo(x, .23, g, .77, palido=.9, passo=105, rota=[
            (1, x, .23, g),
            (78, x, .23, g - 6),
            (154, x, .23, g + 5),
            (232, x, .23, g - 3),
            (308, x, .23, g + 7),
            (385, x, .23, g),
            (461, x, .23, g - 7),
            (538, x, .23, g + 3),
            (615, x, .23, g - 4),
            (688, x, .23, g + 4),
            (752, x, .23, g - 8),
            (818, x, .23, g + 5),
            (886, x, .23, g - 4),
            (958, x, .23, g + 3),
            (1024, x, .23, g - 6),
            (1091, x, .23, g + 2),
            (D, x, .23, g - 3)
        ])
        velhos.append(r)
        estado(r, 'velho', forte=1.2)
        estado(r, 'fome', forte=.86)
        r.vida = .42
        r.frio = .16
        t = 698 + 27 * i
        braco(r, 0, lambda q, x=x, t=t: _ponto_baia(
            x + .08 + .024 * math.sin((q - t) * .032),
            -.405 + .245 * vai(q, t + 193, t + 307),
            .052 + .029 * (vai(q, t + 85, t + 138) - vai(q, t + 143, t + 193))
        ), t, t + 313, sobra=.24)
        r.olhe = [
            (1, (x + .08, -.46, .045)),
            (603, (x + .11, -.32, .01)),
            (676 + 19 * i, (x + .08, -.46, .045)),
            (748 + 19 * i, (x + .04, -.52, .035)),
            (815 + 19 * i, (x + .13, -.41, .04)),
            (884 + 19 * i, (x + .08, -.46, .02)),
            (956 + 19 * i, (x + .03, -.24, .025)),
            (1022 + 19 * i, (x + .08, -.46, .035)),
            (1090 + 19 * i, (x + .1, -.42, .025)),
            (1142 + 12 * i, (x + .08, -.46, .02))
        ]
        tomba(r, [(1, 0), (t - 12, 0), (t + 42, -5 + 10 * i),
                  (t + 105, -2 + 4 * i), (t + 168, -7 + 14 * i),
                  (t + 252, -3 + 6 * i), (D, -5 + 10 * i)])

    facho('claude', p, forte=.84, raio=.65)
    luz((.75, .83, .94), 6.5, -1.25, 2.2, 88, 3, (6.5, .15, .23))

    cena(1, 176, [p, crias[0], crias[4]], 'aberto',
         mundo=242, altura=.21, lente=53, deriva=12, aproxima=.17, desloc=.03)
    cena(177, 358, crias[0], 'busto', lado=47, altura=.74,
         lente=88, deriva=-9, aproxima=.11, desloc=.14)
    cena(359, 543, (-.08, -.13, .14, .84), 'inteiro',
         mundo=320, altura=2.28, lente=65, deriva=-17,
         aproxima=.13, desloc=0)
    cena(544, 744, [p, crias[1], crias[4]], 'aberto',
         mundo=271, altura=.48, lente=66, deriva=9,
         aproxima=.16, desloc=.04)
    cena(745, 952, (6.52, -.12, .17, 1.06), 'inteiro',
         mundo=273, altura=.29, lente=83, deriva=-5,
         aproxima=.13, desloc=0, f=6.3)
    cena(953, D, (5.91, .18, .24, 1.22), 'aberto',
         mundo=330, altura=1.49, lente=49, deriva=15,
         aproxima=-.46, desloc=0, f=9)


def p_13f():
    lugar('praia', mar=True, furos=[(-.27, -.47, .43, .19)],
          livre=lambda x, y: abs(x) > 6 or y > 4.5 or y < -4.8)
    vulcao()
    ninho(3.77, 1.71, .3, ovos=2)

    p = polvo(-1.07, .075, 318, .83, palido=.9, anel=True, rota=[
        (1, -1.07, .075, 320),
        (68, -1.07, .075, 300),
        (136, -1.07, .075, 316),
        (203, -1.07, .075, 333),
        (263, -1.07, .075, 351),
        (321, -1.07, .075, 17),
        (385, -1.07, .075, 337),
        (451, -1.07, .075, 352),
        (516, -1.07, .075, 11),
        (574, -1.07, .075, 342),
        (642, -1.07, .075, 8),
        (712, -1.07, .075, 334),
        (777, -1.07, .075, 354),
        (849, -1.07, .075, 13),
        (921, -1.07, .075, 357),
        (992, -1.07, .075, 17),
        (1062, -1.07, .075, 343),
        (1132, -1.07, .075, 322),
        (1195, -1.07, .075, 342),
        (D, -1.07, .075, 328)
    ])
    braco(p, 0, lambda q: _ponto_baia(
        -.61 + .075 * math.sin(q * .055), -.33,
        .023 + .073 * abs(math.sin(q * .055))
    ), 36, 313, sobra=.23)
    braco(p, 7, lambda q: _ponto_baia(
        -.52 + .115 * (vai(q, 318, 398) - vai(q, 644, 716)),
        .16 - .33 * (vai(q, 383, 469) - vai(q, 564, 646)),
        .06 + .29 * (vai(q, 253, 351) - vai(q, 538, 619))
        + .105 * (vai(q, 633, 672) - vai(q, 682, 741))
    ), 230, 756, sobra=.28)
    braco(p, 1, lambda q: _ponto_baia(
        -.66, -.21 - .13 * vai(q, 900, 1021),
        .06 + .135 * (vai(q, 754, 826) - vai(q, 860, 958))
    ), 724, 1094, sobra=.26)

    a = pinguim(.31, .36, 216, 1.19, rota=[
        (1, .31, .36, 216),
        (67, .31, .36, 202),
        (136, .31, .36, 222),
        (206, .31, .36, 210),
        (272, .31, .36, 198),
        (331, .31, .36, 213),
        (397, .31, .36, 231),
        (458, .31, .36, 206),
        (512, .31, .36, 160),
        (559, .31, .36, 96),
        (593, .31, .36, 55),
        (639, .31, .36, 113),
        (686, .31, .36, 184),
        (722, .31, .36, 223),
        (758, .31, .36, 275),
        (805, .31, .36, 350),
        (828, .31, .36, 375),
        (898, .793, .489, 375),
        (968, 1.276, .619, 375),
        (1038, 1.759, .748, 375),
        (1108, 2.242, .878, 375),
        (1178, 2.725, 1.007, 375),
        (D, 3.104, 1.109, 375)
    ], faz=[('canta', 582, 1.78)])
    b = pinguim(1.36, .53, 216, 1.19, rota=[
        (1, 1.36, .53, 207),
        (74, 1.36, .53, 221),
        (144, 1.36, .53, 204),
        (214, 1.36, .53, 219),
        (284, 1.36, .53, 199),
        (355, 1.36, .53, 214),
        (421, 1.36, .53, 228),
        (480, 1.36, .53, 203),
        (534, 1.36, .53, 192),
        (579, 1.36, .53, 177),
        (627, 1.36, .53, 199),
        (679, 1.36, .53, 234),
        (722, 1.36, .53, 298),
        (767, 1.36, .53, 375),
        (837, 1.843, .659, 375),
        (907, 2.326, .789, 375),
        (977, 2.809, .918, 375),
        (1047, 3.292, 1.048, 375),
        (1081, 3.527, 1.111, 375),
        (1132, 3.527, 1.111, 430),
        (1184, 3.527, 1.111, 457),
        (D, 3.527, 1.111, 432)
    ], faz=[('canta', 607, 1.83)])

    for i, z in enumerate((a, b)):
        garra(z)
        z.fecha = lambda q, i=i: .27 + (.57 if not i else .21) * vai(q, 678, 733)
        poe_asa(z, lambda q, i=i: .13 + .20 * (
            vai(q, 461 + 21 * i, 545 + 21 * i) -
            vai(q, 611 + 21 * i, 666 + 21 * i)
        ) + (.23 if not i else .06) * (
            vai(q, 664, 715) - vai(q, 769, 855)
        ), lambda q, i=i: .055 - (.44 if not i else .08) * (
            vai(q, 674, 716) - vai(q, 723, 783)
        ))
        _inclina_baia1(z, [
            (115 + 21 * i, 151 + 21 * i, 192 + 21 * i, 12),
            (362 + 21 * i, 408 + 21 * i, 453 + 21 * i, 16),
            (559 + 25 * i, 580 + 25 * i, 600 + 25 * i, 9),
            (598 + 25 * i, 612 + 25 * i, 634 + 25 * i, 7),
            (670 + 18 * i, 715 + 18 * i, 761 + 18 * i, 26 if not i else 8)
        ])
        z.sacode = [590 + 25 * i]
        tomba(z, [(1, 0), (550 + 25 * i, 0), (579 + 25 * i, -5 + 10 * i),
                  (604 + 25 * i, 3 - 6 * i), (632 + 25 * i, 0), (D, 0)])

    tigela = concha(.03, .045, .135, 55)
    origem = tigela.location.copy()
    segura(a, tigela, 'asa_2.R', (0, .19, 0), (0, 0, 72), a=706)

    def _recolhe_concha_baia1(q):
        if 706 <= q < 748:
            tigela.location = origem.lerp(tigela.location.copy(), vai(q, 706, 748))

    PRESOS.append(_recolhe_concha_baia1)

    p.olhe = [
        (1, (-.27, -.47, .02)), (58, a), (117, (-.61, -.33, .02)),
        (185, b), (248, a), (311, b), (370, (-.27, -.47, .02)),
        (434, a), (493, b), (553, a), (610, b), (659, a),
        (710, (.03, .045, .04)), (765, b), (833, a), (901, b),
        (967, a), (1032, (3.77, 1.71, .14)), (1095, (-.27, -.47, .02)),
        (1162, a), (1214, (-.27, -.47, .02))
    ]
    a.olhe = [
        (1, p), (73, (-.27, -.47, .02)), (137, p),
        (200, (-.61, -.33, .03)), (258, b), (304, p),
        (369, (-.52, .16, .32)), (423, (-.42, -.17, .25)),
        (488, p), (522, b), (580, b), (634, p),
        (679, (.03, .045, .05)), (727, (.03, .045, .05)),
        (774, b), (828, (3.77, 1.71, .13)), (893, b),
        (958, (3.77, 1.71, .13)), (1029, b),
        (1097, (3.77, 1.71, .13)), (1160, b), (1216, (3.77, 1.71, .13))
    ]
    b.olhe = [
        (1, a), (54, p), (126, (-.27, -.47, .02)), (178, p),
        (243, a), (296, p), (358, (-.52, .16, .32)),
        (411, p), (467, (-.42, -.17, .25)), (547, a),
        (603, a), (652, p), (703, a), (748, (3.77, 1.71, .13)),
        (810, None), (874, (3.77, 1.71, .13)), (935, None),
        (1004, (3.77, 1.71, .13)), (1074, (3.67, 1.66, .1)),
        (1129, a), (1192, (3.87, 1.76, .1))
    ]
    p.susto = [612]
    p.sacode = [699]
    tomba(p, [(1, 0), (578, 0), (614, -8), (667, -3),
              (731, -5), (799, 0), (996, 0), (1075, 5), (D, 2)])

    facho('claude', p, forte=.83, raio=.64)
    luz((1, .92, .8), 2.8, -1.7, 2.7, 103, 3, (1.9, .68, .52))

    multidao('pinguim', [
        (-5.18, .68, 45), (-4.60, 1.24, 75), (-4.02, .75, 94),
        (-3.45, 1.30, 68), (-2.87, .84, 51), (-2.33, 1.49, 83),
        (4.56, .28, 108), (5.15, .66, 128), (5.62, 1.26, 148),
        (4.81, 1.57, 97), (5.57, -.12, 122), (4.86, -.47, 101)
    ], esc=.84)

    cena(1, 198, (-.65, -.19, .18, 1.09), 'aberto',
         mundo=244, altura=1.87, lente=54, deriva=13,
         aproxima=.18, desloc=0)
    cena(199, 398, p, 'busto', lado=-37, altura=.36,
         lente=89, deriva=11, aproxima=.12, desloc=.15)
    cena(399, 570, [a, b], 'inteiro', mundo=194, altura=.52,
         lente=78, deriva=-9, aproxima=.18, desloc=.06)
    cena(571, 750, a, 'busto', mundo=294, altura=.84,
         lente=91, deriva=-12, aproxima=-.19, desloc=.11)
    cena(751, 967, b, 'olhos', lado=-64, altura=.81,
         lente=96, deriva=8, aproxima=-.12, desloc=.17)
    cena(968, D, [a, b], 'aberto', mundo=300, altura=.27,
         lente=60, deriva=12, aproxima=-.24, desloc=.17, f=6.3)


def p_14d():
    lugar('baia', 'tarde', furos=[(-.03, -.43, .42, .18)],
          valas=[(-.03, -.43, .04, -1.46, .085, .07)], livre=_livre_baia)
    ninho(1.39, 1.31, .29, ovos=2)
    horta(-1.43, .95, fil=2, col=3, passo=.19, alto=.14)

    p = polvo(-.78, .06, 313, .91, palido=.9, anel=True, rota=[
        (1, -.78, .06, 337),
        (51, -.78, .06, 312),
        (107, -.78, .06, 298),
        (155, -.78, .06, 321),
        (201, -.78, .06, 351),
        (257, -.78, .06, 13),
        (315, -.78, .06, 335),
        (373, -.78, .06, 351),
        (432, -.78, .06, 18),
        (481, -.78, .06, 343),
        (D, -.78, .06, 329)
    ])
    braco(p, 0, lambda q: _ponto_baia(
        -.34 + .10 * vai(q, 101, 160),
        mix(-.18, -.53, vai(q, 51, 159)),
        .025 + .15 * (vai(q, 1, 51) - vai(q, 51, 133))
        + .145 * vai(q, 154, 197)
    ), 1, 192, sobra=.23)
    braco(p, 7, lambda q: _ponto_baia(
        -.31, -.10, .06 + .17 * (vai(q, 128, 186) - vai(q, 211, 261))
    ), 107, 258, sobra=.22)

    z = pinguim(.83, .31, 228, 1.18, rota=[
        (1, .83, .31, 208),
        (59, .83, .31, 223),
        (120, .83, .31, 235),
        (155, .83, .31, 226),
        (188, .67, .14, 226),
        (237, .67, .14, 240),
        (291, .67, .14, 221),
        (342, .67, .14, 238),
        (382, .67, .14, 261),
        (418, .67, .14, 315),
        (460, .67, .14, 391),
        (D, .67, .14, 420)
    ])
    garra(z)
    z.fecha = lambda q: .15 + .68 * (vai(q, 204, 271) - vai(q, 315, 369))
    poe_asa(z, lambda q: .12 + .45 * (vai(q, 155, 224) - vai(q, 327, 389)),
            lambda q: .16 + .18 * (vai(q, 174, 213) - vai(q, 219, 248))
            - .56 * (vai(q, 225, 281) - vai(q, 303, 348)))
    _inclina_baia1(z, [
        (31, 66, 103, 13), (113, 154, 188, 18),
        (201, 247, 276, 16), (260, 302, 353, 28),
        (364, 384, 414, 9), (460, 489, 515, 15)
    ])

    p.olhe = [
        (1, z), (42, (-.34, -.18, .035)), (106, (-.27, -.43, .025)),
        (161, z), (222, (.28, -.19, .04)), (277, z),
        (316, (.28, -.19, .04)), (367, z),
        (424, (1.39, 1.31, .13)), (478, z)
    ]
    z.olhe = [
        (1, p), (66, (-.34, -.18, .12)), (122, (-.27, -.43, .02)),
        (177, p), (212, (.28, -.19, .04)), (274, (.20, -.32, .025)),
        (322, p), (370, (.20, -.32, .025)),
        (397, (1.39, 1.31, .13)), (459, (1.31, 1.27, .12)),
        (493, (1.47, 1.35, .12))
    ]
    tomba(p, [(1, 0), (107, 0), (147, -5), (185, 0),
              (293, 0), (321, 6), (356, 0), (D, 0)])
    facho('claude', p, forte=.8, raio=.69)
    luz((.84, .91, 1), 1.45, -1.75, 2.18, 112, 2.7, (.65, .14, .53))

    multidao('polvo', [
        (-4.21, 1.77, 324), (-3.52, 2.31, 308), (-2.84, 2.83, 299),
        (-2.13, 3.23, 288), (-1.36, 3.39, 278), (-.57, 3.27, 270),
        (.22, 3.41, 257), (1.01, 3.29, 246), (1.84, 3.35, 238),
        (2.63, 3.06, 229), (3.35, 2.70, 218), (4.09, 2.35, 209)
    ], esc=.56, palido=.9)

    cena(1, 165, p, 'inteiro', mundo=259, altura=.12,
         lente=76, deriva=9, aproxima=.15, desloc=.19)
    cena(166, 350, z, 'busto', lado=57, altura=.71,
         lente=82, deriva=-12, aproxima=-.16, desloc=.15)
    cena(351, D, (.65, .43, .33, 1.04), 'aberto',
         mundo=227, altura=1.68, lente=63, deriva=11,
         aproxima=.16, desloc=0, f=6.3)

# --- redirigido na 3 (baia2)
def _concha_v3baia2(p, s):
    x, y, X, Y = -.04, -.49, .76, -.29
    r = .195
    o = concha(x, y, r, 28, agua=True, marca=(.78, .32, .055))
    M = liso('reflexo_agua_v3baia2', (.69, .78, .73), (1, .91, .69), .09, 32, .12, .85)
    V, F = [], []
    for a, b, raio, largura in ((.24, 2.12, .69, .021),
                                (2.45, 3.86, .72, .013),
                                (4.42, 5.35, .54, .017)):
        n = len(V)
        for i in range(33):
            u = i / 32
            w = mix(a, b, u)
            for lado in (-1, 1):
                d = r * (raio + lado * largura * math.sin(math.pi * u))
                V.append((.1 * r + d * math.cos(w), d * math.sin(w), r * .36 + .0015))
        for i in range(32):
            j = n + 2 * i
            F.append((j, j + 1, j + 3, j + 2))
    reflexo = malha_('agua_na_concha', V, F, M)
    reflexo.parent = o
    reflexo.visible_shadow = False

    def _carga_v3baia2(q):
        u = vai(q, 678, 794)
        v = vai(q, 635, 697) - vai(q, 762, 814)
        cx = mix(x, X, u)
        cy = mix(y, Y, u) - .065 * math.sin(math.pi * u)
        return Vector((cx, cy, alt(cx, cy) - .003 + .155 * v))

    def _move_concha_v3baia2(q):
        u = vai(q, 678, 794)
        v = vai(q, 635, 697) - vai(q, 762, 814)
        o.location = _carga_v3baia2(q)
        o.rotation_euler = (.025 * v * math.sin(q * .10),
                            .034 * v * math.sin(q * .083),
                            gr(28 - 19 * u))
        reflexo.rotation_euler.z = .075 * v * math.sin(q * .117)

    cada(_move_concha_v3baia2)
    braco(p, 7, lambda q: _carga_v3baia2(q) + Vector((-.134, .054, .083)),
          576, 804, sobra=.19)
    braco(s, 0, lambda q: _carga_v3baia2(q) + Vector((
        .143 + .11 * (1 - vai(q, 795, 839)),
        .043 + .14 * (1 - vai(q, 789, 833)),
        .085 + .09 * (1 - vai(q, 797, 843)))),
          767, D + 30, sobra=.19)
    return o


def _conta_v3baia2(p):
    M = liso('sulco_conta_v3baia2', (.105, .061, .032), (.22, .135, .069), .93, 48)
    B = liso('areia_conta_v3baia2', (.52, .38, .22), (.74, .58, .36), .86, 56)
    segmentos = [
        (-.105, -.392, .115, -.392, 1, 1),
        (.034, -.322, .115, -.392, 1, 1),
        (.034, -.462, .115, -.392, 1, 1),
        (.216, -.496, .236, -.294, 1, 1),
        (.317, -.496, .337, -.294, 1, 1),
        (.418, -.496, .438, -.294, 111, 150)
    ]
    V, F, T, partes = [], [], [], []
    for x, y, X, Y, a, b in segmentos:
        L = math.hypot(X - x, Y - y)
        nx, ny = -(Y - y) / L, (X - x) / L
        n = len(V)
        for i in range(29):
            u = i / 28
            cx = mix(x, X, u)
            cy = mix(y, Y, u)
            irregular = .0016 * math.sin(17 * u + x * 31)
            w = .72 + .28 * math.sin(math.pi * u) ** .45
            for d, h in ((-.024, .002), (-.016, .009), (-.012, .005),
                         (0, .0038), (.012, .005), (.016, .009), (.024, .002)):
                px = cx + nx * (d * w + irregular)
                py = cy + ny * (d * w + irregular)
                V.append((px, py, alt(px, py) + h))
                T.append(-20 if a == b else mix(a, b, u))
        for i in range(28):
            for j in range(6):
                k = n + 7 * i + j
                F.append((k, k + 7, k + 8, k + 1))
                partes.append(0 if j in (2, 3) else 1)
    o = malha_('conta_na_areia', V, F, M)
    o.data.materials.append(B)
    for face, parte in zip(o.data.polygons, partes):
        face.material_index = parte
    C = np.array(V, dtype=np.float32)
    Z = C[:, 2].copy()
    T = np.array(T, dtype=np.float32)

    def _grava_v3baia2(q):
        C[:, 2] = Z - .024 * (1 - np.clip((q - T + 2) / 4, 0, 1))
        o.data.vertices.foreach_set('co', C.ravel())
        o.data.update()

    cada(_grava_v3baia2)
    _risco_baia1(p, 0, -.384, -.392, .202, 1.65, 32, 104, 128, giro=32)

    def _aponta_v3baia2(q):
        u = vai(q, 111, 150)
        v = vai(q, 151, 193)
        t = vai(q, 208, 261)
        return _ponto_baia(
            mix(mix(.418, .438, u), -.035, v) - .14 * t,
            mix(mix(-.496, -.294, u), -.105, v) + .13 * t,
            .016 + .16 * (1 - vai(q, 83, 111))
            + .275 * v - .14 * t + .065 * math.sin(math.pi * vai(q, 263, 321)))

    braco(p, 7, _aponta_v3baia2, 57, 310, sobra=.18)


def _mastiga_v3baia2(z):
    bpy.context.view_layer.update()
    arm = z.arm
    osso = arm.data.bones['cabeca']
    inversa = osso.matrix_local.inverted()
    A = arm.matrix_world.inverted_safe()
    blocos = []
    cabeca = []
    for o in z.mal:
        if o.type != 'MESH' or o.name.lower().startswith(('pena', 'garra')):
            continue
        if not len(o.data.vertices):
            continue
        co = np.empty(len(o.data.vertices) * 3, dtype=np.float32)
        o.data.vertices.foreach_set('co', co)
        co = co.reshape((-1, 3))
        R = np.array([list(linha) for linha in A @ o.matrix_world], dtype=np.float64)
        co = co @ R[:3, :3].T + R[:3, 3]
        blocos.append(co)
        grupos = {g.index for g in o.vertex_groups
                  if any(k in g.name.lower() for k in ('cabeca', 'bico', 'mandib', 'maxil'))}
        if grupos:
            ids = [v.index for v in o.data.vertices
                   if any(g.group in grupos and g.weight > .42 for g in v.groups)]
            if ids:
                cabeca.append(co[ids])

    corpo = np.concatenate(blocos, axis=0)
    fundo = float(np.min(corpo[:, 2]))
    topo_ = float(np.max(corpo[:, 2]))
    H = max(.001, topo_ - fundo)
    cranio = corpo[corpo[:, 2] > topo_ - .245 * H]
    if cabeca:
        selecionados = np.concatenate(cabeca, axis=0)
        altos = selecionados[selecionados[:, 2] > topo_ - .32 * H]
        if len(altos) > 12:
            cranio = altos
    centro = np.median(cranio[:, :2], axis=0)
    candidatos = []
    for eixo in (0, 1):
        for sinal in (-1, 1):
            v = np.zeros(3)
            v[eixo] = sinal
            transversal = np.array((-v[1], v[0], 0.))
            proj = (cranio[:, :2] - centro) @ v[:2]
            lat = (cranio[:, :2] - centro) @ transversal[:2]
            faixa = np.abs(lat) < .068 * H
            if np.any(faixa):
                alcance = float(np.max(proj[faixa]))
                candidatos.append((alcance, eixo, sinal))
    _, eixo, sinal = max(candidatos)
    direcao = np.zeros(3)
    direcao[eixo] = sinal
    lateral = np.array((-direcao[1], direcao[0], 0.))
    altos = corpo[corpo[:, 2] > topo_ - .31 * H]
    faixa = np.abs((altos[:, :2] - centro) @ lateral[:2]) < .067 * H
    altos = altos[faixa]
    proj = altos @ direcao
    extremo = float(np.max(proj))
    ponta = np.mean(altos[proj > extremo - .006 * H], axis=0)
    ponta += direcao * (extremo - float(ponta @ direcao))
    secao = altos[(proj > extremo - .071 * H) & (proj < extremo - .043 * H)]
    if len(secao):
        secao = secao[np.abs(secao[:, 2] - ponta[2]) < .055 * H]
    baixo = float(np.min(secao[:, 2])) if len(secao) else ponta[2] - .018 * H
    caimento = max(.008 * H, min(.034 * H, ponta[2] - baixo))
    ponta = Vector(tuple(float(v) for v in ponta))
    frente = Vector(tuple(float(v) for v in direcao))
    lado = Vector(tuple(float(v) for v in lateral))
    cima = Vector((0, 0, 1))
    raiz = ponta - frente * (.145 * H) - cima * (caimento * 1.18)
    ponta -= cima * (.005 * H)

    M = liso('mandibula_v3baia2', (.025, .019, .013), (.115, .075, .036), .34, 38, .03, .22)
    interior = liso('boca_v3baia2', (.20, .045, .023), (.48, .16, .065), .40, 35, 0, .24)
    N, K = 16, 18
    F = []
    for i in range(K):
        for j in range(N):
            a = i * N + j
            b = i * N + (j + 1) % N
            F.append((a, b, b + N, a + N))
    F.extend([tuple(range(N))[::-1], tuple(K * N + j for j in range(N))])
    mandibula = malha_('bico_inferior', [(0, 0, 0)] * ((K + 1) * N), F, M)
    mandibula.data.materials.append(interior)
    for i, face in enumerate(mandibula.data.polygons):
        if i < K * N and 0 <= i % N < N // 2:
            face.material_index = 1

    comprimento = .315
    peixe_ = peixe(0, 0, comprimento, solto=True)
    peixe_.rotation_mode = 'QUATERNION'
    g = random.Random(731)
    for sinal in (-1, 1):
        olho = malha_('olho_peixe', *_bola(.009, 9, g),
                      liso('olho_peixe_v3baia2', (.008, .009, .008), (.035, .038, .028), .13, 26, 0, .65))
        olho.parent = peixe_
        olho.location = (-.325 * comprimento, sinal * .060 * comprimento, .036 * comprimento)
        olho.scale = (1, .55, 1)

    def _morde_v3baia2(q):
        abertura = .32
        for a, b, c, intensidade in ((4, 29, 50, .34), (64, 89, 113, .48),
                                      (133, 162, 181, .59), (182, 205, 222, .94),
                                      (226, 248, 265, .84), (268, 291, 308, .97),
                                      (310, 329, 348, .66)):
            abertura += intensidade * (vai(q, a, b) - vai(q, b, c))
        abertura = min(1, abertura)
        m = arm.matrix_world @ arm.pose.bones['cabeca'].matrix @ inversa
        R = m.to_3x3()
        fw = (R @ frente).normalized()
        sd = (R @ lado).normalized()
        up = (R @ cima).normalized()
        escala = max(.001, (R @ cima).length * H)
        origem = m @ raiz
        fim = m @ ponta
        folga = escala * (.018 + .064 * abertura)
        fim_baixo = fim - up * folga - fw * (.008 * escala * abertura)
        V = []
        for i in range(K + 1):
            u = i / K
            centro_ = origem.lerp(fim_baixo, u)
            centro_ -= up * (.006 * escala * math.sin(math.pi * u))
            largura = escala * (.034 * (1 - u) ** .73 + .003)
            espessura = escala * (.012 * (1 - u) ** .72 + .0026)
            for j in range(N):
                w = 2 * math.pi * j / N
                h = math.sin(w)
                V.append(tuple(centro_ + sd * (largura * math.cos(w))
                               + up * (espessura * h * (.26 if h > 0 else 1))))
        mandibula.data.vertices.foreach_set('co', np.array(V, dtype=np.float32).ravel())
        mandibula.data.update()
        mordida = fim.lerp(fim_baixo, .49) - fw * (.026 * escala)
        avanco = .038 + .017 * vai(q, 195, 223) + .015 * vai(q, 268, 306)
        angulo = gr(-35 + 5 * math.sin(q * .084) + 6 * abertura)
        eixo_x = (fw * math.cos(angulo) + sd * math.sin(angulo)
                  - up * (.20 + .20 * abertura)).normalized()
        eixo_y = up.cross(eixo_x).normalized()
        eixo_z = eixo_x.cross(eixo_y).normalized()
        peixe_.location = mordida + eixo_x * (.095 - avanco)
        peixe_.rotation_quaternion = Matrix((eixo_x, eixo_y, eixo_z)).transposed().to_quaternion()
        peixe_.scale = (1, .89, .57 + .33 * abertura)

    PRESOS.append(_morde_v3baia2)


def p_05c():
    lugar('baia', 'turvo',
          furos=[(-1.21, -.32, .48, .22), (1.31, -.32, .4, .19)],
          livre=_livre_baia, pedras=24, sem=19)

    p = polvo(-.10, .08, 270, .91, passo=69, alto=.125,
              rota=[(1, -.43, .82, 294), (49, -.32, .565, 294),
                    (97, -.21, .31, 294), (141, -.10, .08, 294),
                    (178, -.10, .08, 318), (224, -.10, .08, 294),
                    (276, -.10, .08, 244), (323, -.10, .08, 222),
                    (373, -.10, .08, 265), (419, -.10, .08, 307),
                    (468, -.10, .08, 328), (519, -.10, .08, 287),
                    (562, -.10, .08, 269), (611, -.10, .08, 277),
                    (651, -.10, .08, 287), (693, -.10, .08, 315),
                    (727, .07, .025, 331), (757, .215, -.02, 335),
                    (798, .215, -.02, 318), (840, .215, -.02, 344),
                    (D, .215, -.02, 325)])

    r = polvo(-1.52, .83, 295, .74, palido=.46, passo=91, alto=.078,
              rota=[(1, -1.61, .84, 281), (54, -1.55, .54, 281),
                    (91, -1.51, .34, 281), (143, -1.51, .34, 308),
                    (198, -1.51, .34, 337), (252, -1.51, .34, 301),
                    (301, -1.51, .34, 277), (352, -1.51, .34, 303),
                    (408, -1.51, .34, 334), (473, -1.51, .34, 310),
                    (529, -1.51, .34, 281), (592, -1.51, .34, 318),
                    (653, -1.51, .34, 343), (712, -1.51, .34, 317),
                    (768, -1.51, .34, 293), (824, -1.51, .34, 328),
                    (D, -1.51, .34, 305)])

    s = polvo(1.48, .79, 242, .78, palido=.68, passo=94, alto=.073,
              rota=[(1, 1.48, .79, 242), (57, 1.48, .79, 221),
                    (115, 1.48, .79, 249), (159, 1.48, .79, 232),
                    (201, 1.33, .60, 232), (249, 1.16, .38, 232),
                    (287, 1.16, .38, 205), (331, 1.16, .38, 222),
                    (374, 1.16, .38, 246), (424, 1.16, .38, 218),
                    (478, 1.16, .38, 202), (531, 1.16, .38, 238),
                    (582, 1.16, .38, 258), (636, 1.16, .38, 235),
                    (692, 1.16, .38, 213), (746, 1.16, .38, 242),
                    (790, 1.16, .38, 277), (820, 1.185, .225, 279),
                    (853, 1.185, .225, 243), (D, 1.185, .225, 227)])

    estado(r, 'doente', 1, D + 90, .74)
    estado(s, 'doente', 1, D + 90, .94)
    estado(s, 'caido', 379, 483, .57)
    estado(p, 'medo', 352, 506, .40)
    r.frio = .27
    s.frio = .48
    cada(lambda q: setattr(s, 'frio', .48 - .22 * vai(q, 821, 866)))

    braco(r, 0, lambda q: _ponto_baia(
        -1.33 + .12 * vai(q, 94, 151), -.116,
        .024 + .09 * (vai(q, 84, 124) - vai(q, 157, 203))),
          38, 213, sobra=.19)
    braco(r, 7, lambda q: _ponto_baia(
        -1.03 + .085 * vai(q, 282, 329), .21,
        .064 + .134 * (vai(q, 248, 295) - vai(q, 337, 386))),
          216, 403, sobra=.20)
    braco(r, 2, _ponto_baia(-1.68, .025, .022), 418, 748, sobra=.19)

    braco(p, 0, lambda q: _ponto_baia(
        mix(-.46, -.847, vai(q, 199, 270)) + .24 * vai(q, 322, 375),
        mix(-.12, -.238, vai(q, 186, 258)),
        .048 + .166 * (vai(q, 161, 218) - vai(q, 272, 317))
        + .13 * (vai(q, 321, 355) - vai(q, 388, 428))),
          122, 424, sobra=.20)
    braco(p, 6, lambda q: _ponto_baia(
        .32 + .19 * vai(q, 184, 239) - .17 * vai(q, 344, 387),
        .043 + .088 * vai(q, 188, 234),
        .055 + .225 * (vai(q, 152, 204) - vai(q, 260, 311))
        + .18 * (vai(q, 317, 353) - vai(q, 370, 417))),
          142, 437, sobra=.19)
    braco(p, 1, lambda q: _ponto_baia(
        -.45 + .16 * vai(q, 472, 532), -.205,
        .035 + .225 * (vai(q, 425, 468) - vai(q, 501, 554))),
          397, 565, sobra=.22)

    braco(s, 7, lambda q: _ponto_baia(
        .97 - .32 * vai(q, 195, 261) + .19 * vai(q, 349, 390),
        .19 - .10 * vai(q, 217, 274),
        .044 + .179 * (vai(q, 190, 242) - vai(q, 317, 367))),
          152, 365, sobra=.20)
    braco(s, 1, lambda q: _ponto_baia(
        1.045 + .126 * vai(q, 366, 419), -.048,
        .025 + .104 * (vai(q, 305, 345) - vai(q, 361, 395))),
          274, 643, sobra=.19)

    tigela = _concha_v3baia2(p, s)
    facho('claude', p, 42, D + 75, forte=1.48, raio=.84)
    luz((1, .79, .53), -.36, -.83, 1.46,
        lambda q: 16 + 42 * vai(q, 50, 116)
        + 46 * (vai(q, 552, 631) - vai(q, 799, 864)),
        1.14, (.08, -.28, .12))

    p.olhe = [(1, (-.10, .08, .08)), (49, r), (92, s),
              (136, (-.10, -.12, 1.85)), (172, s),
              (216, (.51, .11, .21)), (253, (-1.21, -.32, .025)),
              (301, r), (348, s), (387, (1.16, .38, .10)),
              (436, (1.31, -.32, .025)), (478, r), (516, s),
              (557, (-.10, -.20, 1.95)), (604, (-.04, -.49, .10)),
              (655, (-.04, -.49, .18)), (699, (.013, -.51, .24)),
              (740, (.47, -.47, .22)), (784, (.75, -.30, .16)),
              (824, s), (858, (.76, -.29, .075))]
    r.olhe = [(1, (-1.21, -.32, .02)), (76, p), (134, s),
              (192, p), (255, (-1.21, -.32, .02)), (306, p),
              (357, s), (406, (1.16, .38, .09)), (461, p),
              (527, s), (584, p), (639, (-.04, -.49, .1)),
              (696, p), (753, (.58, -.39, .15)), (812, s),
              (862, (.76, -.29, .08))]
    s.olhe = [(1, (1.31, -.32, .02)), (70, p), (127, r),
              (167, p), (212, (.47, .12, .20)), (263, p),
              (312, (-1.21, -.32, .025)), (354, p),
              (392, (1.31, -.32, .02)), (438, p),
              (488, r), (535, p), (591, (-.04, -.49, .10)),
              (646, p), (704, (.12, -.5, .21)),
              (757, (.59, -.38, .19)), (798, (.76, -.29, .09)),
              (836, p), (858, (.76, -.29, .07))]

    p.susto = [116, 354, 402]
    p.sacode = [151, 321, 504, 589, 829]
    r.susto = [94, 277, 398]
    r.sacode = [178, 332, 491, 678, 846]
    s.susto = [193, 342, 378, 615]
    s.sacode = [86, 237, 460, 559, 809]

    tomba(p, [(1, 0), (51, -4), (108, 1), (151, -5),
              (201, 5), (252, 0), (301, -8), (348, 4),
              (379, 1), (408, -7), (463, -2), (511, 4),
              (559, -4), (611, 2), (657, 7), (697, 10),
              (749, 5), (790, 9), (826, 1), (D, -3)])
    tomba(s, [(1, 4), (61, 9), (118, 4), (172, 8),
              (223, 12), (265, 5), (317, 10), (359, 6),
              (379, 22), (403, 25), (447, 17), (491, 8),
              (542, 13), (598, 5), (648, 10), (708, 6),
              (762, 11), (806, 5), (842, 14), (D, 8)])
    tomba(r, [(1, -3), (81, -8), (149, -3), (223, -7),
              (296, -11), (366, -4), (409, -10), (474, -5),
              (543, -8), (615, -2), (688, -7), (764, -3),
              (831, -8), (D, -4)])

    cena(1, 157, [p, r, s], 'aberto', mundo=_lado_baia0(250, 283),
         altura=1.92, lente=53, deriva=9, aproxima=.24, desloc=0, f=7.1)
    cena(158, 331, (-.105, .005, .302, .99), 'busto',
         mundo=262, altura=.64, lente=82, deriva=13,
         aproxima=.075, desloc=0, f=7.1)
    cena(332, 535, (.615, .195, .245, .91), 'inteiro',
         mundo=297, altura=1.31, lente=71, deriva=-12,
         aproxima=.15, desloc=0, f=8)
    cena(536, 698, (-.075, -.109, .285, .98), 'busto',
         mundo=235, altura=.54, lente=87, deriva=12,
         aproxima=.065, desloc=0, f=7.1)
    cena(699, D, (.591, -.275, .155, .72), 'inteiro',
         mundo=274, altura=1.91, lente=76, deriva=-13,
         aproxima=.20, desloc=0, f=9)


def p_08e():
    lugar('praia', 'tarde', livre=_livre_baia, pedras=23, sem=16)
    vulcao()
    abrigo(-1.19, 1.15, .64, 299, 'barro', False)
    abrigo(-2.55, 1.48, .59, 306, 'barro', False)

    morador = caranguejo(-1.19, -.025, 270, .65, clara=True,
                         rota=[(1, -1.46, -.025, 270),
                               (57, -1.19, -.025, 270),
                               (99, -1.19, -.025, 301),
                               (147, -1.19, -.025, 270),
                               (195, -.957, -.025, 270),
                               (247, -.704, -.025, 270),
                               (291, -.49, -.025, 270),
                               (322, -.49, -.025, 307),
                               (366, -.49, -.025, 338),
                               (413, -.49, -.025, 313),
                               (451, -.49, -.025, 270),
                               (D, -.816, -.025, 270)],
                         faz=[('vira', 79, .84), ('larga', 270, .96),
                              ('vira', 368, .78)])
    vizinho = caranguejo(-2.55, .397, 270, .66, clara=True,
                         rota=[(1, -2.82, .397, 270),
                               (55, -2.553, .397, 270),
                               (97, -2.553, .397, 293),
                               (148, -2.553, .397, 270),
                               (199, -2.553, .397, 270),
                               (254, -2.281, .397, 270),
                               (309, -2.009, .397, 270),
                               (351, -2.009, .397, 306),
                               (397, -2.009, .397, 327),
                               (442, -2.009, .397, 270),
                               (D, -2.386, .397, 270)],
                         faz=[('larga', 43, .83), ('vira', 173, .75),
                              ('larga', 314, .87), ('vira', 415, .74)])

    multidao('caranguejo', [
        (-4.15, .55, 304), (-3.52, -.12, 313),
        (-4.11, 1.77, 293), (-3.68, 2.71, 303),
        (-2.74, 2.82, 281), (-1.85, 2.69, 265),
        (-.94, 2.75, 248), (-.07, 2.59, 261),
        (.79, 2.88, 242), (1.66, 2.67, 231),
        (2.52, 3.02, 246), (3.36, 2.72, 221)
    ], esc=.59, moldes=3, clara=True)

    p = polvo(.79, -.04, 213, .93, palido=.97, passo=66, alto=.135,
              tom=(1., .985, .945),
              rota=[(1, 1.71, -.69, 166),
                    (56, 1.401, -.613, 166),
                    (111, 1.092, -.536, 166),
                    (165, .788, -.46, 166),
                    (215, .507, -.39, 166),
                    (257, .507, -.39, 151),
                    (294, .507, -.39, 174),
                    (332, .507, -.39, 192),
                    (373, .507, -.39, 163),
                    (409, .507, -.39, 139),
                    (446, .507, -.39, 190),
                    (477, .507, -.39, 254),
                    (D, .592, -.619, 290)])

    braco(p, 7, lambda q: _ponto_baia(
        mix(.79, .048, vai(q, 94, 210)) + .15 * vai(q, 276, 325),
        mix(-.78, -.66, vai(q, 119, 202)),
        .046 + .225 * (vai(q, 72, 131) - vai(q, 239, 293))),
          53, 316, sobra=.22)
    braco(p, 0, lambda q: _ponto_baia(
        .19 - .115 * vai(q, 224, 271) + .23 * vai(q, 368, 419),
        -.105 + .129 * vai(q, 230, 277) - .215 * vai(q, 355, 421),
        .033 + .125 * (vai(q, 206, 259) - vai(q, 343, 391))),
          172, 423, sobra=.21)

    p.olhe = [(1, (.85, -.84, .03)), (47, (.76, -.69, .17)),
              (93, (.56, -.73, .23)), (136, (-1.19, 1.15, .42)),
              (181, morador), (228, (-.72, -.025, .12)),
              (273, morador), (311, vizinho),
              (356, (-2.55, 1.48, .32)), (391, morador),
              (432, (-1.19, 1.15, .26)), (467, (.43, -.88, .03)),
              (501, (.87, -1.27, .07))]
    morador.olhe = [(1, (-1.19, 1.15, .15)), (56, vizinho),
                    (111, (1.09, -.53, .24)), (148, p),
                    (194, (.23, -.64, .17)), (243, p),
                    (289, (.08, .02, .12)), (332, p),
                    (376, vizinho), (420, p), (465, (.51, -.39, .09)),
                    (501, vizinho)]
    vizinho.olhe = [(1, (-2.55, 1.48, .20)), (63, morador),
                    (122, p), (173, morador), (216, p),
                    (265, morador), (311, p), (353, morador),
                    (399, p), (445, (-2.55, 1.48, .14)),
                    (491, morador)]
    p.sacode = [76, 164, 325, 454]
    p.susto = [294, 391]
    morador.sacode = [102, 189, 346, 475]
    morador.susto = [151, 245]
    vizinho.sacode = [77, 215, 337, 438]
    vizinho.susto = [174, 296]
    p.vida = 1.17
    morador.vida = .92
    vizinho.vida = .86
    estado(p, 'medo', 294, 405, .42)

    tomba(p, [(1, -2), (54, -5), (102, 3), (145, -4),
              (189, 1), (229, -5), (270, 1), (294, -11),
              (326, -6), (362, 1), (391, 7), (421, 3),
              (455, -5), (489, -2), (D, 1)])
    tomba(morador, [(1, 0), (74, -3), (128, 1), (178, -4),
                     (234, 1), (275, -7), (303, 2), (353, -3),
                     (397, 4), (449, 0), (D, -2)])
    tomba(vizinho, [(1, 1), (69, -3), (132, 0), (193, 5),
                     (252, 1), (309, -5), (344, 2), (411, -3),
                     (470, 2), (D, 0)])

    luz((1., .925, .785), .15, .45, 2.65,
        lambda q: 142 + 58 * (vai(q, 23, 83) - vai(q, 159, 233)),
        1.65, (1.02, -.49, .23))
    luz((1., .955, .89), 1.85, -1.72, 1.62,
        lambda q: 49 + 29 * (vai(q, 31, 95) - vai(q, 181, 244)),
        2.15, (.76, -.42, .26))

    cena(1, 174, p, 'inteiro', mundo=219, altura=.47,
         lente=69, deriva=12, aproxima=.075, desloc=.035, f=7.1)
    cena(175, 345, (-1.748, .635, .237, 1.39), 'inteiro',
         mundo=263, altura=1.47, lente=65, deriva=9,
         aproxima=.10, desloc=0, f=9)
    cena(346, D, (-.925, .395, .31, 1.11), 'aberto',
         mundo=282, altura=1.04, lente=55, deriva=-11,
         aproxima=-.12, desloc=0, f=9)


def p_10c():
    lugar('praia', mar=True, livre=_livre_baia, pedras=22, sem=12)
    vulcao()

    p = polvo(-.59, .136, 311, .84, palido=.9, passo=72, alto=.11,
              rota=[(1, -.69, .205, 325),
                    (24, -.59, .136, 325),
                    (63, -.59, .136, 291),
                    (104, -.59, .136, 316),
                    (146, -.59, .136, 336),
                    (183, -.59, .136, 356),
                    (224, -.59, .136, 337),
                    (267, -.59, .136, 352),
                    (302, -.59, .136, 320),
                    (D, -.59, .136, 340)])
    z = pinguim(.62, .16, 227, 1.19,
                rota=[(1, .72, .305, 235),
                      (26, .62, .16, 235),
                      (68, .62, .16, 216),
                      (109, .62, .16, 231),
                      (151, .62, .16, 211),
                      (189, .62, .16, 229),
                      (226, .62, .16, 246),
                      (261, .62, .16, 225),
                      (303, .62, .16, 242),
                      (D, .62, .16, 224)])
    garra(z)
    z.fecha = lambda q: .31 + .21 * (vai(q, 151, 193) - vai(q, 247, 289))
    poe_asa(z, lambda q: .055 + .065 * (vai(q, 96, 152) - vai(q, 176, 216))
            + .045 * (vai(q, 254, 282) - vai(q, 299, 333)),
            lambda q: -.08 + .045 * math.sin(q * .052))

    _conta_v3baia2(p)
    _mastiga_v3baia2(z)
    _inclina_baia1(z, [(12, 42, 72, 12), (77, 105, 135, 15),
                       (137, 160, 185, 10), (186, 205, 224, -6),
                       (227, 248, 266, 7), (270, 291, 309, -5),
                       (311, 328, 346, 7)])

    braco(p, 2, lambda q: _ponto_baia(
        -.867 + .09 * vai(q, 212, 271),
        -.117 + .155 * vai(q, 224, 277),
        .025 + .085 * (vai(q, 171, 210) - vai(q, 247, 292))),
          118, 309, sobra=.21)

    p.olhe = [(1, (-.384, -.392, .02)),
              (42, (-.45, -.425, .02)), (81, (-.29, -.32, .02)),
              (108, (.418, -.496, .015)), (143, (.438, -.294, .02)),
              (174, z), (211, (.46, -.045, .68)),
              (249, z), (283, (.44, -.07, .65)),
              (312, (-.384, -.392, .02)), (337, z)]
    z.olhe = [(1, p), (38, (-.384, -.392, .02)),
              (79, (-.25, -.39, .03)), (115, (.418, -.496, .02)),
              (151, p), (188, (.22, -.36, .42)),
              (222, (1.48, -1.48, .72)), (254, p),
              (285, (1.62, -1.35, .69)), (316, (.32, -.39, .025)),
              (338, p)]
    p.susto = [224]
    p.sacode = [119, 271]
    z.sacode = [72, 181, 303]
    z.susto = [164]
    p.vida = 1.09
    z.vida = .84
    tomba(p, [(1, -2), (38, -6), (77, 2), (106, -3),
              (142, 7), (169, 3), (196, -5), (224, -9),
              (254, -3), (283, 5), (315, 1), (D, -3)])

    multidao('pinguim', [
        (-4.48, 1.18, 32), (-3.86, 1.64, 58),
        (-3.23, 1.23, 24), (-2.65, 1.86, 72),
        (-2.12, 1.38, 104), (2.27, 1.68, 94),
        (2.91, 1.24, 133), (3.49, 1.73, 117),
        (4.03, 1.05, 148), (4.47, 1.86, 78)
    ], esc=.86)

    cena(1, 171, (-.015, -.122, .17, 1.08), 'inteiro',
         mundo=274, altura=2.85, lente=62, deriva=-12,
         aproxima=.14, desloc=0, f=10)
    cena(172, D, (.302, .077, .578, 1.078), 'busto',
         mundo=308, altura=.89, lente=86, deriva=8,
         aproxima=.10, desloc=0, f=8)

# --- redirigido na 3 (baia0)
def _pele_v3baia0(p, pulso=None, gordura=False, gotas=False):
    bpy.context.view_layer.update()
    partes = []
    inversa = p.eixo.matrix_world.inverted_safe()
    materiais = {}
    for o in p.b.mal:
        if o.type != 'MESH' or not len(o.data.vertices):
            continue
        if not getattr(p, 'estados', None):
            o.data = o.data.copy()
        for i, m in enumerate(o.data.materials):
            if not m or not m.use_nodes:
                continue
            if not getattr(p, 'estados', None):
                if m not in materiais:
                    materiais[m] = m.copy()
                o.data.materials[i] = materiais[m]
            mt = o.data.materials[i]
            if mt.get('pele_v3baia0', False):
                continue
            mt['pele_v3baia0'] = True
            nt = mt.node_tree
            bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not bs:
                continue
            for chave, valor in (
                ('Coat Weight', .82 if gotas else .42),
                ('Coat Roughness', .075 if gotas else .16),
                ('Coat IOR', 1.34)
            ):
                if chave in bs.inputs:
                    bs.inputs[chave].default_value = valor
            if gotas:
                r = bs.inputs['Roughness']
                for link in list(r.links):
                    nt.links.remove(link)
                r.default_value = .205
                coord = no(nt, 'ShaderNodeTexCoord')
                gota = no(nt, 'ShaderNodeTexVoronoi')
                gota.inputs['Scale'].default_value = 31
                nt.links.new(coord.outputs['Generated'], gota.inputs['Vector'])
                relevo = faixa_(nt, gota.outputs['Distance'], .155, .035)
                bp = no(nt, 'ShaderNodeBump')
                bp.inputs['Strength'].default_value = .38
                bp.inputs['Distance'].default_value = .009
                nt.links.new(relevo, bp.inputs['Height'])
                normal = bs.inputs['Normal']
                if normal.links:
                    nt.links.new(normal.links[0].from_socket, bp.inputs['Normal'])
                nt.links.new(bp.outputs['Normal'], normal)
                if 'Coat Normal' in bs.inputs:
                    nt.links.new(bp.outputs['Normal'], bs.inputs['Coat Normal'])
        mat = inversa @ o.matrix_world
        pontos = [mat @ v.co for v in o.data.vertices]
        partes.append((o, mat, pontos))
        if len(pontos) > 160:
            suave_ = o.modifiers.new('suaviza_pele', 'SMOOTH')
            suave_.factor = .32
            suave_.iterations = 3
            if len(pontos) < 85000:
                sub = o.modifiers.new('continuidade_pele', 'SUBSURF')
                sub.levels = 1
                sub.render_levels = 1
    if not partes or pulso is None:
        return
    todos = [v for o, m, pts in partes for v in pts]
    baixo = min(v.z for v in todos)
    alto = max(v.z for v in todos)
    h = max(.0001, alto - baixo)
    topo_ = [v for v in todos if v.z > baixo + .66 * h]
    cx = .5 * (min(v.x for v in topo_) + max(v.x for v in topo_))
    cy = .5 * (min(v.y for v in topo_) + max(v.y for v in topo_))
    chaves = []
    for o, mat, pts in partes:
        if max(v.z for v in pts) < baixo + .20 * h:
            continue
        if not o.data.shape_keys:
            o.shape_key_add(name='Base', from_mix=False)
        sk = o.shape_key_add(name='Manto_v3baia0', from_mix=False)
        sk.slider_min = -.55
        sk.slider_max = 1.35
        inv = mat.inverted_safe()
        for i, v in enumerate(pts):
            u = s01((v.z - baixo) / h)
            peso = suave(s01((u - .21) / .39))
            if gordura:
                largura = peso * (.52 - .17 * suave(s01((u - .75) / .25)))
                dz = h * peso * (.075 + .025 * u)
            else:
                largura = .13 * peso
                dz = h * .205 * peso * (.48 + .52 * u)
            sk.data[i].co = inv @ Vector((
                cx + (v.x - cx) * (1 + largura),
                cy + (v.y - cy) * (1 + largura),
                v.z + dz
            ))
        chaves.append(sk)

    def _respira_v3baia0(q):
        k = max(-.55, min(1.35, pulso(q)))
        for sk in chaves:
            sk.value = k

    cada(_respira_v3baia0)


def _ventosas_v3baia0(esc):
    mt = liso('ventosa_interior', (.54, .28, .21), (.89, .63, .48),
              .28, 37, 0, .38)
    dentro = liso('ventosa_fundo', (.25, .095, .072), (.46, .21, .15),
                  .33, 32, 0, .22)
    copos = []
    for i, r in enumerate((.025, .021, .017)):
        r *= esc
        n = 20
        perfil = ((.95, -.25), (1, .07), (.87, .30),
                  (.66, .38), (.50, .19), (.40, -.035), (.05, -.13))
        V = [(r * a * math.cos(6.2832 * j / n),
              r * a * math.sin(6.2832 * j / n), r * h)
             for a, h in perfil for j in range(n)]
        F = [(k * n + j, k * n + (j + 1) % n,
              (k + 1) * n + (j + 1) % n, (k + 1) * n + j)
             for k in range(len(perfil) - 1) for j in range(n)]
        F.append(tuple((len(perfil) - 1) * n + j for j in range(n)))
        o = malha_('ventosa', V, F, mt)
        o.data.materials.append(dentro)
        for pol in o.data.polygons:
            if pol.index >= 4 * n:
                pol.material_index = 1
        copos.append((o, r))
    return copos


def _braco_v3baia0(p, k, alvo=None, a=1, b=10 ** 9, cede=None,
                    levanta=.035, ventosas=False):
    guia = None
    if alvo is not None:
        braco(p, k, alvo, a, b, sobra=.22)
        guia = p.extra[k]
    copos = _ventosas_v3baia0(p.esc) if ventosas else []

    def _curva_v3baia0(q, s, R0, d, T):
        e = s.esc
        direcao = Vector((d.x, d.y, 0))
        if direcao.length < .00001:
            direcao = Vector((1, 0, 0))
        direcao.normalize()
        lateral = Vector((-direcao.y, direcao.x, 0))
        queda = cede(q) if cede else 0
        comprimento = min(.61 * e, max(.32 * e, .87 * T))
        comprimento *= .88 + .12 * queda
        fim = R0 + direcao * comprimento
        fim += lateral * (.046 * e * math.sin(k * 2.4 + q * .028))
        fim.z = alt(fim.x, fim.y) + .021 * e
        w = 0
        if guia:
            w = vai(q, a, a + 50) * (1 - vai(q, b, b + 50))
            guiado = guia(q, s, R0, d, T)[24]
            apoio = R0 + d * (.55 * e)
            apoio.z = alt(apoio.x, apoio.y) + .03
            fim += guiado - apoio
        delta = fim - R0
        dist = math.hypot(delta.x, delta.y)
        tangente = Vector((delta.x, delta.y, 0))
        if tangente.length > .00001:
            tangente.normalize()
        else:
            tangente = direcao.copy()
        normal = Vector((-tangente.y, tangente.x, 0))
        sobra = max(0, T - delta.length)
        curva = min(.085 * e, .28 * sobra + .016 * e)
        curva *= 1 if k in (0, 2, 4, 6) else -1
        P1 = R0 + direcao * (.26 * dist)
        P2 = fim - tangente * (.29 * dist)
        P2 += normal * curva
        pts = []
        for j in range(65):
            u = j / 64
            v = 1 - u
            pt = R0 * (v ** 3) + P1 * (3 * v * v * u)
            pt += P2 * (3 * v * u * u) + fim * (u ** 3)
            pt += normal * (curva * .49 * math.sin(2 * math.pi * u)
                            * math.sin(math.pi * u))
            solo = alt(pt.x, pt.y)
            repouso = solo + e * (.021 + .027 * (1 - u))
            raiz = R0.z + (repouso - R0.z) * suave(s01(u / .63))
            sustentacao = levanta * e * (1 - .86 * queda)
            raiz += sustentacao * math.sin(math.pi * u) ** 2
            contato = mix(R0.z, fim.z, 1 - (1 - u) ** 3)
            contato += levanta * e * math.sin(math.pi * u)
            pt.z = max(solo + .012 * e, mix(raiz, contato, w))
            if j == 0:
                pt = R0.copy()
            elif j == 64:
                pt = fim.copy()
                pt.z = max(pt.z, solo + .012 * e)
            pts.append(pt)
        for i, (o, r) in enumerate(copos):
            j = 49 + 6 * i
            eixo = (pts[j + 1] - pts[j - 1]).normalized()
            face = Vector((0, -.91, .42))
            face -= eixo * face.dot(eixo)
            if face.length < .01:
                face = Vector((0, 0, 1))
            face.normalize()
            o.location = pts[j] + face * (r * .69)
            o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = face.to_track_quat('Z', 'Y')
        return pts

    p.extra[k] = _curva_v3baia0


def _poca_v3baia0(p, k, x, y, rx, ry, a, b, sentido):
    agua = liso('agua_desenhada', (.095, .32, .35), (.35, .61, .60),
                .105, 18, 0, .72)
    borda = liso('areia_molhada', (.11, .085, .065), (.25, .20, .15),
                 .28, 32, 0, .30)
    brilho = liso('menisco_baia', (.39, .63, .61), (.71, .85, .78),
                  .08, 24, 0, .80)
    bs = next(n for n in agua.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Transmission Weight'].default_value = .16
    bs.inputs['IOR'].default_value = 1.33
    n = 72
    aneis = (.001, .18, .36, .54, .72, .84, .92, .965, .99, 1.045, 1.10)
    V = [(0, 0, 0)] * (n * len(aneis))
    F = [(j * n + i, (j + 1) * n + i,
          (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n)
         for j in range(len(aneis) - 1) for i in range(n)]
    o = malha_('poca_pintada', V, F, agua)
    o.data.materials.append(borda)
    o.data.materials.append(brilho)
    o.visible_shadow = False
    for pol in o.data.polygons:
        j = pol.index // n
        if j >= 8:
            pol.material_index = 1
        elif j == 7:
            pol.material_index = 2
    raios = []
    for i in range(n):
        w = 6.2832 * i / n
        r = 1 + .047 * math.sin(3 * w + x * 4) + .025 * math.sin(7 * w + y)
        raios.append((rx * r * math.cos(w), ry * r * math.sin(w)))

    def _pinta_v3baia0(q):
        u = vai(q, a, b)
        o.hide_render = q < a
        if q < a:
            return
        escala = .045 + .955 * math.sqrt(max(0, u))
        cx = x - sentido * rx * .44 * (1 - u)
        cy = y + .065 * (1 - u)
        pontos = []
        for j, t in enumerate(aneis):
            for dx, dy in raios:
                X = cx + dx * t * escala
                Y = cy + dy * t * escala
                h = alt(X, Y)
                onda = .0028 * math.sin(23 * t - .135 * q)
                onda *= (1 - t) * (1 - vai(q, b, b + 85))
                z = .012 + .008 * (1 - t * t) + onda
                if j == 7:
                    z = .016
                elif j == 8:
                    z = .010
                elif j >= 9:
                    z = .005 if j == 9 else .002
                pontos.append((X, Y, h + z * min(1, .3 + 4 * u)))
        o.data.vertices.foreach_set('co', np.array(pontos, np.float32).ravel())
        o.data.update()

    def _pincel_v3baia0(q):
        u = vai(q, a, b)
        w = sentido * (math.pi * .65 + 5.45 * u)
        r = .045 + .88 * math.sqrt(max(0, u))
        X = x - sentido * rx * .44 * (1 - u) + rx * r * math.cos(w)
        Y = y + .065 * (1 - u) + ry * r * math.sin(w)
        h = .027 + .105 * (1 - vai(q, a - 28, a))
        h += .13 * vai(q, b, b + 35)
        return _ponto_baia(X, Y, h)

    cada(_pinta_v3baia0)
    _braco_v3baia0(p, k, _pincel_v3baia0, a - 53, b + 22,
                    levanta=.065)
    return o


def _partilha_v3baia0(aluno, outro, a, b):
    comprimento = .61
    metades = []
    carne = liso('corte_peixe', (.51, .22, .145), (.86, .49, .30),
                 .38, 34, 0, .19)
    for lado in (-1, 1):
        o = peixe(0, 0, comprimento, solto=True)
        m = o.data
        mat = m.materials[0]
        n = 14
        inicio = 0 if lado < 0 else 8
        V = [tuple(m.vertices[j * n + i].co)
             for j in range(inicio, inicio + 9) for i in range(n)]
        F = [(j * n + i, j * n + (i + 1) % n,
              (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
             for j in range(8) for i in range(n)]
        F.append(tuple(range(n))[::-1])
        F.append(tuple(8 * n + i for i in range(n)))
        m.clear_geometry()
        m.from_pydata(V, [], F)
        m.materials.clear()
        m.materials.append(mat)
        m.materials.append(carne)
        m.polygons[-1 if lado < 0 else -2].material_index = 1
        for pol in m.polygons:
            pol.use_smooth = pol.index < 8 * n
        m.update()
        o.rotation_mode = 'QUATERNION'
        metades.append(o)

    garras = []
    for z, la in ((aluno, 'L'), (outro, 'R')):
        osso = 'asa_2.' + la
        bo = z.arm.data.bones
        l = (bo[osso].head_local - bo['asa_1.' + la].head_local).length
        garras.append((z, osso, Vector((0, l * 1.15 * .94, 0))))

    def _divide_v3baia0(q):
        pos = [z.arm.matrix_world @ z.arm.pose.bones[n].matrix @ v
               for z, n, v in garras]
        L, R = pos
        vetor = R - L
        dist = max(.001, vetor.length)
        eixo = vetor / dist
        oferece = vai(q, a - 65, a - 8)
        retira = vai(q, a, b)
        inicial = Vector((.90, -.22, .37)).normalized()
        frente = inicial.lerp(eixo, oferece).normalized()
        pega = min(.235, .5 * dist)
        meio = L + frente * mix(.145, pega, oferece)
        if dist < .47:
            meio = meio.lerp((L + R) * .5, oferece)
        for i, (o, sinal) in enumerate(zip(metades, (-1, 1))):
            mao = L if i == 0 else R
            direcao = frente.lerp(Vector((.85, -.12, .51 * sinal)).normalized(),
                                  .50 * retira).normalized()
            junto = mao - direcao * sinal * min(.14, .34 * dist)
            o.location = meio.lerp(junto, retira)
            o.rotation_quaternion = (
                direcao.to_track_quat('X', 'Z')
                @ Euler((.28 + sinal * .45 * retira, 0, 0)).to_quaternion()
            )

    PRESOS.append(_divide_v3baia0)
    return metades


def _fragmento_v3baia0(x, y, lado, a, b):
    o = estrela(x, y, .37, calor=2.3)
    m = o.data
    crosta = m.materials[0]
    interior = brasa('mineral_aberto', (1, .32, .075), 3.1)
    veio = liso('cristal_meteorico', (.35, .17, .056), (.83, .52, .19),
                .24, 31, .66, .35)
    rx, ry, rz = .293, .323, .209
    n, an = 72, 15
    V, F, indices = [], [], []
    for j in range(an + 1):
        u = j / an * math.pi * .5
        for i in range(n):
            w = 6.2832 * i / n
            r = 1 + .048 * math.sin(5 * w + .4) + .024 * math.sin(9 * w)
            r += .017 * math.sin(17 * w + 2 * u)
            irregular = 1 + .045 * math.sin(4 * w + 7 * u) * math.sin(2 * u)
            X = lado * rx * math.sin(u) * irregular
            Y = ry * math.cos(u) * math.cos(w) * r
            Z = rz * math.cos(u) * math.sin(w) * r
            V.append((X, Y, Z))
    for j in range(an):
        for i in range(n):
            f = (j * n + i, j * n + (i + 1) % n,
                 (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            F.append(f if lado > 0 else f[::-1])
            indices.append(0)
    anterior = 0
    for j, fator in enumerate((.91, .73, .54, .34, .15, .001)):
        atual = len(V)
        for i in range(n):
            _, Y, Z = V[i]
            recuo = .004 + .003 * math.sin(i * .75 + j * 2.2)
            V.append((lado * recuo, Y * fator, Z * fator))
        for i in range(n):
            f = (anterior + i, atual + i,
                 atual + (i + 1) % n, anterior + (i + 1) % n)
            F.append(f if lado > 0 else f[::-1])
            indices.append(2 if j == 0 else 1)
        anterior = atual
    for j, linha in enumerate((
        ((-.23, -.04), (-.15, .018), (-.085, -.01),
         (.015, .045), (.10, .024), (.19, .075)),
        ((-.085, -.01), (-.075, -.076), (.00, -.13)),
        ((.015, .045), (.037, .105), (.089, .14)),
        ((.10, .024), (.142, -.032), (.23, -.057))
    )):
        base = len(V)
        for i, (Y, Z) in enumerate(linha):
            r = (.007 if j == 0 else .0045) * (
                .55 if i in (0, len(linha) - 1) else 1)
            V.extend(((-lado * .0025, Y, Z - r),
                      (-lado * .0025, Y, Z + r)))
        for i in range(len(linha) - 1):
            k = base + 2 * i
            F.append((k, k + 1, k + 3, k + 2))
            indices.append(2)
    m.clear_geometry()
    m.from_pydata(V, [], F)
    m.materials.clear()
    for mt in (crosta, interior, veio):
        m.materials.append(mt)
    for pol, idx in zip(m.polygons, indices):
        pol.material_index = idx
        pol.use_smooth = idx == 0
    m.update()
    o.scale = (1, 1, 1)
    o.rotation_mode = 'XYZ'
    apoios = []
    for i in range(25):
        u = i / 24
        ang = lado * gr(62) * u
        ca, sa = math.cos(ang), math.sin(ang)
        X = x + lado * (.004 + .227 * math.sin(abs(ang)) + .042 * u)
        Y = y + lado * .022 * u
        altura = max(
            alt(X + ca * vx + sa * vz, Y + vy) + sa * vx - ca * vz
            for vx, vy, vz in V[:(an + 1) * n:3]
        )
        apoios.append(altura + .003)

    def _pose_v3baia0(q):
        u = vai(q, a, b)
        ang = lado * gr(62) * u
        X = x + lado * (.004 + .227 * math.sin(abs(ang)) + .042 * u)
        Y = y + lado * .022 * u
        t = u * 24
        i = min(23, int(t))
        Z = mix(apoios[i], apoios[i + 1], t - i)
        return Vector((X, Y, Z)), ang

    def _abre_v3baia0(q):
        pos, ang = _pose_v3baia0(q)
        o.location = pos
        o.rotation_euler = (0, ang, 0)

    def _contato_v3baia0(q):
        pos, ang = _pose_v3baia0(q)
        u = vai(q, a, b)
        busca = vai(q, b - 8, b + 45)
        volta = vai(q, b + 45, b + 91)
        Y = .085 - .115 * busca + .072 * volta
        Z = .188 - .096 * u - .108 * busca + .052 * volta
        X = -lado * (.016 + .005 * math.sin(q * .08))
        ca, sa = math.cos(ang), math.sin(ang)
        return pos + Vector((ca * X + sa * Z, Y, -sa * X + ca * Z))

    cada(_abre_v3baia0)
    return o, _contato_v3baia0


def p_03c():
    lugar('praia', mar=True, furos=[(-1.25, .85, .62, .22)],
          pedras=20, livre=_livre_baia)
    vulcao()
    _mare_baia0(.05, 6.6, 1.28, 2.13, 18, 212)

    p = polvo(.03, .86, 270, .96, perna=False, passo=91, alto=.043,
              tom=(1, .94, .91), rota=[
                  (1, .03, 1.73, 270),
                  (58, .03, 1.40, 270),
                  (111, .03, 1.095, 270),
                  (153, .03, .855, 270),
                  (192, .03, .855, 286),
                  (237, .03, .855, 263),
                  (281, .03, .855, 277),
                  (308, .03, .855, 270),
                  (341, .03, .675, 270),
                  (366, .03, .675, 257),
                  (403, .03, .675, 249),
                  (439, .03, .675, 272),
                  (D, .03, .675, 290)
              ])
    r = polvo(1.49, 1.48, 223, .73, perna=False, passo=83, alto=.047,
              rota=[
                  (1, 1.69, 1.84, 238),
                  (60, 1.51, 1.55, 238),
                  (113, 1.51, 1.55, 201),
                  (166, 1.51, 1.55, 227),
                  (230, 1.51, 1.55, 204),
                  (283, 1.51, 1.55, 237),
                  (331, 1.51, 1.55, 201),
                  (369, 1.51, 1.55, 227),
                  (413, 1.34, 1.365, 227),
                  (444, 1.34, 1.365, 207),
                  (D, 1.34, 1.365, 195)
              ])
    s = polvo(-1.72, 1.98, 336, .62, perna=False, passo=88, alto=.04,
              rota=[
                  (1, -1.72, 1.98, 336),
                  (71, -1.72, 1.98, 310),
                  (134, -1.72, 1.98, 342),
                  (203, -1.72, 1.98, 319),
                  (266, -1.72, 1.98, 345),
                  (324, -1.72, 1.98, 305),
                  (386, -1.72, 1.98, 329),
                  (432, -1.72, 1.98, 295),
                  (D, -1.72, 1.98, 321)
              ])

    estado(p, 'caido', 349, 435, .83)
    estado(r, 'medo', 372, 429, .48)

    def _pulso_v3baia0(q):
        return (.14 + .69 * (vai(q, 30, 82) - vai(q, 82, 139))
                + .86 * (vai(q, 145, 202) - vai(q, 202, 249))
                + .67 * (vai(q, 246, 284) - vai(q, 284, 310))
                + .80 * (vai(q, 306, 337) - vai(q, 340, 362))
                - .39 * (vai(q, 343, 365) - vai(q, 399, 447))
                + .28 * (vai(q, 405, 437) - vai(q, 437, 467)))

    def _cede_v3baia0(q):
        return vai(q, 341, 367) - .24 * vai(q, 410, 452)

    _pele_v3baia0(p, _pulso_v3baia0, gotas=True)
    _pele_v3baia0(r, lambda q: .22 + .29 * math.sin(q * .058 + .6),
                  gotas=True)
    _pele_v3baia0(s, lambda q: .20 + .21 * math.sin(q * .049 + 1.8),
                  gotas=True)
    for k in (1, 2, 3, 4, 5, 6):
        _braco_v3baia0(p, k, cede=_cede_v3baia0, levanta=.051)
    for k, sinal in ((0, -1), (7, 1)):
        _braco_v3baia0(
            p, k,
            lambda q, sinal=sinal: _ponto_baia(
                .03 + sinal * (.25 + .29 * vai(q, 339, 368)),
                .855 - .18 * vai(q, 308, 341)
                - .45 - .075 * vai(q, 310, 340)
                + .13 * vai(q, 344, 372),
                .021 + .145 * (vai(q, 292, 330) - vai(q, 341, 361))
            ),
            237, D, cede=_cede_v3baia0, levanta=.046
        )
    for z in (r, s):
        for k in range(8):
            _braco_v3baia0(z, k, levanta=.028)
    _braco_v3baia0(r, 0, lambda q: _ponto_baia(
        1.02 - .15 * vai(q, 370, 408), 1.04 - .09 * vai(q, 370, 408),
        .033 + .095 * (vai(q, 367, 392) - vai(q, 405, 443))),
        334, 443, levanta=.055)

    p.olhe = [(1, (.03, 1.01, .04)), (54, r), (98, (.03, .74, .025)),
              (149, (.03, .16, .09)), (188, r), (221, (.24, .25, .02)),
              (268, (.03, .15, .04)), (310, (-.22, .24, .03)),
              (335, (.29, .14, .02)), (363, (-.52, .32, .025)),
              (398, r), (441, (.03, .08, .06))]
    r.olhe = [(1, p), (72, (.03, 1.20, .03)), (111, p),
              (161, s), (205, p), (256, (.26, .39, .02)),
              (296, p), (370, (.56, .31, .02)), (400, p),
              (446, (.78, .90, .02))]
    s.olhe = [(1, p), (76, r), (126, p), (198, r), (246, p),
              (308, (.03, .34, .025)), (389, p), (437, r)]
    p.sacode = [90, 239, 421]
    r.sacode = [113, 261, 430]
    s.sacode = [137, 282]
    p.susto = [347]
    r.susto = [369]
    s.susto = [386]
    tomba(p, [(1, 0), (79, 3), (126, 0), (203, -4), (251, 1),
              (284, 4), (308, 0), (335, -6), (344, -3),
              (363, 23), (386, 19), (410, 16), (449, 6), (D, 4)])
    tomba(r, [(1, 0), (131, -3), (221, 2), (340, 0),
              (369, 0), (382, -11), (412, -6), (451, 0)])

    luz((.82, .94, 1), -1.55, 1.84, 1.65, 165, 1.15, (.03, .87, .38))
    luz((1, .91, .78), 1.55, -.42, 1.32, 89, 1.8, (.03, .87, .28))

    cena(1, 150, (.0, 1.48, .30, 1.17), 'aberto',
         mundo=_lado_baia0(258, 282), altura=1.36, lente=54,
         deriva=-7, aproxima=.095, desloc=0, f=8)
    cena(151, 306, (.03, .87, .37, 1.48), 'busto',
         mundo=_lado_baia0(234, 309), altura=.57, lente=87,
         deriva=12, aproxima=.065, desloc=0, f=8)
    cena(307, D, (.50, .85, .225, 1.48), 'inteiro',
         mundo=277, altura=2.35, lente=63, deriva=-10,
         aproxima=-.085, desloc=0, f=9)


def p_07d():
    lugar('praia', 'cinza', pedras=17,
          livre=lambda x, y: abs(x) > 6.3 or y > 7.1 or y < -4.8)
    vulcao()
    portas = (-2.13, -.71, .71, 2.13)
    for i in range(-4, 4):
        abrigo(.71 + 1.42 * i, 1.63, .57, 270, 'barro', False)
    for j in range(2):
        for i in range(-4, 5):
            x = 1.43 * i + .32 * (j % 2)
            abrigo(x, 3.62 + j * 1.58, .57 + .035 * ((i + j) % 3),
                   255 + 12 * ((i + 2 * j) % 3), 'barro', False)

    moradores = []
    for i, x in enumerate(portas):
        atraso = 11 * i
        pontos = [(1, x - .17, .57, 270)]
        for j in range(1, 13):
            t = 59 * j + atraso
            if i == 3 and t >= 490:
                break
            pontos.append((t, x + (.15 if j % 2 else -.17), .57, 270))
        if i == 3:
            pontos.extend([
                (494, x - .19, .57, 270),
                (533, x - .19, .57, 249),
                (558, x - .19, .57, 270),
                (617, x - .51, .57, 270),
                (650, x - .51, .57, 249),
                (679, x - .51, .57, 270),
                (740, x - .18, .57, 270),
                (D, x + .10, .57, 270)
            ])
        else:
            ultimo_q, ultimo_x = pontos[-1][:2]
            pontos.append((D, ultimo_x + min(.33, (D - ultimo_q) * .0055),
                           .57, 270))
        z = caranguejo(x, .57, 270, .74, clara=True, rota=pontos,
                       faz=[('larga', 39 + atraso, .86),
                            ('vira', 156 + atraso, .82),
                            ('larga', 279 + atraso, .88),
                            ('vira', 395 + atraso, .84),
                            ('larga', 519 + atraso, .78),
                            ('vira', 627 + atraso, .84),
                            ('larga', 723 + atraso, .85)])
        moradores.append(z)

    ajudantes = []
    for i, x in enumerate((-2.84, -1.42, 0, 1.42, 2.84)):
        pontos = [(1, x - .145, 2.55, 270)]
        for j in range(1, 12):
            t = 70 * j
            pontos.append((t, x + (.148 if j % 2 else -.145), 2.55, 270))
        pontos.append((D, x + .054, 2.55, 270))
        z = caranguejo(x, 2.55, 270, .56, clara=True, rota=pontos,
                       faz=[('larga', 53 + i * 12, .81),
                            ('vira', 216 + i * 17, .76),
                            ('larga', 376 + i * 13, .87),
                            ('vira', 568 + i * 11, .78),
                            ('larga', 702 + i * 10, .89)])
        ajudantes.append(z)

    for i, x in enumerate((-3.55, 3.55)):
        z = caranguejo(x, .55, 270, .67, clara=True,
                       rota=[(1, x - .14, .55, 270)] + [
                           (j * 65, x + (.18 if j % 2 else -.14), .55, 270)
                           for j in range(1, 13)
                       ] + [(D, x - .08, .55, 270)],
                       faz=[('vira', 135 + i * 30, .82),
                            ('larga', 341 + i * 23, .8),
                            ('vira', 541 + i * 19, .88),
                            ('larga', 699 + i * 19, .78)])
        z.olhe = [(1, moradores[0 if i == 0 else 3]),
                  (189, ajudantes[0 if i == 0 else 4]),
                  (385, moradores[1 + i]), (603, ajudantes[2]),
                  (737, moradores[0 if i == 0 else 3])]

    p = polvo(-2.38, -.68, 5, 1.09, passo=86, alto=.095,
              rota=[
                  (1, -2.38, -.68, 38),
                  (42, -2.38, -.68, 4),
                  (101, -2.04, -.656, 4),
                  (156, -1.72, -.634, 4),
                  (211, -1.40, -.612, 4),
                  (265, -1.09, -.590, 4),
                  (319, -.78, -.568, 4),
                  (373, -.47, -.546, 4),
                  (427, -.16, -.524, 4),
                  (482, .16, -.502, 4),
                  (538, .485, -.479, 4),
                  (588, .775, -.459, 4),
                  (631, 1.025, -.442, 4),
                  (660, 1.025, -.442, 47),
                  (689, 1.025, -.442, 61),
                  (720, 1.025, -.442, 17),
                  (754, 1.025, -.442, 327),
                  (D, 1.025, -.442, 294)
              ])
    p.vida = 1.21
    p.frio = .82
    estado(p, 'medo', 609, 722, .52)
    _pele_v3baia0(
        p, lambda q: .10 + .91 * vai(q, 162, 268)
        + .038 * math.sin(q * .072) + .05 * (
            vai(q, 276, 301) - vai(q, 305, 337)),
        gordura=True
    )
    cada(lambda q: setattr(p, 'frio', .83 - .68 * vai(q, 167, 275)
                            + .20 * vai(q, 643, 753)))
    facho('claude', p, 1, 62, forte=1.17, raio=.82)

    _braco_v3baia0(p, 7, lambda q: _ponto_baia(
        -1.11 + .28 * vai(q, 231, 281), -.065,
        .042 + .085 * (vai(q, 215, 252) - vai(q, 266, 294))),
        188, 284, levanta=.06)
    _braco_v3baia0(p, 6, lambda q: _ponto_baia(
        -.12 + .27 * vai(q, 405, 451), .025,
        .06 + .13 * (vai(q, 380, 422) - vai(q, 434, 468))),
        356, 459, levanta=.065)
    _braco_v3baia0(p, 0, lambda q: _ponto_baia(
        1.28 + .16 * vai(q, 561, 609) - .31 * vai(q, 625, 687),
        -.20 + .34 * vai(q, 552, 608) - .39 * vai(q, 624, 690),
        .043 + .155 * (vai(q, 544, 592) - vai(q, 623, 677))),
        516, 698, levanta=.075)

    ultimo = moradores[-1]
    p.olhe = [(1, (-2.38, -.68, 1.7)), (47, moradores[0]),
              (83, (-2.15, -.65, 1.55)), (123, moradores[0]),
              (164, (-1.49, -.59, .035)), (207, moradores[1]),
              (251, (-1.02, -.02, .065)), (283, moradores[1]),
              (328, (0, 1.72, .24)), (371, ajudantes[2]),
              (416, moradores[2]), (459, (.71, 1.04, .19)),
              (503, ultimo), (549, (2.13, 1.04, .18)),
              (591, ultimo), (624, (1.45, .13, .14)),
              (662, ultimo), (701, moradores[2]),
              (742, (.68, -.83, .045)), (779, (1.36, -1.22, .03))]
    p.sacode = [112, 271, 443, 684, 758]
    p.susto = [91, 301, 466, 627]
    tomba(p, [(1, 0), (62, -5), (97, 6), (144, 0),
              (182, -4), (237, 6), (279, -3), (326, 1),
              (392, 5), (441, -5), (483, 0), (545, 4),
              (586, 7), (613, 4), (634, -12), (669, -7),
              (714, 1), (751, -5), (D, -3)])

    for i, z in enumerate(moradores):
        x = portas[i]
        q0 = (64, 225, 420, 548)[i]
        porta = (x, 1.04, .14)
        z.olhe = [(1, porta), (q0, p), (q0 + 31, ajudantes[i + 1]),
                  (q0 + 72, porta), (q0 + 123, p),
                  (q0 + 166, porta), (q0 + 211, ajudantes[i])]
        z.sacode = [82 + i * 16, 243 + i * 19, 431 + i * 13,
                    617 + i * 11, 736 + i * 8]
    for i, z in enumerate(ajudantes):
        vizinho = moradores[min(i, 3)]
        z.olhe = [(1, vizinho), (109 + i * 9, p),
                  (217 + i * 12, vizinho), (354 + i * 13, p),
                  (469 + i * 9, vizinho), (602 + i * 7, p),
                  (715 + i * 8, vizinho)]
        z.sacode = [132 + i * 12, 385 + i * 15, 650 + i * 11]
    ultimo.olhe = [(1, (2.13, 1.04, .125)), (75, ajudantes[4]),
                   (147, moradores[2]), (215, (2.13, 1.04, .125)),
                   (281, ajudantes[3]), (341, moradores[2]),
                   (408, (2.13, 1.04, .125)), (478, ajudantes[4]),
                   (548, p), (580, (1.40, .08, .12)),
                   (607, p), (652, (2.13, 1.04, .125)),
                   (692, p), (747, ajudantes[3]), (776, p)]
    ultimo.susto = [555]
    ultimo.sacode = [119, 317, 482, 603, 721]

    luz((1, .86, .70), -2.75, -.06, 2.65, 158, 2.65, (-.4, -.4, .4))
    luz((.78, .87, 1), 2.3, -.45, 2.1, 95, 2.15, (1.1, -.4, .4))

    cena(1, 157, (-1.84, .06, .40, 1.13), 'aberto',
         mundo=251, altura=.90, lente=58, deriva=8,
         aproxima=.10, desloc=0, f=7.1)
    cena(158, 314, (-1.28, -.60, .40, 1.83), 'busto',
         mundo=317, altura=.48, lente=88, deriva=-8,
         aproxima=.055, desloc=0, f=8)
    cena(315, 471, (.03, 1.05, .29, 1.35), 'aberto',
         mundo=269, altura=3.55, lente=49, deriva=-8,
         aproxima=.055, desloc=0, f=11)
    cena(472, 634, (1.16, .045, .30, 1.47), 'inteiro',
         mundo=237, altura=1.33, lente=69, deriva=9,
         aproxima=.09, desloc=0, f=8)
    cena(635, D, (1.10, -.29, .37, 1.93), 'busto',
         mundo=319, altura=.67, lente=82, deriva=-11,
         aproxima=-.12, desloc=0, f=8)


def p_08i():
    lugar('praia', 'cinza', pedras=19,
          livre=lambda x, y: abs(x) > 5.8 or y > 5.9 or y < -4.8)
    vulcao()
    horta(-1.63, -.105, fil=2, col=3, passo=.17, alto=.155)

    p = polvo(-.75, .405, 270, .87, palido=.9, passo=78, alto=.075,
              rota=[
                  (1, -.75, .405, 353),
                  (58, -.75, .405, 331),
                  (117, -.75, .405, 296),
                  (163, -.75, .405, 267),
                  (215, -.75, .405, 253),
                  (267, -.75, .405, 271),
                  (318, -.75, .405, 285),
                  (369, -.75, .405, 300),
                  (415, -.75, .405, 272),
                  (454, -.75, .405, 236),
                  (494, -.75, .405, 276),
                  (544, -.75, .405, 324),
                  (598, -.75, .405, 354),
                  (654, -.75, .405, 18),
                  (716, -.75, .405, 34),
                  (767, -.75, .405, 49),
                  (D, -.75, .405, 65)
              ])
    _pele_v3baia0(p, lambda q: .18 + .19 * math.sin(q * .053))
    _poca_v3baia0(p, 0, -1.035, -.245, .249, .187, 179, 275, -1)
    _poca_v3baia0(p, 7, -.403, -.225, .255, .191, 326, 422, 1)
    _braco_v3baia0(p, 2, lambda q: _ponto_baia(
        -1.31 - .11 * vai(q, 413, 453),
        .08 - .11 * vai(q, 419, 458),
        .045 + .18 * (vai(q, 395, 435) - vai(q, 453, 495))),
        373, 479, levanta=.069)
    _braco_v3baia0(p, 6, lambda q: _ponto_baia(
        -.24 + .14 * vai(q, 539, 582), .29,
        .07 + .19 * (vai(q, 527, 571) - vai(q, 594, 645))),
        508, 646, levanta=.075)

    visitantes = []
    for i, (x, y) in enumerate(((.36, .42), (1.46, .42))):
        t = 628 + 18 * i
        g = 83 if i == 0 else 73
        v = .36 * 1.16 / 60
        dx = v * math.cos(gr(g))
        dy = v * math.sin(gr(g))
        pontos = [
            (1, x, y, 211 - i * 10),
            (58 + 12 * i, x, y, 236 - 9 * i),
            (119 + 12 * i, x, y, 212 - 6 * i),
            (169 + 12 * i, x, y, 236 - 8 * i),
            (229 + 12 * i, x, y, 217 - 6 * i),
            (286 + 12 * i, x, y, 233 - 7 * i),
            (341 + 12 * i, x, y, 220 - 6 * i),
            (397 + 12 * i, x, y, 239 - 8 * i),
            (450 + 12 * i, x, y, 218 - 5 * i),
            (490 + 8 * i, x, y, 246 + 19 * i),
            (526 + 8 * i, x, y, 261 + 18 * i),
            (560 + 8 * i, x, y, 264 + 12 * i),
            (583 + 8 * i, x, y, 237 if i == 0 else 306),
            (606 + 10 * i, x, y, 162 if i == 0 else 365),
            (t, x, y, g),
            (t + 56, x + 56 * dx, y + 56 * dy, g),
            (t + 112, x + 112 * dx, y + 112 * dy, g),
            (D, x + (D - t) * dx, y + (D - t) * dy, g)
        ]
        z = pinguim(x, y, 220, 1.16, rota=pontos)
        visitantes.append(z)
        garra(z)
        poe_asa(
            z,
            lambda q, i=i: .085 + .095 * (
                vai(q, 72 + i * 17, 109 + i * 17)
                - vai(q, 124 + i * 17, 157 + i * 17)
            ) + (.32 if i == 0 else .30) * (
                vai(q, 472 + 14 * i, 531 + 9 * i)
                - vai(q, 559 + 6 * i, 610 + 7 * i)
            ) + .065 * vai(q, 642 + 18 * i, 697 + 18 * i),
            lambda q, i=i: .05 + .26 * (
                vai(q, 477 + i * 15, 531 + i * 9)
                - vai(q, 559 + i * 7, 605 + i * 8)
            )
        )
        _inclina_baia1(z, [
            (70 + 18 * i, 105 + 18 * i, 141 + 18 * i, 14),
            (174 + 21 * i, 211 + 21 * i, 250 + 21 * i, 19),
            (295 + 20 * i, 323 + 20 * i, 359 + 20 * i, 12),
            (367 + 18 * i, 400 + 18 * i, 438 + 18 * i, 19),
            (461 + 18 * i, 493 + 18 * i, 525 + 18 * i, 29),
            (537 + 11 * i, 558 + 11 * i, 581 + 11 * i, 15)
        ])
        z.fecha = lambda q, i=i: (
            .79 if i == 0 else .18 + .63 * vai(q, 509, 542)
        )
        z.sacode = [149 + 19 * i, 276 + 16 * i, 445 + 19 * i,
                    586 + 15 * i, 727 + 22 * i]
        rastros = []
        for j in range(1, 8):
            q = t + j * 23
            if q > D:
                break
            rastros.append((x + (q - t - 10) * dx,
                            y + (q - t - 10) * dy, g, q))
        _rastro_baia0(rastros, largura=.048)

    aluno, outro = visitantes
    _partilha_v3baia0(aluno, outro, 550, 590)

    p.olhe = [(1, aluno), (51, outro), (94, (-1.035, -.245, .02)),
              (137, aluno), (175, (-1.035, -.245, .02)),
              (218, (-1.15, -.31, .025)), (257, aluno),
              (306, (-.403, -.225, .02)), (349, outro),
              (388, (-.403, -.225, .025)), (428, (-1.63, .05, .12)),
              (476, aluno), (524, outro), (555, (.91, .33, .45)),
              (590, aluno), (648, outro), (697, aluno),
              (754, outro), (796, aluno)]
    aluno.olhe = [(1, p), (65, (-1.035, -.245, .025)),
                  (108, p), (163, (-1.035, -.245, .025)),
                  (204, p), (239, (-1.035, -.245, .025)),
                  (285, p), (324, (-.403, -.225, .025)),
                  (364, p), (403, (-.403, -.225, .025)),
                  (445, (-1.63, -.105, .12)), (478, p),
                  (513, outro), (539, (.91, .31, .43)),
                  (570, outro), (598, p), (635, (.71, 2.4, .37)),
                  (700, outro), (748, (.79, 2.8, .22)), (795, None)]
    outro.olhe = [(1, aluno), (39, p), (93, (-1.035, -.245, .025)),
                  (140, aluno), (185, p), (227, (-1.035, -.245, .025)),
                  (271, aluno), (309, p), (349, (-.403, -.225, .025)),
                  (386, aluno), (425, (-1.63, -.105, .12)),
                  (469, aluno), (498, p), (531, (.91, .31, .43)),
                  (563, aluno), (602, p), (653, (1.88, 2.7, .26)),
                  (714, aluno), (766, (2.06, 3.1, .20)), (807, None)]
    p.sacode = [72, 288, 447, 612, 772]
    aluno.susto = [201]
    outro.susto = [222]
    tomba(p, [(1, 0), (74, 5), (123, 0), (205, -8),
              (270, -3), (316, 3), (377, 8), (426, 2),
              (455, -7), (506, 0), (568, 5), (609, 0),
              (691, -4), (755, 3), (D, 0)])

    for i, (x, y, g) in enumerate((
        (-3.32, 1.79, 320), (-2.44, 2.42, 305),
        (-1.25, 2.75, 287), (-.25, 3.32, 267), (1.44, 3.52, 241)
    )):
        r = polvo(x, y, g, .67 + .035 * (i % 3), palido=.9,
                  rota=[(1, x, y, g)] + [
                      (j * 76, x, y, g + (13 if (j + i) % 2 else -11))
                      for j in range(1, 11)
                  ] + [(D, x, y, g)])
        r.olhe = [(1, p), (114 + i * 11, aluno),
                  (208 + i * 13, (-1.035, -.245, .02)),
                  (356 + i * 11, (-.403, -.225, .02)),
                  (452 + i * 9, p), (557 + i * 9, outro),
                  (683 + i * 12, aluno), (764 + i * 9, outro)]
        r.sacode = [217 + i * 15, 475 + i * 11, 616 + i * 14]

    luz((1, .93, .82), -.74, -1.94, 2.65, 148, 2.9, (-.26, .16, .30))
    luz((.80, .94, 1), -1.35, 1.16, 1.38, 97, 1.15, (-.72, -.23, .025))

    cena(1, 155, (-.19, .45, .41, 1.17), 'aberto',
         mundo=_lado_baia0(249, 286), altura=1.29, lente=55,
         deriva=8, aproxima=.13, desloc=0, f=8)
    cena(156, 305, (-.973, -.036, .145, 1.38), 'busto',
         mundo=239, altura=1.61, lente=78, deriva=9,
         aproxima=.045, desloc=0, f=9)
    cena(306, 475, (-.883, -.087, .079, 1.045), 'inteiro',
         mundo=284, altura=3.45, lente=64, deriva=-11,
         aproxima=.065, desloc=0, f=11)
    cena(476, 638, (.91, .345, .54, 1.86), 'busto',
         mundo=271, altura=.53, lente=85, deriva=-5,
         aproxima=.055, desloc=0, f=9)
    cena(639, D, (.33, .95, .40, 1.34), 'aberto',
         mundo=255, altura=1.61, lente=53, deriva=10,
         aproxima=-.14, desloc=0, f=9)


def p_12b():
    lugar('baia', 'noite', livre=_livre_baia)
    esquerda, contato_e = _fragmento_v3baia0(0, -.355, -1, 79, 137)
    direita, contato_d = _fragmento_v3baia0(0, -.355, 1, 91, 150)

    p = polvo(.0, .408, 270, .98, palido=.9, anel=True,
              passo=82, alto=.065, rota=[
                  (1, 0, .408, 258),
                  (45, 0, .408, 274),
                  (82, 0, .408, 263),
                  (119, 0, .408, 277),
                  (151, 0, .408, 268),
                  (187, 0, .408, 255),
                  (219, 0, .408, 281),
                  (250, 0, .408, 308),
                  (286, 0, .408, 244),
                  (D, 0, .408, 271)
              ])
    p.vida = .78
    _pele_v3baia0(p, lambda q: .14 + .24 * (
        vai(q, 55, 102) - vai(q, 108, 151))
        + .16 * (vai(q, 191, 231) - vai(q, 242, 283)))
    _braco_v3baia0(p, 0, contato_e, -53, 248,
                    levanta=.145, ventosas=True)
    _braco_v3baia0(p, 7, contato_d, -46, 264,
                    levanta=.154, ventosas=True)

    testemunhas = []
    for i, sinal in enumerate((-1, 1)):
        x = sinal * 1.32
        g = 347 if sinal < 0 else 193
        t = 140 + 19 * i
        r = polvo(x, .005, g, .73, palido=.9, passo=80, alto=.07,
                  rota=[
                      (1, x, .005, g + sinal * 11),
                      (58, x, .005, g - sinal * 13),
                      (110, x, .005, g),
                      (t, x, .005, g),
                      (t + 48, sinal * 1.05, -.057, g),
                      (t + 78, sinal * 1.05, -.057, g + sinal * 24),
                      (t + 113, sinal * 1.05, -.057, g - sinal * 14),
                      (D, sinal * 1.05, -.057, g)
                  ])
        r.olhe = [(1, p), (54 + 14 * i, (0, -.355, .30)),
                  (104 + 15 * i, p),
                  (143 + 18 * i, (sinal * .22, -.355, .28)),
                  (195 + 12 * i, p),
                  (224 + 17 * i, (sinal * .25, -.355, .27)),
                  (267 + 12 * i, p), (306 + 9 * i, (0, -.355, .20))]
        r.susto = [151 + 18 * i]
        r.sacode = [89 + 16 * i, 239 + 19 * i, 299 + 13 * i]
        tomba(r, [(1, 0), (111, 0), (148 + i * 18, 0),
                  (165 + i * 18, sinal * 8), (195 + i * 18, 0),
                  (240 + i * 12, -sinal * 7), (282 + i * 12, 0), (D, 0)])
        _braco_v3baia0(
            r, 7 if sinal < 0 else 0,
            lambda q, sinal=sinal, i=i: _ponto_baia(
                sinal * (.72 - .12 * vai(q, 208 + 15 * i, 252 + 15 * i)),
                -.22 - .045 * vai(q, 220 + 15 * i, 255 + 15 * i),
                .045 + .11 * (vai(q, 184 + 15 * i, 226 + 15 * i)
                              - vai(q, 253 + 15 * i, 286 + 15 * i))
            ),
            174 + 15 * i, 281 + 15 * i, levanta=.055
        )
        testemunhas.append(r)

    p.olhe = [(1, (-.08, -.355, .367)), (42, (.09, -.355, .367)),
              (78, (-.035, -.355, .39)), (108, (.10, -.355, .37)),
              (143, (0, -.355, .21)), (169, (-.235, -.36, .284)),
              (197, (.235, -.34, .284)), (228, testemunhas[1]),
              (259, (.24, -.33, .29)), (281, testemunhas[0]),
              (307, (0, -.355, .22))]
    p.susto = [128]
    p.sacode = [64, 182, 247, 301]
    tomba(p, [(1, 1), (41, -4), (78, 2), (110, -5),
              (137, 4), (166, 1), (192, -6), (217, 0),
              (247, 6), (276, -6), (303, -2), (D, 0)])

    facho('claude', p, forte=.73, raio=.61)
    luz((.58, .76, 1), 1.16, -.93, 1.76, 119, 1.35, (0, -.355, .245))
    luz((1, .73, .42), -.87, -.44, 1.12,
        lambda q: 39 + 48 * vai(q, 86, 143),
        .79, (0, -.355, .255))

    multidao('polvo', [
        (x, y + .10 * (i % 2), 270 - 12 * x)
        for y in (2.24, 3.16)
        for i, x in enumerate((-2.82, -2.11, -1.40, -.69,
                                .02, .73, 1.44, 2.15, 2.86))
    ], esc=.46, palido=.9)

    cena(1, 162, (0, -.355, .252, .765), 'inteiro',
         mundo=278, altura=3.72, lente=86, deriva=-10,
         aproxima=.045, desloc=0, f=11)
    cena(163, D, (0, -.045, .256, .94), 'aberto',
         mundo=255, altura=2.44, lente=61, deriva=14,
         aproxima=-.16, desloc=0, f=9)

# --- redirigido na 3 (baia1)
def _agua_v3baia1(pocas, canais=(), turva=False, nivel=-.021):
    xmin = min(x - r for x, y, r in pocas) - .12
    xmax = max(x + r for x, y, r in pocas) + .12
    ymin = min(y - r for x, y, r in pocas) - .12
    ymax = max(y + r for x, y, r in pocas) + .12
    nx = max(36, int((xmax - xmin) * 43))
    ny = max(32, int((ymax - ymin) * 43))
    V, F, pesos = [], [], []

    for j in range(ny + 1):
        for i in range(nx + 1):
            X = mix(xmin, xmax, i / nx)
            Y = mix(ymin, ymax, j / ny)
            d = min(math.hypot(X - x, (Y - y) * 1.15) / r
                    for x, y, r in pocas)
            for x, y, a, b, largura in canais:
                dx, dy = a - x, b - y
                u = s01(((X - x) * dx + (Y - y) * dy) /
                        max(.0001, dx * dx + dy * dy))
                d = min(d, math.hypot(X - x - u * dx, Y - y - u * dy) / largura)
            w = 1 - suave(s01((d - .98) / .30))
            V.append((X, Y, nivel - .15 * (1 - w)))
            pesos.append(w)
            if i and j:
                k = j * (nx + 1) + i
                F.append((k - nx - 2, k - nx - 1, k, k - 1))

    M, nt, bs = material('agua_partilhada_v3baia1')
    bs.inputs['Roughness'].default_value = .17 if turva else .105
    bs.inputs['IOR'].default_value = 1.333
    bs.inputs['Transmission Weight'].default_value = .16 if turva else .42
    bs.inputs['Coat Weight'].default_value = .46

    geo = no(nt, 'ShaderNodeNewGeometry')
    xyz = no(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], xyz.inputs[0])
    ru = no(nt, 'ShaderNodeTexNoise')
    ru.noise_dimensions = '4D'
    ru.inputs['Scale'].default_value = 5.6
    ru.inputs['Detail'].default_value = 5
    ru.inputs['Roughness'].default_value = .68
    nt.links.new(geo.outputs['Position'], ru.inputs['Vector'])

    limpa = mistura(nt, ru.outputs['Fac'],
                    (.035, .125, .145), (.19, .405, .39))
    if turva:
        lama = mistura(nt, ru.outputs['Fac'],
                       (.105, .068, .024), (.46, .335, .135))
        frente = no(nt, 'ShaderNodeValue')
        frente.outputs[0].default_value = -1.55
        recorte = conta(nt, 'ADD', xyz.outputs['X'],
                        conta(nt, 'MULTIPLY',
                              conta(nt, 'SUBTRACT', ru.outputs['Fac'], .5), .56))
        peso = faixa_(nt, conta(nt, 'SUBTRACT', recorte, frente.outputs[0]),
                      .16, -.15)
        nt.links.new(mistura(nt, peso, limpa, lama), bs.inputs['Base Color'])
        cada(lambda q: setattr(frente.outputs[0], 'default_value',
                               -1.53 + 3.51 * vai(q, 28, 442)))
    else:
        nt.links.new(limpa, bs.inputs['Base Color'])

    bp = no(nt, 'ShaderNodeBump')
    bp.inputs['Strength'].default_value = .17
    bp.inputs['Distance'].default_value = .009
    nt.links.new(ru.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])
    o = malha_('espelho_das_pocas', V, F, M)
    o.visible_shadow = False
    C = np.array(V, dtype=np.float32)
    X, Y, Z = C[:, 0].copy(), C[:, 1].copy(), C[:, 2].copy()
    W = np.array(pesos, dtype=np.float32)
    circulos = []
    for i, (x, y, r) in enumerate(pocas):
        circulos.append((np.sqrt((X - x) ** 2 + (Y - y) ** 2), r, i))

    def _ondula_v3baia1(q):
        h = .0024 * np.sin(X * 24 + Y * 11 - q * .081)
        h += .0015 * np.sin(Y * 35 - X * 8 + q * .057)
        for d, r, i in circulos:
            pulso = .5 + .5 * math.sin(q * .047 - i * 1.9)
            h += .0036 * pulso * np.sin(d * 48 - q * .125) * np.exp(-d / r)
        C[:, 2] = Z + h * W
        o.data.vertices.foreach_set('co', C.ravel())
        o.data.update()
        ru.inputs['W'].default_value = q * .0028

    cada(_ondula_v3baia1)
    return o


def _margem_v3baia1(x, y, r, dx=0, profundidade=.055, nivel=-.021):
    X = x + dx
    ys = [y + r * (.28 + .78 * i / 60) for i in range(61)]
    Y = min(ys, key=lambda v: abs(alt(X, v) - (nivel - profundidade)))
    return X, Y


def _gola_v3baia1(p):
    partes = [o for o in p.b.mal
              if o.type == 'MESH' and len(o.data.vertices) > 24
              and not o.name.startswith(('pena', 'garra'))]
    if not partes:
        return

    pele = max(partes, key=lambda o: len(o.data.polygons))
    mt = next((m for m in pele.data.materials if m), None)
    if mt is None:
        return

    n, m = 32, 10
    V = [(0, 0, 0)] * (n * (m + 1))
    F = [(j * n + i, j * n + (i + 1) % n,
          (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
         for j in range(m) for i in range(n)]
    F += [tuple(range(n - 1, -1, -1)),
          tuple(range(n * m, n * (m + 1)))]
    o = malha_('pele_interna_do_manto', V, F, mt)
    o.hide_render = True
    ang = np.arange(n, dtype=np.float32) * (2 * math.pi / n)
    co, si = np.cos(ang), np.sin(ang)

    def _fecha_v3baia1(q):
        dg = bpy.context.evaluated_depsgraph_get()
        nuvens = []
        for parte in partes:
            aval = parte.evaluated_get(dg)
            nv = len(aval.data.vertices)
            if nv < 24:
                continue
            C = np.empty(nv * 3, dtype=np.float32)
            aval.data.vertices.foreach_get('co', C)
            C = C.reshape((-1, 3))
            A = np.array(aval.matrix_world, dtype=np.float32)
            nuvens.append(C @ A[:3, :3].T + A[:3, 3])
        if not nuvens:
            return
        P = np.concatenate(nuvens)
        x, y, g, *h = p.onde(q)
        base = h[0] if h else alt(x, y)
        P = P[((P[:, 0] - x) ** 2 + (P[:, 1] - y) ** 2
               < (.43 * p.esc) ** 2)]
        if len(P) < 40:
            return
        alto = float(np.max(P[:, 2])) - base
        if alto < .10 * p.esc:
            return
        secoes = []
        for t in (.30, .38, .46, .54, .62, .70):
            z = base + alto * t
            faixa = P[np.abs(P[:, 2] - z) < alto * .065]
            if len(faixa) < 8:
                continue
            lo = np.percentile(faixa[:, :2], 9, axis=0)
            hi = np.percentile(faixa[:, :2], 91, axis=0)
            centro = (lo + hi) * .5
            raio = np.minimum((hi - lo) * .45, .19 * p.esc)
            if min(raio) > .018 * p.esc:
                secoes.append((z, centro, raio))
        if len(secoes) < 2:
            return
        z0, c0, r0 = secoes[0]
        z1, c1, r1 = secoes[-1]
        limites = np.median(np.array([s[2] for s in secoes]), axis=0)
        T = np.empty(((m + 1) * n, 3), dtype=np.float32)
        for j in range(m + 1):
            u = j / m
            centro = c0 * (1 - u) + c1 * u
            raio = np.minimum(r0 * (1 - u) + r1 * u, limites * 1.08)
            raio *= .73 + .22 * math.sin(math.pi * u)
            sl = slice(j * n, (j + 1) * n)
            T[sl, 0] = centro[0] + raio[0] * co
            T[sl, 1] = centro[1] + raio[1] * si
            T[sl, 2] = mix(z0, z1, u)
        o.data.vertices.foreach_set('co', T.ravel())
        o.data.update()
        o.hide_render = False

    PRESOS.append(_fecha_v3baia1)
    return o


def _poeira_v3baia1():
    M, nt, bs = material('poeira_seca_v3baia1')
    saida = next(o for o in nt.nodes if o.type == 'OUTPUT_MATERIAL')
    for link in list(saida.inputs['Surface'].links):
        nt.links.remove(link)
    volume = no(nt, 'ShaderNodeVolumePrincipled')
    volume.inputs['Color'].default_value = (.82, .665, .465, 1)
    volume.inputs['Anisotropy'].default_value = .18
    geo = no(nt, 'ShaderNodeNewGeometry')
    xyz = no(nt, 'ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], xyz.inputs[0])
    vento = no(nt, 'ShaderNodeTexNoise')
    vento.noise_dimensions = '4D'
    vento.inputs['Scale'].default_value = .48
    vento.inputs['Detail'].default_value = 4
    vento.inputs['Roughness'].default_value = .62
    nt.links.new(geo.outputs['Position'], vento.inputs['Vector'])
    frente = no(nt, 'ShaderNodeValue')
    frente.outputs[0].default_value = 5.8
    densidade = no(nt, 'ShaderNodeValue')
    densidade.outputs[0].default_value = .40
    dist = conta(nt, 'SUBTRACT', xyz.outputs['Y'], frente.outputs[0])
    dist = conta(nt, 'ADD', dist, conta(nt, 'MULTIPLY',
                 conta(nt, 'SUBTRACT', vento.outputs['Fac'], .5), 3.5))
    longe = faixa_(nt, dist, -.7, 3.8)
    baixo = faixa_(nt, xyz.outputs['Z'], 5.0, .35)
    massa = conta(nt, 'MULTIPLY', longe, baixo)
    massa = conta(nt, 'MULTIPLY', massa,
                  conta(nt, 'ADD', .36, vento.outputs['Fac']))
    nt.links.new(conta(nt, 'MULTIPLY', massa, densidade.outputs[0]),
                 volume.inputs['Density'])
    nt.links.new(volume.outputs['Volume'], saida.inputs['Volume'])

    V = [(-18, -4, -2), (18, -4, -2), (18, 29, -2), (-18, 29, -2),
         (-18, -4, 7), (18, -4, 7), (18, 29, 7), (-18, 29, 7)]
    F = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
         (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = malha_('vento_do_deserto', V, F, M, False)
    o.visible_shadow = False

    def _vento_v3baia1(q):
        vento.inputs['W'].default_value = q * .0036
        frente.outputs[0].default_value = (
            5.8 - 1.75 * vai(q, 75, 285) - 3.75 * vai(q, 359, 579)
        )
        densidade.outputs[0].default_value = (
            .40 + .18 * vai(q, 155, 345) + .62 * vai(q, 408, 573)
        )

    cada(_vento_v3baia1)
    return o


def _enxada_v3baia1(z, alvo):
    raiz = bpy.data.objects.new('enxada_de_lamina_nova', None)
    sc.collection.objects.link(raiz)
    pega = bpy.data.objects.new('empunhadura_da_enxada', None)
    sc.collection.objects.link(pega)
    segura(z, pega, 'asa_2.R', (0, .211, 0))

    def _torno_v3baia1(nome, aneis, mt, n=24):
        V, F = [], []
        for y, r in aneis:
            for i in range(n):
                w = 2 * math.pi * i / n
                V.append((r * math.cos(w), y, r * math.sin(w)))
        for j in range(len(aneis) - 1):
            for i in range(n):
                k = j * n + i
                l = j * n + (i + 1) % n
                F.append((k, k + n, l + n, l))
        F.append(tuple(range(n)))
        F.append(tuple(range(len(V) - 1, len(V) - n - 1, -1)))
        o = malha_(nome, V, F, mt)
        o.parent = raiz
        return o

    madeira = liso('cabo_polido_v3baia1',
                   (.145, .057, .018), (.49, .265, .092), .52, 32, 0, .16)
    metal = liso('aco_novo_v3baia1',
                 (.125, .15, .175), (.43, .475, .49), .30, 34, .87, .22)
    fio = liso('fio_amolado_v3baia1',
               (.44, .49, .52), (.82, .85, .84), .19, 55, .94, .18)
    _torno_v3baia1('cabo_inteiro',
                   [(-1.18, .016), (-1.17, .027), (-1.12, .029),
                    (-.84, .023), (-.44, .024), (-.12, .027),
                    (-.025, .030), (.044, .029), (.052, .021)], madeira)
    _torno_v3baia1('olhal_de_aco',
                   [(-.052, .033), (-.043, .043), (.042, .043),
                    (.054, .035)], metal)
    _torno_v3baia1('aro_do_cabo',
                   [(-.104, .028), (-.098, .032), (-.068, .032),
                    (-.062, .028)], metal)

    V, F = [], []
    col = 14
    linhas = [(0, .034, .020, .022),
              (.036, .055, .006, .017),
              (.095, .104, -.008, .013),
              (.168, .145, -.034, .009),
              (.197, .153, -.047, .003)]
    for lado in (-1, 1):
        for h, larg, y, esp in linhas:
            for i in range(col + 1):
                u = 2 * i / col - 1
                V.append((u * larg, y + esp * lado + .012 * u * u,
                          -h + .012 * u * u * h / .197))
    bloco = len(linhas) * (col + 1)
    for lado in range(2):
        for j in range(len(linhas) - 1):
            for i in range(col):
                k = lado * bloco + j * (col + 1) + i
                face = (k, k + 1, k + col + 2, k + col + 1)
                F.append(face if lado else face[::-1])
    for j in range(len(linhas) - 1):
        for i in (0, col):
            k = j * (col + 1) + i
            face = (k, k + col + 1, k + col + 1 + bloco, k + bloco)
            F.append(face if i else face[::-1])
    for j in (0, len(linhas) - 1):
        for i in range(col):
            k = j * (col + 1) + i
            face = (k, k + bloco, k + bloco + 1, k + 1)
            F.append(face if j else face[::-1])
    lamina = malha_('lamina_curva_da_enxada', V, F, metal)
    lamina.parent = raiz
    lamina.data.materials.append(fio)
    for lado in range(2):
        for i in range(col):
            lamina.data.polygons[lado * (len(linhas) - 1) * col +
                                 (len(linhas) - 2) * col + i].material_index = 1
    bis = lamina.modifiers.new('fio_arredondado', 'BEVEL')
    bis.width = .0025
    bis.segments = 3

    materiais = [next(b for b in mt.node_tree.nodes
                      if b.type == 'BSDF_PRINCIPLED') for mt in (metal, fio)]
    for b in materiais:
        b.inputs['Emission Color'].default_value = (1, .155, .012, 1)

    def _maneja_v3baia1(q):
        ponta = alvo(q)
        mao = pega.location.copy()
        v = ponta - mao
        d = max(.205, v.length)
        eixo = v.normalized() if v.length > .001 else Vector((0, -1, 0))
        ang = math.asin(min(.98, .197 / d))
        rot = eixo.to_track_quat('Y', 'Z') @ Matrix.Rotation(
            ang, 4, 'X').to_quaternion()
        raiz.rotation_mode = 'QUATERNION'
        raiz.rotation_quaternion = rot
        raiz.location = ponta - rot @ Vector((0, -.047, -.197))
        calor = (vai(q, 172, 233) - vai(q, 268, 429))
        for i, b in enumerate(materiais):
            b.inputs['Emission Strength'].default_value = calor * (.62 + .19 * i)

    PRESOS.append(_maneja_v3baia1)
    return raiz


def _canteiro_v3baia1(golpes):
    nx, ny = 62, 38
    V, F = [], []
    terra = liso('terra_revolvida_v3baia1',
                 (.072, .034, .014), (.29, .142, .057), .93, 39)
    borda = liso('terra_da_margem_v3baia1',
                 (.16, .093, .045), (.37, .225, .105), .88, 47)
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            x = -1.51 + 1.20 * u
            y = -1.255 + .615 * v
            V.append((x, y, alt(x, y) - .035))
            if i and j:
                k = j * (nx + 1) + i
                F.append((k - nx - 2, k - nx - 1, k, k - 1))
    o = malha_('canteiro_aberto_com_enxada', V, F, terra)
    o.data.materials.append(borda)
    for j in range(ny):
        for i in range(nx):
            if min(i, nx - 1 - i) < 7 or min(j, ny - 1 - j) < 6:
                o.data.polygons[j * nx + i].material_index = 1
    C = np.array(V, dtype=np.float32)
    X, Y = C[:, 0].copy(), C[:, 1].copy()
    fundo = C[:, 2].copy()
    h = np.array([alt(x, y) for x, y, z in V], dtype=np.float32)
    ruido_ = np.array([nz(x * 12, y * 12, .9, 4)
                       for x, y, z in V], dtype=np.float32)
    margem = np.minimum((.60 - np.abs(X + .91)) / .115,
                        (.3075 - np.abs(Y + .9475)) / .085)
    margem = np.clip(margem + ruido_ * .15, 0, 1)
    crista = .061 * np.exp(-((np.abs(Y + .95) - .197) / .048) ** 2)
    crista += .040 * np.exp(-((np.abs(X + .91) - .475) / .063) ** 2)
    sulco = .031 * (np.exp(-((Y + .86) / .045) ** 2) +
                    np.exp(-((Y + 1.04) / .045) ** 2))
    topo_ = np.maximum(h + .025, .062 + .016 * ruido_)
    topo_ += crista - sulco + .012 * ruido_
    zonas = []
    for a, x, y in golpes:
        zonas.append((a, np.clip((.39 - np.abs(X - x)) / .15, 0, 1)))

    def _abre_v3baia1(q):
        andamento = np.zeros_like(X)
        for a, zona in zonas:
            andamento = np.maximum(andamento, zona * vai(q, a - 3, a + 16))
        C[:, 2] = fundo + (topo_ - fundo) * andamento * margem
        o.data.vertices.foreach_set('co', C.ravel())
        o.data.update()

    cada(_abre_v3baia1)
    g = random.Random(914)
    for a, x, y in golpes:
        for i in range(13):
            raio = g.uniform(.013, .036)
            c = malha_('torrao', *_bola(raio, 7, g), terra)
            X = x + g.uniform(-.125, .125)
            Y = y + g.uniform(-.045, .045)
            lado = -1 if i % 2 else 1
            A = Vector((X, Y, max(.04, alt(X, Y) + .025)))
            B = Vector((X + g.uniform(-.10, .10),
                        -.95 + lado * g.uniform(.17, .245), .115 + raio * .4))
            inicio = a + g.randint(0, 6)
            voo = g.randint(12, 23)
            cima = g.uniform(.055, .145)
            giro = g.uniform(-3.5, 3.5)
            c.scale = (1, .76, .68)

            def _terra_v3baia1(q, c=c, A=A, B=B, inicio=inicio,
                               voo=voo, cima=cima, giro=giro):
                u = s01((q - inicio) / voo)
                c.hide_render = q < inicio
                c.location = A.lerp(B, u) + Vector((0, 0, 4 * cima * u * (1 - u)))
                c.rotation_euler = (u * giro, u * giro * .42, u * giro * .8)

            cada(_terra_v3baia1)
    return o


def _forja_v3baia1(x, y, r, giro, a, b):
    antes = set(bpy.data.objects)
    abrigo(x, y, r, giro, 'pedra', False)
    pecas = [o for o in set(bpy.data.objects) - antes
             if o.type == 'MESH' and not o.parent]
    pecas.sort(key=lambda o: (o.location.z, o.location.x, o.name))
    pedras = [o for o in pecas if not o.name.startswith('casa')]
    montagem = []
    for i, o in enumerate(pedras):
        u = i / max(1, len(pedras) - 1)
        inicio = a + round((b - a - 23) * u)
        pos = o.location.copy()
        delta = Vector((pos.x - x, pos.y - y, 0))
        if delta.length > .001:
            delta.normalize()
        origem = pos + delta * (.19 + .035 * (i % 4))
        origem.z = alt(origem.x, origem.y) + .025
        montagem.append((o, origem, pos, o.scale.copy(),
                         o.rotation_euler.copy(), inicio))
    cascas = [(o, o.scale.copy()) for o in pecas if o.name.startswith('casa')]

    def _constroi_v3baia1(q):
        for o, origem, destino, escala, giro_, inicio in montagem:
            u = vai(q, inicio, inicio + 23)
            o.hide_render = q < inicio
            o.scale = escala * (.68 + .32 * vai(q, inicio, inicio + 7))
            o.location = origem.lerp(destino, u) + Vector(
                (0, 0, .125 * math.sin(math.pi * u)))
            o.rotation_euler = (giro_.x + .24 * (1 - u),
                                giro_.y, giro_.z + .31 * (1 - u))
        for o, escala in cascas:
            u = vai(q, a + 15, b)
            o.hide_render = u < .01
            o.scale = (escala.x, escala.y, escala.z * max(.001, u))

    cada(_constroi_v3baia1)


def _plateia_v3baia1(pontos, esc=.48):
    antes = set(bpy.data.objects)
    multidao('polvo', pontos, esc=esc, palido=.9)
    for o in set(bpy.data.objects) - antes:
        if o.instance_type == 'COLLECTION' and o.name.startswith('figura'):
            x, y = o.location.x, o.location.y
            r = .29 * esc
            apoio = max(alt(x + r * math.cos(i * math.pi / 4),
                            y + r * math.sin(i * math.pi / 4))
                        for i in range(8))
            o.location.z = max(alt(x, y), apoio - .012) + .009


def p_05a():
    lugar('baia', 'turvo',
          furos=[(-1.12, -.12, .48, .21), (.12, .18, .44, .2),
                 (1.32, .49, .5, .22)],
          valas=[(-1.12, -.12, .12, .18, .135, .13),
                 (.12, .18, 1.32, .49, .135, .13)],
          livre=lambda x, y: abs(x) > 3.5 or y > 2.65 or y < -3.4,
          pedras=38, sem=19)

    _agua_v3baia1([(-1.12, -.12, .49), (.12, .18, .45), (1.32, .49, .51)],
                  [(-1.12, -.12, .12, .18, .154),
                   (.12, .18, 1.32, .49, .154)], turva=True)

    for x, y, t, g in ((-2.20, .62, .43, .8), (-1.86, 1.37, .64, 2.9),
                       (-.97, 1.91, .32, 1.6), (.12, 2.12, .45, .1),
                       (1.12, 2.17, .57, 2.5), (2.31, 1.55, .39, 3.2),
                       (2.58, .91, .23, .4), (-2.07, -.71, .17, 2.3)):
        pedra(x, y, t, g, afunda=.37, achata=.78)

    px, py = _margem_v3baia1(-1.12, -.12, .48, -.045, .050)
    rx, ry = _margem_v3baia1(.12, .18, .44, -.035, .064)
    sx, sy = _margem_v3baia1(1.32, .49, .50, .055, .060)

    p = polvo(px, py, 289, .79, anel=True, passo=76, alto=.088, rota=[
        (1, px, py, 289), (43, px, py, 264), (82, px, py, 278),
        (111, px, py, 310), (151, px, py, 337),
        (202, px, py, 317), (253, px, py, 294),
        (298, px, py, 322), (351, px, py, 347),
        (412, px, py, 328), (467, px, py, 350),
        (524, px, py, 314), (576, px, py, 333), (D, px, py, 345)
    ])
    r = polvo(rx, ry, 248, .73, palido=.32, passo=94, alto=.073, rota=[
        (1, rx, ry, 248), (35, rx, ry, 269), (70, rx, ry, 242),
        (104, rx, ry, 219), (147, rx, ry, 253),
        (191, rx, ry, 234), (237, rx, ry, 208),
        (281, rx, ry, 241), (320, rx, ry, 270),
        (369, rx, ry, 303), (404, rx, ry, 326),
        (454, rx, ry, 303), (505, rx, ry, 325),
        (557, rx, ry, 289), (D, rx, ry, 313)
    ])
    s = polvo(sx, sy, 258, .81, palido=.65, passo=102, alto=.065, rota=[
        (1, sx, sy, 258), (56, sx, sy, 275), (106, sx, sy, 245),
        (158, sx, sy, 267), (209, sx, sy, 238),
        (268, sx, sy, 255), (309, sx, sy, 231),
        (346, sx, sy, 209), (382, sx, sy, 242),
        (424, sx, sy, 261), (464, sx, sy, 234),
        (508, sx, sy, 264), (546, sx, sy, 244),
        (584, sx, sy, 216), (D, sx, sy, 236)
    ])

    estado(r, 'doente', 1, D + 90, .77)
    estado(s, 'doente', 1, D + 90, .91)
    estado(r, 'caido', 70, 198, .72)
    estado(p, 'medo', 89, 278, .58)
    estado(s, 'caido', 363, 542, .86)
    estado(r, 'medo', 390, 502, .43)

    for z in (p, r, s):
        _gola_v3baia1(z)

    p.vida, r.vida, s.vida = 1.12, .78, .64
    r.frio, s.frio = .39, .55
    cada(lambda q: setattr(s, 'frio', .55 - .31 * vai(q, 510, 602)))

    tomba(r, [(1, 3), (38, 7), (62, 4), (76, 26), (96, 31),
              (132, 23), (165, 28), (213, 12), (258, 17),
              (302, 8), (361, 12), (402, 19), (443, 12),
              (498, 17), (555, 10), (D, 13)])
    tomba(s, [(1, -4), (60, -8), (112, -5), (178, -10),
              (247, -5), (301, -9), (343, -4), (368, -28),
              (389, -34), (428, -26), (466, -31), (507, -26),
              (547, -17), (584, -11), (D, -13)])
    tomba(p, [(1, 0), (88, 0), (109, -9), (148, -3),
              (198, 5), (241, 1), (289, -5), (337, 1),
              (399, -6), (458, 0), (511, 4), (567, 0), (D, 2)])

    def _agua_ponta_v3baia1(x, y, h=.012):
        return Vector((x, y, max(alt(x, y) + .012, -.021 + h)))

    braco(r, 0, lambda q: _agua_ponta_v3baia1(
        -.09 - .105 * vai(q, 58, 87), .135,
        .024 + .115 * (vai(q, 12, 48) - vai(q, 55, 79))),
        1, 116, sobra=.24)

    braco(p, 7, lambda q: _agua_ponta_v3baia1(
        mix(-.96, -.675, vai(q, 138, 211)),
        mix(-.164, -.015, vai(q, 138, 211)),
        .016 + .081 * (vai(q, 94, 140) - vai(q, 150, 188))
        + .118 * (vai(q, 235, 258) - vai(q, 265, 296))),
        77, 267, sobra=.21)

    braco(r, 1, lambda q: _agua_ponta_v3baia1(
        mix(-.175, -.343, vai(q, 174, 229)),
        mix(.118, .063, vai(q, 174, 229)),
        .018 + .075 * (vai(q, 158, 192) - vai(q, 206, 235))
        + .078 * (vai(q, 257, 283) - vai(q, 288, 320))),
        130, 289, sobra=.21)

    braco(r, 7, lambda q: _agua_ponta_v3baia1(
        .38 + .17 * vai(q, 286, 344), .278,
        .015 + .084 * (vai(q, 280, 313) - vai(q, 320, 353))),
        245, 377, sobra=.24)

    braco(s, 0, lambda q: _agua_ponta_v3baia1(
        1.155 - .192 * vai(q, 314, 371),
        .455 - .035 * vai(q, 322, 374),
        .017 + .129 * (vai(q, 291, 334) - vai(q, 346, 369))),
        255, 417, sobra=.23)

    braco(s, 7, lambda q: _agua_ponta_v3baia1(
        1.58 - .12 * vai(q, 477, 557),
        .435 + .065 * vai(q, 471, 557),
        .015 + .064 * (vai(q, 506, 545) - vai(q, 554, 600))),
        405, 575, sobra=.28)

    braco(p, 6, lambda q: _agua_ponta_v3baia1(
        -.762 + .07 * vai(q, 443, 504), .047,
        .012 + .104 * (vai(q, 412, 459) - vai(q, 478, 531))),
        366, 518, sobra=.25)

    p.olhe = [(1, (-1.13, -.23, .07)), (48, (-.99, -.15, .055)),
              (94, r), (139, (-.78, -.035, .05)),
              (186, (-.56, .015, .045)), (229, r),
              (262, (-.72, -.035, .09)), (306, r), (354, s),
              (403, r), (452, s), (496, (1.37, sy, 1.8)),
              (548, s), (594, r)]
    r.olhe = [(1, (-.09, .135, .08)), (47, p),
              (75, (.04, .13, .04)), (122, p),
              (171, (-.33, .067, .04)), (213, (-.53, .02, .04)),
              (251, p), (296, (.43, .28, .04)), (341, s),
              (390, s), (439, (.66, .315, .04)),
              (488, (1.37, sy, 1.7)), (536, s), (588, p)]
    s.olhe = [(1, (1.31, .42, .053)), (55, r),
              (105, (1.49, .43, .06)), (159, r),
              (213, (.88, .36, .05)), (271, r),
              (311, (1.055, .418, .05)), (350, (.94, .38, .045)),
              (389, (1.27, .44, .045)), (435, r),
              (476, (sx, sy, 1.95)), (526, (sx, sy, 1.27)),
              (562, r), (601, (1.43, .46, .06))]

    p.susto = [94, 257, 405]
    r.susto = [65, 233, 389]
    s.susto = [116, 347]
    p.sacode = [130, 283, 438, 565]
    r.sacode = [42, 151, 278, 416, 546]
    s.sacode = [82, 190, 324, 448, 575]
    facho('claude', s, 465, D + 90, forte=1.23, raio=.53)

    cena(1, 154, (.075, .245, .14, 1.12), 'aberto',
         mundo=_contraluz_baia1(276, 291), altura=3.65,
         lente=50, deriva=-8, aproxima=.105, desloc=0, f=7.1)
    cena(155, 307, (-.505, .015, .067, .86), 'busto',
         mundo=276, altura=2.15, lente=82, deriva=7,
         aproxima=.075, desloc=0, f=8)
    cena(308, 462, (sx, sy - .115, .205, .725), 'inteiro',
         mundo=292, altura=1.47, lente=78, deriva=-9,
         aproxima=.065, desloc=0, f=6.3)
    cena(463, D, (.14, .29, .215, 1.05), 'aberto',
         mundo=_contraluz_baia1(245, 258), altura=2.02,
         lente=58, deriva=9, aproxima=-.105, desloc=0, f=7.1)


def p_08d():
    lugar('praia', 'cinza',
          livre=lambda x, y: abs(x) > 6.8 or y < -5.9,
          pedras=16, sem=31, sobe=(4.3, .80, 11.5))
    vulcao()
    _poeira_v3baia1()

    fila = []
    for i in range(8):
        y0 = .41 + (7 - i) * 1.245
        x0 = -.49 + .071 * y0
        passos = []
        for q in list(range(1, D, 57)) + [D]:
            d = .35 * (q - 1) / FPS
            Y = y0 + d * .9975
            X = x0 + d * .071 + .034 * math.sin(.66 * Y + .31 * i)
            G = 86 + 2.4 * math.cos(.66 * Y + .31 * i)
            passos.append((q, X, Y, G))
        escala = .81 if i == 0 else .705 + .027 * (i % 3)
        z = polvo(esc=escala, palido=.9, passo=63 + 4 * (i % 4),
                  alto=.102 + .008 * (i % 3), rota=passos)
        z.vida = .96 + .055 * (i % 3)
        z.olhe = []
        for q in range(1 + i * 2, D, 68):
            y = y0 + .35 * (q - 1) / FPS
            z.olhe.append((q, (-.49 + .071 * (y + .91),
                               y + .91, .07 + .075 * (q % 3))))
        z.sacode = [54 + 7 * i, 196 + 9 * i, 374 + 6 * i, 506 + 5 * i]
        z.frio = .09 + .018 * (i % 3)
        if i >= 2:
            estado(z, 'fome', 74 + 19 * i, D + 90, .25 + .038 * i)
        fila.append(z)

    professor = polvo(esc=.77, palido=.9, passo=67, alto=.105, rota=[
        (1, -.53, -.94, 83), (53, -.492, -.641, 83),
        (105, -.447, -.341, 81), (158, -.401, -.038, 81),
        (182, -.401, -.038, 29), (207, -.401, -.038, 337),
        (245, -.401, -.038, 323), (278, -.401, -.038, 343),
        (303, -.401, -.038, 26), (327, -.401, -.038, 85),
        (386, -.372, .304, 85), (444, -.342, .641, 85),
        (506, -.306, 1.001, 84), (D, -.258, 1.452, 84)
    ])
    aluno = polvo(esc=.70, palido=.9, passo=77, alto=.087, rota=[
        (1, .175, -1.568, 76), (59, .258, -1.242, 76),
        (116, .338, -.920, 76), (171, .415, -.609, 76),
        (222, .483, -.320, 76), (244, .505, -.201, 81),
        (266, .505, -.201, 139), (293, .505, -.201, 185),
        (322, .505, -.201, 152), (345, .505, -.201, 128),
        (371, .413, -.081, 128), (389, .383, -.041, 128),
        (412, .383, -.041, 124), (434, .383, -.041, 116),
        (486, .251, .230, 116), (540, .119, .515, 114),
        (D, .025, .751, 109)
    ])
    fila.extend((professor, aluno))

    professor.vida = 1.15
    aluno.vida = .83
    professor.frio, aluno.frio = .13, .23
    estado(professor, 'fome', 282, D + 90, .37)
    estado(aluno, 'fome', 1, D + 90, .69)
    estado(aluno, 'caido', 377, 440, .86)

    def _passo_v3baia1(z, q, frente, lado, altura):
        x, y, g, *h = z.onde(q)
        X = x + frente * math.cos(g) - lado * math.sin(g)
        Y = y + frente * math.sin(g) + lado * math.cos(g)
        return _ponto_baia(X, Y, altura)

    braco(professor, 7, lambda q: _passo_v3baia1(
        professor, q, .37, -.16,
        .025 + .15 * (vai(q, 18, 55) - vai(q, 68, 106))),
        1, 90, sobra=.24)
    braco(aluno, 7, lambda q: _passo_v3baia1(
        aluno, q, .33, .15,
        .022 + .118 * (vai(q, 42, 79) - vai(q, 92, 129))),
        19, 112, sobra=.25)

    _risco_baia1(professor, 0, .018, -.332, .187, 1.68,
                 202, 282, 290, giro=137)

    braco(aluno, 0, lambda q: _ponto_baia(
        .246 + .044 * math.cos(5.9 * vai(q, 247, 305)),
        -.332 + .064 * math.sin(5.9 * vai(q, 247, 305)),
        .017 + .072 * (1 - vai(q, 235, 263))
        + .078 * vai(q, 304, 325)),
        193, 307, sobra=.23)

    braco(aluno, 6, lambda q: _passo_v3baia1(
        aluno, q, .30, -.155,
        .018 + .077 * (vai(q, 326, 353) - vai(q, 364, 384))),
        303, 393, sobra=.24)

    tomba(professor, [(1, 0), (51, -4), (87, 3), (130, 0),
                      (176, 4), (215, 9), (251, 5), (284, 9),
                      (312, 0), (369, -4), (401, 5), (434, 0),
                      (497, -4), (550, 3), (D, 0)])
    tomba(aluno, [(1, 0), (58, -4), (107, 3), (162, -6),
                  (215, 2), (256, -8), (285, -4), (324, 2),
                  (353, 5), (368, 1), (383, 27), (394, 36),
                  (412, 30), (431, 18), (458, 5), (488, 0),
                  (525, -5), (557, 3), (D, 0)])

    professor.olhe = [
        (1, fila[7]), (45, (-.26, .36, .15)), (88, aluno),
        (137, (.018, -.332, .04)), (176, aluno),
        (202, (.018, -.332, .025)), (243, (.12, -.386, .022)),
        (280, aluno), (307, fila[7]), (350, (-.31, 1.36, .13)),
        (402, aluno), (438, fila[7]), (497, (-.22, 2.31, .16)),
        (549, fila[7])
    ]
    aluno.olhe = [
        (1, professor), (66, (-.31, -.251, .12)), (106, professor),
        (162, (.018, -.332, .03)), (207, professor),
        (228, (.018, -.332, .026)), (266, (.102, -.376, .018)),
        (298, professor), (337, (-.37, .61, .05)),
        (375, (.287, .025, .015)), (406, professor),
        (449, (-.24, .92, .13)), (494, professor),
        (548, (-.22, 1.68, .15)), (578, professor)
    ]
    professor.sacode = [46, 127, 183, 284, 402, 485, 552]
    aluno.sacode = [70, 151, 213, 308, 449, 526]
    professor.susto = [401]
    aluno.susto = [225, 373]

    luz((1, .84, .64), 1.25, -1.85, 3.4, 92, 3.8, (0, .42, .2))

    cena(1, 155, (-.25, 1.85, .24, 1.62), 'aberto',
         mundo=310, altura=2.32, lente=39, deriva=-6,
         aproxima=.095, desloc=0, f=8)
    cena(156, 315, (.02, -.232, .145, 1.62), 'busto',
         mundo=_contraluz_baia1(268, 283), altura=1.62,
         lente=73, deriva=8, aproxima=.075, desloc=0, f=7.1)
    cena(316, D, (-.085, 1.36, .22, 1.49), 'inteiro',
         mundo=282, altura=1.03, lente=36, deriva=-7,
         aproxima=-.19, desloc=0, f=8)


def p_09g():
    lugar('baia', furos=[(.84, 1.4, .58, .23), (2.18, -.69, .56, .22)],
          valas=[(-1.21, -.86, -.62, -.86, .062, .058),
                 (-1.21, -1.04, -.62, -1.04, .062, .058)],
          livre=lambda x, y: abs(x) > 5.4 or y > 4.5 or y < -4.6,
          pedras=30, sem=23)
    vulcao()
    _agua_v3baia1([(.84, 1.4, .59), (2.18, -.69, .57)], nivel=-.024)

    abrigo(-1.22, 1.66, .72, 275, 'pedra', False)
    braseiro = fogo(-1.33, .32, .405, forca=37)
    braseiro['k'] = lambda q: (
        .77 + .38 * (vai(q, 121, 198) - vai(q, 253, 322))
        + .085 * math.sin(.081 * q)
    )

    _forja_v3baia1(2.43, 1.83, .72, 252, 536, 658)
    antes = set(bpy.data.objects)
    copia = fogo(2.17, .78, .405, forca=38)
    lenha = sorted((o for o in set(bpy.data.objects) - antes
                    if o.name.startswith('lenha')), key=lambda o: o.name)
    for i, o in enumerate(lenha):
        fim = o.location.copy()
        inicio = 556 + 8 * i
        origem = Vector((fim.x + (.25 if i % 2 else -.25),
                         fim.y - .18, fim.z + .018))

        def _lenha_v3baia1(q, o=o, fim=fim, inicio=inicio, origem=origem):
            u = vai(q, inicio, inicio + 22)
            o.hide_render = q < inicio
            o.location = origem.lerp(fim, u) + Vector(
                (0, 0, .074 * math.sin(math.pi * u)))

        cada(_lenha_v3baia1)
    copia['k'] = lambda q: vai(q, 605, 654) * (
        .94 + .12 * math.sin(q * .093))

    z = pinguim(esc=1.20, penas_=False, rota=[
        (1, -.272, 1.191, 262), (56, -.327, .800, 262),
        (116, -.387, .373, 262), (128, -.399, .289, 262),
        (159, -.399, .289, 251), (198, -.399, .289, 242),
        (231, -.399, .289, 250), (251, -.399, .289, 269),
        (289, -.404, .016, 269), (329, -.409, -.272, 269),
        (352, -.409, -.272, 249), (377, -.409, -.272, 258),
        (406, -.409, -.272, 274), (442, -.409, -.272, 294),
        (489, -.409, -.272, 325), (536, -.409, -.272, 305),
        (581, -.409, -.272, 276), (627, -.409, -.272, 302),
        (672, -.409, -.272, 329), (D, -.409, -.272, 335)
    ])
    garra(z)
    z.fecha = lambda q: .84 + .14 * (
        vai(q, 119, 165) - vai(q, 432, 505))
    z.vida = .87
    _inclina_baia1(z, [
        (19, 47, 77, 7), (115, 156, 184, 16),
        (185, 224, 254, 22), (278, 306, 323, 9),
        (324, 344, 358, 27), (358, 374, 388, 29),
        (388, 405, 429, 25), (455, 488, 524, 11),
        (546, 580, 614, 14), (631, 665, 696, 8)
    ])

    golpes = [(344, -1.245, -.866), (374, -.939, -1.035),
              (405, -.624, -.878)]
    _canteiro_v3baia1(golpes)

    def _fio_v3baia1(q):
        x, y, g, *h = z.onde(q)
        transporte = _ponto_baia(x - .832, y - .251,
                                 .401 + .032 * math.sin(q * .103))
        fogo_ = _ponto_baia(-1.33, .32, .145 +
                             .032 * math.sin(q * .074))
        quente = vai(q, 120, 177) - vai(q, 239, 273)
        ponta = transporte.lerp(fogo_, quente)
        if q < 282:
            return ponta
        chaves = [
            (282, transporte),
            (305, _ponto_baia(-1.275, -.651, .385)),
            (325, _ponto_baia(-1.245, -.822, .392)),
            (344, Vector((-1.245, -.866, .056))),
            (351, Vector((-1.245, -.792, .081))),
            (359, _ponto_baia(-1.109, -.892, .363)),
            (374, Vector((-.939, -1.035, .054))),
            (381, Vector((-.939, -.952, .086))),
            (390, _ponto_baia(-.793, -.892, .351)),
            (405, Vector((-.624, -.878, .057))),
            (413, Vector((-.624, -.798, .092))),
            (433, _ponto_baia(-.876, -.643, .256)),
            (463, _ponto_baia(-1.212, -.525, .051)),
            (516, _ponto_baia(-1.225, -.518, .035)),
            (574, _ponto_baia(-1.204, -.537, .043)),
            (634, _ponto_baia(-1.222, -.526, .034)),
            (D, _ponto_baia(-1.225, -.520, .032))
        ]
        for (a, A), (b, B) in zip(chaves, chaves[1:]):
            if q <= b:
                return A.lerp(B, vai(q, a, b))
        return chaves[-1][1]

    _enxada_v3baia1(z, _fio_v3baia1)

    p = polvo(esc=.80, palido=.9, anel=True, passo=73, alto=.095, rota=[
        (1, .61, .08, 157), (64, .61, .08, 174),
        (127, .61, .08, 192), (181, .61, .08, 171),
        (233, .61, .08, 187), (292, .61, .08, 208),
        (348, .61, .08, 223), (395, .61, .08, 209),
        (432, .61, .08, 231), (465, .61, .08, 193),
        (493, .61, .08, 133), (519, .61, .08, 54),
        (536, .61, .08, 26), (591, .899, .221, 26),
        (646, 1.187, .362, 26), (D, 1.475, .503, 26)
    ])
    r = polvo(esc=.69, palido=.9, passo=78, alto=.088, rota=[
        (1, 1.12, 2.02, 228), (63, 1.12, 2.02, 246),
        (119, 1.12, 2.02, 224), (178, 1.12, 2.02, 242),
        (237, 1.12, 2.02, 221), (291, 1.12, 2.02, 239),
        (352, 1.12, 2.02, 252), (407, 1.12, 2.02, 230),
        (450, 1.12, 2.02, 251), (484, 1.12, 2.02, 268),
        (523, 1.12, 2.02, 295), (551, 1.12, 2.02, 309),
        (599, 1.298, 1.804, 309), (635, 1.298, 1.804, 338),
        (671, 1.298, 1.804, 317), (D, 1.298, 1.804, 302)
    ])
    s = polvo(esc=.63, palido=.9, passo=68, alto=.086, rota=[
        (1, 2.81, -.05, 171), (65, 2.81, -.05, 188),
        (131, 2.81, -.05, 164), (195, 2.81, -.05, 182),
        (255, 2.81, -.05, 171), (318, 2.81, -.05, 196),
        (374, 2.81, -.05, 211), (427, 2.81, -.05, 186),
        (467, 2.81, -.05, 167), (508, 2.81, -.05, 144),
        (548, 2.81, -.05, 111), (579, 2.745, .119, 111),
        (616, 2.668, .321, 111), (651, 2.668, .321, 139),
        (D, 2.668, .321, 156)
    ])

    braco(p, 0, lambda q: _ponto_baia(
        .253 - .125 * vai(q, 365, 412),
        -.129 - .126 * vai(q, 377, 422),
        .022 + .154 * (vai(q, 356, 395) - vai(q, 403, 428))),
        323, 438, sobra=.24)

    braco(p, 7, lambda q: _ponto_baia(
        1.116 + .646 * vai(q, 548, 665),
        .321 + .336 * vai(q, 550, 665),
        .028 + .118 * (vai(q, 542, 585) - vai(q, 608, 646))),
        508, 659, sobra=.23)

    braco(r, 0, lambda q: _ponto_baia(
        .90 - .08 * vai(q, 385, 450), 1.69,
        .029 + .118 * (vai(q, 390, 427) - vai(q, 440, 478))),
        348, 465, sobra=.25)

    braco(r, 7, lambda q: _ponto_baia(
        1.545 + .215 * vai(q, 548, 603), 1.626,
        .065 + .252 * vai(q, 561, 630)
        + .037 * math.sin(q * .107)),
        505, 648, sobra=.23)

    braco(s, 0, lambda q: _ponto_baia(
        2.554 - .172 * vai(q, 553, 608),
        .271 + .242 * vai(q, 548, 604),
        .025 + .093 * (vai(q, 536, 568) - vai(q, 585, 611))),
        506, 611, sobra=.24)

    tomba(p, [(1, 0), (79, -3), (146, 2), (206, -5), (273, 1),
              (327, 5), (361, 9), (392, 4), (420, 12), (449, 3),
              (482, -4), (512, 0), (572, 5), (627, -3), (D, 2)])
    tomba(r, [(1, 0), (94, 3), (167, -4), (228, 0), (309, 3),
              (382, 0), (446, 9), (474, 2), (530, 0), (589, 6),
              (646, 2), (D, 0)])
    tomba(s, [(1, 2), (85, -2), (165, 3), (241, 0), (310, -3),
              (388, 1), (464, 8), (498, 1), (558, -3),
              (612, 6), (665, -2), (D, 1)])

    z.olhe = [
        (1, (-1.33, .32, .19)), (55, (-1.13, .44, .35)),
        (108, (-1.33, .32, .24)), (154, (-1.33, .32, .12)),
        (206, (-1.31, .31, .145)), (249, (-1.21, -.86, .025)),
        (299, (-1.245, -.866, .06)), (343, (-1.245, -.866, .02)),
        (368, (-.939, -1.035, .03)), (398, (-.624, -.878, .03)),
        (434, p), (481, p), (528, r),
        (573, (-.91, -.94, .05)), (621, (2.17, .78, .16)),
        (664, p), (694, (2.17, .78, .31))
    ]
    p.olhe = [
        (1, z), (53, (-1.22, .39, .38)), (108, z),
        (156, (-1.33, .32, .22)), (204, (-1.33, .32, .13)),
        (253, z), (295, (-1.245, -.866, .09)),
        (345, (-1.245, -.866, .03)), (377, (-.939, -1.035, .04)),
        (405, (-.624, -.878, .04)), (431, z),
        (457, r), (479, (.61, .08, 2.05)),
        (510, s), (541, (2.43, 1.83, .31)),
        (586, r), (625, (2.17, .78, .11)),
        (662, s), (692, (2.17, .78, .31))
    ]
    r.olhe = [
        (1, z), (72, p), (127, z), (187, (-1.33, .32, .21)),
        (245, z), (302, (-1.22, -.86, .065)),
        (365, p), (413, (-.624, -.878, .04)),
        (451, p), (486, (1.12, 2.02, 2.2)),
        (520, (2.43, 1.83, .22)), (562, p),
        (598, (1.76, 1.63, .19)), (637, (2.43, 1.83, .47)),
        (678, (2.17, .78, .26))
    ]
    s.olhe = [
        (1, p), (63, z), (117, p), (178, (-1.33, .32, .17)),
        (237, z), (297, p), (354, (-1.22, -.86, .04)),
        (409, z), (447, p), (475, r),
        (505, (2.81, -.05, 2.12)), (544, (2.17, .78, .07)),
        (581, (2.38, .51, .06)), (619, p),
        (653, (2.17, .78, .25)), (686, r)
    ]

    z.sacode = [79, 268, 443, 602]
    p.susto = [213, 364, 425]
    r.susto = [236, 449]
    s.susto = [257, 468]
    p.sacode = [118, 277, 398]
    r.sacode = [143, 304, 421]
    s.sacode = [166, 328, 443]

    converte(p, 'claude', 'gemini', 468)
    converte(r, 'claude', 'gemini', 491)
    converte(s, 'claude', 'gemini', 514)

    _plateia_v3baia1([
        (-4.82, 3.58, 321), (-4.08, 3.91, 311),
        (-3.34, 3.63, 305), (-2.59, 3.94, 295),
        (-1.84, 3.68, 281), (-1.09, 3.91, 271),
        (-.32, 3.72, 277), (.45, 4.05, 281),
        (1.25, 3.77, 262), (2.07, 4.03, 248),
        (2.93, 3.74, 237), (3.76, 3.97, 226)
    ], esc=.51)

    cena(1, 208, (-.875, .463, .535, 1.29), 'inteiro',
         mundo=_contraluz_baia1(231, 249), altura=1.12,
         lente=64, deriva=9, aproxima=.135, desloc=0, f=6.3)
    cena(209, 401, (-1.02, -.345, .235, 2.10), 'busto',
         mundo=257, altura=1.23, lente=72,
         deriva=10, aproxima=.075, desloc=0, f=8)
    cena(402, 551, p, 'olhos',
         mundo=226, altura=1.18, lente=89, deriva=8,
         aproxima=-.16, desloc=.055, f=6.3)
    cena(552, D, (1.985, .865, .345, 1.055), 'aberto',
         mundo=_contraluz_baia1(259, 281), altura=1.87,
         lente=52, deriva=-9, aproxima=.085, desloc=0, f=7.1)


def p_12h():
    lugar('baia', furos=[(-.77, -.59, .43, .19)],
          livre=lambda x, y: abs(x) > 5.1 or y > 4.15 or y < -4.1,
          pedras=28, sem=41)
    _agua_v3baia1([(-.77, -.59, .445)], nivel=-.019)

    for x, y, t, g in ((-1.79, .39, .29, 1.4),
                       (-2.09, 1.04, .39, .7),
                       (-1.42, 1.58, .25, 2.6),
                       (.15, 1.94, .22, .2),
                       (2.57, 1.72, .32, 2.1)):
        pedra(x, y, t, g, afunda=.40, achata=.72)

    px, py = _margem_v3baia1(-.77, -.59, .43, -.115, .047, -.019)
    p = polvo(esc=.77, palido=.9, anel=True, passo=89, alto=.066, rota=[
        (1, px, py, 12), (31, px, py, 23),
        (60, px, py, 10), (82, px, py, 28),
        (106, px, py, 15), (141, px, py, 30),
        (183, px, py, 18), (219, px, py, 33),
        (D, px, py, 25)
    ])
    p.vida = .67

    z = pinguim(esc=1.2, penas_=False, rota=[
        (1, .34, .09, 202), (19, .34, .09, 195),
        (43, .34, .09, 203), (61, .34, .09, 209),
        (78, .34, .09, 252), (94, .34, .09, 311),
        (109, .34, .09, 363), (121, .34, .09, 393),
        (161, .582, .247, 393), (205, .848, .420, 393),
        (D, 1.120, .597, 393)
    ])
    garra(z)
    z.vida = .80
    z.fecha = lambda q: .32 + .34 * (vai(q, 17, 41) - vai(q, 48, 74))
    _inclina_baia1(z, [(4, 16, 26, 8), (22, 43, 66, 36),
                       (80, 94, 111, 6), (149, 168, 191, 5)])

    antes = getattr(z, 'livre', None)

    def _agradece_v3baia1(s, q):
        if antes:
            antes(s, q)
        v = vai(q, 20, 42) - vai(q, 46, 68)
        _gira(s, 'tronco', (1, 0, 0), 11 * v)
        _gira(s, 'peito', (1, 0, 0), 4 * v)
        _gira(s, 'asa_1.R', (0, 0, 1), -8 * v)
        _gira(s, 'asa_1.L', (0, 0, 1), 5 * v)

    z.livre = _agradece_v3baia1

    def _despedida_v3baia1(q):
        u = vai(q, 52, 83) - vai(q, 90, 127)
        X = px + .315 + .058 * u
        Y = py - .106 + .044 * u
        return Vector((X, Y, max(alt(X, Y) + .018, -.006) + .095 * u))

    braco(p, 0, _despedida_v3baia1, 13, 105, sobra=.27)
    tomba(p, [(1, 0), (36, 1), (57, 0), (75, -10),
              (87, -8), (108, -2), (147, 1),
              (184, -4), (216, 1), (D, 0)])

    z.olhe = [(1, p), (17, (px + .18, py - .08, .13)),
              (33, p), (55, p), (73, (.93, -.1, .35)),
              (99, (2.34, .67, .44)), (130, (3.23, 1.81, .4)),
              (173, None), (208, (3.36, 2.08, .36)), (239, None)]
    p.olhe = [(1, z), (29, (.27, .055, .47)),
              (60, z), (88, (.34, .09, .78)), (112, z),
              (153, (.66, .295, .81)), (185, z),
              (221, (1.26, .704, .75)), (244, z)]
    p.sacode = [64, 193]
    z.sacode = [115]

    _plateia_v3baia1([
        (-4.39, 2.73, 330), (-3.75, 3.12, 313),
        (-3.04, 3.4, 303), (-2.32, 3.34, 281),
        (-1.59, 3.53, 267), (1.65, 3.48, 255),
        (2.34, 3.24, 240), (3.03, 3.38, 226),
        (3.73, 3.05, 214), (4.36, 2.74, 205)
    ], esc=.48)

    cena(1, 68, z, 'busto', mundo=229, altura=1.06,
         lente=77, deriva=-5, aproxima=.055, desloc=.065, f=6.3)
    cena(69, 100, (px + .025, py - .075, .184, .73), 'inteiro',
         mundo=326, altura=1.75, lente=72, deriva=5,
         aproxima=.045, desloc=0, f=7.1)
    cena(101, D, (.085, -.025, .33, .925), 'aberto',
         mundo=293, altura=1.94, lente=48, deriva=-12,
         aproxima=-.18, desloc=0, f=8)
