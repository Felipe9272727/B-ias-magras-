"""Fios, fitas, galhos e raízes: tubos ao longo de curvas, muitos de uma vez. Só numpy."""
import numpy as np


def fios(C, larg, grosso=None, lados=6, gira=0., torce=0., canoa=0.):
    """C (fios, pontos, 3); larg e grosso = meia largura e meia espessura, (fios, pontos) ou número; torce em voltas; canoa encurva a fita.
    Devolve V, F (quadrados) e o atributo (fio, posição ao longo) de cada ponto."""
    C = np.asarray(C, float); S, n, _ = C.shape
    L = np.broadcast_to(np.asarray(larg, float), (S, n)); E = L if grosso is None else np.broadcast_to(np.asarray(grosso, float), (S, n))
    T = np.gradient(C, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-12
    N = np.cross(T[:, 0], np.where(np.abs(T[:, :1, 2]) < .8, [[0., 0., 1.]], [[1., 0., 0.]])); N /= np.linalg.norm(N, axis=1, keepdims=True)
    Ns = np.empty_like(C)
    for k in range(n):                          # leva a mesma direção ao longo da curva, sem torcer de graça
        N = N - (N * T[:, k]).sum(1, keepdims=True) * T[:, k]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; Ns[:, k] = N
    B = np.cross(T, Ns); g = np.broadcast_to(np.asarray(gira, float).reshape(-1, 1), (S, 1)) + 2 * np.pi * np.broadcast_to(np.asarray(torce, float).reshape(-1, 1), (S, 1)) * np.linspace(0, 1, n)
    A = Ns * np.cos(g)[..., None] + B * np.sin(g)[..., None]; D = np.cross(T, A)
    a = 2 * np.pi * np.arange(lados) / lados; c, s = np.cos(a), np.sin(a)
    V = C[:, :, None] + A[:, :, None] * (L[..., None] * c)[..., None] + D[:, :, None] * (E[..., None] * s + canoa * L[..., None] * (c * c - .5))[..., None]
    i = np.arange(S * n * lados).reshape(S, n, lados); j = np.roll(i, -1, 2)
    F = np.stack([i[:, :-1], j[:, :-1], j[:, 1:], i[:, 1:]], -1).reshape(-1, 4)
    fio, ao = np.meshgrid(np.arange(S), np.linspace(0, 1, n), indexing='ij')
    return V.reshape(-1, 3), F, np.repeat(fio.ravel(), lados), np.repeat(ao.ravel(), lados)


def junta_malhas(partes):
    """[(V, F, atributos...)] numa malha só"""
    base = 0; V, F, R = [], [], []
    for p in partes:
        V.append(p[0]); F.append(p[1] + base); base += len(p[0]); R.append(p[2:])
    return (np.concatenate(V), np.concatenate(F), *[np.concatenate(r) for r in zip(*R)])


def treme(u, semente, fios_, freq, forca):
    """balanço liso e diferente em cada fio: (fios, pontos, 3)"""
    g = np.random.default_rng(semente); k = np.arange(1, 5)
    fase = g.uniform(0, 6.283, (fios_, 1, 3, 4)); amp = g.normal(size=(fios_, 1, 3, 4)) / k ** 1.1
    return forca * (np.sin(u[:, :, None, None] * freq * k * 6.283 + fase) * amp).sum(-1)
