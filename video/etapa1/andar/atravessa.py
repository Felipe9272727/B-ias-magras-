"""Peça que entra em peça, medido na malha de verdade: python3 atravessa.py <npz> <formas.npz> <esqueleto.json> [passo em quadros]
Para cada par, o ponto de A mais fundo atrás da face mais próxima de B (e o contrário). Só conta ponto a menos de 12 mm da casca."""
import sys
import numpy as np
import passos

arq, form, esqj = sys.argv[1:4]
dq = int(sys.argv[4]) if len(sys.argv) > 4 else 3
z, F, e = np.load(arq, allow_pickle=False), np.load(form), passos.Esqueleto(esqj)
N, q, M = [str(n) for n in z['pecas']], float(z['qps']), z['mundo'].astype(float)
g = np.random.default_rng(2)
S = {}
for n in N:
    if 'P_' + n in F.files and not n.startswith('dobra') and n != 'abdome':
        P, V = F['P_' + n].astype(float) - np.array(e.p[n]['pivo']), F['N_' + n].astype(float)
        S[n] = (P, V)
grupo = lambda a: '_'.join(a.split('_')[:2])
dur = [n for n in S if n.startswith(('pata', 'pinca'))]
pares = [(a, b) for i, a in enumerate(dur) for b in dur[i + 1:] if grupo(a) != grupo(b) and not any(x in a + b for x in ('coxa', 'base'))]
pior = {}
for k in range(0, len(M), dq):
    W = {n: (S[n][0] @ M[k, N.index(n), :3, :3].T + M[k, N.index(n), :3, 3], S[n][1] @ M[k, N.index(n), :3, :3].T) for n in dur}
    cx = {n: (W[n][0].min(0), W[n][0].max(0)) for n in dur}
    for a, b in pares:
        if (cx[a][0] > cx[b][1]).any() or (cx[b][0] > cx[a][1]).any():
            continue
        fundo = 0
        for x, y in ((a, b), (b, a)):
            lo, hi = cx[y]
            P = W[x][0]
            P = P[((P > lo) & (P < hi)).all(1)][:400]
            if not len(P):
                continue
            Q, V = W[y]
            d = P[:, None] - Q[None]
            r = np.linalg.norm(d, axis=2)
            i = np.argpartition(r, 4, 1)[:, :4]
            s = np.take_along_axis((d * V[None]).sum(2), i, 1)
            dentro = (s < 0).all(1)                                         # atrás das quatro faces mais próximas
            if dentro.any():
                fundo = max(fundo, float(r.min(1)[dentro].max()))
        if fundo > .0008:
            pior.setdefault((a, b), []).append((1000 * fundo, round(k / q, 2)))
n = len(range(0, len(M), dq))
for (a, b), v in sorted(pior.items(), key=lambda x: -max(x[1])[0])[:14]:
    f = [x for x in v if x[0] > 2]
    print('%-20s x %-20s ate %.1f mm em %.2f; passa de 2 mm em %.0f%% da cena (%s)' % (a, b, *max(v), 100 * len(f) / n, ' '.join('%.1f' % x[1] for x in f[:: max(1, len(f) // 8)])))
print('pares que se tocam:', len(pior))
