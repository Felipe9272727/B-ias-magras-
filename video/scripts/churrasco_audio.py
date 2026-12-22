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
def servo(f0, f1):
    """motorzinho de robô virando de um lado para o outro: zumbido que escorrega e um estalo seco na parada"""
    n = int(0.3 * SR); m = int(0.23 * SR); u = np.clip(np.arange(n) / m, 0, 1); f = f0 + (f1 - f0) * (0.5 - 0.5 * np.cos(np.pi * u)); p = 2 * np.pi * np.cumsum(f) / SR; x = (np.sign(np.sin(p)) * 0.4 + np.sin(2.01 * p) * 0.35 + np.sin(7 * p) * 0.16) * np.sin(np.pi * u) ** 0.6
    k = int(0.012 * SR); x[m:m + k] += np.random.default_rng(9).normal(size=k) * np.exp(-np.arange(k) / k * 5) * 0.9; W = np.fft.rfft(x); w = np.fft.rfftfreq(n, 1 / SR); W *= (w > 120) / (1 + (w / 3400) ** 4); x = np.fft.irfft(W, n); return np.repeat((x / np.abs(x).max() * 0.5)[:, None], 2, 1).astype(np.float32)
cache[PUB / 'sfx/servo1.mp3'] = servo(190, 330); cache[PUB / 'sfx/servo2.mp3'] = servo(330, 190)
def laco(seg, lo, hi, semente, queda=0.0):
    """ruído filtrado que emenda nele mesmo (feito na frequência), estéreo, com RMS 1"""
    r = np.random.default_rng(semente); n = int(seg * SR); f = np.fft.rfftfreq(n, 1 / SR); g = np.where((f > lo) & (f < hi), 1.0, 0.0); b = f > 0; g[b] *= (f[b] / max(lo, 1)) ** -queda; W = (r.normal(size=(2, len(f))) + 1j * r.normal(size=(2, len(f)))) * g; x = np.fft.irfft(W, n).T; return (x / np.sqrt((x ** 2).mean())).astype(np.float32)
def estende(x, n): return np.tile(x, (n // len(x) + 1, 1))[:n]
def onda_som():
    """a onda da passagem de cena: uma varrida de água, do grave ao agudo e de volta"""
    n = int(0.85 * SR); t = np.arange(n) / SR; x = np.zeros((n, 2), np.float32)
    for k, (lo, hi) in enumerate([(160, 420), (420, 900), (900, 1900), (1900, 3800), (3800, 7600), (7600, 12000)]): x += laco(0.85, lo, hi, 60 + k) * (np.exp(-((t - 0.16 - k * 0.035) / (0.13 + k * 0.012)) ** 2) * (0.9 ** k))[:, None]
    return (x / np.abs(x).max() * 0.5).astype(np.float32)
def sala():
    """laje aberta: primeiras reflexões do cimento e uma cauda bem curta"""
    c = laco(0.34, 260, 5200, 5); c *= np.exp(-np.arange(len(c)) / SR * 17)[:, None]; c /= np.sqrt((c ** 2).sum(0).mean()); c *= 0.55
    for ms, g, p in ((8, 0.5, 0.35), (15, -0.4, 0.68), (24, 0.32, 0.4), (39, 0.22, 0.6)): c[int(ms * SR / 1000)] += np.array([g * (1 - p) * 1.4, g * p * 1.4], np.float32)
    return c
SALA = sala()
def espaco(x, nivel=-17.5):
    n = len(x) + len(SALA); m = 1 << (n - 1).bit_length(); y = np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(SALA, m, axis=0), m, axis=0)[:n].astype(np.float32); r = np.sqrt((y ** 2).mean()) + 1e-9; y *= np.sqrt((x ** 2).mean()) * len(x) / n / r * 10 ** (nivel / 20); y[:len(x)] += x; return y
rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); db = lambda v: 10 ** (v / 20)
def poe(bus, x, t):
    p = int(t * SR); a = max(0, -p); n = min(len(x) - a, N - max(p, 0))
    if n > 0: bus[max(p, 0):max(p, 0) + n] += x[a:a + n]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as ex: list(ex.map(ler, {VOZ / 'pronta' / s['arq'] if s['tipo'] == 'voz' else PUB / s['arq'] for s in m['sons']} | {PUB / s['arq'] for s in json.loads(Path(DIR).read_text())}))
