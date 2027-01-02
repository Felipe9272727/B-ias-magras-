"""python3 ab_mede.py <pasta com ab_N.npz> <formas.npz> <esqueleto.json> <pasta ab da LUZ> <pasta dos blocos> <plano>: o movimento dos bichos da abertura. Por bicho: escorregão da pata apoiada, pata fora do chão, maior tempo sem nada visível
(nenhum ponto anda 2 mm em meio segundo) e sem nada de nada (0,3 mm em meio segundo), giro por quadro, mão e casco no chão. Entre bichos: a menor distância"""
import sys
import numpy as np
d, form, esqj, AB, B, nome = sys.argv[1:7]; sys.path[:0] = [AB, B + '/praia', B + '/chao', B + '/andar']
import lugar as L; L.usa()
import costa as C, planos_ab as P, passos
F, e, BI, Z, dur = np.load(form), passos.Esqueleto(esqj), P.bichos(nome), [], P.QUADROS[nome]
def maior(m):
    p = k = em = 0
    for i, x in enumerate(m):
        k = k + 1 if x else 0
        if k > p: p, em = k, i - k + 1
    return p / 30, em / 30
for i, b in enumerate(BI):
    z = np.load(f'{d}/ab_{i}.npz'); N, M, A, T = [str(x) for x in z['pecas']], z['mundo'].astype(float)[:dur], z['apoio'].astype(bool)[:dur], z['ponta'].astype(float)[:dur]; piso = b.get('chao', L.com_pedra) or C.altura; esc = []
    for p in range(8):
        k = np.flatnonzero(np.diff(np.r_[0, A[:, p].astype(int), 0])); esc += [(1000 * np.linalg.norm(T[a:f, p, :2] - np.median(T[a:f, p, :2], 0), axis=1).max(), passos.PATAS[p], a / 30) for a, f in zip(k[::2], k[1::2]) if f - a > 2]
    alto = np.where(A, 1000 * (T[..., 2] - piso(T[..., 0], T[..., 1])), -2.2); W = {}
    for n in N:
        if 'Q_' + n in F.files and not n.startswith('dobra'): q = F['Q_' + n].astype(float)[::3] - np.array(e.p[n]['pivo']); W[n] = np.einsum('nij,kj->nki', M[:, N.index(n), :3, :3], q) + M[:, N.index(n), None, :3, 3]
    X = np.concatenate(list(W.values()), 1); J = 15; mov = np.array([np.linalg.norm(X[min(k + J, len(X) - 1)] - X[max(min(k, len(X) - 1 - J), 0)], axis=1).max() for k in range(len(X))]) * 1000
    R = M[:, :, :3, :3]; g = np.degrees(np.arccos(np.clip((np.einsum('nkij,nkij->nk', R[1:], R[:-1]) - 1) / 2, -1, 1))); j = np.unravel_index(g.argmax(), g.shape); baixo = lambda w: 1000 * float((w[..., 2] - piso(w[..., 0], w[..., 1])).min())
    mao = min((baixo(w), n) for n, w in W.items() if n.startswith('pinca') and n.endswith(('palma', 'dedo'))); pior = max(esc, default=(0, '', 0)); v, s = maior(mov < 2), maior(mov < .3)
    print(f"{i:2d} {b['quem'][:12]:12s} escorrega {pior[0]:.1f} mm {pior[1]} em {pior[2]:.1f} s | pata apoiada {alto.min():.1f} a {alto.max():.1f} mm do chao | sem nada visivel {v[0]:.1f} s em {v[1]:.1f} | estatua {s[0]:.1f} s em {s[1]:.1f} | gira ate {g.max():.0f} graus/quadro {N[j[1]]} em {j[0] / 30:.1f} | mao {mao[0]:.1f} mm ({mao[1][6:]})" + (f" | casco {baixo(W['corpo']):.1f}" if 'corpo' in W else ''), flush=True); Z.append((X[::6, ::2, :2], mov))
if len(Z) > 1:
    print('mexendo ao mesmo tempo (mais de 2 mm em meio segundo): media %.1f de %d' % (np.mean([(m > 2).mean() for _, m in Z]) * len(Z), len(Z)))
    print('bicho perto de bicho, mm:', sorted((round(1000 * min(np.linalg.norm(a[q][:, None] - b[q][None], axis=2).min() for q in range(0, len(a), 5))), i, j) for i, (a, _) in enumerate(Z) for j, (b, _) in enumerate(Z) if j > i and np.linalg.norm(a[0].mean(0) - b[0].mean(0)) < .35)[:6])
