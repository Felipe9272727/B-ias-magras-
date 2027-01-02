"""Do animal filmado para o corpo do Krávi, no formato de andar/CAPTURA_FORMATO.md.
    python3 para_krav.py <ajuste.npz> <esqueleto.json do Krávi> <trecho> <saida sem extensão>  -> <saida>_krav.npz e <saida>_real.npz
A caminhada é a sequência real inteira, no tempo real. O que muda: a pata do Krávi é mais curta, então a distância andada encolhe na mesma razão
(assim o ângulo da pata é o mesmo e a ponta apoiada não escorrega). Pata apoiada = um ponto só no mundo; no ar vale a direção real de cada osso."""
import json, sys
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
import bicho as B
from ajusta import lm
from bicho import PATAS, LADO

QPS, LK, ALTO, FRENTE = 120, .08, .0325, 22.
PINCA = False                                                 # a profundidade da pinça não firmou na prova (erro de 12% a 180% do casco): vai em repouso, com confiança 0
r_ = np.radians


def horas(tip, P, tre, fps, n):
    """hora de encostar e de sair de cada apoio, com fração de quadro: a ponta no ar, seguida em linha reta, chega ao lugar do apoio quando?"""
    sai = []
    for k, (l, i, j) in enumerate(tre):
        d = lambda t: np.linalg.norm(tip[t, l] - P[k])
        a = -1. if i == 0 else i - 1 + float(np.clip(d(i - 1) / max(1e-6, d(i - 2) - d(i - 1)), .1, .95)) if i >= 2 else i - .5
        b = n + 1. if j == n else j - 1 + float(1 - np.clip(d(j) / max(1e-6, d(j + 1) - d(j)), .05, .9)) if j + 1 < n else j - .5
        sai.append((a, b))
    return np.array(sai) / fps


def krav_medidas(esq):
    """anca, ossos e pinça do Krávi, em larguras de casco, no referencial do escaneamento"""
    P = esq['pecas']
    p = lambda n, k='pivo': np.array(P[n][k], float) / LK
    H, O = np.zeros((8, 3)), np.zeros((8, 4))
    for l, q in enumerate(PATAS):
        J = [p(f'pata_{q}_{s}') for s in ('mero', 'carpo', 'propodo', 'dactilo')] + [p(f'pata_{q}_dactilo', 'ponta')]
        H[l], O[l] = J[0], [np.linalg.norm(b - a) for a, b in zip(J, J[1:])]
    pin = []
    for c in 'ED':
        d = P[f'pinca_{c}_dedo']
        fixa = np.array(P[f'pinca_{c}_palma'].get('ponta_fixa', 2 * np.array(P[f'pinca_{c}_palma']['pega']) - np.array(d['ponta'])), float) / LK
        pin.append([p(f'pinca_{c}_mero'), p(f'pinca_{c}_carpo'), p(f'pinca_{c}_palma'), p(f'pinca_{c}_dedo'), fixa, p(f'pinca_{c}_dedo', 'ponta')])
    return H, O, np.array(pin)


