"""python3 praia_mede.py <npz> <formas.npz> <esqueleto.json>: escorregão, inclinação do dáctilo por pata, olhos e, no plano (b), se a pata que marca a areia está à vista"""
import json, sys
import numpy as np
import passos, praia_cam as cam, roteiro, costa
z, F, e = np.load(sys.argv[1]), np.load(sys.argv[2]), json.load(open(sys.argv[3]))['pecas']
N, q, M = [str(n) for n in z['pecas']], float(z['qps']), z['mundo'].astype(float)
P, ap = z['ponta'].astype(float), z['apoio'].astype(bool)
pts = {n: F['P_' + n].astype(float) - np.array(e[n]['pivo']) for n in N if 'P_' + n in F.files and not n.startswith('dobra') and n != 'abdome'}
nor = {n: F['N_' + n].astype(float) for n in pts}
mundo = lambda n, k: pts[n] @ M[k, N.index(n), :3, :3].T + M[k, N.index(n), :3, 3]
LIM = {1: 40, 2: 40, 3: 40, 4: 30}                                            # graus, escolha nossa apoiada no filme
info = json.loads(str(z['info'])); print('alcance mm', {k: round(v['pior_mm'], 1) for k, v in info['pata'].items()}, 'pinças', {k: round(v['pior_mm'], 1) for k, v in info['pinca'].items()})
esc, passa = [], 0
for i in range(8):
    p = 'EEEEDDDD'[i] + str(i % 4 + 1); b = np.flatnonzero(np.diff(np.r_[0, ap[:, i].astype(int), 0])); L = []
    for x, y in zip(b[::2], b[1::2]):
        esc.append((round(float(np.linalg.norm(P[x:y, i, :2] - P[x:y, i, :2].mean(0), axis=1).max() * 1000), 1), p, round(x / q, 2)))
        for k in range(x + int(.04 * q), y - int(.03 * q), 4):
            d = M[k, N.index(f'pata_{p}_dactilo'), :3, 3] - P[k, i]; L.append((np.degrees(np.arcsin(d[2] / np.linalg.norm(d))), k / q))
    m = min(L); print(p, 'dáctilo mínimo %.0f graus em %.2f s (limite %d)' % (*m, LIM[int(p[1])]), 'PASSA DO LIMITE' if m[0] < LIM[int(p[1])] else '')
print('escorrega, piores mm:', sorted(esc)[::-1][:6])
for l in 'ED':                                                                # olho: pontos da pinça atrás da casca do olho, ou do olho atrás da casca da pinça
    ruim, perto = [], 9
    for k in range(0, len(M), int(q / 10)):
        O = mundo('olho_' + l, k)[::4]
        for n in pts:
            if n.startswith('pinca'):
                W = mundo(n, k); c = np.linalg.norm(W - O.mean(0), axis=1) < .03
                if not c.any(): continue
                W, V = W[c], (nor[n] @ M[k, N.index(n), :3, :3].T)[c]; d = O[:, None] - W[None]; r = np.linalg.norm(d, axis=2); j = r.argmin(1); s = (d[np.arange(len(O)), j] * V[j]).sum(1); perto = min(perto, 1000 * r.min())
                if (s < 0).any(): ruim.append(round(k / q, 1))
    print('olho', l, 'atravessado em', len(ruim), 'instantes', ruim[:8], '; pinça mais perto a', round(float(perto), 1), 'mm')
H, mm = 24.89, None
for i in range(8):
    p = 'EEEEDDDD'[i] + str(i % 4 + 1); b = np.flatnonzero(np.diff(np.r_[0, ap[:, i].astype(int), 0]))
    for x, y in zip(b[::2], b[1::2]):
        t = .5 * (x + y) / q
        if y / q < 6 or x / q > 10: continue
        r = []
        for k in sorted({int(max(x, 6 * q)), int(np.clip((x + y) / 2, 6 * q, 10 * q)), int(min(y - 1, 10 * q))}):
            C = cam.camera('b', k / q); c = np.array(C['pos']); f = np.array(C['alvo']) - c; f = f / np.linalg.norm(f); d = np.cross(f, [0, 0, 1]); d /= np.linalg.norm(d); u = np.cross(d, f)
            T = np.vstack([mundo(n, k)[::2] for n in pts if n != f'pata_{p}_dactilo']) - c
            X = mundo(f'pata_{p}_dactilo', k); X = X[X[:, 2] > costa.altura(X[:, 0], X[:, 1])]; X = X[::max(1, len(X) // 30)]; ve = 0
            a = (X - c) @ f; sx, sy = ((X - c) @ d) / a * C['mm'] / H, ((X - c) @ u) / a * C['mm'] / H
            for w, g in zip(X, (abs(sx) < .5) & (abs(sy) < .5 * 9 / 16)):
                r0 = np.linalg.norm(w - c); v = (w - c) / r0; s = T @ v
                ve += bool(g and not ((s > .02) & (s < r0 - .004) & (np.linalg.norm(T - s[:, None] * v, axis=1) < .0016)).any())
            r.append(round(100 * ve / max(1, len(X))))
        if max(r) > 0: print('plano b: %s pisa de %.2f a %.2f em (%.3f, %.3f), dáctilo à vista no começo, meio e fim:' % (p, x / q, y / q, *P[int((x + y) / 2), i, :2]), r)
k = [int(t * q) for t in np.arange(0, 10, .25)]
print('água (mm) embaixo do casco a cada 0,25 s:', [round(1000 * float(costa.agua(np.array(M[j, N.index('corpo'), 0, 3]), np.array(M[j, N.index('corpo'), 1, 3]), j / q))) for j in k])
