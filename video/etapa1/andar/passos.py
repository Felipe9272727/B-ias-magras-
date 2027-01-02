"""O andar do Krávi: plano + chão + esqueleto -> movimento pronto, no formato do contrato (seções 3 e 4). Só numpy.

    import passos, planos, chao
    p = planos.plano('seq5'); chao.usa(p['chao'])
    mov = passos.anda(p, passos.Esqueleto('krav_esqueleto.json'), chao.altura)
    passos.grava('andar.npz', mov)

Quem manda é o pé: a pata apoiada fica presa num ponto do mundo e o corpo passa por cima dela; os ângulos das juntas são
consequência. A conta é sempre feita a 240 passos por segundo: 30, 60 ou 120 quadros mostram o mesmo andar.
Os números da marcha vêm dos vídeos medidos (estudo 1, seção 9). L = largura do casco.

O que o .npz leva além do contrato: 'corpo' (x, y, z, rola, arfa, gira), 'carga' (0 a 1 por pata), 'peso' (que parte do peso do bicho cada uma leva), 'pisadas' (pata, encosta, levanta,
x, y, z do chão), 'info' (texto json: erros, eventos com hora, objetos) e 'convencao'.
"""
import json
import os
import numpy as np

DT = 1 / 240.
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faixa_patas.json')
FAIXA = json.load(open(_f))['faixa'] if os.path.exists(_f) else None      # graus por junta (corpo/faixa_andar.json)
PATAS = ('E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4')
PARTES = ('coxa', 'mero', 'carpo', 'propodo', 'dactilo')
LADO = {'E': 1., 'D': -1.}

# ------------------------------------------------------------------ a marcha, tirada dos vídeos (tabelas 9.1 A, B e C)
VEL = np.array([.20, .40, .55, 1.20, 2.50, 6.50])      # L por segundo; até 0,4 é o passo calmo do caranguejo de terra (9.9)
NO_AR = np.array([.28, .27, .26, .200, .135, .090])    # segundos com a pata no ar
PASSO = np.array([.43, .50, .62, .70, .85, 1.00])      # quanto o corpo anda em um ciclo, em L (encurtado: a pata do Krávi é mais curta que a do fantasma)
PULSO = np.array([.50, .50, .50, .42, .18, .06])       # quanto a velocidade sobe e desce nos arrancos
LEVANTA = np.array([.0110, .0110, .0115, .0135, .015, .017])   # altura do arco da ponta, m
# em que ponto do ciclo cada pata encosta: lado de trás do movimento (tabela A) e da frente (Blickhan e Full, fig. 2, que bate com a A)
ENCOSTA = {'tras': {3: .76, 1: .88, 4: .22, 2: .36}, 'frente': {3: .21, 1: .39, 4: .665, 2: .86}}      # 1 e 3 do mesmo lado quase juntas, depois 4 e 2, e o outro lado trocado: é o que o bicho filmado faz
SOLTO = .055                                            # desencontro sorteado a cada passo, em fração do ciclo

# onde a ponta pisa com o bicho em pé, em metros, do centro do casco: (para fora, para trás)
PISA = {1: (.091, -.014), 2: (.102, .020), 3: (.087, .050), 4: (.041, .058)}
LONGE = {'E4': .079, 'D4': .086, 'E1': .117, 'D1': .117, 'E2': .126, 'D2': .126, 'E3': .120, 'D3': .120}
PERTO = {1: .050, 2: .076, 3: .064, 4: .045}                     # até onde o apoio pode ficar do centro do casco sem abrir fresta na anca (medido pelo CORPO)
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
        s.k.append((t0, max(dur, DT), np.asarray(v, float), JEITO.get(jeito, jeito)))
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
        s.bom = None                                                         # faixa preferida de cada junta (baixo, alto): sai dela só o que o contato pedir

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
            if s.bom is not None:
                mais, menos = np.maximum(0, th - s.bom[1]), np.maximum(0, s.bom[0] - th)
                kb = 1 / np.radians(1.2) ** 2
                A[:, I, I] += kb * ((mais + menos) > 0)
                g = g + kb * (menos - mais)
            d = np.linalg.solve(A, (g + kl * (falta - sobra))[..., None])[..., 0]
            d = d * np.minimum(1, .45 / np.maximum(np.abs(d).max(1), 1e-9))[:, None]
            th = np.clip(th + d, s.lo, s.hi)
        R, T, _, _ = s.fk(th)
        return th, np.linalg.norm(R @ s.ponta + T - alvo, axis=1) * prende

    def solta(s, th):
        """{peça: N x eixos}"""
        return {n: th[:, s.corte[n]:s.corte[n] + sum(d[0] == n for d in s.dof)] for n in s.nomes}


