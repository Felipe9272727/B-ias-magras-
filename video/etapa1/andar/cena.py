"""Os gestos da Cena A, no relógio de cena_a/tempo.json: preparar, pôr a trouxa, mudar de postura, puxar a areia, assentar.
O caminho da ferramenta e a trouxa são do bloco CHÃO (puxa.py, trouxa.py); aqui o corpo inteiro trabalha para segui-los, com peso."""
import numpy as np
import passos
from passos import DT, LADO, PATAS, PISA, Trilha, gauss, giro, mola, suave, unit

RECUA = dict(D=(.006, .018), E=(.006, .016))                          # onde a pata 1 pisa na mudança de postura: recuada, para o punho caber na frente dela quando a mão vai buscar areia longe
TRAB = np.array([.003, .064])                                    # onde o meio do corpo trabalha: meio passo além de onde parou, de frente para o buraco
AFASTA = dict(E=dict(pos=(.053, -.071, .0190), rumo=(-.42, -.86, -.28), topo=(-.10, -.10, .99), abre=2.),                        # mão que espera fora do caminho, ponta quase na areia
              D=dict(pos=(.067, -.094, .0140), rumo=(-.17, -.97, -.14), topo=(-.03, -.11, .99), abre=3.))                       # do lado D há o monte de areia cavada: a mão fica por fora dele
ATRAS = dict(E=.016, D=.019)                                                     # a mão não vai mais para trás do que isto (y do mundo): dali em diante o ombro não deixa
ENTREGA = ((-.80, -.46, -.39), (-.40, -.13, .91))                  # rumo e topo da mão que põe a trouxa (lado E)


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
        import gesto, trouxa
        s.A, s.pinca, s.puxa, m = A, pinca, gesto, relogio()
        s.bolas, r = trouxa.bolas()
        s.grosso, s.toca, s.abre, s.vira = float(r.max()), m['trouxa_encosta'], m['dedo_abre'][0], m['pinca_desce']
        s.R1 = gesto.provisao(s.toca)[:3, :3]

    def rumo(s, t, U):
        """orientação nos instantes t (índices da grade), antes de encostar. U = rumo da mão no mundo"""
        y = unit(np.c_[U[:, :2] * .906 / np.maximum(np.linalg.norm(U[:, :2], axis=1), .1)[:, None], np.full(len(U), -.42)])     # o maço sai adiante dos dedos, caído uns 25 graus
        z = unit(np.cross(unit(np.cross(y, [0, 0, 1.])), y))
        R0 = np.stack([np.cross(y, z), y, z], -1)
        a, b = s.vira
        return gira_ate(R0, np.broadcast_to(s.R1, R0.shape), suave((t - a - .05) / (.72 * (b - a))))

    def balanca(s, W):
        ac = gauss(np.gradient(np.gradient(gauss(W[:, :2], .02), DT, axis=0), DT, axis=0), .012)
        return np.clip(mola(np.clip(-2.4 * ac / 9.8, -.4, .4), 3.9, .20), -.30, .30) * (1 - suave((s.A.t - s.vira[0]) / .5))[:, None]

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


def passo(A, t, pata, xy, dur=.14, alto=.011):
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


ASSENTADO = .0060                                                # o casco anda alto e, parado, senta este tanto para trabalhar


