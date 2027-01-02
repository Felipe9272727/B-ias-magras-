"""Quando o bicho anda, para ou vira: separa o que se mexe do chao, quadro a quadro. uso: mapa.py <video> <t0> <t1>"""
import sys

import cv2
import numpy as np

import comum as C

nome, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
G, t = C.quadros(nome, t0, t1, 960, 'gray')
fps = C.ficha(nome)[0]
lk = dict(winSize=(21, 21), maxLevel=4, criteria=(3, 30, 0.01))
L = []
for k in range(1, len(G)):
    P = cv2.goodFeaturesToTrack(G[k - 1], 1800, 0.004, 9)
    if P is None or len(P) < 60:
        L.append((t[k], 0, 0, 0, 0, 0, 0, 0))
        continue
    P1, a, _ = cv2.calcOpticalFlowPyrLK(G[k - 1], G[k], P, None, **lk)
    P0, b, _ = cv2.calcOpticalFlowPyrLK(G[k], G[k - 1], P1, None, **lk)
    ok = (a[:, 0] & b[:, 0]).astype(bool) & (np.linalg.norm(P - P0, axis=2)[:, 0] < 0.8)
    p, q = P[ok][:, 0], P1[ok][:, 0]
    H, _ = cv2.findHomography(p, q, cv2.RANSAC, 0.9) if len(p) > 30 else (None, None)
    if H is None:
        L.append((t[k], 0, 0, 0, 0, 0, 0, 0))
        continue
    r = q - cv2.perspectiveTransform(p[:, None], H)[:, 0]
    fora = np.linalg.norm(r, axis=1) > 1.4
    # o bicho e o maior amontoado de pontos que nao seguem o chao
    m = np.zeros(G[0].shape, np.uint8)
    for x, y in q[fora]:
        cv2.circle(m, (int(x), int(y)), 26, 255, -1)
    n, rot, est, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        g = 1 + int(est[1:, 4].argmax())
        dele = np.array([rot[min(539, max(0, int(y))), min(959, max(0, int(x)))] == g for x, y in q]) & fora
    else:
        dele = np.zeros(len(q), bool)
    cam = cv2.perspectiveTransform(np.float32([[[480, 270]]]), H)[0, 0] - [480, 270]
    v = np.median(r[dele], 0) if dele.sum() >= 8 else np.zeros(2)
    c = np.median(q[dele], 0) if dele.sum() >= 8 else np.zeros(2)
    L.append((t[k], *(2 * v * fps), dele.sum(), *(2 * c), *(2 * cam * fps)))
L = np.array(L)
np.savetxt(f'{C.SAIDA}/mapa_{nome}.csv', L, fmt='%.3f', delimiter=',', header='t,vx,vy,pontos,cx,cy,camx,camy (pixels de 1920 por segundo)')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
v = np.hypot(L[:, 1], L[:, 2])
passo = 38.0
linhas = int(np.ceil((t1 - t0) / passo))
fg, ax = plt.subplots(linhas, 1, figsize=(20, 3.4 * linhas), squeeze=False)
for i in range(linhas):
    a = ax[i, 0]
    s = (L[:, 0] >= t0 + i * passo) & (L[:, 0] < t0 + (i + 1) * passo)
    a.plot(L[s, 0], L[s, 1], lw=1.2, label='bicho, para a direita da imagem (+)')
    a.plot(L[s, 0], L[s, 2], lw=1.2, label='bicho, para baixo (+)')
    a.fill_between(L[s, 0], 0, v[s], alpha=0.15)
    a.set_xlim(t0 + i * passo, t0 + (i + 1) * passo)
    a.set_ylim(-1500, 1500)
    a.set_xticks(np.arange(t0 + i * passo, t0 + (i + 1) * passo, 1.0))
    a.grid(True, alpha=0.4)
ax[0, 0].legend(loc='upper right')
fg.tight_layout()
fg.savefig(f'{C.SAIDA}/mapa_{nome}.png', dpi=72)
