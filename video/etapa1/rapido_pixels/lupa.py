# lupa.py <saida.png> <aumento> <x,y,l,a dentro da janela> <quadros, ex 131,133> rotulo=pasta ...      recortes 1:1 (ou com aumento inteiro, sem suavizar) da mesma regiao, uma linha por quadro
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C
sai, z = sys.argv[1], int(sys.argv[2]); x, y, l, a = (int(v) for v in sys.argv[3].split(',')); Q = [int(v) for v in sys.argv[4].split(',')]; X = [(p.split('=', 1)[0].replace('_', ' '), C.pasta(p.split('=', 1)[1])) for p in sys.argv[5:]]; F = ImageFont.truetype('DejaVuSans-Bold.ttf', 15); q = Image.new('RGB', (len(X) * (l * z + 4), len(Q) * (a * z + 24)), (22, 22, 22)); D = ImageDraw.Draw(q)
for j, k in enumerate(Q):
    for i, (r, P) in enumerate(X):
        px, py = i * (l * z + 4), j * (a * z + 24); D.text((px + 4, py + 3), f'{r}  q{k}' + ('' if k in P else ' (falta)'), fill=(255, 235, 120), font=F)
        if k in P: q.paste(Image.open(P[k]).convert('RGB').crop((x, y, x + l, y + a)).resize((l * z, a * z), Image.NEAREST), (px, py + 22))
q.save(sai); print('LUPA', sai, q.size)
