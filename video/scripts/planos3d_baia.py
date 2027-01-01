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


def p_03c():
    a, b, c, d = _tempos_baia(.13, .39, .62, .88)
    lugar('praia', mar=True, furos=[(-1.25, .85, .62, .22)], livre=_livre_baia)
    vulcao()
    _mare_baia0(.05, 5.8, 1.31, 3.15, 24, 294)

    antes = set(bpy.data.objects)
    p = polvo(.04, .07, 280, .96, perna=False, tom=(1, .94, .91),
              passo=86, alto=.085,
              rota=[(1, .04, 1.91, 270), (65, .04, 1.54, 270),
                    (128, .04, 1.18, 270), (181, .04, .88, 270),
                    (225, .04, .63, 270), (264, .04, .41, 270),
                    (292, .04, .25, 270), (315, .04, .25, 283),
                    (348, .08, .065, 283), (372, .08, .065, 277),
                    (401, .08, .065, 251), (433, .08, .065, 263),
                    (D, .08, .065, 281)])

    def _pulso_baia0(q):
        primeiro = vai(q, 18, 83) - vai(q, 83, 155)
        segundo = vai(q, 154, 230) - vai(q, 230, 291)
        esforco = vai(q, 295, 341) - vai(q, 352, 382)
        disfarce = vai(q, 399, 433) - vai(q, 433, 465)
        return (.105 * primeiro + .145 * segundo + .095 * esforco
                - .115 * vai(q, 348, 376) + .058 * disfarce
                + .009 * math.sin(q * .105))

    _manto_baia(antes, _pulso_baia0)

    r = polvo(1.18, 1.39, 253, .73, perna=False, passo=74,
              rota=[(1, 1.18, 1.39, 253), (62, 1.08, 1.05, 253),
                    (121, .99, .72, 253), (174, .91, .43, 253),
                    (225, .91, .43, 213), (275, .91, .43, 197),
                    (322, .91, .43, 208), (368, .91, .43, 194),
                    (391, .91, .43, 160), (420, 1.06, .50, 161),
                    (D, 1.30, .64, 178)])
    s = polvo(-1.24, .93, 15, .58, perna=False, passo=81,
              rota=[(1, -1.24, .93, 15), (71, -1.24, .93, 346),
                    (144, -1.24, .93, 319), (221, -1.24, .93, 340),
                    (288, -1.24, .93, 325), (352, -1.24, .93, 344),
                    (397, -1.24, .93, 305), (D, -1.24, .93, 327)])

    for k, sinal in ((0, 1), (7, -1)):
        braco(p, k, lambda q, sinal=sinal: _ponto_baia(
            .06 + sinal * mix(.30, .61, vai(q, 342, 380)),
            mix(-.19, -.42, vai(q, 299, 351)),
            .023 + .15 * (vai(q, 268, 327) - vai(q, 342, 371))),
              232, D, sobra=.32)
    braco(p, 2, lambda q: _ponto_baia(
        .51, mix(.65, .26, vai(q, 209, 281)),
        .025 + .09 * (vai(q, 207, 260) - vai(q, 304, 355))),
          157, 367, sobra=.23)
    braco(r, 7, _ponto_baia(.51, .19, .105), 288, 367, sobra=.21)
    braco(s, 0, _ponto_baia(-.74, .63, .075), 307, 399, sobra=.22)

    p.olhe = [(1, (.04, .72, .06)), (70, r), (126, (.04, .11, .02)),
              (188, (0, -.55, .16)), (244, r), (284, (.08, -.42, .02)),
              (332, (.08, -.65, .02)), (376, (.42, -.21, .01)),
              (413, r), (443, (0, -.56, .19))]
    r.olhe = [(1, p), (83, (.04, .89, .03)), (153, p),
              (240, (.30, .08, .03)), (310, p),
              (372, (.32, -.24, .015)), (406, p), (454, None)]
    s.olhe = [(1, p), (113, r), (195, p), (290, r), (385, p)]
    p.sacode = [105, 250, 424]
    r.sacode = [129, 269]
    p.susto = [351]
    r.susto = [373]
    s.susto = [391]
    estado(p, 'caido', 354, 420, .95)
    estado(r, 'medo', 373, 431, .58)
    tomba(p, [(1, 0), (83, 3), (142, 0), (228, -4), (281, 0),
              (315, 7), (341, 3), (350, 5), (366, 36), (389, 30),
              (413, 24), (441, 9), (D, 5)])
    tomba(r, [(1, 0), (348, 0), (371, 0), (384, -13),
              (413, -6), (449, 0)])
    luz((1, .91, .76), 1.55, .36, 1.65, 125, 1.6, (0, 0, .32))
    luz((.77, .88, 1), -.7, -1.9, 1.15, 82, 2.5, (0, 0, .25))

    cena(1, 156, [p, r], 'aberto', mundo=_lado_baia0(186, 201),
         altura=.18, lente=65, deriva=-8, aproxima=.16, desloc=.14)
    cena(157, 311, p, 'busto', lado=76, altura=.53, lente=98,
         deriva=9, aproxima=.12, desloc=.07)
    cena(312, D, [p, r], 'inteiro', mundo=228, altura=.12, lente=67,
         deriva=7, aproxima=-.09, desloc=.10)


