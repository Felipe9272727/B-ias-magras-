"""Pecas do recife, so numpy: coral de galho, mesa, cerebro, dedos, leque e alga. Cada uma devolve (vertices, faces de 4, ponta 0-1). Metros, base na origem, crescendo em +Z."""
import math
import numpy as np
from mundo import ruido, fbm, sobe


def tubo(C, r, n=7):
    """tubo por uma linha de pontos C com raios r; a ponta fecha redonda"""
    C = np.asarray(C, float); r = np.asarray(r, float); t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; C = np.vstack([C, C[-1] + t[-1] * r[-1] * .55, C[-1] + t[-1] * r[-1] * .9]); r = np.r_[r, r[-1] * .78, r[-1] * .12]; t = np.vstack([t, t[-1:], t[-1:]])
    u = np.cross(t, (0., 0., 1.) if abs(t[0, 2]) < .9 else (1., 0., 0.)); u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-9; v = np.cross(t, u); a = np.arange(n) / n * 2 * math.pi; V = C[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None]); k = np.arange(len(C) - 1)[:, None] * n + np.arange(n)[None]; d = np.arange(len(C) - 1)[:, None] * n + (np.arange(n)[None] + 1) % n
    return V.reshape(-1, 3), np.stack([k, d, d + n, k + n], -1).reshape(-1, 4)
def junta(L):
    V, F, P, k = [], [], [], 0
    for v, f, p in L: V.append(v); F.append(f + k); P.append(np.broadcast_to(p, len(v)) if np.ndim(p) < 1 else p); k += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(P).astype(np.float32)
def galho(k, tam=.34, grosso=.011, niveis=4, abre=.55):
    g = np.random.default_rng(k); L = []
    def cresce(p, d, n, c, r):
        q = 6; C = [p]; e = d
        for _ in range(q - 1): e = e + g.normal(0, .10, 3) + np.array([0, 0, .055]); e = e / np.linalg.norm(e); C.append(C[-1] + e * c / (q - 1))
        fim = n == 0; raio = np.linspace(r, r * (.62 if fim else .82), q); v, f = tubo(C, raio, 7); a0 = 1 - (n + 1) / (niveis + 1); L.append((v, f, np.repeat(np.r_[np.linspace(a0, a0 + 1 / (niveis + 1), q), [a0 + 1 / (niveis + 1)] * 2], 7) ** 2.2))
        if fim: return
        for i in range(g.integers(2, 4)): m = g.integers(2, q); w = np.cross(e, g.normal(size=3)); w /= np.linalg.norm(w); h = e * math.cos(abre) + w * math.sin(abre); h[2] = abs(h[2]) * .8 + .15; cresce(C[m], h / np.linalg.norm(h), n - 1, c * g.uniform(.62, .92), r * .80)
    for i in range(g.integers(6, 10)): a = 6.283 * (i + g.random() * .7) / 8; t = g.uniform(.25, 1.05); cresce(np.array([math.cos(a), math.sin(a), 0]) * .02, np.array([math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t)]), niveis - 1, tam * .42, grosso)
    return junta(L)
def mesa(k, raio=.42):
    g = np.random.default_rng(k); L = []; f0 = g.random() * 9; borda = lambda a: raio * (1 + .22 * np.sin(2 * a + f0) + .10 * np.sin(5 * a + 2 * f0) + .05 * np.sin(11 * a)); alto = lambda x, y: .17 + .10 * (np.hypot(x, y) / raio) ** 1.5 + .02 * ruido(x * 6 + k, y * 6, k)
    L.append((*tubo([(0, 0, -.06), (0, 0, .05), (0, 0, .13), (0, 0, .172)], [.07, .05, .07, .16], 14), .05)); nr, na = 14, 96; a = np.arange(na) / na * 2 * math.pi; q = np.linspace(.02, 1, nr)[:, None]; x, y = q * borda(a)[None] * np.cos(a), q * borda(a)[None] * np.sin(a)
    for lado in (0., -.018): i = np.arange(nr - 1)[:, None] * na + np.arange(na)[None]; j = np.arange(nr - 1)[:, None] * na + (np.arange(na)[None] + 1) % na; L.append((np.stack([x, y, alto(x, y) + lado * (1 - q ** 6)], -1).reshape(-1, 3), np.stack([i, j, j + na, i + na], -1).reshape(-1, 4), .25))
    for _ in range(1500):
        b, c = g.random() * 6.283, math.sqrt(g.random()); r = c * float(borda(np.array(b))); p = np.array([r * math.cos(b), r * math.sin(b), 0]); p[2] = float(alto(np.array(p[0]), np.array(p[1]))) - .004; d = np.array([math.cos(b) * c * .9, math.sin(b) * c * .9, 1.]) + g.normal(0, .22, 3); d /= np.linalg.norm(d); h = g.uniform(.022, .048); v, f = tubo([p, p + d * h * .5, p + d * h], [.0065, .0055, .0038], 5); L.append((v, f, np.repeat([.3, .6, .9, 1., 1.], 5)))
    return junta(L)
