# vsrpp.py: BasicVSR++ (Chan e outros, pesos do mmagic, Apache 2.0) escrito só com torch e torchvision. Aumenta 4 vezes usando os quadros vizinhos
import torch, torch.nn as nn, torch.nn.functional as F
from torchvision.ops import deform_conv2d
def leva(x, f): H, W = x.shape[2:]; y, xx = torch.meshgrid(torch.arange(H), torch.arange(W), indexing='ij'); g = torch.stack((xx, y), 2).type_as(x) + f; g = torch.stack((2 * g[..., 0] / max(W - 1, 1) - 1, 2 * g[..., 1] / max(H - 1, 1) - 1), 3); return F.grid_sample(x, g, mode='bilinear', padding_mode=leva.borda, align_corners=True)
leva.borda = 'zeros'
class Res(nn.Module):
    def __init__(s, n=64): super().__init__(); s.conv1 = nn.Conv2d(n, n, 3, 1, 1); s.conv2 = nn.Conv2d(n, n, 3, 1, 1)
    def forward(s, x): return x + s.conv2(F.relu(s.conv1(x)))
class Blocos(nn.Module):
    def __init__(s, e, n=64, b=5): super().__init__(); s.main = nn.Sequential(nn.Conv2d(e, n, 3, 1, 1), nn.LeakyReLU(.1), nn.Sequential(*[Res(n) for _ in range(b)]))
    def forward(s, x): return s.main(x)
class Cv(nn.Module):
    def __init__(s, a, b, r): super().__init__(); s.conv = nn.Conv2d(a, b, 7, 1, 3); s.r = r
    def forward(s, x): x = s.conv(x); return F.relu(x) if s.r else x
class Nivel(nn.Module):
    def __init__(s): super().__init__(); s.basic_module = nn.Sequential(Cv(8, 32, 1), Cv(32, 64, 1), Cv(64, 32, 1), Cv(32, 16, 1), Cv(16, 2, 0))
    def forward(s, x): return s.basic_module(x)
