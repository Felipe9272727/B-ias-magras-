# malha.py: contas de superficie (distancia andando pela casca, vizinhanca, cor por ponto). So numpy + scipy
import numpy as np
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import dijkstra, connected_components


def pares(F):
    """arestas internas: (a, b, face1, face2, oposto1, oposto2)"""
    n = len(F); e = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; f = np.tile(np.arange(n), 3); op = np.r_[F[:, 2], F[:, 0], F[:, 1]]
    s = np.sort(e, 1); o = np.lexsort((s[:, 1], s[:, 0])); s, f, op = s[o], f[o], op[o]
    ig = np.flatnonzero((s[1:] == s[:-1]).all(1))
    return s[ig, 0], s[ig, 1], f[ig], f[ig + 1], op[ig], op[ig + 1]


def grafo(V, F):
    """pontos ligados por aresta e pela diagonal de cada par de triangulos (distancia desdobrada)"""
    a, b, _, _, c, d = pares(F)
    e = np.unique(np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1), axis=0)
    L = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1)
    ab = V[b] - V[a]; l = np.linalg.norm(ab, axis=1); u = ab / np.maximum(l, 1e-12)[:, None]
    xc = ((V[c] - V[a]) * u).sum(1); yc = np.linalg.norm(V[c] - V[a] - xc[:, None] * u, axis=1)
    xd = ((V[d] - V[a]) * u).sum(1); yd = np.linalg.norm(V[d] - V[a] - xd[:, None] * u, axis=1)
    cruz = xc + (xd - xc) * yc / np.maximum(yc + yd, 1e-12); ok = (cruz > 0) & (cruz < l)
    D = np.hypot(xc - xd, yc + yd)[ok]
    i = np.r_[e[:, 0], c[ok]]; j = np.r_[e[:, 1], d[ok]]; w = np.r_[L, D] + 1e-9
    G = coo_matrix((w, (i, j)), (len(V), len(V))).tocsr()
    return G.maximum(G.T)


def anda(G, fontes, limite=np.inf):
    return dijkstra(G, directed=False, indices=np.atleast_1d(fontes), min_only=True, limit=limite)


def pedacos(n, F):
    i = np.r_[F[:, 0], F[:, 1]]; j = np.r_[F[:, 1], F[:, 2]]
    return connected_components(coo_matrix((np.ones(len(i)), (i, j)), (n, n)), directed=False)


def media_vizinho(n, F):
    """matriz que troca o valor de cada ponto pela media dele com os vizinhos"""
    e = np.unique(np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1), axis=0)
    i = np.r_[e[:, 0], e[:, 1], np.arange(n)]; j = np.r_[e[:, 1], e[:, 0], np.arange(n)]
    A = csr_matrix((np.ones(len(i)), (i, j)), (n, n)); g = np.asarray(A.sum(1)).ravel()
    return csr_matrix((A.data / np.repeat(g, np.diff(A.indptr)), A.indices, A.indptr), A.shape)


def cor_por_ponto(n, F, U, M, imagens):
    """cor media da textura nos cantos de cada ponto; imagens = lista de matrizes (alt, larg, 3) com linha 0 embaixo"""
    C = np.zeros((n, 3)); g = np.zeros(n)
    for k, I in enumerate(imagens):
        s = M == k; u = U[s]; h, w = I.shape[:2]
        x = np.clip((u[..., 0] % 1.0 * w).astype(int), 0, w - 1); y = np.clip((u[..., 1] % 1.0 * h).astype(int), 0, h - 1)
        c = I[y, x].reshape(-1, 3); v = F[s].ravel()
        for d in range(3): C[:, d] += np.bincount(v, c[:, d], n)
        g += np.bincount(v, minlength=n)
    return C / np.maximum(g, 1)[:, None]


def relevo(V, F, A, voltas):
    """altura do ponto sobre a casca alisada (m): positivo = quina para fora, negativo = fundo de sulco"""
    c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3):
        for d in range(3): N[:, d] += np.bincount(F[:, k], c[:, d], len(V))
    S, R = V, N
    for _ in range(voltas): S = A @ S; R = A @ R
    R = R / np.maximum(np.linalg.norm(R, axis=1, keepdims=True), 1e-20)
    return ((V - S) * R).sum(1), R
