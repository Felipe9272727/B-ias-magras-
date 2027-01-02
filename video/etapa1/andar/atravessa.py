"""Peça que entra em peça, medido na malha de verdade: python3 atravessa.py <npz> <formas.npz> <esqueleto.json> [passo em quadros] [cameras_a.py]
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
olha = None
if len(sys.argv) > 5:                                                        # com as câmeras da cena: diz se a emenda errada aparece no quadro
    import importlib.util
    sp = importlib.util.spec_from_file_location('cam', sys.argv[5])
    olha = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(olha)
    Cc = passos.gauss(z['corpo'][:, :3].astype(float), .25 * passos.DT * q)
    corpo = lambda t: tuple(np.array([np.interp(t, np.arange(len(Cc)) / q, c) for c in Cc.T]))


def aparece(W, a, b, onde, t):
    """a câmera da hora vê, lado a lado, casca de a e de b junto do ponto onde elas se cruzam?"""
    plano = next((n for n, x, y in olha.PLANOS if x <= t <= y), None)
    if plano is None: return None                                             # depois do último plano ninguém vê
    c = np.array(olha.camera(plano, t, corpo)['pos'])
    T = np.vstack([w[0] for w in W.values()])
    d = T - c
    for n in (a, b):
        X, V = W[n]
        m = (np.linalg.norm(X - onde, axis=1) < .005) & ((V * (c - X)).sum(1) > 0)
        ve = False
        for x in X[m][:25]:
            r = np.linalg.norm(x - c)
            u = (x - c) / r
            s = d @ u
            if not ((s < r - .0035) & (np.linalg.norm(d - s[:, None] * u, axis=1) < .0011)).any():
                ve = True
                break
        if not ve:
            return None
    return plano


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
                f = float(r.min(1)[dentro].max())
                if f > fundo:
                    fundo, onde = f, P[np.flatnonzero(dentro)[r.min(1)[dentro].argmax()]]
        if fundo > .0008:
            pior.setdefault((a, b), []).append((1000 * fundo, round(k / q, 2), aparece(W, a, b, onde, k / q) if olha and fundo > .002 else None))
n = len(range(0, len(M), dq))
for (a, b), v in sorted(pior.items(), key=lambda x: -max(y[0] for y in x[1]))[:16]:
    f, ve = [x for x in v if x[0] > 2], [x for x in v if x[2]]
    v = [x[:2] for x in v]
    print('%-20s x %-20s ate %.1f mm em %.2f; passa de 2 mm em %.0f%% da cena (%s)' % (a, b, *max(v), 100 * len(f) / n, ' '.join('%.1f' % x[1] for x in f[:: max(1, len(f) // 8)])), '| APARECE: ' + ' '.join('%s %.2fs %.1fmm' % (x[2], x[1], x[0]) for x in ve[:: max(1, len(ve) // 6)]) if ve else '')
print('pares que se tocam:', len(pior))