voz = np.zeros((N, 2), np.float32); efe = np.zeros((N, 2), np.float32); mus = np.zeros((N, 2), np.float32); fala = np.zeros(N // 480 + 2, np.float32)
for s in m['sons']:
    if s['tipo'] == 'voz': v = ler(VOZ / 'pronta' / s['arq']) * s['vol']; poe(voz, v if s['q'] == 'narrador' or '_eco' in s['arq'] else espaco(v), s['t']); fala[int(s['t'] * 100):int((s['t'] + s['d']) * 100) + 1] = 1
    else: poe(efe, ler(PUB / s['arq']) * s['vol'] * 0.8, s['t'])
for s in json.loads(Path(DIR).read_text()): poe(efe, ler(PUB / s['arq']) * s['vol'] * 0.7, s['t'])
MAPA = {'suspense': ('hidden-agenda', 0.4), 'samba': ('modern-jazz-samba', 0), 'fofoca': ('casa-bossa-nova', 0), 'sorrateiro': ('sneaky-adventure', 0), 'samba2': ('samba-isobel', 0), 'fofoca2': ('bossabossa', 0), 'danca': ('leblon', 0), 'sorrateiro2': ('scheming-weasel-faster', 0), 'fofoca3': ('chee-zee-beach', 0), 'fofoca3b': ('chee-zee-beach', 60), 'mexico': ('mariachi-snooze', 0), 'fofoca4': ('quasi-motion', 0), 'sorrateiro3': ('sneaky-adventure', 40), 'noir': ('i-knew-a-guy', 0), 'duelo': ('western-streets', 0), 'danca2': ('lagoa-v2', 0), 'samba3': ('beachfront-celebration', 0), 'fofoca5': ('bossa-antigua', 0.4), 'sorrateiro4': ('investigations', 0), 'esperanca': ('casa-bossa-nova', 120), 'duelo2': ('western-streets', 71), 'danca3': ('suvaco-do-cristo', 0), 'vitoria': ('modern-jazz-samba', 110)}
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
# ---------------------------------------------------------------- o ambiente da laje, sempre bem abaixo das vozes
rng = np.random.default_rng(7); E = tl['estados'] + [dict(t=m['dur'], hora=0)]; amb = np.zeros((N, 2), np.float32); K = int(np.ceil(N / 480)) + 1; tk = np.arange(K) / 100
hora = np.zeros(K, np.float32); dentro = np.zeros(K, np.float32)
for a, b in zip(E, E[1:]): hora[int(a['t'] * 100):int(b['t'] * 100) + 1] = a['hora']; dentro[int(a['t'] * 100):int(b['t'] * 100) + 1] = len(a.get('fora', []))
ol = Path(DIR).with_name('olhar.json'); OL = json.loads(ol.read_text()) if ol.exists() else dict(grelha=[], piscina=[])
def liso(x, seg): k = max(1, int(seg * 100)); return np.convolve(np.pad(x, k, mode='edge'), np.ones(k) / k, 'same')[k:-k]
def janela(L): v = np.zeros(K); [v.__setitem__(slice(int(a * 100), int(b * 100) + 20), 1) for a, b in L]; return liso(v, 0.35)
def deita(x, curva):
    """soma um laço de ruído com o volume seguindo a curva (100 pontos por segundo)"""
    for p in range(0, N, SR * 20): q = min(N, p + SR * 20); amb[p:q] += np.take(x, np.arange(p, q) % len(x), axis=0) * np.interp(np.arange(p, q) / 480, np.arange(K), curva).astype(np.float32)[:, None]
faixa = lambda a, b: liso(((hora >= a) & (hora <= b)).astype(float), 3.0); lento = lambda f, s: 0.5 + 0.5 * np.sin(2 * np.pi * f * tk + s); perto_g, perto_p = janela(OL['grelha']), janela(OL['piscina'])  # noqa: E731
deita(laco(47, 45, 420, 11, 0.9), db(-45) * (0.75 + 0.5 * lento(0.041, 1)))                                    # rua lá embaixo
deita(laco(31, 350, 2100, 12, 0.8), db(-55) * (0.4 + 0.9 * lento(0.063, 2) * lento(0.017, 0)))                # brisa
chia = laco(23, 2400, 9500, 13, 0.4) * (0.55 + 0.45 * np.interp(np.arange(23 * SR) / SR, np.arange(23 * 14) / 14, np.random.default_rng(3).uniform(0, 1, 23 * 14) ** 2))[:, None].astype(np.float32); deita(chia, db(-53) * (1 + 4.2 * perto_g))   # carne chiando
marola = laco(29, 240, 1150, 14, 0.5); mv = np.zeros(29 * 100)
for c in np.arange(0, 29, 0.85): mv += np.random.default_rng(int(c * 100)).uniform(0.3, 1) * np.exp(-((np.arange(29 * 100) / 100 - c - 0.3) / 0.27) ** 2)
deita(marola * np.interp(np.arange(29 * SR) / 480, np.arange(29 * 100), mv).astype(np.float32)[:, None], db(-51) * np.clip(dentro, 0, 1) * (0.6 + 2.6 * perto_p))   # água da piscina
def pinga(x, t, pan, v): poe(amb, np.stack([x * (1 - pan), x * pan], 1).astype(np.float32) * v * 1.4, t)
t = 0.0
while t < m['dur'] - 1:   # estalo de brasa
    i = int(t * 100); d = int(rng.uniform(0.002, 0.009) * SR); u = np.arange(d) / SR; c = rng.normal(size=d) * np.exp(-u / (d / SR) * 5); c[1:] -= c[:-1] * 0.55; pinga(c, t, 0.25 + rng.uniform(-0.15, 0.2), rng.uniform(0.002, 0.007) * (1 + 3.5 * perto_g[i])); t += rng.exponential(0.42 / (1 + 1.5 * perto_g[i]))
t = 1.0
while t < m['dur'] - 2:   # passarinho de dia: notas curtas que escorregam
    if hora[int(t * 100)] > 1.35: t += 2; continue
    f0, pan, v, n = rng.uniform(2500, 4300), rng.uniform(0.1, 0.9), rng.uniform(0.0022, 0.006), int(rng.integers(2, 6)); s0 = rng.uniform(-900, 900)
    for k in range(n): d = int(rng.uniform(0.05, 0.12) * SR); u = np.arange(d) / d; pinga(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.05 * k * np.sign(s0)) + s0 * u + 60 * np.sin(u * 40)) / SR) * np.hanning(d), t + k * rng.uniform(0.11, 0.17), pan, v)
    t += rng.uniform(2.4, 7.5)
