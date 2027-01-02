"""Conserto local num npz já pronto, sem rodar o motor: espalha a passada de uma pata que gira depressa demais e ajusta as juntas de um braço numa janela curta. Nada fora da janela muda"""
import numpy as np
import passos as ps
PARTES = ('coxa', 'mero', 'carpo', 'propodo', 'dactilo')


def juntas(e, M, N, pecas, pai='corpo'):
    """ângulos (n x juntas) de uma fila de peças, tirados das matrizes do mundo"""
    R, A = lambda n: M[:, N.index(n), :3, :3], []
    for n in pecas:
        p = e.p[n]; Q = np.einsum('nji,njk->nik', R(pai), R(n)); ax = [ps.unit(np.array(a, float)) for a in p['eixos']]; lim = np.radians(p['limites'])
        G = np.stack([x.ravel() for x in np.meshgrid(*[np.linspace(a - .1, b + .1, 41) for a, b in lim], indexing='ij')], 1)
        faz = lambda th: ps.giro(ax[0], th[:, 0]) if len(ax) == 1 else ps.giro(ax[0], th[:, 0]) @ ps.giro(ax[1], th[:, 1])
        S, r = faz(G).reshape(len(G), 9), []
        for q in Q:
            th = G[np.abs(S - q.ravel()).sum(1).argmin()][None]
            for _ in range(8):
                f0 = faz(th).ravel() - q.ravel(); J = np.stack([(faz(th + 1e-5 * np.eye(len(ax))[i]).ravel() - q.ravel() - f0) / 1e-5 for i in range(len(ax))], 1)
                th = th - np.linalg.lstsq(J, f0, rcond=None)[0][None]
            r.append(th[0])
        A.append(np.array(r)); pai = n
    return np.hstack(A)


def poe(e, M, N, K, cad, th, grupo, extra=None):
    """escreve em M, nos quadros K, as peças do grupo (pata_E4, pinca_E) com os ângulos th"""
    ang = cad.solta(th); ang.update(extra or {})
    W, nomes = e.mundo(M[K, N.index('corpo')], ang), list(e.nomes)
    for i, n in enumerate(nomes):
        if grupo in n: M[K, N.index(n)] = W[:, i]


def giros(M, N, pecas, s):
    """maior giro de peça (graus) entre um quadro e s quadros antes, no referencial do casco"""
    C = M[:, N.index('corpo'), :3, :3]; r = np.zeros(len(M))
    for n in pecas:
        R = np.einsum('nji,njk->nik', C, M[:, N.index(n), :3, :3]); r[s:] = np.maximum(r[s:], np.degrees(np.arccos(np.clip((np.einsum('nij,nij->n', R[s:], R[:-s]) - 1) / 2, -1, 1))))
    return r


def espalha(z, e, pata, a, b, sobe=.22):
    """de a até b (s) a pata faz o mesmo caminho, com o giro repartido por igual: sai um pouco antes, chega um pouco depois. Os lugares de apoio não mudam"""
    N, q, M = [str(n) for n in z['pecas']], float(z['qps']), z['mundo']; nomes = [f'pata_{pata}_{x}' for x in PARTES]; i = ps.PATAS.index(pata)
    K = np.arange(round(a * q), round(b * q) + 1); ponta = np.array(e.p[nomes[-1]]['ponta'], float); cad = ps.Cadeia(e, nomes, ponta); th = juntas(e, M[K], N, nomes)
    fino = np.linspace(0, len(K) - 1, (len(K) - 1) * 10 + 1); x = np.arange(len(K)); pega = lambda V, u: np.stack([np.interp(u, x, v) for v in V.T], 1)
    g = giros(M[K], N, nomes, 1); S = np.cumsum(g + .02 * g.max()); S = S - S[0]
    u = np.linspace(0, 1, len(K)); vel = ps.suave(u / sobe) * ps.suave((1 - u) / sobe); w = np.r_[0, np.cumsum((vel[1:] + vel[:-1]) / 2)]; tau = np.interp(w / w[-1] * S[-1], S, x)
    X, ref = pega(z['ponta'][K, i].astype(float), tau), pega(th, tau); C = M[K, N.index('corpo')]; alvo = np.einsum('nji,nj->ni', C[:, :3, :3], X - C[:, :3, 3])
    novo, er = cad.resolve(alvo, ref, firme=.35, th0=ref, voltas=60)
    poe(e, M, N, K, cad, novo, f'pata_{pata}'); W = M[K, N.index(nomes[-1])]
    z['ponta'][K, i] = W[:, :3, :3] @ (ponta - np.array(e.p[nomes[-1]]['pivo'], float)) + W[:, :3, 3]; ap = z['apoio'][K, i].copy(); z['apoio'][K, i] = ap[np.floor(tau).astype(int)] & ap[np.ceil(tau).astype(int)]        # já saindo do chão não conta como apoio
    for c in ('carga', 'peso'): z[c][K, i] = z[c][K, i] * z['apoio'][K, i]
    solo = np.flatnonzero(~z['apoio'][K, i].astype(bool)); ar = K[solo[0]] / q, (K[solo[-1]] + 1) / q                # a pegada sai e chega na hora nova
    for l in z['pisadas']:
        if int(l[0]) == i and a < l[2] < b: l[2] = ar[0]
        if int(l[0]) == i and a < l[1] < b: l[1] = ar[1]
    print('no ar de %.3f a %.3f s' % ar, end='; ')
    print(f'{pata} {a:.2f}-{b:.2f} s: giro por quadro de 30 agora ate %.0f graus; erro da ponta %.2f mm' % (giros(M[K], N, nomes, max(1, round(q / 30))).max(), 1000 * er.max()))


def desvia(z, e, lado, a, m0, m1, b, graus):
    """soma graus às seis juntas do braço, entrando de a até m0 e saindo de m1 até b"""
    N, q, M = [str(n) for n in z['pecas']], float(z['qps']), z['mundo']; nomes = [f'pinca_{lado}_{x}' for x in ps.LUGAR]; K = np.arange(round(a * q), round(b * q) + 1); t = K / q
    cad = ps.Cadeia(e, nomes, ps.pega(e, lado)); th = juntas(e, M[K], N, nomes); d = juntas(e, M[K], N, [f'pinca_{lado}_dedo'], nomes[-1])
    w = ps.suave((t - a) / (m0 - a)) * ps.suave((b - t) / (b - m1)); novo = np.clip(th + w[:, None] * np.radians(graus), cad.lo, cad.hi)
    poe(e, M, N, K, cad, novo, f'pinca_{lado}', {f'pinca_{lado}_dedo': d})


def abre(arq):
    f = np.load(arq); return {k: f[k].astype(float) if k in ('mundo',) else f[k].copy() for k in f.files}


def grava(arq, z):
    np.savez_compressed(arq, **{k: v.astype(np.float32) if k == 'mundo' else v for k, v in z.items()})
