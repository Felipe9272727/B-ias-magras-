"""m_costa: a praia aprovada inteira (areia, agua, pedra, planta, Teide), com a malha igual ao longo do voo."""
import numpy as np
import costa as C, onda as O
T = {}; PRETA = (.30, .322, .325)      # areia de basalto: seca 4,5%, molhada 2,5%; e tira o rosado
ONDAS = ((-12.4, 3.9, 31), (-6.2, 4.2, 32), (.2, 3.95, 33), (5.4, 4.3, 34), (11.6, 4.0, 35), (17.5, 4.1, 36))

liso = C.altura_sl


def com_vento(s, l):
    """ondas de areia do vento, na malha: cristas de uns 40 cm de distancia e 2 cm de altura, so na areia seca; quem voa baixo precisa ver relevo passando"""
    a, b = O.lad('calombo'), O.lad('mancha'); seco = O.sobe(.5, 1.8, s - O.mare(l)) * (1 - O.sobe(14., 24., s)); u = (s * .42 + l * .91) / .40 * 6.283 + 2.6 * b(s * .5, l * .5) + 1.1 * a(s * .35, l * .35); z = liso(s, l)
    for ps, pl, r in C.PEDRAS:      # o monte de areia em volta da pedra grande saia da agua como um arco recortado: aqui ele fica no fundo
        if r > .5: z = z - .05 * r * np.exp(-np.square((np.hypot(s - ps, l - pl) / r - 1.75) / .35)) * (1 - O.sobe(0., 1.2, s - O.mare(l)))
    return z - .055 * O.sobe(.1, 1.1, O.mare(l) - s) + seco * .017 * (np.sin(u) + .32 * np.sin(2 * u + .9)) * np.clip(.65 + .5 * b(s * .33 + 3, l * .33), .1, 1.3)


def prepara():
    C.usa('agua'); C.altura_sl = com_vento; R = [a for a in C.ROCHAS if a[0] != 'seixos' and a[:3] != ('matacao', 5.2, 19.0)] + [('pedra_preta', 5.3, 19.0, 250, 0, 6, .95, .36, .062), ('lava', 6.35, 12.5, 75, -6, 10, 1.7, .165, .062), ('lava', 5.95, 11.75, 40, 10, 8, .7, .07, .062), ('lava', 6.9, 13.5, 300, 160, 6, .8, .08, .066)]      # seixo liso fora: so basalto poroso
    C.ROCHAS = R; C.PEDRAS = [(a[1], a[2], .24 * (C.TAM[a[0]][0] + C.TAM[a[0]][1]) * a[6]) for a in R if C.TAM[a[0]][0] * a[6] < 2.6]
def monta(cena, op, plano): prepara(); O.usa(list(ONDAS)); import praia; praia.Praia.PRETA = PRETA; T['praia'] = praia.Praia(cena, float(op.get('detalhe', 1)))
def plano(cena, nome, quadros): T['praia'].foca(quadros, s=5., l=0., com_graos=None, voo=(-8., 38., -.6, 11., .02), atras=3.)
def atualiza(cena, t): T['praia'].atualiza(t); print('PREPARA t=%.2f %.1f s' % (t, T['praia'].seg), flush=True)