# ------------------------------------------------------------------ o andar
class Solo:
    """o chão parado numa grade, para perguntar muitas vezes sem custo"""
    def __init__(s, h, a, b):
        s.o, s.p, n = a, .003, np.ceil((b - a) / .003).astype(int) + 2
        x, y = np.meshgrid(a[0] + s.p * np.arange(n[0]), a[1] + s.p * np.arange(n[1]), indexing='ij')
        s.z = h(x, y, 0.)

    def __call__(s, X):
        q = (X[..., :2] - s.o) / s.p
        i = np.clip(q.astype(int), 0, np.array(s.z.shape) - 2)
        f = np.clip(q - i, 0, 1)
        z, a, b = s.z, i[..., 0], i[..., 1]
        return (z[a, b] * (1 - f[..., 0]) + z[a + 1, b] * f[..., 0]) * (1 - f[..., 1]) + (z[a, b + 1] * (1 - f[..., 0]) + z[a + 1, b + 1] * f[..., 0]) * f[..., 1]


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
        s.vao = Trilha(plano.get('vao', .0015))                              # quanto as mãos ficam acima do chão
        for g in plano.get('vao_muda', []):
            s.vao.vai(*g)
        s.longe = {p: v * plano.get('longe', 1.) for p, v in LONGE.items()}
        s.corpo = Trilha(np.zeros(6))                                     # gestos do corpo: x, y, z (m, no rumo do bicho), rola, arfa, gira (graus)
        s.rumo = Trilha(plano.get('rumo', 0.))
        for g in plano.get('vira', []):
            s.rumo.vai(*g)
        s.calmo, s.alivio, s.braco_peso = set(), {p: [] for p in PATAS}, None
        s.forca = []                                                       # empurrões de fora: (x(t), y(t) em pesos do bicho, braço de alavanca x, y)
        s.gp = {i: [] for i in range(8)}                                   # gestos de pata
        s.pende = {p: Trilha(PENDE[int(p[1])]) for p in PATAS}
        ab = np.array(plano.get('abre', (1., 1.)))
        s.pisa = {p: np.array([LADO[p[0]] * PISA[int(p[1])][0], PISA[int(p[1])][1]]) * ab for p in PATAS}
        for p in ('E2', 'D2'):
            s.pisa[p] = s.pisa[p] + np.array([0., plano.get('recua2', 0.)])        # a pata 2 pisa um pouco mais atrás, longe da 1
        s.trajeto()
        s.solo = s.nivel = Solo(s.h, s.base.min(0) - .17, s.base.max(0) + .17)
        if plano.get('nivel'):                                             # o chão sem a cova e sem o monte: a altura a que a areia volta
            s.nivel = Solo(lambda x, y, t=0.: np.asarray(plano['nivel'](x, y), float), s.base.min(0) - .17, s.base.max(0) + .17)
        s.ap = {p: [[-1e3, 1e3, None]] for p in PATAS}                     # apoios: [encosta, levanta, ponto]
        s.voo = {p: [] for p in PATAS}                                     # voos: [levanta, encosta, altura, curva para o lado]; o voo q liga o apoio q ao q + 1
        s.rg, s.duras = acaso(s.sem, 11), []
        s.parado()
        s.pontos()
        for j in s.jan:
            if 'capt' in j:
                import captura
                captura.passadas(s, j)
                s.pontos()
                continue
            s.passadas(j)
            s.arrancos(j)
            s.pontos()
        for c in plano.get('pes', []):                                     # patas filmadas por cima da marcha calculada
            import captura
            captura.pes(s, c)
        fixas = [p for c in plano.get('pes', []) for p in c['patas']]
        s.ritmo(fixas)
        s.segura(fixas)
        s.acomoda(fixas)
        s.ordem(plano.get('ordem', 0.), fixas)
        for p, d in plano.get('primeira', {}).items():                     # a pisada que já estava no chão quando o filme abre (ninguém a viu pousar) pode ir para outro lugar: d em metros
            l = next(l for l in s.ap[p] if l[0] <= 0 < l[1]); l[2] = l[2] + np.array(d, float)
        s.c = s.carga_bruta()
        s.atitude()

    def i(s, t):
        return int(np.clip(round(t / DT) + s.n0, 0, len(s.t) - 1))

    def h(s, x, y, t=0.):
        return np.asarray(s.chao(x, y, t), float)

    # ---- 1. por onde e a que velocidade
    def janelas(s):
        """cada trecho tem um perfil de velocidade v(t): pelos nós de 'perfil' [(hora, m/s)...] ou pelo par vel + chega (ou t)"""
        p, J = np.array(s.pl.get('inicio', (0, 0)), float), []
        pede, filmado = s.pl.get('andar', []), {}
        for n in range(len(pede) - 1, -1, -1):                              # as filmadas se encadeiam de trás para a frente: cada uma acaba onde a seguinte começa
            if 'capt' in pede[n]:
                import captura
                filmado[n] = captura.janela(pede[n], s.pl.get('fator', 1.), filmado[n + 1]['de'] if n + 1 in filmado else p)
        for n, tr in enumerate(pede):
            if n in filmado:
                J.append(filmado[n])
                p = filmado[n]['ate']
                continue
            ate = np.array(filmado[n + 1]['de'] if tr['ate'] is None else tr['ate'], float)
            if 'perfil' in tr:
                no = np.array(tr['perfil'], float)
                x = np.arange(no[0, 0], no[-1, 0] + DT, DT)
                v = np.zeros_like(x)
                for (a, va), (b, vb) in zip(no, no[1:]):
                    m = (x >= a) & (x <= b)
                    v[m] = va + (vb - va) * suave((x[m] - a) / (b - a))
                D, d = float(v.sum() * DT), unit(np.array(tr['rumo'], float))
                j = dict(t0=float(no[0, 0]), t1=float(no[-1, 0]), V=float(np.percentile(v, 80)), nos=(x, v), ta=.3, tb=.05)
                j['de'] = ate - D * d
            else:
                de = np.array(tr.get('de', p), float)
                D, v = float(np.linalg.norm(ate - de)), tr['vel']
                ta, tb = tr.get('arranca', .36), tr.get('freia', .05)
                T = D / v + (ta + tb) / 2
                t0, d = (tr['chega'] - T if 'chega' in tr else tr['t']), (ate - de) / D
                j = dict(t0=t0, t1=t0 + T, V=v, nos=None, ta=ta, tb=tb, de=de)
            j.update(d=d, D=D, ate=ate, passo=tr.get('passo', 1.), pulso=tr.get('pulso', 1.), ar=tr.get('ar', 1.), varia=tr.get('varia', .22), **({'passa': tr['passa']} if 'passa' in tr else {}), filme=tr.get('filme', 1e6))
            J.append(j)
            p = ate
        return J

    def trajeto(s):
        t, rg = s.t, acaso(s.sem, 7)
        s.base = np.repeat(np.array(s.jan[0]['de'] if s.jan else s.pl.get('inicio', (0, 0)), float)[None], len(t), 0)
        s.dir, s.andou = np.zeros((len(t), 2)), np.zeros(len(t))
        s.dir[:] = s.jan[0]['d'] if s.jan else (-1., 0.)
        for j in s.jan:
            if 'capt' in j:
                import captura
                captura.trajeto(s, j)
                s.andou += j['s']
                continue
            n = gauss(rg.normal(size=len(t)), .24) * (1 - suave((t - j['filme'] + .3) / .3))   # dali em diante os trancos são os do vídeo
            if j['nos'] is None:
                liso = j['V'] * suave((t - j['t0']) / j['ta']) * (1 - suave((t - j['t1'] + j['tb']) / j['tb']))
            else:
                liso = np.interp(t, *j['nos'], left=0, right=0)
            v = liso * (1 + j['varia'] * np.clip(n / n.std(), -1.9, 1.9))
            j['v'] = v * liso.sum() / v.sum()
            j['s'] = np.minimum(np.cumsum(j['v']) * DT, j['D'])
            vL = np.maximum(j['v'] / s.L, 1e-4)
            j['fase'] = np.cumsum(vL / (np.interp(vL, VEL, PASSO) * j['passo'])) * DT      # voltas do ciclo: devagar, o passo encurta
            m = t >= j['t0']
            s.base[m], s.dir[m] = j['de'] + j['s'][m, None] * j['d'], j['d']
            s.andou += j['s']
        f = rg.uniform(0, 2 * np.pi, 2)                                    # o rumo passeia um pouco, e só enquanto anda
        q = s.andou / s.L
        vag = 1.6 * np.sin(2 * np.pi * q / 1.9 + f[0]) + 1.8 * np.sin(2 * np.pi * q / 4.3 + f[1])
        s.yaw = s.rumo(t) + (vag - vag[-1]) * s.pl.get('passeia', 1.)
        for j in s.jan:
            if 'capt' in j:
                s.yaw = s.yaw * (1 - j['w']) + j['att'][:, 3] * j['w']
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

    def ritmo(s, fixas=()):
        """acerta cada voo calculado ao que ele tem de cruzar: ninguém levanta nos últimos 0,3 s antes de parar, a ponta não passa de 0,46 m/s de média
        (o bicho filmado faz 1 largura de casco em 0,16 a 0,4 s) e a pata sai antes de ficar longe demais"""
        para = s.jan[-1]['t1'] if s.jan else 1e9
        for p in PATAS:
            for k, v in enumerate(s.voo[p]):
                a, b = s.ap[p][k], s.ap[p][k + 1]
                if p in fixas and a[1] > para - 1.3:
                    continue
                folga = lambda: max(0., v[0] - max(a[0], s.t[0]) - .12)
                if para - .30 < v[0] < para:
                    m = min(v[0] - para + .33, folga())
                    v[0], v[1] = v[0] - m, v[1] - m
                longe = [q for q in np.arange(max(a[0], s.t[0]) + .12, v[0], .02) if np.linalg.norm(a[2] - s.alcanca(p, a[2], q)) > .003]
                if longe and k:
                    v[0] = float(longe[0])
                v[0] -= min(max(0., np.linalg.norm(b[2] - a[2]) / .46 - (v[1] - v[0])), folga())
                a[1], b[0] = v[0], v[1]

    def segura(s, fixas=()):
        """nunca menos de duas patas de um lado no chão: quem ia levantar por último espera"""
        for lado in 'ED':
            Q = [p for p in PATAS if p[0] == lado]
            for _ in range(60):
                g = np.zeros((4, len(s.t)), bool)
                for n, p in enumerate(Q):
                    for v in s.voo[p]:
                        g[n] |= (s.t > v[0]) & (s.t < v[1])
                ruim = np.flatnonzero((g.sum(0) > 2) & (s.t > s.jan[0]['t0'] if s.jan else False))
                if not len(ruim):
                    break
                t = s.t[ruim[0]]
                op = []
                for p in Q:
                    for k, v in enumerate(s.voo[p]):
                        if p not in fixas and v[0] < t < v[1]:
                            livre = min(x[1] for q in Q if q != p for x in s.voo[q] if x[0] < t < x[1]) + .01      # quando a próxima pisar, ela sai
                            F = next(l for l in s.ap[p] if abs(l[1] - v[0]) < 1e-6)[2]
                            op.append((np.linalg.norm(F - s.alcanca(p, F, livre)) - .02 * v[0], p, k, livre))      # a que menos estica esperando
                if not op:
                    break
                _, p, k, livre = min(op)
                v = s.voo[p][k]
                a = next(l for l in s.ap[p] if abs(l[1] - v[0]) < 1e-6)
                b = next(l for l in s.ap[p] if abs(l[0] - v[1]) < 1e-6)
                v[0], dur = livre, v[1] - v[0]
                v[1] = min(max(v[1], livre + max(.07, .6 * dur, np.linalg.norm(b[2] - a[2]) / .48)), b[1] - .08)
                a[1], b[0] = v[0], v[1]
                b[2] = s.alcanca(p, b[2], v[1])

    def acomoda(s, fixas=()):
        """quem esperou a vizinha pisar ficou com o casco por cima do pé: o pé pousa um pouco mais para fora; se ainda assim não cabe, as vizinhas que estão no ar pisam antes e ele sai na hora"""
        filme = (s.jan[-1]['t1'] if s.jan else 1e9) - 1.6                    # dali em diante os tempos das patas fixas são os do vídeo
        for p in PATAS:
            for k, l in enumerate(s.ap[p]):
                if l[0] < s.t[0] or l[1] > 900 or l[2] is None or p in fixas and l[1] > filme:
                    continue
                F = s.alcanca(p, s.alcanca(p, l[2], l[1]), l[0])
                if .001 < np.linalg.norm(F - l[2]) < .020 and np.linalg.norm(F - s.alcanca(p, F, l[1])) < .002:
                    l[2] = F
                    continue
                aperta = [q for q in np.arange(l[0] + .12, l[1], .01) if np.linalg.norm(l[2] - s.alcanca(p, l[2], q)) > .004]
                if not aperta or l[1] - aperta[0] > .14:
                    continue
                t = float(aperta[0])
                viz = [(q, m, v) for q in PATAS if q != p and q[0] == p[0] for m, v in enumerate(s.voo[q]) if v[0] < t < v[1] <= l[1] + .02]
                if any(q in fixas and v[1] > filme or t - v[0] < .09 for q, _, v in viz):
                    continue
                for q, m, v in viz:
                    b = next(x for x in s.ap[q] if abs(x[0] - v[1]) < 1e-6)
                    v[1] = b[0] = t - .01
                    b[2] = s.alcanca(q, b[2], t)
                v = next(v for v in s.voo[p] if abs(v[0] - l[1]) < 1e-6)
                v[0] = l[1] = t

    def ordem(s, folga, fixas=()):
        """andando de viés, o pé da frente que ficou para trás cruza a pata vizinha que acabou de pisar. Cada pé fica do lado certo da linha anca-pé da vizinha, com esta folga (m): quem pisou por último pisa
        um pouco mais longe; se não basta, quem estava no chão sai antes"""
        if not folga: return
        ANCA = {1: (.037, .010), 2: (.036, .019), 3: (.031, .028), 4: (.023, .031)}                     # das ancas até o meio do casco, vistas de cima, com o casco inclinado como ele anda

        def mede(a, b, Fa, Fb, t):
            c, g = s.centro(t); sg = LADO[a[0]]; x, y = np.array([np.cos(g), np.sin(g)]), np.array([-np.sin(g), np.cos(g)])
            Ha, Hb = (c + sg * ANCA[int(p[1])][0] * x + ANCA[int(p[1])][1] * y for p in (a, b)); n = lambda H, F: (lambda h: sg * np.array([h[1], -h[0]]))(unit(F - H))      # n aponta para a frente do bicho
            na, nb = n(Ha, Fa), n(Hb, Fb); return min((Fa - Hb) @ nb, (Ha - Fb) @ na), unit(na + nb)
        for volta in range(8):
            mexeu = False
            for l in 'ED':
                for i in (1, 2, 3):
                    a, b = f'{l}{i}', f'{l}{i + 1}'
                    for A in s.ap[a]:
                        for B in s.ap[b]:
                            t0, t1 = max(A[0], B[0], s.t[0]) - .04, min(A[1], B[1], s.dur) + .06           # contando a hora em que uma sai e a outra chega
                            if A[2] is None or B[2] is None or t1 - t0 < .02: continue
                            T = np.arange(t0, t1, .02); m = [mede(a, b, A[2], B[2], t) for t in T]; j = int(np.argmin([x[0] for x in m])); falta = folga - m[j][0]
                            if falta <= .0005: continue
                            mexeu = True; p, L, sg = (b, B, -1.) if B[0] >= A[0] else (a, A, 1.); velho, V = (a, A) if L is B else (b, B)
                            if volta < 4 and p not in fixas:
                                F = L[2] + sg * m[j][1] * min(falta * 1.2, .008)
                                for q in (min(L[1], s.dur), max(L[0], s.t[0])): F = s.alcanca(p, F, q)
                                L[2] = F
                            elif velho not in fixas and V[1] < 900:
                                ruim = T[[x[0] < folga * .5 for x in m]]
                                if len(ruim) and ruim[0] - .02 - max(V[0], s.t[0]) > .16:
                                    v = next(v for v in s.voo[velho] if abs(v[0] - V[1]) < 1e-6); v[0] = V[1] = float(ruim[0]) - .02
            if not mexeu: break

    def dura(s, p, t):
        """fator do tempo no ar: voos curtos e secos misturados com longos, como no filme (0,04 a 0,64 s, metade abaixo de 0,2); nunca dois seguidos iguais"""
        perto = [f for q, u, f in s.duras if (q == p and u < t) or abs(u - t) < .16][-6:]
        for _ in range(40):
            f = s.rg.uniform(.38, .72) if s.rg.random() < .46 else s.rg.uniform(.95, 1.80)
            if all(abs(np.log(f / g)) > .16 for g in perto):
                break
        s.duras.append((p, t, f))
        return f

    def passadas(s, j):
        lam, ar, no_ar, E, frente, enc = s.marcha(j)
        sai = {p: (enc[p] - no_ar) % 1 for p in PATAS}
        m = (s.t >= j['t0']) & (s.t <= j['t1'])
        tm, fm, vm = s.t[m], j['fase'][m], j['v'][m] / s.L
        j.update(lam=lam, E=E, f=float((fm[-1] - fm[0]) / max(tm[-1] - tm[0], .1)), no_ar=no_ar, ar_s=ar, frente=frente)
        adiante = {p: float((s.ap[p][-1][2] - s.neutro(p, j['t0'])) @ j['d']) for p in PATAS}
        prim = {p: np.clip(adiante[p] + E / 2, .003, .85 * lam) / lam for p in PATAS}      # voltas até a pata ficar para trás
        fase0 = np.angle(sum(np.exp(2j * np.pi * (sai[p] - prim[p])) for p in PATAS)) / (2 * np.pi)
        for p in PATAS:
            d, n = prim[p], 0
            while d < fm[-1] - .06:
                t_sai = float(np.interp(d, fm, tm))
                v = float(np.interp(t_sai, tm, vm))
                t_enc = t_sai + float(np.clip(np.interp(v, VEL, NO_AR) * j['ar'] * s.dura(p, t_sai), .066, .46))
                s.ap[p][-1][1] = t_sai
                s.voo[p].append([t_sai, t_enc, float(np.interp(v, VEL, LEVANTA)) * s.rg.uniform(.75, 1.35), float(np.clip(s.rg.normal(0, .0028), -.006, .006))])
                s.ap[p].append([t_enc, 1e3, None])
                d_enc = float(np.interp(t_enc, tm, fm))
                while True:                                                # próxima saída pelo relógio da marcha, com desencontro
                    alvo = n + sai[p] - fase0 + float(np.clip(s.rg.normal(0, SOLTO), -.12, .12))
                    n += 1
                    if alvo > d_enc + .5 * (1 - no_ar):
                        break
                d = alvo
            v = s.voo[p][-1] if s.voo[p] else None
            if v and v[0] < j['t1'] < v[1]:                                # parou com a pata no ar: ela termina logo
                v[1] = max(v[0] + .07, min(v[1], j['t1'] + .02))
                s.ap[p][-1][0] = v[1]

    # ---- 3. o corpo anda aos arrancos, empurrado por quem está no chão
    def carga_bruta(s):
        """quanto cada pata está firme, de 0 a 1"""
        C = np.zeros((len(s.t), 8))
        for i, p in enumerate(PATAS):
            for a, b, _ in s.ap[p]:
                T, calmo = b - a, (p, round(b, 4)) in s.calmo
                on, off = min(.085, .35 * T), min(.24 if calmo else .06, .3 * T)
                C[:, i] += suave((s.t - a) / on) * (1 - suave((s.t - b + off) / off))
            for a, b in s.alivio[p]:                                       # fora de serviço: a pata está fazendo outra coisa
                C[:, i] *= 1 - suave((s.t - a + .2) / .2) * (1 - suave((s.t - b) / .30))
        return np.clip(C, 0, 1)

    def arrancos(s, j):
        m = (s.t >= j['t0']) & (s.t <= j['t1'])
        amp = np.interp(j['V'] / s.L, VEL, PULSO) * j['pulso']
        peso = np.array([.8 if p[0] == j['frente'] else 1.35 for p in PATAS])        # quem está atrás empurra mais
        n = gauss(s.carga_bruta() @ peso, .026)
        n = n - gauss(n, .25 / max(j['f'], .5))
        n = np.clip(n / max(n[m].std(), 1e-6), -1.7, 1.9) * .75 * (1 - suave((s.t - j['filme'] + .3) / .3))
        x = np.cumsum(j['v'] * amp * n * m) * DT
        u = np.clip((s.t - j['t0']) / (min(j['t1'], j['filme']) - j['t0']), 0, 1)
        s.desvio = s.desvio + np.where(m, x - u * x[m][-1], 0)
        if 'passa' in j:                                                   # freou: o casco passa do ponto em cima das patas cravadas e volta uma vez
            a, b, c_, q = j['passa']                                       # começa, pico, termina (s), quanto (m)
            s.desvio = s.desvio + q * suave((s.t - a) / (b - a)) * (1 - suave((s.t - b) / (c_ - b)))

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
            fim = [j['t1'] for j in s.jan]
            for _ in range(3 if l[0] > -900 else 0):
                for q in (min(l[1] if l[1] < 900 else l[0] + .5, max(fim + [s.t[0]]), s.t[-1]), max(l[0], s.t[0])):      # a chegada manda; na saída, ritmo() encurta o apoio
                    F = s.alcanca(p, F, q)
            l[2] = s.firme(F, viz, l[0])

    def alcanca(s, p, F, t):
        """o ponto mais perto de F em que a pata p chega, com o casco onde está em t"""
        c, g = s.centro(t)
        v, lado = F - c, LADO[p[0]] * np.array([np.cos(g), np.sin(g)])
        r = max(np.linalg.norm(v), 1e-6)
        if r > s.longe[p]:                                                    # longe demais: encolhe só para o lado; a distância para a frente ou para trás é da pata
            y = v - (v @ lado) * lado
            y = y * min(1, .8 * s.longe[p] / max(np.linalg.norm(y), 1e-6))
            v = y + lado * np.sign(v @ lado) * np.sqrt(s.longe[p] ** 2 - y @ y)
        elif r < PERTO[int(p[1])]:
            v = v * PERTO[int(p[1])] / r
        if p[1] == '3':                                                     # a pata 3 não entra por baixo do casco: pelo menos 54 mm para fora
            v = v + lado * max(0, .058 - v @ lado)
        if p[1] == '2':                                                     # a 2, puxada até perto do casco, dobrava para dentro da areia
            v = v + lado * max(0, .072 - v @ lado)
        if p[1] == '4':                                                     # nem a 4: empurrada até passar do meio do casco, a coxa saía da faixa de giro conferida
            v = v + lado * max(0, .016 - v @ lado)
        return c + v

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
        onde = lambda P: s.solo(np.stack([c[:, :1] + P[:, 0] * ca - P[:, 1] * sa, c[:, 1:2] + P[:, 0] * sa + P[:, 1] * ca], -1))
        q = onde(P) @ np.linalg.pinv(np.c_[np.ones(len(P)), P]).T
        g = np.array([(u, v) for u in np.linspace(-.036, .036, 9) for v in np.linspace(-.030, .030, 7)])
        fundo = -BARRIGA * np.sqrt(np.clip(1 - (g[:, 0] / .041) ** 2 - ((g[:, 1] - .006) / .034) ** 2, .02, 1))
        return q, (onde(g) - fundo).max(1)

    def atitude(s):
        s.c = s.carga_bruta()
        t, c, a, C = s.t, s.base + s.desvio[:, None] * s.dir, np.radians(s.yaw), s.c
        q, raspa = s.chao_sob(c, a)
        s.plano = q = gauss(q, .055)
        # o que os apoios fazem com o corpo: mais pata no chão segura mais alto; apoio só de um lado derruba o outro
        pes = np.zeros((len(t), 8, 2))
        for i, p in enumerate(PATAS):
            for A, B, F in s.ap[p]:
                pes[(t >= A) & (t <= B), i] = F
        rel, ca, sa = pes - c[:, None], np.cos(a)[:, None], np.sin(a)[:, None]
        anda, frente = np.zeros(len(t)), np.zeros(len(t))
        for j in s.jan:
            sobe = suave((t - j['t0']) / .30)
            anda = np.maximum(anda, sobe * (1 - suave((t - j['t1'] + .03) / .05)))
            frente = frente + (LADO[j['frente']] - frente) * sobe              # parou, a inclinação fica como estava: nada volta sozinho ao meio
        ca, sa = ca[:, 0], sa[:, 0]
        X, Y = rel[..., 0] * ca[:, None] + rel[..., 1] * sa[:, None], rel[..., 1] * ca[:, None] - rel[..., 0] * sa[:, None]
        for i in range(8):                                                 # no ar, vale o lugar de onde ela saiu
            v = C[:, i] > .001
            k = np.maximum.accumulate(np.where(v, np.arange(len(t)), 0))
            X[:, i], Y[:, i] = X[k, i], Y[k, i]
        g0, b = s.pl.get('balanco', 1.), (s.braco_peso if s.braco_peso is not None else 0) + np.array([0., ATRASADO]) * np.ones((len(t), 1))
        reage = lambda C: np.maximum(mola(C, 3.6, 1.), 0) + 1e-3             # o bicho redistribui o peso com um pequeno atraso
        K, um = reage(C), np.ones_like(C)
        A_ = np.stack([um, X, Y], -1)
        S = np.einsum('ni,nia,nib->nab', K, A_, A_) + np.diag([1e-6, 1e-7, 1e-7])
        com = np.c_[np.ones(len(t)), b]                                    # os braços esticados levam o centro de peso com eles
        f_ = C * np.einsum('nia,na->ni', A_, np.linalg.solve(S, com[..., None])[..., 0])
        s.peso = np.clip(f_, 0, None)
        Fz, Mx, My = f_.sum(1) - 1, (f_ * X).sum(1) - b[:, 0], (f_ * Y).sum(1) - b[:, 1]
        pe = dict(rola=(5., .5, 150.), sobe=(5.2, .5, .0046), tranco=(3.4, .42, 2.2)) | s.pl.get('casco_pesa', {})     # (ciclos por segundo, amortecimento, quanto)
        s.bob = mola(np.clip(Fz, -.5, .5), *pe['sobe'][:2]) * pe['sobe'][2] * g0           # falta pata, o casco cede; chega a outra, ele sobe
        rx, ry = mola(np.clip(Mx, -.03, .03), *pe['rola'][:2]) * pe['rola'][2] * g0, mola(np.clip(My, -.03, .03), 5., .5) * 130. * g0
        if 'cede' in pe:                                                   # o lado que carrega mais peso cede: a fração do peso que passa pelas patas de cada lado, pela massa do casco
            lado_ = (s.peso[:, :4].sum(1) - s.peso[:, 4:].sum(1)) / np.maximum(s.peso.sum(1), .2)
            rx = -mola(np.clip(lado_, -.8, .8), *pe['cede'][:2]) * pe['cede'][2] * g0
        ant = C[np.minimum(np.arange(len(t)) + int(.16 / DT), len(t) - 1)]                                 # de caso pensado: o peso vai para o outro lado antes de a pata sair
        ant = mola(ant, 2.4, 1.) + 1e-3
        mx, my = (ant * X).sum(1) / ant.sum(1) - X.mean(1), (ant * Y).sum(1) / ant.sum(1) - Y.mean(1)
        calma = (1 - anda) * g0
        mx, my = mx * calma, my * calma
        puxao = np.zeros((len(t), 3))
        for fx, fy, lx, ly in s.forca:                                      # a areia segura a pinça e puxa o casco
            puxao += np.c_[fx, fy, lx * fy - ly * fx]
        puxao = np.stack([mola(c_, 4.5, .55) for c_ in puxao.T], 1)
        s.gesto = g = s.corpo(t)
        z = q[:, 0] + s.alto(t) + .0013 * anda + s.bob + g[:, 2]
        r = int(.11 / DT)
        falta = np.maximum(0, raspa + .0055 - z)
        falta = np.max(np.stack([falta[np.clip(np.arange(len(t)) + d, 0, len(t) - 1)] for d in range(-r, r + 1, 3)]), 0)   # ergue antes de chegar no obstáculo
        z = z + gauss(falta, .05)
        ax = gauss(np.gradient(gauss(np.einsum('ni,ni->n', c - c[0], s.dir), .02), DT), .02)
        axr = mola(np.clip(np.gradient(ax, DT), -2.2, 2.2), *pe['tranco'][:2]) * pe['tranco'][2]      # o mesmo tranco, no tempo da rolagem
        ax = mola(np.clip(np.gradient(ax, DT), -2.2, 2.2), 3.4, .42)           # freou, o casco ainda quer ir; arrancou, ele fica
        ix, iy = s.dir[:, 0] * ca + s.dir[:, 1] * sa, s.dir[:, 1] * ca - s.dir[:, 0] * sa
        s.rola = np.degrees(np.arctan(q[:, 1])) * .92 + rx + 2.0 * frente - 90. * mx + axr * ix - 30. * puxao[:, 0] + g[:, 3]
        s.arfa = -np.degrees(np.arctan(q[:, 2])) * .85 - ry + s.pl.get('arfa', FRENTE) + 110. * my - 2.2 * ax * iy + 30. * puxao[:, 1] + g[:, 4]
        s.gira = s.yaw + mola(Mx * .5 - My * .5, 4., .7) * 60. * g0 + 300. * puxao[:, 2] + g[:, 5]
        gx, gy = g[:, 0] + .42 * mx - .0026 * ax * ix + .020 * puxao[:, 0], g[:, 1] + .42 * my - .0026 * ax * iy + .020 * puxao[:, 1]
        for j in s.jan:                                                    # trecho filmado: o casco é o do vídeo, só somado à rampa do chão
            if 'capt' in j:
                w, a_ = j['w'], j['att']
                gx, gy = gx * (1 - w), gy * (1 - w)
                z = z * (1 - w) + (q[:, 0] + ALTO + a_[:, 0] + gauss(falta, .05)) * w
                s.rola = s.rola * (1 - w) + (np.degrees(np.arctan(q[:, 1])) * .92 + a_[:, 1]) * w
                s.arfa = s.arfa * (1 - w) + (-np.degrees(np.arctan(q[:, 2])) * .85 + a_[:, 2]) * w
                s.gira = s.gira * (1 - w) + a_[:, 3] * w
        s.pos = np.c_[c[:, 0] + gx * ca - gy * sa, c[:, 1] + gx * sa + gy * ca, z]
        s.anda_, b = anda, np.radians
        s.Rc = giro((0, 0, 1), b(s.gira)) @ giro((0, 1, 0), -b(s.rola)) @ giro((1, 0, 0), -b(s.arfa))

    # ---- 6. a ponta de cada pata no mundo
    def ponta(s, i, k):
        """k = índices da grade de tempo. Devolve N x 3 e firme (N)"""
        p, t, ap = PATAS[i], s.t[k], s.ap[PATAS[i]]
        X, firme, rg = np.zeros((len(k), 3)), np.zeros(len(k), bool), acaso(s.sem, 41, i)
        fundo = [s.afunda * rg.uniform(.8, 1.25) for _ in ap]
        alt = [float(s.h(l[2][0], l[2][1], max(l[0], 0.))) for l in ap]
        cede = []
        for q, (a, b, F) in enumerate(ap):                                 # encosta e crava; no fim do empurrão a areia cede um pouco para trás
            m = (t >= a) & (t <= b)
            firme |= m
            d = fundo[q] * ((.62 * (1 - np.exp(-np.maximum(t[m] - a, 0) / .016)) + .38 * suave((t[m] - a) / .16)) if a > -900 else 1.)
            k_ = s.i(b) if b < 900 else 0
            cede.append(-s.dir[k_] * min(.0011, 9e-3 * np.linalg.norm(s.base[k_] - s.base[max(k_ - 24, 0)])) if b < 900 and (p, round(b, 4)) not in s.calmo else np.zeros(2))
            e = suave((t[m] - b + .10) / .10)[:, None] if b < 900 else 0.
            X[m, :2], X[m, 2] = F + cede[q] * e, alt[q] - d
        for q, (a, b, arco, curva, *film) in enumerate(s.voo[p]):
            m = (t > a) & (t < b)
            if m.any() and film:
                import captura
                X[m] = captura.voo(s, t[m], s.voo[p][q], np.r_[ap[q][2], alt[q] - fundo[q]], np.r_[ap[q + 1][2], alt[q + 1]])
            elif m.any():
                X[m] = s.arco((t[m] - a) / (b - a), np.r_[ap[q][2] + cede[q], alt[q] - fundo[q]], np.r_[ap[q + 1][2], alt[q + 1]], arco, curva=curva, dura=b - a)
            if m.any() and not film:                                       # no ar a pata dobra pelo joelho: quanto mais alta a ponta, mais perto do casco ela passa. Esticada só rente ao chão
                h = X[m, 2] - np.interp(t[m], [a, b], [alt[q] - fundo[q], alt[q + 1]])
                C = s.base[k[m]] + s.desvio[k[m], None] * s.dir[k[m]]
                v = X[m, :2] - C; r = np.linalg.norm(v, axis=1)
                X[m, :2] = C + v * np.minimum(1, s.longe[p] * (1 - s.pl.get('dobra_no_ar', 0.) * suave(h / .010)) / np.maximum(r, 1e-6))[:, None]
                if p[1] == '4' and s.pl.get('ordem'):                       # e a 4 não passa por baixo do meio do casco, onde ela não chega
                    g_ = np.radians(s.yaw[k[m]]); l_ = LADO[p[0]] * np.stack([np.cos(g_), np.sin(g_)], 1); v = X[m, :2] - C; v = v + l_ * np.maximum(0, .015 - (v * l_).sum(1))[:, None]; r = np.linalg.norm(v, axis=1); X[m, :2] = C + v * np.maximum(1, (PERTO[4] + .006 * np.sin(np.pi * np.clip((t[m] - a) / (b - a), 0, 1))) / np.maximum(r, 1e-6))[:, None]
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

    def arco(s, u, A, B, alto, folga=.0045, curva=0., dura=.2):
        """a ponta desgruda da areia, sobe num estalo, atravessa depressa, freia em cima do lugar e crava. Voo comprido não é voo lento:
        a travessia leva perto de 0,16 s (a ponta filmada anda até 20 a 36% do casco num quadro de 25) e o resto é espera no ar"""
        larg = float(np.clip(.145 / dura, .44, .75))
        sai = .07 + .40 * (.75 - larg)
        calombo = lambda u: np.clip(u, 0, 1) ** .70 * (1 - np.clip(u, 0, 1)) ** 1.05 / (.4 ** .70 * .6 ** 1.05)
        vai = lambda u: (lambda w: w * w * (3 - 2 * w))(np.clip((u - sai) / larg, 0, 1) ** .86)
        v = np.linspace(0, 1, 41)
        hv, bv = vai(v), calombo(v)
        cx = A[:2] + (B[:2] - A[:2]) * hv[:, None]
        sobe = s.solo(cx) + folga * np.minimum(1, 2 * bv) - (A[2] + (B[2] - A[2]) * hv)
        m = (v > .14) & (v < .90)
        alto = max(alto, float((sobe[m] / np.maximum(bv[m], .15)).max()))
        hu, lado = vai(u)[:, None], unit(np.array([A[1] - B[1], B[0] - A[0]]) + 1e-9)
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