def g_prepara(A, t, **k):
    """parou; a última pata se ajeita, os olhos acham a cova, a mão livre confere a borda, e o bicho chega o meio passo que falta já baixando a cara. Nada espera por nada"""
    import chao
    m = relogio()
    a, u = m['prepara'][0], m['ultima_pata_se_ajeita'][0]
    c, g, d = A.corpo, A.corpo.em(u - .1), TRAB - A.jan[-1]['ate']
    passo(A, u + .03, 'E2', casa('E2', mais=(0., .012)) - [d[0], d[1]], A.pl.get('ajeita_E2', .13), .011)                   # estava esticada para trás: recolhe, com o tempo medido no vídeo
    c.vai(u - .04, .24, g + [-.0018, .0010, -.0014, -2.2, .6, -.6])                       # cai para o lado que fica com o peso
    c.vai(u + .24, .26, g + [.0006, .0004, -.0022, .4, .2, .2])
    passo(A, a + .08, 'E1', casa('E1', mais=(.006, -.001)), .12, .011)
    c.vai(a + .0, .22, g + [.10 * d[0], .0016, -.0030, -1.6, .6, -1.0])
    c.vai(a + .22, .40, g + [.72 * d[0] - .0006, .72 * d[1], -.0052, 2.0, -1.4, 1.2])        # agora para o outro, e a D1 sai
    passo(A, a + .42, 'D1', casa('D1', mais=(.008, -.003)), .18, .012)                       # no vídeo: D1 e D3 quase juntas, a D2 uns 0,3 s depois
    passo(A, a + .48, 'D3', casa('D3'), .17, .011)
    passo(A, a + .76, 'D2', casa('D2', mais=(0., .010)), .21, .011)
    passo(A, a + 1.02, 'E4', casa('E4', mais=(-.006, -.003)), .13, .010)
    o0, o1 = m['olhos_baixam_para_a_cova']
    A.rosto.mira['E'].vai(u + .02, .08, (6., 0.))
    A.rosto.mira['E'].vai(o0, .10, (15., 0.))                                              # os dois acham a cova, um depois do outro
    A.rosto.mira['D'].vai(o0 + .10, .10, (14., 0.))
    P, fr, (b0, b1) = A.pin['D'], m['comeca_a_frear'], m['pinca_livre_toca_a_borda']
    P.pose(fr + .05, 1.10, dict(AFASTA['D'], pos=(.071, -.092, .0240)))                    # na freada a mão D abre por cima do monte, sem entrar nele
    xy = np.array([-.0540, -.0210])                                                       # a beira do monte, do lado da mão livre: toca com a ponta e recolhe
    z = float(chao.altura(*xy, 0., parada=True))
    bate = lambda t: np.interp(t, [b0, b0 + .20, b0 + .30, b1], [1., 0., 0., 1.])

    def f_(t):
        w = suave(bate(t))
        return np.array([xy[0] - .010 * w, xy[1] - .012 * w, z + .0090 + .012 * w]), unit(np.array([.22, -.94, -.26])), np.array([.04, -.24, .97])
    P.guia(b0 + .05, b1 - .05, .22, .26, f_)
    P.pose(b1 - .10, .55, AFASTA['D'])
    A.ev.append(dict(o='toca_a_borda', t=b0 + .20, x=float(xy[0]), y=float(xy[1])))
    A.ev.append(dict(o='prepara', t=a, fim=m['prepara'][1]))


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
    solta = o.puxa.LARGA

    def f_(t):
        if t <= toca:
            n = min(int((t - a) / DT), len(ts) - 1)
            return X[n], Uu[n], Tt[n]
        p = o.puxa.provisao(min(t, solta))[:3, 3].copy()
        v = .30 * suave((t - solta - .02) / .34) + .70 * suave((t - sa + .05) / .5)          # solta e já recua um pouco, para a trouxa passar; depois sai para trás e para cima, na linha dos dedos
        return p - u1 * .020 * v + np.array([0, 0, .012]) * v ** 1.4 + np.array([0, 0, .0030]) * suave((t - solta - .04) / .2), u1, w1
    P.pose(sa - .1, .1, dict(AFASTA[pinca], abre=None))
    P.guia(a, sa + .22, .05, .62, f_)
    P.abre.vai(abre[0], abre[1] - abre[0], 36., 'larga')
    P.abre.vai(sa + .08, .42, AFASTA[pinca]['abre'])
    if pinca == 'E':                                                                        # a pata E1 ainda está no caminho: a mão espera à frente dela e só recolhe depois que ela passa
        b = relogio()['muda_de_postura'][0] + .68
        P.pose(sa - .1, .1, dict(pos=(.052, -.092, .0230), rumo=(-.41, -.89, -.20), topo=(-.04, -.02, 1.)))
        P.pose(b, .5, dict(AFASTA['E'], abre=None))
        c = relogio()['muda_de_postura'][0]
        A.pin['D'].pose(sa + .1, .5, dict(pos=(.078, -.091, .0110), rumo=(-.08, -.99, -.12), topo=(-.05, -.10, .99)))      # e a D vai mais para a frente, longe da D1, que vai pisar, sem entrar na frente da trouxa (P3 olha desse lado)
        A.pin['D'].pose(c + .72, .45, AFASTA['D'])
    d = TRAB - A.jan[-1]['ate']
    g = A.corpo.em(relogio()['parado']) + [d[0], d[1] - .0035, -.0030 - ASSENTADO, 0, -5.4, 0]      # sentado de cara para a cova: daqui saem todos os gestos
    sg = P.sg
    A.corpo.vai(a + .36, .34, g + [-sg * .0078, .0034, .0016, sg * 3.6, 1.2, sg * 2.0])             # antes de a mão descer, o peso vai para o outro lado
    A.corpo.vai(a + .66, .56, g + [-sg * .0016, -.0092, -.0036, -sg * 2.6, -6.5, -sg * 3.0])        # o corpo vai atrás da mão, de cara para o buraco
    A.corpo.vai(toca - .10, .40, g + [sg * .0030, -.0112, -.0058, -sg * 5.0, -8.0, -sg * 3.8])       # encostou: descarrega em cima dela
    A.corpo.vai(abre[0] + .03, .26, g + [-sg * .0026, -.0080, -.0010, -sg * .4, -5.0, -sg * 2.4])     # largou: o casco sobe de alívio
    A.corpo.vai(abre[1] + .06, .34, g + [-sg * .0034, -.0040, -.0024, sg * 1.6, -3.0, -sg * 1.0])       # a trouxa caiu: ele confere, baixando um pouco
    A.corpo.vai(sa + .18, .60, g + [-sg * .0010, .0012, -.0004, sg * .6, -.2, 0])                     # recua e olha
    A.rosto.mira['E'].vai(abre[0] - .12, .09, (21., 0.))                                   # os olhos descem para a cova quando a comida solta, e voltam
    A.rosto.mira['D'].vai(abre[0] - .03, .09, (22., 0.))
    A.rosto.mira['D'].vai(sa + .30, .10, (18., 0.))
    A.rosto.mira['E'].vai(sa + .56, .10, (5., 0.))
    A.rosto.mira['D'].vai(sa + .67, .10, (3., 0.))
    A.ev += [dict(o='encosta', t=toca), dict(o='solta', t=abre[0]), dict(o='mao_sai', t=sa)]


