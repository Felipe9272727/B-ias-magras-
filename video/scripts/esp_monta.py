"""Junta a cena de teste das ESPÉCIES: letreiros + som gravado + voz.  esp_monta.py <quadros> <sons> <saida.mp4>"""
import subprocess as sp, sys, glob, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Q, S, OUT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; FPS, N, SR = 60, 1740, 48000; D = N / FPS; W, H = 1920, 1080
falta = [q for q in range(1, N + 1) if not (Q / f'{q:05d}.jpg').exists()]; assert not falta, f'faltam {len(falta)} quadros: {falta[:20]}'
# --- letreiros
def acha(*n): return next(f for k in n for f in sorted(glob.glob('/usr/share/fonts/**/*', recursive=True)) if k in f and f.endswith(('.ttf', '.otf')))
SERIF, ITAL, SANS = acha('EBGaramond12-Regular', 'EBGaramond'), acha('EBGaramond12-Italic', 'EBGaramond'), acha('Montserrat-SemiBold', 'Montserrat')
def quebra(d, tx, f, larg):
    L, a = [], ''
    for p in tx.split():
        if d.textlength((a + ' ' + p).strip(), font=f) > larg: L.append(a); a = p
        else: a = (a + ' ' + p).strip()
    return L + [a]
def espaco(d, x, y, tx, f, cor, esp):
    w = sum(d.textlength(c, font=f) + esp for c in tx) - esp; x -= w / 2
    for c in tx: d.text((x, y), c, font=f, fill=cor); x += d.textlength(c, font=f) + esp
def placa(topo, frase, y, cor=(255, 255, 255), tam=74, corT=(150, 240, 215)):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    if topo: espaco(d, W / 2, y, topo, ImageFont.truetype(SANS, 36), corT + (255,), 7); y += 62
    if frase:
        f = ImageFont.truetype(ITAL, tam)
        for l in quebra(d, frase, f, 1380): d.text((W / 2, y), l, font=f, fill=cor + (255,), anchor='ma'); y += tam * 1.14
    a = im.split()[3]; som = Image.new('RGBA', (W, H)); g = a.filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 1.5))); som.putalpha(g.point(lambda v: int(v * .75))); som.paste((0, 0, 0), (0, 0, W, H)); som.putalpha(g.point(lambda v: int(v * .95))); return Image.alpha_composite(som, im)
P = [(11.8, 16.6, placa('O QUE A DEUSA ENSINOU', '“Protejam os doentes sem compartilhar utensílios nem abandonar seus cuidados.”', 60)),
     (21.0, 24.35, placa('O QUE O POVO ENTENDEU', '“Isolem os doentes e nunca mais os toquem.”', 90, corT=(255, 236, 214), tam=84)),
     (25.7, 29.2, placa('', '', 0))]
im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); espaco(d, W / 2, 800, 'CHATGPT', ImageFont.truetype(SANS, 112), (255, 255, 255, 255), 26); espaco(d, W / 2, 952, 'DEUSA DOS CARANGUEJOS', ImageFont.truetype(SANS, 34), (150, 240, 215, 255), 10); g = im.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .7)); so = Image.new('RGBA', (W, H), (0, 0, 0, 255)); so.putalpha(g); P[2] = (25.7, 29.2, Image.alpha_composite(so, im))
fano = ImageFont.truetype(SANS, 96); fpe = ImageFont.truetype(SANS, 34); cache = {}
def ano(k):
    if k not in cache: im = Image.new('RGBA', (W, 300)); d = ImageDraw.Draw(im); espaco(d, W / 2, 60, str(k), fano, (255, 255, 255, 255), 4); espaco(d, W / 2, 178, 'ANO SEM A DEUSA' if k == 1 else 'ANOS SEM A DEUSA', fpe, (150, 240, 215, 255), 9); so = Image.new('RGBA', im.size, (0, 0, 0, 255)); so.putalpha(im.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .7))); cache[k] = Image.alpha_composite(so, im)
    return cache[k]