OSSO = (.0053, .0047, .0029)                                                     # meia grossura do mero, do carpo com o própodo e do dáctilo, medida nas batidas da malha


def afasta(osso, dt, cima):
    """patas vizinhas do mesmo lado não se atravessam: quanto cada joelho e cada tornozelo tem de sair do lugar (N x 3, no referencial do casco). osso = {pata: N x 4 x 3}; cima = o alto do mundo visto do casco.
    Cada pata mora num plano quase em pé; a da frente tem de ficar à frente da de trás em todo lugar em que, vistas de lado, as duas se sobrepõem"""
    u = np.linspace(0, 1, 13); S, T = (v.ravel() for v in np.meshgrid(u, u, indexing='ij'))
    N = len(cima); frente, tras, pior = ({p: np.zeros((N, 2)) for p in osso} for _ in range(2)), None, {}
    frente, tras = frente
    def rumo(p):
        h = osso[p][:, 3] - osso[p][:, 0]; h = unit(h - (h * cima).sum(1)[:, None] * cima); return unit(np.cross(h, cima)) * LADO[p[0]]                     # para a frente do bicho, atravessado no plano da pata
    n = {p: rumo(p) for p in osso}
    for l in 'ED':
        for a, b in ((1, 2), (2, 3), (3, 4)):
            a, b = f'{l}{a}', f'{l}{b}'; e = unit(n[a] + n[b])
            for i in range(3):
                for j in range(3):
                    P = osso[a][:, i, None] + (osso[a][:, i + 1] - osso[a][:, i])[:, None] * S[:, None]
                    Q = osso[b][:, j, None] + (osso[b][:, j + 1] - osso[b][:, j])[:, None] * T[:, None]
                    ca, cb = (S if i == 0 else 1.) * np.ones(len(S)), (T if j == 0 else 1.) * np.ones(len(S)); r = OSSO[i] + OSSO[j]; v = P - Q; fr = np.einsum('nmd,nd->nm', v, e); lado = np.linalg.norm(v - fr[..., None] * e[:, None], axis=2)
                    f = np.where((ca + cb > .45) & (lado < r), np.sqrt(np.maximum(0, r ** 2 - lado ** 2)) - fr, -1.); m = f.argmax(1); k = np.arange(N); falta = np.maximum(0, f[k, m])                    # colado no quadril não há o que afastar
                    if falta.max() <= 0: continue
                    if falta.max() > pior.get((a, b), (0,))[0]: pior[a, b] = (float(falta.max()), int(falta.argmax()))
                    wa, wb = [(q, w[m] if z == q else 1 - w[m]) for z, w in ((i, S),) for q in (i - 1, i)], [(q, w[m] if z == q else 1 - w[m]) for z, w in ((j, T),) for q in (j - 1, j)]       # juntas 0 = joelho, 1 = tornozelo; o quadril e a ponta não saem do lugar
                    wa, wb = [x for x in wa if 0 <= x[0] <= 1], [x for x in wb if 0 <= x[0] <= 1]; soma = np.maximum(.25, sum(x[1] ** 2 for x in wa + wb))
                    for W, onde in ((wa, frente[a]), (wb, tras[b])):
                        for q, w in W: onde[:, q] = np.maximum(onde[:, q], np.minimum(falta, .008) * w / soma)
    r = max(1, int(round(.030 / dt))); espalha = lambda v: gauss(np.stack([v[np.clip(np.arange(N) + d, 0, N - 1)] for d in range(-r, r + 1)]).max(0), .022 * DT / dt)     # começa a desviar um pouco antes, e volta um pouco depois
    return {p: (espalha(frente[p]) - espalha(tras[p]))[..., None] * n[p][:, None] * .8 for p in osso}, pior


