"""Dado inventado para provar o ajuste: a caminhada do bloco ANDAR num bicho de pata comprida (mais parecido com o fantasma), filmada por uma
câmera de mão como a do vídeo, com erro de marcação, pata escondida de verdade (atrás do casco ou de outra pata) e ponto trocado.
    python3 inventa.py <caso> <pasta do andar> <saida sem extensão>   -> <saida>.json no formato do 2D e <saida>_verdade.npz
O ajuste não recebe nada da verdade: só o json."""
import json, sys
import numpy as np

caso, andar, saida = sys.argv[1:4]
REAL = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else None      # imita um trecho real: mesmos buracos, mesma confiança, mesmo apoio sabido e o erro de marcação medido
ERRO = sys.argv[4] if len(sys.argv) > 4 else '5'                 # erro da medida dos ossos dada ao ajuste, em %; 'sem' = nenhuma medida
sys.path.insert(0, andar)
import passos, mede
import bicho as B

FPS, TELA, L = 25., (1920, 1080), .08
# velocidade, câmera: elevação, lado (0 = de frente para o bicho), foco em pontos, largura do casco em pontos
CASOS = dict(
    anda=dict(seed=1, dur=3.2, andar=[dict(de=(.30, 0), ate=(-.26, .03), vel=.096, t=-1.2)], elev=36., az=14., foco=2600., px=420.),
    freia=dict(seed=2, dur=3.6, andar=[dict(de=(.16, .01), ate=(-.05, 0), vel=.105, t=-.3)], elev=44., az=-38., foco=3000., px=380.),
    vira=dict(seed=3, dur=3.2, andar=[dict(de=(.28, 0), ate=(-.24, -.05), vel=.090, t=-1.)], vira=[(.5, 2.0, 42.)], elev=52., az=150., foco=2300., px=400.),
    rapido=dict(seed=4, dur=2.4, andar=[dict(de=(.40, 0), ate=(-.34, 0), vel=.20, t=-.9)], elev=30., az=4., foco=2800., px=430.),
    lado1=dict(seed=11, dur=2.241, andar=[dict(de=(-.20, 0), ate=(.30, .0), vel=.110, t=-.7)], elev=38., az=2., foco=6000., px=450.),
    freada1=dict(seed=12, dur=2.001, andar=[dict(de=(.11, .0), ate=(-.05, .01), vel=.105, t=-.3)], gestos=[dict(o='pata', t=1.35, pata='E1', para=(.006, -.008)), dict(o='pata', t=1.62, pata='E2', para=(.008, .004))], elev=42., az=38., foco=5000., px=430.),
    ajeita=dict(seed=5, dur=3.2, andar=[], gestos=[dict(o='pata', t=.7, pata='D2', para=(-.010, .006)), dict(o='olha', t=1.3, vira=6., arfa=-4., rola=3., dur=.3), dict(o='pata', t=2.0, pata='E3', para=(.008, -.01))], elev=40., az=25., foco=2600., px=410.))
K = CASOS[caso]
rg = np.random.default_rng(K['seed'])

# ---- o bicho de mentira: patas mais compridas que as do Krávi, cada osso num fator
e = json.load(open(f'{andar}/esqueleto_prov.json'))
P = e['pecas']
ONDE = np.random.default_rng(91).normal(0, .05 * .08, (4, 3))      # a anca do bicho de mentira não fica no mesmo lugar que a do modelo
for i, p in enumerate(passos.PATAS):
    n = [f'pata_{p}_{q}' for q in passos.PARTES]
    a = [np.array(P[x]['pivo'], float) for x in n] + [np.array(P[n[-1]]['ponta'], float)]
    a = [x + ONDE[i % 4] * np.array([1. if p[0] == 'E' else -1., 1, 1]) for x in a]
    f, b = (1., 1.42, 1.34, 1.38, 1.30), [a[0]]
    for k in range(5):
        b.append(b[-1] + f[k] * (a[k + 1] - a[k]))
    for k, x in enumerate(n):
        P[x]['pivo'], P[x]['fim'] = b[k].tolist(), b[k + 1].tolist()
    P[n[-1]]['ponta'] = b[5].tolist()
