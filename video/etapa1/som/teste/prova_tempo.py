# prova_tempo.py <pasta de trabalho>: confere o monta_som com uma biblioteca falsa (um clique por arquivo), onde da para saber a resposta certa
import sys, os, json, subprocess, re, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import monta_som as M
from monta_som import SR, grava, lufs, pico_real, tom
W = sys.argv[1]; B = f'{W}/falsa'; os.makedirs(B, exist_ok=True); rng = np.random.default_rng(1); ruim = 0
def diz(ok, t):
    global ruim; ruim += not ok; print('PASSOU' if ok else 'FALHOU', t, flush=True)
def ff(p): s = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = s[s.rindex('Summary'):]; return float(re.search(r'I:\s+(\S+) LUFS', s)[1]), float(re.search(r'Peak:\s+(\S+) dBFS', s)[1])

t = np.arange(20 * SR) / SR; s = .1 * np.sin(2 * np.pi * 997 * t); diz(abs(lufs(np.stack([s, s], 1)) + 20) < .1, f'seno de -20 dBFS nos dois lados: {lufs(np.stack([s, s], 1)):.2f} LUFS (certo: -20)')
X = np.fft.rfft(rng.normal(size=(20 * SR, 2)), axis=0); f = np.fft.rfftfreq(20 * SR, 1 / SR); z = np.fft.irfft(X / np.sqrt(np.maximum(f, 20))[:, None], axis=0); z *= .3 / np.abs(z).max(); z[:5 * SR] *= .1; grava(f'{W}/rosa.wav', z); a, b = ff(f'{W}/rosa.wav')
diz(abs(lufs(z) - a) < .2, f'volume do ruido de teste: {lufs(z):.2f} aqui, {a} no ffmpeg'); diz(abs(pico_real(z) - b) < .3, f'pico real: {pico_real(z):.2f} aqui, {b} no ffmpeg')
y = tom(s[:SR], 12); diz(len(y) == SR // 2 and abs(np.argmax(np.abs(np.fft.rfft(y))) * 2 - 1994) < 4, f'uma oitava acima: {len(y)} amostras, {np.argmax(np.abs(np.fft.rfft(y))) * 2} Hz')

c = np.zeros(480); c[:3] = (.1, .5, .1); I = []
for fam in {c[0] for v in M.EVENTOS.values() for c in v}:
    for k in range(4): os.makedirs(f'{B}/{fam}', exist_ok=True); grava(f'{B}/{fam}/{fam}_{k:02d}.wav', c); I.append(dict(arquivo=f'{fam}/{fam}_{k:02d}.wav', familia=fam))
for fam, g in M.CAMA: os.makedirs(f'{B}/{fam}', exist_ok=True); grava(f'{B}/{fam}/{fam}_01.wav', z[6 * SR:12 * SR, 0]); I.append(dict(arquivo=f'{fam}/{fam}_01.wav', familia=fam))
json.dump(dict(sons=I), open(f'{B}/indice.json', 'w')); q = 30; N = 300; ap = np.zeros((N, 8), bool); pt = np.zeros((N, 8, 3)); certo = []
for i in range(8):                                                                                           # cada pata desce a 0,35 m/s e encosta num instante conhecido, fora da grade de quadros
    pt[:, i, 0] = -.3 + .6 * i / 7; pt[:, i, 2] = .02
    for n in range(4):
        t0 = .7 + i * .29 + n * 2.3 + float(rng.uniform(0, 1 / q)); k = int(np.ceil(t0 * q)); certo.append((t0, i)); T = np.arange(max(0, k - 2), k) / q; pt[max(0, k - 2):k, i, 2] = (t0 - T) * .35; fim = min(N, k + 20); pt[k:fim, i, 2] = 0; ap[k:fim, i] = True
np.savez(f'{W}/falsa.npz', qps=q, pecas=np.array(['corpo']), mundo=np.tile(np.eye(4, dtype=np.float32), (N, 1, 1, 1)), ponta=pt.astype(np.float32), apoio=ap); json.dump([dict(ini=0, fim=99, pos=[0, -.9, .03], alvo=[0, 0, .03], campo=40)], open(f'{W}/falsa.json', 'w'))
T, m, R = M.monta(B, f'{W}/falsa.npz', None, f'{W}/falsa.json'); P = m.b['patas']; e = []; certo.sort()
for t0, i in certo: a = int((t0 - .02) * SR); e.append((a + np.abs(P[a:a + int(.04 * SR)]).sum(1).argmax()) / SR - t0)
e = np.array(e) * 1000; diz(R['toques'] == 32 and np.abs(e).max() < 1.5, f'{R["toques"]} toques de 32; erro de tempo: pior {np.abs(e).max():.2f} ms, medio {e.mean():.2f} ms')
L = []
for t0, i in certo: a = int((t0 - .005) * SR); v = (P[a:a + 960] ** 2).sum(0); L.append((pt[0, i, 0], 10 * np.log10((v[1] + 1e-12) / (v[0] + 1e-12))))
L = np.array(L); diz(np.corrcoef(L.T)[0, 1] > .95 and L[L[:, 0] > .1, 1].min() > 0 > L[L[:, 0] < -.1, 1].max(), f'lado: ponto a direita soa a direita (direita - esquerda vai de {L[:, 1].min():.1f} a {L[:, 1].max():.1f} dB)')
d = [f for f in m.feito if f['evento'] == 'toque' and f['arquivo'].startswith('pata_areia')]; rep = [a['arquivo'] == b['arquivo'] for a, b in zip(d, d[1:])]; diz(not any(rep), f'nenhuma gravacao repetida em seguida ({len(d)} toques)')
T2, _, _ = M.monta(B, f'{W}/falsa.npz', None, f'{W}/falsa.json'); diz(np.array_equal(T, T2), 'mesma semente, mesma trilha'); cam = M.Camera([dict(ini=0, fim=9, pos=[0, -.9, .03], alvo=[0, 0, .03], campo=40)]); diz(cam.ve((.9 * np.tan(np.radians(20)), 0, .03), 1)[0] > .99, 'borda da imagem = posicao 1')
sys.exit(ruim > 0)
