"""Os gestos da Cena A, no relógio de cena_a/tempo.json: preparar, pôr a trouxa, mudar de postura, puxar a areia, assentar.
O caminho da ferramenta e a trouxa são do bloco CHÃO (puxa.py, trouxa.py); aqui o corpo inteiro trabalha para segui-los, com peso."""
import numpy as np
import passos
from passos import DT, LADO, PATAS, PISA, Trilha, gauss, giro, mola, suave, unit

TRAB = np.array([.003, .064])                                    # onde o meio do corpo trabalha: meio passo além de onde parou, de frente para o buraco
AFASTA = dict(E=dict(pos=(.050, -.066, .008), rumo=(-.42, -.90, -.10), topo=(-.10, -.10, .99), abre=2.),                        # mão que espera fora do caminho, ponta quase na areia
              D=dict(pos=(.067, -.084, .011), rumo=(-.20, -.97, -.11), topo=(-.03, -.11, .99), abre=3.))                       # do lado D há o monte de areia cavada: a mão fica por fora dele
ATRAS = dict(E=.012, D=.007)                                                     # a mão não vai mais para trás do que isto (y do mundo): dali em diante o ombro não deixa
ENTREGA = ((-.86, -.48, -.10), (-.15, .0, .98))                  # rumo e topo da mão que põe a trouxa (lado E)


def relogio():
    import chao
    return chao.relogio()['marcos']


def gira_ate(R0, R1, w):
    """de R0 para R1 pelo caminho mais curto, w de 0 a 1 (N)"""
    R = R1 @ np.swapaxes(R0, -1, -2)
    a = np.arccos(np.clip((np.trace(R, axis1=-2, axis2=-1) - 1) / 2, -1, 1))
    v = np.stack([R[..., 2, 1] - R[..., 1, 2], R[..., 0, 2] - R[..., 2, 0], R[..., 1, 0] - R[..., 0, 1]], -1)
    v = v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
    return gira_em(v, a * w) @ R0


