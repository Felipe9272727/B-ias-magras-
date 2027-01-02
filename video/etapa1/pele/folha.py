"""Monta folha: python3 folha.py saida.jpg colunas largura_do_quadro altura 'titulo=arquivo[@x0,y0,x1,y1][#pb]' ...   (recorte em fração; #pb = preto e branco; arquivo vazio = quadro vazio)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
def letra(t):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/system/fonts/Roboto-Regular.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, t)
    return ImageFont.load_default(t)
def monta(saida, col, W, H, itens, q=88):
    lin = -(-len(itens) // col); F = Image.new('RGB', (col * W + (col - 1) * 6, lin * H + (lin - 1) * 6), (20, 20, 20)); d = ImageDraw.Draw(F); L = letra(max(13, W // 42))
    for k, (tit, arq) in enumerate(itens):
        x, y = k % col * (W + 6), k // col * (H + 6)
        if arq:
            pb = arq.endswith('#pb'); arq = arq[:-3] if pb else arq; arq, _, r = arq.partition('@'); im = Image.open(arq).convert('RGB')
            if r: a = [float(v) for v in r.split(',')]; im = im.crop((int(a[0] * im.width), int(a[1] * im.height), int(a[2] * im.width), int(a[3] * im.height)))
            if pb: im = im.convert('L').convert('RGB')
            e = max(W / im.width, H / im.height); im = im.resize((max(W, round(im.width * e)), max(H, round(im.height * e))), Image.LANCZOS); i, j = (im.width - W) // 2, (im.height - H) // 2; F.paste(im.crop((i, j, i + W, j + H)), (x, y))
        if tit: b = d.textbbox((x + 8, y + 5), tit, font=L); d.rectangle((b[0] - 6, b[1] - 4, b[2] + 6, b[3] + 4), fill=(0, 0, 0)); d.text((x + 8, y + 5), tit, font=L, fill=(255, 255, 255))
    F.save(saida, quality=q)
if __name__ == '__main__': monta(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), [tuple(a.split('=', 1)) for a in sys.argv[5:]])
