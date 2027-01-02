"""antena.py: antenas e antênulas. mm, eixo do arquivo. Cada uma é um tubo que afina, com artigos marcados."""
from forma2 import *
from boca import tinta, solta
import contornos as K
# base, direção de saída, para onde a ponta cai (unidade do arquivo para a base)
ANTENA = {'E': dict(base=(.462, -1.325, 1.118), sai=(.42, -.62, .50), cai=(.55, -.55, -.10)), 'D': dict(base=(-.428, -1.325, 1.118), sai=(-.40, -.64, .48), cai=(-.58, -.50, -.06))}
ANTENULA = {'E': dict(base=(.205, -1.335, 1.150), sai=(.35, -.72, .60), cai=(.30, -.25, .42)), 'D': dict(base=(-.172, -1.335, 1.150), sai=(-.37, -.70, .58), cai=(-.28, -.28, .45))}

def unit(v): v = np.array(v, float); return v / np.linalg.norm(v)

def fio_articulado(base, sai, cai, artigos, flagelo, rng, aneis):
    """artigos = [(comprimento, raio na base, raio na ponta)], flagelo = (comprimento, raio, quantos anéis)"""
    p = np.array(base, float); d = unit(sai); E, R_, S = [], [], []
    for k, (c, r0, r1) in enumerate(artigos):
        d = unit(d + .22 * unit(cai) + rng.normal(0, .05, 3)); t = np.linspace(0, 1, 9); perfil = r0 + (r1 - r0) * t; perfil = perfil * (1 - .30 * np.exp(-(t / .07) ** 2)) * (1 + .10 * np.exp(-((t - .9) / .08) ** 2)); E.append(p + d * (t * c)[:, None]); R_.append(perfil); S.append(np.zeros(9)); p = p + d * c * .985
    c, r0, n = flagelo; m = n * 4 + 1; t = np.linspace(0, 1, m); u = unit(cai); q = p + d * (t * c)[:, None] + (u - d * (u @ d)) * (t ** 2 * c * .62)[:, None] + np.cumsum(rng.normal(0, .004 * c / 10, (m, 3)), 0); r = r0 * (1 - t) ** .75 + .018; r = r * (1 - .13 * (np.arange(m) % 4 == 0)); E.append(q); R_.append(r); S.append(t); return np.concatenate(E), np.concatenate(R_), np.concatenate(S), q, r

def constroi_antena(l, rng):
    a = ANTENA[l]; E, R_, S, q, r = fio_articulado(np.array(a['base']) * U, a['sai'], a['cai'], [(1.5, .62, .52), (1.45, .46, .40), (1.35, .36, .29)], (11.5, .155, 30), rng, 12); tubo = torneada(E, R_, 12); tubo['cor'] = np.array([.120, .055, .022]) * (1 - .35 * tubo['s'][:, None]) + .06 * tubo['s'][:, None] * np.array([1, .8, .5]); n = 60; i = rng.integers(2, len(q) - 2, n); d = rng.standard_normal((n, 3)); d = d / np.linalg.norm(d, axis=1, keepdims=True) + 1.2 * np.gradient(q, axis=0)[i] / np.linalg.norm(np.gradient(q, axis=0)[i], axis=1, keepdims=True); f = solta(q[i], None, d, rng.uniform(.18, .40, n), .009, .1 * rng.standard_normal((n, 3)), tinta(n, 'castanho', rng), rng, 4, 3); return [dict(tubo, mat=0), dict(f, mat=1)], dict(pivo=E[0], eixos=[[0, 0, 1.], [1., 0, 0]], limites=[[-28, 28], [-25, 25]])

def constroi_antenula(l, rng):
    a = ANTENULA[l]; sx = 1 if l == 'E' else -1; E, R_, S, q, r = fio_articulado(np.array(a['base']) * U, a['sai'], a['cai'], [(1.6, .50, .42), (1.9, .34, .27), (1.7, .26, .21)], (2.3, .15, 9), rng, 12); tubo = torneada(E, R_, 12); tubo['cor'] = np.array([.085, .040, .022]) * (1 + .6 * tubo['s'][:, None]); k = len(E) - len(q); E2, R2, S2, q2, r2 = fio_articulado(E[k - 1], np.array(a['sai']) * .6 + np.array([-.35 * sx, -.5, .1]), a['cai'], [(.3, .16, .14)], (2.0, .10, 8), rng, 10); t2 = torneada(E2, R2, 10); t2['cor'] = np.array([.11, .055, .028]) * np.ones((len(t2['V']), 1))
    n = 46; u = rng.uniform(.25, .95, n); i = (u * (len(q) - 1)).astype(int); tg = np.gradient(q, axis=0)[i]; tg /= np.linalg.norm(tg, axis=1, keepdims=True); d = .9 * tg + np.array([.25 * sx, -.8, -.25]) + .22 * rng.standard_normal((n, 3)); f = solta(q[i], None, d, rng.uniform(.5, .95, n), .011, .15 * tg, tinta(n, 'castanho', rng), rng, 5, 3); return [dict(tubo, mat=0), dict(t2, mat=0), dict(f, mat=1)], dict(pivo=E[0], eixos=[[0, 1. * sx, 0], [1., 0, 0]], limites=[[-25, 25], [-30, 25]])
