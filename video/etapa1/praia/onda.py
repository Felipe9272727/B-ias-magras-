"""A onda da praia, em numpy puro: tudo sai de (lugar, tempo), sem simulacao e sem estado. Metros e segundos.

Coordenadas da beira: s = distancia subindo a praia a partir da linha d'agua parada (s < 0 e mar); l = distancia ao longo da praia.
Alturas relativas a agua parada.
Fisica usada: a lamina sobe freando pela gravidade na rampa e volta mais devagar (Shen e Meyer). Cada pedaco de espuma guarda um
rotulo q (quantos metros ele estava atras da ponta quando a onda parou no alto); o rotulo viaja com a agua, por isso a espuma nunca
escorrega: ela se abre quando a agua estica e fica presa na areia quando a agua some debaixo dela.
Formato dos vetores: l com forma (n, 1) e s com forma (n, m), ou os dois com a mesma forma."""
import numpy as np
G = 9.81
RAMPA = 0.119                 # seno da inclinacao da face da praia (6,8 graus)
TREF = 2.5                    # s: instante em que rotulo e metro coincidem
Q1 = 0.55                     # m: faixa perto da ponta em que o atrito segura a agua na volta
KAPA = 1.55                   # a agua do meio desce mais depressa que a beirada visivel
# ondas: hora em que chegam na linha d'agua, ate onde sobem (m ao longo da rampa), semente. Ritmo irregular de proposito.
ONDAS = [(-19.4, 3.5, 11), (-12.9, 4.0, 12), (-6.3, 3.3, 13), (0.9, 4.45, 14), (8.1, 3.55, 15), (13.0, 4.1, 16), (20.2, 3.7, 17), (25.1, 4.4, 18), (32.0, 3.4, 19)]
def usa(lista):
    """troca a sequencia de ondas: [(hora, ate onde sobe, semente), ...] da mais velha para a mais nova"""
    ONDAS[:] = [tuple(o) for o in lista]
BICO = -1.0                   # s onde a malha da lamina encontra a malha do mar


class Ladrilho:
    """Ruido que se repete a cada `lado` metros, feito uma vez e lido por interpolacao: rapido e igual em toda maquina."""
    def __init__(self, semente, lado, menor, maior, n=512, queda=1.6, alongado=1.):
        kx, ky = np.meshgrid(np.fft.fftfreq(n, lado / n), np.fft.fftfreq(n, lado / n)); k = np.hypot(kx, ky * alongado); a = np.zeros_like(k); m = (k >= 1 / maior) & (k <= 1 / menor); a[m] = k[m] ** -queda
        z = np.fft.ifft2(np.fft.fft2(np.random.default_rng(semente).standard_normal((n, n))) * a).real; self.z = (z / z.std()).astype(np.float32); self.n, self.lado = n, lado
    def __call__(self, x, y):
        n = self.n; u = np.asarray(x, np.float32) * (n / self.lado); v = np.asarray(y, np.float32) * (n / self.lado); i = np.floor(u); j = np.floor(v); fu = u - i; fv = v - j
        fu = fu * fu * (3 - 2 * fu); fv = fv * fv * (3 - 2 * fv); i = i.astype(np.int32) % n; j = j.astype(np.int32) % n; i1 = (i + 1) % n; j1 = (j + 1) % n; z = self.z
        return (z[j, i] * (1 - fu) + z[j, i1] * fu) * (1 - fv) + (z[j1, i] * (1 - fu) + z[j1, i1] * fu) * fv


_L = {}
_R = dict(lobo=(1, 24., .45, 3.2, 512, 1.7), lobinho=(2, 6., .07, .45, 512, 1.3), largo=(3, 160., 5., 60., 256, 1.6), mancha=(4, 12., .25, 2.2, 512, 1.5), torce=(5, 7., .10, 1.0, 512, 1.9),
          calombo=(7, 5., .05, .5, 512, 1.5), rolo=(8, 6., .05, .8, 512, 1.5), ondinha=(9, 2.4, .022, .16, 512, 1.1, 2.6), ondinha2=(10, 3.1, .035, .26, 512, 1.2, .6), duna=(12, 90., 1.6, 30., 512, 1.9))
