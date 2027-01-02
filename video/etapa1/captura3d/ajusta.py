"""Ajuste por modelo: dos pontos marcados na imagem para o bicho em 3D.
    python3 ajusta.py <trecho.json do 2D> <saida.npz> [elevações em graus, separadas por vírgula] [focos em pontos]
Um esqueleto de caranguejo com ossos do tamanho do animal filmado (iguais no trecho todo), corpo solto por quadro, ângulos com limite e câmera simples.
O que puxa o ajuste: distância na imagem, pata apoiada que não sai do lugar, chão plano, movimento sem tranco (mas a pata no ar pode ser rápida) e limite de junta.
Passos: 1 câmera pelos pontos fixos da areia; 2 pose do casco pelos quatro cantos; 3 cada pata de muitos começos diferentes, e a sequência mais coerente
deles; 4 tudo junto, todos os quadros de uma vez. Começa de várias câmeras e fica com a que explica melhor a imagem."""
import json, sys, time
from multiprocessing import Pool
import numpy as np
from scipy.linalg import solve_triangular
import bicho as B
from bicho import NV, NG, NP, NEUTRO, FOLGA, LIM, PAT, PIN, LADO

r_ = np.radians


# ------------------------------------------------------------ contas pequenas
def macio(r, s):
    """resto que satura: erro grande (ponto trocado) para de puxar"""
    return r / np.sqrt(1 + (r / s) ** 2)


def lm(fun, x, voltas=20, lam=1e-2):
    """Levenberg-Marquardt em lote; fun(x (..., D)) -> restos (..., R)"""
    D, r = x.shape[-1], fun(x)
    c = (r ** 2).sum(-1)
    l = np.full(np.shape(c), lam)
    for _ in range(voltas):
        J = np.stack([(fun(x + 1e-6 * np.eye(D)[d]) - r) / 1e-6 for d in range(D)], -1)
        A = np.swapaxes(J, -1, -2) @ J
        M = A + (l[..., None] * (np.einsum('...dd->...d', A) + 1e-6))[..., None] * np.eye(D)
        xn = x - np.linalg.solve(M, np.einsum('...rd,...r->...d', J, r)[..., None])[..., 0]
        rn = fun(xn)
        cn = (rn ** 2).sum(-1)
        ok = cn < c
        x, r, c = np.where(ok[..., None], xn, x), np.where(ok[..., None], rn, r), np.where(ok, cn, c)
        l = np.clip(np.where(ok, l * .3, l * 6), 1e-9, 1e7)
    return x, c


def caminho(no, liga):
    """a fila de escolhas mais barata: no (N, S) custo de cada escolha; liga(t) -> (S, S) custo de passar de t para t + 1"""
    N, S = no.shape
    v, de = no[0].copy(), np.zeros((N, S), int)
    for t in range(1, N):
        m = v[:, None] + liga(t - 1)
        de[t] = m.argmin(0)
        v = m.min(0) + no[t]
    k = np.zeros(N, int)
    k[-1] = v.argmin()
    for t in range(N - 1, 0, -1):
        k[t - 1] = de[t, k[t]]
    return k


# ------------------------------------------------------------ 1. câmera pelos pontos fixos da areia
def segue_camera(D, g):
    F, n, tela = D['chao'], D['n'], D['tela']
    c, XY = np.zeros((n, 6)), np.full((len(F), 2), np.nan)
    for t in range(n):
        ve = np.isfinite(F[:, t, 0]) if len(F) else np.zeros(0, bool)
        sei = ve & np.isfinite(XY[:, 0])
        if t:
            c[t] = c[t - 1]
            if sei.sum() >= 4:
                X, a = np.c_[XY[sei], np.zeros(sei.sum())], c[t - 1]
                fun = lambda x: np.concatenate([macio((B.projeta(X, x, g, tela) - F[sei, t]).reshape(x.shape[:-1] + (-1,)) / 2, 6), (x - a) / np.array([.15] * 3 + [.05] * 3)], -1)
                c[t] = lm(fun, c[t - 1], 12)[0]
        novo = ve & ~sei
        if novo.any():
            XY[novo] = B.no_chao(F[novo, t], c[t], g, tela)
    return c, XY


