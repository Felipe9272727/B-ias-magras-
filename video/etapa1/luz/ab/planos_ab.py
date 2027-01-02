"""Quem aparece em cada plano da abertura, onde fica e o que faz. Tudo no eixo do lugar (lugar.py): a = direita, b = frente."""
import math
import numpy as np
import lugar as L
QUADROS = dict(k3_pedra_chegam=95, k3_toca_doente=108, k3_pedra_larga=68, k3_pedra_costas=103, k3_pedra_toca=178, k3_pedra_toca_b=183, k3_pedra_de_dentro=133, k3_ensina_cima=447, k3_concha_perto=216, k0_olho=33, k0_de_cima=218, k0_de_cima_b=83, k0_do_chao=132)
CONCHA_NA_PEDRA = ('k3_pedra_toca', 'k3_pedra_toca_b', 'k3_pedra_de_dentro', 'k3_concha_perto', 'k3_pedra_costas')          # planos em que ela já está lá
RECOLHIDA = dict(E=dict(pos=(.006, -.066, .004), rumo=(-.72, -.60, -.34)), D=dict(pos=(.008, -.064, .002), rumo=(-.74, -.58, -.34)))


def concha_na_pedra(L):
    x, y = L.mundo(*L.CONCHA); g = math.radians(28.); M = np.eye(4); M[:3, :3] = [[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]]; M[:3, 3] = x, y, L.nivel_pedra() - .0006; return M


def doente():
    """deitado na boca da toca: barriga no chão, patas recolhidas, pinças juntas; só respira e, uma vez, mexe uma pata"""
    a, b = L.TOCA - L.M * .085; return dict(quem='doente', chao=L.piso, plano=dict(inicio=L.mundo(a, b), rumo=L.giro(*L.M) + 7., alto=.0262, abre=(.70, .74), assimetria=.5, semente=5, pinca=RECOLHIDA, gestos=[dict(o='corpo', t=.9, dur=.7, para=(0, 0, -.0012, 1.5, -2., 0)), dict(o='corpo', t=2.3, dur=.9, para=(0, 0, 0, 0, 0, 0)), dict(o='recolhe_olho', t=1.7, olho='D', dur=.3)]))


ANDANDO = dict(alto=.0385, longe=.975, recua2=.004, ordem=.007, dobra_no_ar=.16, vao=.0080, teto=dict(D=.058, E=.062), casco_pesa=dict(cede=(.95, .75, 15.), rola=(.75, .75, 340.), sobe=(4.6, .5, .0068), tranco=(.9, .8, 3.)))          # o jeito de andar da v23/v24 da cena A
LEVA = dict(pos=(.012, -.090, .0250), rumo=(-.30, -.94, -.12), topo=(0., -.12, .99), abre=7.)      # a pinça E segura a concha pela beira, na frente do corpo
MAO_D = dict(pos=(.016, -.074, .0225), rumo=(-.74, -.66, -.06))
def arrancadas(v, de, ate, k):
    """velocidade em arrancadas, como nos vídeos: sobe depressa, cai depressa, nunca zera. v = média em m/s"""
    g = np.random.default_rng(k); t, L_ = de, []
    while t < ate: L_ += [(t, v * .55), (t + .20, v * (1.55 + .35 * g.random())), (t + .42, v * .62)]; t += .62 + .25 * g.random()
    return [q for q in L_ if q[0] < ate] + [(ate + .01, v * .6)]
def anda_de(a, b, v, de, ate, k): d = np.array(b, float) - a; d = d / np.hypot(*d); return [dict(perfil=arrancadas(v, de, ate, k), rumo=tuple(d[0] * L.U + d[1] * L.F), ate=L.mundo(*b), varia=.12, passo=.85)]


def bichos(nome):
    if nome in ('k3_pedra_toca', 'k3_pedra_toca_b', 'k3_toca_doente'): return [doente()]
    if nome == 'k3_pedra_chegam':                                       # vêm de longe pela esquerda, um atrás do outro, de lado
        a = dict(quem='leva a comida', concha=dict(nivel=True), plano=dict(ANDANDO, semente=11, rumo=L.giro(-.44, -.90), pinca=dict(E=LEVA, D=MAO_D), andar=anda_de((-1.02, 1.16), (-.36, .74), .165, -.6, 3.7, 3)))
        b = dict(quem='vem junto', plano=dict(ANDANDO, semente=18, rumo=L.giro(-.42, -.91), pinca=dict(E=MAO_D, D=MAO_D), andar=anda_de((-1.30, 1.50), (-.62, 1.10), .160, -.6, 3.7, 8))); return [a, b]
    if nome == 'k3_pedra_larga':                                        # o primeiro já está atrás da pedra: estica a pinça, pousa, solta e recolhe; o outro espera
        x, y = -.206, .170; a = dict(quem='pousa', concha=dict(solta=1.12), plano=dict(alto=.0360, inicio=L.mundo(x, y), rumo=L.giro(.0, -1.), semente=7, vao=.0030, teto=dict(E=.085, D=.058), pinca=dict(E=dict(LEVA, pos=(.004, -.098, .0690)), D=MAO_D), gestos=[dict(o='corpo', t=.10, dur=.75, para=(0, -.008, -.002, 0, 3., 0)), dict(o='pose', t=.10, pinca='E', dur=.92, pos=(-.002, -.110, .0545)), dict(o='mira', t=.1, olho='E', para=(14., 0.), dur=.3), dict(o='mira', t=.16, olho='D', para=(14., 0.), dur=.3), dict(o='pose', t=1.14, pinca='E', dur=.22, abre=24.), dict(o='pose', t=1.42, pinca='E', dur=.62, pos=(.012, -.086, .0640), rumo=(-.50, -.84, -.14)), dict(o='corpo', t=1.45, dur=.6, para=(0, .006, 0, 0, 0, 2.)), dict(o='pose', t=2.02, pinca='E', dur=.5, abre=4., pos=(.016, -.072, .0420))]))
        b = dict(quem='espera atrás', plano=dict(alto=.0370, inicio=L.mundo(-.47, .44), rumo=L.giro(.42, -.90), semente=9, pinca=dict(E=MAO_D, D=MAO_D), gestos=[dict(o='pata', t=.5, pata='D2', para=(.006, -.004)), dict(o='corpo', t=.9, dur=.5, para=(.002, 0, -.001, 1.2, 0, 3.))])); return [a, b]
    if nome == 'k3_pedra_costas':                                       # de costas, indo embora pela esquerda, para o lado do mar
        a = dict(quem='vai na frente', plano=dict(ANDANDO, semente=13, rumo=L.giro(.50, .86), pinca=dict(E=MAO_D, D=MAO_D), andar=anda_de((-.45, 1.00), (-1.02, 1.42), .150, -.6, 4.0, 5)))
        b = dict(quem='vai atrás', plano=dict(ANDANDO, semente=16, rumo=L.giro(.42, .90), pinca=dict(E=MAO_D, D=MAO_D), andar=anda_de((-.14, .74), (-.66, 1.10), .150, -.6, 4.0, 6))); return [a, b]
    return []