def p_05a():
    a, b, c, d, e = _tempos_baia(.12, .34, .48, .68, .89)
    lugar('baia', 'turvo',
          furos=[(-1.12, -.12, .48, .21), (.12, .18, .44, .2),
                 (1.32, .49, .5, .22)],
          valas=[(-1.12, -.12, .12, .18, .135, .13),
                 (.12, .18, 1.32, .49, .135, .13)], livre=_livre_baia)

    def _turva_baia0(q, u, v):
        avanço = vai(q, 27, 385)
        X = mix(-1.50, 1.72, u)
        Y = -.12 + (X + 1.12) * (.30 / 1.24 if X < .12 else .31 / 1.20)
        largura = .105
        for cx, r in ((-1.12, .38), (.12, .35), (1.32, .40)):
            largura += .73 * r * math.exp(-((X - cx) / (.80 * r)) ** 4)
        Y += (2 * v - 1) * largura
        Y += .012 * math.sin(u * 27 - q * .045)
        borda = avanço - u + .027 * math.sin(v * 8 + q * .031)
        k = suave(s01((borda + .025) / .055))
        margem = suave(min(1, min(v, 1 - v) * 9))
        margem *= suave(min(1, min(u, 1 - u) * 25))
        h = alt(X, Y)
        Z = max(-.051, h + .008)
        Z += .0028 * math.sin(u * 44 - q * .085 + 3 * v)
        return X, Y, mix(min(h - .027, -.09), Z, k * margem)

    _lamina_baia0('agua_turva', 106, 16, _turva_baia0,
                  (.105, .096, .052), (.305, .255, .125), .24)

    p = polvo(-1.12, .68, 274, .83, anel=True, passo=74,
              rota=[(1, -1.12, .68, 274), (48, -1.12, .68, 258),
                    (102, -1.12, .68, 278), (151, -1.12, .68, 307),
                    (180, -1.15, .84, 302), (230, -1.15, .84, 325),
                    (291, -1.15, .84, 346), (346, -1.15, .84, 315),
                    (401, -1.15, .84, 336), (463, -1.15, .84, 359),
                    (523, -1.15, .84, 326), (578, -1.15, .84, 302),
                    (D, -1.15, .84, 321)])
    r = polvo(.12, 1.02, 265, .74, palido=.32, passo=91,
              rota=[(1, .12, 1.02, 265), (58, .12, 1.02, 248),
                    (112, .12, 1.02, 268), (166, .12, 1.02, 237),
                    (204, .12, 1.02, 260), (237, .12, 1.02, 284),
                    (284, .12, 1.02, 251), (349, .12, 1.02, 271),
                    (409, .12, 1.02, 298), (470, .12, 1.02, 274),
                    (530, .12, 1.02, 305), (589, .12, 1.02, 280),
                    (D, .12, 1.02, 263)])
    s = polvo(1.37, 1.34, 257, .81, palido=.65, passo=102,
              rota=[(1, 1.37, 1.34, 257), (68, 1.37, 1.34, 276),
                    (130, 1.37, 1.34, 252), (190, 1.37, 1.34, 270),
                    (249, 1.37, 1.34, 242), (309, 1.37, 1.34, 258),
                    (366, 1.37, 1.34, 233), (415, 1.37, 1.34, 255),
                    (467, 1.37, 1.34, 274), (527, 1.37, 1.34, 251),
                    (576, 1.37, 1.34, 230), (D, 1.37, 1.34, 245)])

    braco(p, 0, lambda q: _ponto_baia(
        mix(-.88, -1.04, vai(q, 124, 169)),
        mix(.09, .37, vai(q, 124, 169)),
        .024 + .18 * (vai(q, 115, 145) - vai(q, 158, 192))),
          1, 162, sobra=.28)
    braco(p, 7, _ponto_baia(-.54, .22, .17), 181, 259, sobra=.24)
    braco(p, 2, _ponto_baia(-.60, .63, .08), 355, 457, sobra=.26)
    braco(r, 7, lambda q: _ponto_baia(
        mix(-.08, -.24, vai(q, 207, 271)),
        mix(.43, .36, vai(q, 207, 271)),
        .022 + .065 * (vai(q, 153, 190) - vai(q, 208, 239))),
          1, 285, sobra=.24)
    braco(r, 0, lambda q: _ponto_baia(
        mix(.38, .53, vai(q, 244, 294)), .53,
        .03 + .13 * (1 - vai(q, 226, 275))), 149, 390, sobra=.29)
    braco(s, 7, lambda q: _ponto_baia(
        mix(1.17, .94, vai(q, 357, 431)),
        mix(.81, .73, vai(q, 357, 431)),
        .025 + .085 * (1 - vai(q, 343, 403))), 1, D, sobra=.30)
    braco(s, 0, _ponto_baia(1.64, .76, .025), 93, 318, sobra=.24)

    p.olhe = [(1, (-1.12, -.12, .02)), (67, (-.91, -.07, .02)),
              (119, (-.63, .01, .02)), (154, r), (209, (-.15, .12, .02)),
              (258, r), (315, s), (369, r), (426, s),
              (488, (1.37, 1.34, 1.65)), (551, s), (602, r)]
    r.olhe = [(1, (.12, .18, .02)), (63, p), (110, (.12, .18, .02)),
              (161, p), (201, (-.13, .12, .01)), (243, (.31, .38, .015)),
              (302, p), (360, s), (412, (.12, .18, .02)), (479, s),
              (541, (1.37, 1.34, 1.48)), (594, p)]
    s.olhe = [(1, (1.32, .49, .02)), (86, r), (155, (1.32, .49, .02)),
              (216, r), (284, (1.12, .45, .02)), (344, r),
              (397, (.94, .73, .02)), (455, (1.37, 1.34, 1.9)),
              (519, r), (582, (1.30, .70, .025))]
    p.susto = [119, 263, 394]
    r.susto = [141, 223, 374]
    s.susto = [247, 352]
    p.sacode = [153, 329, 502]
    r.sacode = [183, 323, 482]
    s.sacode = [118, 305, 557]
    estado(r, 'doente', 1, D + 90, .69)
    estado(s, 'doente', 1, D + 90, .93)
    estado(p, 'medo', 120, 227, .67)
    estado(r, 'caido', 229, 380, .69)
    estado(s, 'caido', 367, 532, .82)
    tomba(r, [(1, 2), (67, 6), (126, 3), (185, 8), (216, 5),
              (235, 27), (271, 23), (313, 29), (362, 17),
              (412, 11), (473, 16), (541, 9), (D, 12)])
    tomba(s, [(1, -5), (80, -9), (145, -4), (218, -10), (284, -6),
              (341, -8), (363, -24), (396, -31), (445, -24),
              (493, -20), (541, -13), (582, -9), (D, -12)])
    facho('claude', s, 427, D + 90, forte=1.05, raio=.55)

    cena(1, 204, (.06, .43, .07, 1.36), 'aberto',
         mundo=261, altura=5.4, lente=54, deriva=12, aproxima=.13, desloc=0)
    cena(205, 385, r, 'busto', lado=-49, altura=.38, lente=96,
         deriva=-8, aproxima=.15, desloc=.13)
    cena(386, D, [s, r], 'inteiro', mundo=_lado_baia0(308, 324),
         altura=.19, lente=78, deriva=-12, aproxima=.19, desloc=.07)


def p_05c():
    a, b, c, d, e, f = _tempos_baia(.09, .28, .42, .57, .69, .91)
    lugar('baia', 'turvo',
          furos=[(-1.21, -.32, .48, .22), (1.31, -.32, .4, .19)],
          livre=_livre_baia)

    p = polvo(-.02, .15, 272, .91, passo=73,
              rota=[(1, -.34, .66, 302), (53, -.18, .40, 302),
                    (105, -.02, .15, 302), (144, -.02, .15, 276),
                    (188, -.02, .15, 321), (232, -.02, .15, 346),
                    (273, -.02, .15, 316), (316, -.02, .15, 267),
                    (355, -.02, .15, 226), (401, -.02, .15, 255),
                    (454, -.02, .15, 307), (503, -.02, .15, 341),
                    (545, -.02, .15, 306), (592, -.02, .15, 269),
                    (631, -.02, .15, 287), (686, -.02, .15, 307),
                    (744, -.02, .15, 326), (786, -.02, .15, 338),
                    (824, -.20, .27, 334), (D, -.46, .44, 330)])
    r = polvo(-1.52, .83, 295, .74, palido=.46, passo=92,
              rota=[(1, -1.52, .83, 295), (65, -1.52, .83, 317),
                    (133, -1.52, .83, 288), (197, -1.52, .83, 321),
                    (260, -1.52, .83, 295), (337, -1.52, .83, 274),
                    (395, -1.52, .83, 305), (463, -1.52, .83, 331),
                    (525, -1.52, .83, 304), (590, -1.52, .83, 279),
                    (652, -1.52, .83, 302), (715, -1.52, .83, 326),
                    (779, -1.52, .83, 295), (837, -1.52, .83, 315),
                    (D, -1.52, .83, 301)])
    s = polvo(1.48, .79, 242, .78, palido=.68, passo=98,
              rota=[(1, 1.48, .79, 242), (71, 1.48, .79, 218),
                    (132, 1.48, .79, 247), (179, 1.48, .79, 216),
                    (218, 1.29, .68, 210), (247, 1.15, .60, 210),
                    (284, 1.15, .60, 190), (322, 1.15, .60, 218),
                    (367, 1.15, .60, 198), (415, 1.15, .60, 222),
                    (469, 1.15, .60, 244), (524, 1.15, .60, 211),
                    (585, 1.15, .60, 235), (635, 1.15, .60, 257),
                    (694, 1.15, .60, 232), (746, 1.15, .60, 252),
                    (790, 1.15, .60, 237), (831, 1.06, .39, 247),
                    (862, 1.01, .23, 252), (D, 1.01, .23, 239)])

    braco(p, 7, lambda q: _ponto_baia(
        mix(-.77, -.48, vai(q, b, c)), -.27,
        .045 + .25 * (vai(q, a, b) - vai(q, c, d))),
          a, d, sobra=.31)
    braco(p, 1, lambda q: _ponto_baia(
        mix(.41, .66, vai(q, 170, 220)),
        mix(.09, .34, vai(q, 170, 220)),
        .045 + .26 * (vai(q, 158, 209) - vai(q, 307, 369))),
          133, 382, sobra=.25)
    braco(p, 2, _ponto_baia(.42, -.20, .28), 397, 498, sobra=.24)
    braco(s, 7, lambda q: _ponto_baia(
        mix(.94, .67, vai(q, 224, 275)),
        mix(.22, .12, vai(q, 224, 275)),
        .045 + .17 * (vai(q, 218, 269) - vai(q, 287, 335))),
          168, 358, sobra=.30)
    braco(s, 0, _ponto_baia(1.16, .16, .026), 372, 604, sobra=.24)
    braco(r, 0, _ponto_baia(-1.29, .20, .022), 1, 201, sobra=.23)
    braco(r, 7, _ponto_baia(-.98, .52, .16), 240, 331, sobra=.21)
    braco(r, 2, _ponto_baia(-1.17, .22, .027), 466, 710, sobra=.24)

    _entrega_baia(p, 0, .15, -.59, .77, -.27, e, 774, agua=True)
    braco(s, 6, lambda q: _ponto_baia(
        mix(.99, .84, vai(q, 786, 845)),
        mix(.055, -.22, vai(q, 786, 845)),
        .065 + .055 * (1 - vai(q, 811, 853))),
          756, D, sobra=.24)

    p.olhe = [(1, (-.02, .15, .12)), (61, s), (108, (-.1, .08, 1.9)),
              (157, s), (200, (.62, .23, .18)), (245, s),
              (297, (-1.21, -.32, .025)), (351, r), (393, s),
              (442, (1.31, -.32, .025)), (487, r), (531, s),
              (563, (-.02, .15, 2.1)), (609, (.15, -.59, .10)),
              (661, s), (706, (.48, -.41, .10)), (759, (.77, -.27, .08)),
              (803, s), (850, (.77, -.27, .07))]
    s.olhe = [(1, (1.31, -.32, .015)), (65, p), (127, (-1.21, -.32, .02)),
              (173, p), (225, (.63, .25, .20)), (264, p),
              (311, (-1.21, -.32, .025)), (359, p), (411, r),
              (464, (1.31, -.32, .02)), (515, p), (573, (.15, -.59, .08)),
              (623, p), (679, (.40, -.47, .09)), (730, (.61, -.35, .09)),
              (781, (.77, -.27, .09)), (829, p), (855, (.77, -.27, .07))]
    r.olhe = [(1, p), (83, (-1.21, -.32, .02)), (151, s), (216, p),
              (277, s), (340, (-1.21, -.32, .02)), (401, p),
              (468, s), (537, p), (600, (.15, -.59, .08)),
              (665, p), (729, s), (795, (.77, -.27, .08)), (852, s)]
    p.susto = [142, 270, 463]
    p.sacode = [317, 505, 583, 796]
    s.susto = [203, 290, 485]
    s.sacode = [239, 376, 538, 809]
    r.susto = [226, 337]
    r.sacode = [178, 418, 701]
    estado(r, 'doente', 1, D + 90, .69)
    estado(s, 'doente', 1, D + 90, .95)
    estado(s, 'caido', 323, 452, .49)
    estado(p, 'medo', 260, 363, .45)
    tomba(s, [(1, 4), (75, 9), (142, 5), (208, 12), (247, 6),
              (281, 14), (321, 9), (338, 24), (382, 20), (426, 14),
              (477, 8), (535, 13), (592, 7), (654, 12), (714, 6),
              (762, 11), (809, 5), (846, 16), (D, 9)])
    tomba(p, [(1, 0), (105, 0), (159, -5), (203, 8), (245, 3),
              (293, -7), (349, 2), (401, -6), (457, 7), (510, 2),
              (564, -4), (615, 1), (686, 7), (747, 12),
              (778, 9), (817, 1), (D, -3)])
    facho('claude', p, 68, D + 90, forte=1.03, raio=.62)

    cena(1, 160, [p, r, s], 'aberto', mundo=_lado_baia0(222, 238),
         altura=1.85, lente=55, deriva=10, aproxima=.19, desloc=.05)
    cena(161, 336, [p, s], 'inteiro', lado=155, altura=.68,
         lente=76, deriva=-8, aproxima=.13, desloc=.06)
    cena(337, 535, p, 'olhos', lado=-35, altura=.86, lente=105,
         deriva=7, aproxima=.085, desloc=.13)
    cena(536, 697, s, 'busto', lado=48, altura=.31, lente=94,
         deriva=-9, aproxima=.11, desloc=.16)
    cena(698, D, (.68, -.12, .105, .57), 'inteiro', mundo=283,
         altura=1.92, lente=82, deriva=12, aproxima=.17, desloc=0)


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


