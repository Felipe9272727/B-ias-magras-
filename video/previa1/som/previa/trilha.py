# trilha.py <biblioteca> <pasta de trabalho> <saida>: trilha da previa (156,13 s), sem voz, a partir de previa/eventos.py e de previa/cortes.json (linha do tempo do MONTADOR)
# A voz entra so para duas coisas: abaixar a trilha debaixo da fala e conferir a mistura. Nunca vai para o arquivo entregue.
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import monta_som as M
from monta_som import SR, lin, lufs, tom, grava, pico_real, Biblioteca
from folha import le
import eventos as E
M.FORA.update(E.FORA)
bibp, W, sai = sys.argv[1:4]; C = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/cortes.json')); N = C['total_quadros'] * SR // C['fps']; rng = np.random.default_rng(E.SEMENTE); bib = Biblioteca(bibp, rng); t = np.arange(N) / SR; LOG = []
B = {k: np.zeros((N, 2)) for k in ('fundo', 'bichos', 'fixos', 'musica')}

def filtro(x, grave=None, agudo=None, ordem=2):
    f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones(len(f)); f = np.maximum(f, 1e-3)
    if grave: g /= np.sqrt(1 + (grave / f) ** (2 * ordem))
    if agudo: g /= np.sqrt(1 + (f / agudo) ** (2 * ordem))
    return np.fft.irfft(np.fft.rfft(x, axis=0) * (g if x.ndim == 1 else g[:, None]), len(x), axis=0)