def lad(nome):
    if nome not in _L: _L[nome] = Ladrilho(*_R[nome])
    return _L[nome]


def sobe(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def fundo(s):
    """altura do chao liso: face da praia, degrau raso e fundo suave"""
    s = np.asarray(s, np.float32); return np.where(s >= -1.6, s * RAMPA, -1.6 * RAMPA + .042 * (s + 1.6))


# tempo que a onda leva de s (mar) ate a linha d'agua: celeridade de agua rasa c = raiz(g (h + h0))
_sd = np.linspace(0, 160, 3201); _h = np.minimum(-fundo(-_sd), 3.2) + .17; _tau = np.concatenate([[0], np.cumsum((_sd[1:] - _sd[:-1]) / np.sqrt(G * .5 * (_h[1:] + _h[:-1])))])
def demora(s): return np.interp(-np.asarray(s), _sd, _tau).astype(np.float32)
def caminho(t): return -np.interp(t, _tau, _sd).astype(np.float32)          # onde esta a crista t segundos antes de chegar


_A = {}
def linguas(k, l, per=64., passo=.01):
    """desenho da beirada: linguas redondas (parabolas) encostadas umas nas outras; o encontro entre duas faz bico para o mar, como na praia"""
    if k not in _A:
        g = np.random.default_rng(900 + k); x = np.arange(0, per, passo); y = np.full(x.shape, -9.); c = 0.
        while c < per:
            larg = .26 + 1.1 * g.random() ** 1.6; alto = .05 * g.standard_normal() * (larg / .6) ** .5; rho = larg ** 2 / (8 * (.05 + .10 * g.random()) * min(1, larg / .55)); d = np.abs(x - c); d = np.minimum(d, per - d); y = np.maximum(y, alto - d * d / (2 * rho)); c += larg * .8
        n = 5; w = np.hanning(n + 2)[1:-1]; y = np.convolve(np.r_[y[-n:], y, y[:n]], w / w.sum(), 'same')[n:-n]; _A[k] = (x, (y - y.mean()).astype(np.float32))
    x, y = _A[k]; return np.interp(l, x, y, period=per).astype(np.float32)


def alcance(i, l):
    """ate onde a onda i sobe em cada l"""
    T, R, k = ONDAS[i]; return (R * (1 + .055 * lad('largo')(l, 7.7 * k)) + linguas(k, l) + .004 * lad('lobinho')(l, .61 * k)).astype(np.float32)


def mare(l):
    """linha de mare: ate onde chegou a maior onda da mare cheia, um pouco acima do que as ondas de agora alcancam"""
    a = 4.44 * (1 + .03 * lad('largo')(l, 55.)) + linguas(7, l) * 1.1; return np.maximum(a, np.max([alcance(i, l) for i in range(len(ONDAS))], 0) + .07).astype(np.float32)


def chega(i, l):
    """hora em que a onda i toca a linha d'agua em cada l"""
    T, R, k = ONDAS[i]; return (T + .16 * lad('largo')(l, 3.3 * k) + .05 * lad('lobo')(l, 2.1 * k + 5) + .012 * (-1) ** k * np.clip(l, -20, 60)).astype(np.float32)


def g_estica(tp): return (np.maximum(tp, 1e-3) / TREF) ** (2 / 3)


RECUO = 1.8                              # quantas vezes a volta demora mais que a subida
class Onda:
    """a onda i na rampa, no tempo t, para cada l"""
    def __init__(o, i, l, t):
        o.i, o.l, o.k = i, l, ONDAS[i][2]; o.T = chega(i, l); o.R = alcance(i, l); o.tu = np.sqrt(2 * o.R / (G * RAMPA)) * .96; o.td = o.tu * RECUO; o.tp = (t - o.T).astype(np.float32); o.frente = o.beirada(o.tp)
    def _alto(o, tp):
        """ponta durante a subida; o desenho das linguas nasce no caminho: no comeco a frente e quase reta"""
        u = np.clip(tp / o.tu, 0, 1); R0 = ONDAS[o.i][1]; return np.where(tp < 0, caminho(np.maximum(-tp, 0)), (R0 + (o.R - R0) * u ** 1.5) * (1 - (1 - u) ** 2))
    def beirada(o, tp):
        """ate onde ha agua visivel"""
        x = np.maximum(tp - o.tu, 0) / o.td; return np.where(x > 0, o.R * (1 - x * x), o._alto(tp)).astype(np.float32)
    def onde(o, q, tp):
        """lugar s do rotulo q no tempo tp"""
        x = np.maximum(tp - o.tu, 0) / o.td; p = np.maximum(q, 0); return (np.where(x > 0, o.R, o._alto(tp)) - q * g_estica(tp) - KAPA * o.R * x * x * p / (p + Q1)).astype(np.float32)
    def estica(o, q, tp):
        """quanto um metro de rotulo ocupa agora (m)"""
        x = np.maximum(tp - o.tu, 0) / o.td; p = np.maximum(q, 0); return (g_estica(tp) + KAPA * o.R * x * x * Q1 / (p + Q1) ** 2).astype(np.float32)
    def rotulo(o, s, tp):
        """rotulo q do pedaco de agua que esta em s no tempo tp"""
        x = np.maximum(tp - o.tu, 0) / o.td; g = g_estica(tp); d = o.R - s; b = g * Q1 + KAPA * o.R * x * x - d; volta = (-b + np.sqrt(b * b + 4 * g * np.maximum(d, 0) * Q1)) / (2 * g)
        return np.where(x > 0, np.where(d > 0, volta, d), (o._alto(tp) - s) / g).astype(np.float32)
    def seca(o, s):
        """hora (desde a chegada) em que a beirada visivel passa por s na volta; -1000 onde a onda nao alcancou"""
        x = 1 - s / o.R; return np.where(x > 0, o.tu + o.td * np.sqrt(np.clip(x, 0, 1)), -1e3).astype(np.float32)
    def velocidade(o, s):
        """velocidade da agua subindo a praia (m/s)"""
        e = .02; q = o.rotulo(s, o.tp); return np.where(o.tp < .03, 0, np.clip((o.onde(q, o.tp + e) - o.onde(q, o.tp - e)) / (2 * e), -2.6 * sobe(.3, 1.2, o.tp), 3.4)).astype(np.float32)
    def lamina(o, s):
        """espessura da agua (m); negativa na frente da ponta"""
        d = o.frente - s; x = np.maximum(o.tp, 0); tau = np.maximum(o.tp - o.tu, 0); a = .0085 + .084 * np.exp(-x / .72); a = a * np.where(tau > 0, np.exp(-tau / 1.9) * .88 + .12, 1); lam = .26 + .12 * x; p = .5 + .5 * sobe(-.5, 1.2, tau)
        dd = np.maximum(d, 0); para = sobe(-.75, .10, o.tp - o.tu); lente = (.0038 * (1 - para) + .0004) * np.sqrt(1 - np.exp(-dd / (.006 + .10 * para))); a = a * (1 - para * np.exp(-dd / .09))      # ao parar, a ponta grossa se esparrama e afina ate sumir
        return np.where(d > 0, np.maximum(a * (1 - np.exp(-2 * dd / lam)) ** p, lente), np.maximum(d, -.3) * .05).astype(np.float32)
    def filme0(o, s): return .0002 + .0021 * sobe(.02, .30, o.R - s)                     # o que sobra na areia no instante em que a beirada passa voltando
    def inicio(o):
        """rotulo onde a espuma comeca, atras da ponta da agua"""
        l, k = o.l, o.k; return .002 + .010 * sobe(-.2, 1.8, lad('lobo')(l, 9.1 * k)) + .003 * np.abs(lad('lobinho')(l, 4.3 * k)) + .020 * np.clip(.3 + lad('calombo')(l * 1.3, 5.3 * k), 0, 2) + .006 * np.clip(.4 + lad('calombo')(l * 5., 3.1 * k), 0, 2)
    def espuma(o, s=None, q=None):
        """cobertura de espuma que se quer (0 a 1) no lugar s, ou no rotulo q. So diminui com o tempo; onde ha mais furo, mais furo abre.
        Chega toda branca da quebra; em um segundo e pouco sobra a beirada grossa (larga aqui, um fio ali) e, atras, manchas soltas"""
        if q is None: ts = o.seca(s); preso = (o.tp > ts) & (ts > 0); te = np.where(preso, ts, o.tp); q = o.rotulo(s, te); seco = np.where(preso, o.tp - ts, 0)
        else: te = o.tp; seco = 0.; preso = None
        l, k = o.l, o.k; ini = o.inicio(); larg = .030 + .30 * sobe(-.35, 2.0, lad('lobo')(l * .9, 3.9 * k) + .55 * lad('mancha')(l, 1.1 * k)) ** 1.3
        m1 = lad('mancha')(q * .85, l + 1.7 * k); m2 = lad('torce')(q * .7, l + 2.9 * k); b = np.exp(-np.square(q / larg * (1 + .30 * np.clip(m2, -1.5, 1.5)))); ilha = sobe(.35, 1.35, m1 + .45 * m2 - .22 * np.clip(q - .9, 0, 3)); v = np.maximum(te - .25, 0)
        nova = np.exp(-np.maximum(te - .15, 0) / (.50 + .22 * np.clip(m1, -1.5, 1.5))); D = np.maximum(.93 * nova, np.maximum(b * (1.02 - .065 * v - .035 * v * (1 - .5 * np.clip(m2, -1, 1))), ilha * .62 * np.exp(-v / 2.6))) + .030 * np.exp(-v / 2.2); D = D * sobe(ini, ini + .010, q)
        D = (D - .035 * seco) * np.exp(-seco / 2.1) * (te > -1.2); D = np.clip(D, 0, 1).astype(np.float32); return D if preso is None else (D, q.astype(np.float32), preso)
    def fases(o, s, q):
        """desenho fino da espuma ao longe: duas copias da textura andando com a agua, cada uma recomecando quando a outra manda. Devolve (cA, cB, peso de B)"""
        ts = o.seca(s); te = np.where((o.tp > ts) & (ts > 0), ts, o.tp); f = np.interp(te, RECOMECA, np.arange(len(RECOMECA))); a = 2 * np.round(f / 2); b = 2 * np.floor(f / 2) + 1; n = len(RECOMECA) - 1; R = np.asarray(RECOMECA, np.float32)
        return o.onde(q, R[np.clip(a, 0, n).astype(int)]), o.onde(q, R[np.clip(b, 0, n).astype(int)]), np.clip((1 - np.abs(f - b) - .08) / .84, 0, 1).astype(np.float32)      # a copia que pula de lugar fica com peso zero um pouco antes e um pouco depois do pulo


RECOMECA = [.10, .25, .5, .95, 1.7, 2.7, 3.5, 4.2, 4.9, 5.6, 6.3, 7.2, 8.5]
def limiar(D, w):
    """valor da mistura (1-w) P0 + w P1 acima do qual sobra exatamente a cobertura D (P0 e P1 sao posicoes de 0 a 1)"""
    a = np.minimum(w, 1 - w); b = 1 - a; c = 1 - np.clip(D, 0, 1); a = np.maximum(a, 1e-4); ab = 2 * a * b
    return np.where(c < a / (2 * b), np.sqrt(ab * c), np.where(c <= 1 - a / (2 * b), c * b + a / 2, 1 - np.sqrt(np.maximum(ab * (1 - c), 0)))).astype(np.float32)


def beirada_grossa(i, l0, l1):
    """o cordao de bolhas da frente da espuma, de 1 a 3 cm de largura: meias esferas de 2 a 12 mm, as grandes atras, e miudas empilhadas em volta. Estouram na ordem de tamanho, as grandes primeiro"""
    g = np.random.default_rng(7000 + i); k = ONDAS[i][2]; L = np.linspace(l0, l1, 2000); I = Onda(i, L, 0.).inicio() + .020 * np.clip(.15 + lad('calombo')(L * 1.7, 8.1 * k), 0, 1.6) ** .8 + .0035 * np.clip(.4 + lad('calombo')(L * 6., 6.3 * k), 0, 2); larg = .010 + .019 * sobe(-.9, 1.1, lad('calombo')(L * 2.1, 2.7 * k));      # lobulos de 2 a 6 cm, e dentinhos
    n = int((l1 - l0) * 2600)
    r = np.sort(.001 + .005 * g.random(n) ** 2.6)[::-1]; l = g.uniform(l0, l1, n); w = np.interp(l, L, larg); r = np.minimum(r, .30 * w * g.uniform(.55, 1., n)); f = np.clip((r - .001) / .005, 0, 1); d = np.maximum(w * np.clip(.18 + .80 * f ** .5 + g.normal(0, .20, n), 0, 1.05), r); q = np.interp(l, L, I) + d; Q, LL, RR = [], [], []; vaga = g.random(n) < .35 + .65 * sobe(-.8, .4, lad('calombo')(l * 2., 4.4 * k))
    for a, b, c, v in zip(q, l, r, vaga):
        if not v or (Q and (np.hypot(np.array(Q) - a, np.array(LL) - b) < .86 * (np.array(RR) + c)).any()): continue
        Q.append(a); LL.append(b); RR.append(c)
    Q, LL, RR = (np.array(v) for v in (Q, LL, RR)); m = int((l1 - l0) * .020 * 3.4e6); l = g.uniform(l0, l1, m); w = np.interp(l, L, larg); d = w * 1.15 * g.random(m) ** .8; x = np.clip(d / (1.15 * w), 0, 1); r = .00022 + .00060 * g.random(m) ** 2.2 * (.5 + .5 * x); alto = (.0004 + .0022 * np.sin(np.pi * x ** .7) * (.6 + .4 * sobe(-1, 1, lad('calombo')(l * 4., d * 30.)))) * g.random(m) ** .8; q = np.interp(l, L, I) + d; fica = np.ones(m, bool)
    for a, b, c in zip(Q, LL, RR): fica &= (q - a) ** 2 + (l - b) ** 2 + alto ** 2 > (.97 * c) ** 2
    f = np.clip((RR - .001) / .005, 0, 1); vg = .42 + 1.5 * (1 - f) ** 1.5 + .14 * g.random(len(RR)); vm = 1.3 + 2.2 * g.random(m) ** 1.5
    return {c: np.concatenate(v).astype(np.float32) for c, v in dict(meio=(np.interp(LL, L, I + .5 * larg), np.interp(l, L, I + .5 * larg)[fica]), q=(Q, q[fica]), l=(LL, l[fica]), r=(RR, r[fica]), alto=(0 * Q, alto[fica]), vida=(vg, vm[fica])).items()}


def na_rampa(l, t, antes=1.6, depois=16.):
    """ondas que ainda contam na rampa, da mais velha para a mais nova"""
    return [Onda(i, l, t) for i, (T, R, k) in enumerate(ONDAS) if T - antes <= t <= T + depois]


def filme(s, ondas):
    """agua que sobra entre os graos depois que a beirada passou (m acima da areia lisa): comeca cobrindo o grao e vai afundando; em baixo demora mais"""
    f = np.full(np.broadcast(s, ondas[0].l).shape, -.004, np.float32)
    for o in ondas:
        ts = o.seca(s); idade = o.tp - ts; tau = (3.2 + 11. * np.clip(1 - s / o.R, 0, 1)) * np.clip(1 + .30 * lad('mancha')(s, o.l), .4, 1.7); f = np.where((ts > 0) & (idade > 0) & (o.frente < s), (o.filme0(s) + .0012) * np.exp(-np.maximum(idade, 0) / tau) - .0012, f)
    f = np.where(f < .0004, f - 3. * (.0004 - f), f)                                       # abaixo do grao ele some depressa: nao sobra pedacinho de espelho
    return np.where(s < .5, np.maximum(f, .0008 - .0024 * np.maximum(s, 0)), f).astype(np.float32)


def mar(s, l, t):
    """superficie do mar perto da praia: (altura, espuma 0 a 1, coordenada da espuma, quanto a crista quebra aqui, empurrao para a praia em m/s).
    A agua quase nao anda com a onda: e empurrada um pouco e volta; por isso a espuma de tras fica no lugar e so estica."""
    s = np.asarray(s, np.float32); forma = np.broadcast(s, l).shape; eta = np.full(forma, -.012, np.float32); D = np.zeros(forma, np.float32); emp = np.zeros(forma, np.float32); Q = np.zeros(forma, np.float32); vel = np.zeros(forma, np.float32)
    d = np.maximum(-s, 0); de = demora(s); prof = -fundo(np.minimum(s, 0)) + .05; c = np.sqrt(G * (np.minimum(prof, 3.2) + .12)); some = 1 - sobe(-.75, -.05, s); torto = sobe(1., 14., d); longe = 1 - sobe(25., 70., d) * .35; rl = lad('rolo')
    for i, (T, R, k) in enumerate(ONDAS):
        if T - 42 > t or T + 9 < t: continue
        th = t - (chega(i, l) - de) + .22 * lad('largo')(l + 2.3 * d, 5.1 * k) * torto                # segundos desde que a crista passou por aqui
        H0 = .34 * (R / 4) ** 1.3 * (1 + .30 * lad('largo')(l * 2.2, 8.3 * k + d * .12)); rasa = H0 * np.clip((1.4 / prof) ** .25, 1, 1.55); Hb = .66 * prof + .035; quebra = sobe(.78, 1.12, rasa / Hb); H = np.minimum(rasa, Hb) * longe
        wf = .40 - .31 * quebra; wb = 1.15 + .035 * d; tras = np.clip(th / (.55 * wb), 0, 20); perfil = np.where(th < 0, np.exp(-np.square(np.clip(th / wf, -9, 0))), .62 / np.cosh(tras) ** 2 + .38 * np.exp(-np.clip(th / wb, 0, 40)))
        rolo = sobe(-1.35 * wf, -.35 * wf, th); forca = quebra * rolo; passou = np.clip(th - .22, 0, 60); grumo = forca * np.exp(-passou / .8) * H * (.16 * rl(s * 1.1 - 1.2 * t, l + 1.3 * k) + .10 * rl(l * 2.1, s * 2.3 - 2.6 * t + k))
        eta += (H * perfil + grumo).astype(np.float32) * some; Q = np.maximum(Q, quebra * np.exp(-np.square(np.clip((th - .05) / .22, -9, 9))))
        D = np.maximum(D, forca * (.30 * np.exp(-passou / 4.5) + .70 * np.exp(-passou / .55)) * (1 + np.minimum(passou, 2) * .22 * np.clip(lad('mancha')(s * .8, l + 2.9 * k), -1.4, 1.4)))
        fora = np.exp(-np.clip(th, 0, 60) / 3.2); ent = 1 - np.exp(-np.clip(th, 0, 60) / .35); emp += np.where(th > 0, 3. * H * ent * fora, 0).astype(np.float32); vel += np.where(th > -wf, H * perfil * c / (prof + .15) * .6, 0).astype(np.float32)
    return eta, np.clip(D, 0, 1).astype(np.float32), (s - emp).astype(np.float32), Q.astype(np.float32), vel * some


def onda_miuda(s, l, t):
    """ondinha de vento e de ressaca sobre o mar perto (m)"""
    a = lad('ondinha2'); return .006 * (a(s * .33 - .20 * t, l * .33 + .05 * t) + a(s * .21 + .11 * t, l * .24 - .09 * t + 1.7))


def escuro(s, l, t, lustro=False):
    """quanto a areia esta escura de molhada (0 a 1) e, com lustro=True, tambem quanto ela ainda espelha o ceu: de uma vez quando a agua chega, secando devagar; a beirada do molhado e um pouco borrada pela agua que sobe entre os graos"""
    s = np.asarray(s, np.float32); forma = np.broadcast(s, l).shape; e = np.zeros(forma, np.float32); u = e.copy(); gasta = np.clip(1 + .45 * lad('mancha')(s, l), .35, 1.9); b = s + .010 * lad('lobinho')(l, s) + .006 * lad('calombo')(l, s)
    for i, (T, R, k) in enumerate(ONDAS):
        if T > t or T + 70 < t: continue
        o = Onda(i, l, t); ts = o.seca(b); dentro = (o.frente + .006 > b) & (o.tp > 0); idade = np.maximum(o.tp - ts, 0); e = np.maximum(e, np.where(dentro, 1, np.where(ts > 0, (o.tp > ts) * np.exp(-idade / (26 + 90 * np.clip(1 - s / o.R, 0, 1))), 0)))
        if lustro: u = np.maximum(u, np.where(dentro, 1, np.where(ts > 0, (o.tp > ts) * np.exp(-np.square(idade / (gasta * (3.4 + 9 * np.clip(1 - s / o.R, 0, 1))))), 0)))
    return (e.astype(np.float32), u.astype(np.float32)) if lustro else e.astype(np.float32)


class Bolhas:
    """bolhas soltas da onda i: cada uma tem rotulo (q, l) e raio. Andam em jangadas de dois tamanhos que se afastam quando a agua estica:
    a espuma rasga em vez de esticar. A jangada pequena encalha inteira e vai se gastando pela borda."""
    def __init__(b, i, q, l, r, P, lado, grossa=None, rala=False):
        g = np.random.default_rng(4000 + i); b.i, b.k, b.q, b.l, b.r = i, ONDAS[i][2], q.astype(np.float32), l.astype(np.float32), r.astype(np.float32); n = len(P); b.u = g.random(len(q)).astype(np.float32)
        b.q2, b.l2, _, f2 = b._jangada(.17, 1 + i); b.q1, b.l1, borda, f1 = b._jangada(.045, 50 + i); b.solta1 = (1.05 + 1.1 * f2).astype(np.float32); b.solta0 = (1. + .16 * f1).astype(np.float32); b.borda = borda
        b.P = P[np.floor((l + .37 * i) / lado * n).astype(int) % n, np.floor((q + .61 * i) / lado * n).astype(int) % n]; b.ts = b._encalha()
        b.vida = .5 + 2.6 * b.u ** 1.6; b.alto = np.zeros(len(q), np.float32); b.cheia = np.zeros(len(q), bool)
        b.denso = np.ones(len(q), np.float32); b.rala = rala
        if rala:                                                     # espuma rala: densa so na frente da onda; atras, furos de varios tamanhos e fiapos que ligam uma placa a outra
            atras = np.maximum(b.q - Onda(i, b.l, 0.).inicio(), 0); b.denso = np.exp(-np.square(atras / (.07 + .05 * np.clip(lad('mancha')(b.l, 3.7 * b.k), -1, 1)))).astype(np.float32); e = 2.7
            b.furo = P[np.floor(((l * e + .71) / lado) % 1 * n).astype(int) % n, np.floor(((q * e + .29) / lado) % 1 * n).astype(int) % n]; b.furo = b.furo > .50 * (1 - b.denso) * (.75 + .5 * b.u); b.fio = (np.abs(lad('torce')(b.q * .9, b.l * 1.5 + 2.1 * b.k)) < .085) | (np.abs(lad('mancha')(b.q * 2.2 + 5., b.l * 3.1)) < .06)
            b.r = b.r * (1 + (1 - b.denso) * (np.clip(np.exp(.42 * np.random.default_rng(7000 + i).normal(size=len(q))), .55, 2.1) - 1)).astype(np.float32)      # tamanhos bem misturados: iguais, elas viravam escama
        if grossa: b._junta(grossa)
    def _junta(b, g):
        """a beirada grossa entra por cima da renda; a renda sai de dentro das bolhas grandes"""
        G = g['r'] > .00095; fica = np.ones(len(b.q), bool)
        for q, l, r in zip(g['q'][G], g['l'][G], g['r'][G]): fica &= (b.q - q) ** 2 + (b.l - l) ** 2 > (.95 * r) ** 2
        n = Bolhas(b.i, g['q'], g['l'], g['r'], np.ones((2, 2), np.float32) * 2, 1.); n.vida = g['vida']; n.alto = g['alto']; n.cheia[:] = True; n.q1 = n.q2 = g['meio']; n.l1 = n.l2 = n.l; n.solta1[:] = n.solta0[:] = 1.05; n.ts = n._encalha()      # o cordao anda e para inteiro: em jangadas ele rachava numa fenda reta
        for k, v in list(vars(b).items()):
            if isinstance(v, np.ndarray): setattr(b, k, np.concatenate([v[fica], getattr(n, k)]))
    def _jangada(b, tam, sem):
        """celulas tortas de tamanho `tam`: centro da jangada de cada bolha, quao perto da borda ela esta (0 a 1) e um sorteio por jangada"""
        g = np.random.default_rng(6000 + sem); a = lad('torce'); u = (b.q + .30 * tam * a(b.q / tam * .22, b.l / tam * .22)) / tam; v = (b.l + .30 * tam * a(b.l / tam * .22 + 3, b.q / tam * .22)) / tam; i0, j0 = np.floor(u).astype(int), np.floor(v).astype(int); m = 211
        cx, cy, f = g.random((m, m)), g.random((m, m)), g.random((m, m)); d1 = np.full(len(u), 9e9); d2 = d1.copy(); bq, bl, bf = np.zeros(len(u)), np.zeros(len(u)), np.zeros(len(u))
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                I, J = (i0 + di) % m, (j0 + dj) % m; x = i0 + di + cx[I, J]; y = j0 + dj + cy[I, J]; d = np.hypot(x - u, y - v); z = d < d1; d2 = np.where(z, d1, np.minimum(d2, d)); d1 = np.where(z, d, d1); bq = np.where(z, x, bq); bl = np.where(z, y, bl); bf = np.where(z, f[I, J], bf)
        return (bq * tam).astype(np.float32), (bl * tam).astype(np.float32), (1 - sobe(.02, .42, d2 - d1)).astype(np.float32), bf.astype(np.float32)
    def _s(b, o2, tp, j=slice(None), centro=False):
        """lugar ao longo da rampa (da bolha, ou do centro da jangada pequena dela)"""
        q2 = np.maximum(b.q2[j], .01); e = o2.estica(q2, tp); s = o2.onde(q2, tp) - (b.q1[j] - b.q2[j]) * np.minimum(e, b.solta1[j]); return s if centro else s - (b.q[j] - b.q1[j]) * np.minimum(e, b.solta0[j])
    def _encalha(b):
        """hora em que a beirada passa pelo centro da jangada na volta: dai em diante ela fica parada na areia"""
        o = Onda(b.i, b.l1, 0.); o2 = Onda(b.i, b.l2, 0.); a = o.tu.copy(); z = o.tu + o.td
        for _ in range(14): m = (a + z) / 2; fora = b._s(o2, m, centro=True) > o.beirada(m); z = np.where(fora, m, z); a = np.where(fora, a, m)
        return np.where(z > o.tu + o.td - .01, 99., z).astype(np.float32)
    def agora(b, t, novas=()):
        """(indices vivos, s, encalhada) no tempo t; `novas` = ondas mais novas, que lavam as bolhas encalhadas"""
        o = Onda(b.i, b.l, t); tp = o.tp; te = np.minimum(tp, b.ts); o.tp = te; D = o.espuma(q=b.q); seco = np.maximum(tp - b.ts, 0); D = (D - .05 * seco) * np.exp(-seco / 2.); gasta = b.borda * (.035 * np.maximum(te - 1.2, 0) + .10 * np.minimum(seco, 2.))
        vale = b.P - gasta > 1 - D; vale = (vale & b.furo) | (b.fio & (b.P - gasta > .74 - D) & (D > .05)) if b.rala else vale
        j = np.nonzero(vale & (tp > .05) & (np.where(b.cheia, tp - o.tu + .35, seco) < b.vida))[0]; s = b._s(Onda(b.i, b.l2[j], t), te[j], j); w = Onda(b.i, b.l[j], t); solta = te[j] < b.ts[j]; s = np.where(solta & (te[j] < w.tu), np.minimum(s, w.beirada(te[j]) - .0015 - .5 * b.r[j]), s); fica = s > -.3      # so na subida: na volta a beirada que foge juntava as bolhas num risco
        for n in novas: fica &= Onda(n, b.l[j], t).frente < s - .002
        return j[fica], s[fica].astype(np.float32), (~solta)[fica]