# ------------------------------------------------------------ 2. pose do casco
def acha_corpo(D, g, c):
    n, tela, K = D['n'], D['tela'], 16
    I = list(range(9)) + list(range(9, 49, 5))                     # casco, olhos e as oito ancas
    C0 = B.local(B.q_neutro(1), g)[0, I]
    w = D['p'][:, I] * np.array([1, 1, 1, 1, .8, .8, .2, .8, .2] + [.6] * 8)
    UV = D['uv'][:, I]
    tudo = np.where((w > .02).any(1)[:, None], (UV * w[..., None]).sum(1) / np.maximum(w.sum(1), 1e-9)[:, None], np.nan)
    for k in range(2):                                            # quadro sem casco à vista: começa do vizinho
        ok = np.isfinite(tudo[:, k])
        tudo[:, k] = np.interp(np.arange(n), np.flatnonzero(ok), tudo[ok, k])
    p = B.no_chao(tudo[:, None], c, g, tela, .5)[:, 0]
    x = np.zeros((n, K, 6))
    x[..., :2], x[..., 2], x[..., 4], x[..., 5] = p[:, None], .5, r_(14), np.arange(K) * 2 * np.pi / K

    def fun(x):
        X = np.einsum('...ij,pj->...pi', B.corpo_R(x[..., 3], x[..., 4], x[..., 5]), C0) + x[..., None, :3]
        uv = B.projeta(X, c[:, None], g, tela)
        r = macio((uv - UV[:, None]) * w[:, None, :, None] / 5, 12)
        return np.concatenate([r.reshape(r.shape[:2] + (-1,)), (x[..., 2:3] - .5) / .12, x[..., 3:4] / r_(10), (x[..., 4:5] - r_(14)) / r_(12)], -1)
    x, cu = lm(fun, x, 30)

    def liga(t):
        d = x[t + 1][None] - x[t][:, None]
        d[..., 5] = (d[..., 5] + np.pi) % (2 * np.pi) - np.pi
        return np.minimum(((d / np.array([.15, .15, .06, r_(6), r_(6), r_(9)])) ** 2).sum(-1), 60)
    k = caminho(cu, liga)
    x = x[np.arange(n), k]
    x[:, 5] = np.unwrap(x[:, 5])
    return x, cu[np.arange(n), k]


# ------------------------------------------------------------ 3. patas e pinças, cada uma de muitos começos
def acha_patas(D, g, c, corpo, S=26, semente=5, perto=None):
    n, tela, rg = D['n'], D['tela'], np.random.default_rng(semente)
    R, pos = B.corpo_R(corpo[:, 3], corpo[:, 4], corpo[:, 5])[:, None, None], corpo[:, None, None, None, :3]
    N0, H = np.tile(NEUTRO, (2, 1)), np.tile(g[12:24].reshape(4, 3), (2, 1))
    L = np.exp(g[24:56]).reshape(8, 4)
    lo, hi = np.tile(LIM[:, 0], (8, 1)), np.tile(LIM[:, 1], (8, 1))
    lo[:, 0], hi[:, 0] = lo[:, 0] + N0[:, 0], hi[:, 0] + N0[:, 0]
    x = np.zeros((n, 8, S, 8))
    x[..., :7] = np.clip(N0[:, None] + FOLGA * np.where(np.arange(S)[:, None] > 0, rg.normal(0, 1., (n, 8, S, 7)), 0), lo[:, None], hi[:, None])
    if perto is not None:                                          # segunda vez: a pose de agora também concorre, e a escala do osso já é conhecida
        x[:, :, 1, :7] = perto
    fe = .15 if perto is None else .03
    uv, w, ap = D['uv'][:, 9:49].reshape(n, 8, 1, 5, 2), D['p'][:, 9:49].reshape(n, 8, 1, 5, 1), D['apoio'][:, :, None]

    def mundo(x):
        P = B.pata(x[..., :7], H[:, None], (L[:, None] * np.exp(x[..., 7:])))
        P = P * np.stack([LADO, 1 + 0 * LADO, 1 + 0 * LADO], -1)[:, None, None]
        return np.einsum('...ij,...pj->...pi', R, P) + pos

    def fun(x):
        X = mundo(x)
        z = X[..., 2]
        a = macio((B.projeta(X, c[:, None, None], g, tela) - uv) * w / 4, 9).reshape(x.shape[:-1] + (-1,))
        b = np.concatenate([.6 * (x[..., :7] - N0[:, None]) / FOLGA, x[..., 7:] / fe], -1)
        l = np.concatenate([np.maximum(0, x[..., :7] - hi[:, None]), np.maximum(0, lo[:, None] - x[..., :7])], -1) / r_(3)
        ch = np.where(ap == 1, z[..., 4] / .04, np.minimum(0, z[..., 4] + .01) / .02)[..., None]
        return np.concatenate([a, b, l, ch, np.minimum(0, z[..., 1:4] - .03) / .03], -1)
    x, cu = lm(fun, x, 26)
    tip = mundo(x)[..., 4, :2]
    passo, ang, esc = r_(np.array([11., 8, 16, 20, 10, 12, 4])), np.zeros((n, 8, 7)), np.zeros(8)
    for l in range(8):
        def liga(t):
            e = np.minimum((((x[t + 1, l][None, :, :7] - x[t, l][:, None, :7]) / passo) ** 2).sum(-1), 16)
            if D['apoio'][t, l] == 1 and D['apoio'][t + 1, l] == 1:
                e = e + np.minimum(((tip[t + 1, l][None] - tip[t, l][:, None]) ** 2).sum(-1) / .05 ** 2, 16)
            return e + np.abs(x[t + 1, l][None, :, 7] - x[t, l][:, None, 7]) / .1
        k = caminho(cu[:, l], liga)
        ang[:, l], esc[l] = x[np.arange(n), l, k, :7], np.median(x[np.arange(n), l, k, 7])
    return ang, esc


