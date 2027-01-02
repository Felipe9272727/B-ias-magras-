# comum.py: o que os medidores usam. Tudo na imagem pronta (0 a 1, como vai para o vídeo), só com numpy e PIL
import glob, json, os
import numpy as np
from PIL import Image
def le(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255
def grava(p, a): os.makedirs(os.path.dirname(p), exist_ok=True); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p, compress_level=3)
def pasta(d): return {int(os.path.basename(p)[1:6]): p for p in sorted(glob.glob(d + '/q*.png'))}
LUMA = np.array([.299, .587, .114], np.float32)
def cinza(a): return a @ LUMA


def nucleo(s, r=None): r = r or int(3 * s + .5); x = np.arange(-r, r + 1); k = np.exp(-.5 * (x / s) ** 2); return (k / k.sum()).astype(np.float32)
def borra(a, s):
    """desfoque gaussiano separável; aceita imagem cinza ou de cor"""
    k = nucleo(s); r = len(k) // 2
    for e in (0, 1):
        b = np.pad(a, [(r, r) if i == e else (0, 0) for i in range(a.ndim)], mode='reflect'); o = np.zeros_like(a)
        for i, v in enumerate(k): o += v * np.take(b, np.arange(i, i + a.shape[e]), axis=e)
        a = o
    return a


def ssim(x, y):
    c1, c2 = .01 ** 2, .03 ** 2; mx, my = borra(x, 1.5), borra(y, 1.5); sx, sy, sxy = borra(x * x, 1.5) - mx * mx, borra(y * y, 1.5) - my * my, borra(x * y, 1.5) - mx * my
    return ((2 * mx * my + c1) * (2 * sxy + c2)) / ((mx * mx + my * my + c1) * (sx + sy + c2))


def fino(g): return g - borra(g, 1.)                          # só o detalhe de 1 a 3 pixels: grão de areia, pelo, espuma
def engorda(m, r):
    """aumenta a máscara em r pixels para todo lado"""
    if r <= 0: return m
    c = np.pad(m.astype(np.int32), r).cumsum(0).cumsum(1); c = np.pad(c, ((1, 0), (1, 0))); n = 2 * r + 1; return c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n] > 0


def cub(t, a=-.5): t = np.abs(t); return np.where(t < 1, (a + 2) * t ** 3 - (a + 3) * t ** 2 + 1, np.where(t < 2, a * t ** 3 - 5 * a * t ** 2 + 8 * a * t - 4 * a, 0)).astype(np.float32)
def lanc(t, n=3): t = np.abs(t) + 1e-9; return np.where(t < n, np.sinc(t) * np.sinc(t / n), 0).astype(np.float32)
def busca(a, x, y, nucleo=lanc, n=3):
    """valor da imagem a nos pontos (x, y) em pixels (centro do pixel = inteiro), com núcleo Lanczos de 6x6; fora da imagem repete a borda"""
    H, W = a.shape[:2]; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); I = range(1 - n, n + 1); wx, wy = [nucleo(x - x0 - i) for i in I], [nucleo(y - y0 - i) for i in I]; o = np.zeros(x.shape + a.shape[2:], np.float32); soma = np.zeros(x.shape, np.float32)
    for j, v in zip(I, wy):
        yy = np.clip(y0 + j, 0, H - 1)
        for i, u in zip(I, wx): w = u * v; soma += w; o += (w[..., None] if a.ndim == 3 else w) * a[yy, np.clip(x0 + i, 0, W - 1)]
    return o / (soma[..., None] if a.ndim == 3 else soma)


def espalha(v, z, dx, dy, tol=.004):
    """leva cada pixel da origem para onde o vetor manda, com a frente tapando o fundo. Devolve, em cada pixel do destino, de onde ele veio (deslocamento), a profundidade e se alguém chegou lá"""
    H, W = z.shape; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); tx, ty = X + dx, Y + dy; x0, y0 = np.floor(tx).astype(int), np.floor(ty).astype(int); perto = np.full(H * W, np.inf, np.float32); C = []
    for j in (0, 1):
        for i in (0, 1):
            xi, yi = x0 + i, y0 + j; w = (1 - np.abs(tx - xi)) * (1 - np.abs(ty - yi)); ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H) & (w > .02); k = (yi * W + xi)[ok]; C.append((k, w[ok], ok)); np.minimum.at(perto, k, z[ok])
    s, a, b, c = (np.zeros(H * W, np.float64) for _ in range(4))
    for k, w, ok in C:
        zz = z[ok]; f = zz <= perto[k] * (1 + tol) + 1e-5; k, w, zz = k[f], w[f], zz[f]; s += np.bincount(k, w, H * W); a += np.bincount(k, w * dx[ok][f], H * W); b += np.bincount(k, w * dy[ok][f], H * W); c += np.bincount(k, w * zz, H * W)
    ok = s > .25; s = np.maximum(s, 1e-6); return (a / s).reshape(H, W).astype(np.float32), (b / s).reshape(H, W).astype(np.float32), (c / s).reshape(H, W).astype(np.float32), ok.reshape(H, W)
