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


def bichos(nome):
    if nome in ('k3_pedra_toca', 'k3_pedra_toca_b', 'k3_toca_doente'): return [doente()]
    return []
