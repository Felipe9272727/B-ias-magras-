"""python3 pinca_passa_monte.py <npz> <formas.npz> <esqueleto.json> <pasta do chao.py com os montes finais> <saida.npz>: v25c = v25b com a pinça D passando por cima do monte na freada.
Só as juntas do braço D mudam, de 5,63 a 6,77 s: o caminho mais liso e mais perto do que já era em que a mão fica 4 mm acima da areia e nenhuma junta passa do batente"""
import sys
import numpy as np
import passos as ps
import retoque as rt


def faz(arq, form, esq, chao_dir, saida, t0=5.63, t1=6.77, folga=.0042):
    sys.path.insert(0, chao_dir); import chao
    chao.usa('A'); z, e, F = rt.abre(arq), ps.Esqueleto(esq), np.load(form); N, q, M = [str(n) for n in z['pecas']], float(z['qps']), z['mundo']; K = np.arange(round(t0 * q), round(t1 * q) + 1); n = len(K); t = K / q
    nm = [f'pinca_D_{x}' for x in ps.LUGAR]; c = ps.Cadeia(e, nm, ps.pega(e, 'D')); th0 = rt.juntas(e, M[K], N, nm); dd = rt.juntas(e, M[K], N, ['pinca_D_dedo'], nm[-1]); W = M[K, N.index('corpo')].copy(); nos = list(e.nomes); iP, iC = nos.index('pinca_D_palma'), nos.index('pinca_D_carpo')
    P = {p: F['Q_pinca_D_' + p].astype(float) - np.array(e.p['pinca_D_' + p]['pivo'], float) for p in ('palma', 'dedo', 'carpo')}

    def monta(x):
        V = e.mundo(W, {**c.solta(x), 'pinca_D_dedo': dd}); return V, {p: np.einsum('nij,kj->nki', V[:, nos.index('pinca_D_' + p), :3, :3], Q) + V[:, nos.index('pinca_D_' + p), None, :3, 3] for p, Q in P.items()}

    c0 = np.array([-.20, -.18]); gx_, gy_ = (np.arange(0, 221) * .001 + v for v in c0); A_ = np.asarray(chao.altura(*[v.ravel() for v in np.meshgrid(gx_, gy_, indexing='ij')], 6.)).reshape(221, 221)       # o chão ali não muda nesse segundo: lê uma vez só, de milímetro em milímetro

    def alto(x, y):
        u, v = np.clip((np.asarray(x) - c0[0]) * 1000, 0, 219.99), np.clip((np.asarray(y) - c0[1]) * 1000, 0, 219.99); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j
        return (A_[i, j] * (1 - u) + A_[i + 1, j] * u) * (1 - v) + (A_[i, j + 1] * (1 - u) + A_[i + 1, j + 1] * u) * v

    def livre(k, X): return X[:, 2] - alto(X[:, 0], X[:, 1])
    L = np.zeros((n - 2, n)); i = np.arange(n - 2); L[i, i], L[i, i + 1], L[i, i + 2] = 1, -2, 1
    perto = np.r_[[1e4] * 3, [1.] * (n - 6), [1e4] * 3]; x = th0.copy(); lo, hi = np.minimum(c.lo + np.radians(.3), th0), np.maximum(c.hi - np.radians(.3), th0); S = L.T @ L * 400.
    for volta in range(120):
        V, X = monta(x); _, _, Ax, Qx = c.fk(x); H = np.zeros((n * 6, n * 6)); g = np.zeros(n * 6); pior = 9.
        for j in range(6): ii = np.arange(n) * 6 + j; H[np.ix_(ii, ii)] += S + np.diag(perto); g[ii] -= S @ (x[:, j] - th0[:, j]) + perto * (x[:, j] - th0[:, j])
        for k in range(n):
            s = slice(k * 6, k * 6 + 6)
            for p, cor in (('palma', 6), ('dedo', 6), ('carpo', 5)):
                d = livre(k, X[p][k]); pior = min(pior, d.min()); m = np.argsort(d)[:12]; m = m[d[m] < folga + .0015]
                for a in m:
                    pt = X[p][k][a]; h = .0015; gx, gy = [(float(alto(pt[0] + h * u, pt[1] + h * v)) - float(alto(pt[0] - h * u, pt[1] - h * v))) / (2 * h) for u, v in ((1, 0), (0, 1))]
                    loc = W[k, :3, :3].T @ (pt - W[k, :3, 3]); nn = W[k, :3, :3].T @ np.array([-gx, -gy, 1.]); J = np.cross(Ax[k], loc - Qx[k]) @ nn * (np.arange(6) < cor); falta = folga - d[a]
                    if falta > 0: H[s, s] += np.outer(J, J) / .0006 ** 2; g[s] += J * falta / .0006 ** 2
        for k in range(n):
            f = np.maximum(0, x[k] - hi[k]) - np.maximum(0, lo[k] - x[k]); m = f != 0; H[k * 6 + np.flatnonzero(m), k * 6 + np.flatnonzero(m)] += 1e6; g[k * 6:k * 6 + 6] -= 1e6 * f
        d = np.linalg.solve(H, g).reshape(n, 6); x = np.clip(x + np.clip(d, -.06, .06), c.lo, c.hi)
        if volta > 8 and np.abs(d).max() < 1e-3: break
    V, X = monta(x); fo = [min(livre(k, X[p][k]).min() for p in P) for k in range(n)]; j = int(np.argmin(fo))
    print('volta %d: pinca D acima da areia, minimo %.1f mm em %.2f s; junta muda ate %.0f graus; por quadro ate %.1f graus (antes %.1f); a mao sobe ate %.1f mm' % (volta, 1000 * fo[j], t[j], np.degrees(np.abs(x - th0)).max(), np.degrees(np.abs(np.diff(x, axis=0))).max(), np.degrees(np.abs(np.diff(th0, axis=0))).max(), 1000 * (V[:, iP, 2, 3] - M[K, N.index('pinca_D_palma'), 2, 3]).max()))
    for a, nome in enumerate(nos):
        if 'pinca_D' in nome: M[K[2:-2], N.index(nome)] = V[2:-2, a]
    o = np.array(e.p['pinca_D_palma']['pivo'], float); R = M[K[2:-2], N.index('pinca_D_palma')]; z['contato'][K[2:-2], 1] = R[:, :3, :3] @ (ps.mao(e, 'D')[4] - o) + R[:, :3, 3]; rt.grava(saida, z)


if __name__ == '__main__':
    faz(*sys.argv[1:6])
