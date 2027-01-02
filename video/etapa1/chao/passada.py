"""Lê as passadas da pinça e diz por onde ela empurra a areia, sem comparar com caminho nenhum: é daqui que saem os montes.

    python3 passada.py andar_xxx.npz [começo-fim:D começo-fim:E ...]          sem os trechos, usa as puxadas e alisadas do tempo.json

Por instante: centro da parte baixa da mão (mm), fundo contra o chão sem monte (mm), rumo (graus), largura que empurra (mm: quanto a parte rente ao chão ocupa atravessado ao movimento) e velocidade (cm/s).
No fim de cada passada: a linha reta que ela faz dentro da areia, pronta para `puxa.PUXA`, e o monte que cabe embaixo, pronto para `chao.MONTES`.
"""
import os, sys
import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, puxa
from mede_mao import casca


def ponto(l, t):
    P = casca(puxa.mao(l, t)); P = P[P[:, 2] < P[:, 2].min() + .014]; h = (P[:, 2] - chao.sem_cova(P[:, 0], P[:, 1])) * 1e3; B = P[h < max(0., h.min()) + 1.][:, :2]; cel = np.unique(np.round(B / .001).astype(int), axis=0) * .001
    return (cel.min(0) + cel.max(0)) / 2, float(h.min()), P[h < 3.][:, :2]


def passada(l, t0, t1, n=21):
    T = np.linspace(t0, t1, n); Q = [ponto(l, t) for t in T]; C = np.array([q[0] for q in Q]); F = np.array([q[1] for q in Q]); V = np.gradient(C, T, axis=0); r = []
    for k, t in enumerate(T): v = V[k]; s = np.hypot(*v); e = v / max(s, 1e-9); n_ = np.array([-e[1], e[0]]); w = Q[k][2]; r.append((t, *C[k] * 1e3, F[k], np.degrees(np.arctan2(e[1], e[0])), np.ptp(w @ n_) * 1e3 if len(w) else 0., s * 100))
    return np.array(r)


def encaixa(D):
    """(de, até, curva) do arco mais parecido com o centro do contato, na conta de puxa.PUXA"""
    C = D[:, 1:3] / 1e3; a, b = C[0], C[-1]; L = np.hypot(*(b - a)); n = np.array([a[1] - b[1], b[0] - a[0]]); u = ((C - a) @ (b - a)) / L ** 2; g = 4 * u * (1 - u); v = ((C - a) @ n) / L ** 2; return a, b, float((v * g).sum() / max((g * g).sum(), 1e-9)), L


def monte_embaixo(a, b, c, entra=.013, sai=.041):
    """o monte que cabe nesse arco: começa `entra` depois de a mão pousar e acaba a `sai` do centro da cova (ali o pé dele já toca a boca)"""
    n = np.array([a[1] - b[1], b[0] - a[0]]) * c; u = np.linspace(0, 1, 400); P = a + (b - a) * u[:, None] + n * (4 * u * (1 - u))[:, None]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; i = int(np.searchsorted(s, entra)); fora = np.flatnonzero(np.hypot(*P.T) > sai); j = int(fora[-1]) if len(fora) else i
    if j <= i: return None
    p, q = P[i], P[j]; m = P[(i + j) // 2]; L = np.hypot(*(q - p)); k = np.array([p[1] - q[1], q[0] - p[0]]); return p, q, float(((m - (p + q) / 2) @ k) / L ** 2), float(s[j] - s[i])


if __name__ == '__main__':
    chao.usa('A'); puxa.usa_andar(np.load(sys.argv[1], allow_pickle=False), maos=True)
    trechos = [(s.split(':')[1], *map(float, s.split(':')[0].split('-')), 'passada') for s in sys.argv[2:]] or [(q[-1], a, b, m) for q, a, b, _, m in puxa.puxadas()]
    for l, a, b, nome in trechos:
        R = passada(l, a, b); print(f'\n{nome} {l} de {a:.2f} a {b:.2f} s'); [print('  %6.2f  centro %4.0f %4.0f  fundo %5.1f  rumo %4.0f  largura %3.0f  veloz %3.0f' % tuple(v)) for v in R]
        D = R[R[:, 3] < -1.]
        if len(D) < 3: print('  quase não entra na areia'); continue
        p, q = D[0, 1:3], D[-1, 1:3]; d = np.hypot(*(q - p)); print('  dentro da areia de %.2f a %.2f s: %.0f %.0f -> %.0f %.0f, %.0f mm, termina a %.0f mm do centro da cova, largura mediana %.0f mm' % (D[0, 0], D[-1, 0], *p, *q, d, np.hypot(*q), np.median(D[:, 5])))
        a_, b_, c_, L = encaixa(D); desvio = [np.hypot(*((a_ + (b_ - a_) * u + np.array([a_[1] - b_[1], b_[0] - a_[0]]) * c_ * 4 * u * (1 - u)) * 1e3 - v[1:3])) for v in D for u in [np.clip(((v[1:3] / 1e3 - a_) @ (b_ - a_)) / L ** 2, 0, 1)]]; M = monte_embaixo(a_, b_, c_)
        print('  puxa : de=(%.4f, %.4f), ate=(%.4f, %.4f), curva=%.2f   (a mão se afasta até %.0f mm desse arco)' % (*a_, *b_, c_, max(desvio)))
        print('  monte: ' + ('não cabe: o caminho é curto demais antes da cova' if M is None else '%.4f, %.4f, %.4f, %.4f, alto, alto, %.2f   (%.0f mm de comprimento)' % (*M[0], *M[1], M[2], M[3] * 1e3)))
