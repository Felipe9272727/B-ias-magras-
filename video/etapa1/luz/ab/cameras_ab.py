"""Luz e câmeras dos planos da abertura com caranguejo. Um plano por vez (variável PLANO). Todos começam em t = 0 e têm 12 quadros de sobra. Câmera sempre com deriva lenta"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); _B = os.environ.get('PH', '.') + '/blocos/video/etapa1'; sys.path += [p for p in (AQUI, _B + '/praia', _B + '/chao') if p not in sys.path]
import lugar as L, planos_ab as P
import costa as C, roteiro as R
L.ORIG['k3'] or L.usa()
PLANO = os.environ.get('PLANO', 'k3_pedra_toca'); DUR = (P.QUADROS[PLANO] + 12) / 30.; PLANOS = [(PLANO, 0., DUR)]; LUZ = dict(R.LUZ); SENSOR = 24.89
if PLANO.endswith('_b'): LUZ['azimute'] = 219                     # a segunda vez: o sol andou um pouco (o céu e o sol giram juntos)


def treme(t, k): return sum(math.sin(t * (1.1 + .83 * i) + 2.4 * i + k) / (1 + i) for i in range(3)) / 1.6
def poe(de, para, mm, foco, abertura=11, t=0., k=0., mao=.0012):
    """de, para, foco = (a, b, altura acima da areia naquele ponto do lugar); a mão que segura balança um milímetro"""
    def em(q, h0=None): x, y = L.mundo(q[0], q[1]); return np.array((x, y, L.ORIG['z'] + q[2]))
    a, b, f = em(de), em(para), em(foco); a = a + mao * np.array((treme(t, k), treme(t, k + 2.), .6 * treme(t, k + 4.))); return dict(pos=tuple(map(float, a)), alvo=tuple(map(float, b)), mm=mm, foco=tuple(map(float, f)), abertura=abertura, sensor=SENSOR)
def entre(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))


def camera(nome, t, corpo=None):
    u = t / DUR; c = (*L.CONCHA, L.PEDRA['topo'] + .010)
    if nome == 'k3_pedra_toca': return poe(entre((.06, -.90, .165), (.045, -.83, .160), u), (.20, .80, .010), 28, (-.20, .0, .05), 13, t, 1.)
    if nome == 'k3_pedra_toca_b': return poe(entre((.045, -.72, .140), (.03, -.66, .136), u), (.21, .85, .010), 30, (-.20, .0, .05), 13, t, 2.)
    if nome == 'k3_toca_doente': return poe(entre((-.19, -1.10, .135), (-.165, -1.07, .133), u), (.612, 1.03, .034), 100, (*(L.TOCA - L.M * .05), .03), 9, t, 3., .0006)
    if nome == 'k3_pedra_de_dentro': p = L.TOCA - L.M * .27; return poe(entre((*p, .012), (*(p + L.M * .018), .014), u), (-.20, 0., .030), 27, (-.20, 0., .05), 9, t, 4., .0008)
    if nome == 'k3_concha_perto': return poe(entre((-.318, -.150, .092), (-.300, -.156, .090), u), (c[0] + .004, c[1], c[2] - .001), 62, (c[0], c[1] - .008, c[2]), 13, t, 5., .0005)
    if nome == 'k3_pedra_chegam': return poe(entre((-.085, -.43, .086), (-.100, -.41, .084), u), (-.44, .62, .030), 40, (-.48, .82, .035), 8, t, 6.)
    if nome == 'k3_pedra_larga': return poe(entre((-.385, -.215, .100), (-.372, -.222, .097), u), (-.212, .070, .050), 42, (-.207, .045, .058), 11, t, 7., .0008)
    if nome == 'k3_pedra_costas': return poe(entre((-.095, -.285, .098), (-.110, -.270, .096), u), (-.300, .30, .035), 40, (c[0], c[1], c[2]), 7, t, 8.)
    raise KeyError(nome)
