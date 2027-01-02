# monta_som.py: trilha de uma cena a partir do movimento gravado (.npz do contrato), do relogio da cena e, se quiser, de uma lista de eventos. So numpy.
#
#   python3 monta_som.py --bib PASTA --anima cena.npz --tempo ../cena_a/tempo.json --planos ../luz/cameras_a.py --sai trilha.wav
#                        [--eventos eventos.txt] [--dur 20] [--semente 7] [--pistas PASTA] [--troca a=b]
#
# cena.npz      do contrato: qps, pecas, mundo, ponta (quadros x 8 x 3), apoio (quadros x 8). Cada vez que `apoio` passa de falso para verdadeiro
#               nasce um toque, no lugar de `ponta`. Se o arquivo trouxer o que o bloco ANDAR grava a mais, usa tambem: `pisadas` (hora exata de cada
#               passo), `peso` (parte do peso do bicho em cada pata) e `info` (eventos deposita, puxa, assenta). Opcional: `piso` (quadros x 8): 0 areia seca, 1 pedra, 2 areia molhada.
# tempo.json    o relogio unico da cena A: trouxa encosta e cede, dedo abre, puxadas (entra, arrasta, solta), alisa, pata assenta.
#               Se o .npz ja traz o mesmo gesto com hora, vale o do .npz (a palavra final e do ANDAR).
# eventos.txt   uma linha por evento:  evento tempo x intensidade [duracao]      tempo em segundos, x em metros no mundo, intensidade 1 = normal
#               linha especial:  cama tempo familia=dB,familia=dB [LUFS]         troca o fundo a partir dali (passagem de 1,5 s)
# planos        cameras da cena: o modulo do bloco LUZ (.py) ou um json [{"ini", "fim", "pos", "alvo", "campo", "pos_fim", "alvo_fim"}]. Peca `camera` no .npz ganha dos dois
# --troca a=b   usa a familia b no lugar da a (ex.: --troca pata_areia=pata_molhada)
# --ajuste     muda o peso de uma camada sem mexer no codigo: toque.pata_unha=-6 soma -6 dB; toque=-3 soma na linha toda
# --pistas      grava tambem as tres pistas separadas (patas, eventos, cama) e a lista de toques, para a mixagem final
import argparse, json, os, wave
import numpy as np

SR = 48000
PATAS = ['E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4']
VOZ = {'1': (1.2, -1.5), '2': (-.6, .8), '3': (-1.0, 1.2), '4': (.8, -1.0)}   # par da pata: semitons, dB (a 2a e a 3a sao as grandes e empurram mais)
ALVO_CAMA = -30.0      # LUFS
TETO = -1.0            # dBTP
GANHO_PATA = -1.5      # dB sobre o nivel da biblioteca, a 30 cm da camera
REF = .30              # m: distancia em que o som toca no nivel da biblioteca
PERSP = .65            # 1 = lei fisica (-6 dB cada vez que dobra); menos que 1 = o que o cinema costuma fazer
ABRE = .55             # quanto o som acompanha a posicao na tela (0 = centro, 1 = caixa inteira)