def acha_pincas(D, g, c, corpo, S=24, semente=9, perto=None):
    n, tela, rg = D['n'], D['tela'], np.random.default_rng(semente)
    R, pos, sai = B.corpo_R(corpo[:, 3], corpo[:, 4], corpo[:, 5])[:, None], corpo[:, None, None, :3], np.zeros((n, 2, 8))
    for l, s in enumerate((1., -1.)):
        G, uv, w = g[59 + 6 * l:65 + 6 * l], D['uv'][:, None, 49 + 5 * l:54 + 5 * l], D['p'][:, None, 49 + 5 * l:54 + 5 * l, None]
        x = np.zeros((n, S, 8))
        x[:, 1:] = rg.normal(0, .5, (n, S - 1, 8))
        x[..., 7] = -.2
        if perto is not None:
            x[:, 1] = perto[:, l]

        def fun(x):
            P = B.pinca(x, g[56:59], G) * np.array([s, 1, 1])
            X = np.einsum('...ij,...pj->...pi', R, P) + pos
            a = macio((B.projeta(X, c[:, None], g, tela) - uv) * w / 5, 9).reshape(x.shape[:-1] + (-1,))
            return np.concatenate([a, .8 * x[..., :7] / .7, (x[..., 7:] + .2) / .3, np.minimum(0, X[..., 2]) / .03], -1)
        x, cu = lm(fun, x, 24)
        k = caminho(cu, lambda t: np.minimum((((x[t + 1][None] - x[t][:, None]) / .2) ** 2).sum(-1), 16))
        sai[:, l] = x[np.arange(n), k]
    return sai


# ------------------------------------------------------------ 4. tudo junto
def coluna(E, B_):
    """resolve A x = B_ com A em blocos: E = (diagonais (K, m, m), de baixo (K - 1, m, m))"""
    Dg, Ab = E
    K, Ls, Cs, Y, C = len(Dg), [], [], B_.copy(), None
    for k in range(K):
        M = Dg[k] if C is None else Dg[k] - C @ C.T
        if C is not None:
            Y[k] = Y[k] - C @ Y[k - 1]
        L = np.linalg.cholesky(M)
        Y[k] = solve_triangular(L, Y[k], lower=True, check_finite=False)
        C = solve_triangular(L, Ab[k].T, lower=True, check_finite=False).T if k < K - 1 else None
        Ls.append(L)
        Cs.append(C)
    for k in range(K - 1, -1, -1):
        if k < K - 1:
            Y[k] = Y[k] - Cs[k].T @ Y[k + 1]
        Y[k] = solve_triangular(Ls[k], Y[k], lower=True, trans='T', check_finite=False)
    return Y