def bola(k, raio=.30, n=150, sulco=.010, freq=15., achata=.72):
    """coral cerebro: cupula com sulcos que serpenteiam"""
    u = np.linspace(0, 1, n)[:, None]; a = np.linspace(0, 2 * math.pi, 2 * n)[None]; t = u * math.pi * .60; x, y, z = np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t) + 0 * a; s = lambda q: ruido(x * q + k, y * q + z * q * .7, k) + ruido(z * q + 3.1, x * q - y * q * .6 + k, k + 5); R = raio * (1 + .16 * s(1.3) + .05 * s(3.)); w = s(freq * .22) * 1.1; c = np.abs(np.sin(freq * 1.25 * (x * .8 + y * .5 + z * .6) + 5.5 * w + 2. * s(freq * .5))); R = R + sulco * (c ** .7 - .5); V = np.stack([R * x, R * y, R * (z * achata + .05)], -1).reshape(-1, 3); i = np.arange(n - 1)[:, None] * 2 * n + np.arange(2 * n - 1)[None]; return V, np.stack([i, i + 2 * n, i + 2 * n + 1, i + 1], -1).reshape(-1, 4), (c ** .8).ravel().astype(np.float32)
def dedos(k, tam=.30):
    g = np.random.default_rng(k); L = []
    for _ in range(g.integers(22, 34)): a, b = g.random() * 6.283, math.sqrt(g.random()); p = np.array([math.cos(a), math.sin(a), 0]) * b * tam * .55; h = tam * (1.05 - .75 * b * b) * g.uniform(.7, 1.1); d = np.array([math.cos(a) * b * .5, math.sin(a) * b * .5, 1.]); q = np.linspace(0, 1, 9)[:, None]; r = g.uniform(.020, .032); v, f = tubo(p + d * h * q, r * (1 + .22 * np.sin(q[:, 0] * 7 + a) + .25 * q[:, 0]), 12); v = v + .006 * ruido(v[:, :1] * 40, v[:, 2:] * 40 + k, k); L.append((v, f, np.repeat(np.r_[q[:, 0], 1, 1], 12) ** 2))
    return junta(L)
def leque(k, tam=.5):
    """leque chato de galhos finos; balanca com a agua"""
    g = np.random.default_rng(k); L = []
    def cresce(p, a, c, r, n):
        q = 5; C = [p]
        for _ in range(q - 1): a += g.normal(0, .10) - .05 * a; C.append(C[-1] + np.array([math.sin(a), g.normal(0, .05), math.cos(a)]) * c / (q - 1))
        v, f = tubo(C, np.linspace(r, r * .75, q), 5); L.append((v, f, np.repeat(np.r_[np.linspace(1 - (n + 1) / 7, 1 - n / 7, q), [1 - n / 7] * 2], 5)))
        if n: [cresce(C[g.integers(2, q)], a + s * g.uniform(.25, .60), c * g.uniform(.72, .95), max(r * .72, .0011), n - 1) for s in ((-1, 1) if g.random() < .8 else (-1, 1, .2))]
    cresce(np.zeros(3), 0., tam * .26, .0075, 6); return junta(L)
