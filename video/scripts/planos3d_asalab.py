# laboratório da asa (não entra no filme): uma pose por faixa de 100 quadros
_POSE_ASA = [(1., 0.), (1., 0.), (.5, .15), (.5, .15), (.28, .15), (.10, .15), (1., 0.), (1., 0.), (1., .70), (1., -.36)]
def _lab_asa(clima=('praia', 'praia'), **k):
    lugar(*clima, pedras=0); z = pinguim(0, 0, 270, 1.3, faixa=True, **k); z.vida = .15; z.olhe = [(1, (0, -4, .8))]
    p = lambda q: _POSE_ASA[min(len(_POSE_ASA) - 1, int((q - 1) // 100))]; poe_asa(z, lambda q: p(q)[0], lambda q: p(q)[1]); return z
def p_za():
    z = _lab_asa(); omb = lambda l: (.34, -.30, .62, .62) if l == 'L' else (-.38, -.08, .62, .62)
    for i, (al, enq, mu, h) in enumerate(((z, 'aberto', 262, .7), (z, 'aberto', 96, .8), (z, 'inteiro', 240, .7), (z, 'inteiro', 110, .8), (z, 'inteiro', 300, .7), (z, 'inteiro', 240, .7), (omb('L'), 'inteiro', 285, 1.1), (omb('R'), 'inteiro', 80, 1.2), (z, 'aberto', 285, .6), (z, 'aberto', 225, .6))): cena(i * 100 + 1, i * 100 + 100, al, enq, mundo=mu, altura=h, deriva=0, aproxima=0, desloc=0)
def p_zb():   # voo: corpo deitado, batida em quatro tempos, e a neve
    lugar('escarpa', pedras=0); z = pinguim(0, 0, 270, 1.3, faixa=True, rota=[(1, 0, 0, 270, .6), (600, 0, 0, 270, .6)]); garra(z); z.inclina = 1.05; z.vida = .2; S = (.55, .2, -.3, .1, .3, .3); poe_asa(z, lambda q: 1. if q <= 500 else .7, lambda q: S[min(5, int((q - 1) // 100))])
    for i, (enq, mu, h) in enumerate((('aberto', 250, .2), ('aberto', 200, 1.3), ('aberto', 330, .8), ('aberto', 90, 2.2), ('busto', 215, 1.), ('aberto', 20, .8))): cena(i * 100 + 1, i * 100 + 100, z, enq, mundo=mu, altura=h, deriva=0, aproxima=0, desloc=0)
def p_zc():   # ações prontas (sem poe_asa) e asa sem penas
    lugar('praia', pedras=0); a = pinguim(-.75, 0, 270, 1.2, faz=[('abriga', 20)]); b = pinguim(.75, 0, 270, 1.2, penas_=False); poe_asa(b, lambda q: .05 + .9 * vai(q, 100, 200), lambda q: .2); cena(1, 300, [a, b], 'aberto', mundo=270, deriva=0, desloc=0)
