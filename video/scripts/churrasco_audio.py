#!/usr/bin/env python3
"""A ÚNICA IA DO CHURRASCO: junta vozes, efeitos (roteiro + encenação) e músicas num arquivo só.
Uso: churrasco_audio.py <pasta churrasco_voz> <sons_direcao.json> <pasta das musicas> <pasta public> <saida.flac>
A música abaixa sozinha quando alguém fala; cada música começa no trecho que combina com a cena."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
SR = 48000; VOZ, DIR, MUS, PUB, SAI = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5]
m = json.loads((VOZ / 'mixagem.json').read_text()); tl = json.loads((PUB / 'churrasco/timeline.json').read_text() if (PUB / 'churrasco/timeline.json').exists() else Path(sys.argv[6]).read_text())
N = int(m['dur'] * SR); cache = {}
def ler(f):
    if f not in cache:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout; x = np.frombuffer(r, np.float32).reshape(-1, 2); assert len(x) > 100, f'arquivo vazio: {f}'; cache[f] = x
    return cache[f]
def agua():
    r = np.random.default_rng(3); n = int(1.7 * SR); t = np.arange(n) / SR; W = np.fft.rfft(r.normal(size=(2, n))); f = np.fft.rfftfreq(n, 1 / SR); faixa = lambda a, b: np.fft.irfft(W * ((f > a) & (f < b)), n)  # noqa: E731
    x = faixa(180, 1400) * np.exp(-t * 5.5) * 1.3 + faixa(900, 7000) * np.exp(-t * 3.2) * np.clip(t / 0.03, 0, 1) * 0.55 + faixa(2500, 11000) * np.exp(-((t - 0.42) / 0.24) ** 2) * 0.28; x = x.T / np.abs(x).max() * 0.75
    b = np.sin(2 * np.pi * np.cumsum(48 + 75 * np.exp(-t * 16)) / SR) * np.exp(-t * 11) * 0.7
    for k in range(9): i = int(r.uniform(0.25, 1.3) * SR); m = int(0.05 * SR); u = np.arange(m) / SR; b[i:i + m] += (np.sin(2 * np.pi * (r.uniform(380, 900) * u + 4200 * u * u)) * np.hanning(m) * 0.16)[:n - i]
    return ((x + b[:, None]) * 0.8).astype(np.float32)
cache[PUB / 'sfx/splash.mp3'] = agua()
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); db = lambda v: 10 ** (v / 20)
def poe(bus, x, t):
    p = int(t * SR); a = max(0, -p); n = min(len(x) - a, N - max(p, 0))
    if n > 0: bus[max(p, 0):max(p, 0) + n] += x[a:a + n]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as ex: list(ex.map(ler, {VOZ / 'pronta' / s['arq'] if s['tipo'] == 'voz' else PUB / s['arq'] for s in m['sons']} | {PUB / s['arq'] for s in json.loads(Path(DIR).read_text())}))
voz = np.zeros((N, 2), np.float32); efe = np.zeros((N, 2), np.float32); mus = np.zeros((N, 2), np.float32); fala = np.zeros(N // 480 + 2, np.float32)
for s in m['sons']:
    if s['tipo'] == 'voz': poe(voz, ler(VOZ / 'pronta' / s['arq']) * s['vol'], s['t']); fala[int(s['t'] * 100):int((s['t'] + s['d']) * 100) + 1] = 1
    else: poe(efe, ler(PUB / s['arq']) * s['vol'] * 0.8, s['t'])
for s in json.loads(Path(DIR).read_text()): poe(efe, ler(PUB / s['arq']) * s['vol'] * 0.7, s['t'])
MAPA = {'suspense': ('hidden-agenda', 0.4), 'samba': ('modern-jazz-samba', 0), 'fofoca': ('casa-bossa-nova', 0), 'sorrateiro': ('sneaky-adventure', 0), 'samba2': ('samba-isobel', 0), 'fofoca2': ('bossabossa', 0), 'danca': ('leblon', 0), 'sorrateiro2': ('scheming-weasel-faster', 0), 'fofoca3': ('chee-zee-beach', 0), 'fofoca3b': ('chee-zee-beach', 60), 'mexico': ('mariachi-snooze', 0), 'fofoca4': ('quasi-motion', 0), 'sorrateiro3': ('sneaky-adventure', 70), 'noir': ('i-knew-a-guy', 0), 'duelo': ('western-streets', 0), 'danca2': ('lagoa-v2', 0), 'samba3': ('beachfront-celebration', 0), 'fofoca5': ('bossa-antigua', 0.4), 'sorrateiro4': ('investigations', 0), 'esperanca': ('casa-bossa-nova', 120), 'duelo2': ('western-streets', 71), 'danca3': ('suvaco-do-cristo', 0), 'vitoria': ('modern-jazz-samba', 110)}
with ThreadPoolExecutor(6) as ex: list(ex.map(ler, {MUS / (MAPA[x['id']][0] + '.mp3') for x in m['musicas'] if x['id'] != 'silencio'}))
C = m['musicas'] + [dict(id='silencio', t=m['dur'], vol=1)]; ult = None; usadas = set()
for a, b in zip(C, C[1:]):
    if a['id'] == 'silencio': ult = None; continue
    f, ini = MAPA[a['id']]; x = ler(MUS / (f + '.mp3')); usadas.add(f); prox = b['id'] != 'silencio'; dur = b['t'] - a['t'] + (0.5 if prox else 0.12)
    if ini is None: ini = ult[1] + a['t'] - ult[0]
    p = int(ini * SR); y = x[p:p + int(dur * SR)].copy(); ult = (a['t'], ini)
    if len(y) < int(dur * SR) - SR: print('AVISO música curta', a['id'], f, len(y) / SR, dur)
    n3 = SR * 3; J = [rms(y[i:i + n3]) for i in range(0, max(1, len(y) - n3 // 2), n3)]; ref = float(np.mean(sorted(J)[len(J) // 2:])); y *= db(-22 - ref) * a['vol']
    fi = int(0.03 * SR); fo = min(len(y), int((0.5 if prox else 0.12) * SR)); y[:fi] *= np.linspace(0, 1, fi)[:, None]; y[-fo:] *= np.linspace(1, 0, fo)[:, None]; poe(mus, y, a['t'])
# a música abaixa ~9 dB nas falas (desce rápido, sobe devagar)
g = np.zeros_like(fala); v = 0.0; f2 = np.maximum.reduce([np.roll(fala, -k) for k in range(0, 13, 3)])
for i, k in enumerate(f2): v += (k - v) * (0.16 if k > v else 0.022); g[i] = v
ganho = np.interp(np.arange(N) / 480, np.arange(len(g)), db(-9.5 * g)).astype(np.float32); mus *= ganho[:, None]
# grilos bem baixos no escuro
rng = np.random.default_rng(7); E = tl['estados'] + [dict(t=m['dur'], hora=0)]; gr = np.zeros((N, 2), np.float32)
for a, b in zip(E, E[1:]):
    if a['hora'] < 2.4: continue
    t = a['t']
    while t < b['t'] - 0.5:
        for k in range(3):
            n = int(0.035 * SR); c = np.sin(2 * np.pi * (4300 + rng.uniform(-60, 60)) * np.arange(n) / SR) * np.hanning(n) * 0.009; pan = rng.uniform(0.25, 0.75); poe(gr, np.stack([c * pan, c * (1 - pan)], 1).astype(np.float32), t + k * 0.055)
        t += rng.uniform(0.7, 1.5)
print('vozes %.1f dB | efeitos pico %.2f | música %.1f dB | músicas usadas: %s' % (rms(voz[np.abs(voz).max(1) > 0.001]), np.abs(efe).max(), rms(mus), ', '.join(sorted(usadas))))
mix = voz + efe + mus + gr; print('pico', float(np.abs(mix).max()))
bruto = SAI + '.f32'; mix.tofile(bruto); ent = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', bruto]
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *ent, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float([l for l in r.splitlines() if ' I:' in l][-1].split()[1]); print('antes', I, 'LUFS')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.84:attack=4:release=60:level=disabled,aresample=48000', '-c:a', 'flac', SAI], check=True); Path(bruto).unlink()
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', SAI, '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; print([l.strip() for l in r.splitlines() if ' I:' in l or 'Peak:' in l or 'LRA:' in l], SAI)