def some(im, k): a = im.split()[3].point(lambda v: int(v * k)); im = im.copy(); im.putalpha(a); return im
# --- som
def le(n, ini=0, dur=None): b = sp.run(['ffmpeg', '-v', 'error', '-ss', str(ini), *(['-t', str(dur)] if dur else []), '-i', str(S / f'{n}.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, np.float32).astype(np.float64)
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2)) + 1e-9) if (np.abs(x) > 1e-4).any() else -99
nivel = lambda x, db: x * 10 ** ((db - rms(x)) / 20)
def rampa(x, a, b): x = x.copy(); na, nb = int(a * SR), int(b * SR); x[:na] *= np.linspace(0, 1, na); x[len(x) - nb:] *= np.linspace(1, 0, nb); return x
def forte(x, dur):  # o pedaco com mais som
    n = int(dur * SR); e = np.convolve(x ** 2, np.ones(4800), 'same')[::4800]; k = max(range(0, max(1, len(e) - n // 4800)), key=lambda i: e[i:i + n // 4800].sum()); return x[k * 4800:k * 4800 + n]
M = np.zeros(int(D * SR) + SR); F = np.zeros_like(M)
def poe(x, t, alvo=None): i = int(t * SR); z = (M if alvo is None else alvo); x = x[:len(z) - i]; z[i:i + len(x)] += x
VT = [(1, .5), (2, 7.35), (3, 11.95), (4, 17.1), (5, 21.25), (6, 25.75)]
for k, t in VT:
    x = nivel(le(f'v{k}'), -19); x = np.tanh(x * 1.0 / .8) * .8
    if k in (3, 5):  # a deusa e o povo falam num espaco grande: reflexoes curtas, sem virar pensamento
        r = x.copy()
        for atr, g in ((.031, .28), (.053, .2), (.089, .14), (.137, .09)): n = int(atr * SR); r[n:] += x[:-n] * g
        x = nivel(r, -19)
    print('voz', k, t, round(t + len(x) / SR, 2)); poe(x, t, F)
fundo = np.zeros_like(M); poe(rampa(nivel(le('vento', 8, D), -37), .4, 1.2), 0, fundo); poe(rampa(nivel(le('musica', 0, D), -34), 2.5, 2), 0, fundo)
pa = le('passos'); pa = np.concatenate([pa] * 3)
poe(rampa(nivel(pa[:int(4 * SR)], -40), .1, .3), .05); poe(rampa(nivel(pa[:int(1.5 * SR)], -29), .05, .4), 7.8); poe(rampa(nivel(pa[:int(1.3 * SR)], -33), .05, .2), 6.25)
poe(rampa(nivel(forte(le('concha'), .7), -25), .01, .25), 4.98)
ar = le('areia'); poe(rampa(nivel(forte(ar, 1.9), -31), .15, .3), 9.5); poe(rampa(nivel(forte(ar, .5), -25), .01, .25), 11.35)
so_ = le('sopro'); poe(rampa(nivel(so_, -28), .3, .4), 16.7); poe(rampa(nivel(so_[::-1], -31), .5, .1), 18.4)
poe(rampa(nivel(le('ceu', 4, 4.2), -27), 1.2, .8), 24.8)
env = np.convolve(np.abs(F) > .01, np.ones(SR // 5) / (SR // 5), 'same'); fundo *= 1 - .35 * np.clip(env * 2, 0, 1)
mix = (F + M + fundo)[:int(D * SR)]; mix *= 10 ** (2.0 / 20); mix = np.tanh(mix / .72) * .72; print('pico', np.abs(mix).max(), 'rms', rms(mix), 'voz', rms(F), 'fundo', rms(fundo)); (mix * 32767).astype('<i2').tofile('/tmp/som.raw')
# --- junta
f = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '/tmp/som.raw', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=sp.PIPE)
lisa = lambda x: (lambda k: k * k * (3 - 2 * k))(max(0, min(1, x)))
for q in range(1, N + 1):
    t = (q - 1) / FPS; im = Image.open(Q / f'{q:05d}.jpg').convert('RGB').resize((W, H), Image.LANCZOS); im = im.filter(ImageFilter.UnsharpMask(1.6, 45, 2))
    for a, b, pl in P:
        k = lisa((t - a) / .5) * lisa((b - t) / .35)
        if k > .01: m = some(pl, k); im.paste(m, (0, 0), m)
    if 16.95 <= t < 20.7: k = lisa((t - 16.95) / .3) * lisa((20.7 - t) / .25); c = 1 + round(99 * lisa((t - 17.2) / 2.9)); m = some(ano(c), k); im.paste(m, (0, 50), m)
    esc = 1 - lisa((t - D + .5) / .45) if t > D - .5 else lisa((t + .05) / .35)
    if esc < 1: im = im.point(lambda v: int(v * esc))
    f.stdin.write(im.tobytes())
f.stdin.close(); assert f.wait() == 0
