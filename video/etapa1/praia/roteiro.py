"""O que acontece nos tres planos da praia na demo: ondas, caminho do bicho e cameras. So numpy e math.
Hora = segundos da demo para (a) e (b), que sao a mesma cena sem corte no tempo; (c) tem a hora dele.
  a  0 a 6    praia larga, o bicho sai da agua andando de lado; uma onda sobe ate ele e volta
  b  6 a 10   rente ao chao: a pata pisa na areia, a proxima onda cobre a primeira marca e para antes da segunda
  c  38 a 45  do chao liso do buraco ate a praia inteira, vazia"""
import math
import numpy as np
import costa as C, onda as O

SENSOR = 24.89
LUZ = dict(hdri='autumn_field_puresky', azimute=200, pontos=2.5, compensa=0.0)      # a mesma da cena A: um sol so na sequencia
PLANOS = [('a', 0, 6), ('b', 6, 10)]
AFUNDA = .0012                                 # areia molhada e batida: a ponta da pata quase nao entra
# (hora em que chega na linha d'agua, ate onde deve subir na frente do bicho (x em metros, no caminho dele), semente)
CAMINHO = ((-.215, .715), (.455, .640))        # de, ate (x, y) do centro do casco, em 10 s
ONDAS = ((-24.8, .10, 11), (-18.6, .21, 12), (-12.2, .02, 13), (-6.0, .17, 15), (.30, .285, 14), (6.15, .350, 16), (12.4, .05, 17), (18.5, .2, 18))


def no_caminho(x): (x0, y0), (x1, y1) = CAMINHO; return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
def ondas():
    """acerta a forca de cada onda para ela parar exatamente em x no caminho do bicho"""
    R = []
    for T, x, k in ONDAS:
        s, l = (float(v) for v in C.COSTA.beira(x, no_caminho(x))); r = s
        for _ in range(12): O.ONDAS[:] = [(T, r, k)]; r += s - float(O.alcance(0, np.array(l)))
        R.append((T, r, k))
    O.usa(R); return R


def vai(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def _olha(x, y, h, gira, desce, mm, abertura, foco, t=0.):
    """camera a h metros do chao, virada `gira` graus para a direita de +Y, `desce` graus para baixo; foco = metros no eixo"""
    z = float(C.altura(np.array(x), np.array(y))) + h; g, p = math.radians(gira), math.radians(desce); d = (math.sin(g) * math.cos(p), math.cos(g) * math.cos(p), -math.sin(p)); return dict(pos=(x, y, z), alvo=tuple(a + b for a, b in zip((x, y, z), d)), mm=mm, abertura=abertura, foco=tuple(a + foco * b for a, b in zip((x, y, z), d)), sensor=SENSOR)
def camera(nome, t):
    if nome == 'a': u = t / 6.; return _olha(-.045 + .060 * u, .030 + .045 * u, .132 - .010 * u, -3.0 + 2.2 * u, 8.6 - .2 * u, 18, 11, .66 - .035 * u)
    if nome == 'b': u = (t - 6) / 4.; return _olha(.545 + .010 * u, .395 + .012 * u, .046 + .004 * u, -38. + 2. * u, 7.5, 35, 11, .33)
    raise KeyError(nome)


def livre(x, y, r):
    """nada do que o mar largou pode estar no caminho do bicho nem na frente da lente"""
    a, b = np.array(CAMINHO[0]), np.array(CAMINHO[1]); p = np.array((x, y)); u = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1.1); d = np.hypot(*(p - a - u * (b - a))); return d > .125 + r and math.hypot(x + .015, y - .05) > .30 + r and math.hypot(x - .55, y - .40) > .24 + r
# o que praia.foca precisa em cada plano: onde a malha e mais fina, tamanho da malha e dos graos, alcance das bolhas (rotulo maximo, l de, l ate)
FOCO = dict(a=dict(s=4.05, l=.50, fino=.0022, cresce=.0075, janela=(2.0, 3.4, -.5, 3.4), com_graos=(1, 2), bolhas=(1.9, .10, 3.0)),
            b=dict(s=4.24, l=.64, fino=.0007, cresce=.012, janela=(3.2, 1.7, .2, 1.7), com_graos=(2, 3), bolhas=(1.2, .30, 2.4), menor_bolha=.0005))


def andar():
    (x0, y0), (x1, y1) = CAMINHO; c = math.hypot(x1 - x0, y1 - y0); return dict(nome='praia', chao='praia', dur=10.2, qps=120, semente=21, andar=[dict(de=(x0, y0), ate=(x1 + .03 * (x1 - x0), y1 + .03 * (y1 - y0)), t=-.3, vel=c / 10.)], gestos=[])
