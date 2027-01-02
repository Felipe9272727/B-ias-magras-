"""Grãos de areia: que formas existem, onde cada um fica e de que cor é. Só numpy; nada aqui depende do Blender.

O chão é uma grade fixa no mundo com um grão por casa. Tudo no grão (lugar, tamanho, forma, giro, mineral, tom) sai do
sorteio da própria casa, então o grão (i, j) é o mesmo em qualquer quadro, janela ou máquina.
"""
import numpy as np
import chao
from chao import acaso, ruido, suave

# mineral: parte do total, tamanho relativo, formas (facetas, quina, achatado, rugoso, furos)
MINERAIS = {
    'basalto': (.47, 1.00, dict(facetas=16, quina=11, eixos=(1, .84, .68), rugoso=.045, furos=5)),
    'cinza': (.25, 1.05, dict(facetas=14, quina=12, eixos=(1, .80, .66), rugoso=.040, furos=2)),
    'claro': (.10, 1.12, dict(facetas=12, quina=10, eixos=(1, .74, .42), rugoso=.030, furos=0)),
    'ferrugem': (.08, .98, dict(facetas=15, quina=10, eixos=(1, .84, .72), rugoso=.060, furos=7)),
    'oliva': (.05, .92, dict(facetas=18, quina=9, eixos=(1, .86, .76), rugoso=.018, furos=0)),
    'vidro': (.05, .95, dict(facetas=10, quina=22, eixos=(1, .82, .66), rugoso=.008, furos=0)),
}
FORMAS = 6                                      # formas diferentes de cada mineral
NOMES = list(MINERAIS)


def icosfera(nivel):
    f = (1 + 5 ** .5) / 2
    V = np.array([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)], float)
    F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    V /= np.linalg.norm(V, axis=1, keepdims=True)
    for _ in range(nivel):
        arestas = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
        unicas, volta = np.unique(arestas, axis=0, return_inverse=True)
        meio = V[unicas].mean(1); meio /= np.linalg.norm(meio, axis=1, keepdims=True)
        a, b, c = np.asarray(volta).reshape(3, -1) + len(V)
        V = np.concatenate([V, meio])
        F = np.concatenate([np.stack([F[:, 0], a, c], 1), np.stack([F[:, 1], b, a], 1), np.stack([F[:, 2], c, b], 1), np.stack([a, b, c], 1)])
    return V, F


def pedrinha(semente, facetas=16, quina=12, eixos=(1, .82, .66), rugoso=.04, furos=0, nivel=2):
    """pedra de facetas gastas, com diâmetro médio 1: o plano mais próximo do centro manda e a quina é arredondada"""
    g = np.random.default_rng(semente)
    V, F = icosfera(nivel)
    N = g.normal(size=(facetas, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True)
    D = g.uniform(.66, 1.0, facetas)
    R = np.concatenate([D / np.maximum(V @ N.T, .02), np.full((len(V), 1), 1.05)], 1)
    P = V * ((R ** -quina).sum(1) ** (-1 / quina))[:, None]
    K = g.normal(size=(28, 3)); K *= g.uniform(2.5, 11, (28, 1)) / np.linalg.norm(K, axis=1, keepdims=True)
    P *= 1 + rugoso * (np.sin(P @ K.T + g.uniform(0, 6.283, 28)) * 3.5 / np.linalg.norm(K, axis=1)).sum(1, keepdims=True) / 5
    for _ in range(furos):                      # bolha de gás que abriu na superfície
        d = g.normal(size=3); d /= np.linalg.norm(d); larg = g.uniform(.10, .30)
        P *= 1 - g.uniform(.05, .16) * np.exp(-(np.arccos(np.clip(V @ d, -1, 1)) / larg) ** 2)[:, None]
    P *= np.array(eixos) * g.uniform(.88, 1.12, 3)
    return P / np.ptp(P, 0).mean(), F


def formas(nivel=2):
    """lista de (mineral, pontos, faces), na ordem em que o sorteio aponta"""
    return [(m, *pedrinha(1000 * k + s, nivel=nivel, **MINERAIS[m][2])) for k, m in enumerate(NOMES) for s in range(FORMAS)]


# ---------------------------------------------------------------- superfície onde os grãos pousam
def pele(x, y):
    """aspereza de 2 a 6 mm que a pata não sente, mas o sol baixo desenha"""
    return .00034 * ruido(x, y, .0060, 31) + .00018 * ruido(x, y, .0024, 32)


def claro(x, y):
    """-1 a 1: mancha mais escura (mineral pesado que o vento separa) ou mais clara (caco de concha)"""
    a = np.radians(28)
    u, v = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)
    return np.clip(.75 * ruido(u / 3.2, v, .060, 41) + .6 * ruido(x, y, .23, 42), -1, 1)


