"""python3 comum: põe régua nas fotos ortogonais e desenha os cortes. grade.py <pasta>"""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
for v in json.load(open(f'{D}/vistas.json')):
    if not v['nome'].startswith(('frente_cor', 'boca_cor', 'boca_barro', 'frente_barro', 'bocabaixo')): continue
    im = Image.open(f"{D}/{v['nome']}.jpg").convert('RGB'); d = ImageDraw.Draw(im, 'RGBA'); W, H = im.size; e = W / v['largura']; a = np.array(v['alvo']); p = .1 if v['largura'] < 2 else .2
    ux, uy = float(np.dot(a, v['x'])), float(np.dot(a, v['y']))   # coordenada da imagem: x do olhar e y do olhar
    for k in range(-60, 61):
        g = k * p; X = W / 2 + (g - ux) * e; Y = H / 2 - (g - uy) * e; c = (255, 255, 0, 70 if k % 5 else 150)
        if 0 <= X < W: d.line((X, 0, X, H), fill=c); d.text((X + 2, 2), f'{g:.1f}', fill=(255, 255, 0), font=F)
        if 0 <= Y < H: d.line((0, Y, W, Y), fill=c); d.text((2, Y + 2), f'{g:.1f}', fill=(0, 255, 255), font=F)
    im.save(f"{D}/regua_{v['nome']}.jpg", quality=88)
S = np.load(f'{D}/cortes.npz'); L = list(S.keys()); W, H = 2000, 1500; im = Image.new('RGB', (W, H), (18, 18, 18)); d = ImageDraw.Draw(im)
for i, k in enumerate(L[:11]):
    s = S[k]; cx, cy = (i % 4) * 500, (i // 4) * 500; lo, hi = s.reshape(-1, 2).min(0), s.reshape(-1, 2).max(0); e = 480 / max(hi - lo)
    for a, b in s: d.line((cx + 10 + (a[0] - lo[0]) * e, cy + 490 - (a[1] - lo[1]) * e, cx + 10 + (b[0] - lo[0]) * e, cy + 490 - (b[1] - lo[1]) * e), fill=(120, 220, 255))
    d.text((cx + 8, cy + 6), f'x={k} y {lo[0]:.2f}..{hi[0]:.2f} z {lo[1]:.2f}..{hi[1]:.2f}', fill=(255, 255, 0), font=F)
im.save(f'{D}/cortes.jpg', quality=88)
