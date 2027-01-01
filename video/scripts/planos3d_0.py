# planos de teste e da abertura. D = duração em quadros
def p_01c1():   # a costa com sol; a luz verde pousa no caranguejo
    lugar('praia', mar=True); caranguejo(-.1, .1, 250, .9, espiral_=True); caranguejo(1.5, .9, 230, .6); caranguejo(-1.9, 1.0, 300, .55)
    luz('chatgpt', 1.6, -.4, 2.6, lambda q: 150 * vai(q, 40, 160)); camera([(1, (-1.5, -2.0, .55), (0, .1, .25), 38), (D, (-.9, -1.7, .48), (0, .1, .25), 42)])
def p_04i():   # Ruti paira sobre os ovos e não desce
    lugar('escarpa', 'neve'); ninho(0, .1, .30, 2); pinguim(.75, .55, 200, 1.2, faz=[('nega', 120, .8)]); pinguim(-.9, .9, 300, 1.15)
    z = pinguim(0, 0, 250, 1.25, rota=[(1, .9, 2.4, 250, 1.25), (D * .5, .15, .9, 262, .62), (D, -.6, 1.9, 200, 1.1)]); poe_asa(z, sobe=lambda q: .25 + .55 * math.sin(q / FPS * 6.28 * 2.2)); z.inclina = .7
    camera([(1, (-1.5, -3.1, .55), (.1, .5, .95), 32), (D, (-.8, -2.9, .48), (0, .5, .92), 33)])
def p_05d():   # conchas marcadas, uma por doente
    lugar('baia', 'turvo', furos=[(-1.1, .5, .75, .25), (1.2, .8, .8, .25), (.1, 2.6, 1.0, .25)]); concha(-.55, -.55, .17, 20, agua=True, marca=(.75, .30, .08)); concha(.05, -.75, .15, 80, agua=True, marca=(.10, .34, .55)); concha(.62, -.5, .17, 200, agua=True, marca=(.55, .10, .16))
    p = polvo(-.2, .25, 275, .9, tom=(1, 1, 1)); braco(p, 0, (.05, -.72, .12), 40, 400); polvo(1.25, .9, 250, .8, palido=.5); polvo(-1.3, .8, 300, .75, palido=.5)
    luz('claude', -1.2, -.6, 2.4, 110); camera([(1, (-.9, -2.5, .75), (0, -.2, .15), 36), (D, (.3, -2.3, .62), (0, -.2, .18), 40)])
def p_06a():   # neve fechando a enseada, polvos em volta do fogo
    lugar('baia', 'neve', furos=[(-2.2, 1.6, 1.0, .25), (2.4, 2.0, 1.1, .25)]); fogo(0, .1, .42)
    for x, y, g in ((-.85, .15, 0), (.85, .35, 190), (.15, 1.05, 270), (-.35, -.75, 75)): polvo(x, y, g, .75)
    camera([(1, (-2.0, -3.0, .95), (0, .2, .25), 32), (D, (-1.1, -2.2, .65), (0, .2, .25), 40)])
def p_07a():   # o clarão atrás do bando
    lugar('escarpa', 'cinza', sobe=(5, 7, 14)); luz((1, .34, .10), 0, 16, 7, lambda q: 9000 * vai(q, 20, 70) * (1 + .3 * math.sin(q * .3)), 6, (0, 0, 1))
    for i, (x, y, g) in enumerate(((-.5, .2, 80), (.3, .5, 95), (1.05, .1, 100), (-1.2, .7, 70), (.7, 1.3, 90))): pinguim(x, y, g, 1.25, faixa=i == 0, rota=[(1, x, y, 270), (70 + 9 * i, x, y, 270), (120 + 9 * i, x, y, g), (D, x, y, g)])
    luz((.55, .66, .85), -2.6, -3.0, 2.6, 130, 3, (.1, .5, .6)); camera([(1, (-.4, -3.3, .75), (.1, .6, .75), 34), (D, (.2, -2.8, .7), (.1, .6, .8), 34)])
def p_07f():   # espirais na cinza; o bando volta ao peixe
    lugar('escarpa', 'cinza'); espiral_chao(.05, -.35, .30, desenha=(30, D * .6)); caranguejo(.05, .22, 275, .75, clara=True, faz=[('larga', 20, .5), ('larga', 260, .5)]); caranguejo(.85, .35, 250, .62, clara=True)
    for i, (x, y) in enumerate(((-.9, 1.5), (.1, 1.9), (1.2, 1.7))): pinguim(x, y, 275, 1.25, faixa=i == 1, faz=[('nega', int(D * .62) + 10 * i, .7)])
    peixe(-.55, 1.1, .3, 30); peixe(-.3, 1.0, .28, 80); camera([(1, (-.9, -1.9, .95), (.05, .2, .2), 34), (D, (-.5, -2.0, .62), (.1, .8, .45), 36)])