# evento -> camadas: familia, ganho dB, atraso s, semitons (min, max)
EVENTOS = {
    'toque':          [('pata_areia', -3, 0, (-1, 2)), ('pata_unha', -3, 0, (-2, 2)), ('pata_peso', -20, 0, (-1, 3))],
    'toque_pedra':    [('pata_pedra', -4, 0, (-1, 1))],
    'toque_molhado':  [('pata_molhada', 0, 0, (-1, 1)), ('pata_peso', -20, 0, (-1, 2))],
    'sai_da_agua':    [('pata_agua', 0, 0, (-1, 2)), ('agua_bolha', -6, .03, (0, 3)), ('agua_pinga', -8, .24, (-1, 2)), ('agua_pinga', -12, .45, (-1, 3))],
    'solta':          [('pata_raspa', -9, 0, (0, 3))],
    'trouxa_encosta': [('alga_seca', 0, 0, (-2, 0)), ('areia_baque', -4, .012, (-1, 1))],
    'trouxa_cede':    [('alga_aperta', -4, 0, (-1, 1))],
    'dedo_abre':      [('casca_raspa', -7, 0, (-1, 1)), ('casca_estalo', -7, .05, (-1, 1)), ('alga_estala', -5, .11, (-1, 1))],
    'trouxa_acomoda': [('alga_estala', -4, 0, (-1, 1)), ('alga_estala', -7, .19, (0, 2)), ('alga_estala', -10, .36, (0, 3))],
    'fiapo_solta':    [('alga_estala', -11, 0, (1, 4))],
    'alga_mexe':      [('alga_estala', -8, 0, (0, 3))],
    'pinca_mexe':     [('casca_raspa', -10, 0, (0, 2))],
    'pinca_abre':     [('casca_raspa', -4, 0, (-1, 1)), ('casca_estalo', -5, .06, (-1, 1))],
    'pinca_fecha':    [('casca_raspa', -7, 0, (1, 2)), ('casca_estalo', -6, .05, (-1, 1)), ('casca_bate', 0, .09, (-2, 0))],
    'puxa_entra':     [('areia_entra', -7, 0, (-1, 2))],
    'puxa_arrasta':   [('areia_puxa', -3, 0, (-1, 2)), ('areia_cai', -12, .1, (0, 2))],
    'puxa_solta':     [('pata_raspa', -5, 0, (-1, 1)), ('areia_cai', -4, .05, (-1, 1))],
    'alisa':          [('areia_puxa', -9, 0, (1, 3))],
    'areia_escorre':  [('areia_cai', -4, 0, (-1, 1))],
    'assenta':        [('areia_baque', 0, 0, (-2, 0)), ('pata_areia', -2, .004, (-4, -2)), ('areia_cai', -12, .05, (0, 1))],
    'assenta_sai':    [('pata_raspa', -6, 0, (-1, 1))],                                   # depois dela, so vento e mar
    'onda':           [('onda_areia', 0, 0, (0, 0))],
    'espuma':         [('espuma', -4, 0, (0, 0))],
}
PELO_PICO = ('onda',)                                 # a hora do evento e a do ponto mais forte (a onda chega ao ponto mais alto da praia), nao a do comeco
CAMA = [('cama_mar', 0.0), ('cama_mar_perto', -5.0), ('cama_vento', -7.0)]      # familia, peso dB antes do acerto final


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


PULA = {}      # evento -> parte que fica sem som (0 a 1): os toques mais leves calam primeiro, como numa mixagem de cinema
FORA = set()   # gravacoes que nao podem tocar (numero de origem)

class Biblioteca:
    "sorteia sem repetir: a mesma gravacao so volta depois que passaram quase todas da familia"
    def __init__(s, pasta, rng, troca=None):
        s.ix = json.load(open(os.path.join(pasta, 'indice.json'))); s.p = pasta; s.rng = rng; s.fam = {}; s.ult = {}; s.som = {}; s.ficha = {a['arquivo']: a for a in s.ix['sons']}
        for a in s.ix['sons']:
            if str(a['origem']) not in FORA: s.fam.setdefault(a['familia'], []).append(a['arquivo'])
        for a, b in (troca or {}).items(): s.fam[a] = s.fam[b]
    def pega(s, f):
        if f not in s.fam: raise SystemExit(f'a biblioteca {s.p} nao tem a familia {f}')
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
            arq, x = s.bib.pega(f); st = semi + float(s.rng.uniform(a, b)); x = tom(x, st) if abs(st) > .01 else x; gd = gl + g + db_mais + 20 * np.log10(max(.02, forca)) * .8 + float(s.rng.normal(0, 1.8 if f.startswith('pata') else .6))
            if dur and f == EVENTOS[nome][0][0]: x = estica(x, dur, s.rng)
            x = abafa(x, 22000 / (1 + max(0, d - REF) * 1.1)) * lin(gd); i = int(round((t + at - (s.bib.ficha[arq].get('pico_ms', 0) / 1000 if nome in PELO_PICO else 0)) * SR)); B = s.b[pista]
            if i <= -len(x): continue
            if i < 0: x = x[-i:] * np.minimum(1, np.arange(len(x) + i) / (.2 * SR)); i = 0      # ja tinha comecado quando a cena abre
            j = min(len(B), i + len(x))
            if i >= len(B) or j <= i: continue
            B[i:j] += x[:j - i, None] * lr
            s.feito.append(dict(t=round(t + at, 4), pista=pista, evento=nome, quem=quem, arquivo=arq, db=round(gd, 1), semi=round(st, 2), tela=round(tela, 2), dist=round(d, 3), pan=round(pan, 2)))


