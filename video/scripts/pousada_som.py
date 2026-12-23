# som da fuga: chuva, trovao, cada pisada no quadro certo, susto, panelas, porta, coracao e musica
# uso: python3 pousada_som.py eventos.json <pasta sfx> <pasta musica> saida.wav
import json, subprocess, sys
import numpy as np
E = json.load(open(sys.argv[1])); SFX, MUS, SAI = sys.argv[2:5]
R = 48000; DUR = E['DUR']; N = int(DUR * R); MIX = np.zeros((N, 2)); G = np.random.default_rng(7)
T = lambda d: np.arange(int(d * R)) / R
def poe(x, t, vol=1.0, pan=0.0):
    x = np.asarray(x, float); x = np.stack([x, x], 1) if x.ndim == 1 else x
    a = int(t * R); c = max(0, -a); a = max(0, a); n = min(len(x) - c, N - a)
    if n <= 0: return
    p = np.clip(pan, -0.85, 0.85); g = np.array([np.sqrt((1 - p) / 2), np.sqrt((1 + p) / 2)]) * np.sqrt(2)
    MIX[a:a + n] += x[c:c + n] * g * vol
def filtro(x, lo=None, hi=None, ordem=4):
    f = np.fft.rfftfreq(len(x), 1 / R); m = np.ones_like(f)
    if lo: m *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-6)) ** (2 * ordem))
    if hi: m *= 1 / np.sqrt(1 + (f / hi) ** (2 * ordem))
    return np.fft.irfft(np.fft.rfft(x) * m, len(x))
