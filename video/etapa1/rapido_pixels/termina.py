# termina.py <pasta de quadros q00001.png...> [linhas=1080] [rede=<pesos do spandrel>]      fecha os buracos da sequência: para cada quadro que falta entre dois renderizados, a RIFE 4.26 (MIT) acha o movimento e a imagem é levada com Lanczos (a RIFE sozinha leva com bilinear e a areia amolece). Serve na placa e no processador
#   o passo pode ser qualquer um (o plano sai do pula.py); com rede=... também amplia para `linhas`. Precisa de RIFE=<pasta do Practical-RIFE com train_log> no ambiente (prepara.sh: pesos_interpola)
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, torch
from PIL import Image
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.environ['RIFE']]; import comum as C
from train_log.IFNet_HDv3 import IFNet
d = 'cuda' if torch.cuda.is_available() else 'cpu'; torch.set_grad_enabled(False); D = sys.argv[1]; o = dict(a.split('=', 1) for a in sys.argv[2:]); net = IFNet().eval().to(d); net.load_state_dict({k.replace('module.', ''): v for k, v in torch.load(os.environ['RIFE'] + '/train_log/flownet.pkl', map_location=d, weights_only=True).items()}, strict=False)
def abre(p): return torch.from_numpy(C.le(p).copy()).to(d).permute(2, 0, 1)[None]
def leva(img, fx, fy, n=3):
    """a imagem nos pontos x + fx, y + fy com Lanczos de 6 por 6"""
    H, W = fx.shape; y, x = torch.meshgrid(torch.arange(H, device=d, dtype=torch.float32), torch.arange(W, device=d, dtype=torch.float32), indexing='ij'); x, y = x + fx, y + fy; x0, y0 = x.floor(), y.floor(); A = img[0].reshape(3, -1); h, w = img.shape[2:]
    def peso(t): t = t.abs() + 1e-6; return torch.where(t < n, torch.sinc(t) * torch.sinc(t / n), torch.zeros_like(t))
    I = range(1 - n, n + 1); wx, wy = [peso(x - x0 - i) for i in I], [peso(y - y0 - i) for i in I]; s = sum(wx) * sum(wy); r = torch.zeros(3, H, W, device=d)
    for j, v in zip(I, wy):
        yy = (y0 + j).clamp(0, h - 1).long() * w
        for i, u in zip(I, wx): r += A[:, (yy + (x0 + i).clamp(0, w - 1).long()).reshape(-1)].reshape(3, H, W) * (u * v)
    return r / s
def meio(a, b, t):
    h, w = a.shape[2:]; P = lambda x: torch.nn.functional.pad(x, (0, -w % 128, 0, -h % 128), mode='replicate'); f, m, _ = net(torch.cat((P(a), P(b)), 1), t, [16, 8, 4, 2, 1]); f = f[-1][0, :, :h, :w].float(); m = torch.sigmoid(m[0, 0, :h, :w].float()); return leva(a, f[0], f[1]) * m + leva(b, f[2], f[3]) * (1 - m)
def grava(p, r): Image.fromarray((r.clamp(0, 1) * 255 + .5).byte().permute(1, 2, 0).cpu().numpy()).save(p, compress_level=2)
Q = C.pasta(D); K = sorted(Q); fila = ThreadPoolExecutor(3); t0 = time.time(); n = 0
for a, b in zip(K, K[1:]):
    if b - a < 2: continue
    A, B = abre(Q[a]), abre(Q[b])
    for m in range(a + 1, b): fila.submit(grava, f'{D}/q{m:05d}.png', meio(A, B, (m - a) / (b - a))); n += 1
fila.shutdown(); print('TERMINA', n, 'quadros inventados em', d, '%.2f s cada' % ((time.time() - t0) / max(n, 1)), flush=True)
if o.get('rede'):
    from spandrel import ModelLoader; r = ModelLoader(device=d).load_from_file(o['rede']).eval(); L = int(o.get('linhas', 1080)); os.makedirs(D + '/ampliado', exist_ok=True); fila = ThreadPoolExecutor(3); t0 = time.time(); Q = C.pasta(D)
    for k in sorted(Q): x = r(abre(Q[k])); x = torch.nn.functional.interpolate(x, (L, L * 16 // 9), mode='bicubic', antialias=True, align_corners=False) if x.shape[2] != L else x; fila.submit(grava, f'{D}/ampliado/q{k:05d}.png', x[0])
    fila.shutdown(); print('AMPLIA', len(Q), '%.2f s cada' % ((time.time() - t0) / len(Q)), flush=True)
