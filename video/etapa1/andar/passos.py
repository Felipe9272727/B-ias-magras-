"""O andar do Krávi: plano + chão + esqueleto -> movimento pronto, no formato do contrato (seções 3 e 4). Só numpy.

    import passos, planos, chao
    p = planos.plano('seq5'); chao.usa(p['chao'])
    mov = passos.anda(p, passos.Esqueleto('krav_esqueleto.json'), chao.altura)
    passos.grava('andar.npz', mov)

Quem manda é o pé: a pata apoiada fica presa num ponto do mundo e o corpo passa por cima dela; os ângulos das juntas são
consequência. A conta é sempre feita a 240 passos por segundo: 30, 60 ou 120 quadros mostram o mesmo andar.
Os números da marcha vêm dos vídeos medidos (estudo 1, seção 9). L = largura do casco.

O que o .npz leva além do contrato: 'corpo' (x, y, z, rola, arfa, gira), 'carga' (0 a 1 por pata), 'pisadas' (pata, encosta, levanta,
x, y, z do chão), 'info' (texto json: erros, eventos com hora, objetos) e 'convencao'.
"""
import json
import numpy as np

DT = 1 / 240.
PATAS = ('E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4')
PARTES = ('coxa', 'mero', 'carpo', 'propodo', 'dactilo')
LADO = {'E': 1., 'D': -1.}

# ------------------------------------------------------------------ a marcha, tirada dos vídeos (tabelas 9.1 A, B e C)
VEL = np.array([.30, .50, 1.20, 2.50, 6.50])           # L por segundo
NO_AR = np.array([.38, .32, .165, .120, .080])         # segundos com a pata no ar
PASSO = np.array([.74, .80, .80, .95, 1.05])           # quanto o corpo anda em um ciclo, em L
PULSO = np.array([.55, .55, .40, .18, .06])            # quanto a velocidade sobe e desce nos arrancos
LEVANTA = np.array([.0085, .009, .0105, .013, .016])   # altura do arco da ponta, m
# em que ponto do ciclo cada pata encosta: lado de trás do movimento (tabela A) e da frente (Blickhan e Full, fig. 2, que bate com a A)
ENCOSTA = {'tras': {1: .00, 4: .08, 2: .28, 3: .64}, 'frente': {3: .21, 1: .39, 4: .665, 2: .86}}
SOLTO = .04                                             # desencontro sorteado a cada passo, em fração do ciclo

# onde a ponta pisa com o bicho em pé, em metros, do centro do casco: (para fora, para trás)
PISA = {1: (.086, -.034), 2: (.111, .007), 3: (.097, .050), 4: (.053, .069)}
PENDE = {1: -12., 2: 9., 3: 16., 4: 20.}                # quanto o joelho pende para a frente do bicho, em graus: a 1 abre espaço para a pinça
ALTO = .0325                                            # centro do casco acima do chão
FRENTE = 22.                                            # vivo, a frente fica uns 20 a 25 graus mais alta que no escaneamento
BARRIGA = .0235                                         # do centro até o ponto mais baixo do casco, já com a frente erguida


# ------------------------------------------------------------------ contas pequenas
def suave(u):
    """de 0 a 1 sem tranco nas pontas"""
    u = np.clip(u, 0, 1)
    return u * u * u * (u * (u * 6 - 15) + 10)


def larga(u):
    """sai depressa e chega devagar"""
    return 1 - (1 - np.clip(u, 0, 1)) ** 3


def prende(u):
    """sai devagar e chega com velocidade"""
    u = np.clip(u, 0, 1)
    return u * u * (1.6 - .6 * u)


def puxa(u):
    """o jeito da puxada de areia combinado com o bloco do chão (chao/puxa.py): já sai andando, porque a areia segura"""
    u = np.clip(u, 0, 1)
    return .35 * u + .65 * u * u * (3 - 2 * u)


JEITO = {'suave': suave, 'larga': larga, 'prende': prende, 'puxa': puxa}


def gauss(x, s):
    """alisa sem atrasar; s em segundos, ao longo do tempo (eixo 0)"""
    r = int(np.ceil(3.5 * s / DT))
    g = np.exp(-.5 * (np.arange(-r, r + 1) * DT / s) ** 2)
    g /= g.sum()
    x = np.asarray(x, float)
    y = np.pad(x, [(r, r)] + [(0, 0)] * (x.ndim - 1), 'edge').reshape(len(x) + 2 * r, -1)
    return np.stack([np.convolve(c, g, 'valid') for c in y.T], -1).reshape(x.shape)


def mola(alvo, f, z):
    """responde ao alvo como massa presa em mola: f em ciclos por segundo, z = amortecimento (1 não balança)"""
    a = np.asarray(alvo, float)
    w, y, v, s = 2 * np.pi * f, np.array(a[0], float), 0 * a[0], np.empty_like(a)
    for k in range(len(a)):
        v = v + (w * w * (a[k] - y) - 2 * z * w * v) * DT
        y = y + v * DT
        s[k] = y
    return s


def giro(e, a):
    """matrizes N x 3 x 3: giro de a (radianos, N) em torno do eixo e, regra da mão direita"""
    e = np.asarray(e, float)
    K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]])
    a = np.atleast_1d(np.asarray(a, float))[:, None, None]
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * (K @ K)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def acaso(*semente):
    return np.random.default_rng([int(x) for x in semente])


class Trilha:
    """um valor que muda com gestos: vai(hora, duração, valor). Gestos que se cruzam se emendam sem degrau."""
    def __init__(s, v):
        s.v, s.k = np.asarray(v, float), []

    def vai(s, t0, dur, v, jeito='suave'):
        s.k.append((t0, max(dur, DT), np.asarray(v, float), JEITO[jeito]))
        return t0 + dur

    def __call__(s, t):
        r = np.broadcast_to(s.v, (len(t),) + s.v.shape).copy()
        for t0, d, v, j in sorted(s.k, key=lambda k: k[0]):
            u = j((t - t0) / d).reshape((-1,) + (1,) * s.v.ndim)
            r = r + (v - r) * u
        return r

    def em(s, t):
        return s(np.array([float(t)]))[0]


# ------------------------------------------------------------------ esqueleto e juntas
class Esqueleto:
    def __init__(s, arq):
        d = json.load(open(arq)) if isinstance(arq, str) else arq
        s.p, s.L, s.poses, s.nomes = d['pecas'], d.get('largura_carapaca', .08), d.get('poses', {}), []
        while len(s.nomes) < len(s.p):                                  # pai sempre antes do filho
            novo = [n for n in s.p if n not in s.nomes and (not s.p[n].get('pai') or s.p[n]['pai'] in s.nomes)]
            if not novo:
                raise ValueError('peça sem pai no esqueleto: %s' % [n for n in s.p if n not in s.nomes])
            s.nomes += novo

    def eixos(s, n):
        return len(s.p[n].get('eixos') or [])

    def mundo(s, corpo, ang):
        """corpo N x 4 x 4; ang {peça: N x eixos, radianos}. Devolve N x peças x 4 x 4, cada peça com a origem na junta dela"""
        N, M, F = len(corpo), {}, []
        for n in s.nomes:
            p = s.p[n]
            pai, piv = p.get('pai'), np.asarray(p.get('pivo', [0, 0, 0]), float)
            R, T = M[pai] if pai in M else (np.broadcast_to(np.eye(3), (N, 3, 3)), np.zeros((N, 3)))
            for k, e in enumerate(p.get('eixos') or []):
                if n in ang:
                    G = giro(unit(e), ang[n][:, k])
                    T = T + np.einsum('nij,nj->ni', R, piv - G @ piv)
                    R = R @ G
            M[n] = (R, T)
            Z = np.zeros((N, 4, 4))
            Z[:, :3, :3], Z[:, :3, 3], Z[:, 3, 3] = R, R @ piv + T, 1
            F.append(corpo @ Z)
        return np.stack(F, 1)


