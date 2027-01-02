"""O movimento das pinças e da trouxa na cena A. O percurso das pinças é o do CHÃO (chao/puxa.py: gesto, puxadas), lido na hora, sem copiar coordenada.
Aqui só se acrescenta: a mão chega com velocidade (crava, não pousa); dois gestos seguidos da mesma mão são um caminho só; e a trouxa tomba em volta da ponta que
encostou, com o dedo abrindo durante o tombo. Metros e segundos."""
import os
import numpy as np
import chao, puxa, trouxa


class _Guarda:
    """o mesmo chao.py, lembrando a altura dos poucos pontos fixos que puxa.gesto pergunta a cada instante (são sempre os mesmos doze)"""
    def __init__(s): s.v = {}
    def __getattr__(s, n): return getattr(chao, n)

    def _um(s, n, x, y, *r, **k):
        if np.ndim(x): return getattr(chao, n)(x, y, *r, **k)
        c = (n, float(x), float(y), r, tuple(k.items()))
        if c not in s.v: s.v[c] = getattr(chao, n)(x, y, *r, **k)
        return s.v[c]
    def altura(s, *a, **k): return s._um('altura', *a, **k)
    def sem_cova(s, *a): return s._um('sem_cova', *a)


puxa.chao = _Guarda()
for _p in os.environ.get('PASSADAS', '').split(';'):                                                 # só nas provas: 'n x0 y0 x1 y1 curva' em mm põe outro caminho no gesto n (1 a 3 puxadas, 4 a 6 alisadas)
    if _p.strip():
        _n, *_v = map(float, _p.split()); (puxa.PUXA + puxa.ALISA)[int(_n) - 1].update(de=(_v[0] / 1000, _v[1] / 1000), ate=(_v[2] / 1000, _v[3] / 1000), curva=_v[4])
MARCOS, VAI, ARRASTA, puxadas = puxa.MARCOS, puxa.VAI, puxa.ARRASTA, puxa.puxadas
CRAVOU = .22                                                                                            # fração do caminho em que a mão já tem de estar no fundo
SAIU = .30                                                                                              # fração da soltura em que a mão que vai repetir deixa de recuar e parte para o próximo
_mole = lambda u: (lambda u: u * u * (3 - 2 * u))(np.clip(u, 0, 1))
_u = np.linspace(0, 1, 401)


def _curso(n):
    """quanto do caminho do gesto n já foi, pela fração do tempo de arrasto"""
    q, a, b, _, _ = puxadas()[n]
    P = np.array([puxa.gesto(q, a + (b - a) * (VAI + ARRASTA * min(u, .9999)))['ponta'][:2] for u in _u])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return s / s[-1]


_C_ = {}


def curso(n, u):
    if n not in _C_: _C_[n] = _curso(n)
    return np.interp(u, _u, _C_[n])


def comprido(n):
    c = puxadas()[n][3]; return float(np.hypot(*(np.array(c['ate']) - c['de'])))


def avanco(n, t):
    _, a, b, _, _ = puxadas()[n]; return float(curso(n, ((t - a) / (b - a) - VAI) / ARRASTA))


def quer(modo, s):
    """mm abaixo do nível da areia em que o ponto mais baixo da mão deve correr: crava, aprofunda no meio, sai raso"""
    return float(np.interp(s, [CRAVOU, .5, .75, 1.], [2.5, 3.3, 3.1, 2.4])) if modo == 'puxa' else .5


# Como a mão se apresenta em cada gesto, pela distância do alvo ao meio do casco para o lado da mão (mm): aponta = graus para dentro a partir da frente; deita = graus que o
# alto da mão cai para trás do rumo (- = cai para a frente). Achado por busca nas juntas do braço: com os 48 graus que o CHÃO pede na entrada, o braço esticado só conseguia
# pôr a mão em pé e espetar. Assim ela entra deitada, só com os dedos uns 20 graus mais baixos, e empurra com a face
CAI = 12.5                                                                                              # graus que os dedos descem: a beira de baixo da mão não é reta, e só entre 10 e 15 ela toca pelo meio (menos = calcanhar, mais = ponta)
MEIO = .003
JEITO = [((0, 11, 28, 38, 48, 59, 70), (87, 81, 68, 60, 52, 41, 30), (-5, -5, -3, 0, 6, 10, 12)),              # os rumos saem do mapa de conforto (conforto.py): em cada lugar o braço só vira a mão uns 10 graus
         ((-5, 15, 30, 45, 67, 82, 95), (86, 72, 57, 42, 27, 14, 0), (-3, 0, 8, 12, 10, 0, -6)),
         ((0, 11, 17, 25, 33, 41, 52, 62, 73), (76, 69, 62, 53, 44, 37, 29, 21, 12), (0, 0, 0, 0, 0, -2, -6, -14, -36)),
         ((-2, 3, 13, 23, 33, 41), (108, 101, 86, 70, 58, 50), (-20, -20, -22, -24, -24, -20)),
         ((-5, 3, 10, 16, 23, 39), (104, 98, 84, 72, 60, 46), (-20, -20, -20, -20, -20, -28)),
         ((-6, -1, 9, 17, 25, 35), (104, 99, 84, 70, 55, 45), (-10, -10, -8, -5, -2, 0))]


_MAIS = [float(x) for x in os.environ.get('JEITO_MAIS', '0 0 0').split()]                                  # só nas provas: soma graus em aponta, inclina e rola


