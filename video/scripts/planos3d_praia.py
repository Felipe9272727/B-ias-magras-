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

# --- redirigido na 3 (praia0)
def _local_v3praia0(z, q, p):
    """ponto p do corpo do caranguejo (x = lado, -y = frente, z = alto, em tamanho 1) levado para o mundo no quadro q"""
    x, y, g, *h = z.onde(q)
    t = g - math.pi
    c, s = math.cos(t), math.sin(t)
    return Vector((x + z.esc * (c * p[0] - s * p[1]),
                   y + z.esc * (s * p[0] + c * p[1]),
                   (h[0] if h else alt(x, y)) + z.esc * p[2]))


def _pega_v3praia0(z, idas, repouso=(-.20, -.25, .46), lado='E'):
    """alvo da ponta da pinça: descansa na frente do corpo e vai até cada ponto: idas = [(quadro em que toca, ponto), ...]"""
    def alvo(q):
        p = _local_v3praia0(z, q, repouso)
        for t, o in idas:
            k = vai(q, t - 17, t) * (1 - vai(q, t + 4, t + 21))
            if k > 0:
                p = p.lerp(Vector(o), k) + Vector((0, 0, .055 * math.sin(math.pi * k)))
        return p
    return alvo


def _naco_v3praia0(i, tam=.05):
    """um bocado de comida solto: peixinho seco ou pedaço de carne"""
    if i % 2 == 0:
        return peixe(0, 0, tam * 2.5, solto=True, seco=i % 4 == 0)
    return malha_('naco', *_bola(tam, 9, random.Random(40 + i)),
                  liso('naco', (.46, .16, .09), (.62, .34, .20), .5))


def _chao_rachado_v3praia0(x0, y0, raio, passo=.24, sem=5):
    """placas de barro seco com fendas fundas e borda levantada; some na areia em volta"""
    g = random.Random(sem)
    n = int(raio / passo) + 2
    P = {(i, j): (x0 + (i + .5 * (j % 2) + g.uniform(-.33, .33)) * passo,
                  y0 + (j * .9 + g.uniform(-.33, .33)) * passo)
         for i in range(-n, n + 1) for j in range(-n - 1, n + 2)}

    def barro(nt, b):
        te = 'mud_cracked_dry_riverbed_002'
        nt.links.new(mistura(nt, 1, imagem(nt, te, 'cor', .55, False),
                             mistura(nt, ruido(nt, 1.6, 6, .3, .7), (.96, .80, .62), (.70, .57, .44)),
                             'MULTIPLY'), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .92
        bp = no(nt, 'ShaderNodeBump')
        bp.inputs['Distance'].default_value = .012
        nt.links.new(imagem(nt, te, 'alt', .55), bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])

    M = _mat('barro_seco', barro)
    fundo = liso('fenda_funda', (.030, .019, .012), (.075, .048, .030), .96, 30)
    V, F = [], []
    for (i, j), p in P.items():
        r = math.hypot(p[0] - x0, p[1] - y0) / raio
        if r > 1 or abs(i) >= n - 1 or abs(j) >= n:
            continue
        borda = s01((1 - r) / .30)
        fenda = passo * g.uniform(.030, .070)
        L = [(p[0] + sx * passo * 1.5, p[1] + sy * passo * 1.5)
             for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for di in range(-2, 3):
            for dj in range(-2, 3):
                o = P.get((i + di, j + dj))
                if o is None or (di, dj) == (0, 0):
                    continue
                dx, dy = o[0] - p[0], o[1] - p[1]
                d = math.hypot(dx, dy) or 1
                dx, dy = dx / d, dy / d
                lim = d / 2 - fenda
                N_ = []
                for a, b in zip(L, L[1:] + L[:1]):
                    u = (a[0] - p[0]) * dx + (a[1] - p[1]) * dy - lim
                    v = (b[0] - p[0]) * dx + (b[1] - p[1]) * dy - lim
                    if u <= 0:
                        N_.append(a)
                    if (u < 0 < v) or (v < 0 < u):
                        k = u / (u - v)
                        N_.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
                L = N_
                if len(L) < 3:
                    break
            if len(L) < 3:
                break
        if len(L) < 3:
            continue
        cx = sum(a[0] for a in L) / len(L)
        cy = sum(a[1] for a in L) / len(L)
        C = []
        for a, b in zip(L, L[1:] + L[:1]):   # borda mordida, sem reta de régua
            m = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / (passo * .17)))
            for k in range(m):
                e = 1 - (g.uniform(0, .055) if k else .060)
                x, y = a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m
                C.append((cx + (x - cx) * e, cy + (y - cy) * e))
        vira = .003 + .009 * g.random()
        m, n0 = len(C), len(V)
        for e, h in ((1., -.030), (1., .012 + vira), (.93, .0145 + vira), (.70, .0140), (.35, .0125)):
            V.extend((cx + (x - cx) * e, cy + (y - cy) * e,
                      alt(cx + (x - cx) * e, cy + (y - cy) * e) + h * (borda if h > 0 else 1)
                      - .006 * (1 - borda)) for x, y in C)
        V.append((cx, cy, alt(cx, cy) + .012 * borda - .006 * (1 - borda)))
        F.extend((n0 + k * m + a, n0 + k * m + (a + 1) % m,
                  n0 + (k + 1) * m + (a + 1) % m, n0 + (k + 1) * m + a)
                 for k in range(4) for a in range(m))
        F.extend((n0 + 4 * m + a, n0 + 4 * m + (a + 1) % m, n0 + 5 * m) for a in range(m))
    malha_('barro_rachado', V, F, M, False)
    V, F, N_, K = [], [], 96, 40
    for k in range(K + 1):
        for i in range(N_):
            r = raio * k / K
            x, y = x0 + r * math.cos(6.2832 * i / N_), y0 + r * math.sin(6.2832 * i / N_)
            V.append((x, y, alt(x, y) + .005 - .030 * (1 - s01((1 - k / K) / .30))))
    F = [(k * N_ + i, k * N_ + (i + 1) % N_, (k + 1) * N_ + (i + 1) % N_, (k + 1) * N_ + i)
         for k in range(K) for i in range(N_)]
    malha_('fundo_das_fendas', V, F, fundo)