def g_postura(A, t, **k):
    """do pôr para o puxar: abre as patas da frente, baixa o casco, põe as mãos fora do meio"""
    a, b = relogio()['muda_de_postura']
    c, g = A.corpo, A.corpo.em(a)
    passo(A, a + .12, 'D1', casa('D1', mais=RECUA['D']), .18, .012)
    passo(A, a + .16, 'D3', casa('D3', mais=(.004, .007)), .16, .010)
    passo(A, a + .42, 'D2', casa('D2', mais=(.003, .018)), .22, .011)
    c.vai(a + .16, .46, g + [.0042, .0024, -.0016, 2.2, -.4, 1.2])
    passo(A, a + .68, 'E1', casa('E1', mais=RECUA['E']), .13, .011)
    c.vai(a + .58, .50, g + [-.0026, -.0015, -.0040, -1.0, -2.4, -.8])
    A.rosto.mira['E'].vai(a + .30, .12, (6., 0.))
    A.ev.append(dict(o='postura', t=a, fim=b))


def g_cobre(A, t, **k):
    """as mãos levam a areia de volta (gesto.py): chega rápido, crava, arrasta devagar com o corpo inteiro, solta leve. A areia puxa de volta"""
    import gesto as G
    m_, T = relogio(), A.t
    g = A.corpo.em(m_['puxadas'][0][1] - .05)
    L = [dict(quem=q, l=q[-1], t0=a, t1=b, c=c, modo=modo, m0=a + G.VAI * (b - a), m1=a + (G.VAI + G.ARRASTA) * (b - a)) for q, a, b, c, modo in G.puxadas()]

    def caminho(quem):
        l, sg = quem[-1], LADO[quem[-1]]

        def f_(t):
            d = G.gesto(quem, t)
            r, i = np.array([*d['rumo'], 0.]), np.radians(d['inclina'])
            fi, cai = np.radians(d['aponta']), np.radians(d['rola'])
            p = d['ponta'].copy()
            p[1] = min(p[1], ATRAS[l])
            return p, np.array([-np.sin(fi) * sg * np.cos(cai), -np.cos(fi) * np.cos(cai), -np.sin(cai)]), unit(np.array([0, 0, np.cos(i)]) - r * np.sin(i))
        return f_
    fila = []                                                                                 # gestos seguidos da mesma mão são um caminho só: ela não volta para casa no meio
    for x in L:
        if fila and fila[-1][-1]['quem'] == x['quem'] and x['t0'] - fila[-1][-1]['t1'] < .25:
            fila[-1].append(x)
        else:
            fila.append([x])
    for F in fila:
        P, t0, t1, m0 = A.pin[F[0]['l']], F[0]['t0'], F[-1]['t1'], F[0]['m0']
        P.pa.vai(m0 - .40, .33, 1.)
        P.pa.vai(t1 - .03, .36, 0.)
        P.abre.vai(t0 - .2, .2, 0.)
        for x in F:
            P.cava.vai(x['m0'] - .02, .06, 1.)
            P.cava.vai(x['m1'] + .01, .08, 0.)
        P.guia(t0 + .02, t1 - .02, .02, .34, caminho(F[0]['quem']))
        P.guias[-1] = (suave((T - m0 + .40) / .33) * (1 - suave((T - t1 + .06) / .40)), *P.guias[-1][1:])     # vazia ela vai num golpe; cravou, é do caminho; soltou, volta noutro golpe
    firma = [(-.16, 'E3', (.007, .003)), (-.20, 'D3', (.007, .003)), (-.12, 'D2', (.004, .010))]          # antes de fazer força, uma pata do outro lado abre e firma
    quanto = [1., .92, .60, .26, .24, .28]
    for n, x in enumerate(L):
        sg, t0, t1, m0, m1, w, puxa_ = LADO[x['l']], x['t0'], x['t1'], x['m0'], x['m1'], quanto[n], x['modo'] == 'puxa'
        D = m1 - m0
        if puxa_:
            dt, o_, mais = firma[n]
            passo(A, t0 + dt, o_, casa(o_, mais=mais), .13, .010)
        r, u = G.gesto(x['quem'], .5 * (m0 + m1)), (T - m0) / D
        resiste = np.gradient(G.curso(n, np.clip(u, 0, 1)), u)
        aperta = 1 + .35 * np.clip(1 - resiste, 0, 1)                                         # onde a mão anda menos, é porque a areia segura mais
        forca = (.20 if puxa_ else .07) * (.7 if G.comprido(n) < .070 else 1.) * suave(u / .20) * aperta * (1 - suave((T - m1 + .08) / .10))
        lx, ly = r['ponta'][:2] - TRAB
        A.forca.append((-r['rumo'][0] * forca, -r['rumo'][1] * forca, lx, ly))
        antes = L[n - 1] if n else None
        ini = max(t0 - .10, antes['m1'] + .04) if antes else t0 - .10
        A.corpo.vai(ini, m0 - ini + .02, g + w * np.array([sg * .0125, -.0085, -.0048, -sg * 6.5, -6.0, sg * (9. if sg > 0 else 7.)]))          # alcança: o casco inclina e vira para o lado da mão
        A.corpo.vai(m0 + .05 * D, .95 * D, g + w * np.array([-sg * .0085, .0075, .0004, sg * 2.8, 1.4, -sg * 5.8]), lambda v, n=n: G.curso(n, np.clip(v, 0, 1)))     # e recua com a areia, no mesmo ritmo da mão: se ela para, ele para
        if n == len(L) - 1 or L[n + 1]['t0'] > t1 + .05:
            A.corpo.vai(m1 + .02, .26, g + w * np.array([-sg * .0040, .0016, .0008, .0, .4, -sg * 1.6]), 'larga')                 # soltou: volta um pouco
        A.ev.append(dict(o=x['modo'], quem=x['quem'], t=round(t0, 3), crava=round(float(m0), 3), larga=round(float(m1), 3), fim=round(t1, 3)))
    mira = A.rosto.mira                                                                     # os dois olhos ficam na cova enquanto as mãos trabalham, baixando quase juntos; um só sobe num instante curto, de vigia
    mira['D'].vai(L[0]['m0'] - .12, .09, (16., 0.))
    mira['E'].vai(L[0]['m0'] - .02, .09, (18., 0.))
    for olho, h, volta in (('E', L[0]['t1'] - .02, 17.), ('D', L[2]['t1'] + .0, 18.)):
        mira[olho].vai(h, .09, (5., 0.))
        mira[olho].vai(h + .24, .09, (volta, 0.))
    a0, a1 = L[3]['t0'], L[5]['t0']
    passo(A, a0 - .10, 'E2', casa('E2', mais=(.004, .010)), .13, .009)                         # acabou a força: as patas abertas voltam, uma de cada vez
    passo(A, a1 - .22, 'D3', casa('D3', mais=(.001, .002)), .13, .009)
    A.corpo.vai(L[-1]['m1'] + .10, .40, g + [-.0010, -.0036, -.0006, .6, -1.6, 1.0])


