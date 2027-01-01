# laboratório: só para ver as ferramentas funcionando (não entra no filme)
def p_t1():   # estados do caranguejo lado a lado, facho e conversão
    lugar('praia', 'tarde', pedras=12); vulcao()
    a = caranguejo(-1.5, .2, 265, .8, clara=True); b = caranguejo(-.5, .2, 265, .8, clara=True); estado(b, 'doente'); c = caranguejo(.5, .2, 265, .8, clara=True); estado(c, 'caido'); d = caranguejo(1.5, .2, 265, .8, clara=True, base='doente')
    g = caranguejo(4.2, -.4, 250, .8, clara=True); converte(g, 'chatgpt', 'gemini', 120)
    cena(1, 110, [a, b, c, d], 'inteiro', lado=10); cena(111, 300, g, 'aberto', lado=20)
def p_t2():   # vulcão e multidão
    lugar('praia', 'seca', pedras=10); vulcao(erupta=60); z = pinguim(-.5, 0, 75, 1.3, faixa=True); z.susto = [70]; estado(z, 'medo', 75)
    r = random.Random(3); multidao('pinguim', [(r.uniform(-5, 5), r.uniform(2, 9), r.uniform(40, 110)) for _ in range(16)], 1.2); multidao('caranguejo', [(r.uniform(-4, 4), r.uniform(1.2, 6), r.uniform(200, 320)) for _ in range(12)], .8, clara=True)
    cena(1, 300, z, 'geral', mundo=250, altura=1.0, desloc=0, lente=22)

def p_t3():   # plumagem: rosto, corpo, filhote
    lugar('praia', 'tarde', pedras=10); z = pinguim(0, 0, 262, 1.3, faixa=True); f = pinguim(.62, -.30, 200, .62); u = pinguim(-.85, .35, 300, 1.25)
    cena(1, 100, z, 'olhos', lado=62, altura=1.0); cena(101, 200, z, 'busto', lado=18); cena(201, 300, [z, f, u], 'inteiro', lado=-20); cena(301, 400, f, 'busto', lado=30); cena(401, 500, z, 'inteiro', lado=150)
def p_t4():   # plumagem na neve e de longe
    lugar('escarpa', pedras=10); z = pinguim(0, 0, 262, 1.3); z.asa = None; u = pinguim(-.75, .5, 250, 1.3, faixa=True); r = random.Random(3); multidao('pinguim', [(r.uniform(-4, 4), r.uniform(2, 7), r.uniform(230, 310)) for _ in range(14)], 1.2)
    cena(1, 100, z, 'olhos', lado=-50, altura=1.0); cena(101, 200, [z, u], 'aberto', lado=10)
