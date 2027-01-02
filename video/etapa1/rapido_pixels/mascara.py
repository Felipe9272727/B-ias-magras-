# mascara.py: onde o quadro muda de verdade. Do contornos.npz (peças do bicho) e da câmera sai, por conta, a mancha do bicho e da sombra dele na tela; o resto é areia parada vista por uma câmera que anda
import numpy as np
from PIL import Image, ImageDraw
import comum as C
SOL = np.array((-.61813, -.61813, .485625))


class Camera:
    """câmera de um quadro: pos, giro (colunas = direita, cima, trás), F = distância focal em pixels de 1920"""
    def __init__(s, pos, giro, mm, sensor=24.89, janela=(0, 0, 1920, 1080)): s.p, s.R, s.F, s.J = np.array(pos, float), np.array(giro, float), 1920 * mm / sensor, janela
    @classmethod
    def mira(k, pos, alvo, mm, **o): p, a = np.array(pos, float), np.array(alvo, float); f = a - p; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1.)); r /= np.linalg.norm(r); return k(p, np.stack([r, np.cross(r, f), -f], 1), mm, **o)
    def tela(s, P): q = (P - s.p) @ s.R; d = -q[..., 2]; d = np.where(d < 1e-3, 1e-3, d); return 960 + s.F * q[..., 0] / d - s.J[0] - .5, 540 - s.F * q[..., 1] / d - s.J[1] - .5, d
    def mundo(s, x, y, z): X, Y = (x + .5 + s.J[0] - 960) / s.F * z, -(y + .5 + s.J[1] - 540) / s.F * z; return s.p + np.stack([X, Y, -z], -1) @ s.R.T
    def chao(s, x, y, h=0.):
        """ponto da areia plana (altura h) visto em cada pixel"""
        X, Y = (x + .5 + s.J[0] - 960) / s.F, -(y + .5 + s.J[1] - 540) / s.F; d = np.stack([X, Y, -np.ones_like(X)], -1) @ s.R.T; k = (h - s.p[2]) / np.minimum(d[..., 2], -1e-4); return s.p + d * k[..., None]


def casca(x, y):
    """casca convexa (cadeia monótona)"""
    P = sorted(set(zip(x.tolist(), y.tolist())))
    if len(P) < 3: return P
    def meia(Q):
        h = []
        for p in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h
    return meia(P)[:-1] + meia(P[::-1])[:-1]


class Bicho:
    def __init__(s, arq): d = np.load(arq, allow_pickle=False); s.q = {int(v): i for i, v in enumerate(d['quadro'])}; s.M, s.n, s.nome = d['mundo'].astype(np.float64), d['quantos'], [str(v) for v in d['nome']]; s.P = np.split(d['ponto'].astype(np.float64), np.cumsum(s.n)[:-1]); s.cam, s.plano = d['camera'], [str(v) for v in d['plano']]
    def camera(s, k, **o): c = s.cam[s.q[k]]; return Camera.mira(c[:3], c[3:6], c[6], **o)
    def pontos(s, k, e=0.):
        """pontos de cada peça no quadro k + e (e fração do quadro, para o obturador)"""
        i = s.q[k]; j = min(max(i + (1 if e > 0 else -1), 0), len(s.M) - 1); w = abs(e); return [v @ M[:3, :3].T + M[:3, 3] for v, M in zip(s.P, s.M[i] * (1 - w) + s.M[j] * w)]
    def mancha(s, k, cam, W, H, folga=10, so=None, sombra=True):
        """máscara (H x W) do bicho e da sombra dele no quadro k, com o obturador aberto (um quarto de quadro para cada lado) e folga em pixels"""
        im = Image.new('1', (W, H)); D = ImageDraw.Draw(im); A = [s.pontos(k, e) for e in (-.27, 0., .27)]
        for j in range(len(s.P)):
            if so is not None and j not in so: continue
            X = np.concatenate([a[j] for a in A]); L = [X] + ([X - SOL * ((X[:, 2] - h) / SOL[2])[:, None] for h in (-.012, .012)] if sombra else [])
            for G in L[:1] + ([np.concatenate(L[1:])] if sombra else []):
                x, y, d = cam.tela(G); h = casca(np.clip(x, -4000, 6000), np.clip(y, -4000, 6000))
                if len(h) > 2: D.polygon(h, fill=1)
        return C.engorda(np.asarray(im), folga)


