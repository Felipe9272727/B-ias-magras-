# laboratório: só para ver as ferramentas funcionando (não entra no filme)
def p_t1():   # estados do corpo, facho, conversão
    lugar('praia', 'tarde', pedras=12); vulcao()
    a = pinguim(-1.5, .3, 285, 1.3); estado(a, 'doente'); b = pinguim(-.5, .9, 270, 1.3); estado(b, 'velho'); e = pinguim(-.95, -.55, 200, 1.2); estado(e, 'caido')
    c = caranguejo(.5, .1, 265, .8, clara=True); estado(c, 'doente'); d = caranguejo(1.5, .3, 255, .8, clara=True); estado(d, 'caido', 60); f = polvo(.7, 1.5, 265, .9); estado(f, 'doente')
    g = caranguejo(2.5, -.1, 250, .8, clara=True); converte(g, 'chatgpt', 'gemini', 120); facho('claude', f, 60)
    cena(1, 90, [a, b, e], 'inteiro', lado=10); cena(91, 150, [c, d], 'inteiro', lado=5); cena(151, 300, g, 'aberto', lado=20, altura=.5)
def p_t2():   # vulcão e multidão
    lugar('praia', 'seca', pedras=10); vulcao(erupta=60); z = pinguim(-.5, 0, 75, 1.3, faixa=True); z.susto = [70]; estado(z, 'medo', 75)
    r = random.Random(3); multidao('pinguim', [(r.uniform(-5, 5), r.uniform(2, 9), r.uniform(40, 110)) for _ in range(16)], 1.2); multidao('caranguejo', [(r.uniform(-4, 4), r.uniform(1.2, 6), r.uniform(200, 320)) for _ in range(12)], .8, clara=True)
    cena(1, 300, z, 'geral', mundo=250, altura=1.0, desloc=0, lente=30)