class Junto:
    """custo e derivadas do trecho inteiro. Variáveis: q (N, NV), g (NG), P (pisadas, 3), XY (pontos da areia, 2)"""
    def __init__(s, D, g0, g, q, XY):
        s.D, s.N, s.g0, s.g, s.q = D, D['n'], g0.copy(), g.copy(), q.copy()
        fica = np.isfinite(XY[:, 0]) & (np.isfinite(D['chao'][:, :, 0]).sum(1) >= 3) if len(XY) else np.zeros(0, bool)
        s.XY, s.F = XY[fica], D['chao'][fica].transpose(1, 0, 2)                    # N, G, 2
        s.fica, s.XYc = fica, XY.copy()
        s.Fw = np.isfinite(s.F[..., 0]).astype(float)
        s.F = np.nan_to_num(s.F)
        s.pis, s.trechos = -np.ones((s.N, 8), int), []
        for l in range(8):
            a = np.flatnonzero(np.diff(np.r_[0, (D['apoio'][:, l] == 1).astype(int), 0]))
            for i, j in zip(a[::2], a[1::2]):
                s.pis[i + (i > 0 and j - i > 3):j - (j < s.N and j - i > 3), l] = len(s.trechos)
                s.trechos.append((l, i, j))
        tp = s.sai(q, g)[1]
        s.P = np.array([np.r_[np.median(tp[i:j, l, :2], 0), 0.] for l, i, j in s.trechos]).reshape(-1, 3)
        k25 = (25. / D['fps']) ** 2
        # quanto cada número pode acelerar em um quadro (a 25 por segundo); a cauda é larga: golpe passa
        sv = np.zeros(NV)
        sv[:12] = [.02, .02, .02, .02, .02, .02, .035, .035, .014, r_(2.5), r_(2.5), r_(3)]
        sv[12:68] = np.tile(r_(np.array([9., 5, 12, 15, 7, 10, 2.5])), 8)
        sv[68:84], sv[84:] = np.tile(r_(np.array([6., 6, 7, 7, 8, 8, 8, 6])), 2), r_(4)
        s.sv = sv * k25
        # o casco não muda de altura nem de inclinação depressa: quanto cada uma pode andar por quadro
        s.sp = np.array([.015, r_(1.2), r_(1.2)]) * 25. / D['fps']
        # pose de descanso, puxão fraco (vale pelo trecho, não por quadro)
        s.q0, s.sq = B.q_neutro(1)[0], np.full(NV, 1e3)
        s.sq[3:6], s.sq[8:11] = 1.5, [.2, r_(12), r_(15)]
        s.sq[12:68], s.sq[68:84], s.sq[84:] = np.tile(FOLGA * 1.2, 8), np.tile([.8] * 7 + [.3], 2), r_(25)
        # altura e inclinação do casco: palpite fraco, valendo uma vez pelo trecho; o que segura é mudar devagar (sp). Pata que sumiu da imagem volta para perto do descanso em vez de inventar
        s.q0[8], s.q0[9], s.q0[10] = .55, 0, r_(18)
        s.sq[8:11] = [.12, r_(8), r_(12)]
        s.kq = np.full((s.N, NV), min(1., 12. / s.N))
        # pata que não aparece: a ponta fica perto do chão (confiança baixa do mesmo jeito)
        s.some = np.stack([np.clip(1 - D['w'][:, 11 + 5 * l:14 + 5 * l].sum(1) / .9, 0, 1) for l in range(8)], 1) * (s.pis < 0)
        for l in range(8):
            s.kq[:, PAT(l):PAT(l) + 7] += np.clip(1 - D['w'][:, 10 + 5 * l:14 + 5 * l].sum(1) / 1.2, 0, 1)[:, None]
        s.lo, s.hi = np.full(NV, -1e9), np.full(NV, 1e9)
        for l in range(8):
            s.lo[PAT(l):PAT(l) + 7], s.hi[PAT(l):PAT(l) + 7] = LIM[:, 0], LIM[:, 1]
            s.lo[PAT(l)] += NEUTRO[l % 4, 0]
            s.hi[PAT(l)] += NEUTRO[l % 4, 0]
        s.sg = np.zeros(NG)
        s.sg[:12] = [r_(14), r_(6), .45, 2., .06, .06, .08, .06, .06, .06, .06, .3]
        s.sg[12:24], s.sg[24:56], s.sg[56:59], s.sg[59:71] = D['cru'].get('folga_ancas', .08), D['cru'].get('folga_ossos', .30), .07, .35
        if D['cru'].get('folga_forma'):
            s.sg[4:8] = D['cru']['folga_forma']
        s.fase = dict(px=4., corte=10., pe=.05, igual=.03, corte_pe=6.)

    @property
    def XYt(s):
        XY = s.XYc.copy()
        XY[s.fica] = s.XY
        return XY

    def sai(s, q, g):
        X = B.mundo(q, g)
        return B.projeta(X, q[:, :6], g, s.D['tela']), X[:, 13:49:5]

    def areia(s, c, g, XY):
        return B.projeta(np.concatenate([XY, 0 * XY[:, :1]], -1)[None], c, g, s.D['tela'])

    def restos(s, q, g, P, XY):
        f, uv, tp = s.fase, *s.sai(q, g)
        a = (uv - s.D['uv']) * (s.D['p'] / f['px'])[..., None]
        b = (s.areia(q[:, :6], g, XY) - s.F) * (s.Fw / 1.5)[..., None] if len(XY) else np.zeros((s.N, 0, 2))
        pe = np.where((s.pis >= 0)[..., None], tp - P[np.maximum(s.pis, 0)] if len(P) else 0 * tp, 0) / f['pe']
        fu = np.where(s.pis < 0, np.minimum(0, tp[..., 2] + .01), 0) / .01
        ac = (q[2:] - 2 * q[1:-1] + q[:-2]) / s.sv
        so = s.some * (tp[..., 2] - .03) / .10
        return a, b, pe, fu, ac, so

    def custo(s, q, g, P, XY, partes=False):
        a, b, pe, fu, ac, so = s.restos(q, g, P, XY)
        f = s.fase
        gm = lambda r2, c: r2 / (1 + r2 / c ** 2)
        T = dict(imagem=gm((a ** 2).sum(-1), f['corte']).sum(), areia=gm((b ** 2).sum(-1), 5.).sum(), pisada=gm((pe ** 2).sum(-1), f['corte_pe']).sum(), fundo=(fu ** 2).sum(), some=(so ** 2).sum(),
                 tranco=9 * np.log1p(ac ** 2 / 9).sum(), descanso=(s.kq * ((q - s.q0) / s.sq) ** 2).sum(),
                 limite=((np.maximum(0, q - s.hi) + np.maximum(0, s.lo - q)) ** 2).sum() / r_(2) ** 2, forma=(((g - s.g0) / s.sg) ** 2).sum(),
                 igual=((g[24:40] - g[40:56]) ** 2).sum() / f['igual'] ** 2, plano=(P[:, 2] ** 2).sum() / .015 ** 2, passo=((np.diff(q[:, 8:11], axis=0) / s.sp) ** 2).sum(), comeco=((q[0, :6] / 1e-3) ** 2).sum())
        return T if partes else sum(T.values())

    def derivadas(s, q, g):
        N, h = s.N, 1e-6
        uv0, tp0 = s.sai(q, g)
        JF, JG, TF, TG = np.zeros((N, NP, 2, NV)), np.zeros((N, NP, 2, NG)), np.zeros((N, 8, 3, NV)), np.zeros((N, 8, 3, NG))

        def mexe(cq=(), cg=()):
            q1, g1 = q, g
            if len(cq):
                q1 = q.copy()
                q1[:, cq] += h
            if len(cg):
                g1 = g.copy()
                g1[list(cg)] += h
            a, b = s.sai(q1, g1)
            return (a - uv0) / h, (b - tp0) / h
        for k in range(12):
            JF[..., k], TF[..., k] = mexe([k])
        for k in range(7):
            a, b = mexe([PAT(l) + k for l in range(8)])
            for l in range(8):
                JF[:, 9 + 5 * l:14 + 5 * l, :, PAT(l) + k], TF[:, l, :, PAT(l) + k] = a[:, 9 + 5 * l:14 + 5 * l], b[:, l]
        for k in range(8):
            a, _ = mexe([PIN(0) + k, PIN(1) + k])
            for c in range(2):
                JF[:, 49 + 5 * c:54 + 5 * c, :, PIN(c) + k] = a[:, 49 + 5 * c:54 + 5 * c]
        for k in range(2):
            a, _ = mexe([84 + k, 86 + k])
            for c in range(2):
                JF[:, 6 + 2 * c, :, 84 + 2 * c + k] = a[:, 6 + 2 * c]
        for k in list(range(12)) + [56, 57, 58]:
            JG[..., k], TG[..., k] = mexe((), [k])
        for k in range(3):
            a, b = mexe((), [12 + 3 * i + k for i in range(4)])
            for l in range(8):
                i = 12 + 3 * (l % 4) + k
                JG[:, 9 + 5 * l:14 + 5 * l, :, i], TG[:, l, :, i] = a[:, 9 + 5 * l:14 + 5 * l], b[:, l]
        for k in range(4):
            a, b = mexe((), [24 + 4 * l + k for l in range(8)])
            for l in range(8):
                i = 24 + 4 * l + k
                JG[:, 9 + 5 * l:14 + 5 * l, :, i], TG[:, l, :, i] = a[:, 9 + 5 * l:14 + 5 * l], b[:, l]
        for k in range(6):
            a, _ = mexe((), [59 + k, 65 + k])
            for c in range(2):
                JG[:, 49 + 5 * c:54 + 5 * c, :, 59 + 6 * c + k] = a[:, 49 + 5 * c:54 + 5 * c]
        return JF, JG, TF, TG

    def equacoes(s, q, g, P, XY):
        """matriz e lado direito: blocos por quadro, borda (o que vale para o trecho) e canto"""
        N, f, nP, nX = s.N, s.fase, len(P), len(XY)
        nb = NG + 3 * nP + 2 * nX
        a, b, pe, fu, ac, so = s.restos(q, g, P, XY)
        JF, JG, TF, TG = s.derivadas(q, g)
        H, Bo, C, gf, gb = np.zeros((N, NV, NV)), np.zeros((N, NV, nb)), np.zeros((nb, nb)), np.zeros((N, NV)), np.zeros(nb)
        peso = lambda r, c: 1 / (1 + (r ** 2).sum(-1) / c ** 2)                  # raiz do peso de quem satura
        # pontos do bicho
        k = (peso(a, f['corte']) * s.D['p'] / f['px'])[..., None]
        F, G, R = (JF * k[..., None]).reshape(N, -1, NV), (JG * k[..., None]).reshape(N, -1, NG), (a * peso(a, f['corte'])[..., None]).reshape(N, -1)
        Ft = F.transpose(0, 2, 1)
        H += Ft @ F
        Bo[:, :, :NG] += Ft @ G
        C[:NG, :NG] += np.einsum('nri,nrj->ij', G, G, optimize=True)
        gf += (Ft @ R[..., None])[..., 0]
        gb[:NG] += np.einsum('nri,nr->i', G, R)
        # areia parada
        if nX:
            h, c0, u0 = 1e-6, q[:, :6], s.areia(q[:, :6], g, XY)
            k = (peso(b, 5.) * s.Fw / 1.5)[..., None]
            Jc = np.stack([(s.areia(c0 + h * np.eye(6)[d], g, XY) - u0) / h for d in range(6)], -1) * k[..., None]
            Jg = np.stack([(s.areia(c0, g + h * np.eye(NG)[d], XY) - u0) / h for d in range(4)], -1) * k[..., None]
            Jx = np.stack([(s.areia(c0, g, XY + h * np.eye(2)[d]) - u0) / h for d in range(2)], -1) * k[..., None]
            R, ix = b * peso(b, 5.)[..., None], NG + 3 * nP
            Fc, Fg = Jc.reshape(N, -1, 6), Jg.reshape(N, -1, 4)
            H[:, :6, :6] += Fc.transpose(0, 2, 1) @ Fc
            Bo[:, :6, :4] += Fc.transpose(0, 2, 1) @ Fg
            C[:4, :4] += np.einsum('nri,nrj->ij', Fg, Fg)
            gf[:, :6] += np.einsum('nri,nr->ni', Fc, R.reshape(N, -1))
            gb[:4] += np.einsum('nri,nr->i', Fg, R.reshape(N, -1))
            Bo[:, :6, ix:] += np.einsum('ngri,ngrj->nigj', Jc, Jx).reshape(N, 6, -1)
            m = np.einsum('ngri,ngrj->igj', Jg, Jx).reshape(4, -1)
            C[:4, ix:] += m
            C[ix:, :4] += m.T
            m = np.einsum('ngri,ngrj->gij', Jx, Jx)
            for e in range(nX):
                C[ix + 2 * e:ix + 2 * e + 2, ix + 2 * e:ix + 2 * e + 2] += m[e]
            gb[ix:] += np.einsum('ngri,ngr->gi', Jx, R).ravel()
        # pata apoiada
        k = peso(pe, f['corte_pe']) / f['pe']
        for t, l in zip(*np.nonzero(s.pis >= 0)):
            J, Jg, r, i = TF[t, l] * k[t, l], TG[t, l] * k[t, l], pe[t, l] * f['pe'] * k[t, l], NG + 3 * s.pis[t, l]
            H[t] += J.T @ J
            gf[t] += J.T @ r
            Bo[t, :, :NG] += J.T @ Jg
            Bo[t, :, i:i + 3] -= J.T * k[t, l]
            C[:NG, :NG] += Jg.T @ Jg
            C[:NG, i:i + 3] -= Jg.T * k[t, l]
            C[i:i + 3, :NG] -= Jg * k[t, l]
            C[range(i, i + 3), range(i, i + 3)] += k[t, l] ** 2
            gb[:NG] += Jg.T @ r
            gb[i:i + 3] -= r * k[t, l]
        # pata no ar não entra na areia
        for t, l in zip(*np.nonzero(fu < 0)):
            J, Jg = TF[t, l, 2] / .01, TG[t, l, 2] / .01
            H[t] += np.outer(J, J)
            gf[t] += J * fu[t, l]
            Bo[t, :, :NG] += np.outer(J, Jg)
            C[:NG, :NG] += np.outer(Jg, Jg)
            gb[:NG] += Jg * fu[t, l]
        for t, l in zip(*np.nonzero(s.some > 0)):
            J, Jg = TF[t, l, 2] * s.some[t, l] / .10, TG[t, l, 2] * s.some[t, l] / .10
            H[t] += np.outer(J, J)
            gf[t] += J * so[t, l]
            Bo[t, :, :NG] += np.outer(J, Jg)
            C[:NG, :NG] += np.outer(Jg, Jg)
            gb[:NG] += Jg * so[t, l]
        # o que só toca um número por vez
        I, dg = np.arange(NV), np.zeros((N, NV))
        w = 1 / (1 + ac ** 2 / 9) / s.sv ** 2
        r = ac * s.sv * w
        dg[:-2] += w
        dg[1:-1] += 4 * w
        dg[2:] += w
        gf[:-2] += r
        gf[1:-1] -= 2 * r
        gf[2:] += r
        o1, o2 = np.zeros((N, NV)), np.zeros((N, NV))                             # (t + 1, t) e (t + 2, t)
        o1[:-2] -= 2 * w
        o1[1:-1] -= 2 * w
        o2[:-2] += w
        dv = np.diff(q[:, 8:11], axis=0) / s.sp ** 2
        gf[1:, 8:11] += dv
        gf[:-1, 8:11] -= dv
        dg[1:, 8:11] += 1 / s.sp ** 2
        dg[:-1, 8:11] += 1 / s.sp ** 2
        o1[:-1, 8:11] -= 1 / s.sp ** 2
        dg += s.kq / s.sq ** 2
        gf += s.kq * (q - s.q0) / s.sq ** 2
        v = np.maximum(0, q - s.hi) - np.maximum(0, s.lo - q)
        dg += (v != 0) / r_(2) ** 2
        gf += v / r_(2) ** 2
        dg[0, :6] += 1e6
        gf[0, :6] += 1e6 * q[0, :6]
        H[:, I, I] += dg
        i = np.arange(NG)
        C[i, i] += 1 / s.sg ** 2
        gb[:NG] += (g - s.g0) / s.sg ** 2
        i, j, d = np.arange(24, 40), np.arange(40, 56), (g[24:40] - g[40:56]) / f['igual'] ** 2
        C[i, i] += 1 / f['igual'] ** 2
        C[j, j] += 1 / f['igual'] ** 2
        C[i, j] -= 1 / f['igual'] ** 2
        C[j, i] -= 1 / f['igual'] ** 2
        gb[24:40] += d
        gb[40:56] -= d
        if nP:
            i = NG + 3 * np.arange(nP) + 2
            C[i, i] += 1 / .015 ** 2
            gb[i] += P[:, 2] / .015 ** 2
        return H, o1, o2, Bo, C, gf, gb

    def anda(s, voltas, lam=1e-3, fala=True, **fase):
        s.fase.update(fase)
        q, g, P, XY = s.q, s.g, s.P, s.XY
        c, N, K = s.custo(q, g, P, XY), s.N, (s.N + 1) // 2
        pouco = 0
        for v in range(voltas):
            H, o1, o2, Bo, C, gf, gb = s.equacoes(q, g, P, XY)
            nb, I, ok = len(gb), np.arange(NV), False
            for tenta in range(7):
                Dg, Ab, RB = np.zeros((K, 2 * NV, 2 * NV)), np.zeros((max(K - 1, 0), 2 * NV, 2 * NV)), np.zeros((K, 2 * NV, nb + 1))
                h = H.copy()
                h[:, I, I] += lam * H[:, I, I] + 1e-6
                Dg[:, NV + I, NV + I] = 1.                                          # sobra quando o número de quadros é ímpar
                for t in range(N):
                    k, e = t // 2, NV * (t % 2)
                    Dg[k, e:e + NV, e:e + NV] = h[t]
                    RB[k, e:e + NV, 0], RB[k, e:e + NV, 1:] = gf[t], Bo[t]
                    if e == 0 and t + 1 < N:
                        Dg[k, NV + I, I] = Dg[k, I, NV + I] = o1[t]
                    if e and t + 1 < N:
                        Ab[k, I, NV + I] = o1[t]
                    if t + 2 < N:
                        Ab[k, e + I, e + I] = o2[t]
                try:
                    Y = coluna((Dg, Ab), RB)
                    y, M = Y[..., 0].reshape(-1), Y[..., 1:].reshape(-1, nb)
                    Bb = RB[..., 1:].reshape(-1, nb)
                    S = C + np.diag(lam * np.diag(C) + 1e-6) - Bb.T @ M
                    db = np.linalg.solve(S, Bb.T @ y - gb)
                except np.linalg.LinAlgError:
                    lam *= 10
                    continue
                dq = (-y - M @ db).reshape(-1, NV)[:N]
                e = min(1., .6 / max(1e-9, np.abs(dq[:, 9:]).max()), .5 / max(1e-9, np.abs(dq[:, 6:9]).max()), .35 / max(1e-9, np.abs(db[:NG]).max()))
                n = q + e * dq, g + e * db[:NG], P + e * db[NG:NG + 3 * len(P)].reshape(-1, 3), XY + e * db[NG + 3 * len(P):].reshape(-1, 2)
                cn = s.custo(*n)
                if np.isfinite(cn) and cn < c:
                    ok = True
                    break
                lam = min(lam * 6, 1e6)
            if not ok:
                break
            desce, c, (q, g, P, XY), lam = (c - cn) / c, cn, n, max(lam * .25, 1e-9)
            pouco = pouco + 1 if desce < 3e-5 else 0
            if pouco >= 3:
                break
        s.q, s.g, s.P, s.XY = q, g, P, XY
        if fala:
            T = s.custo(q, g, P, XY, True)
            print('   volta %d custo %.1f | %s | elev %.1f foco %.0f' % (v + 1, c, ' '.join('%s %.1f' % (k, x) for k, x in T.items()), np.degrees(g[0]), np.exp(g[2])), flush=True)
        return c


