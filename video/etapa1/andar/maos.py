"""Só as mãos, das puxadas às alisadas, sem gravar quadro: python3 maos.py <esqueleto.json> <pasta do chao.py> <saida.npz> [começo fim voltas lados]. Diz fundo, lugar, largura da parte que toca a areia e folga das
juntas. O npz sai no formato da cena (quadro 0 = segundo 0; fora do trecho, parado)"""
import sys, time
import numpy as np
sys.path.insert(0, sys.argv[2])
import chao, planos, passos as ps, fundo_mao as fm, gesto as G
ti, tf, voltas = (float(x) for x in (sys.argv[4:7] or (10.7, 16.8, 6))); lados = sys.argv[7] if len(sys.argv) > 7 else 'ED'; t0 = time.time()
p = planos.plano('cenaA'); chao.usa('A'); esq = ps.Esqueleto(sys.argv[1]); A, p = ps.monta_cena(p, esq, chao.altura, chao.afunda(30.)); A.pl['so_maos'] = lados
k = np.arange(int(round(ti * 30)), int(round(tf * 30)) + 1) * 8 + A.n0; C = np.zeros((len(k), 4, 4)); C[:, :3, :3], C[:, :3, 3], C[:, 3, 3] = A.Rc[k], A.pos[k], 1
ang, _, pts, _ = ps.patas_ang(A, k); print('patas em %.0f s' % (time.time() - t0), flush=True)
for v in range(int(voltas) + 1):
    a2, er = ps.pincas_ang(A, k); M = esq.mundo(C, {**ang, **a2}); print('mãos em %.0f s' % (time.time() - t0), flush=True)
    if v == int(voltas) or not fm.acerta(A, k, C, esq, {**ang, **a2}, er, v): break
T, N = A.t[k], list(esq.nomes); fm.confere(M, N, esq.p, 30., ti, p['nivel'], lados)
for l in lados:
    s, f = er[l]['serie'], er[l]['folga_junta']; print(l, 'erro mm / o que atrapalha / giro fora:', ' '.join('%.2f:%.0f/%d/%.0f' % (T[i], s[i, 0], s[i, 2], s[i, 3]) for i in range(0, len(T), 2)), flush=True)
    for modo, a, b, n in fm.janelas(l):
        m = (T >= a) & (T <= b)
        if m.any(): print('gesto %d: folga das juntas até o limite, graus: pior %s; atravessa até %.1f mm (em %s)' % (n + 1, f[m].min(0).round(0).tolist(), s[m, 1].max(), sorted(set(s[m, 2].astype(int).tolist()))))
i0, n = int(round(ti * 30)), 571; J = np.clip(np.arange(n) - i0, 0, len(k) - 1)
ponta = np.stack([(lambda W, o: W[:, :3, :3] @ (np.array(o['ponta'], float) - np.array(o['pivo'], float)) + W[:, :3, 3])(M[:, N.index(f'pata_{q}_dactilo')], esq.p[f'pata_{q}_dactilo']) for q in ps.PATAS], 1)
np.savez_compressed(sys.argv[3], qps=30., pecas=np.array(N), mundo=M[J].astype(np.float32), ponta=ponta[J].astype(np.float32))
