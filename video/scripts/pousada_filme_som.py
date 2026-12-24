"""Som do filme da pousada: vozes, passos na hora certa, efeitos feitos aqui mesmo, chuva por cômodo e música que abaixa quando alguém fala.
Uso: pousada_filme_som.py <pasta roteiro> <pasta musicas> <saida.flac>   |   pousada_filme_som.py --lista (arquivo|título das músicas)"""
import json, subprocess, sys
from pathlib import Path
MUSICAS = {'suspense': ['Spy Glass', 'Ghost Story'], 'investiga': ['Investigations', 'Cool Vibes'], 'sorrateiro': ['Sneaky Snitch', 'Comic Plodding', 'Mischief Maker', 'Marty Gots a Plan', 'Sneaky Adventure'], 'tensao': ['Gathering Darkness', 'Deadly Roulette'], 'correria': ['Run Amok', 'Faster Does It'], 'reuniao': ['Covert Affair', 'Hidden Agenda', 'Dances and Dames'], 'final': ['Merry Go', 'Plucky Daisy'], 'cafe': ['Plucky Daisy'], 'ternura': ['Bittersweet', 'Dreamy Flashback'], 'rei': ['Hall of the Mountain King']}
arqm = lambda n: n.lower().replace(' ', '-')  # noqa: E731
if sys.argv[1] == '--lista': print('\n'.join(sorted({f'{arqm(n)}|{n}' for L in MUSICAS.values() for n in L}))); raise SystemExit
import numpy as np  # noqa: E402
D, MUS, SAI = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; SR = 48000; M = json.loads((D / 'mixagem.json').read_text()); R = json.loads((D / 'roteiro.json').read_text())['cenas']; PIS = json.loads((D / 'pisadas.json').read_text())
N = int(M['dur'] * SR); G = np.random.default_rng(7); T = lambda d: np.arange(int(d * SR)) / SR; db = lambda v: 10 ** (v / 20)  # noqa: E731
voz, efe, mus, amb = (np.zeros((N, 2), np.float32) for _ in range(4))
def ler(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def poe(bus, x, t, vol=1.0, pan=0.0):
    x = np.asarray(x, np.float32); x = np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x; a = int(t * SR); c = max(0, -a); a = max(0, a); n = min(len(x) - c, N - a)
    if n > 0: g = np.array([np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)], np.float32) * np.float32(np.sqrt(2) * vol); bus[a:a + n] += x[c:c + n] * g
def filtro(x, lo=None, hi=None, o=4):
    f = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones_like(f)
    if lo: m *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-6)) ** (2 * o))
    if hi: m *= 1 / np.sqrt(1 + (f / hi) ** (2 * o))
    return np.fft.irfft(np.fft.rfft(x) * m, len(x))
ru = lambda d: G.standard_normal(int(d * SR)); no = lambda x: x / (np.abs(x).max() + 1e-9); se = lambda f, d, c, a=1.0: a * np.sin(2 * np.pi * f * T(d) + G.random() * 6) * np.exp(-T(d) / c); des = lambda f0, k, q, d: np.sin(2 * np.pi * np.cumsum(f0 * (0.65 + k * np.exp(-T(d) / q))) / SR)  # noqa: E731
nota = lambda n: 440 * 2 ** ((n - 69) / 12)  # noqa: E731
def acorde(L, dur, cai, hi): d = T(dur); return no(filtro(sum(2 * ((nota(n) * (1 + e) * d + G.random()) % 1) - 1 for n in L for e in (-0.004, 0, 0.005)), 40, hi, 1)) * np.minimum(1, d / 0.005) * np.exp(-d / cai)
def trovao():
    n = 3.4; d = T(n); return no(filtro(ru(n), 250, 7000, 1) * np.exp(-d / 0.1)) * 0.5 + no(filtro(ru(n), 28, 170, 2) * np.minimum(1, d / 0.05) * np.exp(-d / 0.9) * (0.6 + 0.4 * np.abs(np.interp(d, np.linspace(0, n, 22), G.standard_normal(22))))) * 0.9
