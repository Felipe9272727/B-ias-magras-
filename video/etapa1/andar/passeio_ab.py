"""Leva um trecho do andar já aprovado (andar_praia_v5.npz, 120 por segundo) para outro lugar da praia: o casco segue o chão de lá, cada pata pisa no chão de lá e fica presa. Serve aos planos da abertura em que alguém anda.
trecho(z, e, piso, de, ritmo, n, fim, rumo, braco) -> npz pronto a 30 por segundo. de = segundo do trecho; ritmo = quadros de 120 por quadro de 30 (4 = como foi feito, 5 = 1,25 vez mais depressa); fim = (x, y) do casco no último quadro;
rumo = para onde ele olha em graus (0 = -Y); braco = {lado: pose da pinça do motor} para trocar a pose de uma pinça"""
import json
import numpy as np
import passos as ps, retoque as rt


def plano8(X, H):
    """altura e rampa do chão sob as oito patas: z = a + b x + c y em volta do meio"""
    m = X.mean(1, keepdims=True); A = np.concatenate([np.ones_like(X[..., :1]), X - m], -1); return np.einsum('nij,nj->ni', np.linalg.pinv(A), H), m[:, 0]


def trecho(z, e, piso, de, ritmo, n, fim, rumo, braco=None, semente=0):
    N, q = [str(x) for x in z['pecas']], float(z['qps']); K = np.clip(round(de * q) + ritmo * np.arange(n), 0, len(z['mundo']) - 1); M0, M, P, A = z['mundo'][K].astype(float), z['mundo'][K].astype(float).copy(), z['ponta'].astype(float), z['apoio'].astype(bool); c = N.index('corpo')
    # o chão de onde veio, por pata: o nível onde ela pisa; no ar, de uma pisada para a outra
    t = np.arange(len(P)); G, XY = np.zeros(P.shape[:2]), np.zeros(P.shape[:2] + (2,))
    for i in range(8):
        k = np.flatnonzero(np.diff(np.r_[0, A[:, i].astype(int), 0])); T, V = [], []
        for a, f in zip(k[::2], k[1::2]): v = np.median(P[a:f, i], 0); T += [a, f - 1]; V += [v, v]
        V = np.array(V); G[:, i] = np.interp(t, T, V[:, 2]); XY[:, i] = np.stack([np.interp(t, T, V[:, j]) for j in (0, 1)], 1)
    G, XY, P, A = G[K], XY[K], P[K], A[K]
    g = np.radians(rumo - float(np.mean(z['corpo'][K, 5]))); R = np.array([[np.cos(g), -np.sin(g)], [np.sin(g), np.cos(g)]]); leva = lambda X: (X - M0[-1, c, :2, 3]) @ R.T + np.array(fim, float)
    pisa = leva(XY); H = np.asarray(piso(pisa[..., 0], pisa[..., 1]), float) - .0022
    a0, m0 = plano8(XY, G); a1, m1 = plano8(pisa, H); liso = lambda v: ps.gauss(v, .07 * ps.DT * 30.); a0, a1 = liso(a0), liso(a1); R3 = np.eye(3); R3[:2, :2] = R
    for k in range(n):
        p = M0[k, c, :3, 3]; x = leva(p[None, :2])[0]; z0 = a0[k, 0] + a0[k, 1:] @ (p[:2] - m0[k]); z1 = a1[k, 0] + a1[k, 1:] @ (x - m1[k]); s0 = R @ a0[k, 1:]; dx, dy = a1[k, 1:] - s0; M[k, c, :3, :3] = ps.giro(np.array([1., 0, 0]), np.arctan(dy)) @ ps.giro(np.array([0, 1., 0]), -np.arctan(dx)) @ R3 @ M0[k, c, :3, :3]; M[k, c, :3, 3] = np.r_[x, p[2] - z0 + z1]
    leva_ = M[:, c] @ np.linalg.inv(M0[:, c]); 
    for i in range(len(N)):
        if i != c: M[:, i] = leva_ @ M0[:, i]                                # braço, olho: presos ao casco como estavam
    alvo = np.concatenate([leva(P[..., :2].reshape(-1, 2)).reshape(n, 8, 2), (P[..., 2] - G + H)[..., None]], -1); pior = 0
    for i, p in enumerate(ps.PATAS):
        nomes = [f'pata_{p}_{x}' for x in rt.PARTES]; ponta = np.array(e.p[nomes[-1]]['ponta'], float); cad = ps.Cadeia(e, nomes, ponta); th = rt.juntas(e, M0, N, nomes); x = np.einsum('nji,nj->ni', M[:, c, :3, :3], alvo[:, i] - M[:, c, :3, 3]); novo, er = cad.resolve(x, th, firme=.35, th0=th, voltas=60); rt.poe(e, M, N, np.arange(n), cad, novo, f'pata_{p}')
        W = M[:, N.index(nomes[-1])]; alvo[:, i] = W[:, :3, :3] @ (ponta - np.array(e.p[nomes[-1]]['pivo'], float)) + W[:, :3, 3]; pior = max(pior, float(er.max()))
    for l, pose in (braco or {}).items():                                    # a pose sai do motor, com o bicho parado, e fica presa ao casco, com um balanço pequeno e atrasado da passada
        m = ps.anda(dict(nome='x', chao='plano', qps=30, dur=.2, afunda=.0022, inicio=(0., 0.), rumo=0., pinca={l: pose}), e, lambda x, y, t=0.: np.zeros(np.broadcast(x, y).shape)); Mp, Np = m['mundo'].astype(float), [str(x) for x in m['pecas']]
        nomes = [f'pinca_{l}_{x}' for x in ps.LUGAR]; th = np.repeat(rt.juntas(e, Mp[3:4], Np, nomes), n, 0); dd = np.repeat(rt.juntas(e, Mp[3:4], Np, [f'pinca_{l}_dedo'], nomes[-1]), n, 0); arfa = z['corpo'][K, 4].astype(float); b = ps.gauss(arfa - arfa.mean(), .10 * ps.DT * 30.); th[:, 1] += np.radians(.35) * np.clip(b, -4, 4)
        rt.poe(e, M, N, np.arange(n), ps.Cadeia(e, nomes, ps.pega(e, l)), th, f'pinca_{l}', {f'pinca_{l}_dedo': dd})
    print('trecho de %.1f a %.1f s, erro da ponta %.2f mm, anda %.0f mm' % (K[0] / q, K[-1] / q, 1000 * pior, 1000 * np.linalg.norm(M[-1, c, :2, 3] - M[0, c, :2, 3])))
    o = [i for i, x in enumerate(N) if x != 'provisao']; corpo = z['corpo'][K].copy(); corpo[:, :3] = M[:, c, :3, 3]; corpo[:, 5] += np.degrees(g)
    return dict(qps=30., pecas=np.array([N[i] for i in o]), mundo=M[:, o].astype(np.float32), ponta=alvo.astype(np.float32), apoio=A, corpo=corpo.astype(np.float32), carga=z['carga'][K], peso=z['peso'][K], recolhe=z['recolhe'][K], mira=z['mira'][K], info=z['info'])
