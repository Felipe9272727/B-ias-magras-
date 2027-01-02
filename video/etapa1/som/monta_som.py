# monta_som.py: trilha de uma cena a partir do movimento gravado (.npz do contrato) e, se quiser, de uma lista de eventos. So precisa de numpy.
#
#   python3 monta_som.py --bib PASTA --anima cena.npz --planos planos.json --sai trilha.wav [--eventos eventos.txt] [--dur 20] [--semente 7] [--pistas PASTA]
#
# cena.npz      do contrato: qps, pecas, mundo, ponta (quadros x 8 x 3), apoio (quadros x 8). Cada vez que `apoio` passa de falso para verdadeiro
#               nasce um toque, no lugar de `ponta`. Se o arquivo trouxer o que o bloco ANDAR grava a mais, usa tambem: `pisadas` (hora exata de cada
#               passo), `carga` (peso em cada pata) e `info` (eventos deposita, puxa, assenta). Opcional: `piso` (quadros x 8): 0 areia seca, 1 pedra.
# eventos.txt   uma linha por evento:  evento tempo x intensidade [duracao]      tempo em segundos, x em metros no mundo, intensidade 1 = normal
# planos.json   cameras da cena: [{"ini": 0, "fim": 4, "pos": [x,y,z], "alvo": [x,y,z], "campo": graus na horizontal, "pos_fim": .., "alvo_fim": ..}]
#               Aceita tambem o modulo de cameras do bloco LUZ (--planos ../luz/cameras_a.py). Se o .npz tiver a peca `camera` e a chave `campo`, valem eles
# --troca a=b   usa a familia b no lugar da a (ex.: --troca pata_areia=pata_molhada)
# --pistas      grava tambem as tres pistas separadas (patas, eventos, cama) e a lista de toques, para a mixagem final
import argparse, json, os, wave
import numpy as np

SR = 48000
PATAS = ['E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4']
VOZ = {'1': (1.2, -1.5), '2': (-.6, .8), '3': (-1.0, 1.2), '4': (.8, -1.0)}   # par da pata: semitons, dB (a 2a e a 3a sao as grandes e empurram mais)
ALVO_CAMA = -30.0      # LUFS
TETO = -1.0            # dBTP
GANHO_PATA = 0.0       # dB sobre o nivel da biblioteca, a 30 cm da camera
REF = .30              # m: distancia em que o som toca no nivel da biblioteca
PERSP = .65            # 1 = lei fisica (-6 dB cada vez que dobra); menos que 1 = o que o cinema costuma fazer
ABRE = .55             # quanto o som acompanha a posicao na tela (0 = centro, 1 = caixa inteira)

# evento -> camadas: familia, ganho dB, atraso s, semitons (min, max)
EVENTOS = {
    'toque':         [('pata_areia', 0, 0, (-1, 1)), ('pata_peso', -8, 0, (-2, 2))],
    'toque_pedra':   [('pata_pedra', -4, 0, (-1, 1))],
    'solta':         [('pata_raspa', -11, 0, (0, 3))],
    'pousa_trouxa':  [('alga_seca', 1, 0, (-2, 0)), ('areia_baque', -2, .012, (-1, 1)), ('pata_raspa', -7, .05, (-2, 0))],
    'alga_mexe':     [('alga_seca', -10, 0, (0, 3))],
    'pinca_mexe':    [('casca_raspa', -9, 0, (0, 2))],
    'pinca_abre':    [('casca_raspa', -4, 0, (-1, 1)), ('casca_estalo', -5, .06, (-1, 1))],
    'pinca_fecha':   [('casca_estalo', -2, 0, (-1, 1))],
    'areia_puxa':    [('areia_puxa', 0, 0, (-1, 1))],
    'areia_escorre': [('areia_cai', -3, 0, (0, 0))],
    'assenta':       [('areia_baque', 1, 0, (-2, 0)), ('pata_areia', -3, .004, (-4, -2)), ('pata_raspa', -8, .03, (-3, -1))],
    'onda':          [('onda_areia', 0, 0, (0, 0))],
    'espuma':        [('espuma', -4, 0, (0, 0))],
}
CAMA = [('cama_vento', 0.0), ('cama_mar', -2.0)]      # familia, peso dB antes do acerto final


