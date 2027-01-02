"""folha de quadros: python3 folha.py <pasta de quadros> <qps> <t0> <passo> <n> <saida.jpg> [colunas]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
pasta, qps, t0, passo, n, saida = sys.argv[1], *map(float, sys.argv[2:5]), int(sys.argv[5]), sys.argv[6]
col = int(sys.argv[7]) if len(sys.argv) > 7 else 4
tem = sorted(int(f[:-4]) for f in os.listdir(pasta) if f.endswith('.jpg'))
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
cel = None
for j in range(n):
    k = min(tem, key=lambda q: abs(q - (t0 + j * passo) * qps))
    im = Image.open(f'{pasta}/{k:05d}.jpg')
    if cel is None:
        cel = (2000 // col, 2000 // col * im.size[1] // im.size[0])
        folha = Image.new('RGB', (cel[0] * col, cel[1] * (-(-n // col))), (20, 20, 20))
    im = im.resize(cel, Image.LANCZOS)
    ImageDraw.Draw(im).text((6, 4), '%.3f' % (k / qps), fill=(255, 210, 0), font=f, stroke_width=2, stroke_fill=(0, 0, 0))
    folha.paste(im, (j % col * cel[0], j // col * cel[1]))
folha.save(saida, quality=88)
