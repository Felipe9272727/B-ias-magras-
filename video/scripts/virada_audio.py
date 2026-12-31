#!/usr/bin/env python3
"""O CALOTEIRO DA VIRADA: junta vozes, efeitos e música num arquivo só (roda na nuvem).  Uso: virada_audio.py <pasta som> <saida.flac>"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
SR = 48000; SOM = Path(sys.argv[1]); SAI = sys.argv[2]; m = json.loads((SOM / 'mixagem.json').read_text()); N = int(m['dur'] * SR); R = np.random.default_rng(5)
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); db = lambda v: 10 ** (v / 20)  # noqa: E731
def ler(f, af='anull'):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-af', af, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2).copy(); assert len(x) > 100, f; return x
def faixa(n, lo, hi):
    W = np.fft.rfft(R.normal(size=(2, n))); f = np.fft.rfftfreq(n, 1 / SR); W *= (f > lo) & (f < hi); x = np.fft.irfft(W, n).T; return x / np.abs(x).max()
# gravações de domínio público (CC0, freesound.org; o número é o do som no site): arquivo, início, duração, pico em dB e filtro
GRAVADO = dict(mar=('mar_585326', 2.0, 68.0, -20, ''), onda=('mar_465435', 4.0, 7.0, -13, ''), fogos=('fogos_111328', 1.0, 48.0, -17, ''), estouro=('estouro_422079', 0.0, 2.8, -13, ''), foguete=('foguete_455547', 0.0, 2.2, -12, ''), assobio=('foguete_336008', 0.0, 2.3, -13, ''), decola=('decola_259285', 0.0, 3.6, -13, ''),
    pavio=('pavio_675769', 0.3, 3.0, -17, ''), viva=('viva_365132', 0.3, 11.0, -18, ''), aeee=('viva_182571', 0.0, 6.5, -17, ''), riso=('riso_138112', 0.0, 4.2, -19, ''), gole=('gole_252274', 0.0, 1.3, -16, ''), passos=('areia_244597', 0.5, 3.5, -20, ''), recebe=('recebe_760369', 0.0, 0.6, -15, ''), manda=('manda_760370', 0.0, 0.6, -15, ''), vibra=('vibra_476836', 0.0, 0.65, -16, ''),
    tintim=('tintim_673315', 0.0, 1.3, -13, ''), rolha=('rolha_467195', 0.0, 2.0, -9, ''), whoosh=('vara_352719', 0.05, 0.48, -14, ''), papel=('papel_390863', 4.6, 2.2, -10, 'highpass=f=250,afftdn=nr=12:nf=-60,'), rasgo=('rasgo_181773', 0.0, 1.2, -13, ''), impacto=('impacto_754420', 0.0, 2.5, -9, ''), tique=('tique_369870', 0.0, 30.0, -20, ''), splash=('splash_442773', 0.0, 2.1, -9, ''))
def gravado(n):
    f, ini, d, pico, af = GRAVADO[n]; r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(SOM / f'fs_{f}.mp3'), '-af', f'atrim={ini}:{ini + d},asetpts=PTS-STARTPTS,{af}afade=t=in:d=0.004,afade=t=out:st={d - 0.12}:d=0.12', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).reshape(-1, 2).copy(); assert len(x) > 1000, n; print('  gravado %-8s %.2fs pico original %.1f dB' % (n, len(x) / SR, 20 * np.log10(np.abs(x).max()))); return x * db(pico) / np.abs(x).max()
def poe(bus, x, t):
    p = int(t * SR); a = max(0, -p); n = min(len(x) - a, N - max(p, 0))
    if n > 0: bus[max(p, 0):max(p, 0) + n] += x[a:a + n]
def lufs(x):
    s = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float(s[s.rindex('I:') + 2:].split()[0])
def nivela(f, alvo=-16.5):
    # todas as vozes no mesmo volume percebido; a que vem com pico alto e corpo baixo passa antes por um compressor
    x = ler(f); g = alvo - lufs(x)
    if g > 2.5: x = ler(f, 'acompressor=threshold=-24dB:ratio=3:attack=4:release=90:knee=5'); g = alvo - lufs(x)
    return x * db(g), g
voz, efe, mus = (np.zeros((N, 2), np.float64) for _ in range(3)); fala = np.zeros(N // 480 + 2)
# salinha: poucas reflexões e cauda curta, igual para todo mundo
c = faixa(int(0.28 * SR), 250, 5500) * np.exp(-np.arange(int(0.28 * SR)) / SR * 21)[:, None]; c /= np.sqrt((c ** 2).sum(0).mean())
def sala(x, nivel):
    n = len(x) + len(c); k = 1 << (n - 1).bit_length(); y = np.fft.irfft(np.fft.rfft(x, k, axis=0) * np.fft.rfft(c, k, axis=0), k, axis=0)[:n]; y *= db(rms(x) + nivel - rms(y)); y[:len(x)] += x; return y
for s in m['sons']:
    n = Path(s['arq']).stem
    if s['tipo'] == 'voz':
        x, gan = nivela(SOM / f'{n}.flac'); print('  voz %-9s ganho %+.1f dB' % (s['q'], gan)); x = sala(x, -19) if s['q'] != 'narrador' else x; poe(voz, x, s['t']); fala[int(s['t'] * 100):int((s['t'] + s['d']) * 100)] = 1
    else:
        x = gravado(n) if n in GRAVADO else ler(SOM / f'{n}.mp3'); fim = m['marcas'][s['ate']] - s['t'] if 'ate' in s else 0
        if fim and fim * SR < len(x): x = x[:int(fim * SR)]; q = int(0.25 * SR); x[-q:] *= np.linspace(1, 0, q)[:, None]
        poe(efe, sala(x, -20) * s['vol'], s['t'])
def volta(x, n):
    # música menor que a cena: recomeça por cima do próprio fim, em 1,5 s de cruzamento
    x = x[:np.flatnonzero(np.abs(x).max(1) > 0.004)[-1] + 1].astype(np.float64); c = int(1.5 * SR); y = x
    while len(y) < n: r = np.linspace(0, 1, c)[:, None]; y = np.concatenate([y[:-c], y[-c:] * np.sqrt(1 - r) + x[:c] * np.sqrt(r), x[c:]])
    return y[:n].copy()
MAPA = {k: (f'mus_{k}', 0.0) for k in 'samba bossa casa blobby festa latin carnival surf duelo misterio espia'.split()}; L = m['musicas'] + [dict(id='silencio', t=m['dur'], vol=0)]
for a, b in zip(L, L[1:]):
    if a['id'] == 'silencio': continue
    f, ini = MAPA[a['id']]; x = ler(SOM / f'{f}.mp3'); n = int((b['t'] - a['t']) * SR); y = volta(x[int(ini * SR):], n); y *= db(-23 - rms(y)) * a['vol']; fi, fo = int(0.03 * SR), int(0.25 * SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]; y[-fo:] *= np.linspace(1, 0, fo)[:, None]; poe(mus, y, a['t'])
g = np.zeros_like(fala); v = 0.0
for i, k in enumerate(np.maximum.reduce([np.roll(fala, -q) for q in range(0, 13, 3)])): v += (k - v) * (0.16 if k > v else 0.022); g[i] = v
mus *= db(-8 * np.interp(np.arange(N) / 480, np.arange(len(g)), g))[:, None]; efe *= db(-7 * np.interp(np.arange(N) / 480, np.arange(len(g)), g))[:, None]
# ambiente: o mar à noite, gravado
rel = gravado('mar'); amb = np.tile(rel, (N // len(rel) + 1, 1))[:N] * db(-2)
mix = voz + efe + mus + amb; print('vozes %.1f dB música %.1f dB' % (rms(voz[np.abs(voz).max(1) > 0.001]), rms(mus)))
for f in m['sons']:
    if f['tipo'] == 'voz': a, b = int(f['t'] * SR), int((f['t'] + f['d']) * SR); print('  %6.1fs %-9s voz %.1f  folga %.1f dB' % (f['t'], f['q'], rms(voz[a:b]), rms(voz[a:b]) - rms((efe + mus + amb)[a:b])))
br = SAI + '.f32'; mix.astype(np.float32).tofile(br); ent = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', br]
medir = lambda *e: [l.strip() for l in subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *e, '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr.splitlines() if ' I:' in l or 'Peak:' in l]  # noqa: E731
I = float(medir(*ent)[0].split()[1]); subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.84:attack=4:release=60:level=disabled,aresample=48000', '-c:a', 'flac', SAI], check=True); Path(br).unlink(); print(medir('-i', SAI))
