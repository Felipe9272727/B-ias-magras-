# fatia.py <saida.png> <linha y> <x0,x1> <altura de cada quadro> rotulo=pasta ...      a mesma linha de pixels empilhada no tempo (um degrau para baixo = um quadro). Movimento liso vira risco liso; câmera em degraus vira escada; cintilação vira chuvisco; quadro inventado mole vira listra
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C
sai, y, (a, b), h = sys.argv[1], int(sys.argv[2]), [int(v) for v in sys.argv[3].split(',')], int(sys.argv[4]); X = [(p.split('=', 1)[0].replace('_', ' '), C.pasta(p.split('=', 1)[1])) for p in sys.argv[5:]]; X = [x for x in X if len(x[1]) > 2]; K = sorted(X[0][1]); K = [k for k in K if all(k in P for _, P in X)]; F = ImageFont.truetype('DejaVuSans-Bold.ttf', 15); W = b - a; q = Image.new('RGB', (W * 2, len(X) * (len(K) * h + 22)), (22, 22, 22)); D = ImageDraw.Draw(q)
for i, (r, P) in enumerate(X):
    t = np.concatenate([np.repeat(np.asarray(Image.open(P[k]).convert('RGB'))[y:y + 1, a:b], h, 0) for k in K]); q.paste(Image.fromarray(t).resize((W * 2, len(K) * h), Image.NEAREST), (0, i * (len(K) * h + 22) + 20)); D.text((4, i * (len(K) * h + 22) + 2), f'{r}   linha {y}, quadros {K[0]} a {K[-1]}', fill=(255, 235, 120), font=F)
q.save(sai); print('FATIA', sai, q.size)
