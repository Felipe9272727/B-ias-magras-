"""Hastes de planta: muitos milhares de fios de verdade, dobrados pelo vento a cada quadro. So numpy."""
import math
import numpy as np
from mundo import ruido, sobe
VENTO = (.78, .62)


def rajada(x, y, t):
    """0 a 1: manchas de vento que atravessam o campo a uns 6 m/s"""
    u, v = x * VENTO[0] + y * VENTO[1] - 6.2 * t, -x * VENTO[1] + y * VENTO[0]; return np.clip(.48 + .75 * ruido(u / 17., v / 30., 5) + .35 * ruido(u / 5.5 + .3 * t, v / 9., 6), 0, 1)
class Fios:
    """cada fio: pe (x, y, z), altura h, raio, direcao em que ja cresce torto, e a cor; `n` pontos por fio"""
    def __init__(f, pe, h, raio, cor, n=7, torto=.16, mole=1., semente=1):
        g = np.random.default_rng(semente); N = len(h); f.pe, f.h, f.n, f.N = pe.astype(np.float32), h.astype(np.float32), n, N; a = g.random(N) * 6.283; q = np.abs(g.normal(0, torto, N)) + .02; f.tx, f.ty = (q * np.cos(a)).astype(np.float32), (q * np.sin(a)).astype(np.float32); f.fase = g.random(N).astype(np.float32) * 6.283; f.w = (7.5 / np.sqrt(np.maximum(h, .1)) * g.uniform(.8, 1.25, N)).astype(np.float32); f.mole = (mole * g.uniform(.7, 1.3, N)).astype(np.float32); f.u = np.linspace(0, 1, n, dtype=np.float32)[None]
        f.raio = (raio[:, None] * (1.05 - .80 * f.u ** 2.2)).astype(np.float32).ravel(); f.cor = (cor[:, None] * (.38 + .74 * f.u[..., None] ** .8)).astype(np.float32).reshape(-1, 3)
    def em(f, t):
        G = rajada(f.pe[:, 0], f.pe[:, 1], t); b = (f.mole * (.07 + .52 * G ** 1.3) + .055 * (.3 + G) * np.sin(f.w * t + f.fase)); bx, by = f.tx + b * VENTO[0], f.ty + b * VENTO[1]; k = np.hypot(bx, by)[:, None] + 1e-6; u = f.u; th = k * (.25 * u + .75 * u ** 2); lado = f.h[:, None] * u * np.sin(th) / k; z = f.h[:, None] * u * (1 - .42 * th ** 2); return np.stack([f.pe[:, :1] + bx[:, None] * lado, f.pe[:, 1:2] + by[:, None] * lado, f.pe[:, 2:] + z], -1).reshape(-1, 3).astype(np.float32)
    def arestas(f): i = np.arange(f.N)[:, None] * f.n + np.arange(f.n - 1)[None]; return np.stack([i, i + 1], -1).reshape(-1, 2).astype(np.int32)
def cunha(n, r0, r1, abre, expo, g):
    """n pontos num leque (graus para cada lado) com densidade que cai com a distancia: r ** -expo por m2"""
    k = 2 - expo; r = (r0 ** k + g.random(n) * (r1 ** k - r0 ** k)) ** (1 / k); a = np.radians(g.uniform(-abre, abre, n)); return r, a
