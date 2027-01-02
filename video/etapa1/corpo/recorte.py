# recorte.py: acha o sulco de cada junta (corte minimo que prefere o fundo do sulco), alisa a linha e parte os triangulos nela
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_flow, breadth_first_order
from malha import pares


def custo_sulco(r_fino, r_largo, ref_f=4e-5, ref_l=8e-5, piso=.02):
    """barato no fundo do sulco, caro na quina e no liso. r = altura sobre a casca alisada (m)"""
    f = np.maximum(-r_fino, 0) / ref_f; l = np.maximum(-r_largo, 0) / ref_l; q = np.maximum(r_fino, 0) / ref_f
    return np.maximum(1 / (1 + f ** 1.6 + .8 * l ** 1.6), piso) * (1 + .6 * np.minimum(q, 3))


def corte_minimo(V, F, fonte, ralo, custo):
    """fonte e ralo: faces marcadas (bool). custo por ponto. devolve faces do lado da fonte (so entre as que nao sao ralo)"""
    meio = ~(fonte | ralo); n = int(meio.sum()); ident = np.full(len(F), -1); ident[meio] = np.arange(n); ident[fonte] = n; ident[ralo] = n + 1
    a, b, f1, f2, _, _ = pares(F)
    i, j = ident[f1], ident[f2]; ok = i != j; i, j, a, b = i[ok], j[ok], a[ok], b[ok]
    w = np.linalg.norm(V[a] - V[b], axis=1) * (custo[a] + custo[b]) / 2
    c = np.maximum((w / 2e-9).astype(np.int64), 1)
    C = coo_matrix((np.r_[c, c], (np.r_[i, j], np.r_[j, i])), (n + 2, n + 2)).tocsr(); C.data = np.minimum(C.data, 2 ** 30)
    C = C.astype(np.int32); fl = maximum_flow(C, n, n + 1); R = C - fl.flow; R.data = np.where(R.data > 0, 1, 0); R.eliminate_zeros()
    viu = np.zeros(n + 2, bool); viu[breadth_first_order(R, n, directed=True, return_predecessors=False)] = True
    r = fonte.copy(); r[meio] = viu[:n]
    return r, fl.flow_value * 2e-9


def alisa_lado(V, F, A, lado, voltas, mexe):
    """transforma o lado (por face) num valor suave por ponto: zero e a linha do corte"""
    s = np.where(lado, 1., -1.); g = np.zeros(len(V)); p = np.zeros(len(V))
    for k in range(3): p += np.bincount(F[:, k], s, len(V)); g += np.bincount(F[:, k], minlength=len(V))
    f = p / np.maximum(g, 1); f[g == 0] = -1; fixo = ~mexe; f0 = f.copy()
    for _ in range(voltas):
        f = A @ f; f[fixo] = f0[fixo]
    f[f == 0] = 1e-9
    return f


def parte_triangulos(V, F, campos, f):
    """corta os triangulos na linha f = 0. campos = {'U': (F,3,2) por canto, outros (F,) por face}. devolve V, F, campos, f, lado por face, pontos (i, j, t) novos"""
    s = f > 0; k = s[F].sum(1); mi = (k > 0) & (k < 3); T = F[mi]; st = s[T]
    so = np.where(k[mi] == 1, np.argmax(st, 1), np.argmin(st, 1)); l = np.arange(len(T)); g = np.stack([so, (so + 1) % 3, (so + 2) % 3], 1)
    a, b, c = T[l, g[:, 0]], T[l, g[:, 1]], T[l, g[:, 2]]
    e = np.sort(np.r_[np.stack([a, b], 1), np.stack([a, c], 1)], 1); un, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel()
    t = f[un[:, 0]] / (f[un[:, 0]] - f[un[:, 1]]); t = np.clip(t, .02, .98)
    P = V[un[:, 0]] + t[:, None] * (V[un[:, 1]] - V[un[:, 0]]); nV = len(V); p, q = nV + inv[:len(T)], nV + inv[len(T):]
    tab = np.where(a == un[inv[:len(T)], 0], t[inv[:len(T)]], 1 - t[inv[:len(T)]]); tac = np.where(a == un[inv[len(T):], 0], t[inv[len(T):]], 1 - t[inv[len(T):]])
    novas = np.r_[np.stack([a, p, q], 1), np.stack([p, b, c], 1), np.stack([p, c, q], 1)]
    F2 = np.r_[F[~mi], novas]; lado = np.r_[s[F[~mi][:, 0]], s[a], ~s[a], ~s[a]]; cs = {}
    for n, X in campos.items():
        if X.ndim == 3:
            Y = X[mi]; A_, B_, C_ = Y[l, g[:, 0]], Y[l, g[:, 1]], Y[l, g[:, 2]]; Up = A_ + tab[:, None] * (B_ - A_); Uq = A_ + tac[:, None] * (C_ - A_)
            cs[n] = np.r_[X[~mi], np.stack([A_, Up, Uq], 1), np.stack([Up, B_, C_], 1), np.stack([Up, C_, Uq], 1)]
        else: cs[n] = np.r_[X[~mi], X[mi], X[mi], X[mi]]
    return np.r_[V, P], F2, cs, np.r_[f, np.zeros(len(P))], lado, (un[:, 0], un[:, 1], t)


def voltas_da_borda(F):
    """lacos da borda de um pedaco de malha, na ordem em que a face percorre. lista de vetores de pontos"""
    e = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; s = np.sort(e, 1)
    _, inv, ct = np.unique(s, axis=0, return_inverse=True, return_counts=True); b = e[ct[inv.ravel()] == 1]
    seg = {}
    for i, j in b.tolist(): seg.setdefault(i, []).append(j)
    r = []
    while seg:
        i = next(iter(seg)); l = [i]
        while True:
            x = seg.get(l[-1])
            if not x: break
            j = x.pop()
            if not x: del seg[l[-1]]
            if j == l[0]: break
            l.append(j)
        r.append(np.array(l))
    return sorted(r, key=lambda l: -len(l))
