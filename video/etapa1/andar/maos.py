"""Só as mãos, das puxadas às alisadas, sem gravar quadro: python3 maos.py <esqueleto.json> <pasta do chao.py> [começo fim voltas]. Diz fundo, lugar e largura da parte que toca a areia"""
import sys, time
import numpy as np
sys.path.insert(0, sys.argv[2])
import chao, planos, passos as ps, fundo_mao as fm
ti, tf, voltas = (float(x) for x in (sys.argv[3:6] or (10.7, 16.8, 6))); t0 = time.time()
p = planos.plano('cenaA'); chao.usa('A'); esq = ps.Esqueleto(sys.argv[1]); A, p = ps.monta_cena(p, esq, chao.altura, chao.afunda(30.))
k = np.arange(int(round(ti * 30)), int(round(tf * 30)) + 1) * 8 + A.n0; C = np.zeros((len(k), 4, 4)); C[:, :3, :3], C[:, :3, 3], C[:, 3, 3] = A.Rc[k], A.pos[k], 1
ang, *_ = ps.patas_ang(A, k); print('patas em %.0f s' % (time.time() - t0), flush=True)
for v in range(int(voltas) + 1):
    a2, er = ps.pincas_ang(A, k); print('mãos em %.0f s' % (time.time() - t0), flush=True)
    M = esq.mundo(C, {**ang, **a2})
    if v in (0, int(voltas)): fm.confere(M, list(esq.nomes), esq.p, 30., ti, p['nivel'])
    if v == int(voltas) or not fm.acerta(A, k, C, esq, {**ang, **a2}, er, v): fm.confere(M, list(esq.nomes), esq.p, 30., ti, p['nivel']); break
T = A.t[k]
for l in 'DE':
    s = er[l]['serie']; print(l, 'erro mm / o que atrapalha / giro fora:', ' '.join('%.2f:%.0f/%d/%.0f' % (T[i], s[i, 0], s[i, 2], s[i, 3]) for i in range(0, len(T), 3)), flush=True)
