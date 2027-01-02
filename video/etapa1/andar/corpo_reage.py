"""python3 corpo_reage.py <andar_cenaA_v24f.npz> <pasta do chao.py> <esqueleto.json> <saida.npz>: v25 = v24f com o CORPO respondendo à força, sem rodar o motor.
As pinças ficam no mesmo caminho do mundo (de 7,2 s ao fim, iguais; antes, só acompanham o desvio do casco) e a trouxa também, fora o balanço dela até 8,2 s.
Mudam: casco, patas (o apoio fica onde estava, fora os passos novos da lista PASSOS), juntas do braço, olhos e o balanço da trouxa no ar"""
import json
import sys
import numpy as np
import passos as ps
import retoque as rt
from passos import Trilha, suave, gauss, giro, unit, LADO

# gestos: hora em que a mão crava e solta; lado da mão; força
PUXA = [(11.38, 12.25, 'D', 1.), (12.72, 13.48, 'E', .95), (14.04, 14.47, 'E', .75)]
ALISA = [(14.98, 15.30, 'D', 1.), (15.65, 15.92, 'D', .9), (16.28, 16.60, 'E', 1.)]
# passos novos: pata, sai, dura, desvio (m, no mundo), altura; o desvio vale até a próxima passada daquela pata, que o desfaz
PASSOS = [('D4', 12.37, .20, (-.009, .006), .013), ('E3', 14.50, .20, (.009, .005), .013), ('E3', 17.50, .20, (-.006, -.004), .009)]
MAIOR = [('D3', 12.18, (-.007, .003)), ('D2', 13.77, (-.006, .004))]                    # passadas que já existiam e agora pisam mais longe, para firmar
GIRA = [('D4', 1.06, 1.34), ('D4', 1.66, 1.90), ('D4', 4.43, 4.74), ('D4', 5.96, 6.24), ('E4', 1.22, 1.46), ('D1', 6.30, 6.63)]      # giravam de 32 a 41 graus num quadro


VOLTAS = 34


def casco(t):
    """desvio do casco: x, y, z (m) e rola, arfa, gira (graus). rola > 0 deita para o lado D; arfa > 0 ergue a cara"""
    c = Trilha(np.zeros(6))
    # freada: a D1 cravou em 5,77; o casco ainda vem e desce em cima dela, que dobra; depois ela devolve
    c.vai(5.72, .42, [-.0040, 0, -.0052, 5.5, -1.5, 0])
    c.vai(6.20, .34, [-.0020, 0, -.0030, 2.0, -.5, 0])
    c.vai(6.56, .40, [.0015, 0, .0010, -1.6, .8, 0])
    c.vai(6.96, .50, np.zeros(6))
    for a, b, l, f in PUXA:                                                 # a mão crava, a areia segura: o casco deita para o lado contrário e afunda nas patas de lá; alivia quando a areia anda; solta
        s = LADO[l]
        c.vai(a - .05, .27, f * np.array([-s * .0030, .0035, -.0042, s * 6.5, 1.5, 0]))
        c.vai(a + .24, b - a - .26, f * np.array([-s * .0025, .0025, -.0032, s * 4.8, 1.0, 0]))
        c.vai(b + .00, .26, f * np.array([s * .0008, -.0008, .0016, -s * 1.0, -.4, 0]), 'larga')
        c.vai(b + .26, .22, np.zeros(6))
    for a, b, l, f in ALISA:                                                # aperta para baixo: o peso vai em cima da mão
        s = LADO[l]
        c.vai(a - .12, .20, f * np.array([s * .0012, -.0020, -.0036, -s * 2.0, -2.0, 0]))
        c.vai(b - .02, .24, np.zeros(6))
    # fim: tira o peso da D4 (ela se ajeita em 17,07), solta o ar e sobe; a E3 se acomoda em 17,5; assenta e para
    c.vai(16.80, .24, [.0015, .0005, .0010, -3.0, .5, 0])
    c.vai(17.16, .42, [0, .0010, .0062, .4, 3.8, 0])
    c.vai(17.62, .80, [0, .0008, .0044, 0, 2.8, 0])
    return c(t)