def _lasca_v3praia0(pontos):
    """a pinça bate no barro duro: só sai pó e lasca, e fica um risco claro. pontos = [(quadro, ponto), ...]"""
    g = random.Random(88)
    po = liso('po_de_barro', (.52, .38, .25), (.82, .68, .50), .9, 30)
    for t, p in pontos:
        for i in range(13):
            a, v = g.uniform(0, 6.283), g.uniform(.10, .42)
            sobe, r = g.uniform(.35, .95), g.uniform(.0022, .0075)
            o = malha_('lasca', *_bola(r, 5, g), po)

            def voa(q, o=o, t=t, p=p, a=a, v=v, sobe=sobe, r=r):
                s = (q - t) / FPS
                o.hide_render = s < 0
                if s < 0:
                    return
                w = min(s, 2 * sobe / 5.2)
                x, y = p[0] + v * w * math.cos(a), p[1] + v * w * math.sin(a)
                o.location = (x, y, alt(x, y) + .016 + r * .5 + max(0, sobe * w - 2.6 * w * w))
                o.rotation_euler = (a + 9 * w, 7 * w, a)
            cada(voa)
        a = g.uniform(-.5, .5)
        V = []
        for i in range(9):
            u = i / 8
            x, y = p[0] + (u - .5) * .105 * math.cos(a), p[1] + (u - .5) * .105 * math.sin(a)
            w = .0052 * math.sin(math.pi * (.06 + .88 * u))
            V += [(x - w * math.sin(a), y + w * math.cos(a), alt(x, y) + .0225),
                  (x + w * math.sin(a), y - w * math.cos(a), alt(x, y) + .0225)]
        o = malha_('risco_raso', V, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(8)],
                   liso('risco_raso', (.80, .68, .52), (.92, .82, .66), .9, 60))
        cada(lambda q, o=o, t=t: setattr(o, 'hide_render', q < t))


def _pelos_v3praia0(z, n=3000):
    """o corpo novo: cerdas grossas em toda a casca e nas patas, presas aos mesmos ossos da pele"""
    M = liso('cerda_de_frio', (.36, .23, .12), (.90, .78, .58), .62, 46)
    g = random.Random(12)
    total = sum(len(c.data.vertices) for c in z.mal) or 1
    R = []
    for c in z.mal:
        vs = c.data.vertices
        V, F, grupos = [], [], {}
        for i in g.sample(range(len(vs)), min(len(vs), int(n * 1.5 * len(vs) / total))):
            v = vs[i]
            if not len(v.groups):
                continue
            nome = c.vertex_groups[max(v.groups, key=lambda w: w.weight).group].name
            if nome.endswith(('_mao', '_dedo', '_ponta')) or (nome == 'corpo' and v.normal.z < -.25):
                continue
            no_ = v.normal.normalized()
            lado = no_.cross(Vector((g.uniform(-1, 1), g.uniform(-1, 1), g.uniform(-.4, .4))))
            if lado.length < .05:
                continue
            lado = lado.normalized()
            comp = g.uniform(.040, .078) * (1 if nome == 'corpo' else .62)
            cai = Vector((g.uniform(-.3, .3), .55, -.50)) * (comp * .75)
            k0 = len(V)
            for k in range(5):
                u = k / 4
                p = v.co - no_ * .004 + no_ * (comp * u) + cai * (u * u)
                w = .0030 * (1 - u) ** .7 + .0002
                V += [tuple(p - lado * w), tuple(p + lado * w)]
            F += [(k0 + 2 * k, k0 + 2 * k + 1, k0 + 2 * k + 3, k0 + 2 * k + 2) for k in range(4)]
            grupos.setdefault(nome, []).extend(range(k0, k0 + 10))
        if not V:
            continue
        o = malha_('pena_cerda', V, F, M)
        o.parent = c.parent
        o.matrix_parent_inverse = c.matrix_parent_inverse.copy()
        o.matrix_basis = c.matrix_basis.copy()
        for nome, ids in grupos.items():
            o.vertex_groups.new(name=nome).add(ids, 1., 'REPLACE')
        md = o.modifiers.new('ossos', 'ARMATURE')
        md.object = z.arm
        R.append(o)
    return R


def _casca_vazia_v3praia0(x, y, olhar, esc, a):
    """a casca velha que ficou: o mesmo molde do bicho, parado, cor de palha, rasgado nas costas. Aparece no quadro a"""
    E = especie('caranguejo')
    M = liso('casca_largada', (.42, .29, .17), (.82, .67, .47), .68, 17)
    for m in E.mal:
        W = m.matrix_world.copy()
        V = [tuple(W @ v.co) for v in m.data.vertices]
        F = []
        for p in m.data.polygons:
            c = W @ p.center
            rasgo = math.hypot(c.x / .125, (c.y - .035) / .075) * (1 + .16 * math.sin(c.x * 90) + .10 * math.sin(c.x * 211))
            if rasgo < 1 and c.z > .355:
                continue
            F.append(tuple(p.vertices))
        o = malha_('casca_largada', V, F, M)
        o.modifiers.new('parede', 'SOLIDIFY').thickness = .006
        o.location = (x, y, alt(x, y) - .004)
        o.rotation_euler = (0, 0, gr(olhar - 270))
        o.scale = (esc,) * 3
        cada(lambda q, o=o: setattr(o, 'hide_render', q < a))


def _geada_v3praia0(pontos, a, b):
    """agulhas de gelo que nascem no chão entre os quadros a e b"""
    g = random.Random(61)
    M = liso('agulha_de_gelo', (.66, .80, .95), (.96, .99, 1), .22, 40, 0, .35)
    for x, y, r in pontos:
        V, F = [], []
        for i in range(15):
            w, d = g.uniform(0, 6.283), r * g.random() ** .7
            X, Y = x + d * math.cos(w), y + d * math.sin(w)
            h, e = g.uniform(.022, .062), g.uniform(.0025, .0052)
            ix, iy = g.uniform(-.5, .5) * h, g.uniform(-.5, .5) * h
            z0, k0 = alt(X, Y) - alt(x, y) - .003, len(V)
            V += [(X - x + e * math.cos(t), Y - y + e * math.sin(t), z0) for t in (0, 2.1, 4.2)]
            V.append((X - x + ix, Y - y + iy, z0 + h))
            F += [(k0, k0 + 1, k0 + 3), (k0 + 1, k0 + 2, k0 + 3), (k0 + 2, k0, k0 + 3)]
        o = malha_('agulhas', V, F, M, False)
        o.location = (x, y, alt(x, y))
        t = a + (b - a) * .6 * g.random()

        def cresce(q, o=o, t=t):
            k = vai(q, t, t + (b - a) * .4)
            o.hide_render = k < .01
            o.scale = (.4 + .6 * k, .4 + .6 * k, max(.01, k))
        cada(cresce)


def _esfria_v3praia0(a, b, antes=.60, depois=.20):
    """o sol baixa e azula entre os quadros a e b, e o céu escurece junto"""
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            e, c = o.data.energy, tuple(o.data.color)

            def sol_(q, o=o, e=e, c=c):
                k = vai(q, a, b)
                o.data.energy = e * mix(antes, depois, k)
                o.data.color = tuple(mix(u, v, k) for u, v in zip(c, (.50, .68, 1)))
            cada(sol_)
    for n in sc.world.node_tree.nodes:
        if n.type == 'BACKGROUND':
            s = n.inputs['Strength']
            e = s.default_value
            cada(lambda q, s=s, e=e: setattr(s, 'default_value', e * mix(.85, .48, vai(q, a, b))))


