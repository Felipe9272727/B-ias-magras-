"""Planta rasteira de areia: caule rosado com nós, tufos de folha carnuda e raiz à mostra. Metros, só numpy.
Sempre a mesma planta no mesmo lugar: é um dos dois sinais (com a concha quebrada) para o público reconhecer o ponto."""
import numpy as np
from fios import fios, junta_malhas, treme

CAULE, FOLHA, RAIZ = 0, 1, 2


def curva(P, passo=.0018):
    """linha lisa pelos pontos (Catmull-Rom), com passo igual"""
    P = np.asarray(P, float); Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); u = np.linspace(0, 1, 60, endpoint=False)[:, None]; C = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; C.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    C = np.concatenate(C + [P[-1:]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); t = np.linspace(0, s[-1], max(int(s[-1] / passo), 4))
    return np.stack([np.interp(t, s, C[:, k]) for k in range(C.shape[1])], 1), t


def folha(comp, larg, grosso, dobra, canoa, murcha, g, n=11, m=10):
    """folha gorda em forma de colher, mais larga perto da ponta; `murcha` enruga e afina"""
    u = np.linspace(0, 1, n); w = np.maximum(np.minimum(u / .10, 1) * .28, u ** .9) * np.sqrt(np.clip(1 - u ** 5, 0, 1)); w = w / w.max() * larg / 2; e = (.45 + .55 * np.sin(np.pi * np.clip(u * .9 + .08, 0, 1))) * grosso / 2 * np.sqrt(np.clip(1 - u ** 7, 0, 1)) + 1e-5
    a = 2 * np.pi * np.arange(m) / m; c, s = np.cos(a), np.sin(a); ruga = 1 + murcha * .35 * np.sin(u[:, None] * g.uniform(9, 16) + a * 2 + g.uniform(0, 6))
    y = w[:, None] * c * ruga; z = e[:, None] * s * (1 - .55 * murcha) + canoa * w[:, None] * c * c
    ang = dobra * u; cx = np.concatenate([[0], np.cumsum(np.cos(ang[1:]) * comp / (n - 1))]); cz = np.concatenate([[0], np.cumsum(np.sin(ang[1:]) * comp / (n - 1))])
    V = np.stack([cx[:, None] - z * np.sin(ang)[:, None], y, cz[:, None] + z * np.cos(ang)[:, None]], -1).reshape(-1, 3)
    i = np.arange(n * m).reshape(n, m); j = np.roll(i, -1, 1); F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
    return V, F, np.repeat(u, m)


def _base(d, cima):
    """matriz cujas colunas são: direção da folha, lado, cima"""
    d = d / np.linalg.norm(d); y = np.cross(cima, d); y /= np.linalg.norm(y) + 1e-9; return np.stack([d, y, np.cross(d, y)], 1)


def tufo(pe, cima, g, tam=1., seco=.3, n=None):
    """roseta de 4 a 6 folhas em pares cruzados"""
    P = []; n = n or g.integers(4, 7); a0 = g.uniform(0, 6.28); ref = np.cross(cima, [.3, .9, .2]); ref /= np.linalg.norm(ref); outro = np.cross(cima, ref)
    for k in range(n):
        a = a0 + k * 2.4 + g.normal(0, .18); abre = np.radians(g.uniform(26, 62) - 4 * k); murcha = float(g.random() < seco); d = (ref * np.cos(a) + outro * np.sin(a)) * np.sin(abre) + cima * np.cos(abre)
        comp = g.uniform(.0056, .0088) * tam * (1 - .05 * k) * (1 - .2 * murcha); V, F, u = folha(comp, comp * g.uniform(.44, .56), comp * .25 * (1 - .5 * murcha), g.uniform(.1, .5) + murcha * g.uniform(-1.6, .9), g.uniform(.10, .30) + .5 * murcha, murcha, g)
        P.append((pe + V @ _base(d, cima).T + cima * .0004 * k, F, u, np.full(len(V), g.random()), np.full(len(V), FOLHA), np.full(len(V), murcha)))
    return P


def monta(pontos, altura, semente=4, tam=1., raizes=True):
    """pontos (x, y) por onde o ramo passa; altura(x, y) do chão. Devolve V, F, ao, tom, tipo, seco"""
    g = np.random.default_rng(semente); C, s = curva(pontos); L = s[-1]; chao_z = altura(C[:, 0], C[:, 1]); liso = np.convolve(np.pad(chao_z, 9, 'edge'), np.ones(19) / 19, 'valid')
    fora = C + np.stack([.0016 * np.sin(s * 2 * np.pi / .047 + 1) + .0008 * np.sin(s * 2 * np.pi / .019), .0016 * np.cos(s * 2 * np.pi / .052)], 1)       # o ramo serpenteia um pouco
    r = (.00125 - .00055 * (s / L)) * tam; z = np.maximum(liso, chao_z - .0006) + r * .75 + .0011 * tam * np.sin(s * 2 * np.pi / .061 + .7)          # ora apoiado, ora meio enterrado
    eixo = np.concatenate([fora, z[:, None]], 1); nos = []; p = .009
    while p < L - .003: nos.append(p); p += g.uniform(.013, .021) * tam
    grossura = r * (1 + .30 * sum(np.exp(-((s - q) / .0011) ** 2) for q in nos)) * (1 + .05 * np.sin(s * 900)); P = []
    V, F, _, ao = fios(eixo[None], grossura[None], None, 10); P.append((V, F, ao, 0 * ao + .5, 0 * ao + CAULE, 0 * ao))
    for k, q in enumerate(nos):
        i = np.searchsorted(s, q).clip(1, len(s) - 2); pe = eixo[i]; d = eixo[i + 1] - eixo[i - 1]; d /= np.linalg.norm(d); lado = np.array([-d[1], d[0], 0]) * (1 if k % 2 else -1); seco = .12 + .55 * (g.random() < .25)
        if g.random() < .84:
            comp = g.uniform(.0022, .0075) * tam; sobe = d * g.uniform(.1, .6) + lado * g.uniform(.3, .9) + np.array([0, 0, g.uniform(.5, 1.0)]); sobe /= np.linalg.norm(sobe); u = np.linspace(0, 1, 8)[:, None]; galho = pe + sobe * comp * u + np.array([0, 0, .3 * comp]) * u ** 2
            V, F, _, ao = fios(galho[None], np.linspace(.00075, .00055, 8)[None] * tam, None, 7); P.append((V, F, ao, 0 * ao + g.random(), 0 * ao + CAULE, 0 * ao))
            cima = sobe + np.array([0, 0, .9]); P += tufo(galho[-1], cima / np.linalg.norm(cima), g, tam, seco)
            if comp > .0045 * tam: P += tufo(galho[4], lado * .7 + np.array([0, 0, .75]), g, tam * .75, seco, 2)
        if raizes and (k % 3 == 1):                 # no nó, a raiz desce para a areia; onde o vento cavou ela aparece
            n = g.integers(3, 6); u = np.linspace(0, 1, 14)[None]; a = g.uniform(0, 6.28, (n, 1)); c = g.uniform(.004, .011, (n, 1)) * tam
            R = pe + np.stack([c * np.cos(a) * u ** .8, c * np.sin(a) * u ** .8, -.0005 - c * .55 * u ** 1.3], -1) + treme(u + 0 * c, semente + k, n, 1.1, .0005) * u[..., None]
            V, F, _, ao = fios(R, g.uniform(.00012, .00026, (n, 1)) * (1 - .6 * u), None, 5); P.append((V, F, ao, 0 * ao + g.random(), 0 * ao + RAIZ, 0 * ao))
    return junta_malhas(P)