class Cadeia:
    """peças em fila, do corpo para a ponta; acha os ângulos que levam a ponta ao alvo, perto de uma pose de referência"""
    def __init__(s, esq, nomes, ponta):
        s.nomes, s.ponta, s.dof, s.corte = nomes, np.asarray(ponta, float), [], {}
        for n in nomes:
            p = esq.p[n]
            s.corte[n] = len(s.dof)
            for e, l in zip(p.get('eixos') or [], p.get('limites') or []):
                s.dof.append((n, unit(e), np.asarray(p['pivo'], float), np.radians(min(l)), np.radians(max(l))))
        s.lo, s.hi = np.array([d[3] for d in s.dof]), np.array([d[4] for d in s.dof])

    def fk(s, th):
        N = len(th)
        R, T, W, Q = np.broadcast_to(np.eye(3), (N, 3, 3)), np.zeros((N, 3)), [], []
        for d, (_, e, p, _, _) in enumerate(s.dof):
            W.append(R @ e)
            Q.append(R @ p + T)
            G = giro(e, th[:, d])
            T = T + np.einsum('nij,nj->ni', R, p - G @ p)
            R = R @ G
        return R, T, np.stack(W, 1), np.stack(Q, 1)

    def resolve(s, alvo, ref, firme=.45, rumo=None, quer=None, frouxo=.25, voltas=40, th0=None, prende=True, meio=()):
        """alvo N x 3 (referencial do corpo); ref = pose preferida (D ou N x D); firme = quanto cada junta pode sair dela (radianos);
        rumo = direção da última peça na pose zero, quer = a direção pedida; frouxo = folga dessa direção. prende=False ignora o ponto;
        meio = [(peça, N x 3, folga em metros)]: onde a junta dessa peça deve passar"""
        N, D = len(alvo), len(s.dof)
        ref = np.broadcast_to(ref, (N, D))
        th = np.clip(ref if th0 is None else np.broadcast_to(th0, (N, D)), s.lo, s.hi).copy()
        kr, w2 = np.broadcast_to(1 / np.asarray(firme, float) ** 2, (D,)), prende / .00004 ** 2
        mg, I, kl = np.minimum(np.radians(4), (s.hi - s.lo) / 4), np.arange(D), 1 / np.radians(1.5) ** 2
        for v in range(voltas):
            R, T, W, Q = s.fk(th)
            x = R @ s.ponta + T
            J = np.cross(W, x[:, None] - Q)
            r = alvo - x
            r = r * np.minimum(1, .025 / np.maximum(np.linalg.norm(r, axis=1), 1e-9))[:, None]
            A = w2 * J @ J.transpose(0, 2, 1)
            g = w2 * np.einsum('ndi,ni->nd', J, r) + kr * (ref - th)
            if rumo is not None:
                u = R @ rumo
                K = np.cross(W, u[:, None])
                A = A + K @ K.transpose(0, 2, 1) / frouxo ** 2
                g = g + np.einsum('ndi,ni->nd', K, quer - u) / frouxo ** 2
            for nome, X, folga in meio:
                k = s.corte[nome]
                K = np.cross(W[:, :k], Q[:, k][:, None] - Q[:, :k])
                A[:, :k, :k] = A[:, :k, :k] + K @ K.transpose(0, 2, 1) / folga ** 2
                g[:, :k] = g[:, :k] + np.einsum('ndi,ni->nd', K, X - Q[:, k]) / folga ** 2
            sobra, falta = np.maximum(0, th - (s.hi - mg)), np.maximum(0, s.lo + mg - th)
            A[:, I, I] += kr + kl * ((sobra + falta) > 0) + 1e-3
            d = np.linalg.solve(A, (g + kl * (falta - sobra))[..., None])[..., 0]
            d = d * np.minimum(1, .45 / np.maximum(np.abs(d).max(1), 1e-9))[:, None]
            th = np.clip(th + d, s.lo, s.hi)
        R, T, _, _ = s.fk(th)
        return th, np.linalg.norm(R @ s.ponta + T - alvo, axis=1) * prende

    def solta(s, th):
        """{peça: N x eixos}"""
        return {n: th[:, s.corte[n]:s.corte[n] + sum(d[0] == n for d in s.dof)] for n in s.nomes}


