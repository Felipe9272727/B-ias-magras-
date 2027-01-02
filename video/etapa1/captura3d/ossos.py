"""Junta o que vários trechos do MESMO bicho dizem sobre o tamanho de cada osso e a forma do casco.
    python3 ossos.py <trecho1> <trecho2> ...      (sem extensão: lê <trecho>.json e <trecho>.npz; regrava a medida comum dentro de cada json)
Cada trecho entra com o peso da certeza que tem (matriz do ajuste com todo o resto, câmera e poses, já descontado): osso que um trecho vê de topo quase não pesa,
o que outro vê de lado pesa muito. A medida de fora, se houver, entra uma vez só."""
import json, sys
import numpy as np
import bicho as B
import ajusta as A

E = np.r_[4:8, 12:24, 24:56]                                   # casco, saída das patas, ossos
FOLGA0 = np.r_[np.full(4, .06), np.full(12, .08), np.full(32, .30)]


def informa(nome):
    """(matriz 36 x 36, lado direito) do trecho, sem o puxão da medida de fora"""
    D, v = B.le(nome + '.json'), np.load(nome + '.npz')
    J = A.Junto(D, v['g'], v['g'], v['q'], v['XYt'])
    J.fase.update(px=3., corte=6., pe=.006, corte_pe=20.)
    J.P = v['P']
    H, o1, o2, Bo, C, gf, gb = J.equacoes(J.q, J.g, J.P, J.XY)        # g0 = g: o puxão não empurra; o peso dele sai logo abaixo
    N, NV, NG = J.N, B.NV, B.NG
    C[E, E] -= 1 / J.sg[E] ** 2
    M = np.zeros((N * NV, N * NV))
    for t in range(N):
        a = slice(t * NV, t * NV + NV)
        M[a, a] = H[t]
        for d, o in ((1, o1), (2, o2)):
            if t + d < N:
                i = np.arange(NV)
                M[(t + d) * NV + i, t * NV + i] = M[t * NV + i, (t + d) * NV + i] = o[t]
    M[range(N * NV), range(N * NV)] += 1e-6
    Bb = Bo.reshape(N * NV, -1)
    Y = np.linalg.solve(M, np.c_[gf.ravel(), Bb])
    S, r = C - Bb.T @ Y[:, 1:], gb - Bb.T @ Y[:, 0]
    o = np.setdiff1d(np.arange(len(gb)), E)
    K = np.linalg.solve(S[np.ix_(o, o)] + 1e-9 * np.eye(len(o)), np.c_[r[o], S[np.ix_(o, E)]])
    S2, r2 = S[np.ix_(E, E)] - S[np.ix_(E, o)] @ K[:, 1:], r[E] - S[np.ix_(E, o)] @ K[:, 0]
    return .5 * (S2 + S2.T), S2 @ v['g'][E] - r2


if __name__ == '__main__':
    nomes = sys.argv[1:]
    cru = [json.load(open(n + '.json')) for n in nomes]
    for c in cru:                                                   # a medida de fora fica guardada: numa segunda volta ela não pode contar duas vezes
        c.setdefault('medida0', {k: c[k] for k in ('ossos', 'forma', 'ancas', 'folga_ossos', 'folga_forma', 'folga_ancas') if k in c})
    g0, c = B.g_inicial(40., 2600., 420.), cru[0]['medida0']
    if c.get('ossos'):
        o = np.log(np.array(c['ossos'], float))
        g0[24:56], g0[4:8] = (np.tile(o, (2, 1)) if len(o) == 4 else o).ravel(), c.get('forma', g0[4:8])
    f = FOLGA0.copy()
    if c.get('folga_forma'):
        f[:4] = c['folga_forma']
    if c.get('folga_ossos'):
        f[16:] = c['folga_ossos']
    L0 = np.diag(1 / f ** 2)
    partes = [informa(n) for n in nomes]
    for n, (S, b) in zip(nomes, partes):
        print('%-28s certeza sozinho, %% por osso:' % n.split('/')[-1], (100 * np.sqrt(np.diag(np.linalg.inv(S + L0)))[16:]).reshape(8, 4).round(1).tolist())
    # o erro de verdade não é só o sorteio dos pontos (modelo torto, marca com vício): o peso de cada trecho cai a um quarto
    S, b = L0 + .25 * sum(p[0] for p in partes), L0 @ g0[E] + .25 * sum(p[1] for p in partes)
    x, s = np.linalg.solve(S, b), np.sqrt(np.diag(np.linalg.inv(S)))
    print('JUNTO: folga por osso, %:', (100 * s[16:]).reshape(8, 4).round(1).tolist())
    print('JUNTO: ossos', np.exp(x[16:]).reshape(8, 4).round(3).tolist(), 'forma', x[:4].round(3).tolist(), 'ancas', x[4:16].reshape(4, 3).round(2).tolist())
    for n, c in zip(nomes, cru):
        c.update(ossos=np.exp(x[16:]).reshape(8, 4).tolist(), forma=x[:4].tolist(), ancas=x[4:16].tolist(), folga_ossos=np.maximum(.012, s[16:]).tolist(), folga_ancas=np.maximum(.01, s[4:16]).tolist(), folga_forma=np.maximum(.005, s[:4]).tolist())
        json.dump(c, open(n + '.json', 'w'))
    try:
        v = [np.load(n + '_verdade.npz') for n in nomes]
    except FileNotFoundError:
        v = []
    if v:
        V = np.linalg.norm(np.diff(v[0]['X'][0, 9:49].reshape(8, 5, 3), axis=1), axis=-1) / float(v[0]['L'])
        e = lambda y: 'meio %.1f%%, pior %.1f%%' % (lambda d: (np.median(d), d.max()))(100 * np.abs(np.exp(y - np.log(V).ravel()) - 1))
        print('ERRO DOS OSSOS contra a verdade: medida dada', e(g0[24:56]), '| cada trecho sozinho', [e(np.load(n + '.npz')['g'][24:56]) for n in nomes], '| junto', e(x[16:]))