def _jeito(n, g):
    sg = 1. if g['quem'][-1] == 'E' else -1.; x = 1000 * sg * (g['ponta'][0] - MEIO); f, a, i = JEITO[n]
    return dict(g, aponta=float(np.interp(x, f, a)) + _MAIS[0], inclina=float(np.interp(x, f, i)) + _MAIS[1], rola=CAI + _MAIS[2])


def _um(q, a, b, t):
    """o gesto do CHÃO, com a chegada acelerada: w = o quanto da aproximação já foi"""
    f = (t - a) / (b - a)
    if f < VAI:
        u = f / VAI; w = .45 * _mole(u) + .55 * u ** 1.5
        f = VAI * float(np.interp(w, _mole(_u), _u)) * .99999
    n = next(i for i, g in enumerate(puxadas()) if g[0] == q and g[1] == a)
    g = dict(puxa.gesto(q, a + f * (b - a)), quem=q)
    if g['modo'] == 'alisa' and g['fase'] != 'arrasta':                                                 # alisando a mão passa baixa: alta, ela bate na cara e a palma desce na areia
        z0 = puxa.gesto(q, a + (VAI if f < VAI else VAI + ARRASTA) * (b - a) * 1.00001)['ponta'][2]
        g['ponta'] = g['ponta'] * [1, 1, 0] + [0, 0, z0 + .45 * (g['ponta'][2] - z0)]
    return _jeito(n, g)


def gesto(quem, t):
    L = [g for g in puxadas() if g[0] == quem]
    for n, (q, t0, t1, c, modo) in enumerate(L):
        antes = L[n - 1] if n and t0 - L[n - 1][2] < .25 else None                                      # mesma mão em seguida: sai de onde a outra largou
        depois = L[n + 1] if n + 1 < len(L) and L[n + 1][1] - t1 < .25 else None
        sai = lambda g: g[1] + (VAI + ARRASTA + SAIU * (1 - VAI - ARRASTA)) * (g[2] - g[1])
        ini, fim, m0 = sai(antes) if antes else t0, sai(depois and (q, t0, t1)) if depois else t1, t0 + VAI * (t1 - t0)
        if not ini <= t <= fim: continue
        if not (antes and t < m0): return _um(q, t0, t1, t)
        g0, g1 = _um(*antes[:3], ini), _um(q, t0, t1, m0); u = (t - ini) / (m0 - ini); w = .6 * _mole(u) + .4 * u ** 1.5
        p = g0['ponta'] + (g1['ponta'] - g0['ponta']) * w
        p[2] = g0['ponta'][2] + (g1['ponta'][2] - g0['ponta'][2]) * u ** 1.6 + (.013 if modo == 'puxa' else .007) * 4 * w * (1 - w)
        d = g0['rumo'] + (g1['rumo'] - g0['rumo']) * _mole(u)
        return dict(ponta=p, rumo=d / np.linalg.norm(d), quem=q, aponta=g0['aponta'] + (g1['aponta'] - g0['aponta']) * _mole(u), inclina=g0['inclina'] + (g1['inclina'] - g0['inclina']) * _mole(u), rola=g0['rola'] + (g1['rola'] - g0['rola']) * _mole(u), fase='vai', modo=modo)
    return None


def ponta(quem, t):
    g = gesto(quem, t)
    return None if g is None else (g['ponta'], g['rumo'])


# ---------------------------------------------------------------- a trouxa
LARGA = MARCOS['dedo_abre'][0] + .05                                                                  # a partir daqui ela cai sozinha
_C, _raio = trouxa.bolas()
_A, _D = puxa._tomba(0.), puxa._tomba(1.)
_pe = int(np.argmin((_C @ _A[:3, :3].T)[:, 2]))                                                         # a ponta que encosta primeiro: é em volta dela que o maço tomba
_xy0, _xy1 = ((M[:3, :3] @ _C[_pe] + M[:3, 3])[:2] for M in (_A, _D))


def _tomba(w):
    """w = 0 em pé, encostada pela ponta de baixo; w = 1 deitada. A ponta de baixo fica onde encostou (corre só os 3 mm que separam os dois apoios)"""
    M = puxa._tomba(w); R = M[:3, :3]; q = _C @ R.T; xy = _xy0 + (_xy1 - _xy0) * _mole(w) - q[_pe, :2]
    X = q[:, :2] + xy; z = float(np.max(chao.altura(X[:, 0], X[:, 1], 0., parada=True) - q[:, 2] + _raio)) - .0006 - .0016 * _mole(w)
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = [*xy, z]; return M


def _quanto(t):
    """ângulo do tombo de 0 a 1: a mão começa a deitar o maço assim que ele encosta; o dedo abre no meio; o resto é queda, um repique pequeno e fim"""
    enc, fim = MARCOS['trouxa_encosta'], MARCOS['trouxa_se_acomoda_sozinha'][1]
    guia, cai = LARGA - enc, .27
    if t < LARGA: return .15 * max(0., (t - enc) / guia) ** 1.8
    u = (t - LARGA) / cai; v0 = .15 * 1.8 / guia * cai / .85
    if u < 1: return .15 + .85 * (v0 * u + (1 - v0) * u ** 2.3)
    v = np.clip((t - LARGA - cai) / (fim - LARGA - cai), 0, 1); return 1 - .05 * np.sin(np.pi * np.clip(v / .6, 0, 1)) * (1 - v)


def provisao(t):
    enc = MARCOS['trouxa_encosta']; M = _tomba(float(_quanto(t)))
    if t < enc: M[2, 3] += .030 * (1 - _mole((t - enc + .45) / .45)) ** 1.2 + (1. if t < enc - 1.2 else 0.)
    return M