ruido = lambda d: G.standard_normal(int(d * R))
norm = lambda x: x / (np.abs(x).max() + 1e-9)
env = lambda n, a, d: np.minimum(1, np.arange(n) / R / a) * np.exp(-np.maximum(0, np.arange(n) / R - a) / d)
def arq(p, ini=0.0, dur=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(ini)] + (['-t', str(dur)] if dur else []) + ['-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(R), '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
sfx = lambda n: (lambda x: x / (np.abs(x).max() + 1e-9))(arq(f'{SFX}/{n}.mp3'))
curva = lambda pts: np.interp(np.arange(N) / R, [p[0] for p in pts], [p[1] for p in pts])
# chuva: aberta la fora, abafada dentro da casa, no telhado do deposito
seg = ruido(DUR + 1)[:N]; aberta = norm(filtro(seg, 700, 9000, 1)); surda = norm(filtro(ruido(DUR + 1)[:N], 60, 520, 1)); lado = norm(filtro(ruido(DUR + 1)[:N], 900, 7000, 1))
fora = curva([(0, 0.0), (0.5, 1), (4.2, 1), (5.4, 0.12), (21.6, 0.12), (22.2, 0.95), (23.7, 0.95), (23.85, 0.22), (30.0, 0.22), (30.05, 0), (33, 0)])
dentro = curva([(0, 0), (4.2, 0.1), (5.4, 1), (21.6, 1), (22.2, 0.3), (23.8, 0.6), (30.0, 0.9), (30.05, 0), (33, 0)])
MIX[:, 0] += (aberta * 0.75 + lado * 0.35) * fora * 0.30 + surda * dentro * 0.26; MIX[:, 1] += (aberta * 0.75 - lado * 0.35) * fora * 0.30 + surda * dentro * 0.26
for k in range(int(6.2 * 26)):  # pingos no telhado do deposito
    t = 23.85 + G.random() * 6.1; d = T(0.03); poe(np.sin(2 * np.pi * (900 + 1500 * G.random()) * d) * np.exp(-d / 0.005), t, 0.012 + 0.02 * G.random(), G.random() * 1.4 - 0.7)
# trovao
for i, (t, f) in enumerate(E['RAIOS']):
    n = int(3.2 * R); estalo = filtro(ruido(3.2), 250, 7000, 1) * env(n, 0.002, 0.10) + 0.5 * filtro(ruido(3.2), 250, 4000, 1) * np.where(np.arange(n) > 0.09 * R, env(n, 0.13, 0.16), 0)
    ronco = filtro(ruido(3.2), 28, 170, 2) * env(n, 0.05, 0.85) * (0.6 + 0.4 * np.abs(np.interp(np.arange(n) / R, np.linspace(0, 3.2, 22), G.standard_normal(22)))); corte = min(n, int((E['FIM'] - t) * R)) if t < E['FIM'] else n
    x = norm(estalo) * 0.55 + norm(ronco) * 0.9; poe(x[:corte], t + (0.02 if t > 27 or 7 < t < 8 else 0.07), 0.62 * f, [-0.2, 0.25, 0, 0.3, 0, 0][i])
# apagao: a chave cai comodo por comodo e a luz morre
for i in range(5):
    d = T(0.12); poe(norm(filtro(ruido(0.12), 900, 5000, 1) * np.exp(-d / 0.008)) * 0.5 + np.sin(2 * np.pi * 95 * d) * np.exp(-d / 0.04), 3.86 + i * 0.17, 0.42, 0.7 - i * 0.35)
d = T(1.1); poe(np.sin(2 * np.pi * np.cumsum(130 * np.exp(-d * 1.7) + 24) / R) * np.exp(-d / 0.5), 3.95, 0.3)
clique = lambda: norm(filtro(ruido(0.03), 1800, 9000, 1) * np.exp(-T(0.03) / 0.0025)); [poe(clique(), t, 0.3) for t in (4.74, 4.83, 24.0, 24.12)]
# pisadas: madeira, agua no jardim, e o tamborzinho das pernas girando no lugar
def pisa(forte, bota):
    n = int(0.16 * R); d = np.arange(n) / R; f0 = 74 if bota else 98; return np.sin(2 * np.pi * np.cumsum(f0 * (0.65 + 0.35 * np.exp(-d / 0.02))) / R) * np.exp(-d / (0.045 if bota else 0.032)) * (0.95 if bota else 0.7) + norm(filtro(ruido(0.16), 500 if bota else 900, 3600, 1) * np.exp(-d / 0.011)) * (0.34 if forte else 0.2)
def agua(): n = int(0.22 * R); d = np.arange(n) / R; return norm(filtro(ruido(0.22), 1100, 8500, 1) * np.minimum(1, d / 0.006) * np.exp(-d / 0.05))
def bongo(f): d = T(0.14); return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.55 * np.exp(-d / 0.012))) / R) * np.exp(-d / 0.04)
k = 0
for p in E['passos']:
    pan = 0.0 if p['quem'] == 'h' else (p['x'] - p['hx']) / 5; v = (0.34 if p['corre'] else 0.17) * (1.05 if p['quem'] == 'v' else 1) * (0.9 + 0.2 * G.random())
    if p['quem'] == 'h' and 11.9 <= p['t'] < 12.42: poe(bongo(300 if k % 2 else 390), p['t'], 0.5, 0.25 if k % 2 else -0.25); k += 1; continue
    if p['x'] > 14.6 and p['p'][2] > 2.2 or 10.6 < p['x'] < 14.5: poe(agua(), p['t'], v * 0.62, pan); poe(pisa(False, p['quem'] == 'v'), p['t'], v * 0.45, pan)
    else: poe(pisa(p['corre'], p['quem'] == 'v'), p['t'], v, pan)