def patas_ang(A, k):
    """ângulos das oito patas nos instantes k"""
    e, ang, erro, A.osso, guarda = A.e, {}, {}, {}, {}
    pos, Rc, cima = A.pos[k], A.Rc[k], A.Rc[k][:, 2]
    pts, ap, todos = np.zeros((len(k), 8, 3)), np.zeros((len(k), 8), bool), np.arange(len(A.t))
    b = np.radians(FRENTE)
    cima0 = np.array([0., -np.sin(b), np.cos(b)])                          # o mundo visto do corpo na pose em pé
    Rn = giro((1, 0, 0), -b)[0]
    for i, p in enumerate(PATAS):
        nomes, sg = [f'pata_{p}_{q}' for q in PARTES], LADO[p[0]]
        ponta = np.array(e.p[nomes[-1]]['ponta'], float)
        cad = Cadeia(e, nomes, ponta)
        if FAIXA:                                                            # o CORPO conferiu a malha em foto dentro desta faixa de giro: a pata escolhe a dobra que fica nela (com folga)
            cad.bom = np.radians(np.array([l for n in nomes for l in FAIXA[n]], float)).T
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
        if any('capt' in j for j in A.jan):                                # joelho e tornozelo do vídeo, onde a câmera os viu
            import captura
            w_, *J_ = captura.joelhos(A, i, k)
            meio = [(n, x + (y - x) * w_[:, None], f) for (n, x, f), y in zip(meio, J_)]
        firm, visto = [], set()
        for n, *_ in cad.dof:
            firm.append(.25 if n.endswith('propodo') else 1.4 if n not in visto else .9)
            visto.add(n)
        th, er = cad.resolve(alvo, ref, firme=np.array(firm), meio=meio)
        guarda[p] = [cad, alvo, ref, np.array(firm), meio, th, er, inf, L, J, nomes, ponta]
    dt = float(A.t[k[1]] - A.t[k[0]]) if len(k) > 1 else DT
    ossos = lambda: {p: (lambda R, T, Q, g: np.stack([Q[:, g[0].corte[g[10][1]]], Q[:, g[0].corte[g[10][2]]], Q[:, g[0].corte[g[10][4]]], R @ g[11] + T], 1))(*[g[0].fk(g[5])[x] for x in (0, 1, 3)], g) for p, g in guarda.items()}
    for volta in range(11):
        sai, pior = afasta(ossos(), dt, cima)
        if volta == 0: A.batia = {' '.join(p): (round(1000 * v, 1), round(float(A.t[k[n]]), 2)) for p, (v, n) in pior.items()}
        A.bate = {' '.join(p): (round(1000 * v, 1), round(float(A.t[k[n]]), 2)) for p, (v, n) in pior.items()}
        if volta == 10 or not pior or max(v for v, _ in pior.values()) < .0004: break
        for p, g in guarda.items():
            m = np.abs(sai[p]).max((1, 2)) > 1e-5
            if not m.any(): continue
            g[4] = [(n, x + sai[p][:, q], f) for q, (n, x, f) in enumerate(g[4])]
            th, er = g[0].resolve(g[1][m], np.broadcast_to(g[2], g[5].shape)[m], firme=g[3], meio=[(n, x[m], f) for n, x, f in g[4]], th0=g[5][m], voltas=20)
            g[5][m], g[6][m] = th, er
    print('patas vizinhas, mm que faltavam antes', A.batia, 'e depois', A.bate)
    for i, p in enumerate(PATAS):
        cad, alvo, ref, _, meio, th, er, inf, L, J, nomes, ponta = guarda[p]
        ang.update(cad.solta(th))
        Rf, Tf, _, Q = cad.fk(th)
        A.osso[p] = np.stack([Q[:, cad.corte[nomes[1]]], Q[:, cad.corte[nomes[2]]], Q[:, cad.corte[nomes[4]]], Rf @ ponta + Tf], 1)     # anca, joelho, tornozelo, ponta
        fora = [np.linalg.norm(Q[:, cad.corte[q]] - x, axis=1).max() for q, x, _ in meio]
        A.erro_apoio = getattr(A, 'erro_apoio', {}) | {p: np.where(ap[:, i], 1000 * er, 0)}
        erro[p] = dict(inf, pior_mm=float(1000 * er.max()), estica=float((np.linalg.norm(alvo - J['mero'], axis=1) / sum(L)).max()), joelho_fora_mm=[round(float(1000 * f), 1) for f in fora],
                       no_limite=float(((th > cad.hi - .01) | (th < cad.lo + .01)).any(1).mean()))
    return ang, erro, pts, ap


