"""Porta do movimento filmado: um trecho no formato de CAPTURA_FORMATO.md vira uma janela do andar.
No plano: andar=[dict(capt='arquivo_krav.npz', de=1.2, ate=5.0, t=-.4, lugar=(x, y), rumo=(-1, 0)), ...] e fator=1.3 (um só para a cena inteira).
  de, ate = pedaço do trecho, em segundos do vídeo; t = hora em que entra na cena; lugar = onde o casco TERMINA (None = onde a próxima janela começa).
Do vídeo vêm: quem apoia e quando, onde pisa, o caminho da ponta no ar, joelho e tornozelo, subida, inclinação e giro do casco.
Da cena vêm: o chão (altura e afundamento), a trouxa, as pinças. Nunca repete trecho: pedir um pedaço já usado é erro.
    python3 captura.py faz <npz do motor> <esqueleto.json> <saida>     um trecho de mentira, tirado do próprio motor, para provar a porta"""
import json
import numpy as np
import passos
from passos import DT, PATAS, suave

TROCA = [4, 5, 6, 7, 0, 1, 2, 3]                                          # E <-> D


class Trecho:
    def __init__(s, arq, frente='D'):
        z = np.load(arq, allow_pickle=False)
        s.info, s.qps = json.loads(str(z['info'])), float(z['qps'])
        s.corpo, s.ponta, s.apoio, s.juntas = [z[k].astype(float) for k in ('corpo', 'ponta', 'apoio', 'juntas')]
        s.apoio = s.apoio > .5
        s.conf = z['conf'].astype(float) if 'conf' in z.files else np.ones((len(s.corpo), 13))
        if s.info.get('frente', frente) != frente:                         # o bicho filmado foi para o outro lado
            s.corpo = s.corpo * [-1, 1, 1, -1, 1, -1]
            s.ponta, s.juntas = s.ponta[:, TROCA] * [-1, 1, 1], s.juntas[:, TROCA] * [-1, 1, 1]
            s.apoio, s.conf = s.apoio[:, TROCA], s.conf[:, TROCA + [9, 8, 11, 10, 12]]
        s.t = np.arange(len(s.corpo)) / s.qps
        s.usado = []

    def em(s, X, t):
        q = np.clip(t * s.qps, 0, len(X) - 1)
        i = np.minimum(q.astype(int), len(X) - 2)
        f = (q - i).reshape(-1, *[1] * (X.ndim - 1))
        return X[i] * (1 - f) + X[i + 1] * f

    def apoios(s, p):
        """[(encosta, levanta)] em segundos do vídeo"""
        b = np.flatnonzero(np.diff(np.r_[0, s.apoio[:, p].astype(int), 0]))
        return [(a / s.qps, (c - 1) / s.qps) for a, c in zip(b[::2], b[1::2])]


_lidos = {}


def janela(tr, fator, depois):
    """janela do motor a partir do pedido do plano; depois = onde a próxima começa"""
    T = _lidos.setdefault(tr['capt'], Trecho(tr['capt']))
    de, ate = float(tr.get('de', 0.)), float(tr.get('ate', T.t[-1]))
    for a, b in T.usado:
        if min(b, ate) - max(a, de) > .05:
            raise ValueError(f"pedaco {de}-{ate} de {tr['capt']} ja foi usado: nada se repete")
    T.usado.append((de, ate))
    k = (T.t >= de) & (T.t <= ate)
    v = T.corpo[k][-1, :2] - T.corpo[k][0, :2]
    d = passos.unit(np.array(tr.get('rumo', (-1., 0.)), float))
    R = np.array([[v @ d, d[0] * v[1] - d[1] * v[0]], [d[1] * v[0] - d[0] * v[1], v @ d]]) / max(np.hypot(*v), 1e-9) if np.hypot(*v) > .02 else np.eye(2)
    fim = np.array(tr['lugar'] if tr.get('lugar') is not None else depois, float)
    L = lambda X: (X - T.corpo[k][-1, :2]) @ R.T + fim                    # do chão do vídeo para o chão da cena
    gir = float(np.degrees(np.arctan2(R[1, 0], R[0, 0])))
    t1 = tr['t'] + (ate - de) * fator
    D = float(np.hypot(*v))
    return dict(t0=float(tr['t']), t1=t1, V=D / max(t1 - tr['t'], .1), nos=None, ta=.1, tb=.1, de=L(T.corpo[k][:1, :2])[0], ate=fim, d=d, D=D, passo=1., pulso=0., ar=1., varia=0.,
                capt=T, c0=de, fator=fator, leva=L, gir=gir, solta=float(tr.get('solta', .5)))