def olhar(t, z):
    """olhos com intenção: graus para a frente e para fora de cada olho, e quanto se recolhe. Direção do olhar: L > 0 = para o lado E do bicho"""
    m = {l: Trilha((3., 0.)) for l in 'ED'}; r = {l: Trilha(0.) for l in 'ED'}

    def olha(h, frente, lado, antes='E', junto=.07, dur=.10):
        for l in 'ED': m[l].vai(h + (0 if l == antes else junto), dur, (max(-3., frente + (0 if l == antes else -2.)), lado * LADO[l]))
    # andando: a cova, a trouxa, a cova; cada olhada é um salto e uma espera
    olha(.55, 10., -9., 'D'); olha(1.35, 0., 4., 'E'); olha(2.20, 14., 9., 'E'); olha(2.85, 2., -10., 'D'); olha(3.75, 10., -8., 'E'); olha(4.60, -2., 0., 'D')
    # chegou: levanta os olhos na freada, acha o buraco, confere a borda com a mão D, e desce com a trouxa
    olha(5.75, -3., -5., 'D'); olha(6.70, 20., 0., 'E', .10); olha(7.16, 15., -9., 'D'); olha(7.48, 7., 11., 'E')
    for l in 'ED': m[l].vai(7.72, .80, (20., 2. * LADO[l]), 'suave')
    olha(8.64, 22., 0., 'E', .09); olha(9.50, 13., 7., 'D', .10); olha(9.98, 3., 3., 'E', .10); olha(10.55, 9., -8., 'D')
    # trabalhando: ficam na mão que trabalha, com ela voltam; um vigia entre uma puxada e outra
    olha(11.24, 20., -8., 'D'); m['D'].vai(11.55, .70, (17., -1.)); m['E'].vai(11.60, .70, (16., 1.)); m['E'].vai(12.27, .09, (1., 5.)); olha(12.54, 20., 9., 'E'); m['E'].vai(12.85, .62, (17., 1.)); m['D'].vai(12.90, .62, (16., 0.))
    olha(13.88, 20., 7., 'E'); m['D'].vai(14.50, .09, (2., 6.)); olha(14.80, 20., -8., 'D'); olha(15.46, 16., -2., 'E'); olha(16.08, 20., 8., 'E'); olha(16.74, 17., 0., 'D')
    # acabou: confere em volta, um lado, o outro, e descansa
    olha(17.30, -3., -12., 'D', .09, .12); olha(17.86, -3., 12., 'E', .09, .12); olha(18.42, 1., 0., 'E', .08, .14)
    for l, h, d, q in RECOLHE: r[l].vai(h, .12, q); r[l].vai(h + d, .22, 0.)
    return m, r


RECOLHE = [('E', 9.26, .62, .30), ('D', 7.22, .30, .22), ('D', 12.30, .30, .22), ('E', 13.52, .30, .22)]       # a pinça passa perto: o olho daquele lado se encolhe e volta