def _po_de_luz_v3praia0(cor, x, y, raio, a, b, n=34):
    """grãos acesos que descem dentro do facho; quando a deusa vai embora eles sobem e somem"""
    def ma(nt, bs):
        bs.inputs['Base Color'].default_value = (*cor, 1)
        bs.inputs['Emission Color'].default_value = (*cor, 1)
        bs.inputs['Emission Strength'].default_value = 7
    M = _mat('po_de_luz', ma)
    g = random.Random(73)
    for i in range(n):
        o = malha_('grao_de_luz', *_bola(g.uniform(.0035, .0080), 5, g), M)
        o.visible_shadow = False
        w, d, f = g.uniform(0, 6.283), raio * g.random() ** .5, g.random()
        v, atraso = g.uniform(.16, .30), g.uniform(0, 26)

        def cai(q, o=o, w=w, d=d, f=f, v=v, atraso=atraso):
            t = min(q, b + atraso) / FPS
            h = 1.7 * (1 - (f + t * v) % 1)
            s = max(0, q - b - atraso) / FPS
            k = vai(q, a, a + 40) * (1 - vai(q, b + atraso + 30, b + atraso + 75)) * min(1, h * 6, (1.7 - h) * 6 + (s > 0))
            an = w + .5 * t
            o.location = (x + d * math.cos(an), y + d * math.sin(an), alt(x, y) + .03 + h + 1.5 * s * s)
            o.hide_render = k < .02
            o.scale = (max(.001, k),) * 3
        cada(cai)


def p_00c():
    lugar('praia', 'tarde', furos=[(-.78, .76, .32, .26)], sem=17,
          livre=lambda x, y: abs(x) > 2.8 or y > 2.5)
    vulcao()
    c = _pedra_praia(True)
    lc = c.location.copy()

    # O doente está na beira da toca, inteiro à vista, virado para a concha dele.
    doente = caranguejo(
        -.50, .555, 322, .57, clara=True, base='doente', tom=(.74, .67, .58),
        rota=[(1, -.50, .555, 322), (52, -.50, .555, 334),
              (108, -.50, .555, 322), (172, -.50, .555, 310),
              (226, -.50, .555, 324), (D, -.50, .555, 316)])
    estado(doente, 'doente', 1, D + 60, .80)
    doente.vida, doente.frio = .6, .7
    cuida = caranguejo(
        .92, .16, 270, .74, clara=True,
        rota=[(1, .92, .16, 270), (16, .92, .16, 270),
              (92, 1.20, .16, 270), (102, 1.20, .16, 268),
              (190, .665, .165, 241), (244, .665, .165, 241),
              (272, .665, .165, 222), (D, .665, .165, 205)])

    # Duas conchas juntas na pedra; a pinça leva a dela embora, para o chão.
    dela = concha(.60, -.07, .125, 200, z=lc.z + .012, comida=True)
    z0 = lc.z + .012

    def longe(q):
        k = vai(q, 16, 92)
        x, y = .60 + .29 * k, -.07 - .11 * k
        return Vector((x, y, mix(z0, alt(x, y) - .005, suave(k)) + .045 * math.sin(math.pi * k)))

    cada(lambda q: setattr(dela, 'location', longe(q)))
    volta = _pega_v3praia0(cuida, [(238, (.405, .014, lc.z + .105))], (-.21, -.30, .44))
    _pinca_praia1(cuida, 'E',
                  lambda q: longe(q) + Vector((.055, .070, .078)) if q < 135 else volta(q),
                  lambda q: 1 - vai(q, 104, 126) + vai(q, 150, 176))

    # Na volta ela traz comida para a concha do doente: cuidar, cada um na sua.
    bocado = _naco_v3praia0(2, .052)

    def leva(q):
        bocado.hide_render = q < 150
        if q < 240:
            p = volta(q) - Vector((0, 0, .012))
        else:
            k = s01((q - 240) / 11) ** 2
            p = volta(240).lerp(Vector((.345, -.018, lc.z + .062)), k)
        bocado.location = p
        bocado.rotation_euler = (1.35, .25, .6)

    PRESOS.append(leva)

    # O doente estica a pinça trêmula para a comida, cai, e tenta de novo quando ela chega.
    pede = _pega_v3praia0(doente, [], (-.20, -.34, .24))
    _pinca_praia1(
        doente, 'E',
        lambda q: pede(q) + Vector((0, 0, .115 * (vai(q, 112, 140) * (1 - vai(q, 168, 186)) + vai(q, 246, 272))
                                    + .006 * math.sin(q * .9))),
        lambda q: .9 * vai(q, 100, 126) * (1 - .55 * vai(q, 172, 190) * (1 - vai(q, 240, 262))))

    doente.olhe = [(1, (.31, -.04, .18)),
                   (62, cuida), (106, (.31, -.04, .20)),
                   (176, (-.30, .35, .02)), (214, cuida), (250, (.31, -.04, .18))]
    doente.sacode = [150]
    cuida.olhe = [(1, (.60, -.07, .10)), (60, (.90, -.18, .05)),
                  (104, doente), (196, (.33, -.03, .14)), (246, doente)]
    cuida.sacode = [262]

    luz((1, .86, .69), -.8, -1.8, 1.7, 110, 2.5, (0, .1, .16))

    cena(1, 100, (.72, -.10, .13, 1.06), 'busto', mundo=291, altura=3.5,
         lente=60, deriva=-10, aproxima=.06, desloc=0, f=10)   # uma concha para cada um
    cena(101, 196, (-.47, .50, .17, .62), 'busto', mundo=286, altura=.72,
         lente=85, deriva=10, aproxima=.14, desloc=0, f=7.1)   # a pinça doente, inteira, na beira da toca
    cena(197, D, (.10, .20, .18, 1.16), 'busto', mundo=309, altura=1.30,
         lente=58, deriva=-8, aproxima=.12, desloc=0, f=14)   # a comida chega, ele responde


