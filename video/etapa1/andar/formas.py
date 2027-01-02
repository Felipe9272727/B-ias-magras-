"""Peças de verdade do bloco CORPO -> formas leves para o motor desviar e para conferir: pontos da casca de cada peça e o campo de distância do casco.
    python3 formas.py <corpo_pecas.npz> <formas.npz>
No arquivo: 'nomes'; por peça 'P_' e 'N_' (pontos e normais, sorteados pela área) e 'Q_' (poucos pontos bem espalhados, os que o motor testa);
'campo' (mm, negativo dentro do casco), 'campo_canto' e 'campo_passo' (m). Tudo na pose do escaneamento, como no esqueleto."""
import sys
import numpy as np

QUANTOS = {'corpo': 12000, 'abdome': 700, 'palma': 3200, 'dedo': 1300, 'base': 900, 'mero': 1100, 'carpo': 900, 'propodo': 700, 'dactilo': 500, 'coxa': 350}
POUCOS = {'palma': 56, 'dedo': 18, 'carpo': 18, 'mero': 16, 'base': 10, 'propodo': 12, 'dactilo': 8, 'coxa': 6}


def sorteia(V, F, n, g):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    N = np.cross(b - a, c - a)
    A = np.linalg.norm(N, axis=1)
    i, u = g.choice(len(F), n, p=A / A.sum()), g.random((n, 2))
    m = u.sum(1) > 1
    u[m] = 1 - u[m]
    return a[i] + (b[i] - a[i]) * u[:, :1] + (c[i] - a[i]) * u[:, 1:], N[i] / np.maximum(A[i], 1e-15)[:, None]


def espalha(P, n):
    """os n pontos mais afastados entre si"""
    k, d = [int(np.linalg.norm(P - P.mean(0), axis=1).argmax())], np.full(len(P), 9.)
    for _ in range(n - 1):
        d = np.minimum(d, np.linalg.norm(P - P[k[-1]], axis=1))
        k.append(int(d.argmax()))
    return P[k]


def campo(P, N, passo=.0025):
    """distância com sinal até a casca do casco, em grade"""
    canto = np.array([-.065, -.065, -.045])
    n = [int(round(t / passo)) + 1 for t in (.130, .125, .095)]
    G = np.stack(np.meshgrid(*[canto[i] + passo * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
    P, N, r = P.astype(np.float32), N.astype(np.float32), np.empty(len(G), np.float32)
    p2 = (P * P).sum(1)
    miolo = np.ones(len(G), bool)                                              # dentro = há casca dos dois lados nos três eixos
    for e in range(3):
        o = [q for q in range(3) if q != e]
        cel = lambda X: tuple(np.clip(np.round((X[:, q] - canto[q]) / (2 * passo)).astype(int), 0, 40) for q in o)
        mi, ma = np.full((41, 41), 9., np.float32), np.full((41, 41), -9., np.float32)
        np.minimum.at(mi, cel(P), P[:, e]), np.maximum.at(ma, cel(P), P[:, e])
        miolo &= (G[:, e] > mi[cel(G)]) & (G[:, e] < ma[cel(G)])
    for a in range(0, len(G), 1500):
        g = G[a:a + 1500]
        d2 = (g * g).sum(1)[:, None] + p2 - 2 * g @ P.T
        k = np.argpartition(d2, 6, 1)[:, :6]
        dentro = miolo[a:a + 1500]
        d = np.sqrt(np.maximum(np.take_along_axis(d2, k, 1).min(1), 0))
        r[a:a + 1500] = np.where(dentro, -d, d)
    return (r * 1000).reshape(n).astype(np.float16), canto, passo


if __name__ == '__main__':
    z, g, S = np.load(sys.argv[1], allow_pickle=False), np.random.default_rng(3), {}
    nomes = [str(x) for x in z['nomes']]
    for n in nomes:
        q = n.split('_')[-1]
        P, N = sorteia(z['V_' + n].astype(float), z['F_' + n], QUANTOS.get(n, QUANTOS.get(q, 350)), g)
        S['P_' + n], S['N_' + n] = P.astype(np.float32), N.astype(np.float16)
        if n not in ('corpo', 'abdome'):
            S['Q_' + n] = espalha(P, POUCOS.get(q, 8)).astype(np.float32)
    S['campo'], S['campo_canto'], S['campo_passo'] = campo(S['P_corpo'].astype(float), S['N_corpo'].astype(float))
    S['nomes'] = np.array(nomes)
    np.savez_compressed(sys.argv[2], **S)
    print('formas', len(nomes), 'pecas; campo', S['campo'].shape, 'de %.1f a %.1f mm' % (S['campo'].min(), S['campo'].max()))