# ------------------------------------------------------------------ o andar
class Andar:
    def __init__(s, plano, esq, altura, afunda=None):
        s.pl, s.e, s.L, s.chao = plano, esq, esq.L, altura
        s.sem, s.dur = int(plano.get('semente', 1)), float(plano['dur'])
        s.afunda = plano.get('afunda', .0020 if afunda is None else afunda)
        s.jan = s.janelas()
        antes = max([.4] + [.4 - j['t0'] for j in s.jan])                 # a conta começa antes do primeiro quadro: entra já andando
        s.n0 = int(np.ceil(antes / DT))
        s.t = np.arange(-s.n0, int(round((s.dur + .7) / DT)) + 1) * DT
        s.obj, s.ev = {}, []
        s.alto = Trilha(plano.get('alto', ALTO))
        s.corpo = Trilha(np.zeros(6))                                     # gestos do corpo: x, y, z (m, no rumo do bicho), rola, arfa, gira (graus)
        s.rumo = Trilha(plano.get('rumo', 0.))
        for g in plano.get('vira', []):
            s.rumo.vai(*g)
        s.gp = {i: [] for i in range(8)}                                   # gestos de pata
        s.pende = {p: Trilha(PENDE[int(p[1])]) for p in PATAS}
        ab = np.array(plano.get('abre', (1., 1.)))
        s.pisa = {p: np.array([LADO[p[0]] * PISA[int(p[1])][0], PISA[int(p[1])][1]]) * ab for p in PATAS}
        s.trajeto()
        s.ap = {p: [[-1e3, 1e3, None]] for p in PATAS}                     # apoios: [encosta, levanta, ponto]
        s.voo = {p: [] for p in PATAS}                                     # voos: [levanta, encosta, altura, curva para o lado]; o voo q liga o apoio q ao q + 1
        s.rg = acaso(s.sem, 11)
        s.parado()
        s.pontos()
        for j in s.jan:
            s.passadas(j)
            s.arrancos(j)
            s.pontos()
        s.c = s.carga_bruta()
        s.atitude()

    def i(s, t):
        return int(np.clip(round(t / DT) + s.n0, 0, len(s.t) - 1))

    def h(s, x, y, t=0.):
        return np.asarray(s.chao(x, y, t), float)

    # ---- 1. por onde e a que velocidade
    def janelas(s):
        p, J = np.array(s.pl.get('inicio', (0, 0)), float), []
        for tr in s.pl.get('andar', []):
            de, ate = np.array(tr.get('de', p), float), np.array(tr['ate'], float)
            D, v = float(np.linalg.norm(ate - de)), tr['vel']
            ta, tb = tr.get('arranca', .36), tr.get('freia', .05)
            T = D / v + (ta + tb) / 2
            t0 = tr['chega'] - T if 'chega' in tr else tr['t']
            J.append(dict(t0=t0, t1=t0 + T, d=(ate - de) / D, D=D, de=de, ate=ate, V=v, ta=ta, tb=tb, passo=tr.get('passo', 1.), pulso=tr.get('pulso', 1.), ar=tr.get('ar', 1.), varia=tr.get('varia', .14)))
            p = ate
        return J

    def trajeto(s):
        t, rg = s.t, acaso(s.sem, 7)
        s.base = np.repeat(np.array(s.jan[0]['de'] if s.jan else s.pl.get('inicio', (0, 0)), float)[None], len(t), 0)
        s.dir, s.andou = np.zeros((len(t), 2)), np.zeros(len(t))
        s.dir[:] = s.jan[0]['d'] if s.jan else (-1., 0.)
        for j in s.jan:
            n = gauss(rg.normal(size=len(t)), .22)
            liso = j['V'] * suave((t - j['t0']) / j['ta']) * (1 - suave((t - j['t1'] + j['tb']) / j['tb']))
            v = liso * (1 + j['varia'] * n / n.std())
            j['v'] = v * liso.sum() / v.sum()
            j['s'] = np.minimum(np.cumsum(j['v']) * DT, j['D'])
            m = t >= j['t0']
            s.base[m], s.dir[m] = j['de'] + j['s'][m, None] * j['d'], j['d']
            s.andou += j['s']
        f = rg.uniform(0, 2 * np.pi, 2)                                    # o rumo passeia um pouco, e só enquanto anda
        q = s.andou / s.L
        vag = 1.3 * np.sin(2 * np.pi * q / 1.9 + f[0]) + 1.5 * np.sin(2 * np.pi * q / 4.3 + f[1])
        s.yaw = s.rumo(t) + (vag - vag[-1]) * s.pl.get('passeia', 1.)
        s.desvio = np.zeros(len(t))                                        # arrancos: quanto o corpo está à frente do andar liso

    def centro(s, t):
        """posição do centro do casco (x, y) e rumo, no instante t"""
        k = s.i(t)
        return s.base[k] + s.desvio[k] * s.dir[k], np.radians(s.yaw[k])

    def neutro(s, p, t):
        c, a = s.centro(t)
        x, y = s.pisa[p]
        return c + np.array([x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)])

    # ---- 2. quando cada pata levanta e encosta
    def marcha(s, j):
        vL = j['V'] / s.L
        lam, ar = np.interp(vL, VEL, PASSO) * s.L * j['passo'], np.interp(vL, VEL, NO_AR) * j['ar']
        no_ar = min(ar * j['V'] / lam, .55)
        a = np.radians(s.yaw[s.i(j['t0'])])
        frente = 'E' if j['d'] @ [np.cos(a), np.sin(a)] > 0 else 'D'
        enc = {p: ENCOSTA['frente' if p[0] == frente else 'tras'][int(p[1])] for p in PATAS}
        return lam, ar, no_ar, (1 - no_ar) * lam, frente, enc

    def parado(s):
        """parado é como se tivesse congelado no meio de uma passada, na fase em que as oito estão no chão: nunca simétrico"""
        j = s.jan[0] if s.jan else dict(V=.096, d=np.array([-1., 0.]), passo=1., ar=1., t0=0.)
        lam, _, no_ar, E, _, enc = s.marcha(j)
        k = s.pl.get('assimetria', .8)
        s.adiante = {p: k * (E / 2 - min((.375 - enc[p]) % 1, 1 - no_ar) * lam) + s.rg.normal(0, .0015) for p in PATAS}

    def passadas(s, j):
        lam, ar, no_ar, E, frente, enc = s.marcha(j)
        sai = {p: (enc[p] - no_ar) % 1 for p in PATAS}
        j.update(lam=lam, E=E, f=j['V'] / lam, no_ar=no_ar, ar_s=ar, frente=frente)
        adiante = {p: float((s.ap[p][-1][2] - s.neutro(p, j['t0'])) @ j['d']) for p in PATAS}
        prim = {p: np.clip(adiante[p] + E / 2, .003, .85 * lam) for p in PATAS}      # quanto o corpo anda até a pata ficar para trás
        fase0 = np.angle(sum(np.exp(2j * np.pi * (sai[p] - prim[p] / lam)) for p in PATAS)) / (2 * np.pi)
        m = (s.t >= j['t0']) & (s.t <= j['t1'])
        tm, sm = s.t[m], j['s'][m]
        arco = np.interp(j['V'] / s.L, VEL, LEVANTA)
        for p in PATAS:
            d, n = prim[p], 0
            while d < j['D'] - .10 * E:
                t_sai = float(np.interp(d, sm, tm))
                t_enc = t_sai + float(np.clip(ar * s.rg.uniform(.80, 1.28), .06, .5))
                s.ap[p][-1][1] = t_sai
                s.voo[p].append([t_sai, t_enc, arco * s.rg.uniform(.85, 1.2), float(np.clip(s.rg.normal(0, .0022), -.005, .005))])
                s.ap[p].append([t_enc, 1e3, None])
                d_enc = float(np.interp(t_enc, tm, sm))
                while True:                                                # próxima saída pelo relógio da marcha, com desencontro
                    alvo = (n + sai[p] - fase0) * lam + float(np.clip(s.rg.normal(0, SOLTO), -.1, .1)) * lam
                    n += 1
                    if alvo > d_enc + .55 * E:
                        break
                d = alvo
            v = s.voo[p][-1] if s.voo[p] else None
            if v and v[0] < j['t1'] < v[1]:                                # parou com a pata no ar: ela termina logo
                v[1] = max(v[0] + .07, min(v[1], j['t1'] + .07))
                s.ap[p][-1][0] = v[1]

    # ---- 3. o corpo anda aos arrancos, empurrado por quem está no chão
    def carga_bruta(s):
        C = np.zeros((len(s.t), 8))
        for i, p in enumerate(PATAS):
            for a, b, _ in s.ap[p]:
                T = b - a
                on, off = min(.085, .35 * T), min(.055, .25 * T)
                C[:, i] += suave((s.t - a) / on) * (1 - suave((s.t - b + off) / off))
        return np.clip(C, 0, 1)

    def arrancos(s, j):
        m = (s.t >= j['t0']) & (s.t <= j['t1'])
        amp = np.interp(j['V'] / s.L, VEL, PULSO) * j['pulso']
        peso = np.array([.8 if p[0] == j['frente'] else 1.35 for p in PATAS])        # quem está atrás empurra mais
        n = gauss(s.carga_bruta() @ peso, .026)
        n = n - gauss(n, .25 / max(j['f'], .5))
        n = np.clip(n / max(n[m].std(), 1e-6), -1.7, 1.9) * .75
        x = np.cumsum(j['v'] * amp * n * m) * DT
        u = np.clip((s.t - j['t0']) / (j['t1'] - j['t0']), 0, 1)
        s.desvio = s.desvio + np.where(m, x - u * x[m][-1], 0)

    # ---- 4. onde cada pata pisa
    def pontos(s):
        rg = acaso(s.sem, 23, len([1 for p in PATAS for l in s.ap[p] if l[2] is not None]))
        falta = sorted([(l[0], i, k) for i, p in enumerate(PATAS) for k, l in enumerate(s.ap[p]) if l[2] is None])
        for _, i, k in falta:
            p, l = PATAS[i], s.ap[PATAS[i]][k]
            if l[0] < -900:
                F = s.neutro(p, s.t[0]) + s.adiante[p] * s.dir[0] + np.clip(rg.normal(0, .002, 2), -.004, .004)
            else:
                para = [j['t1'] for j in s.jan if l[0] - .2 <= j['t1'] < l[1]]
                if l[1] > 900 and para:                                     # vai descansar aqui: fica perto da pose de descanso
                    F = .35 * s.neutro(p, l[0]) + .65 * s.neutro(p, para[0])
                else:                                                       # no meio do que o corpo vai andar por cima dela
                    F = .5 * (s.neutro(p, l[0]) + s.neutro(p, min(l[1], s.t[-1])))
                F = F + np.clip(rg.normal(0, .0022, 2), -.005, .005)
            viz = [m[2] for q in PATAS if q != p for m in s.ap[q] if m[2] is not None and m[0] <= max(l[0], s.t[0]) < m[1]]
            l[2] = s.firme(F, viz, l[0])

    def firme(s, F, viz, t):
        """procura em volta do ponto pedido um lugar que segure: foge de rampa íngreme, de quina e de pé vizinho"""
        g = np.arange(-.018, .0181, .003)
        X, Y = [q.ravel() for q in np.meshgrid(g, g)]
        k = np.hypot(X, Y) < .0185
        x, y, e, t = F[0] + np.r_[0., X[k]], F[1] + np.r_[0., Y[k]], .004, max(t, 0.)
        z, a, b, c, d = s.h(x, y, t), s.h(x + e, y, t), s.h(x - e, y, t), s.h(x, y + e, t), s.h(x, y - e, t)
        inc, quina = np.hypot(a - b, c - d) / (2 * e), (4 * z - a - b - c - d) / e
        custo = (np.hypot(x - F[0], y - F[1]) / .010) ** 2 + np.maximum(0, inc - .22) ** 2 / .16 ** 2 + np.maximum(0, quina - .5) ** 2
        for v in viz:
            custo = custo + np.maximum(0, .016 - np.hypot(x - v[0], y - v[1])) ** 2 / .004 ** 2
        q = int(np.argmin(custo))
        return np.array([x[q], y[q]])

    # ---- 5. altura e inclinação do corpo
    def chao_sob(s, c, a):
        """plano do chão sob o bicho (altura no centro, subida para x e y do bicho) e a altura em que a barriga começaria a raspar"""
        P = np.array([s.pisa[p] for p in PATAS] + [(.03 * x, .022 * y) for x in (-1, 0, 1) for y in (-1, 0, 1)])
        ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]
        onde = lambda P: s.h(c[:, :1] + P[:, 0] * ca - P[:, 1] * sa, c[:, 1:2] + P[:, 0] * sa + P[:, 1] * ca, 0.)
        q = onde(P) @ np.linalg.pinv(np.c_[np.ones(len(P)), P]).T
        g = np.array([(u, v) for u in np.linspace(-.036, .036, 9) for v in np.linspace(-.030, .030, 7)])
        fundo = -BARRIGA * np.sqrt(np.clip(1 - (g[:, 0] / .041) ** 2 - ((g[:, 1] - .006) / .034) ** 2, .02, 1))
        return q, (onde(g) - fundo).max(1)

    def atitude(s):
        t, c, a, C = s.t, s.base + s.desvio[:, None] * s.dir, np.radians(s.yaw), s.c
        q, raspa = s.chao_sob(c, a)
        q = gauss(q, .055)
        # o que os apoios fazem com o corpo: mais pata no chão segura mais alto; apoio só de um lado derruba o outro
        tot, pes = np.maximum(C.sum(1), .5), np.zeros((len(t), 8, 2))
        for i, p in enumerate(PATAS):
            for A, B, F in s.ap[p]:
                pes[(t >= A) & (t <= B), i] = F
        rel, ca, sa = pes - c[:, None], np.cos(a)[:, None], np.sin(a)[:, None]
        cx = ((rel[..., 0] * ca + rel[..., 1] * sa) * C).sum(1) / tot
        cy = ((rel[..., 1] * ca - rel[..., 0] * sa) * C).sum(1) / tot
        anda, frente = np.zeros(len(t)), np.zeros(len(t))
        for j in s.jan:
            sobe = suave((t - j['t0']) / .30)
            anda = np.maximum(anda, sobe * (1 - suave((t - j['t1'] + .03) / .05)))
            frente = frente + (LADO[j['frente']] - frente) * sobe              # parou, a inclinação fica como estava: nada volta sozinho ao meio
        ciclo = 1 / max([j['f'] for j in s.jan] + [1.5])

        def vaivem(x):
            x = gauss(x - gauss(x, .5 * ciclo), .016)
            k = x[anda > .5].std() if (anda > .5).sum() > 50 else 1.
            return np.clip(x / max(k, 1e-9), -2, 2) * anda * s.pl.get('balanco', 1.)
        nz, nx, ny = vaivem(tot), vaivem(cx), vaivem(cy)
        s.bob = mola(nz, 9., .85) * .00085                                # uns 3 mm de cima a baixo (0,03 a 0,05 L)
        s.gesto = g = s.corpo(t)
        z = q[:, 0] + s.alto(t) + .0013 * anda + s.bob + g[:, 2]
        r = int(.11 / DT)
        falta = np.maximum(0, raspa + .0055 - z)
        falta = np.max(np.stack([np.roll(falta, d) for d in range(-r, r + 1, 3)]), 0)   # ergue antes de chegar no obstáculo
        z = z + gauss(falta, .05)
        s.rola = np.degrees(np.arctan(q[:, 1])) * .92 + mola(nx, 8., .85) * .7 + 2.4 * frente + g[:, 3]    # o lado que vai na frente um pouco mais alto
        s.arfa = -np.degrees(np.arctan(q[:, 2])) * .85 + mola(ny, 8., .85) * .6 + s.pl.get('arfa', FRENTE) + g[:, 4]
        s.gira = s.yaw + mola(nx * .5 - ny * .5, 6., .9) * .45 + g[:, 5]
        ly = mola(ny, 7., .9) * .0007
        ca, sa = ca[:, 0], sa[:, 0]
        s.pos = np.c_[c[:, 0] + g[:, 0] * ca - (g[:, 1] + ly) * sa, c[:, 1] + g[:, 0] * sa + (g[:, 1] + ly) * ca, z]
        s.anda_, b = anda, np.radians
        s.Rc = giro((0, 0, 1), b(s.gira)) @ giro((0, 1, 0), -b(s.rola)) @ giro((1, 0, 0), -b(s.arfa))

    # ---- 6. a ponta de cada pata no mundo
    def ponta(s, i, k):
        """k = índices da grade de tempo. Devolve N x 3 e firme (N)"""
        p, t, ap = PATAS[i], s.t[k], s.ap[PATAS[i]]
        X, firme, rg = np.zeros((len(k), 3)), np.zeros(len(k), bool), acaso(s.sem, 41, i)
        fundo = [s.afunda * rg.uniform(.8, 1.25) for _ in ap]
        alt = [float(s.h(l[2][0], l[2][1], max(l[0], 0.))) for l in ap]
        for q, (a, b, F) in enumerate(ap):
            m = (t >= a) & (t <= b)
            firme |= m
            d = fundo[q] * (1 - np.exp(-np.maximum(t[m] - a, 0) / .022)) if a > -900 else fundo[q]
            X[m, 0], X[m, 1], X[m, 2] = F[0], F[1], alt[q] - d
        for q, (a, b, arco, curva) in enumerate(s.voo[p]):
            m = (t > a) & (t < b)
            if m.any():
                X[m] = s.arco((t[m] - a) / (b - a), np.r_[ap[q][2], alt[q] - fundo[q]], np.r_[ap[q + 1][2], alt[q + 1]], arco, curva=curva)
        for ge in s.gp[i]:                                                 # gesto de pata: movimentos em fila, cada um com hora
            q = next(q for q in range(len(ap) - 1, -1, -1) if ap[q][0] <= ge[0][0])
            P0 = np.r_[ap[q][2], alt[q] - fundo[q]]
            for n, (t0, t1, B, alto, cava) in enumerate(ge):
                B = P0c if B is None else np.asarray(B, float)
                if n == 0:
                    P0c = P0.copy()
                    B = P0c if B is None else B
                m = (t > t0) & (t <= t1)
                u = (t[m] - t0) / (t1 - t0)
                if cava is None:
                    X[m] = s.arco(u, P0, B, alto, folga=.002)
                    P0 = B.copy()
                else:                                                       # arrasta com a ponta dentro da areia
                    xy = P0[:2] + (B[:2] - P0[:2]) * (suave(u) * .6 + larga(u) * .4)[:, None]
                    X[m] = np.c_[xy, s.h(xy[:, 0], xy[:, 1], t0) - cava * np.sin(np.pi * np.clip(u * .9 + .05, 0, 1)) ** .5]
                    P0 = np.r_[B[:2], float(s.h(B[0], B[1], t0)) - cava * np.sin(np.pi * .95) ** .5]
                firme[m] = False
                m = (t > t1) & (t <= ap[q][1])
                X[m], firme[m] = P0, n == len(ge) - 1
        return X, firme

    def arco(s, u, A, B, alto, folga=.0045, curva=0.):
        """a ponta raspa a areia ao sair, sobe, passa por cima do que houver e espeta de cima para baixo"""
        calombo = lambda u: np.clip(u, 0, 1) ** 1.25 * (1 - np.clip(u, 0, 1)) ** .95 / (.5682 ** 1.25 * .4318 ** .95)
        v = np.linspace(0, 1, 41)
        hv, bv = suave(v / .93), calombo(v)
        cx = A[:2] + (B[:2] - A[:2]) * hv[:, None]
        sobe = s.h(cx[:, 0], cx[:, 1], 0.) + folga * np.minimum(1, 2 * bv) - (A[2] + (B[2] - A[2]) * hv)
        m = (v > .14) & (v < .93)
        alto = max(alto, float((sobe[m] / np.maximum(bv[m], .12)).max()))
        hu, lado = suave(u / .93)[:, None], unit(np.array([A[1] - B[1], B[0] - A[0]]) + 1e-9)
        return np.c_[A[:2] + (B[:2] - A[:2]) * hu + lado * curva * np.sin(np.pi * hu) ** 2, A[2] + (B[2] - A[2]) * hu[:, 0] + alto * calombo(u)]


