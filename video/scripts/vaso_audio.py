#!/usr/bin/env python3
"""O VASO DA MÃE: junta vozes, efeitos e música num arquivo só (roda na nuvem).  Uso: vaso_audio.py <pasta som> <saida.flac>"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
SR = 48000; SOM = Path(sys.argv[1]); SAI = sys.argv[2]; m = json.loads((SOM / 'mixagem.json').read_text()); N = int(m['dur'] * SR); R = np.random.default_rng(5)
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); db = lambda v: 10 ** (v / 20)  # noqa: E731
def ler(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2).copy(); assert len(x) > 100, f; return x
def faixa(n, lo, hi):
    W = np.fft.rfft(R.normal(size=(2, n))); f = np.fft.rfftfreq(n, 1 / SR); W *= (f > lo) & (f < hi); x = np.fft.irfft(W, n).T; return x / np.abs(x).max()
def sino(f, seg, q, n=None):
    u = np.arange(int(seg * SR)) / SR; return np.sin(2 * np.pi * f * u) * np.exp(-u * q)
def quebra():
    """louça: pancada seca, estouro agudo e cacos caindo cada vez mais espaçados"""
    n = int(1.9 * SR); t = np.arange(n) / SR; x = faixa(n, 1800, 14000) * np.exp(-t * 26)[:, None] * 0.9; x += (np.sin(2 * np.pi * np.cumsum(90 + 160 * np.exp(-t * 40)) / SR) * np.exp(-t * 20) * 0.7)[:, None]
    for k in range(46):
        a = 0.015 + R.exponential(0.3); f = R.uniform(2100, 7800); g = sino(f, 0.22, R.uniform(18, 45)) + 0.6 * sino(f * R.uniform(1.4, 1.9), 0.22, 40); i = int(a * SR); p = R.uniform(0.2, 0.8)
        if i + len(g) < n: x[i:i + len(g)] += (g[:, None] * [1 - p, p]) * R.uniform(0.05, 0.26) * np.exp(-a * 0.9)
    return x / np.abs(x).max() * 0.85
def chave():
    """chave entrando e girando na fechadura: molho tilintando, dois encaixes e o trinco"""
    n = int(1.4 * SR); x = np.zeros((n, 2))
    for a in [0.0, 0.06, 0.13, 0.17, 0.27, 0.33, 0.42]: g = sum(sino(f * R.uniform(0.97, 1.03), 0.16, R.uniform(28, 50)) for f in (3300, 4700, 6900)); i = int(a * SR); x[i:i + len(g)] += g[:, None] * R.uniform(0.05, 0.14)
    for a, v in [(0.55, 0.5), (0.86, 0.6), (1.12, 1.0)]: b = faixa(int(0.05 * SR), 500, 6500) * np.exp(-np.arange(int(0.05 * SR)) / SR * 95)[:, None]; i = int(a * SR); x[i:i + len(b)] += b * v; g = sino(210, 0.09, 50); x[i:i + len(g)] += g[:, None] * v * 0.6
    return x / np.abs(x).max() * 0.6
def porta():
    """porta abrindo devagar: rangido de madeira que sobe e desce"""
    n = int(1.15 * SR); u = np.arange(n) / n; f = 95 + 150 * np.sin(np.pi * u) ** 1.3 + 14 * np.sin(u * 47); p = np.cumsum(f) / SR; pulso = np.exp(-((p % 1) * 9)); W = np.fft.rfft(pulso * np.sin(np.pi * u) ** 0.7); w = np.fft.rfftfreq(n, 1 / SR); res = sum(np.exp(-((w - c) / b) ** 2) * g for c, b, g in ((620, 160, 1), (1350, 260, 0.8), (2500, 420, 0.4))); x = np.fft.irfft(W * res, n); return np.repeat((x / np.abs(x).max() * 0.42)[:, None], 2, 1)
FEITO = dict(quebra=quebra, chave=chave, porta=porta)
def poe(bus, x, t):
    p = int(t * SR); a = max(0, -p); n = min(len(x) - a, N - max(p, 0))
    if n > 0: bus[max(p, 0):max(p, 0) + n] += x[a:a + n]
voz, efe, mus = (np.zeros((N, 2), np.float64) for _ in range(3)); fala = np.zeros(N // 480 + 2)
# salinha: poucas reflexões e cauda curta, igual para todo mundo
c = faixa(int(0.28 * SR), 250, 5500) * np.exp(-np.arange(int(0.28 * SR)) / SR * 21)[:, None]; c /= np.sqrt((c ** 2).sum(0).mean())
def sala(x, nivel):
    n = len(x) + len(c); k = 1 << (n - 1).bit_length(); y = np.fft.irfft(np.fft.rfft(x, k, axis=0) * np.fft.rfft(c, k, axis=0), k, axis=0)[:n]; y *= db(rms(x) + nivel - rms(y)); y[:len(x)] += x; return y
for s in m['sons']:
    n = Path(s['arq']).stem
    if s['tipo'] == 'voz':
        x = ler(SOM / f'{n}.flac'); x = sala(x, -19) if s['q'] != 'narrador' else x; poe(voz, x, s['t']); fala[int(s['t'] * 100):int((s['t'] + s['d']) * 100)] = 1
    else: x = FEITO[n]() if n in FEITO else ler(SOM / f'{n}.mp3'); poe(efe, sala(x, -20) * s['vol'], s['t'])
MAPA = dict(trama=('musica', 0.0), trama2=('musica', 0.0)); L = m['musicas'] + [dict(id='fim', t=m['dur'], vol=0)]
for a, b in zip(L, L[1:]):
    if a['id'] == 'silencio': continue
    f, ini = MAPA[a['id']]; x = ler(SOM / f'{f}.mp3'); n = int((b['t'] - a['t']) * SR); y = x[int(ini * SR):int(ini * SR) + n].astype(np.float64); y *= db(-23 - rms(y)) * a['vol']; fi, fo = int(0.03 * SR), int(0.25 * SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]; y[-fo:] *= np.linspace(1, 0, fo)[:, None]; poe(mus, y, a['t'])
g = np.zeros_like(fala); v = 0.0
for i, k in enumerate(np.maximum.reduce([np.roll(fala, -q) for q in range(0, 13, 3)])): v += (k - v) * (0.16 if k > v else 0.022); g[i] = v
mus *= db(-8 * np.interp(np.arange(N) / 480, np.arange(len(g)), g))[:, None]
# ambiente: relógio da parede e um chiado bem baixo de casa
amb = np.tile(faixa(SR * 9, 60, 900), (N // (SR * 9) + 1, 1))[:N] * db(-50)
for k in range(int(m['dur'])): b = sino(2300 if k % 2 else 1900, 0.03, 160)[:, None] * [0.5, 0.35] * 0.02; poe(amb, b, k + 0.5)
mix = voz + efe + mus + amb; print('vozes %.1f dB música %.1f dB' % (rms(voz[np.abs(voz).max(1) > 0.001]), rms(mus)))
for f in m['sons']:
    if f['tipo'] == 'voz': a, b = int(f['t'] * SR), int((f['t'] + f['d']) * SR); print('  %6.1fs %-9s voz %.1f  folga %.1f dB' % (f['t'], f['q'], rms(voz[a:b]), rms(voz[a:b]) - rms((efe + mus + amb)[a:b])))
br = SAI + '.f32'; mix.astype(np.float32).tofile(br); ent = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', br]
medir = lambda *e: [l.strip() for l in subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *e, '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr.splitlines() if ' I:' in l or 'Peak:' in l]  # noqa: E731
I = float(medir(*ent)[0].split()[1]); subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.84:attack=4:release=60:level=disabled,aresample=48000', '-c:a', 'flac', SAI], check=True); Path(br).unlink(); print(medir('-i', SAI))