def refaz(D, J):
    """de posse da câmera e do casco já acertados, procura de novo cada pata e cada pinça de muitos começos; só troca o que melhora"""
    g, q = J.g.copy(), J.q.copy()
    ang, esc = acha_patas(D, g, q[:, :6], q[:, 6:12], semente=int(J.N + 31), perto=q[:, 12:68].reshape(-1, 8, 7))
    q[:, 12:68] = ang.reshape(J.N, -1)
    q[:, 68:84] = acha_pincas(D, g, q[:, :6], q[:, 6:12], semente=77, perto=q[:, 68:84].reshape(-1, 2, 8)).reshape(J.N, -1)
    n = Junto(D, J.g0, g, q, J.XYt)
    return n


def mede_ossos(D):
    o = np.log(np.array(D['cru']['ossos'], float))                # 4 patas x 4 ossos (vale para os dois lados) ou 8 x 4
    return (np.tile(o, (2, 1)) if len(o) == 4 else o).ravel()


def quente(ar):
    """recomeça de um ajuste pronto, com a medida nova dos ossos: a câmera é empurrada para cada lado e as patas são procuradas de novo"""
    D, v, k = ar
    t, q, g = time.time(), v['q'].copy(), v['g'].copy()
    g0 = B.g_inicial(40., 2600., tamanho(D))
    g0[24:56], g0[4:8] = mede_ossos(D), D['cru'].get('forma', g0[4:8])
    g0[12:24] = D['cru'].get('ancas', g0[12:24])
    g[24:56], g[4:8], g[12:24] = g0[24:56], g0[4:8], g0[12:24]
    g[0] += r_((0., 5., -5., 0.)[k])
    XY = v['XYt']
    if k:
        q[:, :6], XY = segue_camera(D, g)
        q[:, 6:12] = acha_corpo(D, g, q[:, :6])[0]
        q[:, 12:68] = acha_patas(D, g, q[:, :6], q[:, 6:12])[0].reshape(D['n'], -1)
    J = Junto(D, g0, g, q, XY)
    J.anda(14, 1e-2, False, px=5., corte=12., pe=.05, corte_pe=6.)
    for volta in range(1 + (k == 3)):
        J = refaz(D, J)
        J.anda(40, 1e-3, False, px=4., corte=8., pe=.02, corte_pe=12.)
    J = refaz(D, J)
    custo = J.anda(140, 1e-3, px=3., corte=6., pe=.006, corte_pe=20.)
    print('fim quente %d: custo %.1f, elev %.1f foco %.0f, %.0f s' % (k, custo, np.degrees(J.g[0]), np.exp(J.g[2]), time.time() - t), flush=True)
    return custo, k, 0, J.q, J.g, J.P, J.XY, J.pis, np.array(J.trechos).reshape(-1, 3), J.XYt