# ------------------------------------------------------------------ juntas: dos pés para os ângulos
def pata_no_plano(alvo, anca, cima, L, pende, sg, vel=None):
    """a pata mora num plano quase em pé que passa pela anca e pelo pé. Devolve onde ficam o joelho e a raiz do dáctilo (N x 3, referencial do corpo).
    L = (mero, carpo + própodo, dáctilo); pende = graus que o joelho cai para a frente do bicho; vel = velocidade da ponta vista do corpo"""
    d, pe = alvo - anca, lambda p, q: (p * q).sum(1)[:, None]
    m = np.linalg.norm(d, axis=1)
    a = d / m[:, None]
    b, i = unit(cima - pe(cima, a) * a), np.radians(pende) * np.ones(len(d))
    b = b * np.cos(i)[:, None] + sg * np.cross(a, b) * np.sin(i)[:, None]
    n = np.cross(a, b)
    u2 = unit(cima - pe(cima, n) * n)
    u1 = unit(a - pe(a, u2) * u2)
    x, y = pe(d, u1)[:, 0], pe(d, u2)[:, 0]
    # dáctilo quase em pé perto do corpo, deitando para fora quando a pata estica; no ar a ponta fica para trás do movimento
    th = np.radians(np.interp(x / sum(L), [.10, .45, .62, .80, 1.], [-14., -6., 6., 24., 46.]))
    if vel is not None:
        th = th - np.clip(.55 * pe(vel, u1)[:, 0], -.32, .32)
    beta, longe = np.arctan2(x, -y), .99 * (L[0] + L[1])
    folga = np.arccos(np.clip((m ** 2 + L[2] ** 2 - longe ** 2) / (2 * L[2] * m), -1, 1))
    for _ in range(30):
        th = np.clip(th, beta - folga, beta + folga)                        # a pata tem de alcançar
        A = np.c_[x - L[2] * np.sin(th), y + L[2] * np.cos(th)]
        D = np.linalg.norm(A, axis=1)
        f = np.arctan2(A[:, 1], A[:, 0]) + np.arccos(np.clip((L[0] ** 2 + D ** 2 - L[1] ** 2) / (2 * L[0] * D), -1, 1))
        K = L[0] * np.c_[np.cos(f), np.sin(f)]
        dobra = np.arctan2(A[:, 0] - K[:, 0], K[:, 1] - A[:, 1]) - th        # maior que zero: ponta virada para dentro
        th = th + .5 * (dobra - np.clip(dobra, np.radians(-7), np.radians(44)))   # o dáctilo quase não dobra para fora
    return anca + K[:, :1] * u1 + K[:, 1:] * u2, anca + A[:, :1] * u1 + A[:, 1:] * u2


def pose_neutra(cad, alvo, meio, cima, semente):
    """melhor jeito de pôr joelho, tornozelo e ponta nos lugares. Tenta muitos começos porque a pose zero pode ser a do bicho encolhido"""
    rg, D = acaso(semente, 77), len(cad.dof)
    ini = np.vstack([np.clip(np.zeros(D), cad.lo, cad.hi)[None], rg.uniform(cad.lo, cad.hi, (200, D)) * .9])
    n = len(ini)
    rep = [(q, np.repeat(x, n, 0), f) for q, x, f in meio]
    th, er = cad.resolve(np.repeat(alvo[None], n, 0), 0., firme=3., voltas=80, th0=ini, meio=rep)
    _, _, W, Q = cad.fk(th)
    fora = sum(np.linalg.norm(Q[:, cad.corte[q]] - x, axis=1) for q, x, _ in rep)
    mg = np.radians(6)
    limite = (np.maximum(0, th - cad.hi + mg) + np.maximum(0, cad.lo + mg - th)).sum(1) / mg
    q = int(np.argmin(np.maximum(0, er - .0002) * 3e4 + fora * 1e3 + limite * 1.5 + .25 * (th ** 2).sum(1)))
    k = cad.corte[cad.nomes[2]]                                            # junta mero-carpo: o joelho
    return th[q], dict(erro=float(er[q]), joelho_mm=float(1000 * (Q[q, k] - Q[q, 0]) @ cima), fora_mm=float(1000 * fora[q]), graus=np.degrees(th[q]).round(0).tolist())