def voz():
    "a fala no lugar certo, nivelada em -16 LUFS, e a curva 0..1 de onde ha fala"
    V = np.zeros(N); e = np.zeros(N // 480 + 1)
    for f in C['falas']:
        x = le(f'{W}/voz/{f["arq"]}', 1); i = int(f['ini'] * SR); x = x[:N - i]; V[i:i + len(x)] += x
    V *= lin(-16 - lufs(np.stack([V, V], 1))); r = np.array([np.sqrt((V[k * 480:k * 480 + 480] ** 2).mean()) if k * 480 < N else 0 for k in range(len(e))]); on = r > lin(-42); u = np.zeros(len(e)); k = 0
    for k in np.nonzero(on)[0]: u[max(0, k - 35):k + 45] = 1                       # comeca a baixar 0,8 s antes da fala, segura 0,45 s e volta devagar, em 1,2 s, para ninguem ouvir o fundo subir
    h = np.hanning(91); h /= h.sum(); 
    for k in range(1, len(u)): u[k] = max(u[k], u[k - 1] - 1 / 120)
    u = np.convolve(np.pad(u, 45, 'edge'), h, 'valid'); return V, np.interp(t, np.arange(len(e)) / 100, u), on

V, FALA, ON = voz()
def fundo(f, grave=None, agudo=None, arq=None, calma=0, cai=None):
    a = sorted([x for x in bib.fam[f] if not arq or arq in x]); par = {}
    for x in a: par.setdefault(x.rsplit('_', 1)[0] if x[:-4].endswith(('_E', '_D')) else x, []).append(x)
    L = sorted(par[sorted(par)[0]], reverse=True); Y = np.zeros((N, 2)); o = int(rng.integers(0, len(bib.abre(L[0]))))
    O = [o + (0 if len(L) > 1 else c * int(len(bib.abre(L[c % len(L)])) * .41)) for c in (0, 1)]
    if cai:                                                                        # procura na gravacao o lugar em que o vento cai sozinho, e poe essa queda no segundo 'cai' do filme
        for c in (0, 1):
            x = bib.abre(L[c % len(L)]); h = SR // 20; k = len(x) // h; e = 10 * np.log10((filtro(x, 150, 4000)[:k * h].reshape(-1, h) ** 2).mean(1) + 1e-12); m = lambda a, b: np.array([e[max(0, i + a):max(1, i + b)].mean() for i in range(k)]); q = m(-12, 1) - m(14, 30) + .5 * np.minimum(0, m(-12, 1) - np.median(e)); q[:20] = q[-40:] = -99; L2 = np.argsort(-q); i = int(L2[0]) if c == 0 or len(L) > 1 else int(next(z for z in L2 if abs(z - int(L2[0])) > 40)); O[c] = i * h - int(cai * SR); print(f'{f}: o vento cai {q[i]:.1f} dB sozinho no segundo {i / 20:.1f} da gravacao')
    for c in (0, 1): x = bib.abre(L[c % len(L)]); x = filtro(np.concatenate([x[-SR:], x, x[:SR]]), grave, agudo)[SR:-SR] if grave or agudo else x; Y[:, c] = x[(O[c] + np.arange(N)) % len(x)]
    if calma: P = Y.mean(1)[:N // 2400 * 2400].reshape(-1, 2400); q = np.sqrt((P ** 2).mean(1)) + 1e-7; q = np.maximum(q, np.median(q)); q = np.convolve(np.pad(np.log(q / np.median(q)), 2, 'edge'), np.ones(5) / 5, 'valid'); q = np.maximum(q, np.maximum(np.roll(q, 1), np.roll(q, -1))); Y *= np.exp(-calma * np.interp(np.arange(N) / 2400 - .5, np.arange(len(q)), q))[:, None]
    return Y * lin(-30 - lufs(Y[:60 * SR])), L

for d in E.FUNDOS:
    alvo = B['fundo'] if not d.get('sempre') else B.setdefault('ar', np.zeros((N, 2))); Y, L = fundo(d['f'], d.get('grave'), d.get('agudo'), d.get('arq'), d.get('calma', 0), d.get('cai')); p = np.array(d['pts'], float); g = np.interp(t, p[:, 0], p[:, 1]); q = p[p[:, 1] > -75]; alvo += Y * (lin(g + 30) * (g > -79) * lin(-d.get('abaixa', E.ABAIXA_FUNDO) * FALA))[:, None]
    lig = np.flatnonzero(np.diff(np.concatenate([[0], (g > -60).astype(int), [0]]))); [LOG.append(dict(ini=round(a / SR, 2), fim=round(b / SR, 2), pista='fundo', som=d['f'], arquivo=L[0], pico_lufs=round(float(g[a:b].max()), 1), nota=d.get('nota', ''))) for a, b in zip(lig[::2], lig[1::2])]

def poe(pista, x, T, pan=0., db=0., nome='', arq='', nota='', abre=True):
    i = int(round(T * SR)); x = x[:, None] * np.array([np.cos((pan * .55 + 1) * np.pi / 4), np.sin((pan * .55 + 1) * np.pi / 4)]) if x.ndim == 1 else x
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x))
    if j > i: B[pista][i:j] += x[:j - i] * lin(db); LOG.append(dict(ini=round(T, 3), fim=round(T + len(x) / SR, 3), pista=pista, som=nome, arquivo=arq, db=round(float(db), 1), pan=round(float(pan), 2), nota=nota))

def toca(ev, T, db=0., pan=0., longe=0., semi=0., pista='bichos', nota='', dur=None):
    "um evento de eventos.py ou de monta_som.EVENTOS; longe = 0 (colado) a 1 (fundo do quadro): perde agudo e volume"
    for f, gl, at, (a, b) in (E.RECEITAS.get(ev) or M.EVENTOS[ev]):
        arq, x = bib.pega(f); st = semi + float(rng.uniform(a, b)); x = tom(x, st) if abs(st) > .01 else x; x = M.estica(x, dur, rng) if dur else x; pk = bib.ficha[arq].get('pico_ms', 0) / 1000 if ev in ('onda', 'onda_fundo') else 0
        poe(pista, M.abafa(x, 20000 / (1 + 9 * longe)) if longe else x, T + at - pk, pan, gl + db - 13 * longe + float(rng.normal(0, .8)), ev, arq, nota)