# rangido da porta
d = T(1.0); tr = np.zeros(len(d)); t = 0.0
while t < 0.95: tr[int(t * R)] = 0.5 + 0.5 * G.random(); t += 1 / (38 + 75 * t + 10 * G.random())
rang = sum(np.convolve(tr, np.sin(2 * np.pi * f * T(0.03)) * np.exp(-T(0.03) / 0.006))[:len(d)] * a for f, a in ((640, 1), (1180, 0.8), (1990, 0.5), (2900, 0.25))); poe(norm(rang) * np.interp(d, [0, 0.1, 0.8, 1], [0, 1, 0.8, 0]), 9.42, 0.24, -0.5)
# acordes de susto: metais graves + cordas dissonantes
def acorde(notas, dur, ata, cai, brilho=3200):
    d = T(dur); x = sum(sum(((2 * ((f * (1 + e) * d + G.random()) % 1) - 1)) for e in (-0.004, 0.0, 0.005)) for f in notas); return norm(filtro(x, 40, brilho, 1)) * np.minimum(1, d / ata) * np.exp(-np.maximum(0, d - ata) / cai)
m = lambda n: 440 * 2 ** ((n - 69) / 12)
poe(acorde([m(26), m(38), m(39), m(45)], 2.0, 0.006, 0.55, 2200), 7.76, 0.42)
d = T(1.0); guincho = norm(sum((2 * ((m(n) * d * (1 + 0.004 * np.sin(2 * np.pi * 7 * d + n)) + G.random()) % 1) - 1) for n in (86, 87, 92, 93, 98))) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 9.5 * d))) * np.exp(-d / 0.45); poe(filtro(guincho, 700, 8000, 1), E['SUSTO'], 0.26); poe(acorde([m(29), m(41), m(42), m(48)], 1.6, 0.004, 0.4, 2600), E['SUSTO'], 0.5)
# grito de desenho: pregas vocais + formantes de "a"
d = T(0.92); f = np.interp(d, [0, 0.1, 0.55, 0.92], [430, 690, 640, 400]) * (1 + 0.035 * np.sin(2 * np.pi * 7.5 * d)); g = 2 * ((np.cumsum(f) / R) % 1) - 1 + 0.12 * ruido(0.92); a = sum(filtro(g, c * 0.86, c * 1.16, 3) * v for c, v in ((850, 1.0), (1350, 0.75), (2850, 0.4))); poe(norm(a) * np.interp(d, [0, 0.03, 0.7, 0.92], [0, 1, 0.8, 0]), 11.42, 0.34, -0.15)
# corrimao, cadeira, mesa, tapa no ar, panelas, tombo, porta
ap = sfx('slide-whistle-fall'); poe(ap[:int(1.05 * R)] * np.interp(np.arange(min(len(ap), int(1.05 * R))) / R, [0, 0.95, 1.05], [1, 1, 0])[:, None], E['CORRIMAO'], 0.3); poe(pisa(True, True), 14.62, 0.6)
n = int(0.4 * R); d = np.arange(n) / R; mad = sum(np.sin(2 * np.pi * f * d + G.random() * 6) * np.exp(-d / t) for f, t in ((210, 0.05), (365, 0.045), (590, 0.03), (980, 0.02))); [poe(norm(mad) * 0.8 + norm(filtro(ruido(0.4), 600, 5000, 1) * np.exp(-d / 0.012)) * 0.5, E['CADEIRA'] + t, v, -0.1) for t, v in ((0.04, 0.42), (0.36, 0.5), (0.47, 0.25))]
tt = sfx('tic-tac'); poe(tt[:int(1.55 * R)], 17.62, 0.5)
def guincha(): d = T(0.13); return np.sin(2 * np.pi * np.cumsum(np.interp(d, [0, 0.13], [1150, 1720])) / R) * np.sin(np.pi * d / 0.13) * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 90 * d)))
for t, p in ((17.64, 0.4), (17.76, -0.4), (18.16, 0.4), (18.28, -0.4), (18.72, 0.4), (18.84, -0.4), (19.1, 0.4), (19.22, -0.4)): poe(guincha(), t, 0.10, p)
w = sfx('whoosh'); i = int(np.argmax(np.abs(w).max(1))); poe(w, 19.5 - i / R, 0.34, -0.2)
def panela(f0): d = T(1.3); return norm(sum(np.sin(2 * np.pi * f0 * r * d + G.random() * 6) * np.exp(-d / (0.5 / r ** 0.6)) * a for r, a in ((1, 1), (1.52, 0.8), (2.31, 0.7), (3.17, 0.55), (4.6, 0.4), (6.1, 0.3))) + 0.3 * norm(ruido(1.3)) * np.exp(-d / 0.004))
for i, f in enumerate((520, 690, 455)):
    b = E['PANELAS'] + 0.5 + i * 0.13; [poe(panela(f * k), b + x, v, 0.1 * i) for x, v, k in ((0, 0.24, 1), (0.36, 0.10, 1.01), (0.62, 0.05, 1.02))]