def p_07d():
    a, b, c, d, e, f = _tempos_baia(.13, .32, .47, .61, .76, .91)
    lugar('praia', 'cinza', livre=_livre_baia)
    vulcao()
    portas = (-1.99, -.63, .73, 2.09)
    for y in portas:
        abrigo(1.84, y, .57, 183, 'barro', False)

    moradores = []
    for i, y in enumerate(portas):
        atraso = i * 13
        if i < 3:
            pontos = [(1, .91, y + .12, 180),
                      (51 + atraso, .91, y - .16, 180),
                      (107 + atraso, .91, y + .15, 180),
                      (164 + atraso, .91, y - .16, 180),
                      (221 + atraso, .91, y + .15, 180),
                      (278 + atraso, .91, y - .16, 180),
                      (335 + atraso, .91, y + .15, 180),
                      (392 + atraso, .91, y - .16, 180),
                      (449 + atraso, .91, y + .15, 180),
                      (506 + atraso, .91, y - .16, 180),
                      (563 + atraso, .91, y + .15, 180),
                      (620 + atraso, .91, y - .16, 180),
                      (677 + atraso, .91, y + .15, 180),
                      (734 + atraso, .91, y - .16, 180),
                      (D, .91, y - .16 + (D - 734 - atraso) * .0054, 180)]
            gestos = [('larga', 36 + atraso, .85),
                      ('vira', 173 + atraso, .78),
                      ('larga', 302 + atraso, .89),
                      ('larga', 451 + atraso, .79),
                      ('vira', 597 + atraso, .82),
                      ('larga', 718 + atraso, .85)]
        else:
            pontos = [(1, .91, y + .24, 180), (65, .91, y - .11, 180),
                      (127, .91, y + .23, 180), (190, .91, y - .12, 180),
                      (252, .91, y + .22, 180), (313, .91, y - .12, 180),
                      (377, .91, y + .23, 180), (432, .91, y - .07, 180),
                      (490, .91, y + .25, 180), (535, .91, y + .25, 180),
                      (602, .91, y - .12, 180), (638, .91, y - .12, 201),
                      (678, .91, y - .12, 180), (731, .91, y + .17, 180),
                      (D, .91, y - .16, 180)]
            gestos = [('larga', 56, .8), ('vira', 191, .77),
                      ('larga', 317, .8), ('larga', 446, .75),
                      ('vira', 545, .85), ('larga', 617, .68),
                      ('larga', 737, .88)]
        z = caranguejo(.91, y, 180, .74, clara=True, rota=pontos, faz=gestos)
        moradores.append(z)

    ajudantes = []
    for i, y in enumerate((-2.74, -1.30, .05, 1.41)):
        x = 2.58 + .06 * (i % 2)
        z = caranguejo(x, y, 270, .56, clara=True,
                       rota=[(1, x, y, 270), (72, x + .29, y, 270),
                             (146, x - .01, y, 270), (218, x + .28, y, 270),
                             (290, x - .01, y, 270), (364, x + .29, y, 270),
                             (435, x, y, 270), (509, x + .30, y, 270),
                             (583, x, y, 270), (657, x + .30, y, 270),
                             (731, x, y, 270), (D, x + .25, y, 270)],
                       faz=[('larga', 47 + 15 * i, .73),
                            ('vira', 254 + 11 * i, .84),
                            ('larga', 475 + 13 * i, .79),
                            ('larga', 682 + 9 * i, .74)])
        ajudantes.append(z)

    antes = set(bpy.data.objects)
    p = polvo(-1.77, .03, 0, 1.09, passo=88, alto=.13,
              rota=[(1, -1.77, -1.24, 22), (47, -1.77, -1.24, 351),
                    (93, -1.53, -1.14, 22), (148, -1.24, -1.01, 24),
                    (207, -.94, -.85, 28), (261, -.68, -.68, 34),
                    (312, -.48, -.47, 46), (367, -.33, -.19, 62),
                    (423, -.23, .12, 72), (477, -.17, .43, 79),
                    (531, -.13, .74, 83), (583, -.10, 1.04, 84),
                    (634, -.07, 1.33, 84), (680, -.04, 1.59, 83),
                    (715, -.04, 1.59, 31), (745, -.04, 1.59, 358),
                    (771, -.04, 1.59, 318), (D, -.04, 1.59, 339)])
    _manto_baia(antes, lambda q: .105 + .024 * math.sin(q * .055)
                 + .035 * (vai(q, 50, 116) - vai(q, 619, 702)))
    p.frio = .57
    p.vida = 1.23
    cada(lambda q: setattr(p, 'frio', .68 - .32 * vai(q, 38, 149)
                            + .25 * vai(q, 648, 768)))
    facho('claude', p, 1, 72, forte=1.11, raio=.78)
    braco(p, 0, lambda q: _ponto_baia(
        mix(.49, .18, vai(q, 647, 722)),
        mix(1.59, 1.40, vai(q, 647, 722)),
        .035 + .17 * (1 - vai(q, 638, 706))), 525, 716, sobra=.28)
    braco(p, 7, _ponto_baia(.36, -.47, .13), 238, 320, sobra=.25)
    braco(p, 2, _ponto_baia(.39, .60, .09), 413, 496, sobra=.22)

    ultimo = moradores[-1]
    p.olhe = [(1, (-1.77, -1.24, 1.7)), (55, moradores[0]),
              (109, (-1.55, -1.11, 1.9)), (143, moradores[0]),
              (198, moradores[1]), (251, (1.28, -.63, .20)),
              (302, moradores[1]), (362, moradores[2]),
              (421, (1.28, .73, .19)), (482, moradores[2]),
              (531, ultimo), (579, (1.28, 2.09, .22)),
              (622, ultimo), (665, (.91, 1.97, .24)),
              (705, moradores[2]), (745, ultimo), (775, (-.38, .25, .035))]
    p.susto = [105, 283, 459, 639]
    p.sacode = [164, 329, 517, 697, 766]
    estado(p, 'medo', 620, 746, .50)
    tomba(p, [(1, 0), (68, -4), (110, 5), (159, 1), (231, -5),
              (280, 6), (336, 0), (410, 4), (463, -4), (522, 2),
              (580, 6), (623, 3), (643, -13), (678, -7),
              (716, 1), (756, -5), (D, -2)])
    for i, z in enumerate(moradores):
        y = portas[i]
        trabalho = (1.28, y, .13)
        q0 = (143, 252, 421, 531)[i]
        z.olhe = [(1, trabalho), (66, ajudantes[i]), (124, trabalho),
                  (q0, p), (q0 + 28, trabalho), (q0 + 68, ajudantes[i]),
                  (q0 + 104, trabalho), (q0 + 168, p), (q0 + 196, trabalho)]
        z.olhe.sort(key=lambda v: v[0])
        z.sacode = [87 + 16 * i, 264 + 21 * i, 466 + 17 * i, 696 + 13 * i]
        ajudantes[i].olhe = [(1, z), (119, trabalho), (214, z),
                             (342, trabalho), (461, z), (588, trabalho), (725, z)]
    ultimo.olhe = [(1, (1.28, 2.09, .12)), (105, ajudantes[3]),
                   (180, (1.28, 2.09, .12)), (267, ajudantes[3]),
                   (345, (1.28, 2.09, .12)), (423, ajudantes[3]),
                   (497, (1.28, 2.09, .12)), (548, p),
                   (591, (.49, 1.59, .17)), (622, p),
                   (675, (1.28, 2.09, .12)), (731, p),
                   (762, (1.28, 2.09, .12))]
    ultimo.susto = [552]
    luz((1, .87, .71), -.2, -2.1, 2.25, 155, 3.2, (0, .2, .3))

    cena(1, 157, p, 'aberto', mundo=233, altura=.28, lente=60,
         deriva=9, aproxima=.21, desloc=.19)
    cena(158, 314, p, 'busto', lado=-69, altura=.42, lente=94,
         deriva=-8, aproxima=.12, desloc=.16)
    cena(315, 471, (1.13, .07, .29, 1.08), 'geral', mundo=181,
         altura=3.25, lente=51, deriva=-9, aproxima=.10, desloc=0)
    cena(472, 634, [p, ultimo], 'inteiro', mundo=210, altura=.53,
         lente=83, deriva=7, aproxima=.19, desloc=.09)
    cena(635, D, p, 'olhos', lado=-38, altura=.79, lente=106,
         deriva=-6, aproxima=.11, desloc=.17)