def agua():
    d = T(1.7); x = filtro(ru(1.7), 180, 1400) * np.exp(-d * 5.5) * 1.3 + filtro(ru(1.7), 900, 7000) * np.exp(-d * 3.2) * np.clip(d / 0.03, 0, 1) * 0.5; x = no(x) * 0.8 + des(48, 1.6, 0.06, 1.7) * np.exp(-d * 9) * 0.8
    for _ in range(12): i = int(G.uniform(0.25, 1.4) * SR); u = T(0.05); x[i:i + len(u)] += (np.sin(2 * np.pi * (G.uniform(380, 900) * u + 4200 * u * u)) * np.hanning(len(u)) * 0.2)[:len(x) - i]
    return x
def quac(f0=430): d = T(0.24); f = f0 * np.interp(d, [0, 0.05, 0.24], [0.85, 1.12, 0.8]); g = 2 * ((np.cumsum(f) / SR) % 1) - 1 + 0.15 * ru(0.24); return no(sum(filtro(g, c * 0.85, c * 1.15, 3) * a for c, a in ((1050, 1), (1700, 0.8), (2900, 0.4)))) * np.interp(d, [0, 0.015, 0.17, 0.24], [0, 1, 0.8, 0])
def metal(f0, d=1.5): return no(sum(se(f0 * r, d, 0.55 / r ** 0.6, a) for r, a in ((1, 1), (1.52, 0.8), (2.31, 0.7), (3.17, 0.55), (4.6, 0.4), (6.1, 0.3))))
def carimbo(): d = T(0.3); return des(82, 0.9, 0.02, 0.3) * np.exp(-d / 0.05) + no(filtro(ru(0.3), 400, 4500, 1) * np.exp(-d / 0.012)) * 0.5
def junta(d, *P):
    x = np.zeros(int(d * SR))
    for t, y, v in P: i = int(t * SR); k = min(len(y), len(x) - i); x[i:i + k] += y[:k] * v
    return x
tique = lambda f: no(filtro(ru(0.04), f, f * 3, 1) * np.exp(-T(0.04) / 0.004))  # noqa: E731
SOM = dict(
    carimbo=carimbo, relogio=lambda: junta(0.9, *[(i * 0.21, tique(1800 if i % 2 else 2500), 0.8) for i in range(4)]), trovao=trovao, agua=agua, pato=lambda: junta(0.95, (0, quac(), 1), (0.33, quac(400), 0.9), (0.6, quac(370), 0.6)),
    papel=lambda: no(filtro(ru(0.32), 1500, 9000, 1) * np.abs(np.interp(T(0.32), np.linspace(0, 0.32, 15), G.random(15))) * np.sin(np.pi * T(0.32) / 0.32)) * 0.7, zunido=lambda: no(filtro(ru(0.34), 500, 3200, 1)) * np.sin(np.pi * T(0.34) / 0.34) ** 2.2,
    pancada=lambda: junta(1.8, (0, metal(610), 0.8), (0, des(70, 1.2, 0.02, 0.4) * np.exp(-T(0.4) / 0.08), 0.9), (0, no(filtro(ru(0.05), 800, 7000, 1) * np.exp(-T(0.05) / 0.005)), 0.6)), queda=lambda: junta(0.8, (0, carimbo(), 1), (0.16, carimbo(), 0.6), (0.27, carimbo(), 0.3)),
    impacto=lambda: junta(2, (0, acorde([26, 38, 39, 45], 2, 0.6, 2400), 0.8), (0, des(46, 1.5, 0.025, 1) * np.exp(-T(1) / 0.25), 0.8)), apagar=lambda: junta(1.3, (0, carimbo(), 0.8), (0.02, np.sin(2 * np.pi * np.cumsum(130 * np.exp(-T(1.2) * 1.7) + 24) / SR) * np.exp(-T(1.2) / 0.5), 0.7)), acender=lambda: junta(0.8, (0, tique(1500), 0.8), (0.07, tique(1500), 0.6), (0.14, tique(1100), 1), (0.14, se(120, 0.6, 0.2), 0.3)),
    sineta=lambda: junta(1.6, (0, metal(1450, 1.2), 0.5), (0.2, metal(1450, 1.2), 0.6)), ding=lambda: junta(1.2, (0, se(1318, 1.1, 0.3) + se(2637, 1.1, 0.16, 0.4), 0.5), (0.1, se(1976, 1.0, 0.35) + se(3951, 1.0, 0.16, 0.3), 0.5)), erro=lambda: junta(1.3, *[(i * 0.24, no(filtro(2 * ((nota(n) * T(0.5 if i < 2 else 0.9) * (1 + 0.006 * np.sin(2 * np.pi * 6 * T(0.5 if i < 2 else 0.9)))) % 1) - 1, 150, 1800, 1)) * np.exp(-T(0.5 if i < 2 else 0.9) / 0.3), 0.6) for i, n in enumerate((58, 57, 55))]))