# ------------------------------------------------------------------ pinças
# a mão tem 70 mm: para a câmera ver os dois olhos ela anda deitada na frente da boca, cotovelo para fora e baixo, como no real.
# pos = meio entre as pontas dos dedos (para fora, para trás, altura); rumo = do punho para as pontas; topo = para onde olha o lado do dedo que abre
CESTO = dict(pos=(.014, -.071, .007), rumo=(-.74, -.64, -.16), topo=(-.10, -.10, 1.), abre=3.)
CARREGA = dict(pos=(.016, -.074, .021), rumo=(-.74, -.66, -.02), topo=(-.05, -.30, .95), abre=8.)
ATRASADO = .014                                                                # o centro de peso fica este tanto atrás do meio do casco: as patas de trás também carregam
TETO = .0385                                                                   # altura que a mão não passa na frente da cara
LUGAR = ('base', 'mero', 'carpo', 'palma')


class Pinca:
    """aonde a mão quer ir: em coordenadas do bicho (x para fora, y negativo = frente, altura sobre o chão), ou num caminho do mundo (guias)"""
    def __init__(s, A, lado, pose):
        s.A, s.lado, s.sg = A, lado, LADO[lado]
        s.pos, s.rumo, s.topo, s.abre = (Trilha(pose[q]) for q in ('pos', 'rumo', 'topo', 'abre'))
        s.cava, s.acerto = Trilha(0.), np.zeros((len(A.t), 3))                      # cava = 1: a mão está dentro da areia, a arrastar; acerto = altura que o conferidor da malha mandou somar
        s.guias, s.pa = [], Trilha(0.)                                         # pa = 1: quem obedece é a beira de baixo da mão, não a ponta

    def pose(s, t0, dur, pose, jeito='suave'):
        for q in ('pos', 'rumo', 'topo', 'abre'):
            if pose.get(q) is not None:
                getattr(s, q).vai(t0, dur, pose[q], jeito)
        return t0 + dur

    def mundo(s):
        """lugar, rumo e topo no mundo, em toda a grade de tempo"""
        A, t = s.A, s.A.t
        vira = lambda v: np.c_[v[:, 0] * ca - v[:, 1] * sa, v[:, 0] * sa + v[:, 1] * ca, v[:, 2]]
        P, D, T = s.pos(t) * [s.sg, 1, 1], unit(s.rumo(t)) * [s.sg, 1, 1], unit(s.topo(t)) * [s.sg, 1, 1]
        B = np.zeros((len(t), 3))
        for j in A.jan:                                                      # a de trás do movimento balança mais
            u = suave((t - j['t0']) / .3) * (1 - suave((t - j['t1'] + .01) / .12))
            rg = acaso(A.sem, 51, s.sg > 0)
            f, (f0, f1) = j['fase'], rg.uniform(0, 1, 2)
            amp = A.pl.get('balanco_pinca', {}).get(s.lado, .0016 if s.lado == j['frente'] else .0032)
            B[:, :2] += ((amp * np.sin(2 * np.pi * (f + f0)) + .4 * amp * np.sin(2 * np.pi * (1.63 * f + f1))) * u)[:, None] * j['d']
            B[:, 2] += u * .0012 * np.sin(2 * np.pi * (f + f0 + .2))
        a = np.radians(mola(A.gira, 3.6, .6))                                  # a mão pesa: acompanha o casco com um pequeno atraso e passa um nada
        ca, sa = np.cos(a), np.sin(a)
        C = mola(A.pos - A.pos[0], 4.2, .62) + A.pos[0]
        v = np.gradient(gauss(A.pos, .08), DT, axis=0)
        C = C + v * (2 * .62 / (2 * np.pi * 4.2))                              # só o tranco se atrasa; no passo constante ela vai junto
        X = vira(P) + B
        W = np.c_[C[:, :2] + X[:, :2], X[:, 2]]
        W[:, 2] += A.plano[:, 0] + (A.plano[:, 1:] * P[:, :2]).sum(1) + .6 * (C[:, 2] - gauss(A.pos[:, 2], .12))     # acompanha o plano em que o bicho pisa, não cada covinha
        D, T, pa = vira(D), vira(T), s.pa(t)
        foi = suave((t - A.pl.get('levou', {}).get(s.lado, 1e9)) / .2)
        sobe = np.zeros(len(t))                                               # a mão passa por cima do que houver embaixo dela, da ponta ao punho
        vao, larg = A.vao(t), np.cross(D, T)                                   # vao = folga pedida entre a mão e o chão: grande andando, pequena trabalhando
        for u, w in ((0, .005), (.015, .008), (.030, .012), (.045, .016), (.060, .016)):
            for e in (-.007, 0., .007):
                p = W - u * D - w * T + e * larg
                sobe = np.maximum(sobe, A.solo(p) * (1 - foi) + A.nivel(p) * foi + vao - p[:, 2])
        r = int(.14 / DT)
        sobe = np.max(np.stack([sobe[np.clip(np.arange(len(t)) + d, 0, len(t) - 1)] for d in range(-r, r + 1, 3)]), 0)
        W[:, 2] += gauss(sobe, .07)
        o = A.obj.get('provisao')
        if o is not None and o.pinca == s.lado:                               # e a trouxa também não raspa, enquanto é carregada
            bal = o.balanca(W)                                               # com o balanço da freada, que baixa a ponta dela
            q = np.einsum('nij,kj->nki', giro((0, 1, 0), -bal[:, 0]) @ giro((1, 0, 0), bal[:, 1]) @ o.rumo(t, D), o.bolas) + W[:, None]
            f = np.maximum(0, (A.solo(q) - q[..., 2]).max(1) + o.grosso + .0085) * (1 - suave((t - o.vira[0] + .1) / .3))
            f = np.max(np.stack([f[np.clip(np.arange(len(t)) + d, 0, len(t) - 1)] for d in range(-r, r + 1, 3)]), 0)
            W[:, 2] += gauss(f, .07)
        for peso, X, U, V in s.guias:
            w = peso[:, None]
            W, D, T = W + (X - W) * w, unit(D + (U - D) * w), unit(T + (V - T) * w)
        W = W + s.acerto
        s.rijo = np.max([g[0] for g in s.guias] + [np.zeros(len(t))], 0)           # 1 = preso a um caminho; 0 = mão solta, que cede ao chão e ao teto
        return W, D, T, pa

    def guia(s, t0, t1, entra, sai, f):
        """de t0 a t1 a mão segue f(t) -> (lugar, rumo, topo) no mundo; entra e sai em tantos segundos"""
        t = s.A.t
        w = suave((t - t0 + entra) / entra) * (1 - suave((t - t1) / sai))
        ts = np.linspace(t0, t1, int((t1 - t0) * 80) + 2)
        V = [np.array(v, float) for v in zip(*[f(float(x)) for x in ts])]
        X = [np.stack([np.interp(t, ts, c) for c in v.T], 1) for v in V]
        X[1:] = [unit(v) for v in X[1:]]
        s.guias.append((w, *X))