def p_08d():
    a, b, c = _tempos_baia(.24, .53, .87)
    lugar('praia', 'cinza',
          livre=lambda x, y: abs(x) > 6.8 or y > 4.1 or y < -4.7,
          pedras=22)
    vulcao()

    # A mesma curva volta a cruzar as marcas de uma passagem anterior.
    R = 2.46
    centro_x, centro_y = -.65, .13

    def _caminho_baia0(s):
        w = -1.68 + s / R
        return (centro_x + R * math.cos(w),
                centro_y + R * math.sin(w),
                math.degrees(w) + 90)

    marcas = []
    for j in range(92):
        w = j / 92 * 6.2832
        r0 = R - .43 + .105 * math.sin(3 * w + .7)
        marcas.append((centro_x + r0 * math.cos(w),
                       centro_y + r0 * math.sin(w),
                       math.degrees(w) + 90, -30))
    for j in range(27):
        x, y, g = _caminho_baia0(-4.15 + j * .153)
        marcas.append((x, y, g, -30))

    fila = []
    for i in range(10):
        s0 = (9 - i) * 1.115
        escala = .81 if i == 0 else (.70 if i == 9 else .73 + .025 * (i % 3))
        tempos = list(range(1, D, 55))
        if i == 9:
            tempos += [348, 376, 393, 416, 449, 475]
        tempos = sorted(set(tempos + [D]))
        pontos = []
        for q in tempos:
            passo = (q - 1) * .35 / FPS
            if i == 9:
                passo -= .175 * vai(q, 365, 414)
                passo -= .065 * vai(q, 414, 448)
            x, y, g = _caminho_baia0(s0 + passo)
            pontos.append((q, x, y, g))
        x, y, g = _caminho_baia0(s0)
        z = polvo(x, y, g, escala, palido=.9, passo=62 + 3 * (i % 4),
                  alto=.155 if i < 9 else .13, rota=pontos)
        z.vida = 1.12 if i == 0 else .91
        fila.append(z)
        for q in range(1 + i % 4 * 5, D, 26):
            passo = (q - 1) * .35 / FPS
            if i == 9:
                passo -= .175 * vai(q, 365, 414)
                passo -= .065 * vai(q, 414, 448)
            X, Y, G = _caminho_baia0(s0 + passo - .24)
            marcas.append((X, Y, G, q + 9))

    _rastro_baia0(marcas, .044)
    professor = fila[0]
    aluno = fila[1]
    penultimo = fila[-2]
    ultimo = fila[-1]

    for i, z in enumerate(fila):
        s0 = (9 - i) * 1.115
        z.olhe = []
        for q in range(1 + i * 2, D, 65):
            X, Y, G = _caminho_baia0(s0 + (q - 1) * .35 / FPS + 1.05)
            z.olhe.append((q, (X, Y, .18 if q % 3 else .055)))
        z.sacode = [92 + 7 * i, 253 + 8 * i, 457 + 6 * i]
        z.frio = .13 + .025 * (i % 3)
        if 2 <= i <= 8:
            estado(z, 'fome', 62 + 21 * i, D + 90, .26 + .035 * i)

    def _aponta_baia0(q, s0, lado, alto):
        X, Y, G = _caminho_baia0(s0 + (q - 1) * .35 / FPS + .63)
        return _ponto_baia(X - lado * math.sin(gr(G)),
                           Y + lado * math.cos(gr(G)), alto)

    braco(professor, 0, lambda q: _aponta_baia0(q, 9 * 1.115, -.19, .23),
          20, 114, sobra=.25)
    braco(aluno, 0, lambda q: _aponta_baia0(q, 8 * 1.115, -.15, .18),
          44, 139, sobra=.23)
    braco(professor, 7, lambda q: _aponta_baia0(
        q, 9 * 1.115, .20, .12 + .17 * (vai(q, 213, 245) - vai(q, 272, 306))),
          172, 302, sobra=.24)
    braco(aluno, 7, lambda q: _aponta_baia0(q, 8 * 1.115, .19, .20),
          197, 329, sobra=.24)
    braco(penultimo, 0, lambda q: _aponta_baia0(q, 1.115, -.16, .095),
          286, 367, sobra=.20)
    braco(ultimo, 7, lambda q: _aponta_baia0(
        q, -.12, .18, .024 + .12 * (1 - vai(q, 359, 391))),
          302, 413, sobra=.26)
    braco(ultimo, 0, lambda q: _aponta_baia0(
        q, -.25, -.21, .025 + .10 * vai(q, 423, 457)),
          361, 472, sobra=.23)
    professor.sacode = [81, 199, 282, 365, 487, 553]
    aluno.sacode = [105, 222, 306, 389, 511]
    penultimo.sacode = [124, 247, 348, 483]
    ultimo.susto = [373]
    ultimo.sacode = [146, 269, 439, 533]
    estado(ultimo, 'fome', 1, D + 90, .67)
    estado(ultimo, 'caido', 376, 434, .83)
    tomba(ultimo, [(1, 0), (71, -4), (129, 3), (187, -5),
                   (248, 3), (308, -4), (346, 4), (364, 2),
                   (379, 19), (392, 36), (408, 29), (426, 21),
                   (451, 8), (470, 2), (503, -5), (543, 3), (D, 0)])
    tomba(penultimo, [(1, 0), (317, 0), (339, 8), (356, -5),
                      (377, 1), (414, 0), (462, 4), (510, 0)])
    luz((1, .88, .7), -.8, -1.9, 2.6, 140, 3.5, (.6, .15, .25))

    X, Y, G = _caminho_baia0(2.46)
    cena(1, 193, (centro_x, centro_y, .12, 1.26), 'geral',
         mundo=250, altura=5.8, lente=38, deriva=17, aproxima=.09, desloc=0)
    cena(194, 365, professor, 'busto', lado=83, altura=.23,
         lente=89, deriva=-8, aproxima=.12, desloc=.18)
    cena(366, D, (X, Y, .19, .72), 'inteiro', mundo=gr(0) + G - 89,
         altura=1.89, lente=78, deriva=-5, aproxima=-.18, desloc=0)