def estica(x, dur, rng):
    "deixa um som continuo (areia, onda) com a duracao pedida: corta com saida suave ou emenda nele mesmo"
    n = int(dur * SR); c = int(min(.4, dur / 4) * SR)
    while len(x) < n: k = min(c, len(x) // 3); r = np.sin(np.linspace(0, np.pi / 2, k)); x = np.concatenate([x[:-k], x[-k:] * r[::-1] + x[len(x) // 4:len(x) // 4 + k] * r, x[len(x) // 4 + k:]])
    x = x[:n].copy(); k = min(n, int(.35 * SR)); x[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2; return x


def pousos(A):
    "toques (instante, pata, ponto, velocidade de chegada, peso em dB, piso) e saidas (instante, pata, ponto)"
    q = float(A['qps']); ap = A['apoio'].astype(bool); pt = A['ponta'].astype(float); N = len(ap); R, S = [], []; carga = A.get('peso', A.get('carga')); K = []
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


def gestos(A, T):
    "gestos com hora, em linhas (evento, tempo, ponto, forca, duracao): o que o ANDAR gravou no .npz ganha; o que ele nao trouxe sai do relogio da cena"
    I = json.loads(str(A['info'])).get('eventos', []) if A is not None and 'info' in A else []; tem = {e['o'] for e in I}; m = T['marcos'] if T else {}; fr = T['dentro_de_cada_puxada'] if T else {}; R = []; N = [str(x) for x in A['pecas']] if A is not None else []
    def dedo(quem, t, x): n = quem + '_dedo'; return A['mundo'][min(len(A['mundo']) - 1, int(t * float(A['qps']))), N.index(n), :3, 3].astype(float) if n in N else np.array([x, 0, .01])
    u = lambda o: next((e['t'] for e in I if e['o'] == o), None); D = [(e['encosta'], e['solta'], np.array([e['x'], e['y'], 0.])) for e in I if e['o'] == 'deposita'] or ([(u('encosta'), u('solta'), np.zeros(3))] if u('encosta') is not None and u('solta') is not None else []) or ([(m['trouxa_encosta'], m['dedo_abre'][0], np.zeros(3))] if 'trouxa_encosta' in m else [])
    for a, b, P in D: R += [('trouxa_encosta', a, P, 1., None), ('trouxa_cede', a + .05, P, .9, max(.15, b - a - .03)), ('dedo_abre', b, P, 1., None), ('trouxa_acomoda', b + .08, P, 1., None), ('fiapo_solta', m.get('fiapo_solta_do_dedo', b + .7), P, 1., None)]
    if 'prepara' in m: R += [('alga_mexe', m['prepara'][0] + .1, np.zeros(3), .8, None), ('pinca_mexe', m['pinca_desce'][0] + .05, np.zeros(3), .8, None), ('alga_mexe', m['pinca_desce'][0] + .2, np.zeros(3), .9, None)]      # o braco com a trouxa comeca a se mexer
    L = [(e['quem'], e['crava'], e['larga'], dedo(e['quem'], e['crava'], 0), dedo(e['quem'], e['larga'], 0)) if 'crava' in e else (e['pata'], e['t'], e['ate'], np.array([*e['de'], 0.]), np.array([*e['para'], 0.])) for e in I if e['o'] in ('puxa', 'alisa')]; n = sum(e['o'] == 'puxa' for e in I) or len(m.get('puxadas', L))
    if not L:
        for k, (q, a, b) in enumerate(m.get('puxadas', []) + m.get('alisa', [])): u, v = (fr.get('vai_por_cima_ate_a_areia', .3), fr.get('entra_e_arrasta_com_peso', .55)) if k < n else (.25, .6); i = a + u * (b - a); j = i + v * (b - a); z = 1 if q.endswith('E') else -1; L.append((q, i, j, dedo(q, i, z * .066), dedo(q, j, z * .012)))
    for k, (q, a, b, P, Q) in enumerate(L):
        if k < n: R += [('puxa_entra', a, P, 1., None), ('puxa_arrasta', a + .05, (P + Q) / 2, 1., b - a), ('puxa_solta', b, Q, 1., None)]
        else: R += [('alisa', a, (P + Q) / 2, 1., b - a + .08), ('areia_escorre', b - .05, Q, .35, .5)]
    S = [(e['t'], e.get('sai', e['t'] + .4), np.array([e['x'], e['y'], 0.])) for e in I if e['o'] == 'assenta'] or ([(*m['pata_assenta'], np.zeros(3))] if 'pata_assenta' in m else [])
    for a, b, P in S: R += [('assenta', a, P, 1., None), ('assenta_sai', b, P, 1., None)]
    return R


def automaticos(A):
    "a trouxa farfalha quando o corpo da um tranco; a pinca estala quando o dedo se mexe"
    N = [str(x) for x in A['pecas']]; q = float(A['qps']); M = A['mundo'].astype(float); R = []; liso = lambda v: np.convolve(np.pad(v, 2, 'edge'), np.ones(5) / 5, 'valid')
    for n in ('provisao', 'trouxa'):
        if n in N:
            p = M[:, N.index(n), :3, 3]; a = np.zeros(len(p)); a[1:-1] = np.linalg.norm(p[2:] - 2 * p[1:-1] + p[:-2], axis=1) * q * q; a = liso(a); m = np.percentile(a, 60) + .15; u = -9
            for k in range(1, len(a) - 1):
                if a[k] > m and a[k] >= a[k - 1] and a[k] > a[k + 1] and (k - u) / q > .28: R.append(('alga_mexe', k / q, p[k], float(np.clip((a[k] / m) ** .5 * .8, .4, 1.5)))); u = k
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


def cama(bib, n, rng, trocas):
    "fundo: cada arquivo ja fecha em laco sem emenda; esquerda e direita leem pontos diferentes. trocas = [(tempo, {familia: dB}, LUFS)], passagem de 1,5 s"
    S = np.zeros((n, 2)); som = {}; t = np.arange(n) / SR; trocas = [(a, {f: g for f, g in M.items() if f in bib.fam}, c) for a, M, c in trocas]
    for f in {f for _, M, _ in trocas for f in M if f in bib.fam}:
        Y = np.zeros((n, 2)); par = {}
        for a in bib.fam[f]: par.setdefault(a.rsplit('_', 1)[0] if a[:-4].endswith(('_E', '_D')) else a, []).append(a)
        k = sorted(par)[int(rng.integers(len(par)))]; arqs = sorted(par[k], reverse=True); o = int(rng.integers(0, len(bib.abre(arqs[0]))))
        for c in (0, 1): x = bib.abre(arqs[c % len(arqs)]); Y[:, c] = x[(o + (0 if len(arqs) > 1 else c * int(len(x) * .41)) + np.arange(n)) % len(x)]
        som[f] = Y
    G = []
    for _, M, alvo in trocas: c = lin(alvo - lufs(sum(som[f] * lin(g) for f, g in M.items()))) if M else 0.; G.append({f: lin(g) * c for f, g in M.items()})
    for f in sorted(som):
        g = np.full(n, G[0].get(f, 0.))
        for k in range(1, len(G)): a, b = G[k - 1].get(f, 0.), G[k].get(f, 0.); u = np.clip((t - trocas[k][0] + .75) / 1.5, 0, 1); w = (np.sin(u * np.pi / 2), np.cos(u * np.pi / 2)) if a == 0 or b == 0 else (u, 1 - u); g = np.where(u > 0, b * w[0] + a * w[1], g)
        S += som[f] * g[:, None]
    return S


def monta(bib_pasta, anima=None, eventos=None, planos=None, dur=None, semente=7, auto=True, alvo_cama=ALVO_CAMA, troca=None, tempo=None):
    rng = np.random.default_rng(semente); bib = Biblioteca(bib_pasta, rng, troca); A = np.load(anima, allow_pickle=False) if anima else None; A = {k: A[k] for k in A.files} if A is not None else None
    T = json.load(open(tempo)) if tempo else None; dur = dur or (T['duracao'] if T else len(A['apoio']) / float(A['qps'])); n = int(round(dur * SR)); cam = Camera(planos, A); m = Mesa(n, bib, cam, rng); tq = []
    L = gestos(A, T) if auto else []; F = []
    for l in open(eventos) if eventos else ():
        p = l.split('#')[0].split()
        if p and p[0] == 'cama': F.append((float(p[1]), {k: float(v) for k, v in (q.split('=') for q in p[2].split(','))}, float(p[3]) if len(p) > 3 else alvo_cama))
        elif p: L.append((p[0], float(p[1]), np.array([float(p[2]), 0, .01]), float(p[3]), float(p[4]) if len(p) > 4 else None))
    if not F or F[0][0] > 0: F.insert(0, (0., dict(CAMA), alvo_cama))
    if A is not None:
        tq, sai = ([r for r in l if r[0] < dur - .03 and not any(u[0].startswith('assenta') and abs(u[1] - r[0]) < .15 and np.linalg.norm(u[2][:2] - r[2][:2]) < .035 for u in L)] for l in pousos(A)); vm = np.median([r[3] for r in tq]) if tq else 1
        rp = np.random.default_rng(semente + 1); u = np.argsort(np.argsort([r[3] for r in tq])) / max(1, len(tq)) * .7 + rp.random(len(tq)) * .3; tq = [r for r, c in zip(tq, u) if c >= PULA.get('toque', 0)]; sai = [r for r in sai if rp.random() >= PULA.get('solta', 0)]
        for t, i, P, v, peso, piso in tq: st, g = VOZ[PATAS[i][1]]; m.toca('patas', ('toque', 'toque_pedra', 'toque_molhado')[piso], t, P, float(np.clip((v / vm) ** .7, .4, 1.9)), semi=st, db_mais=GANHO_PATA + g + peso, quem=PATAS[i])
        for t, i, P in sai: m.toca('patas', 'solta', t, P, 1., semi=VOZ[PATAS[i][1]][0], db_mais=GANHO_PATA, quem=PATAS[i])
        for e, t, P, f in automaticos(A) if auto else ():
            if not (e == 'pinca_mexe' and any(abs(u[1] - t) < .4 and u[0][:4] in ('pinc', 'dedo', 'trou', 'puxa', 'alis') for u in L)) and not (e == 'alga_mexe' and any(u[0] == 'trouxa_encosta' and t > u[1] - .12 or u[0] == e and abs(u[1] - t) < .3 for u in L)) and rp.random() >= PULA.get('auto', 0): m.toca('eventos', e, t, P, f, quem='auto')
    L = [x for k, x in enumerate(L) if not any(x[0] == q and sum(y[0] == q for y in L[:k]) in w for q, w in PULA.get('gestos', {}).items())]
    for e, t, P, f, d in L: m.toca('eventos', e, t, P, f, dur=d, quem='gesto')
    m.b['cama'] = cama(bib, n, rng, F); fim = (T or {}).get('marcos', {}).get('chao_liso_e_bicho_parado')
    if fim: m.b['eventos'] *= np.clip(1 - (np.arange(n) / SR - fim[0] + .02) / .14, 0, 1)[:, None]      # dai em diante so vento e mar: nenhum grao escorre depois
    k = int(.03 * SR); r = np.ones(n); r[:k] = np.linspace(0, 1, k); r[-k:] = np.linspace(1, 0, k)
    for p in m.b: m.b[p] *= r[:, None]
    X = sum(m.b.values()); tp = pico_real(X); corte = min(0., TETO - .3 - tp)
    if corte < 0: X = X * lin(corte); m.b = {p: x * lin(corte) for p, x in m.b.items()}
    R = dict(duracao=dur, toques=len(tq), eventos=len({(f['evento'], f['t']) for f in m.feito if f['pista'] == 'eventos'}), volume=dict(total=round(lufs(X), 1), **{p: round(lufs(x), 1) for p, x in m.b.items()}), pico_real=round(pico_real(X), 2), ganho_de_seguranca=round(corte, 2), **audivel(m, tq))
    return X, m, R


def banda(x, a, b): X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < a) | (f > b)] = 0; return np.fft.irfft(X, len(x), axis=0)


