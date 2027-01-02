"""python3 pinca_passa_monte.py <npz> <formas.npz> <esqueleto.json> <pasta do chao.py com os montes finais> <saida.npz>: v25c = v25b com a pinça D passando por cima do monte na freada.
Só as juntas do braço D mudam, de 5,63 a 6,77 s, e a trouxa onde raspava: o caminho mais liso e mais perto do que já era em que a mão fica 4 mm acima da areia e nenhuma junta passa do batente"""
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
    pt_ = ps.pega(e, 'D') - np.array(e.p['pinca_D_palma']['pivo'], float); T_ = M[K, N.index('pinca_D_palma')]; onde = T_[:, :3, :3] @ pt_ + T_[:, :3, 3]; melhor = (-9., x.copy())
    for volta in range(160):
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
        for k in range(n):                                                   # a ponta sobe, mas não foge para o lado: sem isto ela passava raspando na trouxa
            R_ = W[k, :3, :3]; p = V[k, iP, :3, :3] @ pt_ + V[k, iP, :3, 3]; loc = R_.T @ (p - W[k, :3, 3]); J = (R_ @ np.cross(Ax[k], loc - Qx[k]).T)[:2]; fal = onde[k, :2] - p[:2]; s_ = slice(k * 6, k * 6 + 6); H[s_, s_] += J.T @ J / .008 ** 2; g[s_] += J.T @ fal / .008 ** 2
        for k in range(n):
            f = np.maximum(0, x[k] - hi[k]) - np.maximum(0, lo[k] - x[k]); m = f != 0; H[k * 6 + np.flatnonzero(m), k * 6 + np.flatnonzero(m)] += 1e6; g[k * 6:k * 6 + 6] -= 1e6 * f
        d = np.linalg.solve(H, g).reshape(n, 6); 
        if np.degrees(np.abs(np.diff(x, axis=0))).max() < 6.5 and np.degrees(np.abs(np.diff(x, 2, axis=0))).max() < 3.: melhor = max(melhor, (round(float(pior), 5), x.copy()), key=lambda v: v[0])      # a conta vai e volta entre dois jeitos: guarda o mais folgado que continua liso
        x = np.clip(x + np.clip(d, -.06, .06) * (1. if volta < 40 else .4), c.lo, c.hi)
        if volta > 8 and (melhor[0] > folga * .9 or np.abs(d).max() < 1e-3): break
    x = melhor[1]; V, X = monta(x); fo = [min(livre(k, X[p][k]).min() for p in P) for k in range(n)]; j = int(np.argmin(fo))
    print('volta %d: pinca D acima da areia, minimo %.1f mm em %.2f s; junta muda ate %.0f graus; por quadro ate %.1f graus (antes %.1f); a mao sobe ate %.1f mm' % (volta, 1000 * fo[j], t[j], np.degrees(np.abs(x - th0)).max(), np.degrees(np.abs(np.diff(x, axis=0))).max(), np.degrees(np.abs(np.diff(th0, axis=0))).max(), 1000 * (V[:, iP, 2, 3] - M[K, N.index('pinca_D_palma'), 2, 3]).max()))
    for a, nome in enumerate(nos):
        if 'pinca_D' in nome: M[K[2:-2], N.index(nome)] = V[2:-2, a]
    import cena, trouxa                                                     # com os montes novos a trouxa raspava em 6,1 s: onde falta folga, a ponta solta sobe um nada
    V = trouxa.monta()[0]; T = M[:, N.index('provisao')]; J = np.arange(round(5.4 * q), round(6.5 * q)); X = np.einsum('nij,kj->nki', T[J, :3, :3], V[::9]) + T[J, None, :3, 3]; a0 = X[..., :2].min((0, 1)) - .01; m_ = (np.ceil((X[..., :2].max((0, 1)) + .01 - a0) / .002)).astype(int) + 2
    G = np.asarray(chao.altura(*[v.ravel() for v in np.meshgrid(a0[0] + .002 * np.arange(m_[0]), a0[1] + .002 * np.arange(m_[1]), indexing='ij')], 6.)).reshape(m_); ergueu = np.zeros(len(J))
    for volta in range(8):
        X = np.einsum('nij,kj->nki', T[J, :3, :3], V) + T[J, None, :3, 3]; u = np.clip((X[..., :2] - a0) / .002, 0, m_ - 1.01); i_ = u.astype(int); u = u - i_; a, b = i_[..., 0], i_[..., 1]; livre_ = (X[..., 2] - ((G[a, b] * (1 - u[..., 0]) + G[a + 1, b] * u[..., 0]) * (1 - u[..., 1]) + (G[a, b + 1] * (1 - u[..., 0]) + G[a + 1, b + 1] * u[..., 0]) * u[..., 1])).min(1)
        if livre_.min() > .0018: break
        pede = np.maximum(0, .0024 - livre_) / .030; pede = ps.gauss(np.max(np.stack([pede[np.clip(np.arange(len(J)) + d, 0, len(J) - 1)] for d in range(-4, 5)]), 0), .05 * ps.DT * q); pede[:3] = pede[-3:] = 0; ergueu += pede; d_ = np.einsum('nij,j->ni', T[J, :3, :3], V.mean(0)); T[J, :3, :3] = cena.gira_em(ps.unit(np.cross(d_, [0, 0, 1.])), pede) @ T[J, :3, :3]
    print('trouxa acima da areia: minimo %.1f mm em %.2f s; ergueu ate %.1f graus, %.1f por quadro' % (1000 * livre_.min(), J[livre_.argmin()] / q, np.degrees(ergueu).max(), np.degrees(np.abs(np.diff(ergueu))).max()))
    o = np.array(e.p['pinca_D_palma']['pivo'], float); R = M[K[2:-2], N.index('pinca_D_palma')]; z['contato'][K[2:-2], 1] = R[:, :3, :3] @ (ps.mao(e, 'D')[4] - o) + R[:, :3, 3]; rt.grava(saida, z)


if __name__ == '__main__':
    faz(*sys.argv[1:6])