def db(x): return 20 * np.log10(np.maximum(np.abs(x), 1e-9))
def lin(d): return 10 ** (d / 20)


def le_wav(p):
    with wave.open(p, 'rb') as w: c, b, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes(); d = w.readframes(n)
    assert sr == SR, f'{p}: {sr} Hz, esperava {SR}'
    if b == 3: a = np.frombuffer(d, np.uint8).reshape(-1, 3).astype(np.int32); x = ((a[:, 0] << 8 | a[:, 1] << 16 | a[:, 2] << 24) >> 8) / 8388608.
    else: x = np.frombuffer(d, {2: np.int16, 4: np.int32}[b]) / (32768. if b == 2 else 2147483648.)
    return x.astype(np.float64) if c == 1 else x.reshape(-1, c).astype(np.float64)


def grava(p, x):
    "WAV de 24 bits"
    i = np.clip(np.round(np.asarray(x) * 8388607), -8388608, 8388607).astype(np.int32); b = np.stack([i & 255, i >> 8 & 255, i >> 16 & 255], -1).astype(np.uint8)
    with wave.open(p, 'wb') as w: w.setnchannels(1 if i.ndim == 1 else i.shape[1]); w.setsampwidth(3); w.setframerate(SR); w.writeframes(b.tobytes())


def _k2(f):
    "ganho de energia do filtro K (ITU-R BS.1770) em cada frequencia"
    z = np.exp(-2j * np.pi * f / SR); h = lambda b, a: (b[0] + b[1] * z + b[2] * z * z) / (1 + a[0] * z + a[1] * z * z)
    return np.abs(h((1.53512485958697, -2.69169618940638, 1.19839281085285), (-1.69065929318241, .73248077421585)) * h((1, -2, 1), (-1.99004745483398, .99007225036621)))


def kpond(x):
    x = x[:, None] if x.ndim == 1 else x; n = len(x); return np.fft.irfft(np.fft.rfft(x, axis=0) * _k2(np.fft.rfftfreq(n, 1 / SR))[:, None], n, axis=0)


def janela(x, s=.4, passo=.1):
    "potencia K de cada janela, somada nos canais"
    c = np.concatenate([[0], np.cumsum((kpond(x) ** 2).sum(1))]); n = int(s * SR); i = np.arange(0, max(1, len(c) - n), int(passo * SR)); return (c[np.minimum(i + n, len(c) - 1)] - c[i]) / n


def lufs(x):
    "volume integrado com as duas portas da norma"
    p = janela(x); l = lambda q: -.691 + 10 * np.log10(q + 1e-15); a = p[l(p) > -70]
    if not len(a): return -99.
    b = a[l(a) > l(a.mean()) - 10]; return float(l(b.mean()))


def pico_real(x):
    "pico com 4 vezes mais amostras (dBTP)"
    x = x[:, None] if x.ndim == 1 else x; n = len(x); X = np.fft.rfft(x, axis=0); return float(db(np.fft.irfft(np.concatenate([X, np.zeros((2 * n + 1 - len(X), x.shape[1]))]), 4 * n, axis=0) * 4).max())


def tom(x, semi):
    "muda o tom (e a duracao) como fita mais rapida: semi > 0 fica mais agudo e mais curto"
    n = len(x); m = max(32, int(round(n / 2 ** (semi / 12)))); k = min(n, m) // 2 + 1; X = np.fft.rfft(x); Y = np.zeros(m // 2 + 1, complex); Y[:k] = X[:k]; return np.fft.irfft(Y, m) * m / n


def abafa(x, fc):
    "passa-baixa suave: coisa longe perde agudo"
    return x if fc > 19000 else np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (np.fft.rfftfreq(len(x), 1 / SR) / fc) ** 2), len(x))


class Biblioteca:
    "sorteia sem repetir: a mesma gravacao so volta depois que passaram quase todas da familia"
    def __init__(s, pasta, rng, troca=None):
        s.ix = json.load(open(os.path.join(pasta, 'indice.json'))); s.p = pasta; s.rng = rng; s.fam = {}; s.ult = {}; s.som = {}
        for a in s.ix['sons']: s.fam.setdefault(a['familia'], []).append(a['arquivo'])
        for a, b in (troca or {}).items(): s.fam[a] = s.fam[b]
    def pega(s, f):
        L = s.fam[f]; u = s.ult.setdefault(f, []); op = [a for a in L if a not in u] or L; a = op[int(s.rng.integers(len(op)))]; u.append(a); del u[:-max(1, int(len(L) * .6))]
        return a, s.abre(a)
    def abre(s, a):
        if a not in s.som: s.som[a] = le_wav(os.path.join(s.p, a))
        return s.som[a]


