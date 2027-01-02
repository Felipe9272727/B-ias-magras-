"""Profundidade das mãos na malha real (palma e dedo, todos os vértices de corpo_pecas_v1), contra o nível da areia sem cova e sem monte (chao.sem_cova).
No arrasto das puxadas o ponto mais baixo tem de ficar 2 a 4 mm abaixo; nas alisadas, 0 a 1 mm. Fora disso, REPROVADO.
python3 fundo_mao.py <npz> <esqueleto.json> <pasta do chao.py>"""
import json, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
V = {n: v.astype(float) / 1e5 for n, v in np.load(os.path.join(AQUI, 'malha_maos.npz')).items()}
FAIXA = dict(puxa=(2., 4.), alisa=(0., 1.))


_G = {}


def grade(f, x0=-.16, y0=-.13, p=.0005, nx=641, ny=421):
    """o nível numa grade de meio milímetro em volta da cova: perguntar ponto a ponto levava minutos"""
    if 'z' not in _G: _G['z'] = np.asarray(f(*np.meshgrid(x0 + p * np.arange(nx), y0 + p * np.arange(ny), indexing='ij')), float)
    z = _G['z']

    def h(x, y):
        a, b = np.clip((x - x0) / p, 0, nx - 1.001), np.clip((y - y0) / p, 0, ny - 1.001); i, j = a.astype(int), b.astype(int); u, v = a - i, b - j
        return z[i, j] * (1 - u) * (1 - v) + z[i + 1, j] * u * (1 - v) + z[i, j + 1] * (1 - u) * v + z[i + 1, j + 1] * u * v
    return h


def janelas(l):
    """[(modo, hora em que já está no fundo, hora em que larga, caminho)] da mão l"""
    import gesto as G
    r = []
    for n, (q, a, b, c, modo) in enumerate(G.puxadas()):
        if q[-1] != l: continue
        m0, m1 = a + G.VAI * (b - a), a + (G.VAI + G.ARRASTA) * (b - a); u = np.linspace(0, 1, 200)
        ini = float(u[np.argmax(G.curso(n, u) >= G.CRAVOU)])
        r.append((modo, m0 + ini * (m1 - m0), m1 - .01, n))
    return r


def fundo(l, palma, dedo, piv, nivel):
    """mm abaixo (+) do nível, no ponto mais baixo; matrizes mundo da palma e do dedo num instante"""
    X = np.vstack([(V[f'{l}_{q}'] - piv[q]) @ W[:3, :3].T + W[:3, 3] for q, W in (('palma', palma), ('dedo', dedo))])
    z = X[:, 2].min(); X = X[X[:, 2] < z + .012]
    return 1000 * float((np.asarray(nivel(X[:, 0], X[:, 1])) - X[:, 2]).max())


def toca(l, palma, dedo, piv, nivel):
    """(fundo mm, x, y, largura mm) da parte da malha que toca a areia: a beira em fatias de 2 mm ao longo da mão, cada uma pesada pelo que tem de fundo (mais 1,5 mm, para haver resposta também rente)"""
    X = np.vstack([(V[f'{l}_{q}'] - piv[q]) @ W[:3, :3].T + W[:3, 3] for q, W in (('palma', palma), ('dedo', dedo))])
    X = X[X[:, 2] < X[:, 2].min() + .012]; f = np.asarray(nivel(X[:, 0], X[:, 1])) - X[:, 2]; d = np.linalg.svd(X[:, :2] - X[:, :2].mean(0), full_matrices=False)[2][0]
    b = np.floor((X[:, :2] @ d) / .002).astype(int); b -= b.min(); m = np.full(b.max() + 1, -1.); np.maximum.at(m, b, f); q = np.flatnonzero(f == m[b]); w = np.maximum(0, f[q] - min(0., f.max() - .0015)); c = (X[q, :2] * w[:, None]).sum(0) / w.sum()
    return 1000 * float(f.max()), float(c[0]), float(c[1]), 2. * float((m > .0005).sum())


def pedido(n, t):
    """lugar (x, y) em que a parte que toca tem de estar: o percurso do CHÃO, na hora dele"""
    import puxa, gesto as G
    q, t0, t1, *_ = G.puxadas()[n]; return puxa.gesto(q, float(np.clip(t, t0 + G.VAI * (t1 - t0) * 1.0001, t0 + (G.VAI + G.ARRASTA) * (t1 - t0) * .9999)))['ponta'][:2]