def g_fim(A, t, **k):
    """a areia ficou lisa: as mãos descem, uma pata de trás se ajeita, os olhos saem da cova; um ajuste pequeno, e o bicho fica parado de verdade"""
    (a, b), c = relogio()['pata_assenta'], A.corpo
    g = c.em(a - .02)
    c.vai(a - .20, .26, g + [.0016, .0008, -.0004, 1.4, .3, .4])                             # tira o peso da pata de trás do lado D
    passo(A, a + .04, 'D4', casa('D4', mais=(.005, -.002)), .17, .010)
    c.vai(a + .18, .36, g + [-.0004, .0010, -.0022, 1.8, .5, 0])
    A.pin['E'].pose(a - .22, .50, dict(AFASTA['E'], pos=(.056, -.074, .0210)))
    A.pin['D'].pose(a - .05, .55, dict(AFASTA['D'], pos=(.066, -.082, .0110)))
    A.rosto.mira['E'].vai(b + .12, .11, (-3., 0.))                                           # um olho sobe, depois o outro
    A.rosto.mira['D'].vai(b + .25, .11, (-2., 0.))
    c.vai(b + .20, 1.25, g + [-.0008, .0014, -.0042, 1.3, .9, .3])                            # e assenta devagar mais 2 mm, até quase o fim: vivo, não foto
    A.ev.append(dict(o='pata_assenta', t=a, fim=b, pata='D4'))


GESTOS = {n[2:]: f for n, f in list(globals().items()) if n.startswith('g_')}