def patas_ang(A, k):
    """ângulos das oito patas nos instantes k"""
    e, ang, erro = A.e, {}, {}
    pos, Rc, cima = A.pos[k], A.Rc[k], A.Rc[k][:, 2]
    pts, ap, todos = np.zeros((len(k), 8, 3)), np.zeros((len(k), 8), bool), np.arange(len(A.t))
    b = np.radians(FRENTE)
    cima0 = np.array([0., -np.sin(b), np.cos(b)])                          # o mundo visto do corpo na pose em pé
    Rn = giro((1, 0, 0), -b)[0]
    for i, p in enumerate(PATAS):
        nomes, sg = [f'pata_{p}_{q}' for q in PARTES], LADO[p[0]]
        ponta = np.array(e.p[nomes[-1]]['ponta'], float)
        cad = Cadeia(e, nomes, ponta)
        X, firme_ = A.ponta(i, todos)
        vel = np.gradient(gauss(np.einsum('nji,nj->ni', A.Rc, X - A.pos), .012), DT, axis=0)[k]     # velocidade da ponta vista do corpo
        pts[:, i], ap[:, i] = X[k], firme_[k]
        alvo = np.einsum('nji,nj->ni', Rc, pts[:, i] - pos)
        J = {q: np.array(e.p[f'pata_{p}_{q}']['pivo'], float) for q in PARTES}
        L = [np.linalg.norm(J['carpo'] - J['mero']), np.linalg.norm(J['dactilo'] - J['carpo']), np.linalg.norm(ponta - J['dactilo'])]
        passa = lambda al, ci, pe, v=None: [(nomes[q], x, .0015) for q, x in zip((2, 4), pata_no_plano(al, J['mero'], ci, L, pe, sg, v))]
        n0 = Rn.T @ np.array([*(PISA[int(p[1])] * np.array([sg, 1.])), -ALTO])
        ref, inf = pose_neutra(cad, n0, passa(n0[None], cima0[None], PENDE[int(p[1])]), cima0, A.sem)
        meio = passa(alvo, cima, A.pende[p](A.t[k]), vel)
        firm, visto = [], set()
        for n, *_ in cad.dof:
            firm.append(.25 if n.endswith('propodo') else 1.4 if n not in visto else .9)
            visto.add(n)
        th, er = cad.resolve(alvo, ref, firme=np.array(firm), meio=meio)
        ang.update(cad.solta(th))
        _, _, _, Q = cad.fk(th)
        fora = [np.linalg.norm(Q[:, cad.corte[q]] - x, axis=1).max() for q, x, _ in meio]
        erro[p] = dict(inf, pior_mm=float(1000 * er.max()), estica=float((np.linalg.norm(alvo - J['mero'], axis=1) / sum(L)).max()), joelho_fora_mm=[round(float(1000 * f), 1) for f in fora],
                       no_limite=float(((th > cad.hi - .01) | (th < cad.lo + .01)).any(1).mean()))
    return ang, erro, pts, ap


# ------------------------------------------------------------------ pinças
CESTO = dict(pos=(.012, -.068, .0045), rumo=(-.44, -.55, -.71), abre=5.)           # baixas, pontas quase juntas na frente da boca
CARREGA = dict(pos=(.019, -.072, .027), rumo=(-.34, -.52, -.78), abre=13.)


class Pinca:
    """a ponta da pinça em coordenadas do bicho: x para fora do lado dela, y (negativo = frente), altura acima do chão"""
    def __init__(s, A, lado, pose):
        s.A, s.lado, s.sg = A, lado, LADO[lado]
        s.pos, s.rumo, s.abre = Trilha(pose['pos']), Trilha(pose['rumo']), Trilha(pose['abre'])
        s.trava, s.alvo = Trilha(0.), Trilha((0., 0., 0.))                  # trava = 1: a ponta obedece a um ponto do mundo

    def pose(s, t0, dur, pose, jeito='suave'):
        for q in ('pos', 'rumo', 'abre'):
            if pose.get(q) is not None:
                getattr(s, q).vai(t0, dur, pose[q], jeito)
        return t0 + dur

    def mundo(s):
        """trajetória da ponta e direção da palma no mundo, em toda a grade de tempo"""
        A, t = s.A, s.A.t
        P, D = s.pos(t) * [s.sg, 1, 1], unit(s.rumo(t)) * [s.sg, 1, 1]
        B = np.zeros((len(t), 3))
        for j in A.jan:                                                      # inércia: não acompanha os arrancos do corpo; a de trás do movimento balança mais
            u = suave((t - j['t0']) / .3) * (1 - suave((t - j['t1'] + .01) / .05))
            rg = acaso(A.sem, 51, s.sg > 0)
            f, (f0, f1) = np.cumsum(j['v']) * DT / j['lam'], rg.uniform(0, 1, 2)
            amp = A.pl.get('balanco_pinca', {}).get(s.lado, .0018 if s.lado == j['frente'] else .0042)
            vai = -.75 * A.desvio + amp * np.sin(2 * np.pi * (f + f0)) + .35 * amp * np.sin(2 * np.pi * (2 * f + f1))
            B[:, :2] += (vai * u)[:, None] * j['d']
            B[:, 2] += u * (.0016 * np.sin(2 * np.pi * (f + f0 + .2)) + .0014)
        ca, sa = np.cos(np.radians(A.gira)), np.sin(np.radians(A.gira))
        x, y = A.pos[:, 0] + P[:, 0] * ca - P[:, 1] * sa + B[:, 0], A.pos[:, 1] + P[:, 0] * sa + P[:, 1] * ca + B[:, 1]
        W = np.c_[x, y, gauss(A.h(x, y, 0.), .05) + P[:, 2] + B[:, 2] + .5 * A.bob]
        for j in A.jan:                                                      # ao arrancar, a pinça que descansava na areia só sai um instante depois do corpo
            k0 = A.i(j['t0'])
            if j['t0'] > A.t[0] + .3 and P[k0, 2] < .012:
                w = (1 - suave((t - j['t0'] - (.26 if s.lado == j['frente'] else .16)) / .2)) * (t >= j['t0'])
                W = W + (W[k0] - W) * w[:, None]
        W = W + (s.alvo(t) - W) * np.clip(s.trava(t), 0, 1)[:, None]
        return W, np.c_[D[:, 0] * ca - D[:, 1] * sa, D[:, 0] * sa + D[:, 1] * ca, D[:, 2]]


def pega(esq, lado):
    """meio entre as duas pontas da pinça, na pose zero"""
    return np.array(esq.p[f'pinca_{lado}_palma'].get('pega', esq.p[f'pinca_{lado}_dedo']['ponta']), float)


def dedo_ang(esq, lado, graus):
    """ângulo do dedo que dá a abertura pedida, contada a partir de fechado. Fechado é o limite em que as pontas ficam mais perto"""
    d = esq.p[f'pinca_{lado}_dedo']
    lim, piv, pt = np.radians(d['limites'][0]), np.array(d['pivo'], float), np.array(d['ponta'], float)
    fixa = 2 * pega(esq, lado) - pt
    longe = [np.linalg.norm(giro(unit(d['eixos'][0]), a)[0] @ (pt - piv) + piv - fixa) for a in lim]
    f = int(np.argmin(longe))
    return np.clip(lim[f] + np.sign(lim[1 - f] - lim[f]) * np.radians(graus), min(lim), max(lim))


def pincas_ang(A, k):
    e, ang, erro, sai = A.e, {}, {}, {}
    pos, Rc = A.pos[k], A.Rc[k]
    for lado in 'ED':
        nomes = [f'pinca_{lado}_{q}' for q in ('base', 'mero', 'carpo', 'palma')]
        pg = pega(e, lado)
        cad, rumo0 = Cadeia(e, nomes, pg), unit(pg - np.array(e.p[nomes[-1]]['pivo'], float))
        W, D = A.pin[lado].mundo()
        alvo, quer = np.einsum('nji,nj->ni', Rc, W[k] - pos), np.einsum('nji,nj->ni', Rc, D[k])
        firm = np.array([dict(base=.35, mero=.6, carpo=.7, palma=.6)[n.split('_')[-1]] for n, *_ in cad.dof])
        b = np.radians(FRENTE)
        al = giro((1, 0, 0), -b)[0].T @ (np.array(CESTO['pos']) * [LADO[lado], 1, 1] - [0, 0, ALTO])
        qu = giro((1, 0, 0), -b)[0].T @ unit(np.array(CESTO['rumo']) * [LADO[lado], 1, 1])
        ini = np.vstack([np.zeros(len(cad.dof))[None], acaso(A.sem, 88).uniform(cad.lo, cad.hi, (200, len(cad.dof))) * .8])
        th, er = cad.resolve(np.repeat(al[None], len(ini), 0), 0., firme=2., rumo=rumo0, quer=np.repeat(qu[None], len(ini), 0), frouxo=.4, voltas=70, th0=ini)
        custo = np.maximum(0, er - .0003) * 3e4 + (1 - ((cad.fk(th)[0] @ rumo0) * qu).sum(1)) * 4 + (th ** 2).sum(1) * .25
        ref = th[int(np.argmin(custo))]
        th, er = cad.resolve(alvo, ref, firme=firm, rumo=rumo0, quer=quer, frouxo=.22)
        ang.update(cad.solta(th))
        ang[f'pinca_{lado}_dedo'] = dedo_ang(e, lado, A.pin[lado].abre(A.t)[k])[:, None]
        torto = np.degrees(np.arccos(np.clip(((cad.fk(th)[0] @ rumo0) * quer).sum(1), -1, 1)))
        erro[lado] = dict(pior_mm=float(1000 * er.max()), torto_graus=float(torto.max()), ref=np.degrees(ref).round(0).tolist())
        sai[lado] = W[k]
    return ang, erro, sai


