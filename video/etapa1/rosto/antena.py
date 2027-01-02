"""antena.py: antenas e antênulas. mm, eixo do arquivo. A antênula fica dobrada na fossa embaixo da testa, como no bicho vivo; a antena sai do canto de dentro da órbita."""
from forma2 import *
from boca import tinta, solta
import contornos as K
M_ = K.MEIO

def lado(p, l, rng, treme=.0): q = np.array(p, float); q = q + rng.normal(0, treme, 3); q[0] = M_ + (q[0] if l == 'E' else -q[0]); return q * U

def segue(pontos, raios, passo=.07):
    """linha lisa pelos pontos (mm), com raio por ponto"""
    P = np.array(pontos); q = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]); S, R_ = [], []
    for i in range(len(P) - 1):
        a, b, c, d = q[i:i + 4]; n = max(4, int(np.linalg.norm(c - b) / passo)); t = np.linspace(0, 1, n, endpoint=i == len(P) - 2)[:, None]; S.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)); R_.append(raios[i] + (raios[i + 1] - raios[i]) * t[:, 0])
    return np.concatenate(S), np.concatenate(R_)

def artigo(a, b, r0, r1, barriga=.10, n=15):
    """um artigo: reto, com a cintura da junta nas pontas e a barriga no meio"""
    t = np.linspace(0, 1, n); E = a + (b - a) * t[:, None]; r = r0 + (r1 - r0) * t; r = r * (1 + barriga * np.sin(np.pi * t)) * (1 - .42 * np.exp(-(t / .07) ** 2) - .50 * np.exp(-((1 - t) / .06) ** 2)); return E, r

def chicote(a, d, cai, comp, r0, aneis, rng):
    t = np.linspace(0, 1, aneis * 4 + 1); d = d / np.linalg.norm(d); cai = np.array(cai, float); cai /= np.linalg.norm(cai); E = a + d * (t * comp)[:, None] + (cai - d * (cai @ d)) * (t ** 2 * comp * .55)[:, None] + np.cumsum(rng.normal(0, .0005 * comp, (len(t), 3)), 0); r = (r0 * (1 - t) ** .8 + .014) * (1 - .15 * (np.arange(len(t)) % 4 == 0)); return E, r

def monta(tubos, cor0, cor1, lados=14):
    L = []
    for E, r in tubos: p = torneada(E, r, lados); p['cor'] = np.array(cor0) * (1 - p['s'][:, None]) + np.array(cor1) * p['s'][:, None]; L.append(p)
    return junta_pecas(*L)

def constroi_antena(l, rng):
    sx = 1 if l == 'E' else -1; a = lado((.436, -1.300, 1.098), l, rng, .002); d1 = np.array([.30 * sx, -.62, .42]); d1 /= np.linalg.norm(d1); p1 = a + d1 * 1.9; d2 = np.array([.48 * sx, -.50, .58]); d2 /= np.linalg.norm(d2); p2 = p1 + d2 * 1.25; d3 = np.array([.62 * sx, -.38, .62]); d3 /= np.linalg.norm(d3); p3 = p2 + d3 * 1.1; E, r = chicote(p3 - d3 * .1, d3 + rng.normal(0, .07, 3), (.75 * sx, -.15, -.45), 9.5 + rng.uniform(-1, 1), .115, 34, rng)
    tubo = monta([artigo(a, p1, .58, .50), artigo(p1 - d2 * .12, p2, .40, .34), artigo(p2 - d3 * .1, p3, .29, .24), (E, r)], (.150, .078, .036), (.205, .125, .066)); n = 70; i = rng.integers(2, len(E) - 2, n); tg = np.gradient(E, axis=0)[i]; tg /= np.linalg.norm(tg, axis=1, keepdims=True); d = rng.standard_normal((n, 3)); d = d / np.linalg.norm(d, axis=1, keepdims=True) + 1.2 * tg; f = solta(E[i], None, d, rng.uniform(.15, .34, n), .008, .1 * rng.standard_normal((n, 3)), tinta(n, 'castanho', rng), rng, 4, 3); return [dict(tubo, mat=0), dict(f, mat=1)], dict(pivo=a + d1 * .7, eixos=[[0, 0, 1.], [1., 0, 0]], limites=[[-28, 28], [-25, 25]])

def constroi_antenula(l, rng):
    sx = 1 if l == 'E' else -1; p0, p1, p2, p3 = (lado(p, l, rng, .003) for p in ((.300, -1.283, 1.172), (.158, -1.318, 1.150), (.232, -1.368, 1.146), (.292, -1.384, 1.176))); E0, r0 = segue([p0, (p0 + p1) / 2 + np.array([0, -.25, 0]), p1], [.62, .86, .55]); r0 = r0 * np.clip(np.sin(np.linspace(.12, np.pi - .12, len(r0))) * 1.5, 0, 1); d = (p3 - p2) / np.linalg.norm(p3 - p2)
    Ea, ra = chicote(p3, np.array([.15 * sx, -.72, .42]) + rng.normal(0, .08, 3), (-.5 * sx, -.2, .5), 2.3, .115, 10, rng); Eb, rb = chicote(p3, np.array([.42 * sx, -.66, .30]) + rng.normal(0, .08, 3), (.5 * sx, -.2, -.2), 1.8, .085, 8, rng); tubo = monta([(E0, r0), artigo(p1, p2, .36, .30), artigo(p2, p3, .27, .21), (Ea, ra), (Eb, rb)], (.110, .060, .034), (.190, .120, .070))
    n = 60; i = (rng.uniform(.25, .95, n) * (len(Ea) - 1)).astype(int); tg = np.gradient(Ea, axis=0)[i]; tg /= np.linalg.norm(tg, axis=1, keepdims=True); f = solta(Ea[i], None, 1.1 * tg + np.array([.25 * sx, -.6, -.35]) + .2 * rng.standard_normal((n, 3)), rng.uniform(.4, .8, n), .010, .15 * tg, tinta(n, 'castanho', rng), rng, 5, 3); return [dict(tubo, mat=0), dict(f, mat=1)], dict(pivo=p1, eixos=[[0, 1. * sx, 0], [1., 0, 0]], limites=[[-14, 14], [-12, 12]])
