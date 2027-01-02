# prova_bib.py <biblioteca>: confere arquivo por arquivo: formato, ataque no comeco, volume igual na familia, pico, e a emenda dos fundos
import sys, os, json, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from monta_som import SR, le_wav, lufs, kpond, db
B = sys.argv[1]; ix = json.load(open(B + '/indice.json')); ruim = []; F = {}


def env(x, ms): n = int(ms * SR / 1000); c = np.concatenate([[0], np.cumsum(x ** 2)]); return 10 * np.log10((c[n:] - c[:-n]) / n + 1e-15)
def fluxo(x, n=1024, p=256): i = np.arange(0, len(x) - n, p)[:, None] + np.arange(n); E = np.log10(np.abs(np.fft.rfft(x[i] * np.hanning(n), axis=1)) + 1e-5); f = np.abs(np.diff(E, axis=0)).mean(1); return np.array([f[k:k + 6].max() for k in range(0, len(f) - 6, 3)])
def emenda(x): y = np.concatenate([x[-SR:], x[:SR]]); f = fluxo(y); g = fluxo(x[:40 * SR]); m = f[len(f) // 2 - 2:len(f) // 2 + 2].max(); d = np.abs(np.diff(x)); return float((g < m).mean()), float(abs(x[0] - x[-1]) / np.percentile(d, 99))


for s in ix['sons']:
    a = s['arquivo']; w = wave.open(f'{B}/{a}', 'rb'); fmt = (w.getframerate(), w.getnchannels(), w.getsampwidth() * 8); x = le_wav(f'{B}/{a}'); e = env(x, .5) if len(x) > 99 else np.zeros(1); er = []
    if fmt != (48000, 1, 24): er.append(f'formato {fmt}')
    if db(x).max() > -2.9: er.append(f'pico {db(x).max():.1f}')
    if abs(x.mean()) > 2e-3: er.append(f'desvio {x.mean():.4f}')
    at = float(np.nonzero(e > e.max() - 12)[0][0]) / 48; alvo = ix['nivel'][s['familia']][1]; r = dict(at=at, niv=s['nivel'], ms=s['dur_ms'], pk=s['pico_db'])
    if s['tipo'] == 'toque' and at > 9: er.append(f'ataque so em {at:.1f} ms')
    if abs(s['nivel'] - alvo) > .6 and s['pico_db'] < ix['nivel'][s['familia']][2] - .2: er.append(f'volume {s["nivel"]} (familia {alvo})')
    if s['tipo'] == 'cama': p, j = emenda(x); r.update(em=p, j=j); er += [f'emenda chama atencao ({p:.3f}, salto {j:.1f})'] if p > .985 or j > 1.5 else []
    F.setdefault(s['familia'], []).append(r); ruim += [(a, t) for t in er]
for f, L in F.items():
    m = lambda k: [r[k] for r in L]; print(f'{f:18s} {len(L):3d} arquivos | {min(m("ms")):.0f} a {max(m("ms")):.0f} ms | volume {min(m("niv")):.1f} a {max(m("niv")):.1f} (alvo {ix["nivel"][f][1]}) | pico ate {max(m("pk")):.1f} | ataque ate {max(m("at")):.1f} ms' + (f' | emenda: mais mudanca que ela em {100 - 100 * max(m("em")):.0f}% do proprio som; salto {max(m("j")):.2f}' if 'em' in L[0] else ''))
print('PASSOU' if not ruim else 'FALHOU', len(ix['sons']), 'arquivos conferidos;', len(ruim), 'problemas'); [print('  ', *r) for r in ruim]; sys.exit(0)