# ------------------------------------------------------------------ rosto: olho em pé, boca e antenas quietas
class Rosto:
    def __init__(s, A):
        s.A = A
        s.recolhe = {l: Trilha(0.) for l in 'ED'}                            # 0 em pé, 1 no encaixe
        s.mira = {l: Trilha((0., 0.)) for l in 'ED'}                          # graus: para a frente, para fora
        s.boca, s.ante, s.antu = Trilha(0.), {l: Trilha((0., 0.)) for l in 'ED'}, {l: Trilha((0., 0.)) for l in 'ED'}

    def ang(s, k):
        A, e, t, r = s.A, s.A.e, s.A.t[k], {}
        for l in 'ED':
            n = f'olho_{l}'
            if n in e.p and e.eixos(n):                                       # a haste aponta para o céu do mundo, não para o teto do casco
                p = e.p[n]
                pt = np.array(p.get('ponta', p.get('fim', np.add(p['pivo'], [0, 0, .01]))), float)
                cad, rumo = Cadeia(e, [n], pt), unit(pt - np.array(p['pivo'], float))
                mi = np.radians(s.mira[l](t))
                fr, fo = np.radians(6) + mi[:, 0], np.radians(13) + mi[:, 1]
                a = np.radians(A.gira[k])
                h = np.c_[LADO[l] * np.sin(fo), -np.sin(fr), np.ones(len(k))]
                w = unit(np.c_[h[:, 0] * np.cos(a) - h[:, 1] * np.sin(a), h[:, 0] * np.sin(a) + h[:, 1] * np.cos(a), h[:, 2]])
                quer = np.einsum('nji,nj->ni', A.Rc[k], w)
                v, _ = cad.resolve(np.repeat(pt[None], len(k), 0), 0., firme=3., rumo=rumo, quer=quer, frouxo=.05, voltas=25, prende=False)
                lim, rec = np.radians(p['limites'][0]), np.clip(s.recolhe[l](t), 0, 1)
                fecha = lim[int(np.argmax(np.abs(lim)))] * .97
                v[:, 0] = v[:, 0] * (1 - rec) + fecha * rec
                v[:, 1:] *= (1 - rec)[:, None]
                r[n] = v
            for n, tr in ((f'antena_{l}', s.ante[l]), (f'antenula_{l}', s.antu[l])):
                if n in e.p and e.eixos(n):
                    lim = np.radians(e.p[n]['limites'])
                    v = np.zeros((len(k), e.eixos(n)))
                    v[:, :2] = np.radians(tr(t))[:, :v.shape[1]]
                    r[n] = np.clip(v, lim[:, 0], lim[:, 1])
            n = f'boca_{l}'
            if n in e.p and e.eixos(n):
                lim = np.radians(e.p[n]['limites'][0])
                v = np.zeros((len(k), e.eixos(n)))
                v[:, 0] = np.clip(s.boca(t), 0, 1) * (lim[1] if LADO[l] > 0 else lim[0])
                r[n] = v
        return r


# ------------------------------------------------------------------ gestos: cada um é curto, de uma parte só, e termina parado
def g_olha(A, t, vira=0., arfa=-4., sobe=.0012, rola=0., dur=.24, **k):
    """decide: um ajuste curto e seco do corpo na direção do que interessa; os pés não saem do lugar"""
    return A.corpo.vai(t, dur, A.corpo.em(t) + np.array([0, 0, sobe, rola, arfa, vira]))


def g_deposita(A, t, pinca='E', obj='provisao', dur=1., pausa=(.05, .07, .06), **k):
    """leva a carga até o buraco, assenta, abre os dedos, sobe e recua. dur multiplica os movimentos; pausa = segundos parado em cima do
    buraco, depois de encostar e depois de abrir. O corpo acaba um pouco diferente de como começou"""
    A.refaz()
    P, o, u = A.pin[pinca], A.obj[obj], dur
    pe = o['deita'][:3, 3]                                                     # onde fica o ponto de pega com a carga pousada
    beira = max(float(A.h(.036 * np.cos(a), .036 * np.sin(a), t)) for a in np.linspace(0, 6.28, 12))
    P.alvo.vai(t - .05, .004, P.mundo()[0][A.i(t)])
    P.trava.vai(t - .04, .03, 1.)
    g = A.corpo.em(t)
    t1 = P.alvo.vai(t, .50 * u, np.array([pe[0] + P.sg * .003, pe[1] + .004, max(beira, pe[2]) + .017]))     # passa por cima da beira
    A.corpo.vai(t + .06 * u, .50 * u, g + np.array([0, -.004, -.0016, 0, -4.5, 0]))   # o corpo vai junto, um tempo depois: baixa a frente
    P.rumo.vai(t, .8 * u, (-.16, -.36, -.92))
    t2 = t1 + pausa[0]
    t3 = P.alvo.vai(t2, .38 * u, pe + [0, 0, .0012], 'prende')                                  # desce e encosta com peso
    o['cai'].vai(t3 - .05, .13, 0.)                                            # a trouxa pendia da pega; ao encostar, deita no fundo
    P.alvo.vai(t3, .06, pe, 'larga')
    A.corpo.vai(t2 + .08 * u, .36 * u, g + np.array([0, -.0060, -.0030, 0, -7., 0]))
    t4 = t3 + .06 + pausa[1]
    t5 = P.abre.vai(t4, .22 * u, 31., 'larga')
    o['solta'] = t4 + .04
    t6 = t5 + pausa[2]
    P.alvo.vai(t6, .30 * u, pe + [P.sg * .001, .004, .016])                     # sai reto para cima: um dedo está dentro do rolo
    P.alvo.vai(t6 + .18 * u, .42 * u, np.array([pe[0] + P.sg * .010, pe[1] + .014, max(beira, 0.) + .014]))
    P.abre.vai(t6 + .34 * u, .30 * u, 6.)
    A.corpo.vai(t6 + .12 * u, .50 * u, g + np.array([.0008, -.0012, -.0005, .3, -1.2, .4]))
    t7 = t6 + .60 * u
    P.pos.vai(t7 - .1, .05, CESTO['pos'])                                      # a trava ainda segura a ponta: troca de alvo sem aparecer
    P.rumo.vai(t6 + .25 * u, .65 * u, CESTO['rumo'])
    fim = P.trava.vai(t7, .34 * u, 0.)
    A.ev.append(dict(o='deposita', t=round(t, 3), encosta=round(t3, 3), solta=round(o['solta'], 3), fim=round(fim, 3), x=float(pe[0]), y=float(pe[1])))
    return fim


def g_puxa_pinca(A, t, tabela=(), **k):
    """as pinças varrem a areia de volta para o buraco. tabela = chao.PUXADAS: (quem, começa, termina, de, até, quanto entra); t = começo da primeira"""
    A.refaz()
    d0, n = t - tabela[0][1], A.corpo.em(t)
    for lado in 'ED':
        fila, P = [r for r in tabela if r[0] == 'pinca_' + lado], A.pin[lado]
        if not fila:
            continue
        ini = fila[0][1] + d0 - .55
        P.alvo.vai(ini - .05, .004, P.mundo()[0][A.i(ini)])
        P.trava.vai(ini - .04, .03, 1.)
        P.abre.vai(ini, .2, 2.)
        antes = None
        for _, ta, tb, de, ate, fundo in fila:
            ta, tb, de, ate = ta + d0, tb + d0, np.array(de, float), np.array(ate, float)
            d, za = unit(ate - de), float(A.h(*de, t)) - fundo
            S = np.r_[de - d * .006, za + .016]
            if antes is not None:                                              # volta por cima do monte, sem riscar
                q = np.linspace(0, 1, 9)[:, None]
                xy = antes + (S[:2] - antes) * q
                P.alvo.vai(ini, .62 * (ta - .17 - ini), np.r_[xy[5], float(A.h(xy[:, 0], xy[:, 1], t).max()) + .013])
                P.alvo.vai(ini + .38 * (ta - .17 - ini), .62 * (ta - .17 - ini), S)
            else:
                P.alvo.vai(ini, ta - .17 - ini, S)
            P.rumo.vai(ini, ta - .05 - ini, (.34, -.32, -.88))
            P.alvo.vai(ta - .17, .17, np.r_[de, za])
            P.alvo.vai(ta, tb - ta, np.r_[ate, -.004], 'puxa')
            P.rumo.vai(ta, tb - ta, (-.20, -.34, -.92))
            P.alvo.vai(tb, .15, np.r_[ate - d * .012, .016])
            A.corpo.vai(ta - .20, .22, n + [P.sg * .0016, -.0016, -.0012, -P.sg * 1.1, -2.2, P.sg * .9])     # cai para o lado que alcança
            A.corpo.vai(ta + .02, tb - ta, n + [-P.sg * .0006, .0006, -.0004, P.sg * .3, -1.0, -P.sg * .5])     # e puxa junto
            A.ev.append(dict(o='puxa', t=round(ta, 3), ate=round(tb, 3), pata='pinca_' + lado, de=de.round(4).tolist(), para=ate.round(4).tolist()))
            ini, antes = tb + .15, ate - d * .012
        P.pos.vai(ini - .1, .05, CESTO['pos'])
        P.rumo.vai(ini, .35, CESTO['rumo'])
        P.abre.vai(ini, .3, CESTO['abre'])
        P.trava.vai(ini, .36, 0.)
    fim = max(r[2] for r in tabela) + d0
    A.corpo.vai(fim + .05, .35, n + [0, .0008, 0, 0, .6, 0])
    return fim + .5


