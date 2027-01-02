"""Corta videos reais de caranguejo em folhas de quadros com o tempo escrito.

uso: folhas.py <nome> <receita>... [<nome> <receita>...]
  nome    = primeira coluna de fontes.txt
  receita = rotulo/inicio-fim/passo/COLxLIN[/recorte[/largura da casa]]   (tempos em segundos)
  recorte = x,y,l,a em pixels do video, ou em fracao do quadro se todos forem ate 1 | auto:K:l:a (os K lugares que mais se mexem) | - (quadro inteiro)
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.environ.get('SAIDA', 'saida')
PH = os.environ.get('PH', '/tmp')
LETRA = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
FONTES = dict(l.split()[:2] for l in open(f'{AQUI}/fontes.txt', encoding='utf-8') if l.strip() and l[0] != '#')
QUADRADO = 'scale=trunc(iw*sar/2)*2:ih,setsar=1'  # desfaz pixel que nao e quadrado


def baixa(nome):
    p = f'{PH}/{nome}'
    if not os.path.exists(p):
        subprocess.run(['curl', '-fsSL', '--retry', '4', '--retry-delay', '8', '--retry-all-errors', '--connect-timeout', '20', '--speed-limit', '20000', '--speed-time', '45', '-A', 'folhas-de-quadros/1.0 (video study)', '-o', p, FONTES[nome]], check=True)
    return p


def mede(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams', '-show_format', '-of', 'json', p], capture_output=True, text=True, check=True).stdout)
    a, b = j['streams'][0]['avg_frame_rate'].split('/')
    fps = float(a) / max(1.0, float(b))
    fps = fps if 5 < fps < 121 else 30.0
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-frames:v', '1', '-vf', QUADRADO, f'{PH}/um.png'], check=True)
    return fps, Image.open(f'{PH}/um.png').size, float(j['format'].get('duration', 0))


def le(p, fps, ini, fim, passo, corte, larg):
    x, y, w, h = corte
    alt = int(round(larg * h / w / 2)) * 2
    vf = f'{QUADRADO},fps={fps},crop={w}:{h}:{x}:{y},scale={larg}:{alt}:flags=lanczos'
    cano = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(ini), '-i', p, '-t', str(fim - ini), '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    k, i, q, n = max(1, round(passo * fps)), 0, [], larg * alt * 3
    while True:
        b = cano.stdout.read(n)
        if len(b) < n:
            return q
        if i % k == 0:
            q.append((ini + i / fps, Image.frombytes('RGB', (larg, alt), b)))
        i += 1


def ativos(p, ini, fim, tam, K, cw, ch):
    """Os K retangulos cw x ch que mais se mexem, ignorando quadros em que a camera anda."""
    s = 4 if tam[0] >= 900 else 2
    w, h = tam[0] // s, tam[1] // s
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ini), '-i', p, '-t', str(fim - ini), '-vf', f'{QUADRADO},fps=10,scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    X = np.frombuffer(b, np.uint8)
    X = X[:len(X) // (w * h) * w * h].reshape(-1, h, w).astype(np.int16)
    d = np.abs(np.diff(X, axis=0))
    d[d < 9] = 0
    quieta = (d > 0).mean((1, 2)) < 0.3
    m = d[quieta].mean(0) if quieta.any() else d.mean(0)
    print('   camera quieta em', int(quieta.sum()), 'de', len(d), 'passos')
    cw, ch = min(cw // s, w), min(ch // s, h)
    saem = []
    for _ in range(K):
        I = np.pad(m.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        soma = I[ch:, cw:] - I[:-ch, cw:] - I[ch:, :-cw] + I[:-ch, :-cw]
        y, x = np.unravel_index(soma.argmax(), soma.shape)
        if soma[y, x] <= 0:
            break
        saem.append((int(x) * s, int(y) * s, cw * s, ch * s))
        m = m.copy()
        m[y:y + ch, x:x + cw] = 0
    return saem


def grava(quadros, cols, lins, arq):
    por = cols * lins
    for f in range(0, len(quadros), por):
        bloco = quadros[f:f + por]
        w, h = bloco[0][1].size
        L = -(-len(bloco) // cols)
        S = Image.new('RGB', ((w + 4) * cols - 4, (h + 4) * L - 4))
        for k, (t, im) in enumerate(bloco):
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 78, 22), fill=(0, 0, 0))
            d.text((4, 1), f'{t:.2f}', font=LETRA, fill=(255, 230, 60))
            S.paste(im, ((w + 4) * (k % cols), (h + 4) * (k // cols)))
        S.save(f'{arq}_{f // por + 1:02d}.jpg', quality=84)


def main():
    nome = p = None
    for a in sys.argv[1:]:
        if '/' not in a:
            nome = a
            try:
                p = baixa(nome)
                fps, tam, dur = mede(p)
                print('==', nome, tam, round(fps, 2), 'qps', round(dur, 2), 's')
            except subprocess.CalledProcessError as e:
                print('FALHOU', nome, str(e)[:200])
                p = None
            continue
        if not p:
            continue
        c = a.split('/')
        ini, fim = map(float, c[1].split('-'))
        cols, lins = map(int, c[3].split('x'))
        corte = c[4] if len(c) > 4 else '-'
        larg = int(c[5]) if len(c) > 5 else (1940 // cols - 4) // 2 * 2
        if corte == '-':
            L = [(0, 0, *tam)]
        elif corte.startswith('auto'):
            _, K, cw, ch = corte.split(':')
            L = ativos(p, ini, fim, tam, int(K), int(cw), int(ch))
        else:
            r = [float(v) for v in corte.split(',')]
            L = [tuple(int(v * (tam[i % 2] if max(r) <= 1 else 1)) // 2 * 2 for i, v in enumerate(r))]
        for z, r in enumerate(L):
            q = le(p, fps, ini, fim, float(c[2]), r, larg)
            arq = f'{SAIDA}/{nome}_{c[0]}' + (f'_{z + 1}' if len(L) > 1 else '')
            print('  ', os.path.basename(arq), 'recorte', r, len(q), 'quadros')
            if q:
                grava(q, cols, lins, arq)


main()