def audivel(m, tq):
    "quanto cada toque sobe acima da cama, na faixa de 2 a 9 kHz em que ele mora (20 ms)"
    if not tq: return {}
    a, b = ((banda(m.b[p], 2000, 9000) ** 2).sum(1) for p in ('patas', 'cama')); ca, cb = (np.concatenate([[0], np.cumsum(v)]) for v in (a, b)); n = int(.02 * SR); D = []
    for t, *_ in tq: i = min(len(a) - n, int(t * SR)); j = max(0, i - int(.25 * SR)); D.append(10 * np.log10((ca[i + n] - ca[i]) / n / ((cb[i + n] - cb[j]) / (i + n - j)) + 1e-9))
    D = np.array(D); return dict(toque_acima_da_cama_db=dict(mediana=round(float(np.median(D)), 1), pior=round(float(D.min()), 1), parte_acima_de_6=round(float((D > 6).mean()), 2)))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); [p.add_argument('--' + k) for k in ('bib', 'anima', 'tempo', 'eventos', 'planos', 'sai', 'pistas')]; p.add_argument('--dur', type=float); p.add_argument('--semente', type=int, default=7); p.add_argument('--sem_auto', action='store_true'); p.add_argument('--troca', nargs='*', default=[]); p.add_argument('--ajuste', nargs='*', default=[]); a = p.parse_args()
    for q in a.ajuste: k, v = q.split('='); ev, _, fam = k.partition('.'); EVENTOS[ev] = [(f, g + float(v) * (fam in ('', f)), *r) for f, g, *r in EVENTOS[ev]]
    T, m, R = monta(a.bib, a.anima, a.eventos, a.planos, a.dur, a.semente, not a.sem_auto, troca=dict(t.split('=') for t in a.troca), tempo=a.tempo); grava(a.sai, T); print(json.dumps(R, ensure_ascii=False, indent=1))
    if a.pistas:
        os.makedirs(a.pistas, exist_ok=True); [grava(f'{a.pistas}/{k}.wav', x) for k, x in m.b.items()]; json.dump(R, open(f'{a.pistas}/relatorio.json', 'w'), ensure_ascii=False, indent=1); K = list(m.feito[0]) if m.feito else []
        open(f'{a.pistas}/toques.tsv', 'w').write('\t'.join(K) + '\n' + '\n'.join('\t'.join(str(f[k]) for k in K) for f in sorted(m.feito, key=lambda f: f['t'])) + '\n')
