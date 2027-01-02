# clipe.py <saida.mp4> <colunas> <pasta nativa> rotulo=pasta ...      os mesmos quadros lado a lado, pixel por pixel: 3 vezes em velocidade normal (30 por segundo) e 1 vez a um quarto. quadro que falta na tecnica = o anterior seguro
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C
sai, col = sys.argv[1], int(sys.argv[2]); X = [(p.split('=', 1)[0].replace('_', ' '), C.pasta(p.split('=', 1)[1])) for p in sys.argv[3:]]; K = sorted(X[0][1]); K = [k for k in K if min(max(x) if x else 0 for _, x in X) >= k]; w, h = Image.open(X[0][1][K[0]]).size; F = ImageFont.truetype('DejaVuSans-Bold.ttf', 20); lin = -(-len(X) // col); d = sai + '.d'; os.makedirs(d, exist_ok=True); L = []
for n, k in enumerate(K):
    q = Image.new('RGB', (w * col + 4 * (col - 1), h * lin + 4 * (lin - 1)), (255, 235, 120)); D = ImageDraw.Draw(q)
    for i, (r, P) in enumerate(X):
        kk = max([a for a in P if a <= k] or [min(P)]); x, y = i % col * (w + 4), i // col * (h + 4); q.paste(Image.open(P[kk]).convert('RGB'), (x, y)); D.rectangle((x + 6, y + 6, x + 18 + D.textlength(r, F), y + 34), fill=(20, 20, 20)); D.text((x + 12, y + 8), r, fill=(255, 235, 120), font=F)
    q.save(f'{d}/{n:04d}.png', compress_level=1); L.append(f'{d}/{n:04d}.png')
open(d + '/l.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\nduration {1 / 30:.6f}\n" for p in L * 3 + [p for p in L for _ in range(4)]))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', d + '/l.txt', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-r', '30', '-c:v', 'libx264', '-crf', '13', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sai], check=True); subprocess.run(['rm', '-rf', d]); print('CLIPE', sai, len(K), 'quadros', round(os.path.getsize(sai) / 2 ** 20, 1), 'MB', flush=True)