def quando(j, t):
    """hora da cena -> hora do vídeo"""
    return j['c0'] + (t - j['t0']) / j['fator']


def trajeto(s, j):
    T, t = j['capt'], s.t
    u = quando(j, np.clip(t, j['t0'], j['t1']))
    c = T.em(T.corpo, u)
    j['xy'], j['att'] = j['leva'](c[:, :2]), np.c_[c[:, 2] - passos.ALTO, c[:, 3], c[:, 4], c[:, 5] + j['gir']]
    j['v'] = np.linalg.norm(np.gradient(j['xy'], axis=0), axis=1) / DT
    j['s'] = np.cumsum(j['v']) * DT
    j['fase'] = j['s'] / (.65 * s.L)
    j['w'] = (suave((t - j['t0'] + 1e-6) / .2) if j['t0'] > s.t[0] + .05 else np.ones(len(t)) * (t >= j['t0'])) * (1 - suave((t - j['t1']) / j['solta']))
    m = t >= j['t0']
    s.base[m], s.dir[m] = j['xy'][m], j['d']


def encaixa(s, j):
    """na emenda: adianta o trecho até 0,5 s para achar o instante em que as mesmas patas estão no chão, em lugares parecidos"""
    T, k0 = j['capt'], s.i(j['t0'])
    antes = [next((l for l in s.ap[p] if l[0] <= j['t0'] < l[1] and l[2] is not None), None) for p in PATAS]
    melhor = None
    for u in np.arange(0, .5, 1 / T.qps):
        q = j['c0'] + u
        ap, P = T.em(T.apoio.astype(float), np.array([q]))[0] > .5, T.em(T.ponta, np.array([q]))[0]
        xy = j['leva'](P[:, :2]) - j['leva'](T.em(T.corpo, np.array([q]))[0][None, :2])
        dif = [np.linalg.norm(a[2] - s.base[k0] - xy[i]) for i, a in enumerate(antes) if a and ap[i]]
        custo = 3. * sum(bool(a) != bool(b) for a, b in zip(antes, ap)) + sum((x / .012) ** 2 for x in dif) + .4 * u
        if melhor is None or custo < melhor[0]:
            melhor = (custo, u, max(dif + [0.]))
    return melhor


def passadas(s, j):
    """troca a marcha calculada pelos apoios filmados"""
    T, primeiro = j['capt'], j['t0'] <= s.t[0] + .05
    hora = lambda u: j['t0'] + (u - j['c0']) * j['fator']
    fim = quando(j, j['t1'])
    j.update(lam=.65 * s.L, E=.3 * s.L, f=1.5, no_ar=.3, ar_s=.2, frente='D')
    if not primeiro:
        j['emenda'] = encaixa(s, j)
    for i, p in enumerate(PATAS):
        ap = s.ap[p]
        ap[-1][1] = 1e3
        for a, b in T.apoios(i):
            if b < j['c0'] - 1e-6 or a > fim:
                continue
            m = (T.t >= a) & (T.t <= b)
            F = j['leva'](np.median(T.ponta[m, i, :2], 0)[None])[0]
            F = s.firme(F, [], max(hora(a), 0.)) if a > j['c0'] + 1e-6 else F
            ta, tb = hora(a), hora(b) if b < min(fim, T.t[-1]) - 1e-6 else 1e3
            if ta <= j['t0'] + 1e-6:                                       # já estava no chão quando o trecho entra
                if primeiro:
                    ap[-1] = [-1e3, tb, F]
                else:
                    ap[-1][1] = tb
                continue
            sai = ap[-1][1]
            if sai > ta:                                                   # no vídeo ela já vinha no ar
                sai = ap[-1][1] = min(max(j['t0'], ap[-1][0] + .05), ta - .06)
            s.voo[p].append([sai, ta, .010, 0., (j, i)])
            ap.append([ta, tb, F])
        if ap[-1][1] < 900:                                                # o trecho acaba com a pata no ar: ela pousa logo
            sai = ap[-1][1]
            s.voo[p].append([sai, max(sai + .08, j['t1'] + .05), .010, 0., (j, i)])
            ap.append([s.voo[p][-1][1], 1e3, None])


