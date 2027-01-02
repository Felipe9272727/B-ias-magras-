"""Grãos de areia: que formas existem, onde cada um fica e de que cor é. Só numpy; nada aqui depende do Blender.

O chão é uma grade fixa no mundo com um grão por casa. Tudo no grão (lugar, tamanho, forma, giro, mineral, tom) sai do
sorteio da própria casa, então o grão (i, j) é o mesmo em qualquer quadro, janela ou máquina.
"""
import numpy as np
import chao
from chao import acaso, ruido, suave

# mineral: parte do total, tamanho relativo, forma (cortes, quina, achatado, caroço, rugoso, covas)
MINERAIS = {
    'basalto': (.50, 1.00, dict(cortes=13, quina=15, eixos=(1, .84, .68), caroco=.16, rugoso=.036, covas=10)),
    'cinza': (.25, 1.04, dict(cortes=12, quina=16, eixos=(1, .80, .66), caroco=.15, rugoso=.040, covas=5)),
    'claro': (.095, 1.06, dict(cortes=9, quina=20, eixos=(1, .76, .36), caroco=.14, rugoso=.035, covas=2)),
    'ferrugem': (.050, .96, dict(cortes=13, quina=13, eixos=(1, .84, .72), caroco=.17, rugoso=.058, covas=12)),
    'oliva': (.045, .88, dict(cortes=12, quina=18, eixos=(1, .84, .74), caroco=.08, rugoso=.018, covas=1)),
    'vidro': (.060, .92, dict(cortes=8, quina=40, eixos=(1, .78, .60), caroco=.13, rugoso=.022, covas=2)),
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


def pedrinha(semente, cortes=13, quina=15, eixos=(1, .82, .66), caroco=.15, rugoso=.05, covas=6, nivel=2):
    """lasca de rocha com diâmetro médio 1: caroço torto, cortada por planos tortos, com quina gasta e covas de bolha"""
    g = np.random.default_rng(semente)
    V, F = icosfera(nivel)

    def onda(n, de, ate, P):
        K = g.normal(size=(n, 3)); K *= g.uniform(de, ate, (n, 1)) / np.linalg.norm(K, axis=1, keepdims=True)
        return (np.sin(P @ K.T + g.uniform(0, 6.283, n)) / np.sqrt(n / 2)).sum(1)
    N = g.normal(size=(cortes, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True)
    D = g.uniform(.50, 1.0, cortes) * (1 + .10 * onda(6, 1.5, 4, V)[:, None])           # plano ondulado: lasca não é dado
    R = np.concatenate([D / np.maximum(V @ N.T, .02), np.full((len(V), 1), 1.02)], 1)
    P = V * ((R ** -quina).sum(1) ** (-1 / quina))[:, None]
    P *= 1 + caroco * onda(7, 1.6, 3.4, V)[:, None]
    P *= 1 + rugoso * (onda(16, 5, 11, V) + .6 * onda(22, 12, 24, V))[:, None]
    for _ in range(covas):                      # bolha de gás que abriu na superfície
        d = g.normal(size=3); d /= np.linalg.norm(d); larg = g.uniform(.10, .26)
        P *= 1 - g.uniform(.05, .17) * np.exp(-(np.arccos(np.clip(V @ d, -1, 1)) / larg) ** 4)[:, None]
    P *= np.array(eixos) * g.uniform(.84, 1.16, 3)
    return P / np.ptp(P, 0).mean(), F


JEITOS = (dict(cortes=10, quina=30, eixos=(1, .84, .70), caroco=.13), dict(cortes=8, quina=34, eixos=(1, .74, .36), caroco=.11), dict(cortes=13, quina=17, eixos=(1, .84, .68), caroco=.17, covas=18, rugoso=.052))      # bloco de quina viva, lasca chata, poroso


def formas(nivel=2):
    """lista de (mineral, pontos, faces), na ordem em que o sorteio aponta; rocha escura alterna bloco, lasca e poroso"""
    return [(m, *pedrinha(1000 * k + s, nivel=nivel, **dict(MINERAIS[m][2], **(JEITOS[s % 3] if m in ('basalto', 'cinza', 'ferrugem') else {})))) for k, m in enumerate(NOMES) for s in range(FORMAS)]


def mineral(u, c=0.):
    """número do mineral a partir do sorteio u; c = mancha clara (1) ou escura (-1)"""
    parte = np.array([MINERAIS[m][0] for m in NOMES]); peso = parte * np.array([-.35, -.05, .75, .1, -.2, .5])
    P = np.cumsum(parte + np.broadcast_to(c, np.shape(u))[..., None] * peso, -1); P /= P[..., -1:]
    return (u[..., None] > P).sum(-1).clip(0, len(NOMES) - 1)


# ---------------------------------------------------------------- superfície onde os grãos pousam
def pele(x, y, fina=1.):
    """aspereza de 2 a 6 mm que a pata não sente, mas o sol baixo desenha"""
    return .00034 * ruido(x, y, .0060, 31) + .00018 * fina * ruido(x, y, .0024, 32)


def claro(x, y):
    """-1 a 1: mancha mais escura (mineral pesado que o vento separa) ou mais clara (caco de concha)"""
    a = np.radians(28)
    u, v = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a); perto = .75 * ruido(u / 3.2, v, .060, 41) + .6 * ruido(x, y, .23, 42); longe = suave(np.hypot(x - .05, y - .05), .45, 1.3)
    onda, mancha = chao._onda(x, y); return np.clip(perto + longe * (.42 * onda * mancha + 1.05 * ruido(u / 2.6, v, .42, 43) + .55 * ruido(u / 2., v, 1.5, 44)), -1, 1)


def superficie(x, y, t=0.0):
    return chao.altura(x, y, t) + pele(x, y)


def mancha(x, y):
    """-1 a 1: onde o vento deixou o grão graúdo (1) ou só o miúdo (-1)"""
    return np.clip(.9 * ruido(x, y, .047, 91) + .5 * ruido(x, y, .015, 92), -1, 1)


def batida(x, y):
    """0 a 1: placa em que a areia endureceu e o miúdo tampou os vãos"""
    return suave(ruido(x, y, .060, 93), .12, .55)


# ---------------------------------------------------------------- sorteio dos grãos
CAMADAS = {     # passo da grade, tamanho do meio, espalhamento, menor e maior (metros), altura do centro em diâmetros
    'grosso': (.00052, .00042, .42, .00020, .00115, .10),
    'fino': (.00050, .00024, .30, .00013, .00042, -.05),
    'graudo': (.0050, .00118, .28, .00085, .00190, .16),
}


def _gauss(a, b):
    return np.sqrt(-2 * np.log(np.maximum(a, 1e-7))) * np.cos(2 * np.pi * b)


def casas(janela, passo):
    """índices da grade (fileiras alternadas, como favo) que caem na janela (x0, x1, y0, y1)"""
    x0, x1, y0, y1 = janela; py = passo * .866
    i, j = np.meshgrid(np.arange(int(np.floor(x0 / passo)), int(np.ceil(x1 / passo))), np.arange(int(np.floor(y0 / py)), int(np.ceil(y1 / py))))
    return i.ravel(), j.ravel()


def sorteia(camada, janela, filtro=None, t=0.0):
    """grãos de uma camada dentro da janela: dicionário de matrizes. `filtro(x, y, z, d)` devolve a chance de cada um ficar"""
    passo, meio, espalha, menor, maior, sobe = CAMADAS[camada]
    base = 100 * (1 + list(CAMADAS).index(camada))
    i, j = casas(janela, passo)
    s = lambda k: acaso(i, j, base + k)
    x = (i + .5 * (j & 1) + .86 * (s(1) - .5)) * passo
    y = (j + .86 * (s(2) - .5)) * passo * .866
    lag, dura = mancha(x, y), batida(x, y); d = np.clip(meio * np.exp(espalha * _gauss(s(3), s(4)) + (.24 * lag if camada == 'grosso' else 0)), menor, maior)
    chance = .55 * suave(lag, -.15, .8) * (1 - .7 * dura) if camada == 'graudo' else 1 - .30 * dura if camada == 'grosso' else np.ones_like(x)
    fica = s(5) < chance
    i, j, x, y, d, chance, dura = (v[fica] for v in (i, j, x, y, d, chance, dura))
    z = superficie(x, y, t)
    if filtro is not None:
        fica = s(5) < chance * filtro(x, y, z, d)
        i, j, x, y, z, d, dura = (v[fica] for v in (i, j, x, y, z, d, dura))
    qual = mineral(s(6), claro(x, y))
    d = d * np.array([MINERAIS[m][1] for m in NOMES])[qual]
    giro = np.stack([s(7), s(8), s(9)], 1) * 2 * np.pi
    forma = (s(14) * FORMAS).astype(int); deitado = (qual == NOMES.index('claro')) | ((forma % 3 == 1) & np.isin(qual, [NOMES.index(m) for m in ('basalto', 'cinza', 'ferrugem')]))      # lasca assenta deitada
    giro[deitado, :2] = (np.stack([s(7), s(8)], 1)[deitado] - .5) * .9
    estica = np.stack([.86 + .28 * s(10), .86 + .28 * s(11), .86 + .28 * s(12)], 1)
    alto = d * (sobe + .36 * (s(13) - .5) - .20 * dura * (camada == 'grosso'))
    return dict(pos=np.stack([x, y, z + alto], 1), rot=giro, esc=d[:, None] * estica, qual=qual * FORMAS + forma + (camada == 'graudo') * len(NOMES) * FORMAS, tom=s(15), umido=chao.umido(x, y, t), alto=alto)


def junta(partes):
    return {k: np.concatenate([p[k] for p in partes]) for k in partes[0]}
