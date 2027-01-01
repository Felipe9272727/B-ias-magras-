def _ave_escarpa2(x, y, g, e, **kw):
    z = pinguim(x, y, g, e, **kw)
    garra(z)
    return z

def _rota_escarpa2(*pontos):
    return [(1 + int(t * (D - 1)), x, y, g) for t, x, y, g in pontos]

def _onda_escarpa2(q, a, b, c, d):
    return vai(q / D, a, b) * (1 - vai(q / D, c, d))

def _inclina_escarpa2(z, *gestos):
    cada(lambda q: setattr(z, 'inclina', sum(k * _onda_escarpa2(q, a, b, c, d) for k, a, b, c, d in gestos)))

def _grupo_escarpa2(cria):
    antes = set(bpy.data.objects)
    cria()
    return set(bpy.data.objects) - antes

def _move_escarpa2(grupo, desloc):
    raizes = [(o, Vector(o.location)) for o in grupo if o.parent not in grupo]
    def move(q):
        v = Vector(desloc(q))
        for o, p in raizes:
            o.location = p + v
    cada(move)

def _partilha_escarpa2(x, y, dx, dy, a, b, c=.24, g=15):
    grupo = _grupo_escarpa2(lambda: peixe(x, y, c, g))
    def desloc(q):
        t = vai(q / D, a, b)
        return (dx * t, dy * t, alt(x + dx * t, y + dy * t) - alt(x, y))
    _move_escarpa2(grupo, desloc)

def _forja_escarpa2(x, y, r, g, a, b):
    i = len(TODO)
    porta = abrigo(x, y, r, g)
    porta.fecha(D + 1 - int(D * b), D + 1 - int(D * a))
    for j in range(i, len(TODO)):
        f = TODO[j]
        TODO[j] = lambda q, f=f: f(D + 1 - q)
    return porta

def _esfria_escarpa2(x, y, tam, a, b):
    antes = set(bpy.data.materials)
    grupo = _grupo_escarpa2(lambda: estrela(x, y, tam, calor=5))
    canais = []
    for m in set(bpy.data.materials) - antes:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type in ('EMISSION', 'BSDF_PRINCIPLED'):
                    canais.extend((s, s.default_value) for s in n.inputs if s.name in ('Strength', 'Emission Strength') and not s.is_linked)
    lampadas = [(o.data, o.data.energy) for o in grupo if o.type == 'LIGHT']
    def esfria(q):
        k = (1 - vai(q / D, a, b)) ** 2
        for s, v in canais:
            s.default_value = v * k
        for l, v in lampadas:
            l.energy = v * k
    cada(esfria)
    luz((1, .29, .055), x, y, .34, lambda q: 19 * (1 - vai(q / D, a, b)) ** 2, .48, (x, y, 0))

def p_10d():  # Os dois da frente fecham a passagem e a recusa percorre o bando.
    lugar('escarpa', 'tarde', sobe=(3.4, 1.3, 5))
    for i, (x, g) in enumerate(((-.83, 289), (0, 272), (.83, 250))):
        _ave_escarpa2(x, 1.05, g, 1.10, faz=[('nega', int(D * (.57 + .055 * i)), 1.05)])
    for i, s in enumerate((-1, 1)):
        g = 0 if s < 0 else 180
        r = _rota_escarpa2((0, s * .79, .04, g), (.12, s * .79, .04, g), (.43, s * .40, .04, g), (.55, s * .40, .04, 270 - s * 9), (1, s * .40, .04, 270 - s * 9))
        _ave_escarpa2(s * .79, .04, g, 1.21, rota=r, faixa=i == 0, faz=[('nega', int(D * (.49 + .05 * i)), .95)])
    luz((.88, .92, 1), 1.4, -2.9, 2.4, 150, 3, (0, .4, .6))
    camera([(1, (1.24, -4.20, .72), (.08, .36, .61), 44, 5.6), (D, (.35, -3.94, .60), (0, .30, .63), 44, 5.6)])