class Camera:
    def __init__(s, planos=None, npz=None):
        s.n = s.mod = s.pl = None
        if npz is not None and 'camera' in list(npz['pecas']): s.n = (npz['mundo'][:, list(npz['pecas']).index('camera')].astype(float), np.broadcast_to(np.asarray(npz['campo'], float), (len(npz['mundo']),)) if 'campo' in npz else np.full(len(npz['mundo']), 30.), float(npz['qps']))
        elif isinstance(planos, str) and planos.endswith('.py'):
            import importlib.util as iu
            e = iu.spec_from_file_location('cameras_da_cena', planos); s.mod = iu.module_from_spec(e); e.loader.exec_module(s.mod); q = float(npz['qps']); c = npz['mundo'][:, list(npz['pecas']).index('corpo'), :3, 3].astype(float); k = int(.25 * q) | 1
            c = np.stack([np.convolve(np.pad(v, k // 2, 'edge'), np.ones(k) / k, 'valid') for v in c.T], 1); s.corpo = lambda t: tuple(c[min(len(c) - 1, max(0, int(round(t * q))))])
        else: s.pl = json.load(open(planos)) if isinstance(planos, str) else planos or [dict(ini=0, fim=1e9, pos=[0, -.6, .05], alvo=[0, 0, .03], campo=35)]
    def onde(s, t):
        "no instante t: lugar da camera, para onde olha, lado direito da imagem, campo na horizontal"
        if s.n: M = s.n[0][min(len(s.n[0]) - 1, int(t * s.n[2]))]; return M[:3, 3], -M[:3, 2], M[:3, 0], s.n[1][min(len(s.n[1]) - 1, int(t * s.n[2]))]
        if s.mod: c = s.mod.camera(next((n for n, a, b in s.mod.PLANOS if a <= t < b), s.mod.PLANOS[-1][0]), t, s.corpo); p, v, a = np.array(c['pos']), np.array(c['alvo']), 2 * np.degrees(np.arctan(24.89 / 2 / c['mm']))
        else: q = next((q for q in s.pl if q['ini'] <= t < q['fim']), s.pl[-1]); u = np.clip((t - q['ini']) / max(1e-6, q['fim'] - q['ini']), 0, 1); u = u * u * (3 - 2 * u); p, v = (np.asarray(q[k], float) * (1 - u) + np.asarray(q.get(k + '_fim', q[k]), float) * u for k in ('pos', 'alvo')); a = q['campo']
        f = (v - p) / np.linalg.norm(v - p); r = np.cross(f, (0, 0, 1)); return p, f, r / np.linalg.norm(r), a
    def ve(s, P, t):
        "ponto do mundo no instante t -> posicao na tela (-1 esquerda, 1 direita, fora passa disso) e distancia em metros"
        c, f, r, a = s.onde(t); d = np.asarray(P, float) - c; return float((d @ r) / max(1e-3, d @ f) / np.tan(np.radians(a) / 2)), float(np.linalg.norm(d))


class Mesa:
    def __init__(s, n, bib, cam, rng): s.b = {k: np.zeros((n, 2)) for k in ('patas', 'eventos', 'cama')}; s.bib, s.cam, s.rng = bib, cam, rng; s.feito = []
    def toca(s, pista, nome, t, P, forca=1., dur=None, semi=0., db_mais=0., quem=''):
        tela, d = s.cam.ve(P, t); g = -20 * np.log10(d / REF) * PERSP; g = float(np.clip(g, -14, 5)) - 3.5 * max(0, abs(tela) - 1); pan = float(np.clip(tela, -1.4, 1.4)) * ABRE; A = (np.clip(pan, -1, 1) + 1) * np.pi / 4; lr = np.array([np.cos(A), np.sin(A)])
        for f, gl, at, (a, b) in EVENTOS[nome]:
            arq, x = s.bib.pega(f); st = semi + float(s.rng.uniform(a, b)); x = tom(x, st) if abs(st) > .01 else x; gd = gl + g + db_mais + 20 * np.log10(max(.02, forca)) * .8 + float(s.rng.normal(0, .9 if f.startswith('pata') else .5))
            if dur and f == EVENTOS[nome][0][0]: x = estica(x, dur, s.rng)
            x = abafa(x, 22000 / (1 + max(0, d - REF) * 1.1)) * lin(gd); i = int(round((t + at) * SR)); B = s.b[pista]; j = min(len(B), i + len(x))
            if i < 0 or i >= len(B): continue
            B[i:j] += x[:j - i, None] * lr
            s.feito.append(dict(t=round(t + at, 4), pista=pista, evento=nome, quem=quem, arquivo=arq, db=round(gd, 1), semi=round(st, 2), tela=round(tela, 2), dist=round(d, 3), pan=round(pan, 2)))


def estica(x, dur, rng):
    "deixa um som continuo (areia, onda) com a duracao pedida: corta com saida suave ou emenda nele mesmo"
    n = int(dur * SR); c = int(min(.4, dur / 4) * SR)
    while len(x) < n: k = min(c, len(x) // 3); r = np.sin(np.linspace(0, np.pi / 2, k)); x = np.concatenate([x[:-k], x[-k:] * r[::-1] + x[len(x) // 4:len(x) // 4 + k] * r, x[len(x) // 4 + k:]])
    x = x[:n].copy(); k = min(n, int(.35 * SR)); x[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2; return x


def pousos(A):
    "toques (instante, pata, ponto, velocidade de chegada, peso em dB, piso) e saidas (instante, pata, ponto)"
    q = float(A['qps']); ap = A['apoio'].astype(bool); pt = A['ponta'].astype(float); N = len(ap); R, S = [], []; carga = A.get('carga'); K = []
    if 'pisadas' in A: K = [(int(p), float(t), float(u), np.array([x, y, z], float)) for p, t, u, x, y, z in A['pisadas']]
    else:
        for i in range(ap.shape[1]):
            for k in range(1, N):
                if ap[k, i] and not ap[k - 1, i]:
                    v = (pt[k - 1, i, 2] - pt[max(0, k - 2), i, 2]) * q; f = (pt[k - 1, i, 2] - pt[k, i, 2]) / max(1e-4, -v) * q if v < -1e-3 else .5      # encosta entre dois quadros
                    e = k + int(np.argmin(ap[k:, i])) if not ap[k:, i].all() else 10 ** 6; K.append((i, (k - 1 + float(np.clip(f, 0, 1))) / q, (e - .5) / q, pt[k, i]))
            if ap[0, i] and not ap[:, i].all(): K.append((i, -1., (int(np.argmin(ap[:, i])) - .5) / q, pt[0, i]))
    for i, t, u, P in K:
        k = min(N - 1, int(np.ceil(t * q)))
        if 0 < t < (N - 1) / q:
            a = pt[max(0, k - 2):max(1, k), i]; v = abs(a[-1, 2] - a[0, 2]) * q / max(1, len(a) - 1) + .25 * np.linalg.norm(a[-1, :2] - a[0, :2]) * q / max(1, len(a) - 1); m = slice(k, min(N, k + max(2, int(.12 * q))))
            peso = 20 * np.log10(np.clip(float(carga[m, i].max()) / .18, .3, 2.5)) * .5 if carga is not None else 3 * np.log2(5 / max(2, int(ap[k].sum()))); R.append((t, i, P, max(.005, v), float(np.clip(peso, -3, 4)), int(A['piso'][k, i]) if 'piso' in A else 0))
        if 0 < u < (N - 1) / q: S.append((u, i, P))
    return sorted(R, key=lambda r: r[0]), sorted(S, key=lambda r: r[0])


def eventos_npz(A):
    "eventos que o bloco ANDAR ja grava com hora: largar a carga, puxar areia, bater em cima"
    R = []
    for e in json.loads(str(A['info'])).get('eventos', []) if 'info' in A else []:
        if e['o'] == 'deposita': R += [('pousa_trouxa', e['encosta'], e['x'], 1., None), ('pinca_abre', e['solta'], e['x'] + .01, .9, None)]
        if e['o'] == 'puxa': x = (e['de'][0] + e['para'][0]) / 2; d = e['ate'] - e['t']; R += [('areia_puxa', e['t'], x, 1., d + .08), ('areia_escorre', e['t'] + .55 * d, e['para'][0], .7, .5 * d + .55)]
        if e['o'] == 'assenta': R.append(('assenta', e['t'], e['x'], 1., None))
    return R


def automaticos(A):
    "a trouxa farfalha quando o corpo da um tranco; a pinca estala quando o dedo se mexe"
    N = [str(x) for x in A['pecas']]; q = float(A['qps']); M = A['mundo'].astype(float); R = []; liso = lambda v: np.convolve(np.pad(v, 2, 'edge'), np.ones(5) / 5, 'valid')
    for n in ('provisao', 'trouxa'):
        if n in N:
            p = M[:, N.index(n), :3, 3]; a = np.zeros(len(p)); a[1:-1] = np.linalg.norm(p[2:] - 2 * p[1:-1] + p[:-2], axis=1) * q * q; a = liso(a); m = np.percentile(a, 60) + .15; u = -9
            for k in range(1, len(a) - 1):
                if a[k] > m and a[k] >= a[k - 1] and a[k] > a[k + 1] and (k - u) / q > .16: R.append(('alga_mexe', k / q, p[k], float(np.clip((a[k] / m) ** .5 * .8, .4, 1.5)))); u = k
    for l in 'ED':
        a, b = f'pinca_{l}_palma', f'pinca_{l}_dedo'
        if a in N and b in N:
            r = np.linalg.inv(M[:, N.index(a)]) @ M[:, N.index(b)]; g = np.degrees(np.arccos(np.clip((np.einsum('qij,ij->q', r[:, :3, :3], r[0, :3, :3]) - 1) / 2, -1, 1))); w = np.abs(np.gradient(liso(g))) * q; k = 1
            while k < len(w):
                if w[k] > 25 and w[k - 1] <= 25:
                    f = k
                    while f < len(w) - 1 and w[f] > 25: f += 1
                    if abs(g[f] - g[k]) > 5: R.append(('pinca_mexe', k / q, M[k, N.index(b), :3, 3], float(np.clip(w[k:f + 1].max() / 120, .4, 1.5))))
                    k = f
                k += 1
    return R


def cama(bib, n, rng):
    "vento e mar: cada arquivo da biblioteca ja fecha em laco sem emenda; esquerda e direita leem pontos diferentes dele"
    S = np.zeros((n, 2))
    for f, g in CAMA:
        if f not in bib.fam: continue
        L = bib.fam[f]; par = {}
        for a in L: par.setdefault(a.rsplit('_', 1)[0] if a[:-4].endswith(('_E', '_D')) else a, []).append(a)
        for k in par:
            arqs = sorted(par[k], reverse=True); o = int(rng.integers(0, len(bib.abre(arqs[0]))))
            for c in (0, 1): x = bib.abre(arqs[c % len(arqs)]); i = (o + (0 if len(arqs) > 1 else c * int(len(x) * .41)) + np.arange(n)) % len(x); S[:, c] += x[i] * lin(g)
    return S


def monta(bib_pasta, anima=None, eventos=None, planos=None, dur=None, semente=7, auto=True, alvo_cama=ALVO_CAMA, troca=None):
    rng = np.random.default_rng(semente); bib = Biblioteca(bib_pasta, rng, troca); A = np.load(anima, allow_pickle=False) if anima else None; A = {k: A[k] for k in A.files} if A is not None else None
    dur = dur or (len(A['apoio']) / float(A['qps'])); n = int(round(dur * SR)); cam = Camera(planos, A); m = Mesa(n, bib, cam, rng); tq = []
    L = eventos_npz(A) if A is not None and auto else []
    for l in open(eventos) if eventos else ():
        p = l.split('#')[0].split()
        if p: L.append((p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4]) if len(p) > 4 else None))
    if A is not None:
        tq, sai = ([r for r in l if r[0] < dur - .03] for l in pousos(A)); vm = np.median([r[3] for r in tq]) if tq else 1
        for t, i, P, v, peso, piso in tq: st, g = VOZ[PATAS[i][1]]; m.toca('patas', 'toque_pedra' if piso == 1 else 'toque', t, P, float(np.clip((v / vm) ** .7, .4, 1.9)), semi=st, db_mais=GANHO_PATA + g + peso, quem=PATAS[i])
        for t, i, P in sai: m.toca('patas', 'solta', t, P, 1., semi=VOZ[PATAS[i][1]][0], db_mais=GANHO_PATA, quem=PATAS[i])
        for e, t, P, f in automaticos(A) if auto else ():
            if not (e == 'pinca_mexe' and any(u[0].startswith('pinca') and abs(u[1] - t) < .3 for u in L)) and not (e == 'alga_mexe' and any(u[0] == 'pousa_trouxa' and t > u[1] - .12 for u in L)): m.toca('eventos', e, t, P, f, quem='auto')
    for e, t, x, f, d in L: m.toca('eventos', e, t, (x, 0, .01), f, dur=d, quem='lista')
    c = cama(bib, n, rng); m.b['cama'] = c * lin(alvo_cama - lufs(c)) if np.abs(c).max() > 0 else c
    k = int(.03 * SR); r = np.ones(n); r[:k] = np.linspace(0, 1, k); r[-k:] = np.linspace(1, 0, k)
    for p in m.b: m.b[p] *= r[:, None]
    T = sum(m.b.values()); tp = pico_real(T); corte = min(0., TETO - .3 - tp)
    if corte < 0: T = T * lin(corte); m.b = {p: x * lin(corte) for p, x in m.b.items()}
    R = dict(duracao=dur, toques=len(tq), eventos=sum(f['pista'] == 'eventos' for f in m.feito), volume=dict(total=round(lufs(T), 1), **{p: round(lufs(x), 1) for p, x in m.b.items()}), pico_real=round(pico_real(T), 2), ganho_de_seguranca=round(corte, 2), **audivel(m, tq))
    return T, m, R


def banda(x, a, b): X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < a) | (f > b)] = 0; return np.fft.irfft(X, len(x), axis=0)


def audivel(m, tq):
    "quanto cada toque sobe acima da cama, na faixa de 2 a 9 kHz em que ele mora (20 ms)"
    if not tq: return {}
    a, b = ((banda(m.b[p], 2000, 9000) ** 2).sum(1) for p in ('patas', 'cama')); ca, cb = (np.concatenate([[0], np.cumsum(v)]) for v in (a, b)); n = int(.02 * SR); D = []
    for t, *_ in tq: i = min(len(a) - n, int(t * SR)); j = max(0, i - int(.25 * SR)); D.append(10 * np.log10((ca[i + n] - ca[i]) / n / ((cb[i + n] - cb[j]) / (i + n - j)) + 1e-9))
    D = np.array(D); return dict(toque_acima_da_cama_db=dict(mediana=round(float(np.median(D)), 1), pior=round(float(D.min()), 1), parte_acima_de_6=round(float((D > 6).mean()), 2)))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); [p.add_argument('--' + k) for k in ('bib', 'anima', 'eventos', 'planos', 'sai', 'pistas')]; p.add_argument('--dur', type=float); p.add_argument('--semente', type=int, default=7); p.add_argument('--sem_auto', action='store_true'); p.add_argument('--troca', nargs='*', default=[]); a = p.parse_args()
    T, m, R = monta(a.bib, a.anima, a.eventos, a.planos, a.dur, a.semente, not a.sem_auto, troca=dict(t.split('=') for t in a.troca)); grava(a.sai, T); print(json.dumps(R, ensure_ascii=False, indent=1))
    if a.pistas:
        os.makedirs(a.pistas, exist_ok=True); [grava(f'{a.pistas}/{k}.wav', x) for k, x in m.b.items()]; json.dump(R, open(f'{a.pistas}/relatorio.json', 'w'), ensure_ascii=False, indent=1); K = list(m.feito[0]) if m.feito else []
        open(f'{a.pistas}/toques.tsv', 'w').write('\t'.join(K) + '\n' + '\n'.join('\t'.join(str(f[k]) for k in K) for f in sorted(m.feito, key=lambda f: f['t'])) + '\n')