esq = passos.Esqueleto(e)
plano = dict(nome=caso, chao='plano', dur=K['dur'], qps=240, semente=K['seed'], andar=K['andar'], gestos=K.get('gestos', []), vira=K.get('vira', []), abre=(1.24, 1.24), alto=.041)
mov = passos.anda(plano, esq, lambda x, y, t=0.: 0. * np.asarray(x, float), 0.)
M, nomes, t240 = mov['mundo'].astype(float), [str(x) for x in mov['pecas']], np.arange(len(mov['mundo'])) / 240.

# ---- os 59 pontos no mundo, em metros
CANTO = np.array([[.040, -.0265, .006], [-.040, -.0265, .006], [.0255, .0285, .006], [-.0255, .0285, .006], [0, -.0345, .002]])


def leva(n, p):
    W = M[:, nomes.index(n)]
    return W[:, :3, :3] @ (np.asarray(p, float) - np.asarray(P[n]['pivo'], float)) + W[:, :3, 3]


X = np.zeros((len(M), B.NP, 3))
for k in range(5):
    X[:, k] = leva('corpo', CANTO[k])
for c, l in enumerate('ED'):
    X[:, 5 + 2 * c], X[:, 6 + 2 * c] = leva(f'olho_{l}', P[f'olho_{l}']['pivo']), leva(f'olho_{l}', P[f'olho_{l}']['ponta'])
    d = P[f'pinca_{l}_dedo']
    for k, (n, p) in enumerate([(f'pinca_{l}_carpo', P[f'pinca_{l}_carpo']['pivo']), (f'pinca_{l}_palma', P[f'pinca_{l}_palma']['pivo']), (f'pinca_{l}_dedo', d['pivo']),
                                (f'pinca_{l}_palma', 2 * passos.pega(esq, l) - np.array(d['ponta'])), (f'pinca_{l}_dedo', d['ponta'])]):
        X[:, 49 + 5 * c + k] = leva(n, p)
for l, p in enumerate(passos.PATAS):
    for k, q in enumerate(('mero', 'carpo', 'propodo', 'dactilo')):
        X[:, 9 + 5 * l + k] = leva(f'pata_{p}_{q}', P[f'pata_{p}_{q}']['pivo'])
    X[:, 13 + 5 * l] = mov['ponta'][:, l]

