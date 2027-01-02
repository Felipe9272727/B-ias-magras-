"""A onda da praia, em numpy puro: tudo sai de (lugar, tempo), sem simulacao e sem estado. Metros e segundos.

Coordenadas da beira: s = distancia subindo a praia a partir da linha d'agua parada (s < 0 e mar); l = distancia ao longo da praia.
Fisica usada: a lamina sobe freando pela gravidade na rampa e volta mais devagar (Shen e Meyer). Cada pedaco de espuma guarda um
rotulo q (quantos metros ele estava atras da ponta quando a onda parou no alto); o rotulo viaja com a agua, por isso a espuma
nunca escorrega: ela estica quando a agua estica e fica presa na areia quando a agua some debaixo dela."""
import numpy as np
G = 9.81
RAMPA = 0.119                 # seno da inclinacao da face da praia (6,8 graus)
TREF = 2.5                    # s: instante em que rotulo e metro coincidem
Q1 = 0.55                     # m: faixa perto da ponta em que o atrito segura a agua na volta
KAPA = 1.55                   # a agua do meio desce mais depressa que a beirada visivel
# ondas: hora em que chegam na linha d'agua, ate onde sobem (m ao longo da rampa), semente. Ritmo irregular de proposito.
ONDAS = [(-19.4, 3.5, 11), (-12.9, 4.0, 12), (-6.3, 3.3, 13), (0.9, 4.45, 14), (8.1, 3.55, 15), (13.0, 4.1, 16), (20.2, 3.7, 17), (25.1, 4.4, 18), (32.0, 3.4, 19)]


class Ladrilho:
    """Ruido que se repete a cada `lado` metros, feito uma vez e lido por interpolacao: rapido e igual em toda maquina."""
    def __init__(self, semente, lado, menor, maior, n=512, queda=1.6):
        k = np.hypot(*np.meshgrid(np.fft.fftfreq(n, lado / n), np.fft.fftfreq(n, lado / n))); a = np.zeros_like(k); m = (k >= 1 / maior) & (k <= 1 / menor); a[m] = k[m] ** -queda
        z = np.fft.ifft2(np.fft.fft2(np.random.default_rng(semente).standard_normal((n, n))) * a).real; self.z = (z / z.std()).astype(np.float32); self.n, self.lado = n, lado
    def __call__(self, x, y):
        n = self.n; u = np.asarray(x, np.float32) * (n / self.lado); v = np.asarray(y, np.float32) * (n / self.lado); i = np.floor(u); j = np.floor(v); fu = u - i; fv = v - j
        fu = fu * fu * (3 - 2 * fu); fv = fv * fv * (3 - 2 * fv); i = i.astype(np.int64) % n; j = j.astype(np.int64) % n; i1 = (i + 1) % n; j1 = (j + 1) % n; z = self.z
        return (z[j, i] * (1 - fu) + z[j, i1] * fu) * (1 - fv) + (z[j1, i] * (1 - fu) + z[j1, i1] * fu) * fv


_L = {}
def lad(nome):
    """ladrilhos de ruido com nome fixo"""
    if nome not in _L:
        _L[nome] = dict(lobo=lambda: Ladrilho(1, 24., .45, 3.2, 512, 1.7), lobinho=lambda: Ladrilho(2, 6., .07, .45, 512, 1.3), largo=lambda: Ladrilho(3, 160., 5., 60., 256, 1.6),
                        mancha=lambda: Ladrilho(4, 12., .25, 2.2, 512, 1.5), torce=lambda: Ladrilho(5, 7., .10, 1.0, 512, 1.9), torce2=lambda: Ladrilho(6, 7.3, .10, 1.0, 512, 1.9), calombo=lambda: Ladrilho(7, 5., .05, .5, 512, 1.5))[nome]()
    return _L[nome]


