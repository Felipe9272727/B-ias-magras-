# junta imagens numa folha com nome.  uso: python3 folha.py <saida.jpg> <colunas> <largura> <arquivos...>
import sys
from PIL import Image, ImageDraw, ImageFont
s, n, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); F = sys.argv[4:]; L = []
try: fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
except Exception: fo = None
for f in F:
    im = Image.open(f).convert('RGB'); im = im.resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS); L.append((f.split('/')[-1].rsplit('.', 1)[0], im))
h = max(i.size[1] for _, i in L) + 17; m = -(-len(L) // n); S = Image.new('RGB', (n * (w + 4), m * h), (18, 18, 18)); d = ImageDraw.Draw(S)
for k, (t, im) in enumerate(L): x, y = k % n * (w + 4), k // n * h; S.paste(im, (x, y + 16)); d.text((x + 3, y), t, fill=(255, 225, 60), font=fo)
S.save(s, quality=88); print(s, S.size)