def p_10g():  # À noite o peixe passa de um para outro e a asa continua aberta quando o azul recua.
    lugar('escarpa', 'noite', sobe=(3.5, 1.5, 5))
    fogo(-1.49, -.43, .36, forca=22); peixe(-.20, -.22, .23, 65); _partilha_escarpa2(-.39, -.24, -.31, .035, .22, .305, .24, 18)
    a = _ave_escarpa2(-.93, .22, 308, 1.13, faz=[('nega', int(D * .49), .78)]); _inclina_escarpa2(a, (.43, .17, .235, .30, .36), (.31, .77, .82, .87, .94))
    b = _ave_escarpa2(.35, .13, 263, 1.26, faixa=True, faz=[('abriga', int(D * .34), .86)])
    fi = _ave_escarpa2(.97, -.94, 92, .46, rota=_rota_escarpa2((0, .97, -.94, 92), (.29, .97, -.94, 92), (.47, .94, -.025, 92), (.54, .94, -.025, 248), (1, .94, -.025, 248)))
    _ave_escarpa2(-.49, 1.19, 284, 1.05, faz=[('nega', int(D * .53), .85)]); _ave_escarpa2(.56, 1.28, 250, 1.07, faz=[('abriga', int(D * .76), .85)])
    luz((1, .76, .54), .75, -2.3, 2.2, 125, 3, (0, .2, .5)); luz('gemini', 1.05, -.7, 2.4, lambda q: 155 * _onda_escarpa2(q, .54, .65, .76, .96), 2.3, (.32, .2, .5))
    u, v = int(D * .325), int(D * .65)
    cena(1, u, [a, b], 'inteiro', lado=40, altura=.40, lente=60, deriva=9, aproxima=.10)   # a roda no fogo
    cena(u + 1, u + 190, fi, 'busto', lado=35, altura=1.1, deriva=-8, aproxima=.12)   # o filhote entra
    cena(u + 191, v, b, 'olhos', lado=-32, altura=.84, deriva=7, aproxima=.12)   # quem abriga
    cena(v + 1, D, [b, a, fi], 'aberto', lado=-25, altura=.55, lente=45, deriva=10, aproxima=-.16)   # a asa fica aberta


def p_11a():  # A febre dobra o primeiro sobre os ovos e logo o vizinho repete o tremor.
    lugar('escarpa', 'neve', sobe=(3.2, 1.1, 4))
    for x, y in ((-.64, -.39), (0, -.42), (.64, -.39), (-.32, 1.36), (.32, 1.36)):
        ninho(x, y, .32, 2)
    a = _ave_escarpa2(-.82, .29, 293, 1.10)
    b = _ave_escarpa2(0, .34, 267, 1.19)
    c = _ave_escarpa2(.82, .29, 245, 1.10, faz=[('nega', int(D * .47), .85)])
    _inclina_escarpa2(a, (.35, .08, .23, .89, 1.20), (.105, .25, .29, .32, .36), (.09, .39, .43, .46, .50))
    _inclina_escarpa2(b, (.38, .40, .57, .95, 1.24), (.12, .59, .63, .65, .69), (.095, .72, .76, .78, .82))
    _inclina_escarpa2(c, (.28, .73, .90, 1, 1.24))
    luz((.82, .91, 1), -1.5, -2.7, 2.3, 105, 3, (0, .1, .5))
    camera([(1, (-1.75, -3.34, .94), (-.27, .10, .48), 36, 5.6), (D, (-.46, -3.14, .73), (.15, .13, .49), 35, 5.6)])

def p_11b():  # Tovra hesita junto ao doente e atravessa sozinho a distância que vai guardar.
    lugar('escarpa', 'neve', sobe=(3.6, 1.8, 5))
    abrigo(-.42, 1.39, .82, 285, 'pedra', False); ninho(-1.03, -.53, .31, 1); ninho(-.41, -.53, .31, 2)
    concha(-.075, .24, .145, 24, agua=True); horta(-.35, .34, fil=1, col=2, passo=.105, alto=.105)
    a = _ave_escarpa2(-.89, .10, 302, 1.08); _inclina_escarpa2(a, (.36, .025, .15, .86, 1.22), (.10, .20, .245, .27, .31), (.09, .66, .70, .73, .77))
    r = _rota_escarpa2((0, .38, -.05, 194), (.46, .38, -.05, 194), (.55, .38, -.05, 275), (.61, .38, -.05, 356), (.80, 1.32, -.12, 356), (.91, 1.32, -.12, 185), (1, 1.32, -.12, 185))
    z = _ave_escarpa2(.38, -.05, 194, 1.19, faixa=True, rota=r); _inclina_escarpa2(z, (.17, .09, .19, .32, .45), (.085, .90, .96, 1, 1.1))
    luz('gemini', .85, -1.0, 2.2, lambda q: 175 * _onda_escarpa2(q, .33, .48, .73, .98), 2.1, (.37, .02, .5))
    luz((.91, .95, 1), -1.7, -2.8, 2.7, 95, 3, (-.4, .1, .4))
    u = int(D * .52)
    camera([(1, (1.67, -3.26, .63), (.02, .03, .60), 36, 5), (u, (.86, -3.11, .58), (.13, -.015, .61), 35, 5)],
           [(u + 1, (-.92, -3.95, .87), (.03, .02, .49), 35, 5.6), (D, (-.16, -3.77, .74), (.16, -.04, .52), 36, 5.6)])