def leva(m, de, para, W, H):
    """leva uma máscara vista pela câmera `de` para a câmera `para`, pela areia plana"""
    if np.allclose(de.p, para.p, atol=1e-7) and np.allclose(de.R, para.R, atol=1e-7): return m
    Y, X = np.mgrid[0:H, 0:W].astype(float); x, y, d = de.tela(para.chao(X, Y)); i, j = np.round(x).astype(int), np.round(y).astype(int); ok = (i >= 0) & (i < W) & (j >= 0) & (j < H); return np.where(ok, m[np.clip(j, 0, H - 1), np.clip(i, 0, W - 1)], False)
def retangulos(m, n, lado=24):
    """cobre a máscara com até n retângulos (em blocos de `lado` pixels): junta os que custam menos juntar. Devolve a fração da tela coberta e os retângulos"""
    H, W = m.shape; b = np.add.reduceat(np.add.reduceat(m.astype(int), np.arange(0, H, lado), 0), np.arange(0, W, lado), 1) > 0; R = [(i, j, i + 1, j + 1) for j, i in zip(*np.nonzero(b))]; area = lambda r: (min(r[2] * lado, W) - r[0] * lado) * (min(r[3] * lado, H) - r[1] * lado); une = lambda p, q: (min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3]))
    L = []                                                            # começa por faixas: blocos vizinhos na mesma linha já entram juntos
    for j in sorted({r[1] for r in R}):
        I = sorted(r[0] for r in R if r[1] == j); a = I[0]
        for p, q in zip(I, I[1:] + [None]):
            if q != p + 1: L.append((a, j, p + 1, j + 1)); a = q
    while len(L) > n:
        k = min(((area(une(L[a], L[c])) - area(L[a]) - area(L[c]), a, c) for a in range(len(L)) for c in range(a)), key=lambda v: v[0]); u = une(L[k[1]], L[k[2]]); L = [r for i, r in enumerate(L) if i not in k[1:]] + [u]
    return sum(area(r) for r in L) / (W * H), [(r[0] * lado, r[1] * lado, min(r[2] * lado, W), min(r[3] * lado, H)) for r in L]


class Pequena(Camera):
    """a mesma câmera com a tela dividida por Z: para conta de mancha no quadro inteiro"""
    def __init__(s, c, Z): s.p, s.R, s.F, s.W, s.H = c.p, c.R, c.F / Z, 1920 // Z, 1080 // Z
    def tela(s, P): q = (P - s.p) @ s.R; d = -q[..., 2]; d = np.where(d < 1e-3, 1e-3, d); return s.W / 2 + s.F * q[..., 0] / d - .5, s.H / 2 - s.F * q[..., 1] / d - .5, d
    def chao(s, x, y, h=0.): d = np.stack([(x + .5 - s.W / 2) / s.F, -(y + .5 - s.H / 2) / s.F, -np.ones_like(x)], -1) @ s.R.T; k = (h - s.p[2]) / np.minimum(d[..., 2], -1e-4); return s.p + d * k[..., None]
def leva_chao(m, de, para, W, H, X, Y):
    """a mancha vista por uma câmera, levada pela areia plana para outra; ponto que a primeira não via conta como mudado"""
    if de is para: return m
    x, y, d = de.tela(para.chao(X, Y)); i, j = np.round(x).astype(int), np.round(y).astype(int); ok = (i >= 0) & (i < W) & (j >= 0) & (j < H); return np.where(ok, m[np.clip(j, 0, H - 1), np.clip(i, 0, W - 1)], True)
