# folha.py: junta quadros numa folha JPG com legenda. uso: python3 folha.py saida.jpg colunas lado_maximo foto1 foto2 ...   (foto::texto põe texto próprio; planos= vem do cameras_a.py)
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sai, col, lado, L = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
try: F = ImageFont.truetype('DejaVuSans.ttf', 20)
except OSError: F = ImageFont.load_default()


def plano(n):
    try: import cameras_a as c; return next((q for q, a, b in c.PLANOS if a <= n / 30 + 1e-6 < b), '')
    except Exception: return ''


def tons(im):
    """preto = 1% mais escuro, mediana, branco = 1% mais claro, contraste = desvio, na escala de 0 a 255"""
    g = im.convert('L').resize((480, max(1, 480 * im.size[1] // im.size[0])), Image.BOX); h = g.histogram(); n = sum(h); q = lambda f: next(i for i in range(256) if sum(h[:i + 1]) >= f * n); m = sum(i * v for i, v in enumerate(h)) / n
    return 'preto %d mediana %d branco %d contraste %.0f' % (q(.01), q(.5), q(.99), (sum(v * (i - m) ** 2 for i, v in enumerate(h)) / n) ** .5)


ims = []
for a in L:
    a, _, txt = a.partition('::'); im = Image.open(a).convert('RGB'); n = os.path.basename(a)[1:6]; resto = os.path.splitext(os.path.basename(a))[0][6:].lstrip('_')
    ims.append((im, txt or ('%s quadro %d %s  %s' % (plano(int(n)), int(n), resto, tons(im)) if n.isdigit() else os.path.basename(a))))
w = min(max(i.size[0] for i, _ in ims), lado // col); h = max(round(i.size[1] * w / i.size[0]) for i, _ in ims); lin = -(-len(ims) // col); f = Image.new('RGB', (w * col, (h + 26) * lin), (22, 22, 22)); d = ImageDraw.Draw(f)
for k, (i, t) in enumerate(ims):
    x, y = k % col * w, k // col * (h + 26); f.paste(i.resize((w, round(i.size[1] * w / i.size[0])), Image.LANCZOS), (x, y + 26)); d.text((x + 6, y + 2), t, fill=(255, 235, 120), font=F)
f.save(sai, quality=90); print('folha', sai, f.size)
