# limpa.py <pasta com flac e fichas.json> <fontes.json> <saida>: recorta, limpa e iguala as gravacoes; monta a biblioteca e o indice.json
#
# fontes.json: {familia: {"tipo": "toque" | "longo" | "cama", "nivel": dB, ..., "de": {"<id>": [cortes]}}}
#   toque  corte = segundo aproximado do toque; o programa acha o ataque exato. nivel = volume K dos 25 ms mais fortes
#   longo  corte = [inicio, fim]; nivel = volume K dos 400 ms mais fortes
#   cama   corte = [inicio, fim]; fecha em laco sem emenda e grava esquerda (_E) e direita (_D); nivel = LUFS
#   no lugar dos cortes de um toque pode vir {"auto": n, ...}: o programa procura n toques isolados e diferentes (ver acha.py) e imprime os tempos
#   opcoes da familia ou do corte ({"t":..,"max":..}): grave (corta abaixo, Hz), agudo (corta acima, Hz), max (s), tira (0 a 1, quanto tira de chiado), semi (semitons), canal (0/1),
#   cauda (ms: o som de areia que nao acaba vira um toque que morre sozinho), mede (ms da janela que iguala o volume)
import sys, os, json, subprocess, numpy as np
from scipy.signal import butter, sosfilt, istft, stft
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monta_som import SR, db, lin, grava, kpond, lufs, tom, pico_real
from folha import faixa, junta, le
from acha import escolhe

