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


if __name__ == '__main__':
    chao.usa('A'); puxa.usa_andar(np.load(sys.argv[1], allow_pickle=False), maos=True)
    trechos = [(s.split(':')[1], *map(float, s.split(':')[0].split('-')), 'passada') for s in sys.argv[2:]] or [(q[-1], a, b, m) for q, a, b, _, m in puxa.puxadas()]
    for l, a, b, nome in trechos:
        R = passada(l, a, b); print(f'\n{nome} {l} de {a:.2f} a {b:.2f} s'); [print('  %6.2f  centro %4.0f %4.0f  fundo %5.1f  rumo %4.0f  largura %3.0f  veloz %3.0f' % tuple(v)) for v in R]
        D = R[R[:, 3] < -1.]
        if len(D) < 3: print('  quase não entra na areia'); continue
        p, q = D[0, 1:3], D[-1, 1:3]; d = np.hypot(*(q - p)); print('  dentro da areia de %.2f a %.2f s: %.0f %.0f -> %.0f %.0f, %.0f mm, termina a %.0f mm do centro da cova, largura mediana %.0f mm' % (D[0, 0], D[-1, 0], *p, *q, d, np.hypot(*q), np.median(D[:, 5])))