def pega(esq, lado):
    """meio entre as duas pontas da pinça, na pose zero"""
    return np.array(esq.p[f'pinca_{lado}_palma'].get('pega', esq.p[f'pinca_{lado}_dedo']['ponta']), float)


def mao(esq, lado):
    """referencial da mão na pose zero: origem no punho, eixos (rumo dos dedos, topo = lado do dedo que abre, face), e o meio da beira de baixo"""
    p, pg = esq.p[f'pinca_{lado}_palma'], pega(esq, lado)
    o, td = np.array(p['pivo'], float), np.array(esq.p[f'pinca_{lado}_dedo']['ponta'], float)
    u = unit(pg - o)
    w = td - np.array(p.get('ponta_fixa', 2 * pg - td), float)
    w = unit(w - (w @ u) * u)
    n = np.cross(u, w)
    return o, u, w, n, o + .050 * u - .0105 * w - .006 * LADO[lado] * n


def dedo_ang(esq, lado, graus):
    """ângulo do dedo que dá a abertura pedida, contada a partir de fechado. Fechado é o limite em que as pontas ficam mais perto"""
    d = esq.p[f'pinca_{lado}_dedo']
    lim, piv, pt = np.radians(d['limites'][0]), np.array(d['pivo'], float), np.array(d['ponta'], float)
    fixa = 2 * pega(esq, lado) - pt
    longe = [np.linalg.norm(giro(unit(d['eixos'][0]), a)[0] @ (pt - piv) + piv - fixa) for a in lim]
    f = int(np.argmin(longe))
    return np.clip(lim[f] + np.sign(lim[1 - f] - lim[f]) * np.radians(graus), min(lim), max(lim))


def formas():
    import os
    f = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'formas.npz'))
    return {n: f[n] for n in f.files if n[0] == 'Q' or n.startswith('campo')}