def p_08e():
    a, b, c, d = _tempos_baia(.18, .43, .68, .9)
    lugar('praia', 'tarde', livre=_livre_baia)
    vulcao()
    abrigo(-1.19, 1.15, .64, 299, 'barro', False)
    abrigo(-2.55, 1.48, .59, 306, 'barro', False)

    dx, dy = math.cos(gr(299)), math.sin(gr(299))
    morador = caranguejo(
        -1.19 + dx * .30, 1.15 + dy * .30, 29, .65, clara=True,
        rota=[(1, -1.19 + dx * .30, 1.15 + dy * .30, 29),
              (62, -1.19 + dx * .30, 1.15 + dy * .30, 8),
              (119, -1.19 + dx * .30, 1.15 + dy * .30, 29),
              (171, -1.19 + dx * .30, 1.15 + dy * .30, 29),
              (209, -1.19 + dx * .48, 1.15 + dy * .48, 29),
              (249, -1.19 + dx * .67, 1.15 + dy * .67, 29),
              (279, -1.19 + dx * .67, 1.15 + dy * .67, 358),
              (311, -1.19 + dx * .67, 1.15 + dy * .67, 333),
              (361, -1.19 + dx * .67, 1.15 + dy * .67, 347),
              (410, -1.19 + dx * .67, 1.15 + dy * .67, 327),
              (459, -1.19 + dx * .67, 1.15 + dy * .67, 339),
              (D, -1.19 + dx * .67, 1.15 + dy * .67, 325)],
        faz=[('vira', 144, .81), ('larga', 292, .72), ('vira', 436, .61)])
    vizinho = caranguejo(
        -2.22, .54, 286, .66, clara=True,
        rota=[(1, -2.37, .54, 270), (61, -2.07, .54, 270),
              (120, -2.36, .54, 270), (181, -2.06, .54, 270),
              (239, -2.34, .54, 270), (285, -2.34, .54, 303),
              (331, -2.34, .54, 270), (392, -2.04, .54, 270),
              (453, -2.34, .54, 270), (D, -2.02, .54, 270)],
        faz=[('larga', 47, .78), ('vira', b, .7), ('larga', 371, .81)])

    fundo = [(-4.03, .28, 288), (-3.24, -.26, 302),
             (-3.83, 1.71, 315), (-3.20, 2.49, 278),
             (-2.19, 2.68, 261), (-1.23, 2.78, 273),
             (-.32, 2.53, 253), (.59, 2.83, 247),
             (1.49, 2.49, 233), (2.37, 2.91, 253)]
    multidao('caranguejo', fundo, esc=.59, moldes=3, clara=True)

    antes = set(bpy.data.objects)
    p = polvo(.79, -.04, 213, .93, palido=.9, passo=67, alto=.16,
              rota=[(1, 1.63, -.39, 164), (57, 1.32, -.30, 164),
                    (113, 1.01, -.21, 164), (168, .70, -.12, 164),
                    (212, .46, -.05, 164), (249, .46, -.05, 145),
                    (283, .46, -.05, 158), (317, .46, -.05, 178),
                    (350, .46, -.05, 153), (390, .46, -.05, 137),
                    (427, .46, -.05, 159), (461, .46, -.05, 186),
                    (490, .62, -.09, 166), (D, .78, -.13, 166)])
    _manto_baia(antes, lambda q: .029 + .009 * math.sin(q * .08)
                 + .085 * (vai(q, 39, 112) - vai(q, 275, 340))
                 - .055 * vai(q, 382, 448))

    braco(p, 7, lambda q: _ponto_baia(
        mix(.11, -.12, vai(q, 149, 225)),
        mix(-.22, -.35, vai(q, 149, 225)),
        .035 + .14 * (vai(q, 129, 183) - vai(q, 267, 329))),
          113, 330, sobra=.27)
    braco(p, 0, lambda q: _ponto_baia(
        mix(-.12, .19, vai(q, 364, 425)),
        mix(.15, .05, vai(q, 364, 425)),
        .03 + .09 * (1 - vai(q, 357, 412))),
          229, 415, sobra=.25)

    p.olhe = [(1, (-1.19, 1.15, .48)), (57, (-2.55, 1.48, .36)),
              (107, (-.88, .61, .20)), (153, (-1.19, 1.15, .43)),
              (202, morador), (254, (-.86, .56, .14)), (290, morador),
              (337, vizinho), (379, morador), (418, (-2.55, 1.48, .25)),
              (454, morador), (493, (.47, -.32, .02))]
    morador.olhe = [(1, (-1.19, 1.15, .10)), (70, vizinho),
                    (131, (.70, -.12, .19)), (173, p),
                    (225, (-.12, -.35, .08)), (260, p),
                    (313, (.46, -.05, .32)), (354, p),
                    (409, (-.12, .15, .03)), (438, p), (492, p)]
    vizinho.olhe = [(1, (-2.55, 1.48, .14)), (79, morador),
                    (140, p), (198, morador), (255, p),
                    (309, morador), (372, (-2.55, 1.48, .14)),
                    (430, p), (486, morador)]
    p.sacode = [83, 187, 324, 447]
    p.susto = [276, 386]
    morador.sacode = [158, 352, 472]
    vizinho.sacode = [104, 237, 396]
    morador.vida = .72
    p.vida = 1.18
    estado(p, 'medo', 279, 357, .38)
    tomba(p, [(1, 0), (56, -4), (108, 1), (157, -5),
              (205, 0), (253, 2), (273, 0), (289, -11),
              (315, -6), (345, 1), (382, 0), (401, 7),
              (435, 3), (465, -4), (D, 0)])
    luz((1, .88, .66), 1.65, -.66, 2.15,
        lambda q: 90 + 68 * vai(q, a, b), 2.2, (.5, 0, .3))

    cena(1, 173, p, 'busto', lado=74, altura=.12, lente=98,
         deriva=-9, aproxima=.11, desloc=.17)
    cena(174, 346, morador, 'olhos', mundo=319, altura=.64, lente=112,
         deriva=5, aproxima=.085, desloc=.09)
    cena(347, D, [p, morador, vizinho], 'aberto', mundo=286,
         altura=.43, lente=102, deriva=-4, aproxima=-.13, desloc=.06)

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