def gira_em(v, a):
    K = np.zeros((len(a), 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -v[:, 2], v[:, 1], v[:, 2], -v[:, 0], -v[:, 1], v[:, 0]
    a = a[:, None, None]
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)


class Carga:
    """a trouxa: firme nos dedos, balança um pouco quando o bicho freia, vira para baixo ao entrar no buraco; encostou, é do CHÃO (puxa.provisao)"""
    def __init__(s, A, pinca='E'):
        import puxa, trouxa
        s.A, s.pinca, s.puxa, m = A, pinca, puxa, relogio()
        s.bolas, r = trouxa.bolas()
        s.grosso, s.toca, s.abre, s.vira = float(r.max()), m['trouxa_encosta'], m['dedo_abre'][0], m['pinca_desce']
        s.R1 = puxa.provisao(s.toca)[:3, :3]

    def rumo(s, t, U):
        """orientação nos instantes t (índices da grade), antes de encostar. U = rumo da mão no mundo"""
        y = unit(np.c_[U[:, :2] * .906 / np.maximum(np.linalg.norm(U[:, :2], axis=1), .1)[:, None], np.full(len(U), -.42)])     # o maço sai adiante dos dedos, caído uns 25 graus
        z = unit(np.cross(unit(np.cross(y, [0, 0, 1.])), y))
        R0 = np.stack([np.cross(y, z), y, z], -1)
        a, b = s.vira
        return gira_ate(R0, np.broadcast_to(s.R1, R0.shape), suave((t - a - .05) / (.72 * (b - a))))

    def balanca(s, W):
        ac = gauss(np.gradient(np.gradient(gauss(W[:, :2], .02), DT, axis=0), DT, axis=0), .012)
        return np.clip(mola(np.clip(-ac / 9.8, -.4, .4), 3.9, .22), -.24, .24) * (1 - suave((s.A.t - s.vira[0]) / .5))[:, None]

    def altura_livre(s, xy, R):
        """quanto a pega precisa estar alta para o maço não raspar"""
        q = np.einsum('nij,kj->nki', R, s.bolas)
        return (s.A.h(xy[:, None, 0] + q[..., 0], xy[:, None, 1] + q[..., 1], 0.) - q[..., 2]).max(1) + s.grosso + .0012

    def mundo(s, k, pega):
        """matriz nos quadros k; pega = onde os dedos de fato estão"""
        t = s.A.t
        W, U, _, _ = s.A.pin[s.pinca].mundo()
        b = s.balanca(W)[k]
        R = s.rumo(t[k], U[k])
        R = giro((0, 1, 0), -b[:, 0]) @ giro((1, 0, 0), b[:, 1]) @ R
        Z = np.zeros((len(k), 4, 4))
        Z[:, :3, :3], Z[:, :3, 3], Z[:, 3, 3] = R, pega, 1
        for n in np.flatnonzero(t[k] >= s.toca):
            Z[n] = s.puxa.provisao(float(t[k][n]))
        return Z


def g_carrega(A, t, pinca='E', **k):
    A.obj['provisao'] = Carga(A, pinca)
    return t


def passo(A, t, pata, xy, dur=.21, alto=.0095):
    """muda uma pata de lugar de caso pensado: o corpo tira o peso dela antes"""
    ap = A.ap[pata]
    q = next(q for q in range(len(ap) - 1, -1, -1) if ap[q][0] <= t)
    viz = [l[2] for p in PATAS if p != pata for l in A.ap[p] if l[0] <= t < l[1]]
    novo = [t + dur, ap[q][1], A.firme(np.asarray(xy, float), viz, t)]
    ap[q][1] = t
    ap.insert(q + 1, novo)
    A.voo[pata].insert(q, [t, t + dur, alto, float(acaso_lado(A, t) * .002)])
    A.calmo.add((pata, round(t, 4)))
    A.ev.append(dict(o='passo', pata=pata, t=round(t, 3), encosta=round(t + dur, 3)))


def acaso_lado(A, t):
    return passos.acaso(A.sem, 5, int(1000 * t)).choice([-1., 1.])


def casa(pata, c=TRAB, mais=(0., 0.)):
    s = LADO[pata[0]]
    x, y = PISA[int(pata[1])]
    return np.array([c[0] + s * (x + mais[0]), c[1] + y + mais[1]])


def g_prepara(A, t, **k):
    """chega mais meio passo: pata da frente do lado do buraco, corpo, pata de trás, a outra da frente; aí baixa a cara para o buraco"""
    a, b = relogio()['prepara']
    c, g, d = A.corpo, A.corpo.em(a), TRAB - np.array(A.pl['andar'][-1]['ate'])
    passo(A, a + .32, 'D1', casa('D1', mais=(.004, -.002)), .22)
    c.vai(a + .50, .60, g + [.72 * d[0], .72 * d[1], -.0006, 0, -.8, 1.0])
    passo(A, a + .64, 'D3', casa('D3'), .23)
    passo(A, a + .98, 'E1', casa('E1', mais=(.004, -.003)), .20)
    passo(A, a + 1.24, 'E4', casa('E4'), .20)
    c.vai(a + 1.10, .46, g + [d[0], d[1] - .0035, -.0016, 0, -4.2, 0])
    A.rosto.mira['D'].vai(a + .03, .12, (9., 2.))
    fr = relogio()['comeca_a_frear']
    A.pin['D'].pose(fr - .05, .95, dict(AFASTA['D'], pos=(.072, -.080, .013)))     # já na freada a mão D abre, para não passar por dentro do monte
    A.pin['D'].pose(a + .34, .62, AFASTA['D'])
    A.ev.append(dict(o='prepara', t=a, fim=b))


def g_poe(A, t, pinca='E', **k):
    """desce direto, encosta, a areia e a trouxa cedem, os dedos abrem, a mão sai por cima"""
    m, P, o = relogio(), A.pin[pinca], A.obj['provisao']
    (a, toca), abre, (sa, sb) = m['pinca_desce'], m['dedo_abre'], m['pinca_sai']
    A.refaz()
    W, U, T, _ = P.mundo()
    k0 = A.i(a)
    ts = np.arange(a, toca + DT, DT)
    p1, (u1, w1) = o.puxa.provisao(toca)[:3, 3], [unit(np.array(v) * [P.sg, 1, 1]) for v in ENTREGA]
    f = suave((ts - a) / (.80 * (toca - a)))[:, None]
    X = W[k0] + (p1 - W[k0]) * f
    u = np.clip((ts - a - .18) / (toca - a - .18), 0, 1)
    X[:, 2] = W[k0, 2] + (p1[2] - W[k0, 2]) * (1 - (1 - u) ** 1.9 * (1 + 1.9 * u))     # os últimos milímetros são os mais lentos
    Uu, Tt = unit(U[k0] + (u1 - U[k0]) * f), unit(T[k0] + (w1 - T[k0]) * f)
    livre = o.altura_livre(X[:, :2], o.rumo(ts, Uu))
    livre[ts > toca - .06] = 0
    X[:, 2] = gauss(np.maximum(X[:, 2], np.maximum(livre, gauss(livre, .03))), .03)
    X[:, 2] += (W[k0, 2] - X[0, 2]) * (1 - suave((ts - a) / .3)) + (p1[2] - X[-1, 2]) * suave((ts - toca + .25) / .25)
    solta = abre[0] + .05

    def f_(t):
        if t <= toca:
            n = min(int((t - a) / DT), len(ts) - 1)
            return X[n], Uu[n], Tt[n]
        p = o.puxa.provisao(min(t, solta))[:3, 3].copy()
        v = suave((t - sa + .12) / .5)                                     # espera a trouxa parar; sai para trás e para cima, na linha dos dedos
        return p - u1 * .020 * v + np.array([0, 0, .012]) * v ** 1.4, u1, w1
    P.pose(sa - .1, .1, dict(AFASTA[pinca], abre=None))
    P.guia(a, sa + .22, .05, .62, f_)
    P.abre.vai(abre[0], abre[1] - abre[0], 36., 'larga')
    P.abre.vai(sa + .25, .5, AFASTA[pinca]['abre'])
    g = A.corpo.em(a)
    A.corpo.vai(a + .10, .80, g + [0, -.0045, -.0022, -P.sg * 1.2, -3.0, P.sg * -1.5])     # o corpo vai atrás da mão
    A.corpo.vai(toca - .25, .55, g + [0, -.0052, -.0030, -P.sg * 1.6, -3.6, P.sg * -1.8])   # e descarrega junto
    A.corpo.vai(abre[0] + .04, .30, g + [0, -.0046, -.0018, -P.sg * .8, -2.8, P.sg * -1.6])   # largou: o casco sobe um nada
    A.corpo.vai(sa + .05, .70, g + [0, -.0010, -.0006, 0, -.6, 0])
    A.ev += [dict(o='encosta', t=toca), dict(o='solta', t=abre[0]), dict(o='mao_sai', t=sa)]


def g_postura(A, t, **k):
    """do pôr para o puxar: abre as patas da frente, baixa o casco, põe as mãos fora do meio"""
    a, b = relogio()['muda_de_postura']
    c, g = A.corpo, A.corpo.em(a)
    passo(A, a + .12, 'D1', casa('D1', mais=(.010, -.002)), .21)
    c.vai(a + .22, .46, g + [.0015, .0020, -.0022, 1.0, -.6, 0])
    passo(A, a + .52, 'E1', casa('E1', mais=(.009, -.002)), .20)
    c.vai(a + .60, .50, g + [-.0010, -.0015, -.0042, 0, -2.2, 0])
    A.rosto.mira['E'].vai(a + .30, .12, (8., 3.))
    A.ev.append(dict(o='postura', t=a, fim=b))


def g_cobre(A, t, **k):
    """as mãos levam a areia de volta: vai por cima, crava, arrasta com o corpo inteiro, solta. A areia puxa de volta"""
    import puxa
    g, T = A.corpo.em(relogio()['puxadas'][0][1] - .05), A.t
    for quem, t0, t1, _, modo in puxa.puxadas():
        l, sg, P = quem[-1], LADO[quem[-1]], A.pin[quem[-1]]

        def f_(t, quem=quem, sg=sg, l_=l):
            d = puxa.gesto(quem, t)
            r, i = np.array([*d['rumo'], 0.]), np.radians(d['inclina'])
            fora = sg * (d['ponta'][0] - TRAB[0])
            fi = np.radians(np.interp(fora, [0., .02, .045, .075], [68., 58., 32., 12.]))      # longe, a mão aponta para a frente; perto, atravessa: é a dobradiça do braço
            p = d['ponta'].copy()
            p[1] = min(p[1], ATRAS[l_])
            p[0] = np.clip(p[0], -.078, .078)
            return p, np.array([-np.sin(fi) * sg, -np.cos(fi), -.07]), np.array([0, 0, np.cos(i)]) - r * np.sin(i)
        P.pa.vai(t0 - .24, .30, 1.)
        P.pa.vai(t1 - .03, .36, 0.)
        P.abre.vai(t0 - .2, .2, 0.)
        ts = np.arange(t0, t1, DT)
        fase = np.array([puxa.gesto(quem, float(x))['fase'] for x in ts[::4]])
        m0, m1 = ts[::4][np.flatnonzero(fase == 'arrasta')[0]], ts[::4][np.flatnonzero(fase == 'arrasta')[-1]]
        D = m1 - m0
        P.guia(t0 + .02, t1 - .05, .02, .34, f_)
        g_ = P.guias[-1]
        P.guias[-1] = (suave((T - t0 + .30) / (m0 - t0 + .26)) * (1 - suave((T - t1 + .05) / (.34 if modo == 'puxa' else .26))), *g_[1:])     # por cima ela só se aproxima; cravou, é do caminho
        w = 1. if modo == 'puxa' else .5
        r = puxa.gesto(quem, float((m0 + m1) / 2))
        forca = (.17 if modo == 'puxa' else .08) * suave((T - m0) / (.20 * D)) * (1 - .35 * suave((T - m0 - .3 * D) / (.6 * D))) * (1 - suave((T - m1 + .08) / .10))
        lx, ly = r['ponta'][:2] - TRAB
        A.forca.append((-r['rumo'][0] * forca, -r['rumo'][1] * forca, lx, ly))
        A.corpo.vai(t0 - .06, m0 - t0 + .04, g + w * np.array([sg * .0065, -.0045, -.0022, -sg * 3.0, -3.0, sg * 4.2]))          # cai para o lado da mão
        A.corpo.vai(m0 + .10 * D, .95 * D, g + w * np.array([-sg * .0070, .0030, -.0008, sg * 1.4, -.2, -sg * 4.0]), 'puxa')     # e puxa com o casco, não só com o braço
        A.corpo.vai(m1 + .02, .22, g + w * np.array([-sg * .0036, .0008, .0004, 0, 0, -sg * 1.4]), 'larga')                 # soltou: volta um pouco
        A.ev.append(dict(o=modo, quem=quem, t=round(t0, 3), crava=round(float(m0), 3), larga=round(float(m1), 3), fim=round(t1, 3)))
    a = relogio()['alisa'][-1][2]
    A.corpo.vai(a + .02, .34, g + [-.0015, -.0060, -.0006, 0, -2.0, 1.5])


def g_assenta(A, t, **k):
    """a última pata passa por cima da mão parada, pousa na areia alisada, aperta com peso e volta"""
    import puxa
    (a, b), pata = relogio()['pata_assenta'], puxa.APERTO['quem']              # só sai do lugar quando a mão já está indo embora
    xy, sg, T = np.array(puxa.APERTO['onde'], float), LADO[pata[0]], A.pende[pata]
    fundo, antes = puxa.APERTO['fundo'], a - .30
    firme, sai = a + .20, b - .10
    z = float(A.h(*xy, 0.)) if A.pl.get('areia_mexida') else .0006
    A.gp[PATAS.index(pata)].append([(antes, a - .07, np.r_[xy + [sg * .004, -.002], z + .019], .015, None), (a - .07, a, np.r_[xy, z], 0., None), (a, firme, np.r_[xy, z - fundo], 0., None),
                                    (sai, sai + .08, np.r_[xy, z + .017], 0., None), (sai + .08, sai + .27, None, .010, None)])
    A.alivio[pata].append((antes, sai + .20))
    T.vai(antes - .02, .28, A.pl.get('pende_aperto', -40.))
    T.vai(sai + .06, .26, passos.PENDE[int(pata[1])])
    g = A.corpo.em(antes - .01)
    A.corpo.vai(antes - .05, .28, g + [-sg * .0015, -.0030, 0, -sg * .8, -1.0, sg * -2.])
    A.corpo.vai(a - .02, .24, g + [sg * .0010, -.0052, -.0016, -sg * 1.4, -2.6, sg * -2.5])     # o peso cai em cima da pata
    A.corpo.vai(sai - .02, .32, g + [0, -.0015, -.0008, 0, -.5, 0])
    A.ev.append(dict(o='assenta', t=a, firme=round(firme, 3), sai=round(sai, 3), pata=pata, x=float(xy[0]), y=float(xy[1]), fundo=fundo))


GESTOS = {n[2:]: f for n, f in list(globals().items()) if n.startswith('g_')}
