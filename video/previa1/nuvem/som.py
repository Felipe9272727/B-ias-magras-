# Trilha do filme a partir da linha.json: python3 som.py linha.json pasta_insumos saida.wav relatorio.json
# Tudo somado em numpy, arquivo por arquivo (nada de filtro com muitas entradas no ffmpeg, que trava na nuvem).
import faulthandler, json, os, subprocess, sys, time
import numpy as np
from scipy import signal as sg
faulthandler.dump_traceback_later(int(os.environ.get('LIMITE', 1500)), exit=True); T0 = time.time(); diz = lambda *a: print(f'[{time.time() - T0:5.1f}s]', *a, flush=True)   # se travar, diz onde
L = json.load(open(sys.argv[1])); INS, SAI, REL = sys.argv[2:5]; SR = 48000; N = int(round(L['total'] / L['fps'] * SR)); rel = {'avisos': []}
VOZ_LUFS, db = -16.0, lambda g: 10 ** (g / 20)
_mem = {}
def le(pasta, arq, canais=2):
    k = (pasta, arq, canais)
    if k in _mem: return _mem[k]
    b = os.path.splitext(arq)[0]; cands = [f'{INS}/{pasta}/{b}{e}' for e in (os.path.splitext(arq)[1], '.wav', '.mp3', '.ogg', '.flac', '.m4a')]; p = next((c for c in cands if os.path.exists(c)), None)
    def dec(p, c): r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-vn', '-ac', str(c), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, stdin=subprocess.DEVNULL, timeout=120); return np.frombuffer(r.stdout, np.float32).reshape(-1, c).copy()
    if p: x = dec(p, canais)
    elif os.path.exists(f'{INS}/{pasta}/{b}_E.wav'): e, d = dec(f'{INS}/{pasta}/{b}_E.wav', 1), dec(f'{INS}/{pasta}/{b}_D.wav', 1); n = min(len(e), len(d)); x = np.concatenate([e[:n], d[:n]], 1)
    else: rel['avisos'].append(f'sem {pasta}/{arq}'); x = np.zeros((0, canais), np.float32)
    _mem[k] = x; return x