def acerta(A, k, C, esq, ang, erro=None, volta=0):
    """soma em Pinca.acerto o que falta para a parte da malha que toca a areia correr no caminho e no fundo pedidos. Onde a junta já não deu conta, não insiste. False = pronto"""
    import gesto as G
    from passos import gauss
    M, N, t, pz, pl, n0 = esq.mundo(C, ang), list(esq.nomes), A.t[k], 0., 0., grade(A.pl['nivel'])
    for l in A.pl.get('so_maos', 'ED'):
        piv = {q: np.array(esq.p[f'pinca_{l}_{q}']['pivo'], float) for q in ('palma', 'dedo')}; ts, dv = [], []; e = None if erro is None else erro[l]['serie'][:, 0]
        mede = lambda j: toca(l, M[j, N.index(f'pinca_{l}_palma')], M[j, N.index(f'pinca_{l}_dedo')], piv, n0)
        for modo, a, b, n in janelas(l):
            _, t0, t1, _, _ = G.puxadas()[n]; m0 = t0 + G.VAI * (t1 - t0); J = np.flatnonzero((t >= m0 - .1) & (t <= t1 + .10))
            if not ((t >= a) & (t <= b)).any(): continue
            for j in J:
                f, x, y, _ = mede(j); T = float(t[j]); d = np.zeros(3); w = float(np.clip((T - m0 + .1) / .1, 0, 1) * np.clip((t1 + .10 - T) / (t1 + .10 - b), 0, 1))
                d[:2] = (pedido(n, T) - [x, y]) * w
                if a <= T <= b: d[2] = (f - G.quer(modo, G.avanco(n, T))) / 1000; pz = max(pz, 1000 * abs(d[2])); pl = max(pl, 1000 * np.linalg.norm(d[:2]))
                elif T < a: d[2] = max(0., f - G.quer(modo, 0.)) / 1000
                else: d[2] = max(0., f - (2. if modo == 'puxa' else .3)) / 1000
                d = d * (.8 if e is None else .8 * float(np.clip(1.6 - e[j] / 2.5, .15, 1)))
                ts.append(T); dv.append(d)
            ts += [float(t[J[0]]) - .12, float(t[J[-1]]) + .10]; dv += [np.zeros(3)] * 2
        o = np.argsort(ts); ts, dv = np.array(ts)[o], np.array(dv)[o]
        soma = gauss(np.stack([np.interp(A.t, ts, c) for c in dv.T], 1), .012)
        A.pin[l].acerto = np.clip(A.pin[l].acerto + soma, [-.014, -.014, -.014], [.014, .014, .014])
    print('volta %d das mãos: pior fundo fora %.2f mm, pior lugar fora %.1f mm' % (volta, pz, pl), flush=True)
    return pz > .25 or pl > 2.


def confere(M, N, e, q, t0, nivel, lados='DE'):
    """trava: fundo e lugar da parte que toca, quadro a quadro. M = quadros x peças; o quadro 0 é o instante t0"""
    import gesto as G
    ruim = 0
    for l in lados:
        piv = {p: np.array(e[f'pinca_{l}_{p}']['pivo'], float) for p in ('palma', 'dedo')}; h = grade(nivel)
        for modo, a, b, n in janelas(l):
            _, g0, g1, _, _ = G.puxadas()[n]; m0 = g0 + G.VAI * (g1 - g0)
            K = np.arange(int(np.ceil((g0 - t0) * q)), int((g1 - t0) * q) + 1); K = K[(K >= 0) & (K < len(M))]; T = t0 + K / q
            if not ((T >= a) & (T <= b)).any(): continue
            R = np.array([toca(l, M[j, N.index(f'pinca_{l}_palma')], M[j, N.index(f'pinca_{l}_dedo')], piv, h) for j in K]); d = R[:, 0]; L = 1000 * np.array([np.linalg.norm(pedido(n, t) - r[1:3]) for t, r in zip(T, R)])
            lo, hi = FAIXA[modo]; no = (T >= a) & (T <= b); arr = (T >= m0) & (T <= b); f1 = no & ((d < lo) | (d > hi)) | ~no & (d > hi); f2 = arr & (L > 5) & (modo == 'puxa'); ruim += (f1 | f2).sum()
            print(f'gesto {n + 1}, mão {l}, {modo}, arrasta {m0:.2f} a {b:.2f} s: fundo %.1f a %.1f mm (pede {lo:.0f} a {hi:.0f}); lugar fora até %.1f mm em %.2f s; largura que corta %.0f a %.0f mm' % (d[no].min(), d[no].max(), L[arr].max(), T[arr][L[arr].argmax()], R[no, 3].min(), R[no, 3].max()),
                  '| FUNDO REPROVADO em ' + ', '.join('%.2f (%.1f)' % v for v in zip(T[f1], d[f1])) if f1.any() else '| fundo ok', '| LUGAR REPROVADO em ' + ', '.join('%.2f (%.0f)' % v for v in zip(T[f2], L[f2])) if f2.any() else '| lugar ok')
    return ruim


if __name__ == '__main__':
    sys.path[:0] = [AQUI, sys.argv[3]]
    import chao, gesto
    z, e = np.load(sys.argv[1]), json.load(open(sys.argv[2]))['pecas']; chao.usa('A')
    N, q, M, ruim = [str(n) for n in z['pecas']], float(z['qps']), z['mundo'].astype(float), 0
    ruim = confere(M, N, e, q, 0., chao.sem_cova)
    para = lambda x, y: chao.altura(x, y, 0., parada=True)
    m = chao.relogio()['marcos']; mx = 0
    for l, a, b, lim, nome in (('E', m['pinca_desce'][0] + .2, 9.8, -1., 'pondo a trouxa, folga sobre cova e montes'), ('D', *m['pinca_livre_toca_a_borda'], 1., 'tocando a borda')):
        piv = {p: np.array(e[f'pinca_{l}_{p}']['pivo'], float) for p in ('palma', 'dedo')}; _G.clear()
        K = np.arange(int(np.ceil(a * q)), int(b * q) + 1); d = np.array([fundo(l, M[j, N.index(f'pinca_{l}_palma')], M[j, N.index(f'pinca_{l}_dedo')], piv, grade(para)) for j in K]); f = d > lim
        print(f'mão {l}, {nome}: no pior instante %.1f mm %s da areia, em %.2f s' % (abs(d.max()), 'dentro' if d.max() > 0 else 'acima', K[d.argmax()] / q), 'REPROVADO em ' + ', '.join('%.2f' % (k / q) for k in K[f]) if f.any() else 'APROVADO')
    print('PROFUNDIDADE E CAMINHO DAS MÃOS:', 'REPROVADOS, %d quadros' % ruim if ruim else 'APROVADOS')