cig = laco(19, 4300, 6300, 15) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 118 * np.arange(19 * SR) / SR)))[:, None].astype(np.float32); deita(cig, db(-55) * faixa(0.95, 2.05) * np.clip(lento(0.071, 0.5) * 1.7 - 0.45, 0, 1))   # cigarra de fim de tarde
for a, b in zip(E, E[1:]):   # grilo no escuro
    if a['hora'] < 1.95: continue
    t = a['t']; f = 0.5 if a['hora'] < 2.4 else 1.0
    while t < b['t'] - 0.5:
        for k in range(3): n = int(0.035 * SR); c = np.sin(2 * np.pi * (4300 + rng.uniform(-60, 60)) * np.arange(n) / SR) * np.hanning(n); pinga(c, t + k * 0.055, rng.uniform(0.25, 0.75), 0.0085 * f)
        t += rng.uniform(0.7, 1.5)
sil = 1 - liso(fala[:K] if len(fala) >= K else np.pad(fala, (0, K - len(fala))), 0.5); amb *= np.interp(np.arange(N) / 480, np.arange(K), 0.72 + 0.5 * sil).astype(np.float32)[:, None]   # respira nas pausas
fi = int(0.4 * SR); amb[:fi] *= np.linspace(0, 1, fi)[:, None]; fo = int(1.2 * SR); amb[-fo:] *= np.linspace(1, 0, fo)[:, None]; gr = amb
OND = onda_som()
for c in tl['cenas'][1:]: poe(efe, OND * 0.42, c['t0'] - 0.06)
print('vozes %.1f dB | efeitos pico %.2f | música %.1f dB | músicas usadas: %s' % (rms(voz[np.abs(voz).max(1) > 0.001]), np.abs(efe).max(), rms(mus), ', '.join(sorted(usadas))))
mix = voz + efe + mus + gr; print('pico', float(np.abs(mix).max())); print('ambiente %.1f dB' % rms(amb))
# conferência: cada fala tem que ficar bem acima do resto, e nenhuma pausa pode cair em silêncio morto
resto = efe + mus + gr; T = []
for f in tl['falas']:
    a, b = int(f['t'] * SR), int((f['t'] + f['d']) * SR); T.append((rms(voz[a:b]) - rms(resto[a:b]), rms(voz[a:b]), f['t'], f.get('q', 'narrador'), f['tx'][:44]))
print('folga da voz: mínima %.1f, média %.1f dB' % (min(T)[0], np.mean([x[0] for x in T]))); print('\n'.join('  %5.1f dB  %7.1fs %-9s %s' % (x[0], x[2], x[3], x[4]) for x in sorted(T)[:8]))
for q in sorted({x[3] for x in T}): v = [x[1] for x in T if x[3] == q]; print('  volume %-9s %.1f dB (%d falas, de %.1f a %.1f)' % (q, np.mean(v), len(v), min(v), max(v)))
J = np.array([rms(mix[p:p + SR // 2]) for p in range(0, N - SR // 2, SR // 2)]); print('trechos quase mudos (< -52 dB):', [round(i / 2, 1) for i in np.where(J < -52)[0]][:20]); del resto
bruto = SAI + '.f32'; mix.tofile(bruto); ent = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', bruto]
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *ent, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float([l for l in r.splitlines() if ' I:' in l][-1].split()[1]); print('antes', I, 'LUFS')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.84:attack=4:release=60:level=disabled,aresample=48000', '-c:a', 'flac', SAI], check=True); Path(bruto).unlink()
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', SAI, '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; print([l.strip() for l in r.splitlines() if ' I:' in l or 'Peak:' in l or 'LRA:' in l], SAI)
