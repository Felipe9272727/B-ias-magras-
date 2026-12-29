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
# gravações de domínio público (CC0, freesound.org; o número é o do som no site): arquivo, início, duração, pico em dB e filtro
GRAVADO = dict(chute=('chute_555042', 0.03, 0.4, -5, ''), quebra=('quebra_194685', 0.395, 2.2, -2, ''), quica=('quica_267882', 0.09, 2.6, -6, 'lowpass=f=3200,'), lapis=('lapis_277312', 0.05, 0.62, -9, 'highpass=f=350,'), risca=('lapis_277312', 0.25, 0.75, -9, 'highpass=f=350,'),
    clink=('clink_389432', 0.24, 0.6, -8, ''), passos=('passos_117608', 0.86, 1.6, -6, 'lowpass=f=1500,'), chave=('chave_349904', 0.36, 1.75, -5, ''), porta=('porta_547024', 0.0, 2.05, -5, ''), timpano=('timpano_373935', 0.0, 2.6, -4, ''), relogio=('relogio_154906', 0.0, 10.0, -6, ''),
    rebobina=('rebobina_815689', 12.0, 0.75, -9, ''), chiado=('chiado_445105', 0.5, 0.5, -14, 'highpass=f=300,'), varre=('varre_138067', 9.0, 3.4, -8, ''), arrasta=('arrasta_585634', 1.68, 0.95, -9, ''), grilos=('grilos_662882', 0.0, 14.0, -14, ''),
    rasgo=('rasgo_93346', 0.08, 1.4, -5, ''), pote=('pote_378290', 0.9, 0.62, -5, ''), geladeira=('geladeira_386772', 0.65, 0.6, -6, ''), espuma=('espuma_423959', 0.3, 3.4, -9, ''), agua=('agua_257959', 2.6, 4.2, -11, ''), carimbo=('carimbo_470710', 0.42, 0.42, -4, ''), passaros=('passaros_184870', 0.0, 3.5, -13, ''))
def gravado(n):
    f, ini, d, pico, af = GRAVADO[n]; r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(SOM / f'fs_{f}.mp3'), '-af', f'atrim={ini}:{ini + d},asetpts=PTS-STARTPTS,{af}afade=t=in:d=0.004,afade=t=out:st={d - 0.12}:d=0.12', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).reshape(-1, 2).copy(); assert len(x) > 1000, n; print('  gravado %-8s %.2fs pico original %.1f dB' % (n, len(x) / SR, 20 * np.log10(np.abs(x).max()))); return x * db(pico) / np.abs(x).max()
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
    else: x = gravado(n) if n in GRAVADO else ler(SOM / f'{n}.mp3'); poe(efe, sala(x, -20) * s['vol'], s['t'])
def volta(x, n):
    # música menor que a cena: recomeça por cima do próprio fim, em 1,5 s de cruzamento
    x = x[:np.flatnonzero(np.abs(x).max(1) > 0.004)[-1] + 1].astype(np.float64); c = int(1.5 * SR); y = x
    while len(y) < n: r = np.linspace(0, 1, c)[:, None]; y = np.concatenate([y[:-c], y[-c:] * np.sqrt(1 - r) + x[:c] * np.sqrt(r), x[c:]])
    return y[:n].copy()
MAPA = dict(trama=('musica', 0.0), trama2=('musica', 0.0), cozinha=('mus_investigations', 0.0), luna=('mus_heartwarming', 0.0), trio=('mus_comic_plodding', 0.0), fim=('mus_carefree', 0.0), faxina=('mus_marty', 0.0), quarto=('mus_hidden', 0.0), presente=('mus_wallpaper', 0.0)); L = m['musicas'] + [dict(id='fim', t=m['dur'], vol=0)]
for a, b in zip(L, L[1:]):
    if a['id'] == 'silencio': continue
    f, ini = MAPA[a['id']]; x = ler(SOM / f'{f}.mp3'); n = int((b['t'] - a['t']) * SR); y = volta(x[int(ini * SR):], n); y *= db(-23 - rms(y)) * a['vol']; fi, fo = int(0.03 * SR), int(0.25 * SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]; y[-fo:] *= np.linspace(1, 0, fo)[:, None]; poe(mus, y, a['t'])
g = np.zeros_like(fala); v = 0.0
for i, k in enumerate(np.maximum.reduce([np.roll(fala, -q) for q in range(0, 13, 3)])): v += (k - v) * (0.16 if k > v else 0.022); g[i] = v
mus *= db(-8 * np.interp(np.arange(N) / 480, np.arange(len(g)), g))[:, None]
# ambiente: o relógio da parede, gravado, em volta contínua
rel = gravado('relogio')[:SR * 10]; amb = np.tile(rel, (N // len(rel) + 1, 1))[:N] * db(-24)
mix = voz + efe + mus + amb; print('vozes %.1f dB música %.1f dB' % (rms(voz[np.abs(voz).max(1) > 0.001]), rms(mus)))
for f in m['sons']:
    if f['tipo'] == 'voz': a, b = int(f['t'] * SR), int((f['t'] + f['d']) * SR); print('  %6.1fs %-9s voz %.1f  folga %.1f dB' % (f['t'], f['q'], rms(voz[a:b]), rms(voz[a:b]) - rms((efe + mus + amb)[a:b])))
br = SAI + '.f32'; mix.astype(np.float32).tofile(br); ent = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', br]
medir = lambda *e: [l.strip() for l in subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *e, '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr.splitlines() if ' I:' in l or 'Peak:' in l]  # noqa: E731
I = float(medir(*ent)[0].split()[1]); subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.84:attack=4:release=60:level=disabled,aresample=48000', '-c:a', 'flac', SAI], check=True); Path(br).unlink(); print(medir('-i', SAI))
