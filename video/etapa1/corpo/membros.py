# membros.py: acha pontas de pata, pinca e olho pela distancia andada na casca, e mede cada membro fatia por fatia
import numpy as np
from malha import grafo, anda, media_vizinho, relevo


def picos(d, G, minimo):
    """pontas: maximos da distancia que 'sobem' pelo menos minimo antes de encontrar outro maior. devolve (ponto, valor, encontro)"""
    n = len(d); ordem = np.argsort(-d); pai = np.full(n, -1); topo = {}; fim = []
    ip, ix = G.indptr, G.indices
    def acha(i):
        r = i
        while pai[r] != r: r = pai[r]
        while pai[i] != r: pai[i], i = r, pai[i]
        return r
    for v in ordem:
        v = int(v)
        if not np.isfinite(d[v]): continue
        viz = {acha(int(u)) for u in ix[ip[v]:ip[v + 1]] if pai[u] >= 0}
        if not viz: pai[v] = v; topo[v] = v; continue
        viz = sorted(viz, key=lambda r: -d[topo[r]]); pai[v] = viz[0]
        for r in viz[1:]:
            if d[topo[r]] - d[v] >= minimo: fim.append((topo[r], float(d[topo[r]]), float(d[v])))
            pai[r] = viz[0]
    r = acha(int(ordem[0])); fim.append((topo[r], float(d[topo[r]]), 0.0))
    return sorted(fim, key=lambda x: -x[1])


def regiao(G, d, ponta, corte):
    """pontos ligados a ponta sem descer abaixo do corte"""
    viu = np.zeros(len(d), bool); viu[ponta] = True; fila = [ponta]; ip, ix = G.indptr, G.indices
    while fila:
        nova = []
        for v in fila:
            for u in ix[ip[v]:ip[v + 1]]:
                if not viu[u] and d[u] >= corte: viu[u] = True; nova.append(u)
        fila = nova
    return viu


def nomes(V, tips):
    """tips: lista de (ponto, valor, encontro). Da nome pelo lugar: patas E1..E4/D1..D4, pincas, olhos"""
    return None


def fatias(V, area, s, L, passo, usa):
    """centro, direcao, raio maior e menor de cada fatia de distancia s"""
    nb = int(np.ceil(L / passo)); b = np.clip((s / passo).astype(int), 0, nb - 1); ok = usa & (s < L) & np.isfinite(s)
    w = area * ok; W = np.bincount(b, w, nb) + 1e-20
    C = np.stack([np.bincount(b, w * V[:, k], nb) / W for k in range(3)], 1)
    Cs = C.copy()
    for _ in range(3): Cs[1:-1] = (Cs[:-2] + 2 * Cs[1:-1] + Cs[2:]) / 4
    T = np.gradient(Cs, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
    R = np.zeros((nb, 2)); E = np.zeros((nb, 3))
    for i in range(nb):
        m = ok & (b == i)
        if m.sum() < 5: continue
        q = V[m] - C[i]; q = q - (q @ T[i])[:, None] * T[i]; aw = area[m]
        S = (q * aw[:, None]).T @ q / aw.sum(); l, v = np.linalg.eigh(S)
        R[i] = np.sqrt(2 * np.maximum(l[[2, 1]], 0)); E[i] = v[:, 1]  # v[:,1] = direcao mais fina da secao
    return dict(s=(np.arange(nb) + .5) * passo, C=C, T=T, R=R, fino=E, volta=W / passo)