def p_08i():
    lugar('praia', 'cinza', livre=lambda x, y: abs(x) > 5.8 or y > 4.2 or y < -4.8)
    vulcao()
    horta(-1.46, .96, fil=2, col=3, passo=.18, alto=.105)

    p = polvo(-.91, .19, 307, .87, palido=.9, rota=[
        (1, -.91, .19, 344),
        (65, -.91, .19, 322),
        (119, -.91, .19, 282),
        (197, -.91, .19, 267),
        (258, -.91, .19, 289),
        (307, -.91, .19, 318),
        (382, -.91, .19, 311),
        (431, -.91, .19, 334),
        (483, -.91, .19, 21),
        (554, -.91, .19, 8),
        (622, -.91, .19, 340),
        (686, -.91, .19, 7),
        (754, -.91, .19, 18),
        (D, -.91, .19, 32)
    ])
    _risco_baia1(p, 0, -.86, -.49, .19, 1.12, 111, 258, 285, giro=35)
    _risco_baia1(p, 7, -.31, -.28, .19, 1.12, 269, 416, 464, giro=142)

    braco(p, 5, lambda q: _ponto_baia(
        -1.30, .65 + .08 * vai(q, 419, 463),
        .08 + .21 * (vai(q, 398, 442) - vai(q, 465, 510))
    ), 392, 508, sobra=.22)

    braco(p, 1, lambda q: _ponto_baia(
        -.54 + .13 * vai(q, 570, 632), -.06,
        .065 + .135 * (vai(q, 536, 594) - vai(q, 627, 692))
    ), 526, 691, sobra=.26)

    visitantes = []
    for i, (x, y) in enumerate(((.43, .47), (1.43, .62))):
        t = 634 + 26 * i
        g = 204 if not i else 198
        v = .36 * 1.16 / 60
        dx = v * math.cos(gr(g - 180))
        dy = v * math.sin(gr(g - 180))
        z = pinguim(x, y, 231, 1.16, rota=[
            (1, x, y, 221 - 5 * i),
            (71 + 14 * i, x, y, 237),
            (143 + 14 * i, x, y, 222),
            (211 + 14 * i, x, y, 235),
            (281 + 14 * i, x, y, 220),
            (352 + 14 * i, x, y, 231),
            (414 + 14 * i, x, y, 213),
            (477 + 14 * i, x, y, 194),
            (536 + 14 * i, x, y, 213),
            (595 + 14 * i, x, y, g),
            (t, x, y, g),
            (t + 74, x + 74 * dx, y + 74 * dy, g),
            (t + 139, x + 139 * dx, y + 139 * dy, g),
            (D, x + (D - t) * dx, y + (D - t) * dy, g)
        ])
        visitantes.append(z)
        garra(z)
        poe_asa(z, lambda q, i=i: .105 + (.43 if not i else .23) * (
            vai(q, 480 + 24 * i, 556 + 24 * i) -
            vai(q, 607 + 24 * i, 673 + 24 * i)
        ) + .055 * vai(q, 690, 752), lambda q, i=i: .06 + .21 * (
            vai(q, 495 + 24 * i, 554 + 24 * i) -
            vai(q, 560 + 24 * i, 622 + 24 * i)
        ))
        _inclina_baia1(z, [
            (128 + 21 * i, 155 + 21 * i, 190 + 21 * i, 13),
            (320 + 18 * i, 346 + 18 * i, 383 + 18 * i, 10),
            (506 + 25 * i, 539 + 25 * i, 573 + 25 * i, 23),
            (581 + 25 * i, 600 + 25 * i, 630 + 25 * i, 13)
        ])
        z.fecha = lambda q, i=i: .24 + (.66 if not i else .22) * (1 - vai(q, 577, 596))
        z.sacode = [607 + 25 * i]

    aluno, outro = visitantes
    segura(aluno, peixe(0, 0, .235, 26, solto=True), 'asa_2.R',
           (0, .19, 0), (0, 0, 72), b=592)
    peixe(1.35, .26, .235, 139)

    p.olhe = [
        (1, aluno), (63, outro), (103, (-.86, -.49, .02)),
        (174, aluno), (202, (-.86, -.49, .02)),
        (267, (-.31, -.28, .02)), (329, outro),
        (361, (-.31, -.28, .02)), (418, (-1.46, .96, .12)),
        (470, aluno), (536, outro), (577, aluno),
        (615, (.1, .21, .05)), (658, aluno), (723, outro), (788, aluno)
    ]
    aluno.olhe = [
        (1, p), (78, (-.86, -.49, .02)), (143, p),
        (180, (-.86, -.49, .02)), (247, p),
        (290, (-.31, -.28, .02)), (361, p),
        (423, (-1.46, .96, .12)), (465, outro),
        (503, p), (568, (.1, .21, .04)), (611, p),
        (675, outro), (715, p), (784, None)
    ]
    outro.olhe = [
        (1, aluno), (52, p), (124, (-.86, -.49, .02)),
        (194, aluno), (238, p), (310, (-.31, -.28, .02)),
        (378, p), (447, (-1.46, .96, .12)), (489, aluno),
        (527, p), (590, aluno), (639, p), (701, aluno),
        (765, p), (807, None)
    ]

    for i, (x, y, g) in enumerate((
        (-3.32, 1.79, 320), (-2.44, 2.42, 305),
        (-1.25, 2.75, 287), (.07, 2.93, 259), (1.41, 2.76, 241)
    )):
        r = polvo(x, y, g, .67 + .035 * (i % 3), palido=.9)
        r.olhe = [(1, p), (185 + i * 19, aluno), (415 + i * 23, p), (654 + i * 21, outro)]

    luz((1, .91, .79), -.3, -2.4, 2.4, 160, 3.5, (0, .3, .45))

    cena(1, 155, [aluno, p], 'aberto', mundo=38, altura=1.48,
         lente=53, deriva=-13, aproxima=.19, desloc=.04)
    cena(156, 305, p, 'busto', lado=-64, altura=.33,
         lente=84, deriva=9, aproxima=.12)
    cena(306, 506, (-.67, -.21, .105, .63), 'inteiro',
         mundo=_contraluz_baia1(247, 302), altura=2.35,
         lente=66, deriva=-12, aproxima=.09, desloc=0)
    cena(507, 663, aluno, 'busto', lado=43, altura=.73,
         lente=82, deriva=-8, aproxima=-.10, desloc=.14)
    cena(664, D, [p, aluno, outro], 'aberto',
         mundo=_contraluz_baia1(258, 291), altura=.24,
         lente=57, deriva=10, aproxima=-.19, desloc=.03)


