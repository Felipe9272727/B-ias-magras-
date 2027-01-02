"""Duas texturas de espuma feitas por conta, que se repetem sem emenda:
renda  - buracos redondos de varios tamanhos; guardada em posicao (0 a 1), entao 'cobertura D' = mostrar onde renda > 1 - D.
bolha  - bolhas de verdade: altura, e quanto cada uma e vidro (bolha grande, deixa ver a areia) ou branco (espuma miuda)."""
import numpy as np


def _janela(n, cx, cy, r):
    i = np.arange(int(np.floor(cx - r)), int(np.ceil(cx + r)) + 1); j = np.arange(int(np.floor(cy - r)), int(np.ceil(cy + r)) + 1); X, Y = np.meshgrid(i - cx, j - cy); return np.ix_(j % n, i % n), np.hypot(X, Y)


def suave(n, lado, menor, maior, sem, queda=1.5):
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(n, lado / n), np.fft.fftfreq(n, lado / n))); a = np.zeros_like(k); m = (k >= 1 / maior) & (k <= 1 / menor); a[m] = k[m] ** -queda
    z = np.fft.ifft2(np.fft.fft2(np.random.default_rng(sem).standard_normal((n, n))) * a).real; return (z / z.std()).astype(np.float32)


def renda(n=2048, lado=2.4, sem=5):
    g = np.random.default_rng(sem); F = np.full((n, n), 9., np.float32); px = n / lado
    for qt, r0, r1, alc in ((int(9 * lado ** 2), .05, .13, 3.0), (int(95 * lado ** 2), .014, .045, 3.2), (int(900 * lado ** 2), .0035, .013, 3.4)):
        r = r0 * (r1 / r0) ** (g.random(qt) ** 1.5)
        for cx, cy, a in zip(g.random(qt) * n, g.random(qt) * n, r * px):
            w, d = _janela(n, cx, cy, min(a * alc, n / 2 - 2)); v = (d / a) * (a / px / r1) ** -.16; F[w] = np.minimum(F[w], v)
    wx = suave(n, lado, .03, .30, sem + 1) * .010 * px; wy = suave(n, lado, .03, .30, sem + 2) * .010 * px; J, I = np.mgrid[0:n, 0:n]; F = F[(J + wy).astype(int) % n, (I + wx).astype(int) % n]
    F = np.minimum(F, 4) + .34 * suave(n, lado, .06, .5, sem + 3) + .10 * suave(n, lado, .012, .06, sem + 4)
    o = np.argsort(F, axis=None, kind='stable'); P = np.empty(n * n, np.float32); P[o] = (np.arange(n * n) + .5) / (n * n); return P.reshape(n, n)


# faixas de raio (m) e quantas bolhas por metro quadrado: poucas grandes de vidro, muitas miudas no meio
FAIXAS = ((.0140, .0090, 34), (.0090, .0060, 210), (.0060, .0040, 900), (.0040, .0025, 3600), (.0025, .0016, 12500), (.0016, .0010, 40000), (.0010, .00068, 95000), (.00068, .00048, 130000))
def empacota(lado=.9, sem=21, passo=.00025, faixas=FAIXAS, folga=.93):
    """bolhas encostadas sem se atravessar num ladrilho que se repete; devolve (x, y, raio) em metros"""
    g = np.random.default_rng(sem); n = int(round(lado / passo)); livre = np.full((n, n), 1., np.float32); X = []; rn = .0005
    for r1, r0, dens in faixas:
        quer = int(dens * lado * lado); c = np.flatnonzero(livre > r0 * folga); c = g.permutation(c)[: quer * 5]; feitos = 0
        for k in c:
            if feitos >= quer: break
            j, i = divmod(int(k), n); v = livre[j, i]
            if v <= r0 * folga: continue
            r = min(r1, v / folga) if v < r1 else r0 + (r1 - r0) * g.random(); m = int((r + max(r0 * 1.2, .0012)) / passo) + 1; I = np.arange(i - m, i + m + 1); J = np.arange(j - m, j + m + 1); w = np.ix_(J % n, I % n); d = np.hypot((I - i)[None] * passo, (J - j)[:, None] * passo) - r; livre[w] = np.minimum(livre[w], d); X.append((i * passo, j * passo, r)); feitos += 1
    return np.array(X, np.float32)