def p_03g():
    lugar('praia', 'tarde', pedras=16, sem=32,
          livre=lambda x, y: abs(x) > 4.6 or y > 3.4 or y < -3.2)
    vulcao()
    _chao_rachado_v3praia0(3.1, .55, 2.95, .27, 9)
    cx, cy, r = .02, -.50, .205
    c = concha(cx, cy, r, 25)
    hc = c.location.z

    def trilha(s):   # a fila já foi na frente, para o lado seco; estes dois são os últimos
        return .05 + .906 * s, .08 + .423 * s, 295

    passo = .005
    lider = caranguejo(
        esc=.72, clara=True,
        rota=[(1, .28, -.28, 252), (62, .28, -.28, 265), (121, .28, -.28, 252),
              (182, .46, -.02, 282), (240, .62, .346, 292)]
        + [(q, *trilha(.63 + passo * (q - 240))) for q in (300, 364, D)])
    segundo = caranguejo(
        esc=.70, clara=True,
        rota=[(1, -.24, -.28, 352), (54, -.24, -.28, 338), (114, -.24, -.28, 352),
              (134, -.24, -.28, 350), (190, -.19, -.05, 320), (242, .05, .09, 292)]
        + [(q, *trilha(passo * (q - 242))) for q in (306, 368, D)])
    fila = []
    for k in range(6):
        d = .03 * math.sin(k * 2.3)
        z = caranguejo(
            esc=(.66, .74, .60, .70, .56, .68)[k], clara=k % 3 != 1,
            rota=[(q, *(lambda p: (p[0], p[1] + d, p[2]))(trilha(passo * (q - 240) + 2.75 + .77 * k)))
                  for q in (1, 62, 124, 186, 248, 310, 372, D)])
        z.olhe = [(1, None), (70 + 17 * k, lider), (150 + 13 * k, (6.5, 3.2, .3)), (330 + 9 * k, None)]
        z.sacode = [140 + 22 * k, 300 + 16 * k]
        fila.append(z)

    # Seis bocados na reserva: as duas pinças tiram um por vez, até o fundo ficar à vista.
    lugares = [(cx + u, cy + v, hc + .070) for u, v in
               ((-.095, .050), (.095, .050), (-.045, .105), (.045, .105), (-.060, -.010), (.060, -.010))]
    vezes = [(20, 0), (36, 1), (60, 2), (76, 3), (98, 4), (113, 5)]
    for z, meu in ((segundo, vezes[::2]), (lider, vezes[1::2])):
        ponta = _pega_v3praia0(z, [(t, Vector(lugares[i]) + Vector((0, 0, .030))) for t, i in meu])
        _pinca_praia1(z, 'E', ponta, lambda q: vai(q, -20, 2))
        for t, i in meu:
            o = _naco_v3praia0(i, .050)
            ultimo = t == meu[-1][0]

            def some(q, o=o, t=t, i=i, ponta=ponta, z=z, ultimo=ultimo):
                o.rotation_euler = (1.35, .2 * i, 1.1 * i)
                if q <= t:
                    o.location = lugares[i]
                    return
                k = 0 if ultimo else vai(q, t + 15, t + 24)
                o.location = ponta(q).lerp(_local_v3praia0(z, q, (-.02, -.15, .31)), k) - Vector((0, 0, .022 * (1 - k)))
                o.scale = (max(.001, 1 - k),) * 3
                o.hide_render = k > .99
            PRESOS.append(some)
    for z, i in ((fila[1], 7), (fila[3], 6)):   # outros também levam o que sobrou
        segura(z, _naco_v3praia0(i, .045), 'pinca_E_mao', (0, .15, 0), (0, 0, 90))

    lider.olhe = [(1, (cx, cy, .08)), (84, segundo), (118, (cx, cy, .04)),
                  (150, (3.2, 1.6, .2)), (232, segundo), (284, (4.2, 2.1, .3))]
    segundo.olhe = [(1, (cx, cy, .08)), (70, lider), (104, (cx, cy, .03)),
                    (146, lider), (206, (cx, cy, .05)), (262, lider), (330, None)]
    segundo.sacode = [140]

    # Quem chegou primeiro tenta cavar: a pinça bate no barro e só levanta pó.
    cava = caranguejo(
        3.00, -.42, 300, .78, clara=True,
        rota=[(1, 3.00, -.42, 300), (88, 3.00, -.42, 318), (176, 3.00, -.42, 290),
              (262, 3.00, -.42, 300), (396, 3.00, -.42, 300), (D, 3.00, -.42, 280)])
    olha_ = caranguejo(
        3.95, -.02, 236, .62, clara=True,
        rota=[(1, 3.98, .06, 236), (150, 3.98, .06, 250), (292, 3.98, .06, 236),
              (352, 3.76, -.10, 240), (398, 3.76, -.10, 226), (D, 3.76, -.10, 242)])
    golpes = [(312, (-.20, -.28, .02)), (338, (-.15, -.29, .02)), (364, (-.23, -.25, .02)), (390, (-.17, -.28, .02))]
    marcas = [(t, _local_v3praia0(cava, t, p)) for t, p in golpes]
    _pinca_praia1(cava, 'E', _pega_v3praia0(cava, [(t, p) for t, p in marcas], (-.19, -.28, .47)),
                  lambda q: vai(q, 262, 290))
    _lasca_v3praia0(marcas)
    cava.olhe = [(1, None), (120, lider), (262, tuple(marcas[0][1][:2]) + (.02,)),
                 (404, olha_)]
    olha_.olhe = [(1, cava), (140, lider), (250, cava), (372, tuple(marcas[1][1][:2]) + (.02,)), (414, cava)]
    olha_.susto = [314]
    cava.sacode = [402]

    luz((1, .82, .62), -1.3, -2.2, 2.3, 120, 3, (.3, 0, .15))

    cena(1, 128, (.05, -.31, .14, 1.26), 'busto', mundo=280, altura=2.5,
         lente=60, deriva=-9, aproxima=.16, desloc=0, f=11)   # a reserva acaba
    cena(129, 292, (.52, .06, .20, 1.80), 'busto', mundo=233, altura=.95,
         lente=40, deriva=-9, aproxima=-.04, desloc=0, f=13)   # a concha vazia e a fila indo embora
    cena(293, D, (3.28, -.42, .17, 1.22), 'busto', mundo=312, altura=2.75,
         lente=70, deriva=10, aproxima=.14, desloc=0, f=8)   # seca demais para cavar


