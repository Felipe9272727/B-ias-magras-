"""python3 enterra.py <npz> <formas.npz> <esqueleto.json> <pasta do chao.py> <cameras_a.py>: em cada apoio, quanto do dáctilo e do própodo fica abaixo da areia (com pegadas, bordas e areia mexida), fora dos 4 mm finais da ponta; onde a câmera vê; e a inclinação da pata"""
import importlib.util, json, sys
import numpy as np
sys.path.insert(0, sys.argv[4])
import chao, passos
z, F, e = np.load(sys.argv[1]), np.load(sys.argv[2]), json.load(open(sys.argv[3]))['pecas']
N, q, M = [str(n) for n in z['pecas']], float(z['qps']), z['mundo'].astype(float)
P, ap = z['ponta'].astype(float), z['apoio'].astype(bool)
sp = importlib.util.spec_from_file_location('cam', sys.argv[5]); cam = importlib.util.module_from_spec(sp); sp.loader.exec_module(cam)
Cc = passos.gauss(z['corpo'][:, :3].astype(float), .25 * passos.DT * q)
corpo = lambda t: tuple(np.array([np.interp(t, np.arange(len(Cc)) / q, c) for c in Cc.T]))
chao.usa('A'); chao.pisadas(chao.pisadas_do_andar(z))
pts = {n: F['P_' + n].astype(float) - np.array(e[n]['pivo']) for n in N if 'P_' + n in F.files and not n.startswith('dobra') and n != 'abdome'}
mundo = lambda n, k: pts[n] @ M[k, N.index(n), :3, :3].T + M[k, N.index(n), :3, 3]


def ve(X, k, pata):
    """algum destes lugares da areia está à vista na câmera da hora (sem peça do bicho na frente)?"""
    t = k / q; pl = next(n for n, a, b in cam.PLANOS if a <= t <= b)
    c = np.array(cam.camera(pl, t, corpo)['pos'])
    T = np.vstack([mundo(n, k)[::3] for n in pts]) - c
    for x in X[:: max(1, len(X) // 8)]:
        r = np.linalg.norm(x - c); u = (x - c) / r; s = T @ u
        if not ((s < r - .004) & (np.linalg.norm(T - s[:, None] * u, axis=1) < .0016)).any():
            return pl
    return None


ruins, todos, inc = [], 0, {}
for i in range(8):
    p = 'pata_' + 'EEEEDDDD'[i] + str(i % 4 + 1)
    b = np.flatnonzero(np.diff(np.r_[0, ap[:, i].astype(int), 0]))
    for x, y in zip(b[::2], b[1::2]):
        todos += 1; pior = (0, 0, 0, '', None)
        for k in sorted({int(round(v)) for v in np.linspace(x, y - 1, 6)}):                # seis instantes por apoio
            J = M[k, N.index(p + '_dactilo'), :3, 3]; t = k / q
            d = J - P[k, i]; G = M[k, N.index(p + '_propodo'), :3, 3] - J
            if y - x > 4 and x + 1 <= k < y - 1:
                inc.setdefault(p, []).append((np.degrees(np.arcsin(d[2] / np.linalg.norm(d))), np.degrees(np.arcsin(G[2] / np.linalg.norm(G))), round(t, 2)))
            for s in ('dactilo', 'propodo'):
                W = mundo(f'{p}_{s}', k); W = W[np.linalg.norm(W - P[k, i], axis=1) > .004]
                W = W[W[:, 2] < P[k, i, 2] + .02]
                if len(W):
                    f = chao.altura(W[:, 0], W[:, 1], t) - W[:, 2]
                    if f.max() > pior[0]:
                        l = np.linalg.norm(W[f > .0004] - P[k, i], axis=1) if (f > .0004).any() else np.zeros(1)
                        pior = (f.max(), l.max(), t, s, (W[f > .5 * f.max()], k))
        if pior[0] > .0005:
            ruins.append((1000 * pior[0], 1000 * pior[1], round(pior[2], 2), p[5:], pior[3], round((y - x) / q, 2), ve(pior[4][0] + [0, 0, pior[0]], pior[4][1], p)))
print(f'{todos} apoios; com peça enterrada mais de 0,5 mm além dos 4 mm da ponta: {len(ruins)}; mais de 1 mm: {sum(r[0] > 1 for r in ruins)}; mais de 2 mm: {sum(r[0] > 2 for r in ruins)}; no própodo: {sum(r[4] == "propodo" for r in ruins)}')
for pl, _, _ in cam.PLANOS:
    L = sorted([r for r in ruins if r[6] == pl], reverse=True)
    print(pl, len(L), 'apoios à vista, piores (mm fundo, até quantos mm da ponta, hora, pata, peça):', [(round(a, 1), round(b), t, n, s) for a, b, t, n, s, _, _ in L[:6]])
print('todos:', [(round(float(a), 1), round(float(b)), t, n, s, d, pl) for a, b, t, n, s, d, pl in sorted(ruins, reverse=True)])
for p, L in inc.items():
    L = np.array(L); k = L[:, 0].argmin()
    print(p, 'dáctilo com a horizontal: mínima %.0f em %.2f s, 5%% %.0f, mediana %.0f; própodo: mínima %.0f, mediana %.0f' % (L[k, 0], L[k, 2], np.percentile(L[:, 0], 5), np.median(L[:, 0]), L[:, 1].min(), np.median(L[:, 1])))
