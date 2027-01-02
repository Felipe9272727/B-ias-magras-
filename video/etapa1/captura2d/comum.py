"""Baixa o video da origem e entrega os quadros com pixel quadrado. Todo ponto da captura e medido nesses quadros."""
import json
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.environ.get('SAIDA', 'saida')
PH = os.environ.get('PH', '/tmp')
FONTES = json.load(open(f'{AQUI}/fontes.json', encoding='utf-8'))


def letra(n):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n)


def baixa(nome):
    p = f'{PH}/{nome}'
    if not os.path.exists(p):
        subprocess.run(['curl', '-fsSL', '--retry', '5', '--retry-delay', '8', '--retry-all-errors', '--connect-timeout', '20', '--speed-limit', '20000', '--speed-time', '45',
                        '-A', 'folhas-de-quadros/1.0 (video study)', '-o', p, FONTES[nome]['url']], check=True)
    return p


def ficha(nome):
    """quadros por segundo, largura e altura ja com pixel quadrado"""
    s = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams', '-of', 'json', baixa(nome)], capture_output=True, text=True, check=True).stdout)['streams'][0]
    a, b = s['avg_frame_rate'].split('/')
    fps = float(a) / max(1.0, float(b))
    a, b = (s.get('sample_aspect_ratio') or '1:1').split(':')
    sar = float(a) / float(b) if float(a) > 0 and float(b) > 0 else 1.0
    return fps, int(round(s['width'] * sar / 2)) * 2, int(s['height'])


def quadros(nome, t0, t1, larg=None, cor='rgb24'):
    """todos os quadros de t0 (incluido) a t1 (excluido): vetor n x altura x largura [x 3] e o tempo de cada um"""
    fps, W, H = ficha(nome)
    w = larg or W
    h = int(round(w * H / W / 2)) * 2
    canais = 3 if cor == 'rgb24' else 1
    k0, k1 = round(t0 * fps), round(t1 * fps)
    cano = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{max(0.0, (k0 - 0.4) / fps):.5f}', '-i', baixa(nome), '-frames:v', str(k1 - k0), '-vf', f'scale={w}:{h}:flags=lanczos,setsar=1',
                             '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', cor, '-'], stdout=subprocess.PIPE)
    X = np.empty((k1 - k0, h, w, canais), np.uint8)
    n, tam = 0, h * w * canais
    while n < len(X):
        b = cano.stdout.read(tam)
        if len(b) < tam:
            break
        X[n] = np.frombuffer(b, np.uint8).reshape(h, w, canais)
        n += 1
    cano.stdout.close()
    cano.wait()
    X = X[:n]
    return (X if canais == 3 else X[..., 0]), (k0 + np.arange(n)) / fps


def regua(quadro, corte, zoom, titulo):
    """recorte ampliado com linhas a cada 100 pixels e cruzinhas a cada 50, com os numeros do quadro inteiro"""
    x0, y0, w, h = corte
    H, W = quadro.shape[:2]
    tela = Image.new('RGB', (w, h), (60, 60, 60))
    a, b, c, d = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    tela.paste(Image.fromarray(quadro[b:d, a:c]), (a - x0, b - y0))
    im = tela.resize((int(w * zoom), int(h * zoom)), Image.LANCZOS).convert('RGBA')
    v = Image.new('RGBA', im.size, (0, 0, 0, 0))
    q = ImageDraw.Draw(v)
    f = letra(17)
    X = range(-(-x0 // 50) * 50, x0 + w, 50)
    Y = range(-(-y0 // 50) * 50, y0 + h, 50)
    for x in X:
        if x % 100 == 0:
            q.line(((x - x0) * zoom, 0, (x - x0) * zoom, im.size[1]), fill=(0, 200, 255, 105), width=1)
    for y in Y:
        if y % 100 == 0:
            q.line((0, (y - y0) * zoom, im.size[0], (y - y0) * zoom), fill=(0, 200, 255, 105), width=1)
    for x in X:
        for y in Y:
            px, py = (x - x0) * zoom, (y - y0) * zoom
            q.line((px - 5, py, px + 5, py), fill=(255, 0, 200, 190), width=1)
            q.line((px, py - 5, px, py + 5), fill=(255, 0, 200, 190), width=1)

    def placa(px, py, s):
        b = q.textbbox((px, py), s, font=f)
        q.rectangle((b[0] - 2, b[1] - 1, b[2] + 2, b[3] + 1), fill=(0, 0, 0, 170))
        q.text((px, py), s, font=f, fill=(120, 235, 255, 255))
    for x in X:
        if x % 100 == 0:
            px = (x - x0) * zoom
            placa(px + 2, 1, str(x))
            placa(px + 2, im.size[1] - 21, str(x))
    for y in Y:
        if y % 100 == 0:
            py = (y - y0) * zoom
            placa(1, py + 1, str(y))
            placa(im.size[0] - 48, py + 1, str(y))
    q.rectangle((56, 24, 62 + 11 * len(titulo), 48), fill=(0, 0, 0, 200))
    q.text((60, 26), titulo, font=f, fill=(255, 230, 60, 255))
    return Image.alpha_composite(im, v).convert('RGB')


def folha(pares, cols, lins, arq, larg=480):
    """varios quadros pequenos por folha; pares = (tempo, quadro)"""
    f = letra(16)
    por = cols * lins
    for p in range(0, len(pares), por):
        q = pares[p:p + por]
        h = int(round(larg * q[0][1].shape[0] / q[0][1].shape[1]))
        F = Image.new('RGB', ((larg + 4) * cols - 4, (h + 4) * -(-len(q) // cols) - 4))
        for k, (t, a) in enumerate(q):
            im = Image.fromarray(a).resize((larg, h), Image.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 70, 20), fill=(0, 0, 0))
            d.text((4, 1), f'{t:.2f}', font=f, fill=(255, 230, 60))
            F.paste(im, ((larg + 4) * (k % cols), (h + 4) * (k // cols)))
        F.save(f'{arq}_{p // por + 1:02d}.jpg', quality=84)