SOM['batida'] = lambda: junta(0.4, (0, metal(980, 0.35), 0.5), (0, tique(700), 0.8)); SOM['interruptor'] = lambda: junta(0.5, (0, tique(1300), 1), (0.05, tique(800), 0.9), (0.05, carimbo(), 0.5))
estalo = lambda f, v: junta(0.22, (0, no(filtro(ru(0.12), 300, 5200, 1) * np.exp(-T(0.12) / 0.014)), v), (0.004, des(f, 0.6, 0.02, 0.2) * np.exp(-T(0.2) / 0.05), v * 0.8), (0.03, tique(1500), v * 0.5))  # noqa: E731
SOM['madeira'] = lambda: estalo(170, 1.0)
SOM['LUZ_quebra'] = lambda: junta(5.2, (0.0, no(filtro(ru(4.6), 30, 150, 2) * np.minimum(1, T(4.6) / 0.6) * np.exp(-T(4.6) / 2.6)), 0.5), *[(0.05 + i * 0.131, estalo(120 + 90 * G.random(), 0.55 + 0.45 * G.random()), 0.8) for i in range(26)], *[(1.5 + i * 0.27, no(filtro(ru(0.5), 250, 5000) * np.exp(-T(0.5) * 9)), 0.18 + 0.1 * G.random()) for i in range(11)])
SOM['fofo'] = lambda: junta(0.3, (0, no(filtro(ru(0.2), 60, 520, 1) * np.exp(-T(0.2) / 0.03)), 0.8), (0, no(filtro(ru(0.1), 900, 5000, 1) * np.exp(-T(0.1) / 0.02)), 0.2))
SOM['fanfarra'] = lambda: junta(2.5, *[(0.13 * i, acorde([60, 64], 0.2, 0.1, 2800), 0.45) for i in range(3)], (0.42, acorde([60, 64, 67, 72, 76], 2.0, 0.9, 3000), 0.8), (0.42, des(62, 1.3, 0.03, 0.6) * np.exp(-T(0.6) / 0.16), 0.6))  # herói chegando
SOM['fogo'] = lambda: junta(2.0, (0, no(filtro(ru(1.9), 90, 1500, 1) * np.minimum(1, T(1.9) / 0.12) * np.exp(-T(1.9) / 0.5)), 0.9), *[(0.15 + 1.5 * G.random(), tique(1800 + 1500 * G.random()), 0.3 + 0.3 * G.random()) for _ in range(22)])
def sabia():
    x = np.zeros(int(2.6 * SR)); i = 0.0
    for f0, f1, d in ((2300, 2700, .17), (2700, 2150, .2), (2150, 2150, .12), (2900, 2450, .2), (2450, 3000, .15), (0, 0, .16), (2300, 2750, .16), (2750, 2200, .2), (2600, 2950, .13), (2950, 2300, .3)):
        if f0: t = T(d); y = np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, d], [f0, f1]) * (1 + 0.012 * np.sin(2 * np.pi * 24 * t))) / SR) * np.sin(np.pi * t / d) ** 0.7; k = int(i * SR); x[k:k + len(y)] += y
        i += d
    return x * 0.7