def braco(A, lado, k, F, solo):
    """resolve o braço quadro a quadro, cada um partindo do anterior: põe a mão no lugar, no rumo e no rolamento pedidos, e desvia de olho,
    casco, chão e da linha dos olhos. Devolve os ângulos (N x 6), o erro da ponta e a mão pedida"""
    e, sg = A.e, LADO[lado]
    nomes, pg = [f'pinca_{lado}_{q}' for q in LUGAR], pega(e, lado)
    cad, (_, u0, w0, _, beira) = Cadeia(e, nomes, pg), mao(e, lado)
    D, ax, pv, lo, hi = len(cad.dof), np.stack([d[1] for d in cad.dof]), np.stack([d[2] for d in cad.dof]), cad.lo, cad.hi
    Kx = np.zeros((D, 3, 3))
    for d in range(D):
        x, y, z = ax[d]
        Kx[d] = [[0, -z, y], [z, 0, -x], [-y, x, 0]]
    K2 = Kx @ Kx
    corte = cad.corte[nomes[3]]
    fecha = giro(unit(e.p[f'pinca_{lado}_dedo']['eixos'][0]), dedo_ang(e, lado, 4.))[0]
    pd = np.array(e.p[f'pinca_{lado}_dedo']['pivo'], float)
    Qd = (F[f'Q_pinca_{lado}_dedo'] - pd) @ fecha.T + pd
    Q = np.vstack([F[f'Q_pinca_{lado}_palma'], Qd, F[f'Q_pinca_{lado}_carpo'], F[f'Q_pinca_{lado}_mero']]).astype(float)
    n1, n2, corte1 = len(F[f'Q_pinca_{lado}_carpo']), len(F[f'Q_pinca_{lado}_mero']), cad.corte[nomes[2]]
    nd = np.r_[np.full(len(Q) - n1 - n2, D), np.full(n1, corte), np.full(n2, corte1)]                       # quantas juntas movem cada ponto
    mexe = (np.arange(D)[None] < nd[:, None]).astype(float)[..., None]
    campo, canto, passo = F['campo'].astype(float) / 1000, F['campo_canto'], float(F['campo_passo'])
    gr = np.stack(np.gradient(campo, passo), -1)
    olhos = [(np.array(e.p[f'olho_{m}']['pivo'], float), np.array(e.p[f'olho_{m}']['ponta'], float)) for m in 'ED' if f'olho_{m}' in e.p]
    W, U, T, pa = A.pin[lado].mundo()
    Rc, pos = A.Rc[k], A.pos[k]
    alvo, qu, qw = (np.einsum('nji,nj->ni', Rc, v) for v in (W[k] - pos, U[k], T[k]))
    qw = unit(qw - (qw * qu).sum(1)[:, None] * qu)
    vao = A.vao(A.t[k])
    cava, fundo = np.maximum(A.pin[lado].cava(A.t[k]), suave((A.t[k] - A.pl.get('levou', {}).get(lado, 1e9)) / .2)), A.nivel
    pa, rijo, teto = pa[k], A.pin[lado].rijo[k], A.pl.get('teto', {}).get(lado, TETO) + np.zeros(len(k))
    for l_, t0_, t1_, v_ in A.pl.get('teto_solto', []):                    # trechos em que a mão pode subir mais: ela não está entre a câmera e a cara
        if l_ == lado:
            teto = teto + (v_ - teto) * suave((A.t[k] - t0_ + .3) / .3) * (1 - suave((A.t[k] - t1_) / .3))
    firme_cai = (pa * rijo) if A.pl.get('nivel') else 0. * pa
    frente = giro((1, 0, 0), -np.radians(FRENTE))[0]
    salto = max(1, int(round(.05 / (A.t[k[1]] - A.t[k[0]])))) if len(k) > 1 else 0          # a pata que passa depressa: o braço já desvia de onde ela estará em 0,05 s, e só volta quando ela saiu
    vezes = 3 if salto else 1
    coxa = .0085 + 0. * A.t[k] if lado == 'E' else .0072 + .0028 * (1 - suave((A.t[k] - 7.6) / .6))       # tocando a borda, o cotovelo D passa mais longe da D1; puxando, os dois precisam caber
    pernas = [((o[:, i], o[:, i + 1] - o[:, i]), r) for o in (np.roll(np.pad(A.osso[lado + q], ((salto, salto), (0, 0), (0, 0)), 'edge'), v, 0)[salto:salto + len(k)] for q in '12' for v in ((0, -salto, salto) if salto else (0,))) for i, r in ((0, coxa), (1, 0 * coxa + .0062), (2, 0 * coxa + .0042))]

    def fk(th):
        R, X, We, Qe = np.eye(3), np.zeros(3), np.empty((D, 3)), np.empty((D, 3))
        for d in range(D):
            We[d], Qe[d] = R @ ax[d], R @ pv[d] + X
            G = np.eye(3) + np.sin(th[d]) * Kx[d] + (1 - np.cos(th[d])) * K2[d]
            X, R = X + R @ (pv[d] - G @ pv[d]), R @ G
            if d == corte1 - 1:
                R1, X1 = R, X
            if d == corte - 1:
                Rc_, Xc = R, X
        return R, X, We, Qe, Rc_, Xc, R1, X1

    def monta(th, ref, n, kr, so_custo=False):
        ef = pg + (beira - pg) * pa[n]
        R, X, We, Qe, R3, X3, R1, X1 = fk(th)
        r = alvo[n] - R @ ef - X
        fp, fu, fw = 3e-4 + 2.4e-3 * (1 - rijo[n]) ** 2, .30 + .25 * pa[n], .38 - .08 * pa[n]
        l = np.linalg.norm(r)
        w = 1 / max(1, l / .006)                                             # longe do alvo, o puxão não cresce sem fim
        custo = (r @ r) * w / fp ** 2 + kr * ((th - ref) ** 2).sum()
        eixos_ = [(R @ v0, q, f) for v0, q, f in ((u0, qu[n], fu), (w0, qw[n], fw))]
        custo += sum(((q - a) @ (q - a)) / f ** 2 for a, q, f in eixos_)
        cai, pc = Rc[n][2] @ (R @ u0) - U[k[n]][2], firme_cai[n] / .03       # na areia, quanto os dedos descem manda quase tanto quanto o lugar: é o que deixa a beira inteira no chão, sem calcanhar nem ponta espetada
        custo += (pc * cai) ** 2
        P = Q @ R.T + X
        P[nd == corte] = Q[nd == corte] @ R3.T + X3
        P[nd == corte1] = Q[nd == corte1] @ R1.T + X1
        lin, dist = [], []
        for a, b in olhos:                                                   # desvios: cada ponto da mão que passou da folga é empurrado para fora
            ab = b - a
            v = P - a - np.clip((P - a) @ ab / (ab @ ab), 0, 1)[:, None] * ab
            m = np.linalg.norm(v, axis=1)
            lin.append(v / np.maximum(m, 1e-9)[:, None]), dist.append(.0085 - m)
        for o, r_ in pernas:                                                 # as patas da frente do mesmo lado: o punho desvia delas
            a, ab = o[0][n], o[1][n]
            v = P - a - np.clip((P - a) @ ab / (ab @ ab), 0, 1)[:, None] * ab
            m = np.linalg.norm(v, axis=1)
            lin.append(v / np.maximum(m, 1e-9)[:, None]), dist.append(r_[n] - m)
        i = np.round(np.clip((P - canto) / passo, 0, np.array(campo.shape) - 1)).astype(int)
        gg = gr[i[:, 0], i[:, 1], i[:, 2]]
        gg = gg / np.maximum(np.linalg.norm(gg, axis=1), 1e-6)[:, None]
        lin.append(gg), dist.append(np.where(nd == D, .0022, np.where(nd == corte1, -1., .0002)) - campo[i[:, 0], i[:, 1], i[:, 2]] - np.clip(((P - canto - i * passo) * gg).sum(1), -.004, .004))
        M = P @ Rc[n].T + pos[n]
        cima = np.broadcast_to(Rc[n][2], P.shape)
        cara = (P @ frente.T)[:, 1] < -.022
        lin.append(-cima), dist.append(np.where(cara & (nd > corte1), M[:, 2] - teto[n] - pos[n][2] + ALTO, -1))
        lin.append(cima), dist.append(((solo(M) if cava[n] < .01 else solo(M) * (1 - cava[n]) + fundo(M) * cava[n]) + vao[n] * .8 - (.0069 + vao[n] * .8) * pa[n] - M[:, 2]) * (1 - .6 * pa[n]))
        N_, d_ = np.vstack(lin), np.minimum(np.concatenate(dist), .006)
        m = d_ > 0
        custo += (d_[m] ** 2).sum() / .0009 ** 2
        mg, km = np.radians(4 + 4 * firme_cai[n]), 300. + 2700. * firme_cai[n]       # fazendo força a junta fica longe do batente
        sobra, falta = np.maximum(0, th - hi + mg), np.maximum(0, lo + mg - th)
        custo += km * ((sobra + falta) ** 2).sum()
        q_ = int(d_.argmax()) // len(P) if d_.max() > 0 else -1              # 0 e 1 olhos, 2 a 7 patas 1 e 2 do lado (em qualquer das três horas olhadas), 8 casco, 9 teto, 10 chão
        if q_ >= 2:
            q_ = 2 + (q_ - 2) // (3 * vezes) * 3 + (q_ - 2) % 3 if q_ < 2 + 6 * vezes else q_ - 6 * vezes + 6
        sai = (float(l), float(max(0, d_.max())), q_)
        if so_custo:
            return custo, sai
        J = np.cross(We, R @ ef + X - Qe)
        H, g = J @ J.T * w / fp ** 2, J @ r * w / fp ** 2
        for a, q, f in eixos_:
            Kj = np.cross(We, a)
            H, g = H + Kj @ Kj.T / f ** 2, g + Kj @ (q - a) / f ** 2
        Jc = np.cross(We, R @ u0) @ Rc[n][2]
        H, g = H + np.outer(Jc, Jc) * pc ** 2, g - Jc * cai * pc ** 2
        if m.any():
            j = np.tile(np.arange(len(P)), len(lin))[m]
            Jn = np.einsum('mda,ma->md', np.cross(We[None], P[j][:, None] - Qe[None]) * mexe[j], N_[m])
            H, g = H + Jn.T @ Jn / .0009 ** 2, g + Jn.T @ d_[m] / .0009 ** 2
        return custo, sai, H + np.diag(kr + km * ((sobra + falta) > 0)), g + kr * (ref - th) + km * (falta - sobra)

    def acha(th, ref, n, kr, voltas):
        mu = 1.
        custo, sai, H, g = monta(th, ref, n, kr)
        for _ in range(voltas):                                              # só aceita o passo que melhora
            d = np.linalg.solve(H + mu * np.eye(D), g)
            novo = np.clip(th + d * min(1, .35 / max(np.abs(d).max(), 1e-9)), lo, hi)
            c2, s2 = monta(novo, ref, n, kr, True)
            if c2 < custo:
                pouco = custo - c2 < 1e-3 + 1e-4 * custo
                th, mu = novo, mu * .25
                custo, sai, H, g = monta(th, ref, n, kr)
                if pouco:
                    break
            else:
                mu *= 8
                if mu > 1e7:
                    break
        return th, sai, custo

    # começo: várias tentativas, fica a mais natural
    melhor, rg = None, acaso(A.sem, 88, sg > 0)
    for c in range(30):
        th = np.clip(np.radians([8, -3, 45, -15 * sg, 40, 0]) * (c == 0) + (rg.uniform(lo, hi) * .85 if c else 0), lo, hi)
        th, _, custo = acha(th, np.zeros(D), 0, .3, 40)
        if melhor is None or custo < melhor[0]:
            melhor = (custo, th)
    conforto = melhor[1]
    S, er, fura, torto, quem = np.empty((len(k), D)), np.empty(len(k)), np.empty(len(k)), np.empty((len(k), 2)), np.zeros(len(k), int)
    def segue(th, ordem):
        V, ruim = np.zeros((len(k), D)), np.full(len(k), 1e6)
        for n in ordem:
            th, (l_, f_, _), _ = acha(th, th + .03 * (conforto - th), n, 4., 12)
            V[n], ruim[n] = th, 100 * l_ + 500 * f_ + firme_cai[n] * (max(0., 5 - np.degrees(np.minimum(th - lo, hi - th).min())) / 5) ** 2
        return V, ruim

    idas = [segue(conforto, range(len(k)))]                                 # da frente para trás e de trás para a frente: o braço preso atrás de uma pata de um jeito costuma estar livre do outro
    idas.append(segue(idas[0][0][-1], range(len(k) - 1, -1, -1)))
    firme, guarda, perto = np.flatnonzero(firme_cai > .6), A.__dict__.setdefault('sementes', {}), int(round(1.3 / (A.t[k[1]] - A.t[k[0]]))) if len(k) > 1 else 0
    for tr in (np.split(firme, np.flatnonzero(np.diff(firme) > 1) + 1) if len(firme) else []):       # e de dentro de cada gesto na areia: lá se procura de novo o jeito mais folgado de chegar, e dele se segue para os dois lados
        for n in (tr[len(tr) // 5], tr[-1 - len(tr) // 4]):
            c = (lado, round(float(A.t[k[n]]), 2)); S_ = []
            for th in guarda.get(c, [rg.uniform(lo, hi) * .85 for _ in range(26)]):
                th, (l_, f_, _), custo = acha(th, th, n, .3, 40); S_.append((custo, th))
            S_.sort(key=lambda x: x[0]); fica = []
            for custo, th in S_:
                if len(fica) < 2 and custo < S_[0][0] * 1.6 + 1 and all(np.degrees(np.linalg.norm(th - o)) > 12 for o in fica): fica.append(th)
            guarda[c] = fica
            for th in fica:
                (V, r1), (V2, r2) = segue(th, range(n, min(len(k), n + perto))), segue(th, range(n, max(-1, n - perto), -1)); V[:n], r1[:n] = V2[:n], r2[:n]; idas.append((V, r1))
    Vs, Rs = np.stack([x[0] for x in idas]), np.stack([x[1] for x in idas]); custo, veio = Rs[:, 0], np.zeros((len(k), len(idas)), int)
    for n in range(1, len(k)):                                              # fica com o caminho de menos tranco e menos erro entre todos
        c = custo[None] + (np.maximum(0., np.degrees(np.linalg.norm(Vs[:, None, n] - Vs[None, :, n - 1], axis=2)) - 8) / 4) ** 2
        veio[n] = c.argmin(1)
        custo = c.min(1) + Rs[:, n]
    b = int(custo.argmin())
    for n in range(len(k) - 1, -1, -1):
        S[n], b = Vs[b, n], veio[n, b]
    liso = gauss(S, .055 * DT / (A.t[k[1]] - A.t[k[0]]))
    for n in range(len(k)):
        S[n], (er[n], fura[n], quem[n]), _ = acha(liso[n], liso[n], n, 45., 14)
        R = fk(S[n])[0]
        torto[n] = [np.degrees(np.arccos(np.clip(a @ b, -1, 1))) for a, b in ((R @ u0, qu[n]), (R @ w0, qw[n]))]
    solta = (gauss(1 - rijo, .03 * DT / (A.t[k[1]] - A.t[k[0]])))[:, None]      # mão solta não precisa de milímetro: fica a linha lisa, sem o tremido de quem desvia quadro a quadro
    macio = gauss(S, .07 * DT / (A.t[k[1]] - A.t[k[0]]))
    S = macio * solta + gauss(S, .024 * DT / (A.t[k[1]] - A.t[k[0]])) * (1 - solta)
    for n in range(len(k)):
        _, (er[n], fura[n], quem[n]) = monta(S[n], S[n], n, 1., True)
    return cad, S, dict(pior_mm=float(1000 * er.max()), hora_pior=float(A.t[k][int(er.argmax())]), fura_mm=float(1000 * fura.max()), hora_fura=float(A.t[k][int(fura.argmax())]),
                        folga_junta=np.degrees(np.minimum(S - lo, hi - S)), torto_graus=torto.max(0).round(0).tolist(), serie=np.c_[1000 * er, 1000 * fura, quem, torto], ref=np.degrees(conforto).round(0).tolist())


def pincas_ang(A, k):
    ang, erro, F, solo = {}, {}, formas(), A.solo
    for lado in A.pl.get('so_maos', 'ED'):
        cad, th, erro[lado] = braco(A, lado, k, F, solo)
        ang.update(cad.solta(th))
        ang[f'pinca_{lado}_dedo'] = dedo_ang(A.e, lado, A.pin[lado].abre(A.t)[k])[:, None]
    return ang, erro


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
    if 'quanto' in k:                                                        # meio caído e fica assim: o doente (0 em pé, 1 no encaixe)
        return A.rosto.recolhe[olho].vai(t, dur, k['quanto'])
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
def monta_cena(plano, esq, altura, afunda=None):
    """o bicho com todos os gestos postos, antes de resolver as juntas"""
    if any(g['o'] == 'cobre' for g in plano.get('gestos', [])) and 'nivel' not in plano:
        import chao, gesto
        plano = dict(plano, nivel=chao.sem_cova, levou={l: max(a + (gesto.VAI + gesto.ARRASTA) * (b - a) for q, a, b, _, m in gesto.puxadas() if m == 'puxa' and q[-1] == l) for l in 'ED'})     # a hora em que cada mão acabou de levar o monte do lado dela: dali em diante ele não está mais no caminho
    A = Andar(plano, esq, altura, afunda)
    A.refaz, A.rosto, carga = A.atitude, Rosto(A), plano.get('carga')       # carga = lado da pinça que traz a trouxa
    A.pin = {l: Pinca(A, l, dict(CARREGA if carga == l else CESTO, **plano.get('pinca', {}).get(l, {}))) for l in 'ED'}
    import cena
    if carga:
        cena.g_carrega(A, 0., carga)
    for g in sorted(plano.get('gestos', []), key=lambda g: g['t']):
        g = dict(g)
        {**GESTOS, **cena.GESTOS}[g.pop('o')](A, g.pop('t'), **g)
    A.refaz()
    b = np.zeros((len(A.t), 2))                                              # cada pinça é um décimo do bicho: esticou o braço, o peso vai junto
    for p in A.pin.values():
        v = np.einsum('nji,nj->ni', A.Rc, p.mundo()[0] - A.pos)[:, :2]
        b += .10 * (v - v[0])
    A.braco_peso = gauss(b, .03)
    A.refaz()
    return A, plano


def anda(plano, esq, altura, afunda=None):
    A, plano = monta_cena(plano, esq, altura, afunda)
    qps = plano.get('qps', 60)
    passo = int(round(1 / DT / qps))
    if abs(passo * qps * DT - 1) > 1e-6:
        raise ValueError('qps precisa dividir 240')
    k = np.arange(int(round(A.dur * qps)) + 1) * passo + A.n0
    C = np.zeros((len(k), 4, 4))
    C[:, :3, :3], C[:, :3, 3], C[:, 3, 3] = A.Rc[k], A.pos[k], 1
    ang, erro, pts, ap = patas_ang(A, k)
    a2, erro_p = pincas_ang(A, k)
    if A.pl.get('nivel'):
        import fundo_mao
        for volta in range(7):                                              # mede na malha a parte da mão que toca a areia e acerta o punho por ela: caminho e fundo
            if not fundo_mao.acerta(A, k, C, esq, {**ang, **a2}, erro_p, volta):
                break
            a2, erro_p = pincas_ang(A, k)
    ang.update(a2)
    ang.update(A.rosto.ang(k))
    M, nomes = esq.mundo(C, ang), list(esq.nomes)
    for o, d in A.obj.items():
        pl = f'pinca_{d.pinca}_palma'
        W = M[:, nomes.index(pl)]
        onde = W[:, :3, :3] @ (pega(esq, d.pinca) - np.array(esq.p[pl]['pivo'], float)) + W[:, :3, 3]
        M = np.concatenate([M, d.mundo(k, onde)[:, None]], 1)
        nomes.append(o)
    ponta = []
    for p in PATAS:                                                          # pelas juntas, não pelo alvo: é esta que se mede
        n = f'pata_{p}_dactilo'
        W = M[:, esq.nomes.index(n)]
        ponta.append(W[:, :3, :3] @ (np.array(esq.p[n]['ponta'], float) - np.array(esq.p[n]['pivo'], float)) + W[:, :3, 3])
    pis = [(i, max(l[0], -9.), min(l[1], 99.), *l[2], float(A.h(l[2][0], l[2][1], max(l[0], 0.)))) for i, p in enumerate(PATAS) for l in A.ap[p] if l[1] > 0 and l[0] < A.dur + .5]
    jan = [{q: (v.tolist() if isinstance(v, np.ndarray) else v) for q, v in j.items() if q not in ('v', 's', 'nos', 'fase', 'capt', 'leva', 'xy', 'att', 'w')} for j in A.jan]
    for l in 'ED':
        erro_p[l].pop('folga_junta')
    serie = np.stack([erro_p[l].pop('serie') for l in 'ED'], 1)                # por quadro e lado: erro mm, entrou mm, em quê (0 e 1 olhos, 2 casco, 3 teto, 4 chão), giro fora do pedido
    info = dict(pata=erro, pinca=erro_p, janelas=jan, eventos=sorted(A.ev, key=lambda e: e['t']), plano=plano.get('nome', ''), chao=plano.get('chao', ''),
                objetos={o: dict(pinca=d.pinca, bolas=np.round(d.bolas, 5).tolist(), grosso=d.grosso, solta=d.abre) for o, d in A.obj.items()})
    rosto = {'recolhe': np.stack([np.clip(A.rosto.recolhe[l](A.t[k]), 0, 1) for l in 'ED'], 1).astype(np.float32), 'mira': np.stack([A.rosto.mira[l](A.t[k]) for l in 'ED'], 1).astype(np.float32)}     # por quadro e olho (E, D): 0 em pé a 1 no encaixe; e graus da haste (para a frente, para fora)
    rosto['contato'] = np.stack([(lambda W, o: W[:, :3, :3] @ (mao(esq, l)[4] - o) + W[:, :3, 3])(M[:, esq.nomes.index(f'pinca_{l}_palma')], np.array(esq.p[f'pinca_{l}_palma']['pivo'], float)) for l in 'ED'], 1).astype(np.float32)     # meio da beira de baixo de cada mão (E, D), no mundo
    return dict(**rosto, serie_pinca=serie.astype(np.float32), qps=qps, pecas=np.array(nomes), mundo=M.astype(np.float32), ponta=np.stack(ponta, 1).astype(np.float32), apoio=ap,
                carga=(A.c[k] * ap).astype(np.float32), peso=(A.peso[k] * ap).astype(np.float32), corpo=np.c_[A.pos[k], A.rola[k], A.arfa[k], A.gira[k]].astype(np.float32),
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
