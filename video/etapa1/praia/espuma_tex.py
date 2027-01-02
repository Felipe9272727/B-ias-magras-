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


def bolha(n=2048, lado=.40, sem=8, rmin=.00055, rmax=.0085):
    g = np.random.default_rng(sem); px = n / lado; livre = np.full((n, n), 1e3, np.float32); alt = np.zeros((n, n), np.float32); vid = np.zeros((n, n), np.float32); aro = np.zeros((n, n), np.float32)
    raios = np.geomspace(rmax, rmin, 26); dens = 7.5e-4 * raios ** -2 * np.clip((raios / .0012), .35, 1) ** .3; feitos = 0
    for r, dn in zip(raios, dens):
        a = r * px; quer = int(dn * lado * lado * 52 * (1 if r > .002 else 2.6)); c = g.random((quer * 3, 2)) * n
        ok = livre[c[:, 1].astype(int) % n, c[:, 0].astype(int) % n] > a * .93; postos = 0
        for cx, cy in c[ok]:
            if livre[int(cy) % n, int(cx) % n] <= a * .93: continue
            rr = a * (.86 + .28 * g.random()); w, d = _janela(n, cx, cy, rr + 12); livre[w] = np.minimum(livre[w], d - rr); m = d < rr; h = np.sqrt(np.maximum(rr * rr - d * d, 0)) / px; alt[w] = np.where(m, np.maximum(alt[w], h * .62), alt[w])
            v = np.clip((r - .0011) / .0016, 0, 1); vid[w] = np.where(m, np.maximum(vid[w], v * np.clip((rr - d) / (.16 * rr + .6), 0, 1)), vid[w]); aro[w] = np.maximum(aro[w], np.exp(-((d - rr * .97) / (.05 * rr + .7)) ** 2) * min(1, r / .002)); postos += 1
            if postos >= quer: break
        feitos += postos
    return alt, vid, aro, feitos