def p_11c():  # De dentro da entrada vemos as duas ofertas, o ouvido atento de Tovra e a laje que as exclui.
    lugar('escarpa', 'neve', livre=lambda x, y: not (-2.3 < x < 3.4 and -3.3 < y < 3.1))
    porta = abrigo(0, -1.18, 1.18, 90); porta.fecha(int(D * .855), int(D * .975))
    for x in (-1.05, 0, 1.05): ninho(x, 2.29, .32, 0)
    concha(-.43, .19, .135, 28, agua=True); horta(-.70, .24, fil=1, col=2, passo=.095, alto=.085)
    caranguejo(-1.29, .63, 270, .77, clara=True, rota=_rota_escarpa2((0, -1.29, .63, 270), (.12, -1.29, .63, 270), (.32, -.48, .63, 270), (1, -.48, .63, 270)), faz=[('larga', int(D * .33), .82)])
    for x, y, g in ((.225, .38, 15), (.48, .29, 70), (.735, .39, 135)): concha(x, y, .098, g)
    p = polvo(.63, 1.52, 270, .70, palido=.9, rota=_rota_escarpa2((0, .63, 1.52, 270), (.31, .63, 1.52, 270), (.50, .63, .96, 270), (1, .63, .96, 270))); braco(p, 0, (.48, .29, alt(.48, .29) + .065), int(D * .51), int(D * .66))
    z = _ave_escarpa2(1.43, -2.25, 118, 1.13, faixa=True, faz=[('nega', int(D * .717), 1.05)]); _inclina_escarpa2(z, (.13, .62, .69, .74, .81))
    luz((.83, .91, 1), 1.45, -3.4, 2.4, 120, 2.8, (1.35, -2.1, .6)); luz((1, .91, .78), -.1, -.75, 1.3, 42, 1.6, (0, .5, .15))
    u, v = int(D * .67), int(D * .815)
    camera([(1, (.60, -1.82, .25), (-.51, .71, .19), 51, 7), (int(D * .345), (.49, -1.73, .23), (-.43, .47, .16), 55, 7), (int(D * .51), (-.40, -1.77, .25), (.43, .60, .20), 51, 7), (u, (-.63, -1.84, .25), (.56, .68, .21), 53, 7)],
           [(u + 1, (.39, -5.39, .64), (1.43, -2.25, .58), 37, 4), (v, (.75, -5.24, .59), (1.43, -2.25, .57), 36, 4)],
           [(v + 1, (.15, -1.88, .235), (-.04, .36, .225), 45, 7), (D, (-.08, -1.70, .215), (.02, .16, .215), 48, 7)])