SOM['sabia'] = sabia
def roleta(gi=4.0):  # um clique por pino, no mesmo giro que aparece na tela (letreiros.tsx, giroRoleta)
    x = np.linspace(0, 1, 8000); th = np.where(x < 0.6, 1722 * (1 - (1 - np.minimum(x, 0.6) / 0.6) ** 2.6), np.where(x < 0.88, 1722 + 9.8 * (np.clip(x - 0.6, 0, 1) / 0.28) ** 0.85, 1731.8 + 17.2 * (1 - (1 - np.clip(x - 0.88, 0, 0.12) / 0.12) ** 2.4))); k = np.floor((th - 22.5) / 45); i = np.nonzero(np.diff(k))[0]; return junta(gi + 0.6, *[(x[j] * gi, tique(1300), 0.9 if j != i[-1] else 1.4) for j in i])
SOM['roleta'] = roleta
SOM['LUZ_cai'] = lambda: junta(2.2, (0.0, acorde([29, 41, 42, 48], 2, 0.5, 2200), 0.45)); SOM['LUZ_volta'] = SOM['acender']
def passo(q, modo):
    if q in ('sonnet', 'gemma'): d = T(0.09); return no(filtro(ru(0.09), 1500, 7000, 1) * np.exp(-d / 0.004)) * 0.6 + (se(1150, 0.09, 0.011) + des(150, 0.5, 0.02, 0.09) * np.exp(-d / 0.02)) * 0.5
    d = T(0.15); f, h = (92, 1200) if q == 'luna' else (80, 3000); return des(f, 0.4, 0.02, 0.15) * np.exp(-d / 0.035) * 0.8 + no(filtro(ru(0.15), 500, h, 1) * np.exp(-d / 0.011)) * 0.25
PA = {(q, m): [passo(q, m) for _ in range(4)] for q in ('sonnet', 'outro', 'luna') for m in ('x',)}
for i, (t, q, modo, p, dc) in enumerate(PIS):
    v = {'corre': 0.42, 'apressa': 0.24, 'anda': 0.17, 'furtivo': 0.1}[modo] * min(1.2, 3.0 / max(1.6, dc)); poe(efe, PA[('sonnet' if q in ('sonnet', 'gemma') else 'luna' if q == 'luna' else 'outro', 'x')][i % 4], t, v * (0.85 + 0.3 * G.random()), float(np.clip((G.random() - 0.5) * 0.4, -0.8, 0.8)))