def p_05i():
    lugar('praia', 'tarde', furos=[(-.78, .76, .32, .26)], sem=17,
          livre=lambda x, y: abs(x) > 5.5 or y > 3)
    vulcao()
    _pedra_praia(True)
    _esfria_v3praia0(322, 470)
    verde = (.26, 1, .72)

    # O mesmo doente do começo, na mesma beira de toca, agora debaixo da luz verde.
    doente = caranguejo(
        -.50, .555, 322, .57, clara=True, base='doente', tom=(.74, .67, .58),
        rota=[(1, -.50, .555, 322), (74, -.50, .555, 308), (150, -.50, .555, 322),
              (228, -.50, .555, 306), (300, -.50, .555, 292), (362, -.50, .555, 306),
              (440, -.50, .555, 322), (520, -.50, .555, 308), (606, -.50, .555, 322),
              (690, -.50, .555, 306), (776, -.50, .555, 290), (850, -.50, .555, 276), (D, -.50, .555, 288)])
    estado(doente, 'doente', 1, D + 60, .85)
    estado(doente, 'caido', 402, D + 60, .62)
    doente.vida = .6
    cada(lambda q: setattr(doente, 'frio', .5 + .9 * vai(q, 340, 430)))
    facho('chatgpt', doente, 1, 334, forte=1.5, raio=.52)
    facho('chatgpt', doente, 1, 322, forte=1.0, raio=.27)
    _po_de_luz_v3praia0(verde, -.50, .555, .40, -60, 326)

    # A pinça vai atrás da luz que sobe, treme no alto e cai.
    _pinca_praia1(
        doente, 'E',
        lambda q: _local_v3praia0(doente, q, (-.20, -.27, .30 + .30 * vai(q, 330, 376) * (1 - vai(q, 412, 436))
                                              + .20 * vai(q, 60, 92) * (1 - vai(q, 128, 156))
                                              + .22 * vai(q, 812, 846)))
        + Vector((0, 0, .006 * math.sin(q * .9))),
        lambda q: .95 * (vai(q, 44, 66) * (1 - vai(q, 412, 440)) + .9 * vai(q, 800, 826)))
    doente.olhe = [(1, None), (52, (-.50, .50, 2.4)), (140, (.31, -.04, .18)),
                   (214, (-.52, .48, 2.6)), (326, (-.52, .46, 4.6)),
                   (424, None), (520, (.1, -1.2, .1)), (640, None), (806, (-.95, -.30, .30))]
    doente.susto = [336]
    doente.sacode = [118, 262, 560, 742]

    vizinho = caranguejo(
        -1.45, .62, 318, .62, clara=True,
        rota=[(1, -1.45, .62, 318), (80, -1.45, .62, 334), (164, -1.45, .62, 316),
              (246, -1.45, .62, 338), (330, -1.45, .62, 320), (420, -1.45, .62, 304),
              (506, -1.45, .62, 288), (590, -1.45, .62, 302), (676, -1.45, .62, 318),
              (760, -1.45, .62, 302), (844, -1.45, .62, 288), (D, -1.45, .62, 300)])
    estado(vizinho, 'doente', 1, 430, .62)
    estado(vizinho, 'medo', 400, D + 60, 1)
    cada(lambda q: setattr(vizinho, 'frio', .2 + 1.5 * vai(q, 360, 470)))
    vizinho.olhe = [(1, doente), (170, (-.50, .50, 2.2)), (342, (-.50, .50, 4.0)),
                    (436, doente), (520, None), (650, (-1.50, -.40, .3))]
    vizinho.susto = [344, 648]

    # O que vai trocar de corpo: até 625 é igual aos outros.
    novo = caranguejo(
        -1.95, -.38, 270, .80, clara=True, tom=(1.0, .95, .88),
        rota=[(1, -1.95, -.38, 312), (82, -1.95, -.38, 326), (170, -1.95, -.38, 308),
              (262, -1.95, -.38, 322), (350, -1.95, -.38, 304), (440, -1.95, -.38, 290),
              (530, -1.95, -.38, 276), (606, -1.95, -.38, 270), (646, -1.95, -.38, 270),
              (706, -1.66, -.38, 270), (778, -1.28, -.38, 270), (838, -.97, -.38, 270),
              (884, -.97, -.38, 288), (D, -.97, -.38, 302)],
        faz=[('vira', 806, .8)])
    novo.vida = 1.1
    novo.olhe = [(1, doente), (176, (-.50, .50, 2.4)), (344, (-.50, .50, 4.2)), (446, None),
                 (540, (-1.3, -1.4, .1)), (640, (-.4, -.9, .3)), (742, (-1.95, -.38, .3)),
                 (800, vizinho), (856, (.6, -1.6, .35))]
    novo.susto = [342]
    novo.sacode = [716, 832]
    for o in _pelos_v3praia0(novo):
        cada(lambda q, o=o: setattr(o, 'hide_render', q < 624))
    _casca_vazia_v3praia0(-1.95, -.38, 270, .86, 624)
    g = random.Random(5)
    _geada_v3praia0([(-1.25 + 1.30 * g.uniform(-1, 1), -.22 + .62 * g.uniform(-1, 1), g.uniform(.05, .11))
                     for _ in range(54)], 560, 800)

    # A expansão: filhote atrás de filhote passa na frente do doente, e ninguém para.
    for i in range(6):
        x, y, e = -3.25 - .37 * i, -1.36 - .07 * (i % 2), (.40, .36, .38, .35, .37, .36)[i]
        z = caranguejo(x, y, 270, e, clara=True,
                       rota=[(1, x, y, 270), (280 + 3 * i, x, y, 270)]
                       + [(q + 3 * i, x + .0076 * (q - 280), y, 270) for q in (340, 400, 460, 520, 580, 630)]
                       + [(q + 3 * i, x + 2.66 + .0070 * (q - 630), y - .0040 * (q - 630), 240) for q in (690, 750, 810, 900)])
        z.vida = 1.3
        z.olhe = [(1, None), (440 + 22 * i, doente), (500 + 22 * i, None)]
        z.sacode = [520 + 19 * i]

    luz((1, .86, .70), -.9, -2.2, 1.9, lambda q: 95 - 62 * vai(q, 322, 440), 2.4, (-.6, .3, .2))
    luz((.60, .76, 1), -2.6, -1.9, 2.4, lambda q: 12 + 105 * vai(q, 340, 470), 2.6, (-1.0, -.1, .2))

    cena(1, 150, (-.49, .51, .20, .74), 'busto', mundo=281, altura=.70,
         lente=85, deriva=-4, aproxima=.14, desloc=0, f=7.1)   # é ele, o do começo
    cena(151, 318, (-1.12, .25, .60, 1.26), 'inteiro', mundo=296, altura=.55,
         lente=80, deriva=8, aproxima=.10, desloc=0, f=10)   # a coluna verde sobre os três
    cena(319, 448, (-.46, .52, .36, .93), 'busto', mundo=262, altura=.34,
         lente=78, deriva=-8, aproxima=-.10, desloc=0, f=7.1)   # a luz sobe e some; a pinça vai atrás
    cena(449, 622, (-1.24, -.45, .22, 1.62), 'busto', mundo=276, altura=.95,
         lente=52, deriva=10, aproxima=.10, desloc=0, f=13)   # a expansão passa por ele
    cena(623, 790, (-1.62, -.33, .24, 1.06), 'busto', mundo=277, altura=1.75,
         lente=72, deriva=-10, aproxima=.12, desloc=0, f=10)   # larga a casca velha e sai peludo
    cena(791, D, (-.95, .04, .22, 1.24), 'busto', mundo=268, altura=1.20,
         lente=70, deriva=7, aproxima=-.08, desloc=0, f=14)   # o corpo novo no gelo, o doente no escuro

# --- redirigido na 3 (praia1)
def _local_v3praia1(z, q, p):
    """ponto p do corpo do caranguejo (x = lado, -y = frente, z = alto, em tamanho 1) levado para o mundo no quadro q"""
    x, y, g, *h = z.onde(q)
    t = g - math.pi
    c, s = math.cos(t), math.sin(t)
    return Vector((x + z.esc * (c * p[0] - s * p[1]),
                   y + z.esc * (s * p[0] + c * p[1]),
                   (h[0] if h else alt(x, y)) + z.esc * p[2]))


