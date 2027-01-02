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


def acerta(A, k, C, esq, ang):
    """soma em Pinca.acerto o que falta para a malha correr no fundo pedido. Devolve False quando já está a menos de 0,25 mm"""
    import gesto as G
    from passos import gauss
    nomes = [f'pinca_{l}_{q}' for l in 'ED' for q in ('base', 'mero', 'carpo', 'palma', 'dedo')]
    M, N, t, pior = esq.mundo(C, ang), list(esq.nomes), A.t[k], 0.
    for l in 'ED':
        piv = {q: np.array(esq.p[f'pinca_{l}_{q}']['pivo'], float) for q in ('palma', 'dedo')}; ts, dz = [], []
        for modo, a, b, n in janelas(l):
            q, t0, t1, c, _ = G.puxadas()[n]; T = np.flatnonzero((t >= a) & (t <= b)); d = []
            for j in T:
                f = fundo(l, M[j, N.index(f'pinca_{l}_palma')], M[j, N.index(f'pinca_{l}_dedo')], piv, grade(A.pl['nivel']))
                d.append((f - G.quer(modo, G.avanco(n, float(t[j])))) / 1000)
            m0 = t0 + G.VAI * (t1 - t0); antes = [j for j in np.flatnonzero((t >= m0 - .1) & (t < a))]          # cravando: só não pode passar do fundo
            da = [max(0., fundo(l, M[j, N.index(f'pinca_{l}_palma')], M[j, N.index(f'pinca_{l}_dedo')], piv, grade(A.pl['nivel'])) - G.quer(modo, 0.)) / 1000 for j in antes]
            if len(d): da = [max(x, d[0] / 1 * max(0., 1 - (a - t[j]) / .1)) if d[0] > 0 else (d[0] * max(0., 1 - (a - t[j]) / .1) if x == 0 else x) for x, j in zip(da, antes)]
            sai = np.flatnonzero((t > b) & (t <= t1 + .10)); ds = []
            for j in sai:                                                              # soltando: sobe já, sem a palma arrastar atrás
                f = fundo(l, M[j, N.index(f'pinca_{l}_palma')], M[j, N.index(f'pinca_{l}_dedo')], piv, grade(A.pl['nivel'])); ds.append(max(0., f - (2. if modo == 'puxa' else .3)) / 1000)
            fim = (float(t[sai[-1]]) if len(sai) else b) + .13
            ts += [*t[antes], *t[sai]]; dz += [*da, *ds]
            pior = max(pior, 1000 * np.abs(d).max())
            ts += [min(a, m0 - .1) - .10, *t[T], fim]; dz += [0., *d, 0.]
        o = np.argsort(ts); A.pin[l].acerto = A.pin[l].acerto + np.clip(gauss(np.interp(A.t, np.array(ts)[o], np.array(dz)[o]), .012), -.012, .012)
    print('acerto do fundo das mãos: pior diferença %.2f mm' % pior)
    return pior > .25


if __name__ == '__main__':
    sys.path[:0] = [AQUI, sys.argv[3]]
    import chao, gesto
    z, e = np.load(sys.argv[1]), json.load(open(sys.argv[2]))['pecas']; chao.usa('A')
    N, q, M, ruim = [str(n) for n in z['pecas']], float(z['qps']), z['mundo'].astype(float), 0
    for l in 'DE':
        piv = {p: np.array(e[f'pinca_{l}_{p}']['pivo'], float) for p in ('palma', 'dedo')}
        for modo, a, b, n in janelas(l):
            K = np.arange(int(np.ceil(a * q)), int(b * q) + 1); d = np.array([fundo(l, M[j, N.index(f'pinca_{l}_palma')], M[j, N.index(f'pinca_{l}_dedo')], piv, grade(chao.sem_cova)) for j in K])
            lo, hi = FAIXA[modo]; fora = (d < lo) | (d > hi); ruim += fora.sum()
            print(f'fundo da mão {l}, {modo} {n + 1}, {a:.2f} a {b:.2f} s: %.1f a %.1f mm abaixo (pede {lo:.0f} a {hi:.0f})' % (d.min(), d.max()), 'APROVADO' if not fora.any() else 'REPROVADO em ' + ', '.join('%.2f s (%.1f)' % (k / q, x) for k, x in zip(K[fora], d[fora])))
        for n, (q_, a, b, c, modo) in enumerate(gesto.puxadas()):                          # cravando e soltando a mão ainda não tem de estar no fundo, mas nunca passa dele
            if q_[-1] != l: continue
            K = np.arange(int(np.ceil(a * q)), int(b * q) + 1); d = np.array([fundo(l, M[j, N.index(f'pinca_{l}_palma')], M[j, N.index(f'pinca_{l}_dedo')], piv, grade(chao.sem_cova)) for j in K]); f = d > FAIXA[modo][1]; ruim += f.sum()
            print(f'   gesto {n + 1} inteiro, mão {l}: mais fundo %.1f mm em %.2f s' % (d.max(), K[d.argmax()] / q), 'REPROVADO em ' + ', '.join('%.2f' % (k / q) for k in K[f]) if f.any() else 'APROVADO')
    para = lambda x, y: chao.altura(x, y, 0., parada=True)
    m = chao.relogio()['marcos']; mx = 0
    for l, a, b, lim, nome in (('E', m['pinca_desce'][0] + .2, 9.8, -1., 'pondo a trouxa, folga sobre cova e montes'), ('D', *m['pinca_livre_toca_a_borda'], 1., 'tocando a borda')):
        piv = {p: np.array(e[f'pinca_{l}_{p}']['pivo'], float) for p in ('palma', 'dedo')}; _G.clear()
        K = np.arange(int(np.ceil(a * q)), int(b * q) + 1); d = np.array([fundo(l, M[j, N.index(f'pinca_{l}_palma')], M[j, N.index(f'pinca_{l}_dedo')], piv, grade(para)) for j in K]); f = d > lim
        print(f'mão {l}, {nome}: no pior instante %.1f mm %s da areia, em %.2f s' % (abs(d.max()), 'dentro' if d.max() > 0 else 'acima', K[d.argmax()] / q), 'REPROVADO em ' + ', '.join('%.2f' % (k / q) for k in K[f]) if f.any() else 'APROVADO')
    print('PROFUNDIDADE DAS MÃOS:', 'REPROVADA, %d quadros' % ruim if ruim else 'APROVADA')