def g_puxa_areia(A, t, onde=(0., 0.), patas=('D1', 'E1'), vezes=4, longe=.066, perto=.026, ritmo=.60, **k):
    """as patas da frente trazem a areia da beira para o buraco, uma de cada vez; cada puxada é de um lugar um pouco diferente"""
    c, seq, rg, tk, fim = np.array(onde, float), {p: [] for p in patas}, acaso(A.sem, 61), t, t
    for q in range(vezes):
        p = patas[q % len(patas)]
        l = A.ap[p][-1][2]
        d = l - c
        a = np.arctan2(d[1], d[0]) * .6 + (0. if d[0] > 0 else np.sign(d[1] + 1e-9) * np.pi) * .4 + rg.uniform(-.28, .28)
        r0, r1 = longe + rg.uniform(-.006, .006), perto + rg.uniform(-.004, .004)
        de, ate = c + r0 * np.array([np.cos(a), np.sin(a)]), c + r1 * np.array([np.cos(a), np.sin(a)])
        m, dv = seq[p], ritmo * rg.uniform(.9, 1.15)
        ini = max(tk, m[-1][1] + .03 if m else tk)
        m.append((ini, ini + .20, np.r_[de, float(A.h(*de, ini)) - .0018], .010, None))
        m.append((ini + .215, ini + .215 + .62 * dv, np.r_[ate, 0.], 0., .0045))
        A.ev.append(dict(o='puxa', t=round(ini + .215, 3), ate=round(ini + .215 + .62 * dv, 3), pata=p, de=de.round(4).tolist(), para=ate.round(4).tolist()))
        sg = LADO[p[0]]
        A.corpo.vai(ini + .16, .18, [sg * -.0006, .0010, -.0008, sg * -1.0, -1.2, sg * .5])
        A.corpo.vai(ini + .30 + .5 * dv, .22, [0, 0, 0, 0, 0, 0])
        fim = ini + .215 + .62 * dv
        tk = fim - .10 + rg.uniform(0, .12)
    for p in patas:
        if seq[p]:
            ult = seq[p][-1][1]
            seq[p].append((ult + .04, ult + .28, None, .011, None))
            fim = max(fim, ult + .28)
            A.gp[PATAS.index(p)].append(seq[p])
    return fim


def g_assenta(A, t, onde=(0., 0.), pata='D1', nivel=None, fundo=.0055, firma=.30, pende=-48., **k):
    """uma pata dá a volta por fora da pinça, pousa em cima, aperta com peso, sai e volta para o lugar dela. nivel = altura da areia ali (None = a do chão)"""
    c = np.array(onde, float)
    z, T, g, sg = float(A.h(c[0], c[1], t)) if nivel is None else nivel, A.pende[pata], A.corpo.em(t), LADO[pata[0]]
    t1, t2 = t + .34, t + .54
    t3 = t2 + .17
    t4 = t3 + firma
    A.gp[PATAS.index(pata)].append([(t, t1, np.r_[c, z + .016], .012, None), (t1, t2, np.r_[c, z], 0., None), (t2, t3, np.r_[c, z - fundo], 0., None),
                                    (t4, t4 + .15, np.r_[c, z + .018], 0., None), (t4 + .15, t4 + .50, None, .010, None)])
    T.vai(t - .02, .32, pende)
    T.vai(t4 + .12, .36, PENDE[int(pata[1])])
    A.corpo.vai(t - .04, .34, g + [-sg * .0012, -.0010, .0004, -sg * .8, -.8, 0])       # tira o peso da pata que vai sair
    A.corpo.vai(t2 - .02, .20, g + [sg * .0010, -.0030, -.0016, sg * 1.2, -2.6, 0])     # e cai em cima dela ao apertar
    A.corpo.vai(t4 - .03, .40, g)
    A.ev.append(dict(o='assenta', t=round(t2, 3), firme=round(t3, 3), sai=round(t4, 3), pata=pata, x=float(c[0]), y=float(c[1]), fundo=fundo))
    return t4 + .50


def g_exibe(A, t, pinca='D', dur=1.1, **k):
    """ameaça: uma pinça sobe aberta e o corpo ergue a frente; dura pouco"""
    P, g = A.pin[pinca], A.corpo.em(t)
    A.corpo.vai(t, .13, g + np.array([0, .001, -.0015, 0, -1., 0]))            # antecipação curta
    A.corpo.vai(t + .12, .26, g + np.array([0, .004, .0045, 0, 8., 0]), 'larga')
    P.pose(t + .10, .30, dict(pos=(.058, -.066, .074), rumo=(.30, -.52, .80), abre=32.), 'larga')
    P.pose(t + .10 + dur, .42, CESTO)
    A.corpo.vai(t + .12 + dur, .36, g)
    return t + dur + .6


def g_susto(A, t, dur=1.0, **k):
    """baixa de uma vez, recolhe as pinças e congela"""
    g = A.corpo.em(t)
    A.corpo.vai(t, .085, g + np.array([0, .002, -.0065, 0, -2., 0]), 'larga')
    for l in 'ED':
        A.pin[l].pose(t + .01, .11, dict(pos=(.010, -.058, .004), rumo=(-.50, -.42, -.76), abre=0.), 'larga')
        A.rosto.recolhe[l].vai(t + .01, .07, .55, 'larga')
        A.rosto.recolhe[l].vai(t + dur + (0. if l == 'D' else .12), .5, 0.)
        A.pin[l].pose(t + dur + .5, .45, CESTO)
    A.corpo.vai(t + dur + .45, .5, g)
    return t + dur + 1.


def g_recolhe_olho(A, t, olho='E', dur=.35, **k):
    A.rosto.recolhe[olho].vai(t, .075, 1., 'larga')
    return A.rosto.recolhe[olho].vai(t + .075 + dur, .55, 0.)


def g_cesto(A, t, abre=.018, **k):
    """abre e fecha o cesto das pinças (visto no vídeo: 0,27 s)"""
    x, y, z = CESTO['pos']
    for l in 'ED':
        A.pin[l].pos.vai(t, .27, (x + abre, y + .004, z + .003))
    return t + .27


def g_come(A, t, pinca='D', vezes=3, **k):
    """a pinça belisca a areia, leva à boca, as placas abrem; volta"""
    P, tk, b = A.pin[pinca], t, A.rosto.boca
    for q in range(vezes):
        P.pose(tk, .20, dict(pos=(.013 + .003 * q, -.070, -.001), rumo=(-.38, -.50, -.78), abre=16.))
        P.abre.vai(tk + .20, .09, 1., 'larga')
        P.pose(tk + .32, .30, dict(pos=(.003, -.050, .026), rumo=(-.72, -.05, -.69)))
        b.vai(tk + .46, .12, .8)
        P.abre.vai(tk + .64, .10, 10.)
        for m in range(2):
            b.vai(tk + .70 + .22 * m, .10, .25)
            b.vai(tk + .81 + .22 * m, .10, .7)
        b.vai(tk + 1.14, .12, 0.)
        tk += 1.02
    return P.pose(tk, .30, CESTO)


def g_cava(A, t, patas=('E1', 'E2'), vezes=3, **k):
    """engancha a areia com as patas de um lado e puxa para fora; o resto do corpo serve de âncora"""
    sg, (c, a), tk, seq = LADO[patas[0][0]], A.centro(t), t, {p: [] for p in patas}
    for q in range(vezes):
        for m, p in enumerate(patas):
            de, ate, t0 = c + np.array([sg * (.056 + .010 * m), -.046 + .034 * m]), c + np.array([sg * (.100 + .010 * m), -.054 + .040 * m]), tk + .07 * m
            seq[p].append((t0, t0 + .24, np.r_[de, float(A.h(*de, t0)) - .002], .012, None))
            seq[p].append((t0 + .25, t0 + .66, np.r_[ate, 0.], 0., .006))
        A.corpo.vai(tk + .05, .20, [-sg * .003, 0, -.0025, sg * -3., 0, 0])
        A.corpo.vai(tk + .30, .36, [sg * .003, 0, .0005, sg * 1.5, 0, 0])
        tk += .82
    for p in patas:
        seq[p].append((tk, tk + .26, None, .011, None))
        A.gp[PATAS.index(p)].append(seq[p])
    A.corpo.vai(tk, .26, np.zeros(6))
    return tk + .3