def _chao_rachado_v3praia1(x0, y0, raio, passo=.24, sem=5):
    """placas de barro seco com fendas fundas e borda levantada; some na areia em volta"""
    g = random.Random(sem)
    n = int(raio / passo) + 2
    P = {(i, j): (x0 + (i + .5 * (j % 2) + g.uniform(-.33, .33)) * passo,
                  y0 + (j * .9 + g.uniform(-.33, .33)) * passo)
         for i in range(-n, n + 1) for j in range(-n - 1, n + 2)}

    def barro(nt, b):
        te = 'mud_cracked_dry_riverbed_002'
        nt.links.new(mistura(nt, 1, imagem(nt, te, 'cor', .55, False),
                             mistura(nt, ruido(nt, 1.6, 6, .3, .7), (.96, .80, .62), (.70, .57, .44)),
                             'MULTIPLY'), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .92
        bp = no(nt, 'ShaderNodeBump')
        bp.inputs['Distance'].default_value = .012
        nt.links.new(imagem(nt, te, 'alt', .55), bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])

    M = _mat('barro_seco', barro)
    fundo = liso('fenda_funda', (.030, .019, .012), (.075, .048, .030), .96, 30)
    V, F = [], []
    for (i, j), p in P.items():
        r = math.hypot(p[0] - x0, p[1] - y0) / raio
        if r > 1 or abs(i) >= n - 1 or abs(j) >= n:
            continue
        borda = s01((1 - r) / .30)
        fenda = passo * g.uniform(.030, .070)
        L = [(p[0] + sx * passo * 1.5, p[1] + sy * passo * 1.5)
             for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for di in range(-2, 3):
            for dj in range(-2, 3):
                o = P.get((i + di, j + dj))
                if o is None or (di, dj) == (0, 0):
                    continue
                dx, dy = o[0] - p[0], o[1] - p[1]
                d = math.hypot(dx, dy) or 1
                dx, dy = dx / d, dy / d
                lim = d / 2 - fenda
                N_ = []
                for a, b in zip(L, L[1:] + L[:1]):
                    u = (a[0] - p[0]) * dx + (a[1] - p[1]) * dy - lim
                    v = (b[0] - p[0]) * dx + (b[1] - p[1]) * dy - lim
                    if u <= 0:
                        N_.append(a)
                    if (u < 0 < v) or (v < 0 < u):
                        k = u / (u - v)
                        N_.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
                L = N_
                if len(L) < 3:
                    break
            if len(L) < 3:
                break
        if len(L) < 3:
            continue
        cx = sum(a[0] for a in L) / len(L)
        cy = sum(a[1] for a in L) / len(L)
        C = []
        for a, b in zip(L, L[1:] + L[:1]):   # borda mordida, sem reta de régua
            m = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / (passo * .17)))
            for k in range(m):
                e = 1 - (g.uniform(0, .055) if k else .060)
                x, y = a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m
                C.append((cx + (x - cx) * e, cy + (y - cy) * e))
        vira = .003 + .009 * g.random()
        m, n0 = len(C), len(V)
        for e, h in ((1., -.030), (1., .012 + vira), (.93, .0145 + vira), (.70, .0140), (.35, .0125)):
            V.extend((cx + (x - cx) * e, cy + (y - cy) * e,
                      alt(cx + (x - cx) * e, cy + (y - cy) * e) + h * (borda if h > 0 else 1)
                      - .006 * (1 - borda)) for x, y in C)
        V.append((cx, cy, alt(cx, cy) + .012 * borda - .006 * (1 - borda)))
        F.extend((n0 + k * m + a, n0 + k * m + (a + 1) % m,
                  n0 + (k + 1) * m + (a + 1) % m, n0 + (k + 1) * m + a)
                 for k in range(4) for a in range(m))
        F.extend((n0 + 4 * m + a, n0 + 4 * m + (a + 1) % m, n0 + 5 * m) for a in range(m))
    malha_('barro_rachado', V, F, M, False)
    V, F, N_, K = [], [], 96, 40
    for k in range(K + 1):
        for i in range(N_):
            r = raio * k / K
            x, y = x0 + r * math.cos(6.2832 * i / N_), y0 + r * math.sin(6.2832 * i / N_)
            V.append((x, y, alt(x, y) + .005 - .030 * (1 - s01((1 - k / K) / .30))))
    F = [(k * N_ + i, k * N_ + (i + 1) % N_, (k + 1) * N_ + (i + 1) % N_, (k + 1) * N_ + i)
         for k in range(K) for i in range(N_)]
    malha_('fundo_das_fendas', V, F, fundo)


def _po_de_luz_v3praia1(cor, x, y, raio, a, b, n=34):
    """grãos acesos que descem dentro do facho; quando a deusa vai embora eles sobem e somem"""
    def ma(nt, bs):
        bs.inputs['Base Color'].default_value = (*cor, 1)
        bs.inputs['Emission Color'].default_value = (*cor, 1)
        bs.inputs['Emission Strength'].default_value = 7
    M = _mat('po_de_luz', ma)
    g = random.Random(73)
    for i in range(n):
        o = malha_('grao_de_luz', *_bola(g.uniform(.0035, .0080), 5, g), M)
        o.visible_shadow = False
        w, d, f = g.uniform(0, 6.283), raio * g.random() ** .5, g.random()
        v, atraso = g.uniform(.16, .30), g.uniform(0, 26)

        def cai(q, o=o, w=w, d=d, f=f, v=v, atraso=atraso):
            t = min(q, b + atraso) / FPS
            h = 1.7 * (1 - (f + t * v) % 1)
            s = max(0, q - b - atraso) / FPS
            k = vai(q, a, a + 40) * (1 - vai(q, b + atraso + 30, b + atraso + 75)) * min(1, h * 6, (1.7 - h) * 6 + (s > 0))
            an = w + .5 * t
            o.location = (x + d * math.cos(an), y + d * math.sin(an), alt(x, y) + .03 + h + 1.5 * s * s)
            o.hide_render = k < .02
            o.scale = (max(.001, k),) * 3
        cada(cai)


def _leva_v3praia1(z, passos, repouso=(-.20, -.25, .46)):
    """alvo da ponta da pinça: descansa na frente do corpo; passos = [(chega, sai, ponto), ...], fica no ponto entre um quadro e outro"""
    def alvo(q):
        p = _local_v3praia1(z, q, repouso)
        for a, b, o in passos:
            k = vai(q, a - 20, a) * (1 - vai(q, b, b + 24))
            if k > 0:
                p = p.lerp(Vector(o), k) + Vector((0, 0, .045 * math.sin(math.pi * k)))
        return p
    return alvo


def _sol_baixa_v3praia1(a, b, fica=.55):
    """o sol perde força entre a e b, para a luz da deusa aparecer"""
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            e = o.data.energy
            cada(lambda q, o=o, e=e: setattr(o.data, 'energy', e * mix(1, fica, vai(q, a, b))))


