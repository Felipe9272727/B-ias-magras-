# tocha.py: as contas de levar imagem de uma câmera para outra, em torch: servem na placa (centésimos de segundo por quadro) e no processador
import json, os, sys
import numpy as np, torch
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C, mascara as M
d = 'cuda' if torch.cuda.is_available() else 'cpu'; torch.set_grad_enabled(False); t64 = lambda a: torch.tensor(np.asarray(a), device=d, dtype=torch.float64)
def abre(p): return torch.from_numpy(C.le(p).copy()).to(d).permute(2, 0, 1)
def grava(p, r): Image.fromarray((r.clamp(0, 1) * 255 + .5).byte().permute(1, 2, 0).cpu().numpy()).save(p, compress_level=2)
def cam(D, k): c = json.load(open(f'{D}/cam{k:05d}.json')); return M.Camera(c['pos'], c['giro'], c['mm'], c['sensor'], c['janela'])
def borra(m, r=3): k = 2 * r + 1; return torch.nn.functional.avg_pool2d(m[None, None].float(), k, 1, r, count_include_pad=False)[0, 0]
def engorda(m, r): return torch.nn.functional.max_pool2d(m[None, None].float(), 2 * r + 1, 1, r)[0, 0] > 0
def leva(A, x, y, n=3):
    """a imagem (3, h, w) nos pontos x, y com Lanczos de 6 por 6"""
    h, w = A.shape[1:]; H, W = x.shape; F = A.reshape(3, -1); x0, y0 = x.floor(), y.floor(); p = lambda t: torch.where(t.abs() < n, torch.sinc(t) * torch.sinc(t / n), torch.zeros_like(t)); I = range(1 - n, n + 1); wx, wy = [p(x - x0 - i) for i in I], [p(y - y0 - i) for i in I]; s = sum(wx) * sum(wy); r = torch.zeros(3, H, W, device=d)
    for j, v in zip(I, wy):
        yy = (y0 + j).clamp(0, h - 1).long() * w
        for i, u in zip(I, wx): r += F[:, (yy + (x0 + i).clamp(0, w - 1).long()).reshape(-1)].reshape(3, H, W) * (u * v)
    return r / s
def projeta(z, ca, cm):
    """onde cada ponto visto por ca (com profundidade z) cai na tela de cm"""
    H, W = z.shape; Y, X = torch.meshgrid(torch.arange(H, device=d, dtype=torch.float64), torch.arange(W, device=d, dtype=torch.float64), indexing='ij'); z = z.clamp(max=1e4).double(); P = torch.stack([(X + .5 + ca.J[0] - 960) / ca.F * z, -(Y + .5 + ca.J[1] - 540) / ca.F * z, -z], -1) @ t64(ca.R).T + t64(ca.p); q = (P - t64(cm.p)) @ t64(cm.R); e = (-q[..., 2]).clamp(min=1e-3); return 960 + cm.F * q[..., 0] / e - cm.J[0] - .5, 540 - cm.F * q[..., 1] / e - cm.J[1] - .5, e, X, Y
def traz(A, z, marca, ca, cm):
    """a imagem de ca vista de cm: espalha a profundidade (a frente tapa o fundo), acha de onde vem cada pixel e busca com Lanczos. Devolve imagem, onde valeu e a marca (ex.: água) levada junto"""
    x, y, e, X, Y = projeta(z, ca, cm); H, W = z.shape; x0, y0 = x.floor(), y.floor(); perto = torch.full((H * W,), 1e9, device=d, dtype=torch.float64); L = []
    for j in (0, 1):
        for i in (0, 1): xi, yi = x0 + i, y0 + j; w = (1 - (x - xi).abs()) * (1 - (y - yi).abs()); ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H) & (w > .02); k = (yi * W + xi)[ok].long(); L.append((k, w[ok], ok)); perto.scatter_reduce_(0, k, e[ok], 'amin')
    s, sx, sy, sa = (torch.zeros(H * W, device=d, dtype=torch.float64) for _ in range(4))
    for k, w, ok in L:
        f = e[ok] <= perto[k] * 1.004 + 1e-5; k, w = k[f], w[f]; s.index_add_(0, k, w); sx.index_add_(0, k, w * (X - x)[ok][f]); sy.index_add_(0, k, w * (Y - y)[ok][f]); sa.index_add_(0, k, w * marca[ok][f].double())
    v = (s > .25).reshape(H, W); s = s.clamp(min=1e-6); px, py = X + (sx / s).reshape(H, W), Y + (sy / s).reshape(H, W); v &= (px > 1) & (px < W - 2) & (py > 1) & (py < H - 2); return leva(A, px.float(), py.float()), v, (sa / s).reshape(H, W).float()