def g_pata(A, t, pata='E4', para=(.008, .0), dur=.22, **k):
    """ajeita uma pata só: ela muda de lugar de verdade"""
    ap = A.ap[pata]
    q = next(q for q in range(len(ap) - 1, -1, -1) if ap[q][0] <= t)
    novo = [t + dur, ap[q][1], A.firme(ap[q][2] + np.array(para), [], t)]
    ap[q][1] = t
    ap.insert(q + 1, novo)
    A.voo[pata].insert(q, [t, t + dur, .007, 0.])
    return t + dur


def g_pose(A, t, pinca='E', dur=.4, pos=None, rumo=None, abre=None, jeito='suave', **k):
    return A.pin[pinca].pose(t, dur, dict(pos=pos, rumo=rumo, abre=abre), jeito)


def g_corpo(A, t, dur=.3, para=(0, 0, 0, 0, 0, 0), jeito='suave', **k):
    return A.corpo.vai(t, dur, para, jeito)


def g_mira(A, t, olho='E', para=(0., 0.), dur=.15, **k):
    return A.rosto.mira[olho].vai(t, dur, para)


GESTOS = {n[2:]: f for n, f in list(globals().items()) if n.startswith('g_')}


# ------------------------------------------------------------------ junta tudo
def trouxa_pousada():
    """(matriz 4 x 4 da trouxa deitada no buraco, centro das bolas que a resumem), do módulo do bloco CHÃO; a origem dela é o ponto de pega"""
    try:
        import trouxa
        return np.array(trouxa.deitada(), float), np.array(trouxa.bolas()[0], float)
    except ImportError:                                                      # a mesma conta, para quem roda sem a pasta do chão
        a = -.5 * np.pi + 2 * np.pi * 1.32 * (np.linspace(.03, .97, 15) - .36)
        B = .0095 * np.c_[np.cos(a), np.sin(a) + 1, 0 * a]
        M = np.eye(4)
        M[:3, :3] = giro((0, 0, 1), 2.3)[0] @ giro((1, 0, 0), -.13)[0]
        M[:3, 3] = [0, 0, -.0104] - M[:3, :3] @ B.mean(0)
        return M, B


def objeto(A, d, k, Mp, pg):
    """a trouxa vai presa na ponta dos dedos; pende um pouco da pega e, quando o corpo muda de velocidade, se atrasa e volta (é coisa solta, não
    músculo). Ao soltar fica exatamente na pose 'deita'. Mp = matriz da palma nos quadros k; pg = ponto de pega no referencial da palma"""
    t, D = A.t[k], d['deita']
    G = np.einsum('nij,j->ni', Mp[:, :3, :3], pg) + Mp[:, :3, 3]
    W, _ = A.pin[d['pinca']].mundo()
    ac = gauss(np.gradient(np.gradient(gauss(W, .012), DT, axis=0), DT, axis=0), .012)[:, :2]
    inc = mola(np.clip(-ac / 9.8, -.5, .5), 5.5, .32)[k] * .8
    q = int(np.clip(np.searchsorted(t, d['solta']) - 1, 0, len(t) - 1))      # último quadro ainda preso
    R = Mp[:, :3, :3] @ Mp[q, :3, :3].T @ D[:3, :3]
    meio = unit(R @ unit(d['bolas'].mean(0)))                                  # da pega para o meio do rolo
    eixo = unit(np.cross(meio, [0, 0, -1.]))
    cai = np.radians(d.get('pende', 30.)) * d['cai'](t)
    K = np.zeros((len(t), 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -eixo[:, 2], eixo[:, 1], eixo[:, 2], -eixo[:, 0], -eixo[:, 1], eixo[:, 0]
    S = np.eye(3) + np.sin(cai)[:, None, None] * K + (1 - np.cos(cai))[:, None, None] * (K @ K)
    solto = (t > d['solta'])[:, None]
    Z = np.zeros((len(t), 4, 4))
    Z[:, :3, :3] = giro((0, 1, 0), -inc[:, 0] * ~solto[:, 0]) @ giro((1, 0, 0), inc[:, 1] * ~solto[:, 0]) @ S @ R
    Z[:, :3, :3] = np.where(solto[..., None], D[:3, :3], Z[:, :3, :3])
    Z[:, :3, 3], Z[:, 3, 3] = np.where(solto, D[:3, 3], G), 1
    return Z


def anda(plano, esq, altura, afunda=None):
    A = Andar(plano, esq, altura, afunda)
    A.refaz, A.rosto, carga = A.atitude, Rosto(A), plano.get('carga')       # carga = {'pinca': 'E', 'nome': 'provisao'}
    A.pin = {l: Pinca(A, l, dict(CARREGA if carga and carga['pinca'] == l else CESTO, **plano.get('pinca', {}).get(l, {}))) for l in 'ED'}
    if carga:
        deita, bolas = trouxa_pousada()
        A.obj[carga.get('nome', 'provisao')] = dict(pinca=carga['pinca'], deita=deita, bolas=bolas, cai=Trilha(1.), solta=1e3)
    for g in sorted(plano.get('gestos', []), key=lambda g: g['t']):
        g = dict(g)
        GESTOS[g.pop('o')](A, g.pop('t'), **g)
    A.refaz()
    qps = plano.get('qps', 60)
    passo = int(round(1 / DT / qps))
    if abs(passo * qps * DT - 1) > 1e-6:
        raise ValueError('qps precisa dividir 240')
    k = np.arange(int(round(A.dur * qps)) + 1) * passo + A.n0
    C = np.zeros((len(k), 4, 4))
    C[:, :3, :3], C[:, :3, 3], C[:, 3, 3] = A.Rc[k], A.pos[k], 1
    ang, erro, pts, ap = patas_ang(A, k)
    a2, erro_p, _ = pincas_ang(A, k)
    ang.update(a2)
    ang.update(A.rosto.ang(k))
    M, nomes = esq.mundo(C, ang), list(esq.nomes)
    for o, d in A.obj.items():
        pl = f"pinca_{d['pinca']}_palma"
        M = np.concatenate([M, objeto(A, d, k, M[:, nomes.index(pl)], pega(esq, d['pinca']) - np.array(esq.p[pl]['pivo'], float))[:, None]], 1)
        nomes.append(o)
    ponta = []
    for p in PATAS:                                                          # pelas juntas, não pelo alvo: é esta que se mede
        n = f'pata_{p}_dactilo'
        W = M[:, esq.nomes.index(n)]
        ponta.append(W[:, :3, :3] @ (np.array(esq.p[n]['ponta'], float) - np.array(esq.p[n]['pivo'], float)) + W[:, :3, 3])
    pis = [(i, max(l[0], -9.), min(l[1], 99.), *l[2], float(A.h(l[2][0], l[2][1], max(l[0], 0.)))) for i, p in enumerate(PATAS) for l in A.ap[p] if l[1] > 0 and l[0] < A.dur + .5]
    jan = [{q: (v.tolist() if isinstance(v, np.ndarray) else v) for q, v in j.items() if q not in ('v', 's')} for j in A.jan]
    info = dict(pata=erro, pinca=erro_p, janelas=jan, eventos=sorted(A.ev, key=lambda e: e['t']), plano=plano.get('nome', ''), chao=plano.get('chao', ''),
                objetos={o: dict(pinca=d['pinca'], bolas=d['bolas'].round(5).tolist(), grosso=.0042, solta=min(d['solta'], 99.)) for o, d in A.obj.items()})
    return dict(qps=qps, pecas=np.array(nomes), mundo=M.astype(np.float32), ponta=np.stack(ponta, 1).astype(np.float32), apoio=ap,
                carga=(A.c[k] * ap).astype(np.float32), corpo=np.c_[A.pos[k], A.rola[k], A.arfa[k], A.gira[k]].astype(np.float32),
                pisadas=np.array(pis, np.float32), info=np.array(json.dumps(info, default=float)),
                faixa=np.array(json.dumps({n: [[round(float(a)), round(float(b))] for a, b in zip(np.degrees(v.min(0)), np.degrees(v.max(0)))] for n, v in ang.items()})),
                graus=np.array(json.dumps({n: [round(float(x), 1) for x in np.degrees(v[0])] for n, v in ang.items()})),
                convencao=np.array('mundo = matrix_world do objeto com a origem na junta: M(peca) . T(pivo) do contrato, secao 3'))


def grava(arq, mov):
    np.savez_compressed(arq, **mov)


if __name__ == '__main__':
    import sys
    nome, esq, chao_dir, saida = sys.argv[1:5]
    sys.path.insert(0, chao_dir)
    import chao
    import planos
    p = planos.plano(nome)
    chao.usa(p.get('chao', 'plano'))
    grava(saida, anda(p, Esqueleto(esq), chao.altura, chao.afunda(p.get('peso_pata', 30.))))
