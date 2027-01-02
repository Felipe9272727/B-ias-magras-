"""Onde a mão alcança com conforto: python3 conforto.py <esqueleto.json> <pasta do chao.py> <lado> <hora> [passo mm]
Com o casco e as patas de verdade naquela hora, põe o meio da beira da pinça em cada ponto de uma grade, 2,5 mm dentro da areia e com os dedos 12,5 graus para baixo, e procura em todas as viradas da mão
(fi = para onde os dedos apontam: 0 = para a frente, 90 = para dentro; tomba = o alto da mão para trás). Só vale junta a mais de 6 graus do batente, sem entrar em casca, olho ou pata.
Por ponto: melhor folga de junta, e o fi que dá a face mais de frente para o rumo que se pedir"""
import sys
import numpy as np
sys.path.insert(0, sys.argv[2])
import chao, planos, passos as ps, gesto as G
esqj, lado, hora, passo = sys.argv[1], sys.argv[3], float(sys.argv[4]), float(sys.argv[5] if len(sys.argv) > 5 else 10) / 1000
p = planos.plano('cenaA'); chao.usa('A'); e = ps.Esqueleto(esqj); A, p = ps.monta_cena(p, e, chao.altura, chao.afunda(30.))
k = np.array([A.i(hora - .1), A.i(hora), A.i(hora + .1)]); ps.patas_ang(A, k); R0, p0 = A.Rc[k[1]], A.pos[k[1]]; sg = ps.LADO[lado]
cad = ps.Cadeia(e, [f'pinca_{lado}_{x}' for x in ps.LUGAR], ps.pega(e, lado)); _, u0, w0, _, beira = ps.mao(e, lado); F = ps.formas()
fecha = ps.giro(ps.unit(e.p[f'pinca_{lado}_dedo']['eixos'][0]), ps.dedo_ang(e, lado, 4.))[0]; pd = np.array(e.p[f'pinca_{lado}_dedo']['pivo'], float)
Qm = np.vstack([F[f'Q_pinca_{lado}_palma'], (F[f'Q_pinca_{lado}_dedo'] - pd) @ fecha.T + pd]).astype(float)[::3]; Qc, Qb = F[f'Q_pinca_{lado}_carpo'].astype(float)[::3], F[f'Q_pinca_{lado}_mero'].astype(float)[::3]
campo, canto, pc = F['campo'].astype(float) / 1000, F['campo_canto'], float(F['campo_passo'])
olhos = [(np.array(e.p[f'olho_{m}']['pivo'], float), np.array(e.p[f'olho_{m}']['ponta'], float)) for m in 'ED']
pernas = [(A.osso[lado + q][1, i], A.osso[lado + q][1, i + 1], r) for q in '12' for i, r in ((0, .0070), (1, .0062), (2, .0042))]
lo, hi, D = cad.lo, cad.hi, len(cad.lo); I = np.arange(D); ncarpo, nmero = cad.corte[f'pinca_{lado}_palma'], cad.corte[f'pinca_{lado}_carpo']


def parcial(th, n):
    """gira só as n primeiras juntas: onde ficam as peças antes do punho"""
    R, X = np.repeat(np.eye(3)[None], len(th), 0), np.zeros((len(th), 3))
    for d in range(n):
        nm, ax, pv = cad.dof[d][:3] if len(cad.dof[d]) > 2 else (None, *cad.dof[d]); g = ps.giro(ax, th[:, d]); X = X + np.einsum('nij,j->ni', R, pv) - np.einsum('nij,njk,k->ni', R, g, pv); R = R @ g
    return R, X


def solve(al, U, W, th, voltas=45):
    for v in range(voltas):
        R, T, We, Q = cad.fk(th); x = R @ beira + T; J = np.cross(We, x[:, None] - Q); r = al - x; r = r * np.minimum(1, .03 / np.maximum(np.linalg.norm(r, axis=1), 1e-9))[:, None]; w2 = 1 / 3e-4 ** 2
        H = w2 * J @ J.transpose(0, 2, 1); g = w2 * np.einsum('ndi,ni->nd', J, r); u = R @ u0; Ku = np.cross(We, u[:, None])
        for a0, q, f in ((u0, U, .25), (w0, W, .35)):
            a = R @ a0; K = np.cross(We, a[:, None]); H = H + K @ K.transpose(0, 2, 1) / f ** 2; g = g + np.einsum('ndi,ni->nd', K, q - a) / f ** 2
        jc = Ku @ R0[2]; c = u @ R0[2] - CAI; H = H + jc[:, :, None] * jc[:, None, :] / .02 ** 2; g = g - jc * c[:, None] / .02 ** 2
        mg = np.radians(8); so, fa = np.maximum(0, th - hi + mg), np.maximum(0, lo + mg - th); H[:, I, I] += .5 + 2000. * ((so + fa) > 0); g = g + 2000. * (fa - so)
        d = np.linalg.solve(H, g[..., None])[..., 0]; d *= np.minimum(1, .4 / np.maximum(np.abs(d).max(1), 1e-9))[:, None]; th = np.clip(th + d, lo, hi)
    return th


