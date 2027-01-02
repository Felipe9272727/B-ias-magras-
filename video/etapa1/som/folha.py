# Desenho de som para conferir com os olhos: forma de onda e espectro em PIL. Usado na escolha, na biblioteca e nas provas.
import subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
SR = 48000
_P = np.array([[0, 0, 4], [28, 16, 68], [79, 18, 123], [129, 37, 129], [181, 54, 122], [229, 80, 100], [251, 135, 97], [254, 194, 135], [252, 253, 191]], float)
LUT = np.stack([np.interp(np.linspace(0, 8, 256), range(9), _P[:, c]) for c in range(3)], 1).astype(np.uint8)

def fonte(n, b=False): return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if b else ""}.ttf', n)
def db(x): return 20 * np.log10(np.maximum(np.abs(x), 1e-9))

def le(arq, canais=1, ini=None, dur=None):
    "qualquer arquivo de audio -> float 48 kHz, (amostras,) ou (amostras, canais)"
    c = ['ffmpeg', '-v', 'error'] + (['-ss', str(ini)] if ini else []) + ['-i', str(arq)] + (['-t', str(dur)] if dur else []) + ['-vn', '-ac', str(canais), '-ar', str(SR), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).astype(np.float64)
    return x if canais == 1 else x.reshape(-1, canais)

def onda(x, w, h, cor=(120, 190, 255), teto=None):
    im = Image.new('RGB', (w, h), (14, 16, 22)); d = ImageDraw.Draw(im); t = teto or max(1e-6, np.abs(x).max()); b = np.linspace(0, len(x), w + 1).astype(int)
    for i in range(w):
        s = x[b[i]:max(b[i] + 1, b[i + 1])]
        if len(s): d.line((i, h / 2 - s.max() / t * (h / 2 - 1), i, h / 2 - s.min() / t * (h / 2 - 1)), fill=cor)
    return im

def espectro(x, w, h, fmin=60, fmax=20000, piso=-95, teto=-25, n=None):
    "log na frequencia, dB na cor"
    n = n or (512 if len(x) < SR else 1024 if len(x) < 6 * SR else 2048); k = max(1, min(6, int(len(x) / w / n * 2)))
    c = (np.arange(w * k) + .5) / (w * k) * len(x); i = np.clip(c.astype(int)[:, None] + np.arange(n)[None] - n // 2, 0, max(0, len(x) - 1)); j = np.hanning(n)
    P = np.zeros((w, n // 2 + 1))
    for a in range(0, w * k, 2000): X = np.abs(np.fft.rfft(x[i[a:a + 2000]] * j, axis=1) * 2 / j.sum()) ** 2; np.add.at(P, (np.arange(a, a + len(X)) // k), X / k)
    f = np.exp(np.linspace(np.log(fmax), np.log(fmin), h + 1)) / SR * n; A = np.concatenate([np.zeros((w, 1)), np.cumsum(P, 1)], 1); g = np.arange(n // 2 + 2) - .5
    Q = np.stack([np.interp(f, g, l) for l in A]); M = -np.diff(Q, axis=1) / np.maximum(1e-9, -np.diff(f)) ; v = (10 * np.log10(M.T + 1e-14) - piso) / (teto - piso)
    return Image.fromarray(LUT[(np.clip(v, 0, 1) * 255).astype(int)])

def y_de(fr, h, fmin=60, fmax=20000): return h * np.log(fmax / fr) / np.log(fmax / fmin)

def faixa(x, w, titulo, linhas=(), ho=46, he=110, zoom=True, cor=(255, 225, 120)):
    "uma tira: titulo, onda, espectro e, a direita, lupa de 120 ms no toque mais forte"
    wz = 190 if zoom else 0; a = w - wz - (6 if zoom else 0); T = 17 + 13 * len(linhas); im = Image.new('RGB', (w, T + ho + he + 14), (24, 26, 34)); d = ImageDraw.Draw(im)
    d.text((4, 1), titulo, font=fonte(12, True), fill=cor)
    for k, l in enumerate(linhas): d.text((4, 16 + 13 * k), l, font=fonte(10), fill=(200, 205, 215))
    if len(x) < 64: return im
    im.paste(onda(x, a, ho), (0, T)); im.paste(espectro(x, a, he), (0, T + ho)); dur = len(x) / SR
    for fr, r in ((200, '200'), (1000, '1k'), (5000, '5k'), (12000, '12k')): y = T + ho + y_de(fr, he); d.line((0, y, 5, y), fill=(255, 255, 255)); d.text((7, y - 6), r, font=fonte(9), fill=(230, 230, 230))
    p = next(s for s in (.05, .1, .25, .5, 1, 2, 5, 10, 20, 30, 60, 120, 300, 600) if dur / s <= 12)
    for k in range(int(dur / p) + 1): X = k * p / dur * a; d.line((X, T + ho + he, X, T + ho + he + 3), fill=(255, 255, 255)); d.text((X + 2, T + ho + he + 1), f'{k * p:g}s', font=fonte(9), fill=(180, 185, 195))
    if zoom:
        m = int(np.abs(x).argmax()); i = max(0, m - int(.03 * SR)); z = x[i:i + int(.12 * SR)]; im.paste(onda(z, wz, ho, (255, 170, 90)), (a + 6, T)); im.paste(espectro(z, wz, he, n=256, piso=-85, teto=-20), (a + 6, T + ho)); d.text((a + 8, T + ho + he + 1), 'lupa 120 ms no mais forte', font=fonte(9), fill=(255, 190, 120))
    return im

def junta(tiras, cols, arq, fundo=(8, 9, 12), q=82):
    w = max(t.width for t in tiras); L = [tiras[i::cols] for i in range(cols)]; H = max(sum(t.height + 6 for t in c) for c in L); S = Image.new('RGB', (cols * (w + 8), H), fundo)
    for k, c in enumerate(L):
        y = 0
        for t in c: S.paste(t, (k * (w + 8), y)); y += t.height + 6
    S.save(arq, quality=q); return S.size
