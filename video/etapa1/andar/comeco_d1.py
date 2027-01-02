"""python3 comeco_d1.py <gesto_d1 da LUZ.npz> <esqueleto.json> <saida.npz>: põe 21 quadros de começo no close da pinça (D1): o Taru vira de leve, o casco sobe e a pinça E se ergue até a pose do primeiro quadro; dali em diante os quadros são os mesmos. Os oito pés não saem do lugar"""
import sys
import numpy as np
import passos as ps, retoque as rt
ent, esq, sai = sys.argv[1:4]; z = dict(np.load(ent, allow_pickle=False)); e = ps.Esqueleto(esq); N = [str(x) for x in z['pecas']]; q = float(z['qps']); n = 21; W = z['mundo'].astype(float); c = N.index('corpo')
VIRA, DESCE, CARA, LADO = 7., .0030, -4., 2.                            # de onde ele parte: virado 7 graus, 3 mm mais baixo, a cara mais caída, o peso do lado da pinça
t = np.arange(n + 1) / q; t = t / t[-1]; mj = lambda a, b: (lambda u: u ** 3 * (10 - 15 * u + 6 * u * u))(np.clip((t - a) / (b - a), 0, 1)); falta = lambda a, b: 1. - mj(a, b)
n += 1; M = np.repeat(W[:1], n, 0); C0 = W[0, c]; eixo = lambda v, g: np.stack([ps.giro(np.array(v, float), np.radians(x)).reshape(3, 3) for x in g]); R0 = C0[:3, :3]
vira, peso, sobe = falta(.0, .82), falta(.0, .66), falta(.05, .90)           # o peso troca primeiro, o casco gira, a mão vem por último
R = eixo((0, 0, 1), -VIRA * vira) @ R0 @ eixo((1, 0, 0), CARA * sobe) @ eixo((0, 1, 0), LADO * peso); X = C0[:3, 3] + np.stack([R0[0, 0] * .004 * peso, R0[1, 0] * .004 * peso, -DESCE * sobe], 1)
M[:, c, :3, :3], M[:, c, :3, 3] = R, X; leva = M[:, c] @ np.linalg.inv(C0)
for i, p in enumerate(N):
    if i != c and p != 'provisao': M[:, i] = leva @ W[0, i]
P = np.repeat(z['ponta'][:1].astype(float), n, 0); erro = 0.
for i, p in enumerate(ps.PATAS):
    nomes = [f'pata_{p}_{x}' for x in rt.PARTES]; ponta = np.array(e.p[nomes[-1]]['ponta'], float); cad = ps.Cadeia(e, nomes, ponta); th = np.repeat(rt.juntas(e, W[:1], N, nomes), n, 0); novo, er = cad.resolve(np.einsum('nji,nj->ni', R, P[:, i] - X), th, firme=.02, th0=th, voltas=120); novo = novo + (th[0] - novo[-1]); rt.poe(e, M, N, np.arange(n), cad, novo, f'pata_{p}'); erro = max(erro, float(er.max()))
nomes = [f'pinca_E_{x}' for x in ps.LUGAR]; th = np.repeat(rt.juntas(e, W[:1], N, nomes), n, 0); cad = ps.Cadeia(e, nomes, ps.pega(e, 'E')); a, b, d, pal = falta(.04, .97), falta(.0, .90), N.index('pinca_E_dedo'), N.index('pinca_E_palma')
g = ps.pega(e, 'E') - np.array(e.p['pinca_E_palma']['pivo'], float); G0 = W[0, pal, :3, :3] @ g + W[0, pal, :3, 3]; baixo = float(sys.argv[4]) if len(sys.argv) > 4 else .025; dentro = R0[:, 0] * -.010
alvo = np.einsum('nij,j->ni', leva[:, :3, :3], G0) + leva[:, :3, 3] + a[:, None] * np.array((0, 0, -baixo)) + b[:, None] * dentro * np.sin(np.pi * np.clip(a, 0, 1))[:, None] * .5      # sobe num arco leve, não numa reta
novo, er = cad.resolve(np.einsum('nji,nj->ni', R, alvo - X), th, firme=.05, th0=th, voltas=120); novo = novo + (th[0] - novo[-1]); rt.poe(e, M, N, np.arange(n), cad, novo, 'pinca_E')
piv = np.array(e.p['pinca_E_dedo']['pivo'], float) - np.array(e.p['pinca_E_palma']['pivo'], float); M[:, d, :3, :3] = M[:, pal, :3, :3]; M[:, d, :3, 3] = np.einsum('nij,j->ni', M[:, pal, :3, :3], piv) + M[:, pal, :3, 3]; M[:, N.index('dobra_pinca_E_dedo')] = M[:, d]
n -= 1; sobra = 1000 * np.abs(M[n] - W[0])[[i for i, p in enumerate(N) if p != 'provisao'], :3, 3].max(); M, X, vira = M[:n], X[:n], vira[:n]; V = np.concatenate([M, W]); v = 1000 * np.linalg.norm(np.diff(V[:, pal, :3, 3], axis=0), axis=1); R_ = V[:, :, :3, :3]; gi = np.degrees(np.arccos(np.clip((np.einsum('nkij,nkij->nk', R_[1:], R_[:-1]) - 1) / 2, -1, 1))); j = np.unravel_index(gi[:n + 5].argmax(), gi[:n + 5].shape)
pe = max(1000 * np.linalg.norm(np.einsum('nij,j->ni', M[:, N.index(f'pata_{p}_dactilo'), :3, :3], np.array(e.p[f'pata_{p}_dactilo']['ponta'], float) - np.array(e.p[f'pata_{p}_dactilo']['pivo'], float)) + M[:, N.index(f'pata_{p}_dactilo'), :3, 3] - z['ponta'][0, i], axis=1).max() for i, p in enumerate(ps.PATAS))
print('pe sai do lugar %.2f mm; mao erra %.2f mm; mao sobe %.0f mm, ate %.1f mm por quadro; nos 4 quadros da emenda %s; gira ate %.1f graus por quadro (%s em %.2f s); a emenda das juntas: %.2f mm' % (pe, 1000 * er.max(), 1000 * (M[-1, pal, 2, 3] - M[0, pal, 2, 3]), v[:n].max(), v[n - 4:n + 3].round(2), gi[j], N[j[1]], j[0] / q, sobra))
r = {k: (np.concatenate([np.repeat(x[:1], n, 0), x]) if x.ndim and len(x) == len(W) else x) for k, x in z.items()}; r['mundo'] = V.astype(np.float32); cc = r['corpo'] = r['corpo'].astype(float); cc[:n, :3] += X - C0[:3, 3]; cc[:n, 5] -= VIRA * vira; np.savez_compressed(sai, **r); print(len(V), 'quadros; o de hoje comeca no quadro', n)