def sobe(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def fundo(s):
    """altura do chao liso em relacao a agua parada: face da praia, degrau raso e fundo suave"""
    s = np.asarray(s, np.float32); d = -s
    return np.where(s >= -1.6, s * RAMPA, -1.6 * RAMPA - .042 * (d - 1.6))


# tempo que a onda leva de s (mar) ate a linha d'agua: celeridade de agua rasa c = raiz(g (h + h0))
_sd = np.linspace(0, 160, 3201); _h = np.minimum(-fundo(-_sd), 3.2) + .17; _tau = np.concatenate([[0], np.cumsum((_sd[1:] - _sd[:-1]) / np.sqrt(G * .5 * (_h[1:] + _h[:-1])))])
def demora(s): return np.interp(-np.asarray(s), _sd, _tau).astype(np.float32)
def caminho(t): return -np.interp(t, _tau, _sd).astype(np.float32)          # onde esta a crista t segundos antes de chegar


_A = {}
def _linguas(k, per=64., passo=.01):
    """desenho da beirada: linguas redondas (parabolas) encostadas umas nas outras; o encontro entre duas faz bico para o mar, como na praia"""
    if k not in _A:
        g = np.random.default_rng(900 + k); x = np.arange(0, per, passo); y = np.full(x.shape, -9.); c = 0.
        while c < per:
            larg = .28 + 1.1 * g.random() ** 1.6; alto = .05 * g.standard_normal() * (larg / .6) ** .5; rho = larg ** 2 / (8 * (.05 + .10 * g.random()) * min(1, larg / .55)); d = np.abs(x - c); d = np.minimum(d, per - d); y = np.maximum(y, alto - d * d / (2 * rho)); c += larg * .8
        n = 7; w = np.hanning(n + 2)[1:-1]; y = np.convolve(np.r_[y[-n:], y, y[:n]], w / w.sum(), 'same')[n:-n]; _A[k] = (x, (y - y.mean()).astype(np.float32), per)
    return _A[k]


def alcance(i, l):
    """ate onde a onda i sobe em cada l"""
    T, R, k = ONDAS[i]; x, y, per = _linguas(k); return (R * (1 + .075 * lad('largo')(l, 7.7 * k)) + np.interp(l, x, y, period=per) + .004 * lad('lobinho')(l, .61 * k)).astype(np.float32)


def chega(i, l):
    """hora em que a onda i toca a linha d'agua em cada l"""
    T, R, k = ONDAS[i]; return (T + .16 * lad('largo')(l, 3.3 * k) + .05 * lad('lobo')(l, 2.1 * k + 5) + .012 * (-1) ** k * np.clip(l, -20, 60)).astype(np.float32)


def tempos(R):
    """duracao da subida e da volta para um alcance R (a volta e uns 30% mais longa)"""
    tu = np.sqrt(2 * R / (G * RAMPA)) * .96; return tu, tu * 1.32


def g_estica(tp): return (np.maximum(tp, 1e-3) / TREF) ** (2 / 3)


class Onda:
    """estado da onda i nos pontos (s, l) no tempo t"""
    def __init__(o, i, s, l, t):
        o.i = i; o.s = s; o.l = l; o.T = chega(i, l); o.tp = (t - o.T).astype(np.float32); o.R = alcance(i, l); o.tu, o.td = tempos(o.R); u = np.clip(o.tp / o.tu, 0, 1)
        # o desenho das linguas nasce durante a subida: no comeco a frente e quase reta
        R0 = ONDAS[i][1]; o.Re = R0 + (o.R - R0) * u ** 1.5
        sobe_ = np.where(o.tp < 0, caminho(-o.tp), o.Re * (1 - (1 - u) ** 2)); o.tau = np.maximum(o.tp - o.tu, 0); E = o.R * (o.tau / o.td) ** 2
        o.frente = np.where(o.tau > 0, o.R - E, sobe_).astype(np.float32); o.dist = o.frente - s              # > 0: atras da ponta (molhado)
        o.E = E
    def rotulo(o, tp=None):
        """q: metros atras da ponta, no instante de referencia, do pedaco de agua que esta aqui agora"""
        tp = o.tp if tp is None else tp; tau = np.maximum(tp - o.tu, 0); g = g_estica(tp); u = np.clip(tp / o.tu, 0, 1); Re = ONDAS[o.i][1] + (o.R - ONDAS[o.i][1]) * u ** 1.5
        sobe_ = np.where(tp < 0, caminho(-tp), Re * (1 - (1 - u) ** 2)) - o.s; A = KAPA * o.R * (tau / o.td) ** 2; d = o.R - o.s; b = g * Q1 + A - d
        volta = (-b + np.sqrt(b * b + 4 * g * np.maximum(d, 0) * Q1)) / (2 * g); return np.where(tau > 0, np.where(d > 0, volta, d), sobe_ / g).astype(np.float32)
    def onde(o, q, tp):
        """lugar s do rotulo q no tempo tp (o caminho de volta do rotulo)"""
        tau = np.maximum(tp - o.tu, 0); g = g_estica(tp); u = np.clip(tp / o.tu, 0, 1); Re = ONDAS[o.i][1] + (o.R - ONDAS[o.i][1]) * u ** 1.5
        return np.where(tau > 0, o.R, np.where(tp < 0, caminho(-tp), Re * (1 - (1 - u) ** 2))) - q * g - KAPA * o.R * (tau / o.td) ** 2 * np.maximum(q, 0) / (np.maximum(q, 0) + Q1)
    def seca(o):
        """hora (desde a chegada) em que a beirada visivel passa por aqui na volta; infinito onde a onda nao alcancou"""
        x = 1 - o.s / o.R; return np.where(x > 0, o.tu + o.td * np.sqrt(np.clip(x, 0, 1)), -1e3).astype(np.float32)
    def velocidade(o):
        """velocidade da agua subindo a praia (m/s)"""
        u = np.clip(o.tp / o.tu, 0, 1); vf = np.where(o.tau > 0, 0, 2 * o.R / o.tu * (1 - u)); q = np.maximum(o.rotulo(), 0); v = vf - 2 / 3 * q * g_estica(o.tp) / np.maximum(o.tp, .15)
        return np.where(o.tp < 0, 0, np.where(o.tau > 0, v - 2 * KAPA * o.R * o.tau / o.td ** 2 * q / (q + Q1), v)).astype(np.float32)
    def lamina(o):
        """espessura da agua na rampa (m); negativa na frente da ponta, para a beirada cair no lugar exato da malha"""
        x = np.maximum(o.tp, 0); a = .016 + .075 * np.exp(-x / .85); a = a * np.where(o.tau > 0, np.exp(-o.tau / 1.7) * .9 + .1, 1); lam = .30 + .12 * x; p = .5 + .5 * sobe(-.5, 1.2, o.tp - o.tu)
        d = np.maximum(o.dist, 0); return np.where(o.dist > 0, a * (1 - np.exp(-2 * d / lam)) ** p, np.maximum(o.dist, -.3) * .05).astype(np.float32)
    def espuma(o):
        """cobertura de espuma que se quer aqui (0 a 1), o rotulo, e se ela ja esta presa na areia (ai fica onde estava e vai estourando)"""
        ts = o.seca(); preso = (o.tp > ts) & (ts > 0); te = np.where(preso, ts, o.tp); q = o.rotulo(te); l = o.l; k = ONDAS[o.i][2]
        ini = .035 + .045 * np.abs(lad('lobo')(l, 9.1 * k)) + .012 * lad('lobinho')(l, 4.3 * k); larg = np.clip(.85 + .50 * lad('lobo')(l * .6, 3.9 * k), .22, 1.9); idade = np.maximum(te, 0)
        m1 = np.clip(lad('mancha')(q, l + 1.7 * k), -1.6, 1.6); m2 = np.clip(lad('torce')(q * .8, l + 2.9 * k), -1.6, 1.6); corpo = 1 - .68 * sobe(larg, larg + .7, q) - .22 * sobe(1.8, 4.5, q)
        D = sobe(ini, ini + .04, q) * (corpo * (1.10 - .12 * idade) + (.06 + .055 * np.minimum(idade, 4)) * m1 + .035 * np.minimum(idade, 4) * m2 - .045 * np.maximum(idade - 2.2, 0))
        D = np.where(preso, D * np.exp(-(o.tp - ts) / 2.4) - .05 * (o.tp - ts), D) * (o.tp > -1.2); return np.clip(D, 0, 1).astype(np.float32), q.astype(np.float32), preso
    def fases(o, q):
        """desenho fino da espuma: duas copias da textura andando com a agua, cada uma recomecando de tempos em tempos quando a outra manda.
        Assim o furo continua redondo, nunca escorrega em relacao a agua, e abre e fecha como bolha estourando. Devolve (sA, sB, peso de B)"""
        ts = o.seca(); te = np.where((o.tp > ts) & (ts > 0), ts, o.tp); f = np.interp(te, RECOMECA, np.arange(len(RECOMECA))); a = 2 * np.round(f / 2); b = 2 * np.floor(f / 2) + 1; n = len(RECOMECA) - 1; R = np.asarray(RECOMECA)
        ca = o.onde(q, R[np.clip(a, 0, n).astype(int)]); cb = o.onde(q, R[np.clip(b, 0, n).astype(int)]); return ca.astype(np.float32), cb.astype(np.float32), np.clip(1 - np.abs(f - b), 0, 1).astype(np.float32)


RECOMECA = [.10, .25, .5, .95, 1.7, 2.7, 3.5, 4.2, 4.9, 5.6, 6.3, 7.2, 8.5]
def limiar(D, w):
    """valor da mistura (1-w) P0 + w P1 acima do qual sobra exatamente a cobertura D (P0 e P1 sao posicoes de 0 a 1)"""
    a = np.minimum(w, 1 - w); b = 1 - a; c = 1 - np.clip(D, 0, 1); a = np.maximum(a, 1e-4); ab = 2 * a * b
    return np.where(c < a / (2 * b), np.sqrt(ab * c), np.where(c <= 1 - a / (2 * b), c * b + a / 2, 1 - np.sqrt(np.maximum(ab * (1 - c), 0)))).astype(np.float32)


def onda_nova(t, folga=.0):
    """indice da onda mais nova que ja chegou (ou chega em `folga` s)"""
    return max(i for i, (T, R, k) in enumerate(ONDAS) if T <= t + folga)


def mar_perto(s, l, t, detalhe=True):
    """superficie do mar perto da praia: altura sobre a agua parada, espuma (0 a 1), coordenada da espuma, quanto a crista esta quebrando.
    A agua quase nao anda com a onda: so e empurrada um pouco e volta; por isso a espuma de tras fica no lugar e estica."""
    s = np.asarray(s, np.float32); l = np.asarray(l, np.float32); eta = np.full(s.shape, -.012, np.float32); D = np.zeros_like(eta); emp = np.zeros_like(eta); Q = np.zeros_like(eta); d = np.maximum(-s, 0); de = demora(s); prof = -fundo(np.minimum(s, 0)) + .05
    for i, (T, R, k) in enumerate(ONDAS):
        if T - 42 > t or T + 9 < t: continue
        # a crista ondula com a distancia: longe da praia ela e mais irregular
        th = t - (chega(i, l) - de) + .22 * lad('largo')(l + 2.3 * d, 5.1 * k) * sobe(1., 14., d)
        H0 = .30 * (R / 4) ** 1.3 * (1 + .30 * lad('largo')(l * 2.2, 8.3 * k + d * .12)); rasa = H0 * np.clip((1.4 / prof) ** .25, 1, 1.55); Hb = .62 * prof + .035; quebra = sobe(.78, 1.12, rasa / Hb); H = np.minimum(rasa, Hb) * (1 - sobe(25., 70., d) * .35)
        H = np.where(s > -.3, np.minimum(H, .13 * (R / 4)), H); wf = .42 - .33 * quebra; wb = 1.15 + .035 * d
        perfil = np.where(th < 0, np.exp(-np.minimum((-th / wf).clip(0, 9), 9) ** 2), .62 / np.cosh(np.minimum(th / (.55 * wb), 20)) ** 2 + .38 * np.exp(-np.maximum(th, 0) / wb)); eta += (H * perfil).astype(np.float32)
        Q = np.maximum(Q, quebra * np.exp(-((th - .05) / .22) ** 2)); rolo = sobe(-1.35 * wf, -.35 * wf, th); forca = quebra * rolo
        passou = np.maximum(th - .22, 0); D = np.maximum(D, forca * (.30 * np.exp(-passou / 4.5) + .70 * np.exp(-passou / .55)) * (1 + np.minimum(passou, 2) * .22 * np.clip(lad('mancha')(s * .8, l + 2.9 * k), -1.4, 1.4)))
        emp += np.where(th > 0, .75 * H / .25 * (1 - np.exp(-np.maximum(th, 0) / .35)) * np.exp(-np.maximum(th, 0) / 3.2), 0).astype(np.float32)
    return eta, np.clip(D, 0, 1).astype(np.float32), (s - emp), Q.astype(np.float32)


def molhado(s, l, t):
    """(escuro, espelho): quanto a areia esta escura de molhada e quanto ainda espelha depois que a agua desceu. So onde nao ha lamina."""
    s = np.asarray(s, np.float32); l = np.asarray(l, np.float32); esp = np.zeros_like(s); esc = np.zeros_like(s); borda = .010 * lad('lobinho')(l, s) + .012 * lad('calombo')(l, s)
    for i, (T, R, k) in enumerate(ONDAS):
        if T > t or T + 60 < t: continue
        o = Onda(i, s + borda, l, t); ts = o.seca(); idade = o.tp - ts; foi = (ts > 0) & (idade > 0); dentro = (o.dist > 0) & (o.tp > 0); tau = 2.2 + 7.5 * np.clip(1 - o.s / o.R, 0, 1)
        esp = np.maximum(esp, np.where(dentro, 1, np.where(foi, np.exp(-np.maximum(idade, 0) / tau), 0))); esc = np.maximum(esc, np.where(dentro, 1, np.where(foi, np.exp(-np.maximum(idade, 0) / 75), 0)))
    return esc.astype(np.float32), esp.astype(np.float32)