def faz(arq, chao_dir, esq, saida, qual=None):
    sys.path.insert(0, chao_dir)
    import chao
    chao.usa('A'); z, e = rt.abre(arq), ps.Esqueleto(esq); N, q = [str(n) for n in z['pecas']], float(z['qps']); M = z['mundo']; M0 = M.copy(); n = len(M); t, K = np.arange(n) / q, np.arange(n); cor, nomes = N.index('corpo'), list(e.nomes)
    # ---- casco novo
    th = {l: rt.juntas(e, M0, N, [f'pinca_{l}_{x}' for x in ps.LUGAR]) for l in 'ED'}; dedo = {l: rt.juntas(e, M0, N, [f'pinca_{l}_dedo'], f'pinca_{l}_palma') for l in 'ED'}
    cad = {l: ps.Cadeia(e, [f'pinca_{l}_{x}' for x in ps.LUGAR], ps.pega(e, l)) for l in 'ED'}; D = casco(t); vale = np.ones(n); solta = 1 - suave((t - 6.6) / .55)
    C0 = z['corpo'].astype(float)

    def poe_casco(D):
        C = C0.copy(); C[:, :3] += D[:, :3]; C[:, 3:] += D[:, 3:]; r = np.radians(C[:, 3:]); W = np.zeros((n, 4, 4)); W[:, 3, 3] = 1; W[:, :3, 3] = C[:, :3]
        W[:, :3, :3] = giro((0, 0, 1), r[:, 2]) @ giro((0, 1, 0), -r[:, 0]) @ giro((1, 0, 0), -r[:, 1]); return C, W

    def alvo_mao(l, W, D):
        """onde a mão tem de estar: do lado E (a da trouxa) no mundo, só acompanhando o casco de lado até 7,15 s; a D, até lá, vai presa ao casco"""
        h = N.index(f'pinca_{l}_palma'); H = M0[:, h].copy(); H[:, :2, 3] += D[:, :2] * solta[:, None]
        if l == 'D':
            import cena
            V = W @ np.linalg.inv(M0[:, cor]) @ M0[:, h]; H[:, :3, :3] = cena.gira_ate(H[:, :3, :3], V[:, :3, :3], solta); H[:, :3, 3] = M0[:, h, :3, 3] + (V[:, :3, 3] - M0[:, h, :3, 3]) * solta[:, None]
        return H

    def bracos(W, D, th0, prende=False, voltas=20):
        """as seis juntas que põem a mão no alvo. Erro em mm e, com prende=False, os ângulos podem passar do batente (para medir quanto)"""
        sai, er, jac = {}, {}, {}
        for l in 'ED':
            H = alvo_mao(l, W, D); c, x = cad[l], th0[l].copy(); piv = np.array(e.p[f'pinca_{l}_palma']['pivo'], float)
            R1, T1 = np.einsum('nji,njk->nik', W[:, :3, :3], H[:, :3, :3]), np.einsum('nji,nj->ni', W[:, :3, :3], H[:, :3, 3] - W[:, :3, 3])
            for _ in range(voltas):
                R, T, A, Q = c.fk(x); o = np.einsum('nij,j->ni', R, piv) + T; E = R1 @ np.swapaxes(R, 1, 2); w = .5 * np.stack([E[:, 2, 1] - E[:, 1, 2], E[:, 0, 2] - E[:, 2, 0], E[:, 1, 0] - E[:, 0, 1]], 1)
                J = np.concatenate([np.cross(A, o[:, None] - Q), A * .05], 2); r_ = np.c_[T1 - o, w * .05]; G = J @ np.swapaxes(J, 1, 2) + 1e-8 * np.eye(6)
                x = x + np.clip(np.linalg.solve(G, np.einsum('nij,nj->ni', J, r_)[..., None])[..., 0], -.1, .1)
                if prende: x = np.clip(x, c.lo, c.hi)
            R, T, _, _ = c.fk(x); o = np.einsum('nij,j->ni', R, piv) + T; er[l] = 1000 * np.linalg.norm(T1 - o, axis=1) + 50 * np.linalg.norm(R1 - R, axis=(1, 2)) / 1.414; sai[l] = x
        return sai, er
    # com a mão presa no mundo, o braço no batente não deixa o casco ir para qualquer lado: acha, na cena inteira de uma vez, o desvio liso mais perto do pedido em que as doze juntas cabem
    UN, FORCA = np.array([.001, .001, .001, 1., 1., 1.]), np.array([1 / 2., 1 / 3., 1 / 1.5, 1 / 1.5, 1 / 3., 1 / 4.])       # unidades (mm, grau) e quanto cada um é exigido
    Dq = D / UN; X = Dq * 0; ok = (np.abs(Dq).max(1) > 1e-3); L2 = np.zeros((n, n)); L2[K[1:-1], K[1:-1]] = -2; L2[K[1:-1], K[1:-1] - 1] = 1; L2[K[1:-1], K[1:-1] + 1] = 1; S2 = L2.T @ L2 * 1.2
    base, cur = poe_casco(X * UN)[1], th
    bom = (X.copy(), {l: th[l].copy() for l in 'ED'}); inteiro = Dq.copy(); vigor = np.ones(n); melhor = (99.,)
    for volta in range(VOLTAS):
        Dq = inteiro * min(1., (volta + 1) / 12.) * vigor[:, None]; W = poe_casco(X * UN)[1]; cur, er = bracos(W, X * UN, cur); mal = (np.maximum(er['E'], er['D']) > .15)        # o pedido cresce aos poucos; onde o braço se perdeu, volta ao último lugar bom e pede menos ali
        for l in 'ED': mal |= (np.abs(np.degrees(cur[l] - bom[1][l])) > 14).any(1)
        if mal.any():
            r_ = np.max(np.stack([mal[np.clip(K + d, 0, n - 1)] for d in range(-4, 5)]), 0); w_ = gauss(r_.astype(float), .05 * ps.DT * q)[:, None]; X = X + (bom[0] * .9 - X) * np.clip(w_ * 1.5, 0, 1); vigor = vigor * (1 - .12 * w_[:, 0]); cur = {l: np.where(r_[:, None], bom[1][l], cur[l]) for l in 'ED'}; W = poe_casco(X * UN)[1]; cur, er = bracos(W, X * UN, cur)
        ja = np.maximum(er['E'], er['D']) < .15; bom = (np.where(ja[:, None], X, bom[0]), {l: np.where(ja[:, None], cur[l], bom[1][l]) for l in 'ED'}); H_ = np.zeros((n * 6, n * 6)); g_ = np.zeros(n * 6); passa = 0.
        for c_ in range(6):
            ii = K * 6 + c_; H_[np.ix_(ii, ii)] += S2 + np.diag(np.full(n, FORCA[c_] ** 2) + (~ok) * 1e4); g_[ii] += FORCA[c_] ** 2 * (Dq[:, c_] - X[:, c_]) - (~ok) * 1e4 * X[:, c_] - S2 @ X[:, c_]
        Jd = {l: np.zeros((n, 6, 6)) for l in 'ED'}
        for c_ in range(6):
            Y = X.copy(); Y[:, c_] += .25; W1 = poe_casco(Y * UN)[1]; s1, _ = bracos(W1, Y * UN, cur, voltas=3)
            for l in 'ED': Jd[l][:, :, c_] = np.degrees(s1[l] - cur[l]) / .25
        for l in 'ED':
            lo, hi = np.degrees(cad[l].lo), np.degrees(cad[l].hi); x0 = np.degrees(th[l]); x = np.degrees(cur[l]); lo, hi = np.minimum(lo + .6, x0), np.maximum(hi - .6, x0)
            f = np.maximum(0, x - hi) - np.maximum(0, lo - x); f = f * ok[:, None]; passa = max(passa, np.abs(f).max()); v = (np.abs(f) > 0) | (np.abs(x - np.clip(x, lo + .6, hi - .6)) > 0); v &= ok[:, None]
            # a junta perto do batente entra como mola de um lado só
            k_ = np.where(np.abs(f) > 0, 1 / .12 ** 2, 1 / 2. ** 2 * v); Jl = np.clip(Jd[l], -8, 8)
            for m in np.flatnonzero(v.any(1)):
                H_[m * 6:m * 6 + 6, m * 6:m * 6 + 6] += Jl[m].T @ (k_[m][:, None] * Jl[m]); g_[m * 6:m * 6 + 6] -= Jl[m].T @ (k_[m] * f[m])
        if volta > 12 and passa < melhor[0]: melhor = (passa, X.copy(), {l: cur[l].copy() for l in 'ED'})
        u_ = np.flatnonzero(np.repeat(ok, 6)); d = np.zeros(n * 6); d[u_] = np.linalg.solve(H_[np.ix_(u_, u_)], g_[u_]); X = X + np.clip(d.reshape(n, 6), -.6, .6)
        print('volta', volta, 'perdidos', int(mal.sum()), 'passa do batente ate %.2f graus; erro da mao E %.2f D %.2f mm; passo %.2f' % (passa, er['E'].max(), er['D'].max(), np.abs(d).max()), flush=True)
        if volta > 13 and passa < .25 and np.abs(d).max() < .1: break
    _, X, cur = melhor; print('ficou a volta em que a junta passa no maximo %.2f graus' % melhor[0]); D = X * UN; C, W = poe_casco(D); sai, er = bracos(W, D, cur, True, 30)
    for a, b in [(5.7, 7.)] + [(x[0], x[1]) for x in PUXA + ALISA] + [(16.8, 19.)]:
        k = slice(round(a * q), round(b * q) + 1); j = [np.abs(inteiro[k, c_]).argmax() for c_ in range(6)]; print('%.2f a %.2f s, pedido e dado (mm, graus):' % (a, b), ' '.join('%s %.1f>%.1f' % (x, inteiro[k, c_][j[c_]], X[k, c_][j[c_]]) for c_, x in enumerate(('x', 'y', 'z', 'rola', 'arfa', 'gira'))), '| erro da mao %.2f %.2f' % (er['E'][k].max(), er['D'][k].max()))
    dx = D * vale[:, None]; M[:, cor] = W; z['corpo'][:] = C; A_ = {}
    for l in 'ED': A_.update(cad[l].solta(sai[l])); A_[f'pinca_{l}_dedo'] = dedo[l]
    # ---- patas: a ponta fica onde estava, fora os passos novos
    P = z['ponta'].astype(float).copy(); ap = z['apoio'].astype(bool); alt = lambda x, y, h: float(chao.altura(x, y, h))
    novas = []
    def muda(pata, a, dur, d, alto):
        i = ps.PATAS.index(pata); u = np.clip((t - a) / dur, 0, 1); no_ar = np.flatnonzero(~ap[:, i] & (t > a + dur + .05)); d = np.array(d); k0 = int(round((a + dur) * q)); fim = no_ar[0] if len(no_ar) else n
        pos = no_ar[:np.flatnonzero(np.diff(np.r_[no_ar, 10 ** 6]) > 1)[0] + 1] if len(no_ar) else []; w = suave(np.clip((u - .18) / .64, 0, 1))
        if len(pos): w = w * (1 - suave(np.clip((K - pos[0] + 1) / (len(pos) + 1.), 0, 1)))
        x0 = P[int(round((a - .02) * q)), i].copy(); dz = alt(*(x0[:2] + d), a) - alt(*x0[:2], a); P[:, i, :2] += w[:, None] * d; P[:, i, 2] += w * dz
        if alto:
            P[:, i, 2] += alto * (u ** .7 * (1 - u) ** 1.05 / (.4 ** .7 * .6 ** 1.05)); ap[(u > .02) & (u < .99), i] = False; novas.append((i, a, a + dur, fim / q if fim < n else 99., *(x0[:2] + d), x0[2] + dz))
        return dz
    for pata, h, d in MAIOR:                                                 # a passada que já existia cai mais longe
        i = ps.PATAS.index(pata); v = np.flatnonzero(~ap[:, i] & (np.abs(t - h) < .2)); muda(pata, t[v[0]] - 1 / q, (len(v) + 1) / q, d, 0.)
    for x in PASSOS: muda(*x)
    velho = np.abs(P - z['ponta']).max(2) > 1e-7; mexe = np.abs(dx).max(1) > 1e-6
    for i, p in enumerate(ps.PATAS):
        k = np.flatnonzero(mexe | velho[:, i]); nm = [f'pata_{p}_{x}' for x in rt.PARTES]; ponta = np.array(e.p[nm[-1]]['ponta'], float); c = ps.Cadeia(e, nm, ponta); ref = rt.juntas(e, M0[k], N, nm)
        if ps.FAIXA: c.bom = np.radians(np.array([l for x in nm for l in ps.FAIXA[x]], float)).T; c.bom = np.stack([np.minimum(c.bom[0], ref.min(0)), np.maximum(c.bom[1], ref.max(0))])
        al = np.einsum('nji,nj->ni', W[k, :3, :3], P[k, i] - W[k, :3, 3]); x, er_ = c.resolve(al, ref, firme=.5, th0=ref, voltas=60); rt.poe(e, M, N, k, c, x, f'pata_{p}')
        print(p, 'erro da ponta %.2f mm em %.2f s' % (1000 * er_.max(), t[k[er_.argmax()]]), end='; ')
    print()
    for a in ps.PATAS:
        W_ = M[:, N.index(f'pata_{a}_dactilo')]; pc = e.p[f'pata_{a}_dactilo']; z['ponta'][:, ps.PATAS.index(a)] = W_[:, :3, :3] @ (np.array(pc['ponta'], float) - np.array(pc['pivo'], float)) + W_[:, :3, 3]
    z['apoio'][:] = ap; z['carga'] *= ap; z['peso'] *= ap; L = z['pisadas'].tolist()
    for i, a, b, f, x, y, h in novas:
        for l in L:
            if int(l[0]) == i and l[1] < a < l[2]: l[2] = a
        L.append([i, b, f, x, y, h])
    z['pisadas'] = np.array(sorted(L, key=lambda l: (l[0], l[1])), np.float32)
    # ---- olhos, e o resto do que vai preso ao casco
    class A: pass
    a = A(); a.e, a.t, a.gira, a.Rc = e, t, C[:, 5], W[:, :3, :3]; ro = ps.Rosto(a); m, r = olhar(t, z)
    ro.mira, ro.recolhe = m, r; ang = ro.ang(K); ang = {k: v for k, v in ang.items() if k.startswith('olho')}; A_.update(ang); z['mira'] = np.stack([m[l](t) for l in 'ED'], 1).astype(np.float32); z['recolhe'] = np.stack([np.clip(r[l](t), 0, 1) for l in 'ED'], 1).astype(np.float32)
    Mn = e.mundo(W, A_); Mv = e.mundo(M0[:, cor], {})
    for j, x in enumerate(nomes):
        if 'pinca' in x or 'olho' in x: M[:, N.index(x)] = Mn[:, j]
        elif 'pata' not in x and x != 'corpo':                                # boca, antenas, abdome: seguem o casco como estavam
            M[:, N.index(x)] = W @ np.linalg.inv(M0[:, cor]) @ M0[:, N.index(x)]
    # ---- trouxa: o mesmo pêndulo, mais pesado e mais manso, até 8,2 s
    o, h = N.index('provisao'), N.index('pinca_E_palma'); rel = np.einsum('nji,njk->nik', M0[:, h, :3, :3], M0[:, o, :3, :3]); w = 1 - suave((t - 7.55) / .60)
    def macio(R, s):
        g = np.exp(-.5 * (np.arange(-12, 13) / (s * q)) ** 2); g /= g.sum(); S = sum(x * R[np.clip(K + d, 0, n - 1)] for d, x in zip(range(-12, 13), g)); U, _, V = np.linalg.svd(S); return U @ V
    Rm = macio(M0[:, o, :3, :3], .10); R_ = giro_entre(M0[:, o, :3, :3], Rm, w); peg = np.einsum('nji,nj->ni', M0[:, h, :3, :3], M0[:, o, :3, 3] - M0[:, h, :3, 3])
    M[:, o, :3, :3] = R_; M[:, o, :3, 3] = np.where((t < 7.2)[:, None], np.einsum('nij,nj->ni', M[:, h, :3, :3], peg) + M[:, h, :3, 3], M0[:, o, :3, 3])
    ergue_trouxa(M[:, o], t, q, chao)
    for x in GIRA: rt.espalha(z, e, *x)
    z['contato'] = np.stack([(lambda W, o: W[:, :3, :3] @ (ps.mao(e, l)[4] - o) + W[:, :3, 3])(M[:, N.index(f'pinca_{l}_palma')], np.array(e.p[f'pinca_{l}_palma']['pivo'], float)) for l in 'ED'], 1).astype(np.float32)
    I = json.loads(str(z['info'])); I['eventos'] = sorted([v for v in I['eventos']] + [dict(o='passo', pata=p, t=a, encosta=round(a + d, 3)) for p, a, d, _, _ in PASSOS], key=lambda v: v['t']); z['info'] = np.array(json.dumps(I))
    # ---- a regra: de 7,2 s ao fim as pinças e a trouxa não mudam
    F = np.load(__file__.rsplit('/', 1)[0] + '/formas.npz') if '/' in __file__ else np.load('formas.npz'); dif = {}
    for x in [f'pinca_{l}_{y}' for l in 'ED' for y in ('palma', 'dedo')] + ['provisao']:
        v = F['P_' + x].astype(float)[::20] - np.array(e.p[x]['pivo']) if x != 'provisao' else np.array(I['objetos']['provisao']['bolas'])[:, :3]; k0 = round((7.2 if x != 'provisao' else 8.2) * q); f = lambda M: np.einsum('nij,kj->nki', M[k0:, N.index(x), :3, :3], v) + M[k0:, N.index(x), None, :3, 3]
        dif[x] = round(float(1000 * np.linalg.norm(f(M) - f(M0), axis=2).max()), 3)
    print('caminho no mundo contra a v24f, mm (pincas desde 7,2 s; trouxa desde 8,2 s):', dif); rt.grava(saida, z)


