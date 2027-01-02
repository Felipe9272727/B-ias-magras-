"""desenha a régua (unidade do arquivo) em cima das vistas retas. python3 regua.py <pasta> <saida>"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
P, S = sys.argv[1:3]; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
for nome, v in json.load(open(P + '/vistas.json')).items():
    T = []
    for t in ('cor', 'barro'):
        im = Image.open(f'{P}/{nome}_{t}.jpg').convert('RGB'); d = ImageDraw.Draw(im); N = im.size[0]; e = N / v['lado']; passo = .5 if v['lado'] > 5 else .25
        for eixo, hor in ((v['direita'], 1), (v['cima'], 0)):
            k = max(range(3), key=lambda i: abs(eixo[i])); s = 1 if eixo[k] > 0 else -1; c = v['centro'][k]; a = round((c - v['lado'] / 2) / passo) * passo
            while a < c + v['lado'] / 2:
                p = N / 2 + s * (a - c) * e * (1 if hor else -1); cor = (255, 40, 40) if abs(a) < 1e-6 else (60, 200, 255)
                d.line([(p, 0), (p, N)] if hor else [(0, p), (N, p)], fill=cor, width=1); d.text((p + 2, 2) if hor else (2, p + 1), f"{'xyz'[k]}{a:g}", font=F, fill=(255, 255, 0)); a += passo
        T.append(im)
    im = Image.new('RGB', (T[0].size[0] * 2, T[0].size[1])); im.paste(T[0], (0, 0)); im.paste(T[1], (T[0].size[0], 0)); im = im.resize((2000, 1000), Image.LANCZOS); im.save(f'{S}/regua_{nome}.jpg', quality=86)