def p_09g():
    lugar('baia', furos=[(.84, 1.4, .58, .23), (2.18, -.69, .56, .22)],
          valas=[(-1.21, -.86, -.62, -.86, .062, .058),
                 (-1.21, -1.04, -.62, -1.04, .062, .058)],
          livre=_livre_baia)
    vulcao()
    abrigo(-1.22, 1.66, .72, 275, 'pedra', False)
    braseiro = fogo(-1.33, .32, .32)
    braseiro['k'] = lambda q: .79 + .34 * (vai(q, 60, 120) - vai(q, 182, 246))

    antes = set(bpy.data.objects)
    abrigo(2.43, 1.83, .72, 252, 'pedra', False)
    pecas = [o for o in set(bpy.data.objects) - antes if o.type == 'MESH' and not o.parent]
    pecas.sort(key=lambda o: (o.location.z, o.location.x, o.location.y, o.name))
    montagem = []
    for i, o in enumerate(pecas):
        corpo = o.name.startswith('casa')
        inicio = 476 if corpo else 475 + int(157 * i / max(1, len(pecas) - 1))
        montagem.append((o, o.location.copy(), o.scale.copy(), inicio, corpo))

    def _ergue_baia1(q):
        for o, pos, esc, inicio, corpo in montagem:
            u = vai(q, inicio, inicio + (168 if corpo else 22))
            o.hide_render = u < .002
            if corpo:
                o.scale = (esc.x, esc.y, esc.z * max(.001, u))
            else:
                o.location = pos + Vector((-.075, -.055, .095)) * (1 - u)
                o.scale = esc * max(.001, u)

    cada(_ergue_baia1)

    antes = set(bpy.data.objects)
    copia = fogo(2.17, .78, .31)
    lenha = [o for o in set(bpy.data.objects) - antes if o.name.startswith('lenha')]
    cada(lambda q: [setattr(o, 'hide_render', q < 562 + 5 * i) for i, o in enumerate(lenha)])
    copia['k'] = lambda q: vai(q, 604, 665)

    z = pinguim(-.68, .43, 254, 1.2, rota=[
        (1, -.48, .73, 242),
        (63, -.68, .33, 242),
        (103, -.68, .33, 263),
        (157, -.68, .33, 254),
        (192, -.68, .33, 268),
        (250, -.70, -.09, 268),
        (282, -.70, -.32, 268),
        (326, -.70, -.32, 253),
        (378, -.70, -.32, 269),
        (426, -.70, -.32, 281),
        (487, -.70, -.32, 301),
        (551, -.70, -.32, 274),
        (620, -.70, -.32, 258),
        (D, -.70, -.32, 283)
    ])
    garra(z)
    z.fecha = lambda q: .86 + .12 * (vai(q, 82, 121) - vai(q, 438, 493))
    enxada = ferramenta('enxada', .5)
    segura(z, enxada, 'asa_2.R', (0, .21, 0), (0, 0, 90))
    metal = next((o for o in enxada.children if o.data.materials and
                  o.data.materials[0].name.startswith('metal')), None)
    if metal:
        mt = metal.data.materials[0].copy()
        metal.data.materials[0] = mt
        bs = next(o for o in mt.node_tree.nodes if o.type == 'BSDF_PRINCIPLED')
        bs.inputs['Emission Color'].default_value = (1, .19, .025, 1)
        cada(lambda q: setattr(bs.inputs['Emission Strength'], 'default_value',
                               1.65 * (vai(q, 83, 168) - vai(q, 205, 369))))

    poe_asa(z, lambda q: .22 + .36 * (vai(q, 38, 82) - vai(q, 431, 496)),
            lambda q: -.22 + .47 * (vai(q, 130, 180) - vai(q, 193, 266))
            + .57 * (vai(q, 273, 302) - vai(q, 302, 324))
            + .54 * (vai(q, 327, 357) - vai(q, 357, 381))
            + .38 * (vai(q, 385, 411) - vai(q, 411, 438)))
    _inclina_baia1(z, [
        (62, 110, 163, 18), (260, 324, 344, 27),
        (345, 381, 400, 26), (405, 438, 480, 20),
        (526, 574, 631, 12)
    ])

    def _orienta_enxada_baia1(q):
        if q < 42 or q > 472:
            return
        quente = vai(q, 42, 80) - vai(q, 163, 210)
        cava = vai(q, 242, 276) - vai(q, 438, 472)
        if quente > .001:
            alvo = _ponto_baia(-1.33, .32, .18)
            peso = quente
        elif cava > .001:
            u = vai(q, 287, 438)
            h = .015 + .25 * (
                (vai(q, 274, 301) - vai(q, 301, 324)) +
                (vai(q, 327, 357) - vai(q, 357, 381)) +
                (vai(q, 385, 411) - vai(q, 411, 438))
            )
            alvo = _ponto_baia(-1.12 + .34 * u, -.86 - .18 * vai(q, 337, 373), h)
            peso = cava
        else:
            return
        direcao = alvo - enxada.location
        if direcao.length > .001:
            enxada.rotation_quaternion = enxada.rotation_quaternion.slerp(
                direcao.to_track_quat('Y', 'Z'), peso)

    PRESOS.append(_orienta_enxada_baia1)

    p = polvo(.61, .08, 202, .8, palido=.9, anel=True, rota=[
        (1, .61, .08, 163),
        (69, .61, .08, 185),
        (139, .61, .08, 171),
        (208, .61, .08, 192),
        (277, .61, .08, 207),
        (327, .61, .08, 218),
        (382, .61, .08, 194),
        (433, .61, .08, 119),
        (479, .61, .08, 35),
        (543, .92, .29, 34),
        (603, 1.21, .48, 34),
        (651, 1.21, .48, 48),
        (D, 1.21, .48, 21)
    ])
    r = polvo(1.12, 2.02, 285, .69, palido=.9, rota=[
        (1, 1.12, 2.02, 227),
        (75, 1.12, 2.02, 240),
        (145, 1.12, 2.02, 222),
        (218, 1.12, 2.02, 237),
        (282, 1.12, 2.02, 254),
        (355, 1.12, 2.02, 225),
        (418, 1.12, 2.02, 255),
        (468, 1.12, 2.02, 305),
        (535, 1.12, 2.02, 331),
        (598, 1.12, 2.02, 309),
        (655, 1.12, 2.02, 282),
        (D, 1.12, 2.02, 318)
    ])
    s = polvo(2.81, -.05, 171, .63, palido=.9, rota=[
        (1, 2.81, -.05, 174), (82, 2.81, -.05, 190),
        (158, 2.81, -.05, 168), (229, 2.81, -.05, 184),
        (307, 2.81, -.05, 204), (376, 2.81, -.05, 181),
        (448, 2.81, -.05, 153), (518, 2.81, -.05, 123),
        (589, 2.81, -.05, 106), (656, 2.81, -.05, 139),
        (D, 2.81, -.05, 116)
    ])

    braco(p, 0, lambda q: _ponto_baia(
        .13, -.18 - .12 * vai(q, 319, 360),
        .04 + .13 * (vai(q, 290, 325) - vai(q, 325, 351))
    ), 263, 384, sobra=.23)
    braco(p, 7, lambda q: _ponto_baia(
        1.48 + .35 * vai(q, 508, 603),
        .78 + .28 * vai(q, 528, 608),
        .07 + .22 * (vai(q, 500, 556) - vai(q, 571, 625))
    ), 477, 666, sobra=.22)
    braco(r, 0, lambda q: _ponto_baia(
        1.67 + .13 * vai(q, 500, 575), 1.62,
        .08 + .24 * vai(q, 486, 606) + .045 * math.sin(q * .075)
    ), 442, 648, sobra=.23)
    braco(s, 7, _ponto_baia(2.40, .52, .075), 514, 607, sobra=.22)

    z.olhe = [
        (1, (-1.33, .32, .2)), (74, (-1.33, .32, .1)),
        (149, (-1.15, .29, .25)), (191, (-.91, -.86, .02)),
        (258, (-1.19, -.86, .02)), (326, (-.67, -.86, .02)),
        (362, (-1.17, -1.04, .02)), (414, (-.68, -1.04, .02)),
        (474, p), (523, (-.91, -.86, .02)), (589, (-1.11, -1.04, .02)),
        (652, (2.17, .78, .2))
    ]
    p.olhe = [
        (1, z), (84, (-1.33, .32, .19)), (159, z),
        (213, (-1.33, .32, .17)), (276, (-1.1, -.86, .03)),
        (345, z), (390, r), (430, (1.05, .35, 2.7)),
        (491, (2.43, 1.83, .42)), (555, r),
        (608, (2.17, .78, .1)), (669, z)
    ]
    r.olhe = [
        (1, z), (92, p), (153, (-1.33, .32, .18)),
        (224, z), (296, p), (347, (-1.1, -.86, .03)),
        (412, p), (465, (1.12, 2.02, 2.6)),
        (516, (2.43, 1.83, .24)), (580, p), (644, (2.17, .78, .2))
    ]
    s.olhe = [
        (1, p), (105, z), (204, p), (295, z),
        (369, p), (442, r), (491, (2.81, -.05, 2.8)),
        (550, (2.17, .78, .08)), (628, p), (674, (2.17, .78, .28))
    ]
    p.susto = [344]
    r.sacode = [368]
    converte(p, 'claude', 'gemini', 445)
    converte(r, 'claude', 'gemini', 468)
    converte(s, 'claude', 'gemini', 490)

    multidao('polvo', [
        (-3.96 + i * .81, 3.25 + .21 * (i % 2), 285 - 7 * i)
        for i in range(10)
    ], esc=.57, palido=.9)

    cena(1, 166, [p, z], 'aberto', mundo=24, altura=.58,
         lente=62, deriva=-11, aproxima=.21, desloc=.03)
    cena(167, 353, z, 'inteiro', lado=-68, altura=.12,
         lente=73, deriva=14, aproxima=.15, desloc=.13)
    cena(354, 515, p, 'busto', mundo=284, altura=.66,
         lente=87, deriva=10, aproxima=-.12, desloc=.1)
    cena(516, D, (1.13, .92, .4, 1.43), 'aberto',
         mundo=_contraluz_baia1(247, 279), altura=1.72,
         lente=48, deriva=-13, aproxima=-.23, desloc=0)