for e in E.TOQUES: toca(**e)
# passos: a cadencia vem da caminhada gravada do Taru (os toques do .npz), nunca de um metronomo
A = np.load(f'{W}/{E.ANDAR_PRAIA}', allow_pickle=False); R, _ = M.pousos({k: A[k] for k in A.files}); CAD = np.array([(r[0], r[1]) for r in R if 2.9 < r[0] < 9.9]); CAD[:, 0] -= CAD[0, 0]; TC = CAD[-1, 0] + .09
for p in E.PASSOS:
    a, b = p['de'], p['ate']; f0 = float(rng.uniform(0, TC)); k = 0
    for volta in range(-1, int((b - a) * p.get('ritmo', 1) / TC) + 2):
        for h, pata in CAD:
            T = a + (volta * TC + h - f0 % TC) / p.get('ritmo', 1)
            if a <= T < b: u = (T - a) / (b - a); ip = lambda q: float(np.interp(u, np.linspace(0, 1, len(q)), q)); toca(p.get('ev', 'passo'), T + float(rng.normal(0, .006)), ip(p['db']) + float(rng.normal(-1, 2.5)), ip(p['pan']) + .06 * (pata - 3.5) / 3.5, ip(p['longe']), M.VOZ[M.PATAS[int(pata)][1]][0] + p.get('semi', 0), nota=p['nota'])

# planos com movimento gravado: praia (a, b) e Cena A. O mesmo programa da Etapa 1, sem fundo
def movimento(npz, planos, tempo, dur, ajuste, recorte, ganho, receitas={}, pula={}):
    G = {k: list(v) for k, v in M.EVENTOS.items()}
    M.EVENTOS.update(E.RECEITAS_PATA); M.EVENTOS.update(receitas); M.PULA.clear(); M.PULA.update(pula)
    open(f'{W}/sem_cama.txt', 'w').write('cama 0 nada=0 -90\n'); X, m, rel = M.monta(bibp, npz, f'{W}/sem_cama.txt', planos, dur, E.SEMENTE, True, tempo=tempo); M.EVENTOS.update(G); print(npz, {k: rel[k] for k in ('toques', 'eventos', 'volume', 'pico_real')}, flush=True)
    for de, ate, film in recorte:
        i, n = int(de * SR), int((ate - de) * SR); fila = int(.12 * SR); y = np.zeros((n + fila, 2)); z = (filtro(m.b['patas'], None, 3800, 1) * lin(ganho[0]) + filtro(m.b['eventos'], None, 5500, 1) * lin(ganho[1]))[i:i + n + fila]; y[:len(z)] = z; y[n:] *= np.cos(np.linspace(0, np.pi / 2, fila))[:, None] ** 2; y[:240] *= np.linspace(0, 1, 240)[:, None]
        a = int(round(film * SR)); b = min(N, a + len(y)); B['bichos'][a:b] += y[:b - a]
        for f in m.feito:
            if de <= f['t'] < ate: LOG.append(dict(ini=round(f['t'] - de + film, 3), fim='', pista='bichos', som=f['evento'], arquivo=f['arquivo'], db=round(f['db'] + ganho[f['pista'] == 'eventos'], 1), pan=f['pan'], nota=f['quem']))

if os.path.exists(f'{W}/{E.ANDAR_PRAIA}'): A = dict(A); P = A['ponta'][..., 0]; A['piso'] = np.where(P < .30, 2, 0); np.savez(f'{W}/praia_piso.npz', **A); movimento(f'{W}/praia_piso.npz', E.planos_praia(W), None, None, None, E.RECORTE_PRAIA, E.GANHO_PRAIA, {}, E.PULA_PRAIA)
movimento(f'{W}/{E.ANDAR_CENA}', f'{W}/luz/cameras_a.py', f'{W}/cena_a/tempo.json', 19.0, None, [(0, 19.0, 129.9)], E.GANHO_CENA, E.RECEITAS_CENA, E.PULA_CENA)

