# folha.py: junta quadros numa folha JPG com legenda. uso: python3 folha.py saida.jpg colunas lado_maximo foto1 foto2 ...   (legenda=arquivo, ou "foto::texto")
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
sai, col, lado, L = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
try: F = ImageFont.truetype('DejaVuSans.ttf', 20)
except OSError: F = ImageFont.load_default()
ims = []
for a in L:
    a, _, txt = a.partition('::'); im = Image.open(a).convert('RGB'); n = os.path.basename(a)[1:6]; j = os.path.join(os.path.dirname(a), f'ficha_{n}.json')
    if os.path.exists(j): d = json.load(open(j)); txt = (txt + '  ' if txt else '') + '%s quadro %d  preto %s mediana %s branco %s' % (d['camera']['nome'][4:], d['quadro'], *(d.get('tons', {}).get(k, '-') for k in ('preto', 'mediana', 'branco')))
    ims.append((im, txt or os.path.basename(a)))
w = min(max(i.size[0] for i, _ in ims), lado // col); h = max(round(i.size[1] * w / i.size[0]) for i, _ in ims); lin = -(-len(ims) // col); f = Image.new('RGB', (w * col, (h + 26) * lin), (22, 22, 22)); d = ImageDraw.Draw(f)
for k, (i, t) in enumerate(ims):
    x, y = k % col * w, k // col * (h + 26); f.paste(i.resize((w, round(i.size[1] * w / i.size[0])), Image.LANCZOS), (x, y + 26)); d.text((x + 6, y + 2), t, fill=(255, 235, 120), font=F)
f.save(sai, quality=90); print('folha', sai, f.size)