CAI = -np.sin(np.radians(G.CAI)); rg = np.random.default_rng(3)
XS, YS = np.arange(0, .1001, passo), np.arange(-.05, .0451, passo); FI, INC = np.radians(np.arange(-20, 111, 14.)), np.radians([-35., -12., 12., 35.]); NR = 5
print('mão', lado, 'hora', hora, 'casco', (1000 * p0).round().tolist(), 'giro %.0f' % A.gira[k[1]], 'rola %.0f arfa %.0f' % (A.rola[k[1]], A.arfa[k[1]]), flush=True)
for y in YS:
    al, U, W, qual = [], [], [], []
    for ix, x in enumerate(XS):
        P = np.array([sg * x, y, float(chao.sem_cova(sg * x, y)) - .0025]); a = R0.T @ (P - p0)
        for f in FI:
            n = np.array([-np.cos(f) * sg, np.sin(f), 0.])                     # para onde a face empurra
            for i in INC:
                u = np.array([-np.sin(f) * sg, -np.cos(f), 0.]) * np.cos(np.radians(G.CAI)) + [0, 0, CAI]; w = ps.unit(np.array([0, 0, np.cos(i)]) - n * np.sin(i)); w = ps.unit(w - (w @ u) * u); al.append(a), U.append(R0.T @ u), W.append(R0.T @ w), qual.append(ix)
    al, U, W, qual = (np.repeat(np.array(v), NR, 0) for v in (al, U, W, qual)); th = solve(al, U, W, rg.uniform(lo, hi, (len(al), D)) * .85)
    R, T, _, _ = cad.fk(th); er = np.linalg.norm(R @ beira + T - al, axis=1); um, wm = (R @ u0) @ R0.T, (R @ w0) @ R0.T; folga = np.degrees(np.minimum(th - lo, hi - th)).min(1)
    ok = (er < .0012) & (folga > 5.5) & (np.abs(np.degrees(np.arcsin(np.clip(um[:, 2], -1, 1))) + G.CAI) < 3.); J = np.flatnonzero(ok); bate = np.zeros(len(th))
    if len(J):
        Rc, Tc = parcial(th[J], ncarpo); Rm, Tm = parcial(th[J], nmero)
        for Q, Ra, Ta, cs in ((Qm, R[J], T[J], .0015), (Qc, Rc, Tc, .0005), (Qb, Rm, Tm, -1.)):
            P = np.einsum('nij,mj->nmi', Ra, Q) + Ta[:, None]; fundo = np.zeros(len(J))
            for a, b, r in [(o[0], o[1], .0080) for o in olhos] + pernas:
                ab = b - a; s = np.clip((P - a) @ ab / (ab @ ab), 0, 1); fundo = np.maximum(fundo, r - np.linalg.norm(P - a - s[..., None] * ab, axis=2).min(1))
            i = np.round(np.clip((P - canto) / pc, 0, np.array(campo.shape) - 1)).astype(int); fundo = np.maximum(fundo, (cs - campo[i[..., 0], i[..., 1], i[..., 2]]).max(1)); M = P @ R0.T + p0; fundo = np.maximum(fundo, (np.asarray(chao.sem_cova(M[..., 0], M[..., 1])) - M[..., 2]).max(1) - .0055)
            bate[J] = np.maximum(bate[J], fundo)
    bom = ok & (bate < .0012); fi = np.degrees(np.arctan2(-um[:, 0] * sg, -um[:, 1])); S = []
    for ix in range(len(XS)):
        m = bom & (qual == ix); S.append('   -     ' if not m.any() else '%3.0f:%3.0f/%2.0f' % (fi[m].min(), fi[m].max(), folga[m].max()))
    print('y %4.0f | ' % (1000 * y) + ' | '.join(S), flush=True)
print('x:     ' + '   '.join('%6.0f   ' % (1000 * x) for x in XS), '\nem cada casa: fi menor : fi maior / melhor folga de junta; - = não chega com conforto')
