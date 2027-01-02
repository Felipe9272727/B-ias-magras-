"""recortes.py <saida> <zoom> <quadro> x,y,lado[;x,y,lado...] pasta:prova[=rótulo] ...   folha com o mesmo pedaço de cada prova, ponto a ponto, ampliado sem alisar. Uma coluna por prova, uma linha por pedaço. prova 'ref' = média de r1 e r2"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
def abre(p, n, q):
    if n == 'ref': return Image.fromarray(((np.asarray(Image.open(f'{p}/r1_{q}.png').convert('RGB')).astype(int) + np.asarray(Image.open(f'{p}/r2_{q}.png').convert('RGB'))) / 2).round().astype(np.uint8))
    return Image.open(f'{p}/{n}_{q}.png').convert('RGB')
sai, z, q, R, P = sys.argv[1], float(sys.argv[2]), '%05d' % int(sys.argv[3]), [tuple(int(v) for v in r.split(',')) for r in sys.argv[4].split(';')], sys.argv[5:]
F = None
for f in ('DejaVuSans.ttf', '/system/fonts/Roboto-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'):
    try: F = ImageFont.truetype(f, 17); break
    except OSError: pass
F = F or ImageFont.load_default(); C = []
for a in P:
    a, _, rot = a.partition('='); p, n = a.rsplit(':', 1); im = abre(p, n, q); C.append((rot or n, [im.crop((x, y, x + l, y + l)).resize((int(l * z), int(l * z)), Image.NEAREST) for x, y, l in R]))
w = max(i.size[0] for i in C[0][1]); H = [i.size[1] for i in C[0][1]]; S = Image.new('RGB', ((w + 6) * len(C), sum(H) + 6 * len(H) + 24), (20, 20, 20)); d = ImageDraw.Draw(S)
for k, (r, L) in enumerate(C):
    d.text((k * (w + 6) + 4, 2), r, fill=(255, 235, 120), font=F); y = 24
    for i in L: S.paste(i, (k * (w + 6), y)); y += i.size[1] + 6
S.save(sai, quality=95); print(sai, S.size)
