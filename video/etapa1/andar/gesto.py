"""O movimento das pinças e da trouxa no relógio 3 (cena_a/tempo.json, versão 3). Mesmas respostas de chao/puxa.py, para o CHÃO adotar: gesto(), puxadas(), provisao().
Diferenças: três puxadas desiguais (a 2 para no meio, a 3 é curta), alisar curto e deitado, a mesma mão liga um gesto no outro sem voltar para casa, e a trouxa tomba em volta
da ponta que encostou, com o dedo abrindo durante o tombo. A forma da pá, a trouxa e o relevo continuam os do CHÃO. Metros e segundos."""
import numpy as np
import chao, puxa, trouxa

MARCOS, _d = chao.relogio()['marcos'], chao.relogio()['dentro_de_cada_puxada']
VAI, ARRASTA = _d['vai_por_cima_ate_a_areia'], _d['entra_e_arrasta_com_peso']
# A trouxa fica deitada de x = -13 a +17 mm. A 1 (D) cobre a metade do lado D; a 2 (E) cobre o lado E pelo fundo da cova e deixa de fora a ponta da frente; a 3 (E) busca a borda da frente, só nessa ponta
PUXA = [dict(de=(-.0780, .0110), ate=(-.0100, .0070), z=-.0034, curva=.05, tipo='longa'), dict(de=(.0670, -.0020), ate=(.0100, .0030), z=-.0038, curva=.07, tipo='para'),
        dict(de=(.0480, -.0230), ate=(.0135, -.0080), z=-.0028, curva=.06, tipo='curta')]
# pinça deitada, 3 a 4 cm, sem levantar o braço
ALISA = [dict(de=(-.0440, .0010), ate=(-.0080, .0030), z=-.0014, curva=.06, tipo='alisa'), dict(de=(-.0390, -.0170), ate=(-.0070, -.0130), z=-.0012, curva=-.05, tipo='alisa'),
         dict(de=(.0400, -.0070), ate=(.0060, -.0060), z=-.0012, curva=.06, tipo='alisa')]
_mole = lambda u: (lambda u: u * u * (3 - 2 * u))(np.clip(u, 0, 1))


def _curso(tipo):
    """quanto do caminho já foi, pela fração do tempo de arrasto: entra com velocidade, a areia junta na frente e segura, solta leve. Na 'para', um instante sem sair do lugar"""
    u = np.linspace(0, 1, 401)
    v = (.45 + .55 * _mole(u / .12)) * (1 - .42 * _mole((u - .15) / .7)) * (1 - .55 * _mole((u - .9) / .1))
    if tipo == 'para':
        v = v * (1 - .97 * _mole((u - .36) / .09) * (1 - _mole((u - .58) / .10)))
    s = np.concatenate([[0], np.cumsum(.5 * (v[1:] + v[:-1]))])
    return u, s / s[-1]


CURSO = {k: _curso(k) for k in ('longa', 'para', 'curta', 'alisa')}
curso = lambda tipo, u: np.interp(u, *CURSO[tipo])


def puxadas():
    """[(quem, começo, fim, caminho, modo)] na ordem do relógio"""
    return [(q, a, b, c, 'puxa') for (q, a, b), c in zip(MARCOS['puxadas'], PUXA)] + [(q, a, b, c, 'alisa') for (q, a, b), c in zip(MARCOS['alisa'], ALISA)]


def _lugar(c, u):
    a, b = np.array(c['de']), np.array(c['ate']); lado = np.array([a[1] - b[1], b[0] - a[0]]) * c['curva']
    d = (b - a) + lado * 4 * (1 - 2 * u)
    return a + (b - a) * u + lado * 4 * u * (1 - u), d / np.linalg.norm(d)


def _um(c, modo, f):
    """um gesto na fração f do tempo dele: (ponta, rumo, inclina, fase)"""
    chega = float(chao.altura(*c['de'], 0., parada=True)) + .0006
    corta = lambda s: (chega - .0006) * (1 - s) - .0006 * s + c['z'] + (.0026 * _mole((s - .70) / .30) if modo == 'puxa' else .0006 * _mole((s - .6) / .4))
    i0, i1 = (48., 18.) if modo == 'puxa' else (54., 44.)
    sobe, atras = (.018, .014) if modo == 'puxa' else (.011, .008)
    if f < VAI:
        u = f / VAI; w = .45 * _mole(u) + .55 * u ** 1.5; p, d = _lugar(c, 0.)                         # chega com velocidade: crava, não pousa
        return np.array([*(p - d * atras * (1 - w)), chega + sobe * (1 - w) ** 1.3]), d, i0, 'vai'
    if f < VAI + ARRASTA:
        u = (f - VAI) / ARRASTA; s = float(curso(c['tipo'], u)); p, d = _lugar(c, s)
        return np.array([*p, chega + (corta(s) - chega) * _mole(u / .16)]), d, i0 + (i1 - i0) * _mole(s / .35), 'arrasta'
    u = (f - VAI - ARRASTA) / (1 - VAI - ARRASTA); p, d = _lugar(c, 1.)
    return np.array([*(p + d * (.0030 * _mole(u / .35) - atras * _mole((u - .30) / .70))), corta(1.) + .0035 * _mole(u / .35) + .85 * sobe * _mole((u - .25) / .75)]), d, i1 + (i0 + 2 - i1) * _mole(u / .6), 'solta'


def gesto(quem, t):
    L = [g for g in puxadas() if g[0] == quem]
    for n, (q, t0, t1, c, modo) in enumerate(L):
        antes = L[n - 1] if n and t0 - L[n - 1][2] < .25 else None                                  # mesma mão em seguida: sai de onde a outra parou
        ini = antes[2] if antes else t0
        if not ini <= t <= t1: continue
        m0 = t0 + VAI * (t1 - t0)
        p, d, inc, fase = _um(c, modo, (t - t0) / (t1 - t0) if t >= t0 else 0.)
        if antes and t < m0:
            p0, d0, i0, _ = _um(antes[3], antes[4], 1.); p1, d1, i1, _ = _um(c, modo, VAI - 1e-9); u = (t - ini) / (m0 - ini); w = .6 * _mole(u) + .4 * u ** 1.5
            p = p0 + (p1 - p0) * w; alto = .005 if modo == 'puxa' else .003
            p[2] = p0[2] + (p1[2] - p0[2]) * u ** 1.6 + alto * 4 * w * (1 - w); d = d0 + (d1 - d0) * _mole(u); d = d / np.linalg.norm(d); inc = i0 + (i1 - i0) * u; fase = 'vai'
        return dict(ponta=p, rumo=d, inclina=float(inc), fase=fase, modo=modo)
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
