# fundo.py <pasta com nativo/, guia/, cam*.json> <contornos.npz> <saida> <cada quantos quadros sai um inteiro>      reaproveita o fundo: de K em K um quadro inteiro; no meio só o bicho, a sombra e a areia que anda são renderizados, e o resto vem dos dois quadros inteiros vizinhos, levados pela profundidade
# aqui a parte "renderizada" é recortada do nativo que já existe: a conta de pixels diz quanto teria custado
import glob, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C, mascara as M
D, arq, sai, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); Q = C.pasta(D + '/nativo'); K = sorted(Q); os.makedirs(sai, exist_ok=True); B = M.Bicho(arq) if os.path.exists(arq) else None; H, W = C.le(Q[K[0]]).shape[:2]
def cam(k): d = json.load(open(f'{D}/cam{k:05d}.json')); return M.Camera(d['pos'], d['giro'], d['mm'], d['sensor'], d['janela'])
cams = {k: cam(k) for k in K}; G = {k: dict(np.load(f'{D}/guia/g{k:05d}.npz')) for k in K}; I = {k: C.le(Q[k]) for k in K}; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); t0 = time.time()


def fluxo(a, m):
    """para onde a areia parada vista em a vai em m, só pela câmera"""
    z = np.minimum(G[a]['z'], 1e4); x, y, d = cams[m].tela(cams[a].mundo(X.astype(float), Y.astype(float), z.astype(float))); return (x - X).astype(np.float32), (y - Y).astype(np.float32), z
def anda(k):
    """areia que anda sozinha (puxada, pingo) e água: o vetor do Blender difere do da câmera, ou é mar"""
    if k + 1 not in cams: return np.zeros((H, W), bool)
    dx, dy, _ = fluxo(k, k + 1); v = G[k]['vai']; return C.engorda(G[k]['quem'] == 2, 8) | C.engorda(G[k]['quem'] == 4, 6) | C.engorda((np.hypot(v[..., 0] - dx, v[..., 1] - dy) > .35) & (G[k]['quem'] != 1), 4)
O = {k: (B.mancha(k, cams[k], W, H) if B else C.engorda(G[k]['quem'] == 1, 8)) | anda(k) for k in K}; custo = []; inventados = []
for a in K[::N]:
    b = a + N; C.grava(f'{sai}/q{a:05d}.png', I[a])
    if b not in I: break
    for m in range(a + 1, b):
        muda = lambda p, q: np.any([M.leva(O[t], cams[t], cams[m], W, H) for t in range(min(p, q), max(p, q) + 1)], 0); ma, mb = muda(a, m), muda(m, b); L = []
        for k, mud in ((a, ma), (b, mb)): dx, dy, z = fluxo(k, m); ex, ey, zz, ok = C.espalha(None, z, dx, dy); x, y = X - ex, Y - ey; L.append((C.busca(I[k], x, y), ok & ~mud & (x > 1) & (x < W - 2) & (y > 1) & (y < H - 2)))
        s = (m - a) / N; wa, wb = C.borra(L[0][1] * np.float32(1 - s), 1.), C.borra(L[1][1] * np.float32(s), 1.); falta = ~(L[0][1] | L[1][1]) | O[m]; r = (L[0][0] * wa[..., None] + L[1][0] * wb[..., None]) / np.maximum(wa + wb, 1e-4)[..., None]
        novo = C.engorda(falta, 6); e = C.borra(C.engorda(falta, 2).astype(np.float32), 1.5)[..., None]; r = r * (1 - e) + I[m] * e; C.grava(f'{sai}/q{m:05d}.png', r); inventados.append(m); custo.append([novo.mean()] + [M.retangulos(novo, n)[0] for n in (1, 2, 4)])
c = np.mean(custo, 0); t = {n: float(1 / N + (1 - 1 / N) * v) for n, v in zip(('mascara', 'um_retangulo', 'dois', 'quatro'), c)}; json.dump(dict(metodo=f'fundo{N}', inventados=inventados, segundos_por_quadro=round((time.time() - t0) / max(len(inventados), 1), 2), pixels=t), open(sai + '/tempo.json', 'w')); print('FUNDO a cada', N, 'quadros: pixels renderizados, contando os inteiros:', {k: round(v, 3) for k, v in t.items()}, flush=True)
