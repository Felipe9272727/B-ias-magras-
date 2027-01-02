"""folhas de busca: todos os quadros de um trecho, pequenos, com o tempo escrito. uso: ref_panorama.py <saida> <nome> <url> <inicio> <fim> <qps> <larg>"""
import subprocess, sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
S, N, U, A, B, Q, W = sys.argv[1:8]; A, B, Q, W = float(A), float(B), float(Q), int(W)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12); v = f'/tmp/{N}'
if not os.path.exists(v): subprocess.run(['curl', '-fsSL', '--retry', '3', '-A', 'Mozilla/5.0', '-o', v, U], check=True)
s = next(x for x in json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', v], capture_output=True, text=True).stdout)['streams'] if x['codec_type'] == 'video'); H = int(round(W * s['height'] / s['width'] / 2)) * 2
r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(A), '-to', str(B), '-i', v, '-vf', f'fps={Q},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; n = len(r) // (W * H * 3)
X = np.frombuffer(r, np.uint8)[:n * W * H * 3].reshape(n, H, W, 3); c = 2000 // W; l = max(1, 2000 // H); print(N, s['width'], s['height'], s['avg_frame_rate'], n, 'quadros')
for p in range(0, n, c * l):
    q = X[p:p + c * l]; I = Image.new('RGB', (W * c, H * -(-len(q) // c)))
    for k, a in enumerate(q): im = Image.fromarray(a); d = ImageDraw.Draw(im); d.rectangle((0, 0, 48, 14), fill=(0, 0, 0)); d.text((2, 0), f'{A + (p + k) / Q:.2f}', font=F, fill=(255, 230, 60)); I.paste(im, (W * (k % c), H * (k // c)))
    I.save(f'{S}/{N}_{A + p / Q:05.1f}.jpg', quality=78)