def env(x, ms): n = max(1, int(ms * SR / 1000)); c = np.concatenate([[0], np.cumsum(x ** 2)]); i = np.arange(len(x)); a, b = np.maximum(0, i - n // 2), np.minimum(len(x), i + n - n // 2); return 10 * np.log10((c[b] - c[a]) / (b - a) + 1e-15)
def grave(x, fc, ordem=2): return sosfilt(butter(ordem, fc, 'high', fs=SR, output='sos'), x, axis=0) if fc else x
def agudo(x, fc): return sosfilt(butter(2, fc, 'low', fs=SR, output='sos'), x, axis=0) if fc else x
def forte(x, ms): "volume K da janela mais forte"; n = int(ms * SR / 1000); p = (kpond(np.pad(x, (0, max(0, n - len(x)) + SR // 10))) ** 2)[:, 0]; c = np.concatenate([[0], np.cumsum(p)]); return float(-.691 + 10 * np.log10(((c[n:] - c[:-n]) / n).max() + 1e-15))

def chiado(x, ruido, tira, n=512):
    "tira o chiado de fundo: mede o espectro so do fundo e abaixa cada faixa na proporcao em que o fundo domina; piso de -14 dB para nao borbulhar"
    if not tira: return x
    p = n // 4; w = dict(fs=SR, window='hann', nperseg=n, noverlap=n - p); R = (np.abs(stft(ruido, **w)[2]) ** 2).mean(1) * 1.6; X = stft(np.pad(x, n), **w)[2]; P = np.abs(X) ** 2
    P = (P + np.roll(P, 1, 0) + np.roll(P, -1, 0)) / 3; G = np.sqrt(np.maximum(1 - tira * R[:, None] / (P + 1e-20), .04)); G = np.maximum(G, np.concatenate([G[:, :1], G[:, :-1]], 1) * .8); return istft(X * G, **w)[1][n:n + len(x)]

def canal(x, k=None):
    "gravacao estereo de perto: fica com o lado mais forte (somar os dois apaga agudo)"
    return x if x.ndim == 1 else x[:, k if k is not None else int((x ** 2).sum(0).argmax())]

def toque(x, t, o):
    a = max(0, int((t - 1.5) * SR)); z = agudo(grave(x[a:int((t + 1.5) * SR)], o.get('grave', 90), o.get('ordem', 2)), o.get('agudo')); e20 = env(z, 20)[::480]; q = np.percentile(e20, 12); fundo = z[np.repeat(e20 <= np.percentile(e20, 25), 480)[:len(z)].nonzero()[0]] if len(z) > 9600 else z
    z = chiado(z, fundo, o.get('tira', 0)); e = env(z, .5); m = int((t * SR) - a); w = int(o.get('busca', .03) * SR); k = max(0, m - w) + int(e[max(0, m - w):m + w].argmax()); i = k; alvo = max(e[k] - o.get('sobe', 26), np.percentile(env(z, 5), 12) + 4)
    while i > 0 and e[i] > alvo and k - i < int(.06 * SR): i -= 1
    i = max(0, i - 12); e5 = env(z, 4); fim = min(len(z), i + int(o.get('max', .12) * SR)); baixo = max(e5[k:fim].max() - o.get('desce', 38), np.percentile(e5, 12) + 3); J = np.nonzero(e5[k:fim] > baixo)[0]; j = min(fim, k + (int(J[-1]) if len(J) else 0) + int(.008 * SR)); j = max(j, k + int(.01 * SR))
    y = z[i:j].copy(); k -= i; y *= np.exp(-np.maximum(0, np.arange(len(y)) - k - int(.004 * SR)) / (o['cauda'] * 48)) if o.get('cauda') else 1.; f = max(48, int(len(y) * .35)); y[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2; y[:12] *= np.linspace(0, 1, 12); ey = env(y, .5)
    return y, dict(inicio=round((a + i) / SR, 4), fim=round((a + j) / SR, 4), ataque_ms=round(float(np.nonzero(ey > ey.max() - 12)[0][0]) / 48, 2), acima_do_fundo=round(float(e[k] - q)))

def longo(x, c, o):
    a, b = int(c[0] * SR), min(len(x), int(c[1] * SR)); z = agudo(grave(x[max(0, a - SR):b], o.get('grave', 70), o.get('ordem', 2)), o.get('agudo')); e = env(z, 20)[::480]; f = z[np.repeat(e <= np.percentile(e, 8), 480)[:len(z)].nonzero()[0]]; z = chiado(z, f, o.get('tira', 0)) if len(f) > 2048 else z; y = z[min(a, SR):].copy()
    for k, v in ((o.get('entra', .004), 0), (o.get('sai', .12), 1)): k = min(len(y) // 2, max(8, int(k * SR))); r = np.sin(np.linspace(0, np.pi / 2, k)) ** 2; (y.__setitem__(slice(-k, None), y[-k:] * r[::-1]) if v else y.__setitem__(slice(0, k), y[:k] * r))
    w = env(y, 120); h = env(grave(x, o.get('grave', 70)), 20)[::480]; return y, dict(inicio=c[0], fim=round(b / SR, 3), pico_ms=int(w.argmax() / 48), acima_do_fundo=round(float(env(y, 20).max() - np.percentile(h, 8))))

def cama(x, c, o):
    "fecha em laco: o fim se dissolve no que vinha antes do inicio, entao a volta cai na amostra seguinte"
    x = x[:, None] if x.ndim == 1 else x; L = int(o.get('laco', 4) * SR); a, b = max(L, int(c[0] * SR)), min(len(x), int(c[1] * SR)); z = agudo(grave(x[:b], o.get('grave', 45), o.get('ordem', 2)), o.get('agudo')); y = z[a:b].copy(); r = np.linspace(0, np.pi / 2, L)[:, None]; co = np.corrcoef(z[b - L:b, 0], z[a - L:a, 0])[0, 1]
    y[-L:] = y[-L:] * np.cos(r) + z[a - L:a] * np.sin(r)
    if o.get('calma'):                                                                       # segura rajada: metade da variacao lenta (3 s)
        n = 3 * SR; p = np.concatenate([y[-n:], y, y[:n]]); p = (p ** 2).mean(1); q = np.concatenate([[0], np.cumsum(p)]); v = (q[2 * n:] - q[:-2 * n])[:len(y)] / (2 * n); y *= ((v.mean() / v) ** (o['calma'] / 2))[:, None]
    return y, dict(inicio=round(a / SR, 2), fim=round(b / SR, 2), emenda_s=L / SR, parecenca_na_emenda=round(float(co), 3))

def anel(y):
    "quanto a cauda do toque canta numa nota so (dB acima do vizinho): areia e folha ficam perto de 10; metal, louca e plastico passam de 18"
    z = y[int(.006 * SR):int(.046 * SR)]
    if len(z) < 480: return 0., 0
    P = np.abs(np.fft.rfft(z * np.hanning(len(z)), 8192)) ** 2; f = np.fft.rfftfreq(8192, 1 / SR); k = np.nonzero((f > 500) & (f < 12000))[0]; w = int(700 / f[1]); m = np.array([np.median(P[max(0, i - w):i + w]) for i in k[::4]]); r = P[k[::4]] / (m + 1e-20); return round(float(10 * np.log10(r.max())), 1), int(f[k[::4]][r.argmax()])

def centro(y): P = np.abs(np.fft.rfft(y * np.hanning(len(y)) if len(y) > 2000 else y, max(4096, len(y)))) ** 2; f = np.fft.rfftfreq(max(4096, len(y)), 1 / SR); return int((P * f).sum() / P.sum()), round(float(P[f < 500].sum() / P.sum()), 2)

if __name__ == '__main__':
    pasta, fontes, saida = sys.argv[1:4]; F = json.load(open(fontes)); ficha = json.load(open(f'{pasta}/fichas.json')); I = []; os.makedirs(saida + '/provas', exist_ok=True); cru = {}
    for fam, o in F.items():
        if fam[0] == '_': continue
        os.makedirs(f'{saida}/{fam}', exist_ok=True); n = 0; T = []
        for i, cortes in o['de'].items():
            if i not in cru: cru = {i: le(f'{pasta}/{i}.flac', 2)}                            # um de cada vez na memoria
            if isinstance(cortes, dict):
                q = {**o, **cortes}; x = canal(cru[i], q.get('canal')); ts, a, b = escolhe(x, q['auto'], q); print(f'  {fam} {i}: {a} toques, {b} servem, escolhidos {ts}'); cortes = [{**cortes, 't': t} for t in ts]
            for c in cortes:
                p = {**o, **(c if isinstance(c, dict) else {})}; jan = p.get('mede', 25 if o['tipo'] == 'toque' else 400); c = c['t'] if isinstance(c, dict) else c; x = cru[i]
                if np.abs(x[:, 0] - x[:, 1]).max() < 1e-6: x = x[:, 0]
                if o['tipo'] == 'cama': y, r = cama(x, c, p); g = o['nivel'] - lufs(y)
                else: x = canal(x, p.get('canal')); y, r = (toque if o['tipo'] == 'toque' else longo)(x, c, p); y = tom(y, p['semi']) if p.get('semi') else y; g = o['nivel'] - forte(y, jan)
                pk = float(db(y).max()); g = min(g, o.get('teto', -3) - pk); y = y * lin(g); n += 1; nome = f'{fam}/{fam}_{n:02d}'
                arqs = [f'{nome}.wav'] if y.ndim == 1 or y.shape[1] == 1 else [f'{nome}_E.wav', f'{nome}_D.wav']
                for k, a in enumerate(arqs): grava(f'{saida}/{a}', y if y.ndim == 1 else y[:, k])
                m = y if y.ndim == 1 else y[:, 0]; ce, gr = centro(m[:20 * SR]); an, fa = anel(m) if o['tipo'] == 'toque' else (0., 0); ft = ficha[i]
                for a in arqs: I.append(dict(arquivo=a, familia=fam, tipo=o['tipo'], origem=i, **r, dur_ms=round(len(y) / SR * 1000, 1), ganho_db=round(g, 1), pico_db=round(float(db(y).max()), 1), nivel=round(lufs(y) if o['tipo'] == 'cama' else forte(m, jan), 1), centro_hz=ce, grave=gr, **(dict(anel_db=an, anel_hz=fa) if o['tipo'] == 'toque' else {}), licenca=ft['licenca'], autor=ft['autor'], titulo=ft['titulo']))
                u = I[-1]; T.append(faixa(m[:60 * SR], 640 if o['tipo'] == 'toque' else 990, f'{nome.split("/")[1]}  <- {i} {ft["titulo"][:40]}', [' '.join(f'{k.split("_")[0]} {u[k]}' for k in ('inicio', 'dur_ms', 'ataque_ms', 'pico_ms', 'acima_do_fundo', 'nivel', 'pico_db', 'ganho_db', 'centro_hz', 'grave', 'anel_db', 'anel_hz') if k in u)], zoom=o['tipo'] != 'toque', he=90))
        print(fam, n, junta(T, 3 if o['tipo'] == 'toque' else 2, f'{saida}/provas/{fam}.jpg') if T else '', flush=True)
    json.dump(dict(versao=F.get('_versao', 1), taxa=SR, bits=24, nivel={k: [v['tipo'], v['nivel'], v.get('teto', -3)] for k, v in F.items() if k[0] != '_'}, sons=I), open(saida + '/indice.json', 'w'), ensure_ascii=False, indent=1); print('arquivos', len(I))