def p_12a():  # O risco de fogo some atrás da crista, o azul se extingue num ninho e o verde chega pelo chão.
    lugar('escarpa', 'noite', sobe=(1.55, 1.35, 1.36), livre=lambda x, y: not (-2.1 < x < 2.1 and -1.5 < y < 4.5))
    ninho(-.89, .35, .32, 0); ninho(.49, .035, .275, 1); ninho(1.26, .40, .27, 1)
    for i, (x, y) in enumerate(((.47, .67), (1.23, 1.02))):
        _ave_escarpa2(x, y, 264, 1.07, rota=_rota_escarpa2((0, x, y, 264), (.055 + i * .025, x, y, 264), (.15 + i * .025, x, y, 132), (.35, x, y, 132), (.58, x, y, 215), (1, x, y, 215)))
    astro = _grupo_escarpa2(lambda: estrela(-.62, 3.62, .37, z=.08, calor=10))
    _move_escarpa2(astro, lambda q: (1.86 * (1 - s01(q / (D * .205))), 0, 3.48 * (1 - s01(q / (D * .205)))))
    luz((1, .43, .14), -.62, 3.15, 2.25, lambda q: 2900 * _onda_escarpa2(q, .115, .163, .18, .285), 3.5, (0, .1, .45)); luz((.63, .73, .91), 1.2, -3, 2.9, 108, 3.4, (.3, .2, .5))
    luz('gemini', -1.15, -.4, 1.5, lambda q: 115 * (1 - vai(q / D, .17, .32)), 1.5, (-.89, .35, 0)); luz('gemini', 1.45, -.35, 1.85, 105, 1.65, (.95, .45, .25))
    caranguejo(-1.55, -.34, 87, .78, clara=True, rota=_rota_escarpa2((0, -1.55, -.34, 87), (.55, -1.55, -.34, 87), (.79, -.86, -.34, 87), (1, -.86, -.34, 87)), faz=[('larga', int(D * .81), .85)])
    luz('chatgpt', -1.1, -.62, 1.62, lambda q: 123 * vai(q / D, .58, .82), 1.65, (-.85, .07, .16))
    u, v = int(D * .30), int(D * .765)
    camera([(1, (.73, -3.48, .54), (.16, .66, .94), 34, 6.3), (u, (.43, -3.26, .48), (.06, .58, .78), 34, 6.3)], [(u + 1, (-.47, -2.55, .54), (-.89, .30, .115), 48, 5.6), (v, (-.60, -2.27, .37), (-.98, -.03, .15), 44, 5.6)], [(v + 1, (-1.16, -3.65, .65), (.02, .39, .50), 35, 6.3), (D, (-.43, -3.55, .55), (.06, .36, .52), 36, 6.3)])

def p_12c():  # Três pancadas de Rimva, a ordem azul e a entrada da forja livre para o primeiro visitante.
    lugar('escarpa', 'tarde', sobe=(3.5, 1.5, 5))
    _forja_escarpa2(.85, 1.37, .91, 252, .57, .77); fogo(1.22, .02, .38, forca=24)
    pedra(.13, .035, .42, 1, afunda=.28, achata=.52); estrela(.13, .035, .19, z=topo(.13, .035), calor=4.2)
    z = _ave_escarpa2(-.43, .32, 300, 1.24, faixa=True); z.fecha = lambda q: .94
    segura(z, ferramenta('martelo', .54), 'asa_2.R', (0, .22, 0), (0, 0, 90))
    golpes = (.135, .257, .387)
    poe_asa(z, lambda q: .54 + .22 * vai(q / D, .53, .75), lambda q: .06 + sum(.63 * _onda_escarpa2(q, t - .095, t - .036, t - .025, t) for t in golpes) + .23 * vai(q / D, .48, .65))
    luz((1, .36, .08), .13, -.18, .53, lambda q: 15 + sum(48 * _onda_escarpa2(q, t - .007, t, t + .005, t + .035) for t in golpes), .56, (.13, .035, .12))
    luz('gemini', -.88, -.85, 2.4, lambda q: 160 * _onda_escarpa2(q, .37, .49, .67, .92), 2.4, (-.26, .30, .61)); luz((1, .88, .73), -.6, -2.8, 2.3, 115, 3, (0, .25, .5))
    caranguejo(-1.42, -.85, 88, .69, clara=True, rota=_rota_escarpa2((0, -1.42, -.85, 88), (.63, -1.42, -.85, 88), (.95, .49, -.85, 88), (1, .49, -.85, 88)))
    u = int(D * .475)
    camera([(1, (-1.48, -3.19, .77), (-.18, .18, .57), 38, 5), (u, (-.64, -2.98, .62), (-.12, .17, .58), 35, 5)], [(u + 1, (1.57, -3.70, .75), (.25, .25, .53), 35, 5.6), (D, (.66, -3.38, .46), (.22, .10, .52), 35, 5.6)])

def p_12i():  # A pinça se recolhe, o último veio perde o calor e o caranguejo abandona a pedra.
    lugar('escarpa', 'tarde', sobe=(3.0, .9, 4))
    _esfria_escarpa2(-.15, -.19, .29, .19, .74)
    caranguejo(.32, .015, 261, .75, clara=True, faz=[('larga', int(D * .055), 1.08)], rota=_rota_escarpa2((0, .32, .015, 261), (.43, .32, .015, 261), (.91, 1.26, .015, 269), (1, 1.26, .015, 269)))
    luz((.81, .87, 1), -.65, -1.8, 1.6, 76, 2.4, (.05, -.10, .12))
    camera([(1, (.77, -2.04, .39), (.09, -.085, .16), 48, 4.5), (D, (.18, -1.65, .245), (-.15, -.19, .105), 52, 4)])

