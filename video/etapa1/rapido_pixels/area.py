# area.py <contornos.npz> [passo=2] [planos=P1,P2,P3,P4]      quanto da tela muda de verdade em cada plano: a mancha do bicho com a sombra, e quantos pixels sobram para renderizar quando o fundo vem dos quadros inteiros vizinhos (de K em K). Só conta, nada de render
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C, mascara as M
B = M.Bicho(sys.argv[1]); passo = int(sys.argv[2]) if len(sys.argv) > 2 else 2; so = sys.argv[3].split(',') if len(sys.argv) > 3 else ['P1', 'P2', 'P3', 'P4']; Z = 6; W, H = 1920 // Z, 1080 // Z; R = {}
class Pequena(M.Camera):
    """a mesma câmera com a tela dividida por Z"""
    def __init__(s, c): s.p, s.R, s.F, s.J = c.p, c.R, c.F / Z, (0, 0, W, H)
    def tela(s, P): q = (P - s.p) @ s.R; d = -q[..., 2]; d = np.where(d < 1e-3, 1e-3, d); return W / 2 + s.F * q[..., 0] / d - .5, H / 2 - s.F * q[..., 1] / d - .5, d
    def chao(s, x, y, h=0.): d = np.stack([(x + .5 - W / 2) / s.F, -(y + .5 - H / 2) / s.F, -np.ones_like(x)], -1) @ s.R.T; k = (h - s.p[2]) / np.minimum(d[..., 2], -1e-4); return s.p + d * k[..., None]
Y, X = np.mgrid[0:H, 0:W].astype(float)
def leva(m, de, para):
    """a mancha vista por uma câmera, levada pela areia para outra; fora da tela de origem = não foi visto"""
    x, y, d = de.tela(para.chao(X, Y)); i, j = np.round(x).astype(int), np.round(y).astype(int); ok = (i >= 0) & (i < W) & (j >= 0) & (j < H); return np.where(ok, m[np.clip(j, 0, H - 1), np.clip(i, 0, W - 1)], True)
for pl in so:
    Q = [k for k, p in zip(sorted(B.q), B.plano) if p == pl][::passo]; cam = {k: Pequena(B.camera(k)) for k in Q}; S = {k: B.mancha(k, cam[k], W, H, folga=2) for k in Q}; cheia = np.mean([S[k].mean() for k in Q]); caixa = np.mean([(np.ptp(np.nonzero(S[k])[1]) + 1) * (np.ptp(np.nonzero(S[k])[0]) + 1) / (W * H) if S[k].any() else 0 for k in Q]); R[pl] = dict(mancha=round(float(cheia), 3), caixa=round(float(caixa), 3)); print(pl, len(Q), 'quadros  bicho + sombra: %.0f%% da tela; numa caixa so: %.0f%%' % (100 * cheia, 100 * caixa), flush=True)
    for K in (4, 8, 16, 32):
        n = K // passo; L = []
        for a in range(0, len(Q) - n, max(n, len(Q) // 6)):
            for m in range(1, n, max(1, n // 4)):
                fora = []
                for lado in (range(0, m + 1), range(m, n + 1)): fora.append(np.any([leva(S[Q[a + t]], cam[Q[a + t]], cam[Q[a + m]]) for t in lado], 0))
                f = C.engorda(S[Q[a + m]] | fora[0] & fora[1], 1); L.append([f.mean()] + [M.retangulos(f, r, 4)[0] for r in (1, 2, 4)])
        if L: v = np.mean(L, 0); t = 1 / K + (1 - 1 / K) * v; R[pl][f'de_{K}'] = [round(float(x), 3) for x in t]; print(pl, f'um inteiro a cada {K:2d}: pixels por quadro, em media: mascara exata %.0f%%, 1 retangulo %.0f%%, 2 retangulos %.0f%%, 4 retangulos %.0f%%' % tuple(100 * t), flush=True)
json.dump(R, open(os.path.join(os.environ.get('SAIDA', '.'), 'area.json'), 'w'), indent=1)