def p_10c():
    lugar('praia', mar=True, livre=_livre_baia)
    vulcao()
    p = polvo(-.67, -.08, 315, .84, palido=.9, rota=[
        (1, -.67, -.08, 322),
        (61, -.67, -.08, 303),
        (126, -.67, -.08, 317),
        (166, -.67, -.08, 349),
        (212, -.67, -.08, 15),
        (272, -.67, -.08, 347),
        (D, -.67, -.08, 6)
    ])
    _risco_baia1(p, 0, -.24, -.58, .19, 1.25, 52, 147, 228, giro=18)
    braco(p, 7, lambda q: _ponto_baia(
        -.19 + .11 * vai(q, 155, 204), .02,
        .08 + .30 * (vai(q, 134, 184) - vai(q, 228, 290))
    ), 110, 284, sobra=.23)

    z = pinguim(.63, .18, 239, 1.19, rota=[
        (1, .63, .18, 222),
        (62, .63, .18, 205),
        (123, .63, .18, 188),
        (181, .63, .18, 148),
        (224, .63, .18, 114),
        (286, .63, .18, 94),
        (D, .63, .18, 109)
    ])
    garra(z)
    z.fecha = lambda q: .78 + .15 * (vai(q, 105, 151) - vai(q, 264, 317))
    segura(z, peixe(0, 0, .21, 0, solto=True), 'asa_2.R', (0, .17, 0), (0, 0, 72))
    poe_asa(z, lambda q: .31 + .14 * (vai(q, 52, 130) - vai(q, 272, 327)),
            lambda q: .10 + .48 * (vai(q, 65, 145) - vai(q, 258, 320))
            + .035 * math.sin(q * .113))
    _inclina_baia1(z, [
        (36, 68, 102, 12), (117, 154, 179, 16),
        (181, 203, 226, 8), (231, 253, 279, 7),
        (281, 303, 330, 6)
    ])
    p.olhe = [
        (1, (-.24, -.58, .02)), (76, z),
        (106, (-.24, -.58, .02)), (149, z),
        (211, (.22, .08, .65)), (261, z), (315, (-.24, -.58, .02))
    ]
    z.olhe = [
        (1, p), (47, (-.24, -.58, .02)), (103, (.39, .12, .57)),
        (166, p), (188, (1.2, 7, .74)), (246, (3.1, 8, .8)),
        (306, (1.8, 9, .72))
    ]
    p.sacode = [233]
    tomba(p, [(1, 0), (143, 0), (169, -6), (202, 0),
              (230, 0), (253, 5), (297, 0), (D, 0)])

    multidao('pinguim', [
        (x, y, g) for x, y, g in (
            (-4.42, .77, 32), (-3.86, 1.32, 58), (-3.21, 1.08, 24),
            (-2.73, 1.75, 72), (-2.12, 1.55, 104),
            (2.31, 1.47, 94), (2.91, 1.08, 133), (3.49, 1.64, 117),
            (4.03, .92, 148), (4.47, 1.73, 78)
        )
    ], esc=.86)

    cena(1, 166, [p, z], 'inteiro', mundo=274, altura=.39,
         lente=72, deriva=-7, aproxima=.17, desloc=.03)
    cena(167, D, z, 'busto', mundo=26, altura=.91,
         lente=98, deriva=8, aproxima=.11, desloc=.18)


def p_12b():
    lugar('baia', 'noite', livre=_livre_baia)
    esquerda = estrela(-.155, -.37, .245, calor=2.8)
    direita = estrela(.16, -.34, .235, calor=2.1)
    pos_e = esquerda.location.copy()
    pos_d = direita.location.copy()
    rot_e = esquerda.rotation_euler.copy()
    rot_d = direita.rotation_euler.copy()
    h_e = max(.075, topo(-.155, -.37) - alt(-.155, -.37))
    h_d = max(.075, topo(.16, -.34) - alt(.16, -.34))

    def _afasta_fragmentos_baia1(q):
        u = vai(q, 91, 144)
        v = vai(q, 109, 165)
        esquerda.location = pos_e + Vector((-.073 * u, -.018 * u,
            alt(-.155 - .073 * u, -.37 - .018 * u) - alt(-.155, -.37)))
        direita.location = pos_d + Vector((.079 * v, .017 * v,
            alt(.16 + .079 * v, -.34 + .017 * v) - alt(.16, -.34)))
        esquerda.rotation_euler.z = rot_e.z - gr(9) * u
        direita.rotation_euler.z = rot_d.z + gr(11) * v

    cada(_afasta_fragmentos_baia1)

    p = polvo(.015, .35, 270, .88, palido=.9, anel=True, rota=[
        (1, .015, .35, 257),
        (58, .015, .35, 265),
        (102, .015, .35, 247),
        (147, .015, .35, 278),
        (181, .015, .35, 267),
        (207, .015, .35, 270),
        (245, .015, .57, 270),
        (279, .015, .57, 252),
        (D, .015, .57, 282)
    ])
    p.vida = .65

    def _ventosa_esquerda_baia1(q):
        u = vai(q, 91, 144)
        return _ponto_baia(
            -.155 - .073 * u + .055 * vai(q, 53, 84),
            -.37 - .018 * u,
            h_e * .94 + .014 + .11 * vai(q, 154, 196)
        )

    def _ventosa_direita_baia1(q):
        u = vai(q, 109, 165)
        return _ponto_baia(
            .16 + .079 * u - .051 * vai(q, 73, 105),
            -.34 + .017 * u,
            h_d * .92 + .014 + .14 * vai(q, 173, 211)
        )

    braco(p, 0, _ventosa_esquerda_baia1, 1, 164, sobra=.19)
    braco(p, 7, _ventosa_direita_baia1, 23, 183, sobra=.2)
    p.olhe = [
        (1, (-.155, -.37, h_e)), (63, (.16, -.34, h_d)),
        (101, (-.1, -.36, h_e)), (128, (.09, -.34, h_d)),
        (159, (0, -.355, .08)), (193, (-.13, -.37, h_e)),
        (243, (.14, -.33, h_d)), (285, (0, -.355, .055))
    ]
    p.susto = [133]
    tomba(p, [(1, 0), (47, 0), (83, -5), (113, 0),
              (148, 5), (183, 0), (229, 0), (271, -7), (D, 2)])

    facho('claude', p, forte=.73, raio=.61)
    luz((.57, .74, 1), 1.16, -.61, 1.65, 91, 1.8, (0, .16, .27))

    multidao('polvo', [
        (x, 3.49 + .19 * (i % 2), 260 + 6 * (i % 4))
        for i, x in enumerate((-4.43, -3.76, -3.08, -2.40, -1.72,
                                1.72, 2.40, 3.08, 3.76, 4.43))
    ], esc=.45, palido=.9)

    cena(1, 161, (0, -.355, .105, .47), 'busto',
         mundo=302, altura=1.92, lente=105, deriva=-12,
         aproxima=.12, desloc=0, f=7.1)
    cena(162, D, p, 'busto', lado=-32, altura=.28,
         lente=76, deriva=15, aproxima=-.42, desloc=.12, f=5.6)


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


def p_12h():
    lugar('baia', furos=[(-.77, -.59, .43, .19)], livre=_livre_baia)
    p = polvo(-.97, .16, 325, .77, palido=.9, anel=True, rota=[
        (1, -.97, .16, 340),
        (47, -.97, .16, 353),
        (92, -.97, .16, 342),
        (131, -.97, .16, 358),
        (186, -.97, .16, 11),
        (D, -.97, .16, 6)
    ])
    p.vida = .53
    braco(p, 0, lambda q: _ponto_baia(
        -.39 - .14 * vai(q, 100, 176), -.055,
        .19 - .15 * vai(q, 95, 161)
    ), 1, 142, sobra=.27)

    z = pinguim(.34, .09, 226, 1.2, rota=[
        (1, .34, .09, 207),
        (37, .34, .09, 194),
        (74, .34, .09, 202),
        (101, .34, .09, 268),
        (132, .34, .09, 350),
        (147, .34, .09, 372),
        (200, .713, .169, 372),
        (D, 1.065, .244, 372)
    ])
    garra(z)
    poe_asa(z, lambda q: .105 + .34 * (vai(q, 15, 48) - vai(q, 56, 92)),
            lambda q: .11 + .13 * (vai(q, 15, 46) - vai(q, 48, 90)))
    _inclina_baia1(z, [(22, 49, 78, 27), (114, 132, 151, 5)])
    z.olhe = [
        (1, p), (32, (-.39, -.055, .19)), (61, p),
        (91, (1.6, .38, .4)), (137, (3.4, .76, .45)),
        (184, None), (222, (3.8, .85, .45))
    ]
    p.olhe = [
        (1, z), (69, (.26, .03, .51)), (93, z),
        (156, (1.21, .27, .78)), (184, z), (232, (2.6, .57, .72))
    ]
    tomba(p, [(1, 0), (57, 0), (76, -5), (110, 0),
              (153, 0), (187, 3), (D, 1)])

    multidao('polvo', [
        (-4.39, 2.73, 330), (-3.75, 3.12, 313), (-3.04, 3.4, 303),
        (-2.32, 3.34, 281), (-1.59, 3.53, 267),
        (1.65, 3.48, 255), (2.34, 3.24, 240), (3.03, 3.38, 226),
        (3.73, 3.05, 214), (4.36, 2.74, 205)
    ], esc=.48, palido=.9)

    luz((1, .92, .8), .35, -2, 2.4, 96, 2.8, (0, .1, .5))

    cena(1, D, p, 'aberto', mundo=276, altura=.54,
         lente=61, deriva=41, aproxima=.61, desloc=.27, f=4.5)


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