def Rx(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def estado(c, gira, ap, t, pin):
    """0 parado, 1 arranca, 2 anda, 3 freia, 4 vira, 5 ajeita pata, 6 gesto de pinça"""
    n, k = len(t), int(.06 * QPS) | 1
    liso = lambda x: np.convolve(np.pad(x, k // 2, 'edge'), np.ones(k) / k, 'valid')
    v = liso(np.linalg.norm(np.gradient(c[:, :2], axis=0), axis=1) * QPS)
    w = np.abs(liso(np.gradient(gira) * QPS))
    e, anda = np.zeros(n, int), v > .22
    e[(~ap.all(1)) & ~anda] = 5
    e[(w > 35) & ~anda] = 4
    e[(e == 0) & (pin > .5)] = 6
    b = np.flatnonzero(np.diff(np.r_[0, anda.astype(int), 0]))
    for i, j in zip(b[::2], b[1::2]):
        if j - i < .12 * QPS:
            continue
        e[i:j] = 2
        if i > 0:
            e[i:min(j, i + int(.3 * QPS))] = 1
        if j < n:
            e[max(i, j - int(.15 * QPS)):j] = 3
    return e, v


def leva(a, esq, trecho):
    q, g, P, tre, fps = a['q'], a['g'], a['P'], a['trechos'], float(a['fps'])
    n, tf = len(q), np.arange(len(q)) / fps
    t = np.arange(int(np.floor(tf[-1] * QPS + 1e-6)) + 1) / QPS
    N, X = len(t), a['X']
    liga = lambda Y: CubicSpline(tf, Y)(t)
    pega = lambda Y: PchipInterpolator(tf, Y)(t)                          # não passa do ponto: o estalo fica, a onda não entra
    c, ang = liga(q[:, 6:12]), pega(q[:, 12:68]).reshape(N, 8, 7)
    tip = X[:, 13:49:5]
    H_ = horas(tip, P, tre, fps, n)
    ap = np.zeros((N, 8), bool)
    dono = -np.ones((N, 8), int)
    for k, (l, i, j) in enumerate(tre):
        m = (t >= H_[k, 0]) & (t <= H_[k, 1])
        ap[m, l], dono[m, l] = True, k
    HR, LR = np.tile(g[12:24].reshape(4, 3), (2, 1)), np.exp(g[24:56]).reshape(8, 4)
    xt = np.stack([LADO, 1 + 0 * LADO, 1 + 0 * LADO], -1)
    RR = B.corpo_R(c[:, 3], c[:, 4], c[:, 5])
    conf = np.clip(np.stack([np.interp(t, tf, x) for x in a['conf'].T], 1), 0, 1)

    # pata que não aparece em metade do trecho: no Krávi fica em repouso, sem apoio, com confiança 0
    some = [l for l in range(8) if np.median(a['conf'][:, l]) < .05]
    conf[:, some], ap[:, some], dono[:, some] = 0, False, -1

    # ponta real no mundo, 120 por segundo: presa no apoio, e no ar passando pelos pontos medidos
    def pontas(tipf, Pk, ang_tip):
        T = ang_tip.copy()
        for l in range(8):
            ks = [k for k in range(len(tre)) if tre[k][0] == l]
            for k in ks:
                T[dono[:, l] == k, l] = Pk[k]
            # no ar: o caminho vem da pose real; a diferença para o apoio que ficou e para o que vem some ao longo do voo
            b = np.flatnonzero(np.diff(np.r_[0, (~ap[:, l]).astype(int), 0]))
            for i, j in zip(b[::2], b[1::2]):
                a0 = Pk[dono[i - 1, l]] - ang_tip[i - 1, l] if i > 0 else None
                a1 = Pk[dono[j, l]] - ang_tip[j, l] if j < N else None
                u = (np.arange(i, j) - i + 1) / (j - i + 1)
                u = (u * u * (3 - 2 * u))[:, None]
                d = a0 * (1 - u) + a1 * u if a0 is not None and a1 is not None else a0 * (1 - u) if a0 is not None else a1 * u if a1 is not None else 0 * u
                T[i:j, l] = ang_tip[i:j, l] + d
        return T

    def resolve(alvo, H, L, ref, cR, cp):
        """ângulos perto dos reais que põem a ponta no alvo (mundo)"""
        W = np.einsum('nji,nlj->nli', cR, alvo - cp[:, None]) * xt - H
        f = r_(np.array([4., 4., 6., 8., 4., 6., 1.5]))
        fun = lambda x: np.concatenate([(B.pata(x, 0 * H, L)[..., 4, :] - W) / .0004, (x - ref) / f], -1)
        x, _ = lm(fun, ref, 14)
        return x, np.linalg.norm(B.pata(x, 0 * H, L)[..., 4, :] - W, axis=-1)
    junta = lambda x, H, L: (B.pata(x, H, L)) * xt[:, None]
    mundo = lambda J, cR, cp: np.einsum('nij,nlkj->nlki', cR, J) + cp[:, None, None]

    # ---- o animal de verdade
    jr = junta(ang, HR, LR)
    alvo = pontas(tip, P, mundo(jr, RR, c[:, :3])[..., 4, :])
    xr, er = resolve(alvo, HR, LR, ang, RR, c[:, :3])
    jr = junta(xr, HR, LR)
    qt = np.zeros((N, B.NV))
    qt[:, 68:88] = pega(q[:, 68:88])
    lo = B.local(qt, g)
    pin_r, olho = lo[:, 49:59].reshape(N, 2, 5, 3), lo[:, [6, 8]] - lo[:, [5, 7]]
    olho /= np.linalg.norm(olho, axis=-1, keepdims=True)

    # ---- o Krávi
    Hs, LK4, PK = krav_medidas(esq)
    arfa0 = float(np.median(c[:, 4]))
    beta = r_(FRENTE) - arfa0                                            # a direção de cada osso vale em relação ao chão, não ao casco
    M = Rx(beta)                                                         # do referencial dos cantos do casco real para o do escaneamento
    HK = (Hs * xt) @ M
    raz = LK4.sum(1) / LR.sum(1)
    s = float(raz.mean())
    ck = c.copy()
    ck[:, :2] = c[:, :2] * s
    ck[:, 2] = ALTO / LK + (c[:, 2] - np.median(c[:, 2])) * s
    CK = ck[:, :3]
    ang = ang.copy()
    ang[:, some] = np.tile(B.NEUTRO, (2, 1))[some]
    jk = junta(ang, HK, LK4)
    angk = mundo(jk, RR, CK)[..., 4, :]
    Pk = np.zeros((len(tre), 3))
    for k, (l, i, j) in enumerate(tre):                                  # pisa onde a pose real, na pata curta, pisaria em média
        m = dono[:, l] == k
        Pk[k] = np.r_[angk[m, l, :2].mean(0), 0.] if m.any() else 0
    alvo = pontas(None, Pk, angk)
    fundo = np.minimum(0, alvo[..., 2])
    alvo[..., 2] = np.where(ap, 0, alvo[..., 2] - fundo + .004 * (fundo < 0))
    xk, ek = resolve(alvo, HK, LK4, ang, RR, CK)
    jk = junta(xk, HK, LK4)
    tk = mundo(jk, RR, CK)[..., 4, :]
    tk = np.where(ap[..., None], alvo, tk)
    pk = np.zeros((N, 2, 5, 3))                                          # pinças: direção real de cada peça, tamanho do Krávi
    for c_ in range(2):
        L = [np.linalg.norm(PK[c_][k + 1] - PK[c_][k]) for k in range(2)]
        u = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
        o = (g[56:59] * [1. if c_ == 0 else -1., 1, 1])
        e0, e1 = u(pin_r[:, c_, 0] - o), u(pin_r[:, c_, 1] - pin_r[:, c_, 0])
        pk[:, c_, 0] = PK[c_][0] @ M + L[0] * e0
        pk[:, c_, 1] = pk[:, c_, 0] + L[1] * e1
        for k in (2, 3):
            pk[:, c_, k] = pk[:, c_, 1] + np.linalg.norm(PK[c_][k + 1] - PK[c_][2]) * u(pin_r[:, c_, k] - pin_r[:, c_, 1])
        pk[:, c_, 4] = pk[:, c_, 2] + np.linalg.norm(PK[c_][5] - PK[c_][3]) * u(pin_r[:, c_, 4] - pin_r[:, c_, 2])
    graus = lambda c: np.c_[c[:, :3], np.degrees(c[:, 3:])]
    if not PINCA:
        pk = np.repeat((PK[:, 1:] @ M)[None], N, 0)
        conf[:, 8:10] = 0
    mexe = np.linalg.norm(np.gradient(pin_r[:, :, 3], axis=0), axis=-1).max(1) * QPS * PINCA
    est, v = estado(c, np.degrees(c[:, 5]), ap, t, mexe)
    D = c[-1, :2] - c[0, :2]
    lado = np.array([np.cos(np.median(c[:, 5])), np.sin(np.median(c[:, 5]))])
    fonte = json.loads(str(a['fonte']))
    info = dict(trecho=trecho, fonte=dict(endereco=fonte.get('video'), t0=fonte.get('t0'), t1=fonte.get('t1'), autor=fonte.get('autor'), licenca=fonte.get('licenca')),
                frente='E' if D @ lado > 0 else 'D', casco_px=float(a['L_px']), passo=s, vel_L_s=float(np.median(v[est == 2])) if (est == 2).any() else float(v.mean()),
                arfa_real_graus=float(np.degrees(arfa0)), razao_pata=raz.round(3).tolist(), pior_falta_mm=float(1000 * LK * ek.max()), pincas='medidas' if PINCA else 'NAO medidas: pose de repouso do corpo, confianca 0')
    # apoio que escorrega mais de 3 mm no ajuste (antes de prender a ponta): o lugar da pisada não é confiável
    firme, ruins = np.ones((N, 8), bool), []
    for k, (l, i, j) in enumerate(tre):
        if j - i >= 3:
            y = tip[i + (i > 0):j - (j < n), l, :2]
            mm = 1000 * LK * np.linalg.norm(y - np.median(y, 0), axis=1).max()
            if mm > 3:
                firme[dono[:, l] == k, l] = False
                ruins.append([PATAS[l], round(i / fps, 2), round(j / fps, 2), round(float(mm), 1)])
    info['apoio_nao_confiavel'], info['patas_em_repouso'] = ruins, [PATAS[l] for l in some]
    comum = dict(qps=QPS, apoio_confiavel=firme & ap, apoio=ap, conf=conf.astype(np.float32), estado=est, olhos=None)
    ck2 = ck.copy()
    ck2[:, 4] += beta
    cs = graus(ck2)
    cs[:, :3] *= LK
    krav = dict(comum, corpo=cs, ponta=tk * LK, juntas=(jk @ M.T) * LK, pincas=(pk @ M.T) * LK, olhos=olho @ M.T, info=json.dumps(info))
    real = dict(comum, corpo=graus(c), ponta=mundo(jr, RR, c[:, :3])[..., 4, :], juntas=jr, pincas=pin_r, olhos=olho, info=json.dumps(dict(info, passo=1., unidade='largura do casco')))
    return krav, real


def relata(z, nome, mm):
    """escorregão por conta das juntas (corpo . juntas), não pelo que foi declarado"""
    c, ap = z['corpo'], z['apoio']
    R = B.corpo_R(*np.radians(c[:, 3:6]).T)
    T = np.einsum('nij,nlj->nli', R, z['juntas'][:, :, 4]) + c[:, None, :3]
    pior, t_ap, t_ar = [], {p: [] for p in PATAS}, {p: [] for p in PATAS}
    for l, p in enumerate(PATAS):
        b = np.flatnonzero(np.diff(np.r_[0, ap[:, l].astype(int), 0]))
        J = list(zip(b[::2], b[1::2]))
        for i, j in J:
            if j - i > 3:
                pior.append((mm * np.linalg.norm(T[i:j, l] - np.median(T[i:j, l], 0), axis=1).max(), p, round(i / QPS, 2)))
            if i > 0 and j < len(ap):
                t_ap[p].append(round((j - i) / QPS, 2))
        t_ar[p] = [round((c_ - b_) / QPS, 2) for (_, b_), (c_, _) in zip(J, J[1:])]
    print(nome, 'quadros', len(ap), '| escorregão da ponta, mm: meio %.3f, pior %s' % (np.median([x[0] for x in pior]), max(pior)))
    print('  no chão (s):', t_ap)
    print('  no ar (s):  ', t_ar)


if __name__ == '__main__':
    a, esq = np.load(sys.argv[1]), json.load(open(sys.argv[2]))
    k, r = leva(a, esq, sys.argv[3])
    relata(r, 'real', 1000 * LK)
    relata(k, 'krav', 1000)
    print('apoios que escorregam mais de 3 mm no ajuste:', json.loads(k['info'])['apoio_nao_confiavel'])
    print('info', k['info'])
    print('estados', {int(e): int((k['estado'] == e).sum()) for e in np.unique(k['estado'])}, 'confiança média', k['conf'].mean(0).round(2).tolist())
    print('ponta mais funda, mm:', round(float(1000 * k['ponta'][..., 2].min()), 2), '| altura do casco', (1000 * k['corpo'][:, 2]).min().round(1), 'a', (1000 * k['corpo'][:, 2]).max().round(1))
    np.savez_compressed(sys.argv[4] + '_krav.npz', **k)
    np.savez_compressed(sys.argv[4] + '_real.npz', **r)