# medida ITU-R BS.1770 (K) com porta
_b1, _a1 = np.array([1.53512485958697, -2.69169618940638, 1.19839281085285]), np.array([1., -1.69065929318241, .73248077421585]); _b2, _a2 = np.array([1., -2., 1.]), np.array([1., -1.99004745483398, .99007225036621])
def energia(x):                                                           # soma corrida da energia com peso K, em fatias de 60 s (filme longo cabe na memória)
    z1 = np.zeros((2, x.shape[1])); z2 = z1.copy(); c = np.zeros(len(x) // 480 + 2); k = 0; ac = 0.; resto = np.zeros(0)
    for a in range(0, len(x), SR * 60):
        y, z1 = sg.lfilter(_b1, _a1, x[a:a + SR * 60], axis=0, zi=z1); y, z2 = sg.lfilter(_b2, _a2, y, axis=0, zi=z2); e = np.concatenate([resto, (y ** 2).sum(1)]); n = len(e) // 480; v = e[:n * 480].reshape(n, 480).sum(1); c[k + 1:k + 1 + n] = ac + np.cumsum(v); ac = c[k + n] if n else ac; k += n; resto = e[n * 480:]
    return c[:k + 1]                                                     # um valor a cada 10 ms
def blocos(x, jan=.4, passo=.1):
    if len(x) < SR * 2:
        y = sg.lfilter(_b2, _a2, sg.lfilter(_b1, _a1, x, axis=0), axis=0); c = np.concatenate([[0], np.cumsum((y ** 2).sum(1))]); a, b = int(jan * SR), max(1, int(passo * SR)); i = np.arange(0, max(1, len(y) - a + 1), b); return (c[np.minimum(i + a, len(y))] - c[i]) / a
    c = energia(x); a, b = int(round(jan * 100)), int(round(passo * 100)); i = np.arange(0, max(1, len(c) - a), b); return (c[np.minimum(i + a, len(c) - 1)] - c[i]) / (a * 480)
def lufs(x):
    if len(x) < SR * .1: return -70.
    p = blocos(x, min(.4, len(x) / SR)); p = p[p > 10 ** ((-70 + .691) / 10)]
    if not len(p): return -70.
    p = p[p > p.mean() * .1]; return float(-.691 + 10 * np.log10(p.mean())) if len(p) else -70.
def rampa(n): return .5 - .5 * np.cos(np.pi * np.arange(n) / max(1, n))
def pontas(x, a, b):
    x = x.copy(); na, nb = min(len(x) // 2, int(a * SR)), min(len(x) // 2, int(b * SR))
    if na: x[:na] *= rampa(na)[:, None]
    if nb: x[-nb:] *= rampa(nb)[::-1, None]
    return x
def soma(pista, x, t):
    i = int(round(t * SR)); a = max(0, -i); b = min(len(x), N - i)
    if b > a: pista[i + a:i + b] += x[a:b]
    return b >= len(x)
passa = lambda x, f, tipo, o=2: sg.sosfilt(sg.butter(o, f, tipo, fs=SR, output='sos'), x, axis=0)

# 1. VOZ: cada fala no mesmo volume medido; pensamento ganha eco que se afasta, com a voz inteira na frente
voz = np.zeros((N, 2), np.float32); mede = []
for f in L['falas']:
    x = le('voz', f['arq'], 1)[:, 0]
    if not len(x): continue
    x = passa(x[:, None], 75, 'highpass')[:, 0]; g = VOZ_LUFS - lufs(np.repeat(x[:, None], 2, 1)) + (f.get('vol_db') or 0); x = x * db(g); pico = np.abs(x).max()
    if pico > db(-1.5):                                                  # segura só o pico (sílaba que estoura), sem achatar a fala
        w = int(.004 * SR); m = np.abs(np.pad(x, (0, -len(x) % w))).reshape(-1, w).max(1); m = np.maximum(m, np.maximum(np.roll(m, 1), np.roll(m, -1))); gg = np.minimum(1, db(-1.5) / np.maximum(m, 1e-6)); gg = np.minimum(gg, sg.filtfilt(*sg.butter(2, .12), gg)); x = x * np.interp(np.arange(len(x)), np.arange(len(gg)) * w + w / 2, gg)
    y = np.repeat(pontas(x[:, None], .006, .03), 2, 1)
    if f.get('eco'):                                                     # ecos: 190, 380, 570 e 760 ms, cada um mais escuro, mais fraco e mais para um lado
        cauda = np.zeros((len(y) + int(1.6 * SR), 2)); cauda[:len(y)] += y; s = y.copy()
        for k, (at, gd) in enumerate([(.19, -7.5), (.38, -11.5), (.57, -15.5), (.76, -20.)]): s = passa(s, 4200 * .72 ** k, 'lowpass', 1); i = int(at * SR); pan = np.array([1.12, .82]) if k % 2 == 0 else np.array([.82, 1.12]); cauda[i:i + len(s)] += s * db(gd) * pan
        y = cauda
    soma(voz, y.astype(np.float32), f['t']); mede.append([f['arq'], round(g, 1), round(lufs(np.repeat(x[:, None], 2, 1)), 1), round(float(20 * np.log10(np.abs(x).max() + 1e-9)), 1)])
    if f['t'] + len(x) / SR > N / SR + .02: rel['avisos'].append(f"a fala {f['arq']} passa do fim do filme")
rel['voz'] = mede; diz('voz:', len(mede), 'falas')

# envelope da fala (para a música e o ambiente abaixarem ANTES da primeira sílaba)
H = 480; e = np.zeros(N // H + 1)
for f in L['falas']: d = f.get('dur') or 3; e[max(0, int((f['t'] - .28) * SR / H)):int((f['t'] + d + .12) * SR / H) + 1] = 1
for i in range(1, len(e)): e[i] = max(e[i], e[i - 1] - H / SR / .9)        # volta devagar (0,9 s)
k = np.hanning(51); e = np.convolve(np.pad(e, 25, 'edge'), k / k.sum(), 'valid'); duck = np.zeros(N, np.float32)
for a in range(0, N, SR * 60): i = np.arange(a, min(N, a + SR * 60)); duck[a:a + SR * 60] = np.interp(i / H, np.arange(len(e)), e)
# silêncio de verdade: música e ambiente somem
cala, cala_mus = np.ones(N, np.float32), np.ones(N, np.float32)
for a, b, so in L['silencios']:
    i, j, n = max(0, int(a * SR)), min(N, int(b * SR)), int(.45 * SR); i0, j1 = max(0, i - n), min(N, j + 2 * n); m = np.concatenate([np.linspace(0, 1, i - i0, endpoint=False), np.ones(j - i), np.linspace(1, 0, j1 - j)]); q = (1 - .5 * (1 - np.cos(np.pi * m))).astype(np.float32); cala_mus[i0:j1] *= q
    if so != 'musica': cala[i0:j1] *= q

# 2. SONS DA CENA: a mesma cama em planos seguidos vira um som só, sem emenda
camas, efeitos, S = [], [], sorted(L['sons'], key=lambda s: s['t'])
for s in S:
    x = le('sons', s['arq']); longa = len(x) / SR
    laco = s['laco'] if s['laco'] is not None else longa >= 12
    if laco:
        u = next((c for c in camas if c['arq'] == s['arq'] and abs(c['ate'] - s['t']) < .6), None)
        if u: u['ate'] = max(u['ate'], s['ate']); u['vol'].append((s['t'], s['vol_db']))
        else: camas.append({'arq': s['arq'], 't': s['t'], 'ate': s['ate'], 'vol': [(s['t'], s['vol_db'])]})
    else: efeitos.append(s)
amb, efx = np.zeros((N, 2), np.float32), np.zeros((N, 2), np.float32)
def estica(x, n, x0=0, xf=2.5):                                           # laço com cruzamento de 2,5 s
    c = int(xf * SR); c = min(c, len(x) // 3); y = np.zeros((n, 2), np.float32); p, prim = 0, True; x = x[x0:] if len(x) - x0 > 4 * c else x
    while p < n:
        z = x.copy(); r = np.sqrt(np.linspace(0, 1, c))[:, None]
        if not prim: z[:c] *= r
        z[-c:] *= r[::-1]; m = min(len(z), n - p); y[p:p + m] += z[:m]; p += len(z) - c; prim = False
    return y
for n_, c in enumerate(camas):
    x = le('sons', c['arq']); 
    if not len(x): continue
    g0 = VOZ_LUFS - lufs(x[:SR * 90]); a, b = max(0, c['t'] - .6), min(N / SR, c['ate'] + .9); y = estica(x, int((b - a) * SR), int((7 * n_ % 23) * SR)); v = np.array([[t, d] for t, d in c['vol']]); ganho = np.interp(np.arange(0, len(y), 480) / SR + a, *(np.array([[t + o, d] for i, (t, d) in enumerate(v) for o, d in ((-.5, v[max(0, i - 1)][1]), (.5, d))]).T)); y *= db(np.interp(np.arange(len(y)), np.arange(0, len(y), 480), ganho))[:, None] * db(g0); soma(amb, pontas(y, .6 if c['t'] > .05 else .25, .9), a)
for s in efeitos:
    x = le('sons', s['arq'])
    if not len(x): continue
    p = blocos(x if len(x) > SR * .2 else np.pad(x, ((0, int(.2 * SR)), (0, 0))), min(.1, len(x) / SR), .02); forte = -.691 + 10 * np.log10(p.max() + 1e-9); g = (VOZ_LUFS + 3) - forte + s['vol_db']; y = x * db(g)
    if s.get('dur') and s['dur'] * SR < len(y): y = y[:int(s['dur'] * SR)]
    m = np.abs(y).max(); y = y * min(1, db(-3) / (m + 1e-9)); soma(efx, pontas(y, .004, .12), s['t'])

diz('cena:', len(camas), 'camas e', len(efeitos), 'efeitos')
# 3. MÚSICA: volume escrito em dB em relação à voz; abaixa 7 dB na fala; some com calma no fim do capítulo
mus = np.zeros((N, 2), np.float32)
for i, m in enumerate(L['musicas']):
    x = le('musica', m['arq'])
    if not len(x): continue
    x = x[int(m['pula'] * SR):]; n = int((min(N / SR, m['ate'] + 1.2) - m['t']) * SR); g = VOZ_LUFS - lufs(x[:SR * 180]) + m['vol_db'] + 6; y = (x[:n].copy() if len(x) >= n else estica(x, n, 0, 5.)) * db(g); soma(mus, pontas(y, 1.6, 2.6), m['t'])
mus *= (db(-8.5 * duck) * cala_mus).astype(np.float32)[:, None]; amb *= (db(-3.5 * duck) * cala).astype(np.float32)[:, None]
if L.get('trilha'):                                                      # trilha pronta do SOM: entra inteira e a reserva sai
    x = le('sons', L['trilha']['arq'])[int(round(L['trilha'].get('pula', 0) * SR)):]; rel['trilha'] = {'dur': round(len(x) / SR, 3), 'filme': round(N / SR, 3)}
    if (len(x) < N - SR * .05) or (not L['trilha'].get('pula') and len(x) > N + SR * .05 and len(L['capitulos']) > 3): rel['avisos'].append(f"a trilha tem {len(x) / SR:.3f} s e o filme {N / SR:.3f} s")
    amb[:] = 0; efx[:] = 0; mus[:] = 0; soma(amb, x * np.float32(db(L['trilha'].get('vol_db', 0))), 0.); amb *= db(-L['trilha'].get('abaixa_db', 0) * duck).astype(np.float32)[:, None]
tudo = voz + amb + efx + mus
diz('música:', len(L['musicas']))
# 4. MASTER: -14 LUFS, pico real abaixo de -1,2 dBTP, por um limitador que olha 5 ms à frente
teto = db(-1.5); nd = __import__('scipy.ndimage', fromlist=['x'])
def limita(x):
    up = np.zeros(len(x), np.float32); w = int(.005 * SR)
    for a in range(0, len(x), SR * 20): b = min(len(x), a + SR * 20); z = np.abs(sg.resample_poly(x[a:b], 4, 1, axis=0)).max(1)[:4 * (b - a)]; up[a:b] = z.reshape(-1, 4).max(1)
    red = np.minimum(1, teto / np.maximum(up, 1e-9)); red = nd.uniform_filter1d(nd.minimum_filter1d(red, 2 * w + 1), w)
    if red.min() < .999:                                                 # segura e solta em 100 ms
        b = 48; n = len(red) // b; m = red[:n * b].reshape(-1, b).min(1); al = float(np.exp(-b / (.10 * SR)))
        for i in range(1, n): m[i] = min(m[i], 1 - (1 - m[i - 1]) * al)
        for a in range(0, len(red), SR * 60): i = np.arange(a, min(len(red), a + SR * 60)); red[a:a + SR * 60] = np.minimum(red[a:a + SR * 60], np.interp(i, np.arange(n) * b + b / 2, m))
    return np.clip(x * red[:, None], -teto, teto).astype(np.float32), red
mix = tudo; g = -14.0 - lufs(mix)
if L.get('ganho') is not None: g = float(L['ganho'])                      # trecho solto: usa o ganho medido no filme inteiro, para soar igual ao que vai soar nele
for volta in range(4):
    tudo, lento = limita((mix * db(g)).astype(np.float32)); m = lufs(tudo); diz(f'volta {volta + 1}: {m:.2f} LUFS')
    if abs(m + 14) < .12 or L.get('ganho') is not None: break
    g += -14.0 - m
fim = int(.35 * SR); tudo[-fim:] *= rampa(fim)[::-1, None].astype(np.float32)
def dtp(x): return float(20 * np.log10(max(np.abs(sg.resample_poly(x[a:a + SR * 20], 4, 1, axis=0)).max() for a in range(0, len(x), SR * 20)) + 1e-9))
rel.update(dur=N / SR, lufs=round(lufs(tudo), 2), pico_real=round(dtp(tudo), 2), limitador_max_db=round(float(20 * np.log10(lento.min())), 1), ganho_final=round(g, 1), camas=len(camas), efeitos=len(efeitos), musicas=len(L['musicas']))
diz('master pronto'); fala = np.zeros(N, bool)
for f in L['falas']: fala[int(f['t'] * SR):int((f['t'] + (f.get('dur') or 3)) * SR)] = True
resto = (amb + efx + mus)
if fala.any(): rel['voz_acima_do_resto_db'] = round(lufs(voz[fala]) - lufs(resto[fala]), 1)
if (~fala).sum() > SR: rel['musica_e_cena_sem_fala_lufs'] = round(lufs((resto * db(g))[~fala]), 1)
for a, b, so in L['silencios']: i, j = int((a + .1) * SR), int((b - .1) * SR); rel.setdefault('silencios_db', []).append([round(a, 1), round(b, 1), round(float(20 * np.log10(np.sqrt((resto[i:j] ** 2).mean()) + 1e-9)), 1)])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', SAI], input=tudo.astype(np.float32).tobytes(), check=True)
if os.environ.get('PISTAS'):
    for n, p in (('voz', voz), ('cena', amb + efx), ('musica', mus)): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '128k', f'{os.path.dirname(SAI) or "."}/pista_{n}.mp3'], input=(p * db(g)).astype(np.float32).tobytes(), check=True)
json.dump(rel, open(REL, 'w'), ensure_ascii=False, indent=1); print(json.dumps({k: v for k, v in rel.items() if k != 'voz'}, ensure_ascii=False)); print('voz (ganho, LUFS, pico):', rel['voz'][:60])