def voo(s, t, v, A, B):
    """caminho filmado da ponta no ar, com as duas pontas do arco presas nos apoios da cena"""
    (t0, t1), (j, i) = v[:2], v[4]
    T = j['capt']
    f = lambda t: T.em(T.ponta[:, i], quando(j, np.asarray(t, float)))
    P, a, b = f(t), f([t0])[0], f([t1])[0]
    xy, xa, xb = j['leva'](P[:, :2]), j['leva'](a[None, :2])[0], j['leva'](b[None, :2])[0]
    u = suave((t - t0) / (t1 - t0))[:, None]
    xy = xy + (A[:2] - xa) * (1 - u) + (B[:2] - xb) * u
    u = u[:, 0]
    z = A[2] + (B[2] - A[2]) * u + np.maximum(P[:, 2] - a[2] * (1 - u) - b[2] * u, 0)
    w = np.clip((t - t0) / (t1 - t0), 0, 1)
    folga = np.minimum(1, np.minimum(w / .12, (1 - w) / .10)) * .0025      # o chão da cena tem altos que o do vídeo não tinha
    return np.c_[xy, np.maximum(z, s.solo(xy) + folga)]


def joelhos(s, i, k):
    """(peso, joelho, raiz do dáctilo) no referencial do corpo, nos instantes k; peso 0 onde não há vídeo"""
    w, K, G = np.zeros(len(k)), np.zeros((len(k), 3)), np.zeros((len(k), 3))
    for j in s.jan:
        if 'capt' not in j:
            continue
        T, u = j['capt'], quando(j, np.clip(s.t[k], j['t0'], j['t1']))
        J, q = T.em(T.juntas[:, i], u), j['w'][k] * np.clip(T.em(T.conf[:, i], u) * 2 - .2, 0, 1)
        m = q > w
        w[m], K[m], G[m] = q[m], J[m, 1], J[m, 3]
    return w, K, G


def faz(arq, esqj, saida):
    z, e = np.load(arq, allow_pickle=False), passos.Esqueleto(esqj)
    N, M, q = [str(n) for n in z['pecas']], z['mundo'].astype(float), float(z['qps'])
    C = M[:, N.index('corpo')]
    pc = np.array(e.p['corpo']['pivo'], float)
    o = C[:, :3, 3] - np.einsum('nij,j->ni', C[:, :3, :3], pc)
    J = np.zeros((len(M), 8, 5, 3))
    for i, p in enumerate(PATAS):
        for a, n in enumerate(('mero', 'carpo', 'propodo', 'dactilo')):
            J[:, i, a] = np.einsum('nji,nj->ni', C[:, :3, :3], M[:, N.index(f'pata_{p}_{n}'), :3, 3] - o)
        J[:, i, 4] = np.einsum('nji,nj->ni', C[:, :3, :3], z['ponta'][:, i].astype(float) - o)
    P = z['ponta'].astype(float)
    P[..., 2] = np.maximum(P[..., 2], 0) * ~z['apoio']
    np.savez_compressed(saida, qps=q, corpo=z['corpo'], ponta=P, apoio=z['apoio'], juntas=J, conf=np.ones((len(M), 13)), estado=np.full(len(M), 2),
                        info=json.dumps(dict(trecho='mentira', fonte='motor', frente='D', casco_px=0, passo=0, vel_L_s=0)))


if __name__ == '__main__':
    import sys
    faz(*sys.argv[2:5])