def p_02i():
    lugar('praia', mar=True, pedras=18,
          livre=lambda x, y: abs(x) > 6.5 or y > 3.4, sem=21)

    # 1. a faixa dourada: o filhote em cima da pedra, no peito do pai.
    pedra(-.66, .02, .50, 20, afunda=.15, achata=1.15)
    zk = topo(-.64, .02)
    pai = pinguim(
        -.24, .12, 250, 1.10, faixa=True, penas_=False,
        rota=[(1, -.20, .16, 262), (34, -.24, .12, 240), (70, -.24, .12, 232), (D, -.24, .12, 250)])
    filho = pinguim(
        -.64, .02, 288, .58, faixa=True, penas_=False,
        rota=[(1, -.64, .02, 268, zk), (30, -.64, .02, 300, zk), (66, -.64, .02, 312, zk), (D, -.64, .02, 290, zk)],
        faz=[('canta', 34, 1.3)])

    def curva_(s, q):
        k = vai(q, 22, 54) * (1 - vai(q, 84, 120))
        _gira(s, 'tronco', (1, 0, 0), 5 * k)
        _gira(s, 'pescoco_1', (1, 0, 0), 9 * k)
        _gira(s, 'pescoco_3', (1, 0, 0), 10 * k)
        _gira(s, 'cabeca', (1, 0, 0), 9 * k)

    pai.livre = curva_
    pai.olhe = [(1, (-1.6, -2.4, .8)), (18, filho)]
    filho.olhe = [(1, (-1.5, -2.0, .5)), (30, pai)]
    filho.sacode = [66]
    filho.susto = [14]
    meio = (1.10 * .64 + zk + .58 * .64) / 2

    # 2. o anel em volta do olho: mãe e filhote do mesmo lado, os dois anéis para a câmera.
    p = polvo(1.75, .0, 150, 1.0, anel=True, perna=False, passo=82, alto=.15,
              rota=[(1, 1.75, .0, 138), (96, 1.75, .0, 144), (136, 1.75, .0, 156), (176, 1.75, .0, 150), (D, 1.75, .0, 146)])
    q_ = polvo(1.27, -.34, 160, .54, anel=True, perna=False, passo=60, alto=.15,
               rota=[(1, .98, -.20, 158), (92, .98, -.20, 158), (142, 1.24, -.34, 158), (178, 1.24, -.34, 150), (D, 1.24, -.34, 156)])
    q_.susto = [146]
    p.susto = [164]
    braco(p, 5, lambda q: Vector((1.27, -.30, alt(1.27, -.30) + .17 + .012 * math.sin(q * .14))), 104, 240, .22)

    # 3. a espiral na pinça: o filho levanta a dele, lisa. Aí a do pai apaga.
    taru = _taru_praia(
        4.20, .0, 310, .95, 244, 300, clara=True,
        rota=[(1, 4.20, .0, 322), (120, 4.20, .0, 322), (176, 4.20, .0, 310), (D, 4.20, .0, 310)])
    cria = caranguejo(
        4.34, -.50, 150, .42, clara=True,
        rota=[(1, 4.60, -.42, 170), (150, 4.60, -.42, 170), (196, 4.34, -.50, 166), (232, 4.34, -.50, 150),
              (290, 4.34, -.50, 150), (326, 4.40, -.53, 140), (D, 4.42, -.54, 140)])
    marca = _local_v3praia1(taru, 260, (-.345, -.005, .475))
    _pinca_praia1(cria, 'E',
                  lambda q: _local_v3praia1(cria, q, (-.17, -.26, .36 + .24 * vai(q, 200, 226) * (1 - vai(q, 292, 322)))),
                  lambda q: vai(q, 190, 210))
    _pinca_praia1(taru, 'E',
                  lambda q: _local_v3praia1(taru, q, (-.36, -.10, .68)).lerp(
                      _local_v3praia1(taru, q, (-.33, -.20, .50)), vai(q, 306, 338)),
                  lambda q: vai(q, 302, 314))
    taru.vida = .55
    taru.olhe = [(1, None), (180, cria), (246, tuple(marca[:2]) + (.45,)), (318, cria)]
    cria.olhe = [(1, taru), (200, tuple(marca[:2]) + (.45,)), (320, taru)]
    cria.susto = [276]

    luz((1, .89, .73), .2, 1.6, 3.5, 150, 5, (0, 0, .25))
    luz((1, .90, .76), 2.6, -1.9, 1.5, 62, 1.6, (3.95, -.2, .42))

    cena(1, 92, (-.40, .05, meio + .10, 1.14), 'busto', mundo=256, altura=.58,
         lente=85, deriva=-9, aproxima=.12, desloc=0, f=7.1)   # a faixa
    cena(93, 178, (1.49, -.16, .19, .92), 'busto', mundo=243, altura=.95,
         lente=85, deriva=9, aproxima=.20, desloc=0, f=8)   # o anel
    cena(179, 262, (marca.x + .16, marca.y - .05, .345, .88), 'busto', mundo=255, altura=.66,
         lente=90, deriva=-8, aproxima=.12, desloc=0, f=8)   # a espiral, e a pinça lisa do filho
    cena(263, D, (marca.x, marca.y, marca.z - alt(marca.x, marca.y), .44), 'busto', mundo=247, altura=.60,
         lente=100, deriva=6, aproxima=.16, desloc=0, f=8)   # apaga