def alga(k, n=16, alto=.20, larg=.010):
    """tufo de fitas; balanca com a agua"""
    g = np.random.default_rng(k); L = []; u = np.linspace(0, 1, 9)
    for _ in range(n): a, b = g.random() * 6.283, g.uniform(.15, .75); h = alto * g.uniform(.55, 1.15); d = np.array([math.cos(a), math.sin(a), 0]); C = d * (.03 * g.random() + h * b * u[:, None] ** 1.7) + np.array([0, 0, 1.]) * h * (u[:, None] - .25 * b * u[:, None] ** 2); lado = np.cross(d, (0, 0, 1.)); w = larg * np.sin(np.pi * np.clip(u * .93 + .05, 0, 1)) ** .6 * (1 + .25 * np.sin(u * 19 + a * 7)); V = np.stack([C - lado * w[:, None], C + d * .18 * w[:, None], C + lado * w[:, None]], 1).reshape(-1, 3); i = np.arange(8)[:, None] * 3 + np.arange(2)[None]; L.append((V, np.stack([i, i + 1, i + 4, i + 3], -1).reshape(-1, 4), np.repeat(u, 3)))
    return junta(L)


# ------------------------------------------------ o lugar
FUNDO = -4.2
def corredor(x, y): return np.abs(x - .55 * np.sin(y * .30 + .4) - .10 * y * .3)
def monte(x, y): return sobe(.75, 2.1, corredor(x, y) + .9 * fbm(x / 2.6, y / 2.6, 3, 3)) * sobe(-.35, .15, fbm(x / 4.5, y / 4.5, 7, 3) + .25)
def altura(x, y):
    """(altura, quanto e pedra)"""
    m = monte(x, y); a = fbm(x / .55, y / .55, 11, 5, .55); b = fbm(x / 2.4, y / 2.4, 17, 3); fase = (x * .35 + y * .94) / .21 * 6.283 + 3.2 * ruido(x / 1.3, y / 1.3, 23) + 1.4 * ruido(x / .5, y / .5, 24); risco = np.sin(fase) + .28 * np.sin(2 * fase + .8)
    return FUNDO + .16 * b + .0140 * risco * (1 - m) * (.6 + .5 * ruido(x / 1.9, y / 1.9, 25)) + m * (1.15 + .9 * b + .42 * a) + .10 * m * (1 - np.abs(ruido(x / .22, y / .22, 31))), m


# ------------------------------------------------ a agua por cima
class Ondas:
    """superficie que se repete a cada `lado` metros, e a luz do sol que ela junta no fundo (raios de verdade, contados)"""
    def __init__(o, lado=7., n=1536, prof=3.1, inclina=.105, semente=5):
        g = np.random.default_rng(semente); o.lado, o.n, o.prof = lado, n, prof; k = np.fft.fftfreq(n, 1 / n) * 2 * math.pi / lado; o.kx, o.ky = np.meshgrid(k, k); K = np.hypot(o.kx, o.ky); K[0, 0] = 1; dire = .35 + .65 * np.clip((o.kx * .6 + o.ky * .8) / K, 0, 1) ** 2; A = K ** -2.35 * np.exp(-np.square(K / 21.)) * (K > 2 * math.pi / lado * 1.5) * dire; o.A = A * np.exp(1j * g.random(K.shape) * 6.283) * g.rayleigh(size=K.shape); o.w = np.sqrt(9.81 * K); o.A *= inclina / np.sqrt(np.mean(np.abs(np.fft.ifft2(1j * o.kx * o.A * n * n).real) ** 2) * 2)
    def em(o, t):
        H = o.A * np.exp(-1j * o.w * t) * o.n * o.n; f = lambda a: np.fft.ifft2(a).real.astype(np.float32); return f(H), f(1j * o.kx * H), f(1j * o.ky * H)
    def luz(o, sx, sy, m=1024):
        """mapa m x m de quanto sol chega no fundo; media 1"""
        d = .25 * o.prof; p = (np.arange(o.n) + .5) / o.n; X, Y = np.meshgrid(p, p); u = ((X - d * sx / o.lado) % 1) * m - .5; v = ((Y - d * sy / o.lado) % 1) * m - .5; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; s = sum(np.bincount((((j + dj) % m) * m + (i + di) % m).ravel(), ((a if di else 1 - a) * (b if dj else 1 - b)).ravel(), m * m) for di in (0, 1) for dj in (0, 1)).reshape(m, m); s = s / s.mean(); q = lambda z: (np.roll(z, 1, 0) + 2 * z + np.roll(z, -1, 0)) / 4; return q(q(s).T).T.astype(np.float32)
def sway(z, t, fase=0.): return np.square(np.clip(z, 0, None)) * (.75 * math.sin(t * 1.25 + fase) + .25 * math.sin(t * 2.9 + 2 * fase)), np.square(np.clip(z, 0, None)) * .30 * math.sin(t * 1.05 + fase + 1.)