class Spy(nn.Module):
    def __init__(s): super().__init__(); s.basic_module = nn.ModuleList([Nivel() for _ in range(6)]); s.register_buffer('mean', torch.tensor([.485, .456, .406]).view(1, 3, 1, 1)); s.register_buffer('std', torch.tensor([.229, .224, .225]).view(1, 3, 1, 1))
    def forward(s, a, b):
        h, w = a.shape[2:]; W, H = (w + 31) // 32 * 32, (h + 31) // 32 * 32; A, B = ([(F.interpolate(x, (H, W), mode='bilinear', align_corners=False) - s.mean) / s.std] for x in (a, b))
        for _ in range(5): A.append(F.avg_pool2d(A[-1], 2, 2, count_include_pad=False)); B.append(F.avg_pool2d(B[-1], 2, 2, count_include_pad=False))
        A, B = A[::-1], B[::-1]; f = a.new_zeros(a.shape[0], 2, H // 32, W // 32); leva.borda = 'border'
        for i in range(6): u = f if i == 0 else F.interpolate(f, scale_factor=2, mode='bilinear', align_corners=True) * 2; f = u + s.basic_module[i](torch.cat((A[i], leva(B[i], u.permute(0, 2, 3, 1)), u), 1))
        leva.borda = 'zeros'; f = F.interpolate(f, (h, w), mode='bilinear', align_corners=False); return torch.stack((f[:, 0] * w / W, f[:, 1] * h / H), 1)
class Alinha(nn.Module):
    def __init__(s, n=64): super().__init__(); s.weight = nn.Parameter(torch.zeros(n, 2 * n // 16 * 16 // 1 // 1, 3, 3)); s.bias = nn.Parameter(torch.zeros(n)); s.conv_offset = nn.Sequential(nn.Conv2d(3 * n + 4, n, 3, 1, 1), nn.LeakyReLU(.1), nn.Conv2d(n, n, 3, 1, 1), nn.LeakyReLU(.1), nn.Conv2d(n, n, 3, 1, 1), nn.LeakyReLU(.1), nn.Conv2d(n, 27 * 16, 3, 1, 1))
    def forward(s, x, e, f1, f2): o = s.conv_offset(torch.cat((e, f1, f2), 1)); a, b, m = o.chunk(3, 1); d = 10 * torch.tanh(torch.cat((a, b), 1)); p, q = d.chunk(2, 1); p = p + f1.flip(1).repeat(1, p.shape[1] // 2, 1, 1); q = q + f2.flip(1).repeat(1, q.shape[1] // 2, 1, 1); return deform_conv2d(x, torch.cat((p, q), 1), s.weight, s.bias, 1, 1, 1, torch.sigmoid(m))
class Sobe(nn.Module):
    def __init__(s, n=64): super().__init__(); s.upsample_conv = nn.Conv2d(n, n * 4, 3, 1, 1)
    def forward(s, x): return F.pixel_shuffle(s.upsample_conv(x), 2)
class VSRpp(nn.Module):
    def __init__(s, n=64): super().__init__(); s.spynet = Spy(); s.feat_extract = Blocos(3, n, 5); M = ['backward_1', 'forward_1', 'backward_2', 'forward_2']; s.deform_align = nn.ModuleDict({m: Alinha(n) for m in M}); s.backbone = nn.ModuleDict({m: Blocos((2 + i) * n, n, 7) for i, m in enumerate(M)}); s.reconstruction = Blocos(5 * n, n, 5); s.upsample1, s.upsample2 = Sobe(n), Sobe(n); s.conv_hr = nn.Conv2d(n, 64, 3, 1, 1); s.conv_last = nn.Conv2d(64, 3, 3, 1, 1); s.M, s.n = M, n
    def anda(s, T, fl, m):
        N = len(T['spatial']); idx = list(range(N)); fi = idx; volta = m.startswith('back')
        if volta: idx = idx[::-1]
        p = T['spatial'][0].new_zeros(T['spatial'][0].shape[0], s.n, *T['spatial'][0].shape[2:]); S = []
        for i, k in enumerate(idx):
            e = T['spatial'][k]
            if i > 0:
                f1 = fl[k] if volta else fl[k - 1]; c1 = leva(p, f1.permute(0, 2, 3, 1)); p2, f2, c2 = torch.zeros_like(p), torch.zeros_like(f1), torch.zeros_like(c1)
                if i > 1: p2 = S[-2]; f2 = fl[k + 1] if volta else fl[k - 2]; f2 = f1 + leva(f2, f1.permute(0, 2, 3, 1)); c2 = leva(p2, f2.permute(0, 2, 3, 1))
                p = s.deform_align[m](torch.cat((p, p2), 1), torch.cat((c1, e, c2), 1), f1, f2)
            p = p + s.backbone[m](torch.cat([e] + [T[x][k] for x in T if x not in ('spatial', m)] + [p], 1)); S.append(p)
        T[m] = S[::-1] if volta else S
    def forward(s, L):
        b, N, c, h, w = L.shape; T = {'spatial': [s.feat_extract(L[:, i]) for i in range(N)]}; ida = [s.spynet(L[:, i + 1], L[:, i]) for i in range(N - 1)]; vem = [s.spynet(L[:, i], L[:, i + 1]) for i in range(N - 1)]
        for m in s.M: s.anda(T, vem if m.startswith('back') else ida, m)
        R = []
        for i in range(N): x = s.reconstruction(torch.cat([T[k][i] for k in ['spatial'] + s.M], 1)); a = lambda v: F.leaky_relu(v, .1); x = a(s.upsample1(x)); x = a(s.upsample2(x)); x = s.conv_last(a(s.conv_hr(x))); R.append(x + F.interpolate(L[:, i], scale_factor=4, mode='bilinear', align_corners=False))
        return torch.stack(R, 1)
def abre(p): d = torch.load(p, map_location='cpu', weights_only=True); d = d.get('state_dict', d); d = {k.replace('generator.', '', 1): v for k, v in d.items() if k.startswith('generator.')} or d; m = VSRpp(); f = m.load_state_dict(d, strict=False); print('VSR++ faltando', f.missing_keys[:4], 'sobrando', f.unexpected_keys[:4], flush=True); return m.eval()