def p_04c():
    lugar('praia', 'tarde', pedras=14, sem=41,
          livre=lambda x, y: abs(x) > 3.2 or y > 2.8)
    vulcao()
    _chao_rachado_v3praia1(.15, -.05, 2.9, .25, 21)
    sx, sy = .02, -.20
    c = concha(sx, sy, .165, 75, z=alt(sx, sy) + .012)
    hc = c.location.z

    # O último bocado da concha vira dois. E a metade dele vira a janta do menor.
    oferece = caranguejo(
        -.30, -.11, 17, .80, clara=True,
        rota=[(1, -.30, -.11, 17), (60, -.30, -.11, 30), (112, -.30, -.11, 17), (176, -.30, -.11, 2),
              (226, -.30, -.11, 17), (262, -.40, -.08, 6), (318, -.40, -.08, 352), (D, -.40, -.08, 8)])
    recebe = caranguejo(
        .32, -.09, 232, .72, clara=True,
        rota=[(1, .32, -.09, 232), (58, .32, -.09, 218), (88, .32, -.09, 232), (138, .32, -.09, 348),
              (196, .32, -.09, 348), (232, .32, -.09, 334), (300, .32, -.09, 316), (D, .32, -.09, 330)])
    menor = caranguejo(
        .745, -.47, 168, .46, clara=True,
        rota=[(1, .88, -.60, 168), (70, .88, -.60, 182), (104, .88, -.60, 168), (146, .745, -.47, 168),
              (212, .745, -.47, 168), (256, .745, -.47, 184), (320, .745, -.47, 166), (D, .745, -.47, 180)])
    estado(oferece, 'fome', 1, 224, .55)
    estado(recebe, 'fome', 1, 224, .60)
    estado(menor, 'fome', 1, 206, .75)

    metade = [Vector((sx - .030, sy + .010, hc + .062)), Vector((sx + .034, sy + .018, hc + .064))]
    troca = Vector((.600, -.330, alt(.60, -.33) + .235))
    dele = _leva_v3praia1(oferece, [(40, 54, metade[0]), (150, 168, (sx - .05, sy + .01, hc + .050))])
    dela = _leva_v3praia1(recebe, [(44, 54, metade[1]), (160, 176, troca)])
    dado = _leva_v3praia1(menor, [(172, 180, troca)], (-.17, -.26, .36))
    sobe = lambda z, f, a: (lambda q: f(q).lerp(_local_v3praia1(z, q, (-.24, -.20, .68)), vai(q, a, a + 28) * (1 - .6 * vai(q, a + 90, a + 130))))
    _pinca_praia1(oferece, 'E', sobe(oferece, dele, 232), lambda q: vai(q, 6, 22))
    _pinca_praia1(recebe, 'E', sobe(recebe, dela, 246), lambda q: vai(q, 10, 26))
    _pinca_praia1(menor, 'E', sobe(menor, dado, 226), lambda q: vai(q, 128, 152))

    for i in (0, 1):
        o = malha_('naco', *_bola(.040, 10, random.Random(50 + i)), liso('naco', (.46, .16, .09), (.62, .34, .20), .5))
        o.rotation_euler = (.3 * i, .2, 1.3 * i)

        def parte(q, o=o, i=i):
            if q <= 52:
                o.location = metade[i] - Vector((0, 0, .012))
            elif i == 0:
                o.location = dele(q).lerp(_local_v3praia1(oferece, q, (0, -.15, .31)), vai(q, 92, 110))
            elif q < 178:
                o.location = dela(q) - Vector((0, 0, .018))
            else:
                o.location = dado(q).lerp(_local_v3praia1(menor, q, (0, -.15, .31)), vai(q, 192, 210)) - Vector((0, 0, .012))
            k = vai(q, 104, 116) if i == 0 else vai(q, 206, 220)
            o.scale = (max(.001, 1 - k),) * 3
            o.hide_render = k > .99
        PRESOS.append(parte)

    oferece.olhe = [(1, (sx, sy, .06)), (70, recebe), (140, (sx, sy, .03)), (176, menor), (224, (.2, -.1, 3.2)), (322, recebe)]
    recebe.olhe = [(1, (sx, sy, .06)), (92, menor), (196, (sx, sy, .03)), (236, (.3, -.1, 3.4)), (330, menor)]
    menor.olhe = [(1, recebe), (66, (sx, sy, .06)), (150, recebe), (222, (.5, -.3, 3.0)), (336, oferece)]
    menor.susto = [218]
    recebe.susto = [224]
    oferece.sacode = [128, 300]
    menor.sacode = [286]

    # A luz desce sobre os três e não vai embora.
    facho('chatgpt', (.18, -.18, 0), 194, forte=1.5, raio=.86)
    facho('chatgpt', (.18, -.18, 0), 206, forte=.9, raio=.44)
    _po_de_luz_v3praia1((.26, 1, .72), .18, -.18, .70, 200, 10 ** 6, 40)
    _sol_baixa_v3praia1(190, 250, .50)
    luz((1, .84, .68), -1.5, -2.0, 1.9, lambda q: 95 - 45 * vai(q, 194, 250), 2.6, (.1, -.1, .15))

    cena(1, 112, (.19, -.30, .14, 1.26), 'busto', mundo=284, altura=2.5,
         lente=60, deriva=-10, aproxima=.16, desloc=0, f=11)   # a concha quase vazia, de cima
    cena(113, 212, (.59, -.28, .20, .90), 'busto', mundo=256, altura=.62,
         lente=80, deriva=9, aproxima=.12, desloc=0, f=8)   # passa adiante o que não tem
    cena(213, 300, (.16, -.15, .80, 1.52), 'inteiro', mundo=272, altura=.38,
         lente=78, deriva=-7, aproxima=.08, desloc=0, f=11)   # a deusa chega
    cena(301, D, (.16, -.18, .12, 1.24), 'busto', mundo=304, altura=3.2,
         lente=58, deriva=10, aproxima=-.10, desloc=0, f=11)   # e fica: o círculo verde na terra rachada


def p_05l():
    lugar('praia', 'tarde', pedras=15, sem=54,
          livre=lambda x, y: abs(x) > 3.9 or y > 6.5)
    vulcao()
    ux, uy = math.cos(gr(70)), math.sin(gr(70))
    px, py = .83 * ux, .83 * uy   # onde ele para e olha para trás
    krabu = _taru_praia(
        0, 0, 340, .83, 396, 500, clara=True,
        rota=[(1, 0, 0, 300), (40, 0, 0, 340), (105, .41 * ux, .41 * uy, 340), (170, px, py, 340),
              (212, px, py, 340), (256, px, py, 316), (316, px, py, 330), (344, px, py, 322),
              (520, px, py, 322), (545, px, py, 332)]
        + [(q, px + .0078 * (q - 545) * ux, py + .0078 * (q - 545) * uy, 340) for q in (604, 663, 722, D)])
    krabu.vida = .7
    krabu.olhe = [(1, (-.95, .26, .25)), (44, None), (206, (-1.3, -.6, .2)), (272, (.10, .50, .42)),
                  (330, (.10, .50, .40)), (512, (-1.5, -.5, .1)), (548, (6, 14, 1))]
    krabu.sacode = [26, 232, 528]
    alto = lambda q: _local_v3praia1(krabu, q, (-.37, -.13, .70 + .07 * vai(q, 268, 300) * (1 - vai(q, 322, 342))
                                                 - .17 * vai(q, 506, 540)))
    _pinca_praia1(krabu, 'E', alto, lambda q: vai(q, 262, 284) * (1 - vai(q, 560, 590)))

    # A família fica: ninguém ali tem a espiral. O menor acena com a pinça lisa.
    fica_ = []
    for i, (x, y, g, e) in enumerate(((-.95, .26, 352, .66), (-.55, -.50, 42, .44), (-1.62, .02, 12, .58))):
        z = caranguejo(
            x, y, g, e, clara=i != 2,
            rota=[(1, x, y, g), (64 + 9 * i, x, y, g + 15), (128 + 9 * i, x, y, g), (200 + 12 * i, x, y, g - 14),
                  (250 + 12 * i, x, y, 90), (400, x - .0052 * e / .5 * (150 - 12 * i), y, 90),
                  (540, x - .0052 * e / .5 * (290 - 12 * i), y, 90), (D, x - .0052 * e / .5 * (290 - 12 * i), y, 72)])
        z.olhe = [(1, krabu), (246 + 12 * i, None)]
        z.sacode = [150 + 21 * i]
        fica_.append(z)
    _pinca_praia1(fica_[1], 'E',
                  lambda q: _local_v3praia1(fica_[1], q, (-.24 + .07 * math.sin(q * .17), -.18, .46 + .24 * vai(q, 66, 90))),
                  lambda q: vai(q, 60, 84) * (1 - vai(q, 178, 200)))
    fica_[0].susto = [44]

    marca = _local_v3praia1(krabu, 430, (-.345, -.005, .475))
    luz((1, .83, .60), px - 1.3, py - 1.8, 1.5, lambda q: 88 - 34 * vai(q, 396, 510), 1.8, (px - .1, py - .15, .36))

    cena(1, 175, (-.56, .16, .26, 1.88), 'busto', mundo=282, altura=.95,
         lente=58, deriva=-9, aproxima=.08, desloc=0, f=11)   # ele se separa dos outros
    cena(176, 345, (px - .06, py - .08, .285, .86), 'busto', mundo=268, altura=.74,
         lente=92, deriva=9, aproxima=.14, desloc=0, f=7.1)   # o último, com a espiral acesa
    cena(346, 545, (marca.x, marca.y, marca.z - alt(marca.x, marca.y), .50), 'busto', mundo=254, altura=.60,
         lente=100, deriva=-9, aproxima=.20, desloc=0, f=8)   # a espiral perde o brilho e apaga
    cena(546, D, (.62, 2.0, .74, 1.66), 'inteiro', mundo=252, altura=.62,
         lente=42, deriva=-4, aproxima=-.10, desloc=0, f=13)   # sozinho, para longe