def um(ar):
    """um começo de câmera até o ponto em que dá para comparar com os outros"""
    D, elev, foco, lpx = ar
    t = time.time()
    g = B.g_inicial(elev, foco, lpx)
    if D['cru'].get('ossos'):                                     # proporção do animal medida fora daqui (4 patas x 4 ossos, em larguras de casco)
        g[24:56] = mede_ossos(D)
    if D['cru'].get('forma'):                                     # casco: meio comprimento, meia largura atrás, meio da frente (y, z)
        g[4:8] = D['cru']['forma']
    if D['cru'].get('ancas'):
        g[12:24] = D['cru']['ancas']
    g0 = g.copy()
    c, XY = segue_camera(D, g)
    corpo, _ = acha_corpo(D, g, c)
    ang, esc = acha_patas(D, g, c, corpo)
    esc = .5 * (esc[:4] + esc[4:])
    g[24:56] += np.repeat(np.tile(esc, 2), 4)
    q = B.q_neutro(D['n'])
    q[:, :6], q[:, 6:12], q[:, 12:68] = c, corpo, ang.reshape(D['n'], -1)
    q[:, 68:84] = acha_pincas(D, g, c, corpo).reshape(D['n'], -1)
    J = Junto(D, g0, g, q, XY)
    J.anda(14, 1e-2, False, px=5., corte=12., pe=.05, corte_pe=6.)
    J = refaz(D, J)
    c0 = J.anda(25, 1e-3, px=4., corte=8., pe=.02, corte_pe=6.)
    print('começo elev %.0f foco %.0f: custo %.1f, elev %.1f foco %.0f, %.0f s' % (elev, foco, c0, np.degrees(J.g[0]), np.exp(J.g[2]), time.time() - t), flush=True)
    return c0, elev, foco, J


