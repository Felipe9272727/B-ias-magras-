"""tira de 24 quadros espalhados, recorte ampliado de 12 quadros seguidos e quimografo de tres linhas da imagem.  uso: python3 tira.py <pasta dos quadros> <saida sem extensao> <qps> [x0 y0 largura do recorte, de 0 a 1]"""
import glob, sys
import numpy as np
from PIL import Image, ImageDraw
F = sorted(glob.glob(sys.argv[1] + '/*.jpg')); S, qps = sys.argv[2], float(sys.argv[3]); R = [float(v) for v in sys.argv[4:7]] or [.25, .55, .30]; n = len(F); K = [round(k) for k in np.linspace(0, n - 1, min(24, n))]; w = 480; L = []
for k in K: im = Image.open(F[k]).convert('RGB'); im = im.resize((w, w * im.size[1] // im.size[0]), Image.LANCZOS); ImageDraw.Draw(im).text((4, 2), f'{k / qps:.2f} s', fill=(255, 230, 60)); L.append(im)
h = L[0].size[1]; T = Image.new('RGB', (4 * w, h * -(-len(L) // 4))); [T.paste(im, (i % 4 * w, i // 4 * h)) for i, im in enumerate(L)]; T.save(S + '_tira.jpg', quality=86)
m = n // 2; G = []
for k in range(max(0, m - 6), min(n, m + 6)): im = Image.open(F[k]).convert('RGB'); W, H = im.size; c = im.crop((int(R[0] * W), int(R[1] * H), int((R[0] + R[2]) * W), int(R[1] * H + R[2] * W * 9 / 16))).resize((w, w * 9 // 16), Image.LANCZOS); ImageDraw.Draw(c).text((4, 2), f'quadro {k}', fill=(255, 230, 60)); G.append(c)
T = Image.new('RGB', (4 * w, w * 9 // 16 * -(-len(G) // 4))); [T.paste(im, (i % 4 * w, i // 4 * (w * 9 // 16))) for i, im in enumerate(G)]; T.save(S + '_seguidos.jpg', quality=88)
A = [np.asarray(Image.open(f).convert('RGB')) for f in F]; H = A[0].shape[0]; Q = np.concatenate([np.concatenate([np.repeat(np.stack([a[int(y * H)] for a in A]), max(1, 360 // n), 0), np.zeros((6, A[0].shape[1], 3), np.uint8)]) for y in (.55, .70, .88)]); Image.fromarray(Q.astype(np.uint8)).save(S + '_quimografo.jpg', quality=88); print('tira', n, 'quadros')