def p_12j():  # Dois famintos veem o peixe repartido e só um se aproxima da asa junto ao ninho.
    lugar('escarpa', 'neve', sobe=(3.6, 1.4, 5))
    ninho(1.30, .24, .275, 1); peixe(.31, .055, .23, 35); _partilha_escarpa2(.025, .015, -.34, .025, .15, .34, .245, 170)
    a = _ave_escarpa2(-.56, .65, 296, 1.11); _inclina_escarpa2(a, (.37, .23, .37, .45, .56))
    b = _ave_escarpa2(.60, .65, 251, 1.15, faz=[('abriga', int(D * .54), 1.04)]); _inclina_escarpa2(b, (.34, .035, .14, .22, .32))
    caranguejo(-1.03, -.59, 75, .65, clara=True, base='doente', faz=[('larga', int(D * .34), .72)])
    caranguejo(-.14, -.56, 87, .64, clara=True, rota=_rota_escarpa2((0, -.14, -.56, 87), (.39, -.14, -.56, 87), (.80, .78, -.47, 93), (1, .78, -.47, 93)), faz=[('larga', int(D * .78), .95)])
    luz('gemini', 1.35, -.80, 1.9, lambda q: 107 * vai(q / D, .64, .95), 1.8, (.83, -.12, .17))
    luz((1, .93, .81), -.8, -2.6, 2.4, 95, 3, (0, .28, .45))
    camera([(1, (-1.55, -3.33, .55), (-.20, .10, .47), 35, 6.3), (D, (-.40, -3.04, .39), (.36, .15, .49), 34, 6.3)])

def p_13g():  # O visitante ergue a pinça pela última vez e a porta desce entre os dois que continuam comendo.
    lugar('escarpa', 'tarde', sobe=(3.3, 1.5, 4))
    porta = abrigo(.02, 1.25, .98, 270); porta.fecha(int(D * .67), int(D * .91))
    for i, s in enumerate((-1, 1)):
        x = s * 1.03
        peixe(x - s * .085, -.25, .235, 65 + i * 105)
        z = _ave_escarpa2(x, .26, 270 - s * 18, 1.07, faz=[('nega', int(D * (.32 + .115 * i)), .93)])
        _inclina_escarpa2(z, (.32, .01 + .04 * i, .105 + .04 * i, .17 + .04 * i, .26 + .04 * i), (.30, .70 + .04 * i, .80 + .04 * i, .90 + .04 * i, 1.03 + .04 * i))
    caranguejo(-.59, -.87, 90, .75, clara=True, rota=_rota_escarpa2((0, -.59, -.87, 90), (.24, .015, -.87, 90), (1, .015, -.87, 90)), faz=[('larga', int(D * .255), .64)])
    luz((1, .88, .74), 1.15, -2.65, 2.45, 155, 3.1, (0, .15, .52))
    camera([(1, (1.22, -3.66, .45), (.02, .09, .46), 35, 6.3), (D, (.18, -3.22, .32), (.01, .12, .47), 34, 6.3)])

def p_13i():  # Da pedra fria à concha cheia, os caranguejos atravessam a frente da forja que se abre.
    lugar('escarpa', 'tarde', sobe=(3.4, 1.6, 5))
    _forja_escarpa2(-.68, 1.23, .91, 290, .37, .62); fogo(-1.22, -.02, .34, forca=21)
    estrela(1.10, -.24, .235, calor=0); concha(.24, -.21, .165, 38, agua=True)
    z = _ave_escarpa2(.52, .35, 244, 1.17, faixa=True); _inclina_escarpa2(z, (.36, .15, .27, .36, .48))
    poe_asa(z, lambda q: .12 + .68 * vai(q / D, .36, .60), lambda q: .055 + .12 * vai(q / D, .45, .65))
    caranguejo(1.29, -.81, 92, .68, clara=True, rota=_rota_escarpa2((0, 1.29, -.81, 92), (.39, 1.29, -.81, 92), (.82, -.46, -.81, 92), (1, -.46, -.81, 92)), faz=[('larga', int(D * .84), .85)])
    caranguejo(1.36, -1.49, 91, .61, clara=True, rota=_rota_escarpa2((0, 1.36, -1.49, 91), (.56, 1.36, -1.49, 91), (.97, .29, -1.49, 91), (1, .29, -1.49, 91)))
    luz((1, .88, .72), .35, -2.8, 2.6, 128, 3, (.05, .1, .5)); luz('gemini', -.15, -.75, 2.15, lambda q: 120 * vai(q / D, .58, .92), 2.25, (0, -.28, .16))
    u = int(D * .29)
    camera([(1, (-.58, -2.71, .46), (1.15, -.74, .15), 49, 5.6), (u, (-.24, -2.55, .35), (1.16, -.67, .14), 46, 5.6)],
           [(u + 1, (1.44, -4.02, .73), (.11, -.08, .43), 35, 6.3), (D, (.49, -3.66, .48), (-.10, -.15, .45), 35, 6.3)])

