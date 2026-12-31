#!/usr/bin/env python3
"""R$ 100 PRA CADA IA: junta vozes, efeitos e música num arquivo só (roda na nuvem).  Uso: empresa_audio.py <pasta som> <saida.flac>"""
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
GRAVADO = dict(fogo=('fogo_510767', 1.0, 15.0, -14, ''), sirene=('sirene_469411', 0.2, 11.5, -18, 'lowpass=f=1500,'), papel=('papel_390863', 4.6, 2.2, -10, 'highpass=f=250,afftdn=nr=12:nf=-60,'), folha=('papel_390863', 3.0, 0.8, -12, 'highpass=f=250,afftdn=nr=12:nf=-60,'), chapa=('chapa_163998', 6.0, 17.0, -15, ''), impacto=('impacto_754420', 0.0, 3.2, -5, ''), rebobina=('rebobina_815689', 12.0, 0.9, -7, ''), cidade=('cidade_723696', 20.0, 60.0, -20, ''),
    data=('chave_451933', 0.15, 0.4, -15, ''), manda=('manda_760370', 0.0, 0.6, -15, ''), vibra=('vibra_476836', 0.0, 0.65, -16, ''), carimbo=('carimbo_470710', 0.48, 0.5, -8, ''), caixa=('caixa_209578', 0.0, 1.0, -17, ''), coro=('coro_274121', 0.25, 2.9, -15, ''), disjuntor=('chave_451933', 1.5, 0.5, -11, ''), chiado=('chiado_436791', 0.0, 0.6, -9, ''), passos=('passos_789609', 0.0, 3.5, -16, ''), rasgo=('rasgo_181773', 0.4, 1.0, -10, ''), papelada=('papelada_416416', 0.0, 0.48, -10, ''), mala=('mala_728897', 0.0, 0.33, -12, ''), vidro=('vidro_608677', 0.0, 0.7, -10, ''),
    notas=('notas_178097', 0.0, 3.1, -17, ''), trovao=('trovao_338091', 0.55, 6.0, -9, ''), chuva=('chuva_572701', 2.0, 55.0, -21, ''), gaveta=('gaveta_202531', 0.85, 1.4, -12, ''), corte=('corte_342541', 0.0, 0.85, -10, 'highpass=f=200,afftdn=nr=10:nf=-60,'), desliga=('desliga_467200', 0.1, 0.5, -14, ''), inseto=('inseto_266014', 0.0, 2.4, -18, 'highpass=f=400,afftdn=nr=14:nf=-62,'), carro=('carro_429405', 3.0, 12.0, -21, ''), publico=('publico_757318', 1.0, 9.0, -22, ''), flash=('flash_232130', 0.55, 1.2, -16, ''), flash2=('obtur_516484', 6.9, 2.3, -19, ''), arromba=('arromba_389811', 0.36, 1.2, -8, ''), batida=('batida_773833', 0.2, 1.0, -7, ''),
    servo=('servo_875419', 0.0, 1.05, -17, ''), falha=('neon_881763', 0.0, 1.35, -15, ''), apaga=('disjuntor_886834', 0.0, 2.2, -10, ''), esteira=('esteira_519027', 6.0, 22.0, -25, ''), vento=('vento_525292', 15.0, 29.0, -22, ''),
    torcida=('torcida_400590', 0.0, 4.8, -15, ''), gelo=('freezer_593987', 0.02, 1.2, -11, ''), whoosh=('vara_352719', 0.05, 0.48, -14, ''), caneta=('caneta_173081', 0.35, 1.5, -12, 'highpass=f=180,'),
    fogos=('fogos_235338', 2.0, 40.0, -19, ''), rolha=('rolha_467195', 0.0, 2.0, -9, ''), tintim=('tintim_673315', 0.0, 1.3, -13, ''), tique=('tique_369870', 0.0, 30.0, -21, ''))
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
MAPA = dict(crime=('mus_alley', 0.0), rua=('mus_crypto', 0.0), **{k: (f'mus_{k}', 0.0) for k in 'hard disco espia lobby doca dames misterio complexo fim robo duelo piano pedido'.split()}); L = m['musicas'] + [dict(id='silencio', t=m['dur'], vol=0)]
for a, b in zip(L, L[1:]):
    if a['id'] == 'silencio': continue
    f, ini = MAPA[a['id']]; x = ler(SOM / f'{f}.mp3'); n = int((b['t'] - a['t']) * SR); y = volta(x[int(ini * SR):], n); y *= db(-23 - rms(y)) * a['vol']; fi, fo = int(0.03 * SR), int(0.25 * SR); y[:fi] *= np.linspace(0, 1, fi)[:, None]; y[-fo:] *= np.linspace(1, 0, fo)[:, None]; poe(mus, y, a['t'])
g = np.zeros_like(fala); v = 0.0
for i, k in enumerate(np.maximum.reduce([np.roll(fala, -q) for q in range(0, 13, 3)])): v += (k - v) * (0.16 if k > v else 0.022); g[i] = v
mus *= db(-8 * np.interp(np.arange(N) / 480, np.arange(len(g)), g))[:, None]; efe *= db(-7 * np.interp(np.arange(N) / 480, np.arange(len(g)), g))[:, None]
# ambiente: a cidade à noite, gravada
rel = gravado('cidade'); amb = np.tile(rel, (N // len(rel) + 1, 1))[:N] * db(-4)
mix = voz + efe + mus + amb; print('vozes %.1f dB música %.1f dB' % (rms(voz[np.abs(voz).max(1) > 0.001]), rms(mus)))
for f in m['sons']:
    if f['tipo'] == 'voz': a, b = int(f['t'] * SR), int((f['t'] + f['d']) * SR); print('  %6.1fs %-9s voz %.1f  folga %.1f dB' % (f['t'], f['q'], rms(voz[a:b]), rms(voz[a:b]) - rms((efe + mus + amb)[a:b])))
br = SAI + '.f32'; mix.astype(np.float32).tofile(br); ent = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', br]
medir = lambda *e: [l.strip() for l in subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *e, '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr.splitlines() if ' I:' in l or 'Peak:' in l]  # noqa: E731
I = float(medir(*ent)[0].split()[1]); subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-af', f'volume={-14 - I:.2f}dB,alimiter=limit=0.84:attack=4:release=60:level=disabled,aresample=48000', '-c:a', 'flac', SAI], check=True); Path(br).unlink(); print(medir('-i', SAI))