def dois(ar):
    """até o fundo"""
    D, (_, elev, foco, J) = ar
    t = time.time()
    J = refaz(D, J)
    J.anda(40, 1e-3, px=4., corte=8., pe=.02, corte_pe=12.)
    J = refaz(D, J)
    custo = J.anda(140, 1e-3, px=3., corte=6., pe=.006, corte_pe=20.)
    print('fim elev %.0f foco %.0f: custo %.1f, elev %.1f foco %.0f, %.0f s' % (elev, foco, custo, np.degrees(J.g[0]), np.exp(J.g[2]), time.time() - t), flush=True)
    return custo, elev, foco, J.q, J.g, J.P, J.XY, J.pis, np.array(J.trechos).reshape(-1, 3), J.XYt


def tamanho(D):
    """largura do casco na imagem, em pontos"""
    a = np.linalg.norm(D['uv'][:, 0] - D['uv'][:, 1], axis=1)[(D['w'][:, 0] > .3) & (D['w'][:, 1] > .3)]
    b = np.linalg.norm(D['uv'][:, 2] - D['uv'][:, 3], axis=1)[(D['w'][:, 2] > .3) & (D['w'][:, 3] > .3)] / .68
    t = [np.percentile(x, 85) for x in (a, b) if len(x) >= 1]
    return float(max(t + [60.])) if t else float(D['cru'].get('largura_casco_px') or 400.)