poe(sfx('swoosh-air'), E['ROLA'] - 0.05, 0.26); n = int(0.8 * R); d = np.arange(n) / R; [poe(norm(filtro(ruido(0.8), 350, 7000, 1) * np.minimum(1, d / 0.01) * np.exp(-d / 0.14)), E['ROLA'] + t, v) for t, v in ((0.3, 0.34), (0.5, 0.26))]; [poe(bongo(700 + 900 * G.random()), E['ROLA'] + 0.45 + 0.5 * G.random(), 0.05, G.random() - 0.5) for _ in range(14)]
po = sfx('batida-porta'); i = int(np.argmax(np.abs(po).max(1))); poe(po, E['PORTA'] + 0.19 - i / R, 0.75, -0.25); d = T(0.5); poe(np.sin(2 * np.pi * np.cumsum(62 * (0.6 + 0.4 * np.exp(-d / 0.03))) / R) * np.exp(-d / 0.11), E['PORTA'] + 0.19, 0.7)
# deposito: zumbido grave, coracao que aperta, respiracao e os passos la fora
d = T(4.6); poe(norm(sum(np.sin(2 * np.pi * f * d + p) for f, p in ((49, 0), (51.9, 1), (73.4, 2), (98.7, 3)))) * np.interp(d, [0, 1.2, 3.2, 3.75, 4.6], [0, 0.6, 1, 0.12, 0]), 23.75, 0.17)
def tum(): d = T(0.24); return np.sin(2 * np.pi * np.cumsum(54 * (0.7 + 0.6 * np.exp(-d / 0.02))) / R) * np.exp(-d / 0.07)
for t, v in ((24.45, 0.4), (25.2, 0.5), (25.8, 0.45), (26.4, 0.58), (26.9, 0.5)): poe(tum(), t, v); poe(tum(), t + 0.19, v * 0.75)
for t in (24.3, 25.35, 26.5): d = T(0.42); s = np.sin(np.pi * d / 0.42) ** 1.5; poe(norm(filtro(ruido(0.42), 900, 2600, 1)) * s, t, 0.045); poe(norm(filtro(ruido(0.42), 500, 1700, 1)) * s, t + 0.5, 0.05)
# suspiro de alivio, com a voz descendo, e o silencio antes do trovao
d = T(0.62); s = np.minimum(1, d / 0.09) * np.exp(-np.maximum(0, d - 0.12) / 0.2); f = np.interp(d, [0, 0.12, 0.62], [250, 232, 150]); g = 2 * ((np.cumsum(f) / R) % 1) - 1; poe((norm(filtro(g, 220, 900, 2)) * 0.45 + norm(filtro(ruido(0.62), 500, 3000, 1)) * 0.7) * s, E['ALIVIO'] + 0.1, 0.16)
# revelacao: pancada, cordas e tres notas de caixinha de musica
poe(acorde([m(23), m(35), m(36), m(42), m(47)], 1.7, 0.005, 0.75, 3000), E['REVELA'], 0.6); d = T(1.4); poe(filtro(norm(sum((2 * ((m(n) * d + G.random()) % 1) - 1) for n in (83, 84, 89, 90))) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * d)) * np.exp(-d / 0.55), 600, 7000, 1), E['REVELA'], 0.17)
# a lamina sobe com um tinido e o golpe comeca bem no corte
d = T(0.9); lam = sum(np.sin(2 * np.pi * f * d + p) * np.exp(-d / c) * a for f, c, a, p in ((2890, 0.42, 1, 0), (4310, 0.3, 0.7, 1), (6120, 0.2, 0.5, 2), (7480, 0.12, 0.4, 3))) * np.minimum(1, d / 0.05); poe(lam, 29.28, 0.075, 0.3); iw = int(np.argmax(np.abs(w).max(1))); poe(w[max(0, iw - int(0.17 * R)):], 29.86, 0.4, 0.15)
def caixinha(f): d = T(1.0); return sum(np.sin(2 * np.pi * f * r * d) * np.exp(-d / t) * a for r, t, a in ((1, 0.4, 1), (3.01, 0.16, 0.4), (6.2, 0.06, 0.25)))
for t, nn in ((28.98, 88), (29.2, 85), (29.42, 82)): poe(caixinha(m(nn))[:int(max(0.05, E['FIM'] - t) * R)], t, 0.13, 0.3)
MIX[int(E['FIM'] * R):] = 0
for t, v in ((30.45, 0.7), (31.25, 0.95)): d = T(1.4); poe(np.sin(2 * np.pi * np.cumsum(46 * (0.7 + 1.1 * np.exp(-d / 0.025))) / R) * np.exp(-d / 0.3) + 0.35 * norm(filtro(ruido(1.4), 120, 2400, 1)) * np.exp(-d / 0.05), t, v)
# musica: comeca num ataque forte da propria faixa, para a pancada cair junto com a cena
def ataque(x, a, b):
    q = int(0.01 * R); e = np.sqrt((x[:len(x) // q * q].reshape(-1, q, 2) ** 2).mean((1, 2))); f = np.maximum(0, np.log(e[2:] + 1e-4) - np.log(e[:-2] + 1e-4)) * e[2:]; i = int(a / 0.01) + int(np.argmax(f[int(a / 0.01):int(b / 0.01)])); return i * 0.01
def musica(nome, t0, t1, a, b, vol, ent=0.02, sai=0.03):
    x = arq(f'{MUS}/{nome}.mp3', 0, 90); s = ataque(x, a, b); y = x[int(s * R):int((s + t1 - t0) * R)].copy(); n = len(y); r = np.sqrt((y ** 2).mean()); y *= np.interp(np.arange(n) / R, [0, ent, (t1 - t0) - sai, t1 - t0], [0, 1, 1, 0])[:, None] / (r + 1e-9); poe(y, t0, vol); print(f'{nome}: {t0:.2f}-{t1:.2f}s a partir de {s:.2f}s da faixa'); return s
musica('investigations', 4.95, 11.3, 0, 12, 0.062, 0.25, 0.05); s = musica('run-amok', 12.38, 17.52, 2, 40, 0.088); musica('run-amok', 19.2, E['PORTA'] + 0.2, s + 5.0, s + 20, 0.092)
# teto: segura os picos sem achatar, e volume final em -14 LUFS (medido pelo ffmpeg)
MIX = np.tanh(MIX * 1.05) / 1.05; import wave
def grava(p, x):
    w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
def lufs(p): s = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = s[s.rindex('Summary'):]; return float(s.split('I:')[1].split('LUFS')[0]), float(s.split('Peak:')[1].split('dBFS')[0])
for _ in range(3):
    grava(SAI, MIX); l, pk = lufs(SAI); print(f'{l:.1f} LUFS, pico {pk:.1f} dBFS'); g = 10 ** ((-14 - l) / 20)
    if abs(-14 - l) < 0.3: break
    MIX = MIX * g; a = np.abs(MIX); MIX = np.where(a > 0.7, np.sign(MIX) * (0.7 + 0.19 * np.tanh((a - 0.7) / 0.19)), MIX)