# ---- sons de desenho animado, tirados das próprias marcas da cena: susto, queda, arrancada, freada, tontura
def boing(): d = T(0.62); f0 = 96 * (1 + 0.35 * np.exp(-d / 0.05)); fa = 2 * np.pi * np.cumsum(f0) / SR; fc = 950 + 620 * np.sin(2 * np.pi * 10.5 * d) * np.exp(-2.4 * d); return no(sum(np.sin(h * fa) * np.exp(-(((h * f0 - fc) / 420) ** 2)) for h in range(1, 22))) * np.exp(-d / 0.2) * np.minimum(1, d / 0.004)
def bolha(): d = T(0.12); return np.sin(2 * np.pi * np.cumsum(np.interp(d, [0, 0.09, 0.12], [360, 980, 1040])) / SR) * np.minimum(1, d / 0.006) * np.exp(-d / 0.045)
def apito(a=1500, b=360, n=0.72): d = T(n); f = a * (b / a) ** (d / n) * (1 + 0.018 * np.sin(2 * np.pi * 8 * d)); return no(np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.2 * np.sin(4 * np.pi * np.cumsum(f) / SR) + 0.05 * ru(n)) * np.minimum(1, d / 0.03) * np.minimum(1, (n - d) / 0.05)
def pezinhos(): return junta(0.55, *[(0.052 * i, des(300 + 22 * i, 0.4, 0.012, 0.1) * np.exp(-T(0.1) / 0.02), 0.45 + 0.06 * i) for i in range(8)])
def freada(): d = T(0.34); f = np.interp(d, [0, 0.34], [1250, 820]) * (1 + 0.03 * np.sin(2 * np.pi * 47 * d)); return no(filtro(2 * ((np.cumsum(f) / SR) % 1) - 1, 700, 4200, 1) * 0.7 + filtro(ru(0.34), 900, 5000, 1) * 0.5) * np.sin(np.pi * np.minimum(1, d / 0.34)) ** 0.7
def piados(): return junta(1.5, *[(0.24 * i + 0.09 * j, np.sin(2 * np.pi * np.cumsum(np.interp(T(0.07), [0, 0.03, 0.07], [2700, 3500, 2900])) / SR) * np.hanning(len(T(0.07))), 0.8) for i in range(5) for j in range(2)])
SOM['freada'] = freada; SOM['boing'] = boing; SOM['bolha'] = bolha; SOM['apito'] = apito; SOM['piados'] = piados; SOM['pezinhos'] = pezinhos
fala = np.zeros(N // 480 + 2, np.float32); ult = {}
for s in M['sons']:
    if s['tipo'] == 'voz': poe(voz, ler(D / 'pronta' / s['arq']), s['t'], s.get('vol', 1.0)); fala[int(s['t'] * 100):int((s['t'] + s['d']) * 100) + 1] = 1
    else: x = SOM[s['arq']](); poe(efe, no(x), s['t'], s['vol'] * 0.5, float((G.random() - 0.5) * 0.3))
ub = up = -9.0
for c in R:
    if c.get('vel') or c.get('breu'): continue
    AU = []
    for g in c['gente']:
        ca = ''
        for m in g['m']:
            t = m.get('t', m.get('chega', 0))
            if m.get('cara'):
                if t > 0.15 and m['cara'] != ca and m['cara'] == 'surpresa': AU.append((t, 'boing', 0.17))
                ca = m['cara']
            if t < 0 or 't' not in m: continue
            if m.get('faz') == 'cai': AU.append((t + 0.16, 'apito', 0.2))
            if m.get('faz') == 'tonto': AU.append((t + 0.25, 'piados', 0.16))
            if m.get('modo') == 'corre' and m.get('vai'): AU.append((t - 0.42, 'pezinhos', 0.22))
    for t, n, vol in sorted(AU, key=lambda z: z[0]):
        a = c['t'] + t
        if a < 0 or t > c['d'] - 0.1: continue
        if n == 'boing':
            if a - ub < 3.5: continue
            n = 'bolha' if a - ub < 14 else 'boing'; ub = a
        if n == 'pezinhos':
            if a - up < 5: continue
            up = a
        poe(efe, no({'boing': boing, 'bolha': bolha, 'apito': apito, 'piados': piados, 'pezinhos': pezinhos}[n]()), a, vol)
# ---- música: cada pedido toca até o próximo; o mesmo clima vai variando de faixa e continua de onde parou
C = [m for i, m in enumerate(M['musicas']) if not i or m['id'] != M['musicas'][i - 1]['id']] + [dict(id='', t=M['dur'])]; cont, pos, tocou = {}, {}, []
ant = 1  # emenda longa entre as músicas; correria e volta de silêncio entram de uma vez
for a, b in zip(C, C[1:]):
    cola = 1.5 if b.get('vol', 1) else 0.35; entra = 0.05 if not ant or a['id'] in ('correria', 'rei') or not a['t'] else 1.1; ant = a.get('vol', 1)
    if not a.get('vol', 1): continue  # silêncio pedido
    L = MUSICAS[a['id']]; k = cont.get(a['id'], 0); cont[a['id']] = k + 1; n = L[k % len(L)]; x = ler(MUS / f'{arqm(n)}.mp3'); dur = b['t'] - a['t'] + cola; e = np.sqrt((x[:len(x) // 4800 * 4800].reshape(-1, 4800, 2) ** 2).mean((1, 2))); i0 = pos.get(n, int(np.argmax(e > e.mean() * 0.35)) * 4800)
    if i0 + dur * SR > len(x): i0 = int(np.argmax(e > e.mean() * 0.35)) * 4800
    y = x[i0:i0 + int(dur * SR)].copy()
    while len(y) < dur * SR - SR: y = np.concatenate([y, x[i0:i0 + int(dur * SR) - len(y)]])
    pos[n] = i0 + len(y) - int(cola * SR); w = e[i0 // 4800:(i0 + len(y)) // 4800 + 1]; y *= db(-23.5) / (np.sqrt((np.sort(w)[len(w) // 3:] ** 2).mean()) + 1e-6); f1, f2 = min(len(y), int(entra * SR)), min(len(y), int(cola * SR)); y[:f1] *= np.linspace(0, 1, f1)[:, None]; y[-f2:] *= np.linspace(1, 0, f2)[:, None]; poe(mus, y, a['t']); tocou.append(n); print(f"{a['t']:7.1f}s {n} {dur:.0f}s")
g = np.zeros_like(fala); v = 0.0; f2 = np.maximum.reduce([np.roll(fala, -k) for k in range(0, 13, 3)])
for i, k in enumerate(f2): v += (k - v) * (0.16 if k > v else 0.025); g[i] = v
curva = lambda c: np.interp(np.arange(N) / 480, np.arange(len(c)), c).astype(np.float32)[:, None]  # noqa: E731
mus *= curva(db(-8.5 * g)); efe *= curva(db(-2.5 * g))
# ---- chuva: laços de ruído; perto do depósito e do lado de fora fica aberta, dentro da casa fica abafada
def laco(seg, lo, hi): n = int(seg * SR); f = np.fft.rfftfreq(n, 1 / SR); W = (G.normal(size=(2, len(f))) + 1j * G.normal(size=(2, len(f)))) * ((f > lo) & (f < hi)) * (np.maximum(f, lo) / lo) ** -0.5; x = np.fft.irfft(W, n).T; return (x / x.std()).astype(np.float32)
surda, aberta = laco(23, 70, 620), laco(29, 700, 9000); fora = np.zeros(len(fala), np.float32)
for c in R:
    for i, m in enumerate(c['cams']):
        a = c['t'] + m['t']; b = c['t'] + (c['cams'][i + 1]['t'] if i + 1 < len(c['cams']) else c['d']); onde = m.get('q2') if m['k'] == 'geral' or (m['k'] == 'ponto' and m.get('q2')) else next((x['em'] for x in c['gente'] if x['q'] == m.get('q')), ''); fora[int(a * 100):int(b * 100) + 1] = 1.0 if onde in ('FORA', 'PONTE', 'RUA') or str(onde).startswith('PONTE') else 0.45 if str(onde).startswith('DEPOSITO') else 0.0
fora = np.convolve(np.pad(fora, 15, mode='edge'), np.ones(31) / 31, 'valid')[:len(fala)]
for p in range(0, N, SR * 20): q = min(N, p + SR * 20); ix = np.arange(p, q); c = np.interp(ix / 480, np.arange(len(fora)), fora)[:, None].astype(np.float32); d = np.interp(ix / 480, np.arange(len(g)), db(-4 * g))[:, None].astype(np.float32); amb[p:q] = (np.take(surda, ix % len(surda), 0) * db(-41) * (1 + 0.6 * c) + np.take(aberta, ix % len(aberta), 0) * db(-37) * c) * d
rm = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print('RMS voz %.1f efeitos %.1f música %.1f chuva %.1f' % (rm(voz), rm(efe), rm(mus), rm(amb)))  # noqa: E731
MIX = voz + efe + mus + amb; del voz, efe, mus, amb; f = min(N, int(0.5 * SR)); MIX[-f:] *= np.linspace(1, 0, f)[:, None]; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', 'cru.wav'], input=MIX.tobytes(), check=True); del MIX
s = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'cru.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(s[s.rindex('Summary'):].split('I:')[1].split('LUFS')[0]); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'cru.wav', '-af', f'volume={-14 - I:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=60:level=disabled,aresample=48000', '-c:a', 'flac', '-sample_fmt', 's32', SAI], check=True)
s = subprocess.run(['ffmpeg', '-hide_banner', '-i', SAI, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print(s[s.rindex('Summary'):]); print('CRÉDITOS:', ', '.join(sorted(set(tocou))))