def confianca(D, J_uv):
    """(N, 13): oito patas, pinça E, pinça D, olho E, olho D, casco. Zero no que não apareceu"""
    e = np.linalg.norm(J_uv - D['uv'], axis=-1) / tamanho(D)
    w = D['w'] * np.exp(-(e / .06) ** 2)
    G = [range(10 + 5 * l, 14 + 5 * l) for l in range(8)] + [range(49, 54), range(54, 59), (6,), (8,), range(0, 5)]
    return np.stack([w[:, list(i)].mean(1) for i in G], 1)


if __name__ == '__main__':
    D = B.le(sys.argv[1])
    antes = np.load(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[3] == 'de' else None
    elevs = [] if antes is not None else [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '28,40,55').split(',')]
    focos = [] if antes is not None else [float(x) for x in (sys.argv[4] if len(sys.argv) > 4 else '1900,3600').split(',')]
    L = tamanho(D)
    print('quadros', D['n'], 'casco na imagem', round(L), 'pontos; areia', len(D['chao']), 'pontos; apoio sabido em %.0f%%' % (100 * (D['apoio'] >= 0).mean()), flush=True)
    with Pool(4) as p:
        if antes is not None:
            v = {k: antes[k] for k in ('q', 'g', 'XYt')}
            r = sorted(p.map(quente, [(D, v, k) for k in range(4)], chunksize=1), key=lambda x: x[0])
        else:
            r = sorted(p.map(um, [(D, e, f, L) for e in elevs for f in focos], chunksize=1), key=lambda x: x[0])
            r = sorted(p.map(dois, [(D, x) for x in r[:4]], chunksize=1), key=lambda x: x[0])
    print('ordem:', [(round(x[0], 1), x[1], x[2], 'elev %.1f foco %.0f' % (np.degrees(x[4][0]), np.exp(x[4][2]))) for x in r])
    custo, _, _, q, g, P, XY, pis, tre, XYt = r[0]
    X = B.mundo(q, g)
    uv = B.projeta(X, q[:, :6], g, D['tela'])
    er = np.linalg.norm(uv - D['uv'], axis=-1)[D['w'] > .3] / L * 100
    print('erro na imagem, %% do casco: meio %.2f, 90%% abaixo de %.2f' % (np.median(er), np.percentile(er, 90)))
    np.savez_compressed(sys.argv[2], XYt=XYt, q=q, g=g, P=P, XY=XY, pis=pis, trechos=tre, uv=uv, X=X, local=B.local(q, g), conf=confianca(D, uv), fps=D['fps'], tela=D['tela'], L_px=L, custo=custo,
                        fonte=json.dumps({k: D['cru'].get(k) for k in ('video', 'autor', 'licenca', 't0', 't1')}))
