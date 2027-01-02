"""Alga e capim-do-mar que a mare larga na areia, feitos por conta (numpy). Cada monte devolve pontos, faces e um tom por ponto.
fita   - folha comprida e chata de capim-do-mar (o mais comum no sul de Tenerife), 2 a 4 mm de largura, torta e enrolada
ramo   - alga parda ramificada, com galhinho de um lado e do outro"""
import numpy as np


def _fita(P, larg, torce, dobra):
    """tira de tres pontos de largura ao longo da linha P (n, 3); `torce` = angulo da tira em cada ponto"""
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; lado = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1); lado /= np.linalg.norm(lado, axis=1, keepdims=True) + 1e-9; cima = np.cross(d, lado); c, s = np.cos(torce)[:, None], np.sin(torce)[:, None]; a, b = lado * c + cima * s, cima * c - lado * s; w = larg[:, None] / 2
    V = np.stack([P - a * w, P + b * w * dobra, P + a * w], 1); n = len(P); i = np.arange(n - 1)[:, None] * 3; F = np.concatenate([np.stack([i[:, 0], i[:, 0] + 1, i[:, 0] + 4, i[:, 0] + 3], 1), np.stack([i[:, 0] + 1, i[:, 0] + 2, i[:, 0] + 5, i[:, 0] + 4], 1)]); return V.reshape(-1, 3), F


def _linha(g, x, y, rumo, comp, passo, curva, altura, solta):
    """caminho torto deitado no monte: comeca em (x, y), segue o rumo com curva que muda devagar; altura(x, y) da o teto do monte ali"""
    n = max(6, int(comp / passo)); k = g.normal(0, curva, n); k = np.convolve(np.r_[k, k, k], np.hanning(9) / np.hanning(9).sum(), 'same')[n:2 * n] * 2.2; a = rumo + np.cumsum(k) * passo + g.normal(0, .25) * np.linspace(0, 1, n) ** 2; X = x + np.cumsum(np.cos(a)) * passo; Y = y + np.cumsum(np.sin(a)) * passo; X -= X.mean() - x; Y -= Y.mean() - y
    u = g.random(); q = np.convolve(g.normal(0, 1, n + 16), np.hanning(17) / np.hanning(17).sum(), 'valid')[:n]; z = altura(X, Y) * np.clip(u + .55 * q, 0, 1.15) + .0006 + solta * np.abs(np.linspace(-1, 1, n)) ** 3 * max(0, g.normal(.2, .8)); return np.stack([X, Y, z], 1)