def p_14e():  # O azul abandona o rosto, atravessa a neve e fica na crista enquanto os dois se reencontram.
    lugar('escarpa', 'tarde', sobe=(1.85, 1.05, 3.4), livre=lambda x, y: not (-1.9 < x < 1.9 and -1.5 < y < 5.5))
    ninho(-1.18, .55, .29, 2); pedra(.13, 3.85, .74, 1.4, afunda=.32); pedra(-.74, 4.27, .54, .3)
    a = _ave_escarpa2(-.43, -.23, 252, 1.22, faixa=True, rota=_rota_escarpa2((0, -.43, -.23, 252), (.30, -.43, -.23, 252), (.49, -.43, -.23, 186), (.62, -.43, -.23, 113), (.84, -.43, -.23, 23), (1, -.43, -.23, 23)))
    b = _ave_escarpa2(.66, 1.18, 268, 1.10, rota=_rota_escarpa2((0, .66, 1.18, 268), (.51, .66, 1.18, 268), (.85, .62, -.12, 268), (.95, .62, -.12, 192), (1, .62, -.12, 192)))
    _inclina_escarpa2(b, (.13, .87, .94, .98, 1.08))
    luz('gemini', -.85, -1.12, 1.95, lambda q: 172 * (1 - vai(q / D, .28, .57)), 1.85, (-.43, -.2, .65))
    luz('gemini', -.20, 1.22, 1.92, lambda q: 125 * _onda_escarpa2(q, .32, .51, .57, .76), 1.6, (-.1, 1.44, .15))
    luz('gemini', .05, 3.85, 2.72, lambda q: 190 * vai(q / D, .55, .83), 1.95, (0, 3.85, 1.02))
    luz((1, .86, .72), 1.8, -2.8, 2.55, 135, 3.4, (0, .1, .6))
    u = int(D * .46)
    camera([(1, (-1.78, -3.53, .72), (-.35, -.14, .63), 38, 4.5), (u, (-.95, -3.29, .62), (-.31, -.12, .62), 35, 4.5)],
           [(u + 1, (1.55, -3.75, .53), (.05, .53, .68), 35, 6.3), (D, (.49, -3.92, .40), (.02, .52, .72), 37, 6.3)])

def p_14f():  # Ao rés da neve a asa baixa sobre o primeiro, recebe o segundo e deixa espaço para o terceiro.
    lugar('escarpa', 'neve', sobe=(3.7, 1.15, 5))
    z = _ave_escarpa2(-.28, .05, 274, 1.29, faixa=True, faz=[('abriga', 1, .94)])
    _ave_escarpa2(-1.13, 1.24, 302, 1.05, faz=[('abriga', int(D * .38), .86)])
    caranguejo(-.86, -.105, 284, .52, clara=True, faz=[('larga', int(D * .13), .65)])
    caranguejo(1.30, -.175, 270, .53, clara=True, rota=_rota_escarpa2((0, 1.30, -.175, 270), (.18, 1.30, -.175, 270), (.68, .295, -.175, 270), (1, .295, -.175, 270)), faz=[('larga', int(D * .71), .74)])
    caranguejo(1.37, -.825, 272, .48, clara=True, rota=_rota_escarpa2((0, 1.37, -.825, 272), (.49, 1.37, -.825, 272), (.78, 1.08, -.825, 272), (1, .72, -.825, 272)))
    luz((1, .91, .79), -.85, -2.4, 1.85, 122, 3.2, (-.23, .02, .46))
    luz('gemini', 1.35, -.42, 2.35, lambda q: 86 + 25 * vai(q / D, .27, .76), 3.0, (.05, .07, .26))
    camera([(1, (.62, -3.76, .145), (.045, .045, .555), 35, 6.3), (D, (.15, -3.43, .105), (-.015, .035, .555), 35, 6.3)])
