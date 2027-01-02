"""Luz e câmeras dos planos da abertura com caranguejo. Um plano por vez (variável PLANO). Todos começam em t = 0 e têm 12 quadros de sobra. Câmera sempre com deriva lenta"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); _B = os.environ.get('PH', '.') + '/blocos/video/etapa1'; sys.path += [p for p in (AQUI, _B + '/praia', _B + '/chao') if p not in sys.path]
import lugar as L, planos_ab as P
import costa as C, roteiro as R
L.ORIG['k3'] or L.usa()
PLANO = os.environ.get('PLANO', 'k3_pedra_toca'); DUR = (P.QUADROS[PLANO] + 12) / 30.; PLANOS = [(PLANO, 0., DUR)]; LUZ = dict(R.LUZ); SENSOR = 24.89
TOM = dict(k0_de_cima=.45, k0_de_cima_b=.45, k0_do_chao=.25, k0_olho=.25, k3_pedra_de_dentro=.9, k3_concha_perto=.35, k3_pedra_larga=.3, k3_pedra_chegam=.25, k3_pedra_costas=.25)          # casco escuro em areia úmida: um pouco mais de luz
if PLANO.endswith('_b'): LUZ['azimute'] = 219                     # a segunda vez: o sol andou um pouco (o céu e o sol giram juntos)


def treme(t, k): return sum(math.sin(t * (1.1 + .83 * i) + 2.4 * i + k) / (1 + i) for i in range(3)) / 1.6
def poe(de, para, mm, foco, abertura=11, t=0., k=0., mao=.0012, qual='k3'):
    """de, para, foco = (a, b, altura acima da areia naquele ponto do lugar); a mão que segura balança um milímetro"""
    h0 = L.ORIG['z'] if qual == 'k3' else float(C.altura(*map(np.array, L.mundo(0., 0., 'k0'))))
    def em(q): x, y = L.mundo(q[0], q[1], qual); return np.array((x, y, h0 + q[2]))
    a, b, f = em(de), em(para), em(foco); a = a + mao * np.array((treme(t, k), treme(t, k + 2.), .6 * treme(t, k + 4.))); return dict(pos=tuple(map(float, a)), alvo=tuple(map(float, b)), mm=mm, foco=tuple(map(float, f)), abertura=abertura, sensor=SENSOR)
def entre(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))


def camera(nome, t, corpo=None):
    u = t / DUR; c = (*L.CONCHA, L.PEDRA['topo'] + .010)
    if nome == 'k3_pedra_toca': return poe(entre((.06, -.90, .165), (.045, -.83, .160), u), (.040, .80, .010), 28, (-.20, .0, .05), 13, t, 1.)
    if nome == 'k3_pedra_toca_b': return poe(entre((.045, -.72, .140), (.03, -.66, .136), u), (.060, .85, .010), 28, (-.20, .0, .05), 13, t, 2.)
    if nome == 'k3_toca_doente': return poe(entre((-.19, -1.10, .135), (-.165, -1.07, .133), u), (.612, 1.03, .034), 100, (*(L.TOCA - L.M * .05), .03), 9, t, 3., .0006)
    if nome == 'k3_pedra_de_dentro': p = L.TOCA - L.M * .31 - L.W * .018; return poe(entre((*p, .008), (*(p + L.M * .022), .011), u), (-.20, 0., .034), 35, (-.20, 0., .05), 9, t, 4., .0008)
    if nome == 'k3_concha_perto': return poe(entre((-.318, -.152, .130), (-.300, -.158, .126), u), (c[0] + .002, c[1], c[2] + .003), 58, (c[0], c[1] - .010, c[2] + .004), 16, t, 5., .0005)
    if nome == 'k3_pedra_chegam': return poe(entre((-.085, -.43, .092), (-.100, -.41, .090), u), entre((-.97, 1.09, .032), (-.62, .85, .030), u), 60, entre((-.86, .97, .035), (-.44, .69, .035), u), 9, t, 6.)
    if nome == 'k3_pedra_larga': return poe(entre((-.420, -.215, .098), (-.408, -.200, .094), u), (-.190, .105, .058), 38, (c[0], c[1] + .012, c[2]), 11, t, 7., .0008)
    if nome == 'k3_pedra_costas': return poe(entre((-.095, -.285, .098), (-.110, -.270, .096), u), (-.255, .30, .037), 40, (c[0], c[1], c[2]), 10, t, 8.)
    if nome == 'k3_ensina_cima': x, y = L.CIMA; return poe(entre((x + .02, y - .455, 1.60), (x + .01, y - .37, 1.30), u), entre((x + .01, y - .006, .02), (x + .01, y + .005, .02), u), 31, (x, y, .03), 16, t, 9., .0020)
    if nome == 'k3_ensina_baixo': x, y = L.CIMA; return poe(entre((x + .300, y - .560, .066), (x + .275, y - .520, .061), u), (x + .070, y + .005, .034), 44, (x + .070, y + .005, .030), 7.5, t, 14., .0008)          # do ANDAR: pelo lado direito o companheiro fica de perfil contra o céu e o olhar dele para o doente lê
    if nome == 'k0_de_cima': return poe(entre((.02, -.33, 1.20), (-.01, -.30, 1.10), u), (0., .005, .02), 31, (0., 0., .03), 16, t, 10., .0020, 'k0')
    if nome == 'k0_de_cima_b': return poe(entre((-.03, -.25, .92), (-.02, -.24, .89), u), (-.02, .02, .02), 31, (0., 0., .03), 16, t, 11., .0020, 'k0')
    if nome == 'k0_do_chao': return poe(entre((.060, -.82, .110), (.040, -.81, .110), u), (.0, .10, .030), 42, (-.02, .0, .035), 11, t, 12., .0010, 'k0')
    if nome == 'k0_olho': v = lambda q: (*P.gira(q[0], q[1]), q[2]); return poe(v(entre((.055, -.335, .062), (.050, -.325, .066), u)), v((.0, -.030, .066)), 75, v((.0, -.040, .062)), 13, t, 13., .0006, 'k0')
    raise KeyError(nome)
