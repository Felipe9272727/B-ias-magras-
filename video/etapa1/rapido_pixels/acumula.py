# acumula.py <pasta com guia/ e cam*.json> <pasta de quadros com poucas amostras> <saida> [raio=4]      cada quadro é renderizado em 1080 linhas com poucas amostras e pega emprestado dos vizinhos o que não mudou:
# a profundidade do próprio quadro diz onde cada ponto parado estava nos vizinhos. Bicho, trouxa e areia que anda não pegam nada; sombra que andou é recusada porque o tom de perto não bate
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C, mascara as M
D, ent, sai, R = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 4; Q = C.pasta(ent); K = sorted(Q); os.makedirs(sai, exist_ok=True)
def cam(k): d = json.load(open(f'{D}/cam{k:05d}.json')); return M.Camera(d['pos'], d['giro'], d['mm'], d['sensor'], d['janela'])
cams = {k: cam(k) for k in K}; G = {k: dict(np.load(f'{D}/guia/g{k:05d}.npz')) for k in K}; I = {k: C.le(Q[k]) for k in K}; H, W = I[K[0]].shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(float); tt, n = [], []
def parado(k):
    dele = C.engorda(np.isin(G[k]['quem'], (1, 2)), 5)
    if k + 1 in cams: x, y, _ = cams[k + 1].tela(cams[k].mundo(X, Y, np.minimum(G[k]['z'], 1e4).astype(float))); v = G[k]['vai']; dele |= C.engorda((np.hypot(v[..., 0] - (x - X), v[..., 1] - (y - Y)) > .35) & (G[k]['quem'] != 1), 3)
    return ~dele
P = {k: parado(k) for k in K}; L = {k: C.borra(I[k], 2.5) for k in K}
for m in K:
    t0 = time.time(); z = np.minimum(G[m]['z'], 1e4).astype(float); mundo = cams[m].mundo(X, Y, z); s = I[m].copy(); w = np.ones((H, W), np.float32)
    for t in range(m - R, m + R + 1):
        if t == m or t not in I: continue
        x, y, d = cams[t].tela(mundo); dentro = (x > 1) & (x < W - 2) & (y > 1) & (y < H - 2); i, j = np.clip(np.round(x).astype(int), 0, W - 1), np.clip(np.round(y).astype(int), 0, H - 1); xs, ys = x.astype(np.float32), y.astype(np.float32); v = C.busca(I[t], xs, ys); tom = np.abs(L[t][j, i] - L[m]).max(-1)
        ok = (dentro & P[m] & P[t][j, i] & (np.abs(np.minimum(G[t]['z'], 1e4)[j, i] - d) < .02 * d + .0015)) * np.exp(-(tom / .03) ** 2).astype(np.float32); s += v * ok[..., None]; w += ok
    C.grava(f'{sai}/q{m:05d}.png', s / w[..., None]); tt.append(time.time() - t0); n.append(float(w.mean()))
json.dump(dict(metodo='acumula', segundos_por_quadro=round(float(np.mean(tt)), 2)), open(sai + '/tempo.json', 'w')); print('ACUMULA', sai, 'raio', R, 'media de %.1f quadros somados por ponto' % np.mean(n), '%.1f s cada no processador' % np.mean(tt), flush=True)