def superficie(x, y, t=0.0):
    return chao.altura(x, y, t) + pele(x, y)


# ---------------------------------------------------------------- sorteio dos grãos
CAMADAS = {     # passo da grade, tamanho do meio, espalhamento, menor e maior (metros), altura do centro em diâmetros
    'grosso': (.00066, .00058, .30, .00034, .00115, .10),
    'fino': (.00066, .00034, .26, .00020, .00055, -.05),
    'graudo': (.0046, .00150, .30, .00110, .00300, .18),
}


def _gauss(a, b):
    return np.sqrt(-2 * np.log(np.maximum(a, 1e-7))) * np.cos(2 * np.pi * b)


def casas(janela, passo):
    """índices da grade (fileiras alternadas, como favo) que caem na janela (x0, x1, y0, y1)"""
    x0, x1, y0, y1 = janela; py = passo * .866
    i, j = np.meshgrid(np.arange(int(np.floor(x0 / passo)), int(np.ceil(x1 / passo))), np.arange(int(np.floor(y0 / py)), int(np.ceil(y1 / py))))
    return i.ravel(), j.ravel()


def sorteia(camada, janela, filtro=None, t=0.0):
    """grãos de uma camada dentro da janela: dicionário de matrizes. `filtro(x, y, d)` devolve a chance de cada um ficar"""
    passo, meio, espalha, menor, maior, sobe = CAMADAS[camada]
    base = 100 * (1 + list(CAMADAS).index(camada))
    i, j = casas(janela, passo)
    s = lambda k: acaso(i, j, base + k)
    x = (i + .5 * (j & 1) + .86 * (s(1) - .5)) * passo
    y = (j + .86 * (s(2) - .5)) * passo * .866
    d = np.clip(meio * np.exp(espalha * _gauss(s(3), s(4))), menor, maior)
    chance = np.full(len(x), .42 if camada == 'graudo' else 1.0)
    if filtro is not None:
        chance = chance * filtro(x, y, d)
    fica = s(5) < chance
    i, j, x, y, d = i[fica], j[fica], x[fica], y[fica], d[fica]
    c = claro(x, y)
    parte = np.array([MINERAIS[m][0] for m in NOMES])
    peso = parte * np.array([-.35, -.05, .75, .1, -.2, .5])
    P = np.cumsum(parte + c[:, None] * peso, 1); P /= P[:, -1:]
    qual = (s(6)[:, None] > P).sum(1).clip(0, len(NOMES) - 1)
    d = d * np.array([MINERAIS[m][1] for m in NOMES])[qual]
    giro = np.stack([s(7), s(8), s(9)], 1) * 2 * np.pi
    deitado = qual == NOMES.index('claro')      # lasca de concha assenta deitada
    giro[deitado, :2] = (np.stack([s(7), s(8)], 1)[deitado] - .5) * .9
    estica = np.stack([.86 + .28 * s(10), .86 + .28 * s(11), .86 + .28 * s(12)], 1)
    z = superficie(x, y, t) + d * (sobe + .36 * (s(13) - .5))
    return dict(pos=np.stack([x, y, z], 1), rot=giro, esc=d[:, None] * estica, qual=qual * FORMAS + (s(14) * FORMAS).astype(int), tom=s(15))


def junta(partes):
    return {k: np.concatenate([p[k] for p in partes]) for k in partes[0]}