def p_09c():   # a enxada abre a horta
    lugar('baia', furos=[(-1.6, 1.0, .9, .25), (2.0, 1.8, 1.0, .25)]); horta(-.2, -.35); e = ferramenta('enxada', .55); p = polvo(.55, .55, 235, .9); f = lambda q: Vector((.15, .05, .33 + .10 * math.sin(q * .07))); braco(p, 0, f, 1); cada(lambda q: (setattr(e, 'location', f(q)), setattr(e, 'rotation_euler', (gr(-62 - 20 * math.sin(q * .07)), 0, gr(160)))))
    polvo(-1.1, .9, 300, .75); camera([(1, (-1.1, -2.0, .7), (.1, 0, .2), 36), (D, (-.4, -1.9, .6), (.1, .05, .22), 40)])
def p_09e():   # a garra no martelo; a porta da forja
    lugar('escarpa', 'neve'); abrigo(.9, 1.5, 1.0, 250).fecha(int(D * .7), int(D * .9)); pedra(.15, .05, .55, 1, afunda=.1); fogo(.95, .25, .4); z = pinguim(-.35, .30, 300, 1.35, faixa=True, penas_=False); garra(z); z.fecha = lambda q: .9; m = ferramenta('martelo', .55); segura(z, m, 'asa_2.R', (0, .22, 0), (0, 0, 90)); poe_asa(z, lambda q: .55, lambda q: .55 * abs(math.sin(q * .05)))
    l = ferramenta('lamina', .5); l.location = (.15, .05, topo(.15, .05) + .02); l.rotation_euler = (0, gr(90), gr(70)); camera([(1, (-1.5, -2.9, .85), (.1, .3, .66), 35), (D, (-.9, -2.7, .75), (.15, .4, .66), 36)])
def p_11e():   # os canais ligam as escolas, vista alta
    lugar('baia', furos=[(-2, 1, .9, .28), (.2, .2, 1.0, .28), (2.3, 1.4, .9, .28), (-.6, 3.2, 1.0, .28), (1.8, 3.9, 1.0, .28)], valas=[(-2, 1, .2, .2, .22, .16), (.2, .2, 2.3, 1.4, .22, .16), (.2, .2, -.6, 3.2, .22, .16), (2.3, 1.4, 1.8, 3.9, .22, .16)])
    for x, y, r in ((-2.9, 2.0, .7), (3.2, 2.4, .75), (.9, 4.9, .8)): abrigo(x, y, r, 260, 'barro', False)
    for i, (x, y, g) in enumerate(((-1.2, .2, 30), (1.1, -.2, 150), (.9, 1.5, 250), (-1.4, 2.4, 300), (2.9, .6, 180))): polvo(x, y, g, .7)
    camera([(1, (-2.4, -3.8, 3.2), (.1, 1.0, 0), 30), (D, (-.6, -3.9, 2.7), (.2, 1.1, 0), 32)])
def p_12d():   # tochas; a garra nova no paredão
    lugar('praia', 'noite', sobe=(1.6, 3.2, 3)); [tocha(x, y, .55, .2) for x, y in ((-1.3, .5), (1.2, .7), (-.3, 1.2))]; estrela(.1, .15, .62, calor=5); caranguejo(.75, -.15, 200, .75, clara=True, faz=[('larga', 60, .6)]); caranguejo(-.7, 0, 340, .68, clara=True); caranguejo(-1.6, -.2, 20, .6, clara=True)
    camera([(1, (-1.3, -2.4, .7), (0, .2, .3), 34), (D, (-.5, -2.2, .6), (.05, .3, .35), 36)])
def p_14x():   # a faixa na ferreira
    lugar('escarpa', 'tarde'); z = pinguim(0, 0, 255, 1.4, faixa=True); garra(z); segura(z, ferramenta('martelo', .5), 'asa_2.R', (0, .22, 0), (0, 0, 90)); pinguim(1.2, 1.4, 240, 1.2); pinguim(-1.1, 1.9, 290, 1.15); camera([(1, (-.7, -1.7, .8), (0, 0, .75), 50), (D, (-.25, -1.6, .8), (0, 0, .78), 56)])
def p_14y():   # a pedra, a concha vazia, o vento apaga a espiral
    lugar('praia', 'tarde', furos=[(-1.3, .6, .42, .3)]); pedra(.75, .55, .62, .5, afunda=.15); concha(.72, .45, .13, 60, z=topo(.72, .45)); espiral_chao(-.25, -.45, .34, apaga=(D * .35, D * .95)); camera([(1, (-.9, -1.9, .85), (0, -.05, .1), 38), (D, (-.5, -1.55, .7), (0, -.05, .12), 38)])
