"""A areia nunca fica acima da barriga da pata: onde o dactilo (ou o propodo) deita por cima ou por dentro da borda da marca, ela abre um sulco, e o sulco fica.
So numpy. Recebe os vertices das duas ultimas pecas de cada pata e as matrizes do arquivo do andar."""
import math
import numpy as np
import onda as O
FOLGA = .0010              # m entre a face de baixo da pata e a malha da areia: 0,5 mm livres acima do topo dos graos deitados nela
CEL, MEIO = .0008, .034    # casa da grade e meio lado, em volta da ponta
TALUDE = math.tan(math.radians(58))


def patas(npz):
    """de que pata e cada coluna de `ponta`: a ponta nao sai do lugar dentro do dactilo dela"""
    nomes = [str(p) for p in npz['pecas']]; D = [p for p in nomes if p.startswith('pata_') and p.endswith('_dactilo')]; M, P = npz['mundo'][::20].astype(float), npz['ponta'][::20].astype(float); I = [nomes.index(p) for p in D]
    return [D[int(np.argmin([np.einsum('tji,tj->ti', M[:, i, :3, :3], P[:, k] - M[:, i, :3, 3]).std(0).max() for i in I]))][:-8] for k in range(P.shape[1])]


def _abre(L):
    """a parede do sulco nao fica em pe: sobe no angulo da areia molhada para os dois lados"""
    for d, k in ((1, 1.), (1, 1.), (2, 2.), (4, 4.), (8, 8.)):
        for e in (0, 1):
            a = np.moveaxis(L, e, 0); b = a.copy(); b[d:] = np.minimum(b[d:], a[:-d] + k * CEL * TALUDE); b[:-d] = np.minimum(b[:-d], a[d:] + k * CEL * TALUDE); L = np.moveaxis(b, 0, e)
    return L


class Sulcos:
    def __init__(o, marcas, npz, vertices, chao, passo=1 / 60):
        """vertices: {nome da peca: (n, 3) no lugar local da peca}; chao(x, y) = altura da areia sem marca"""
        P = patas(npz); o.marcas, o.chao, o.lista = marcas, chao, []; q = float(npz['qps']); nomes = [str(p) for p in npz['pecas']]; M, ponta = npz['mundo'], npz['ponta']; n = int(2 * MEIO / CEL) + 1
        for m in marcas:
            fim = min(m[3] + .15, (len(M) - 1) / q); ts = np.arange(m[2] - .02, fim, passo); k = int(np.clip((m[2] + min(m[3], fim)) / 2 * q, 0, len(M) - 1)); pata = P[int(np.hypot(*(ponta[k, :, :2] - m[:2]).T).argmin())]; G = np.full((len(ts), n, n), 1., np.float32)
            for i, t in enumerate(ts):
                f = np.clip(t * q, 0, len(M) - 1.001); j = int(f); f -= j
                for peca in ('_dactilo', '_propodo'):
                    v = vertices.get(pata + peca)
                    if v is None: continue
                    a = nomes.index(pata + peca); W = M[j, a] * (1 - f) + M[j + 1, a] * f; p = v @ W[:3, :3].T + W[:3, 3]; u, w = np.rint((p[:, 0] - m[0] + MEIO) / CEL).astype(int), np.rint((p[:, 1] - m[1] + MEIO) / CEL).astype(int); s = (u >= 0) & (w >= 0) & (u < n) & (w < n); np.minimum.at(G[i], (w[s], u[s]), p[s, 2].astype(np.float32))
            G = np.minimum.accumulate(G, 0); o.lista.append((m, pata, ts, np.stack([_abre(g) for g in G]) - FOLGA))

    def corta(o, x, y, t, z, gasta):
        """z = areia ja com a marca; devolve z limitado pela barriga da pata. gasta(m) = quanto sobrou da marca (1 inteira, 0 lavada)"""
        z = z.copy()
        for m, _, ts, G in o.lista:
            if t < ts[0]: continue
            i = np.flatnonzero((np.abs(x - m[0]) < MEIO - CEL) & (np.abs(y - m[1]) < MEIO - CEL))
            if not len(i): continue
            g = G[min(int((t - ts[0]) * 60) + 2, len(ts) - 1)]; u, v = (x[i] - m[0] + MEIO) / CEL, (y[i] - m[1] + MEIO) / CEL; a, b = u.astype(int), v.astype(int); u, v = u - a, v - b; L = (g[b, a] * (1 - u) + g[b, a + 1] * u) * (1 - v) + (g[b + 1, a] * (1 - u) + g[b + 1, a + 1] * u) * v; z[i] -= np.maximum(z[i] - L, 0) * gasta(m)
        return z


def deitada(npz):
    """graus do dactilo com o chao, do pivo a ponta, em cada pata e quadro; serve para achar o quadro mais deitado"""
    nomes = [str(p) for p in npz['pecas']]; d = np.stack([npz['mundo'][:, nomes.index(p + '_dactilo'), :3, 3] - npz['ponta'][:, k] for k, p in enumerate(patas(npz))], 1); return np.degrees(np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1])))