def monte(semente, comp=.36, larg=.13, alto=.030, fitas=190, ramos=14, pedacos=60, curva=14.):
    """um monte comprido no eixo x, com a base em z = 0"""
    g = np.random.default_rng(semente); f = g.random(6) * 6.28
    def altura(x, y):
        r = np.hypot(x / (comp / 2), y / (larg / 2) * (1 + .25 * np.sin(x * 21 + f[0]))) * (1 + .18 * np.sin(x * 47 + f[1]) * np.sin(y * 61 + f[2])); return alto * np.clip(1.15 - r, 0, 1) ** .7 * (.72 + .28 * np.sin(x * 33 + f[3]) * np.sin(y * 52 + f[4]))
    V, F, T = [], [], []; base = 0
    def junta(v, q, t):
        nonlocal base; V.append(v); F.append(q + base); T.append(np.full(len(v), t)); base += len(v)
    for i in range(fitas):
        r = g.random() ** .6; a = g.random() * 6.28; L = np.clip(g.lognormal(np.log(.085), .5), .02, .26); P = _linha(g, r * np.cos(a) * comp * .46, r * np.sin(a) * larg * .42, g.normal(0, .55) + np.pi * (g.random() < .5), L, .005, curva, altura, .006); n = len(P); u = np.linspace(0, 1, n); w = g.uniform(.0018, .0042) * (1 - .55 * np.abs(2 * u - 1) ** 5); tw = np.cumsum(g.normal(0, .16, n)) * 1.0 + g.normal(0, .5); junta(*_fita(P, w, tw, g.uniform(-.5, .5)), np.clip(g.beta(1.6, 2.6), 0, 1))
    for i in range(ramos):
        r = g.random() ** .7; a = g.random() * 6.28; L = g.uniform(.04, .11); t = np.clip(.45 + .35 * g.random(), 0, 1); P = _linha(g, r * np.cos(a) * comp * .48, r * np.sin(a) * larg * .5, g.random() * 6.28, L, .004, 9., altura, .010); n = len(P); junta(*_fita(P, np.linspace(.0026, .0012, n), np.cumsum(g.normal(0, .2, n)), .8), t)
        for k in range(2, n - 1):
            for lado in (-1, 1):
                if g.random() < .25: continue
                d = P[k] - P[k - 1]; rumo = np.arctan2(d[1], d[0]) + lado * g.uniform(.5, 1.1); c = g.uniform(.008, .026) * (1 - .55 * k / n); m = 7; s = np.linspace(0, 1, m)[:, None]; b = np.array([np.cos(rumo), np.sin(rumo), g.uniform(-.1, .5)]); q = np.array([-np.sin(rumo), np.cos(rumo), 0]) * lado * g.uniform(-.2, .5); p = P[k] + c * (b * s + q * s * s); p[:, 2] = np.maximum(p[:, 2] - .25 * c * s[:, 0] ** 2, .0006); junta(*_fita(p, np.linspace(.0019, .0007, m), g.normal(0, .8) + np.linspace(0, 1, m), .7), np.clip(t + g.normal(0, .08), 0, 1))
                if c > .013:
                    for e in (2, 4): o = rumo + (-1) ** (e // 2) * lado * .8; pp = p[e] + np.linspace(0, 1, 4)[:, None] * c * .38 * np.array([np.cos(o), np.sin(o), .15]); junta(*_fita(pp, np.linspace(.0015, .0006, 4), np.full(4, g.normal(0, .6)), .7), t)
    for i in range(pedacos):                                            # farelo em volta
        x, y = g.normal(0, comp * .36), g.normal(0, larg * .55); L = g.uniform(.006, .030); P = _linha(g, x, y, g.random() * 6.28, L, .003, 25., altura, .002); n = len(P); junta(*_fita(P, np.full(n, g.uniform(.0009, .0030)), np.full(n, g.normal(0, .4)), .4), g.random())
    return np.vstack(V).astype(np.float32), np.vstack(F).astype(np.int32), np.concatenate(T).astype(np.float32)


TIPOS = ((1, .42, .15, .034, 260, 16, 70), (2, .30, .11, .024, 150, 22, 60), (3, .36, .20, .009, 60, 10, 60), (4, .22, .09, .014, 50, 8, 30), (5, .26, .16, .004, 16, 5, 26), (6, .16, .07, .010, 20, 9, 14), (7, .50, .12, .022, 220, 12, 90))      # semente, comprimento, largura, altura, fitas, ramos, farelo


if __name__ == '__main__':                                              # esboco visto de cima, so para conferir a forma
    import sys; from PIL import Image, ImageDraw
    S = Image.new('RGB', (1500, 900), (92, 84, 76)); d = ImageDraw.Draw(S); cor = lambda t: tuple(int(255 * (np.interp(t, (0, .35, .7, 1), c) ** (1 / 2.2))) for c in ((.03, .08, .22, .36), (.02, .045, .11, .27), (.012, .02, .04, .14)))
    for k, T in enumerate(TIPOS):
        V, F, t = monte(*T); print(T, len(V), len(F), V.min(0).round(3), V.max(0).round(3)); cx, cy = 250 + k % 3 * 500, 150 + k // 3 * 300; z = V[F][:, :, 2].mean(1)
        for q in np.argsort(z): p = V[F[q]]; n = np.cross(p[1] - p[0], p[3] - p[0]); luz = .55 + .45 * abs(n[2] * .5 - n[0] * .8) / (np.linalg.norm(n) + 1e-12); c = cor(t[F[q][0]]); d.polygon([(cx + a * 950, cy - b * 950) for a, b, _ in p], fill=tuple(int(v * luz) for v in c))
    S.save(sys.argv[1], quality=88)