for d in E.MUSICA:
    x = le(f'{W}/musica/{d["arq"]}', 2); x = x * lin(-20 - lufs(x)); i, a, b = int(d['de'] * SR), int(d['ini'] * SR), int(d['fim'] * SR); x = x[i:i + b - a]; p = np.array(d['pts'], float); tt = a / SR + np.arange(len(x)) / SR; g = np.interp(tt, p[:, 0], p[:, 1]); x = x * lin(g + 20)[:, None] * (g > -69)[:, None]
    u = np.interp(tt, t, FALA); ab = np.interp(tt, *np.array(d.get('abaixa', [(0, E.ABAIXA_MUSICA)]), float).T); x = x - .38 * u[:, None] * filtro(x, 900, 3500, 1); B['musica'][a:a + len(x)] += x * lin(-ab * u)[:, None]; LOG.append(dict(ini=d['ini'], fim=d['fim'], pista='musica', som=d['titulo'], arquivo=d['arq'], nota=f"do segundo {d['de']} da faixa"))

porta = np.ones(N)
for a, b in E.SILENCIO:                                                            # vento que cessa: o agudo some antes do corpo, e o nivel cai devagar no comeco
    i, j = int((a - .5) * SR), int((b + .5) * SR); w = np.clip((t[i:j] - a) / (E.PARA * .6), 0, 1)[:, None] * (t[i:j] < b)[:, None]; z = B['fundo'][i:j]; B['fundo'][i:j] = z * (1 - w) + filtro(z, None, 420, 1) * w
    u = np.clip(np.minimum((t - a) / E.PARA, (b - t) / .01), 0, 1); porta *= np.where(u >= 1, 0, lin(-26 * u ** 1.5) * np.cos(u * np.pi / 2) ** .7)
for k in B:
    if k != 'ar': B[k] *= porta[:, None]
B['fundo'] += B.pop('ar')
nr = int(.38 * SR); tr = np.arange(nr) / SR; IR = np.random.default_rng(3).normal(size=(nr, 2)) * (np.exp(-tr / .055) * np.clip((tr - .006) / .004, 0, 1))[:, None]; IR = filtro(IR, 250, 2600, 1); IR /= np.sqrt((IR ** 2).sum(0)); nf = 2 ** int(np.ceil(np.log2(N + nr)))      # resposta curta de lugar aberto: 0,2 s de volta difusa, escura
mono = B['bichos'].mean(1); B['bichos'] = B['bichos'] * .88 + E.AR * np.fft.irfft(np.fft.rfft(mono, nf)[:, None] * np.fft.rfft(IR, nf, axis=0), nf, axis=0)[:N]
for k in ('bichos',): B[k] *= porta[:, None]
B['bichos'] *= lin(-E.ABAIXA_BICHOS * FALA)[:, None]; B['fixos'] *= lin(-E.ABAIXA_BICHOS * FALA)[:, None]
n = int(E.FIM_ESCURO * SR); r = np.cos(np.linspace(0, np.pi / 2, n)) ** 1.2; X = sum(B.values()); X[-n:] *= r[:, None]; pk = pico_real(X); X *= lin(min(0, -3 - pk)); assert len(X) == N
grava(f'{sai}/trilha_som.wav', X); [grava(f'{W}/pista_{k}.wav', v) for k, v in B.items()]; grava(f'{W}/mistura.wav', X + V[:, None]); np.savez(f'{W}/fala.npz', fala=FALA[::480], on=ON); grava(f'{W}/voz.wav', V)
LOG.sort(key=lambda d: d['ini']); json.dump(dict(total_s=N / SR, quadros=C['total_quadros'], qps=C['fps'], amostras=N, silencio=E.SILENCIO, eventos=LOG), open(f'{sai}/trilha_eventos.json', 'w'), ensure_ascii=False, indent=0)
print('TRILHA', N, 'amostras', len(LOG), 'eventos; pico antes do teto %.1f dBTP' % pk, '; trilha %.1f LUFS; com voz %.1f LUFS' % (lufs(X), lufs(X + V[:, None])), {k: round(lufs(v), 1) for k, v in B.items()})