# ---- câmera de mão: segue o bicho atrasada, treme e anda um pouco
ruido = lambda s, amp, n=1: amp * (lambda a: a / a.std(0))(passos.gauss(rg.normal(size=(len(M) + 480, n)), s)[240:-240])
d, el, az = K['foco'] * L / K['px'], np.radians(K['elev']), np.radians(K['az'])
alvo = passos.gauss(mov['corpo'][:, :2].astype(float), .28) + np.c_[ruido(.25, .004, 2)] + np.array([.008, .004])
olho = alvo[len(M) // 2] * .5 + alvo * .5
C = np.c_[olho + d * np.cos(el) * np.array([np.sin(az), -np.cos(az)]), np.full(len(M), d * np.sin(el))] + ruido(.30, .005, 3)
z = passos.unit(np.c_[alvo, np.full(len(M), .012)] - C + ruido(.05, .0012, 3))
x = passos.unit(np.cross(z, [0, 0, 1.]))
ro = np.radians(2. + ruido(.4, .8)[:, 0])[:, None]
y = np.cross(z, x)
x, y = np.cos(ro) * x - np.sin(ro) * y, np.sin(ro) * x + np.cos(ro) * y
R = np.stack([x, y, z], 1)
k = np.round(np.arange(int(K['dur'] * FPS)) * 240 / FPS).astype(int)
R, C, X, N = R[k], C[k], X[k], len(k)


def foto(X):
    Y = np.einsum('nij,npj->npi', R, X - C[:, None])
    return np.array(TELA) / 2 + K['foco'] * Y[..., :2] / Y[..., 2:]


uv = foto(X)
# ---- o que não se vê: atrás do casco ou de um osso de outra pata
O = mede.ossos(dict(mundo=mov['mundo'][k], pecas=mov['pecas']), esq)
Mc = M[k][:, nomes.index('corpo')]
ve = np.ones((N, B.NP), bool)
for j, nome in enumerate(B.NOMES):
    a, b = C, X[:, j] + .002 * passos.unit(C - X[:, j])
    if not nome.startswith('casco'):
        r = np.array([.039, .030, .016])
        la, lb = [np.einsum('nji,nj->ni', Mc[:, :3, :3], q - Mc[:, :3, 3]) / r for q in (a, b)]
        v = lb - la
        u = np.clip(-(la * v).sum(1) / (v * v).sum(1), 0, 1)[:, None]
        ve[:, j] &= np.linalg.norm(la + u * v, axis=1) > (.9 if 'anca' in nome else 1.)
    dono = '_'.join(nome.split('_')[:2])
    for n, (p0, p1, rr) in O.items():
        if not n.startswith(dono):
            ve[:, j] &= mede.seg_seg(a, b, p0, p1) > rr
dentro = (uv[..., 0] > 4) & (uv[..., 0] < TELA[0] - 4) & (uv[..., 1] > 4) & (uv[..., 1] < TELA[1] - 4)
ve &= dentro
for p in rg.choice(8, 3, replace=False):                       # mais três patas somem por um tempo, como no meio de folha ou borrão
    i = int(rg.integers(4, N - 16))
    ve[i:i + int(rg.integers(7, 14)), 10 + 5 * p:14 + 5 * p] = False

# ---- a marcação: 2 pontos de erro, ponto escondido que escorrega, um pouco de ponto trocado
vis, conf, med = ve.copy(), np.where(ve, rg.uniform(.75, 1, ve.shape), rg.uniform(.05, .3, ve.shape)), uv + rg.normal(0, 2., uv.shape)
med = med + np.where(ve, 0, 1)[..., None] * rg.normal(0, 22., uv.shape)
mente = ~ve & (rg.uniform(size=ve.shape) < .08)                 # escondido que o rastreio jura que viu
vis, conf = vis | mente, np.where(mente, .6, conf)
if REAL:
    c_ = np.array([[p[3] if p and p[0] is not None else 0. for p in REAL['pontos'][n]] for n in B.NOMES]).T[:N]
    assert len(c_) == N, (len(c_), N)
    vis, conf = c_ >= .08, c_
    meio = np.array([next((v for k_, v in dict(garra=4.7, ponta=5.1, joelho=8.6, tornozelo=11.).items() if n.endswith(k_)), 7.) for n in B.NOMES])
    z_ = rg.normal(size=(N, B.NP, 2))
    for i in range(1, N):                                       # o erro do rastreio anda junto de um quadro para o outro
        z_[i] = .7 * z_[i - 1] + .714 * z_[i]
    lar = rg.normal(size=(N // 6 + 2, B.NP))[np.arange(N) // 6] * .8      # e vem em ondas: a cauda fica 3 a 4 vezes o meio
    med = uv + z_ * (meio / 1.11 * np.exp(lar))[..., None]
    h_ = np.linalg.norm(med - uv, axis=-1)[vis]
    print('imita', REAL.get('trecho'), 'erro de marcação, pontos: meio %.1f, 90%% abaixo de %.1f' % (np.median(h_), np.percentile(h_, 90)))
troca = ve & (rg.uniform(size=ve.shape) < (0 if REAL else .01))
med = med + troca[..., None] * rg.normal(0, 45., uv.shape)

ap = mov['apoio'][k]
marca = ap.copy()
for l in range(8):                                              # a hora de encostar e de sair erra um quadro em um terço das vezes
    for i in np.flatnonzero(np.diff(ap[:, l].astype(int))):
        if rg.uniform() < .33:
            marca[i + int(rg.integers(0, 2)), l] = rg.uniform() < .5

# ---- pontos parados da areia
c0 = X[:, :4].mean(1)
Q = np.c_[c0[:, :2].mean(0) + rg.uniform(-.34, .34, (900, 2)), np.zeros(900)]
qv = foto(np.repeat(Q[None], N, 0))
bom = (qv[..., 0] > 20) & (qv[..., 0] < TELA[0] - 20) & (qv[..., 1] > 20) & (qv[..., 1] < TELA[1] - 20)
bom &= np.linalg.norm((qv - foto(c0[:, None])) / np.array([1.5, 1.]), axis=-1) > .95 * K['px']
fila = np.argsort(-bom.sum(0) + rg.uniform(0, 12, 900))[:42]
fundo = [[[round(float(a), 2), round(float(b), 2)] if s else None for (a, b), s in zip(qv[:, j] + rg.normal(0, 1., (N, 2)), bom[:, j])] for j in fila]

# a medida dos ossos e da forma do casco que o ajuste recebe, com erro sorteado. O sorteio é o mesmo em todos os casos: é o mesmo bicho medido uma vez só
verd = np.linalg.norm(np.diff(X[0, 9:49].reshape(8, 5, 3), axis=1), axis=-1) / L
medida = {}
if ERRO != 'sem':
    er, sorte = float(ERRO) / 100, np.random.default_rng(50)
    fo = np.array([.5 * (CANTO[2, 1] - CANTO[0, 1]), CANTO[2, 0], CANTO[4, 1] - .5 * (CANTO[2, 1] + CANTO[0, 1]), CANTO[4, 2] - CANTO[0, 2]]) / L
    medida = dict(ossos=(.5 * (verd[:4] + verd[4:]) * np.exp(sorte.normal(0, er, (4, 4)))).round(3).tolist(), folga_ossos=er, forma=(fo + sorte.normal(0, .24 * er, 4)).round(4).tolist(), folga_forma=.24 * er)
apoio = {f'pata_{p}': ''.join('#' if a else '.' for a in marca[:, l]) for l, p in enumerate(passos.PATAS)}
if REAL:
    apoio = {p: ''.join('?' if r == '?' else a for a, r in zip(s_, REAL['apoio'][p])) for p, s_ in apoio.items()}
    medida = dict(trecho=REAL['trecho'], versao='imitado', largura_casco_px=REAL['largura_casco_px'])
json.dump(dict(**medida, video='inventado (' + caso + ')', autor='prova', licenca='', t0=0., t1=N / FPS, fps=FPS, largura=TELA[0], altura=TELA[1],
               pontos={n: [[round(float(med[t, j, 0]), 2), round(float(med[t, j, 1]), 2), int(vis[t, j]), round(float(conf[t, j]), 3)] for t in range(N)] for j, n in enumerate(B.NOMES)},
               fundo=fundo, apoio=apoio), open(saida + '.json', 'w'))
np.savez_compressed(saida + '_verdade.npz', X=X, uv=uv, ve=ve, apoio=ap, R=R, C=C, foco=K['foco'], elev=K['elev'], fps=FPS, L=L)
pat = ve[:, 9:49].reshape(N, 8, 5)[:, :, 1:]
print(caso, N, 'quadros; juntas de pata à vista %.0f%%; patas: %s' % (100 * pat.mean(), {p: round(float(pat[:, l].mean()), 2) for l, p in enumerate(passos.PATAS)}), 'areia', np.round(bom[:, fila].sum(1)[[0, N // 2, -1]]))