def ergue_trouxa(T, t, q, chao, folga=.0020):
    """sem o balanço ela passava rente à areia em alguns instantes: onde faltar folga andando, a ponta solta sobe um nada"""
    import cena, trouxa
    V = trouxa.monta()[0][::7]; n, K, F = len(t), np.arange(len(t)), int(6.6 * q); ergueu = np.zeros(n)
    for volta in range(5):
        livre = np.ones(n); d_ = np.einsum('nij,j->ni', T[:, :3, :3], V.mean(0))
        for k in range(F): X = V @ T[k, :3, :3].T + T[k, :3, 3]; livre[k] = (X[:, 2] - chao.altura(X[:, 0], X[:, 1], 0., parada=True)).min()
        if livre.min() > folga * .8: break
        pede = np.maximum(0, folga - livre) / .030; pede = gauss(np.max(np.stack([pede[np.clip(K + d, 0, n - 1)] for d in range(-4, 5)]), 0), .05 * ps.DT * q); ergueu += pede
        T[:, :3, :3] = cena.gira_em(unit(np.cross(d_, [0, 0, 1.])), pede) @ T[:, :3, :3]
    print('trouxa acima da areia, andando: minimo %.1f mm em %.2f s; ergueu ate %.1f graus' % (1000 * livre.min(), t[livre.argmin()], np.degrees(ergueu).max()))


def giro_entre(A, B, w):
    import cena
    return cena.gira_ate(A, B, w)


if __name__ == '__main__':
    faz(*sys.argv[1:5])
