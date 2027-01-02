"""O lugar dos claros (K3) na abertura: pedra chata, concha e toca, sempre no mesmo canto da praia seca do bloco PRAIA. Só numpy: serve para a pata, para a malha e para a câmera.
Medidas em metros, no eixo do lugar: a = para a direita de quem olha da pedra para a toca; b = para a frente (azimute 135, mar ao fundo à esquerda). O sol vem de a negativo, a 29 graus de altura."""
import math
import numpy as np
import costa as C, onda as O
U, F = np.array((math.sqrt(.5), math.sqrt(.5))), np.array((-math.sqrt(.5), math.sqrt(.5)))          # eixos a e b no mundo
K3, K0 = (9.6, 3.0), (4.66, -9.3)                                                                     # (s, l) dos dois lugares: areia seca e alta; areia úmida perto d'água
PEDRA = dict(em=(-.20, 0.), tam=.100, gira=100., topo=.045, raio=(.092, .072))                        # laje de uns 18 x 14 cm, topo 4,5 cm acima da areia
CONCHA = (-.205, .034)                                                                                # onde ela fica, em cima da pedra (perto da beira de trás, por onde a pinça chega)
TOCA = np.array((.62, 1.05)); M = np.array((-.5, -math.sqrt(.75))); W = np.array((-M[1], M[0]))      # meio da boca, para onde ela olha e o lado
BOCA, FUNDO = .094, .50                                                                               # meia largura da boca; até onde o túnel vai
ORIG = dict(k3=None, k0=None); sobe = O.sobe; _liso = C.altura_sl


def mundo(a, b, qual='k3'): o = ORIG[qual]; return o[0] + a * U[0] + b * F[0], o[1] + a * U[1] + b * F[1]
def local(x, y, qual='k3'): o = ORIG[qual]; x, y = np.asarray(x, float) - o[0], np.asarray(y, float) - o[1]; return x * U[0] + y * U[1], x * F[0] + y * F[1]
def giro(a, b): """graus que viram o bicho (de cara para -Y) para olhar para (a, b)"""; v = a * U + b * F; return math.degrees(math.atan2(v[0], -v[1]))


CIMA = (-1.50, -.25)                                                                                  # meio da comunidade dos claros, vista de cima


def boca(x, y):
    """d = metros toca adentro; w = para o lado"""
    a, b = local(x, y); a, b = a - TOCA[0], b - TOCA[1]; return -(a * M[0] + b * M[1]), a * W[0] + b * W[1]
def monte(x, y):
    """a areia que o dono da toca jogou para cima e que virou teto: sobe na frente, morre atrás, torta"""
    d, w = boca(x, y); x, y = np.asarray(x, float), np.asarray(y, float); n = O.lad('calombo')(x * .55, y * .55); m = O.lad('mancha')(x * 1.1, y * 1.1); g = O.lad('calombo')(x * 1.7, y * 1.7); w = w + .016 * m; d = d + .010 * n
    return .122 * sobe(-.115, .065, d) * (1 - sobe(.20, .62, d)) * (1 - sobe(.10, .40, np.abs(w))) * (1 + .09 * n + .05 * m + .022 * g) + .010 * np.exp(-np.square((d + .26) / .10) - np.square(w / .17))      # e um lençol baixo de areia espalhada na frente
def tunel(d): """meio, meia altura, meia largura do túnel a d metros da boca"""; return .029 - .075 * np.clip(d, -.2, 1) * (d > 0) + .17 * np.clip(-d - .05, 0, 1), .047 + .012 * sobe(.05, .18, d), BOCA + .045 * sobe(.03, .17, d)
def base(x, y): s, l = C.COSTA.beira(x, y); return _liso(s, l)
def chao_liso(x, y): """o nível da areia em volta da boca, sem onda do vento: o túnel é cavado a partir dele"""; return ORIG['z']
def vazio(x, y, z):
    """maior que zero dentro do túnel (metros, mais ou menos)"""
    d, w = boca(x, y); n = O.lad('calombo'); k = .0030 * n(d * 1.6 + z * 1.9, w * 1.6 - z * 1.3) + .0011 * n(d * 5. + z * 4., w * 5. + z * 3.); zc, h, a = tunel(d); fim = np.sqrt(np.clip(1 - sobe(FUNDO - .16, FUNDO, d), 1e-4, 1)); q = (np.abs(w) / (a * fim)) ** 2.3 + (np.abs(z - ORIG['z'] - zc) / (h * fim)) ** 2.3
    return (1 - q ** (1 / 2.3)) * h * (d > -.24) + k
def piso(x, y, t=0.):
    """onde a pata do doente pisa: o fundo do túnel"""
    d, w = boca(x, y); zc, h, a = tunel(d); q = np.clip(1 - (np.abs(w) / a) ** 2.3, 0, 1) ** (1 / 2.3); return np.minimum(topo(x, y), ORIG['z'] + zc - h * q)
def topo(x, y): return base(x, y) + monte(x, y)
def altura_sl(s, l):
    """a areia da praia com o monte; na frente da boca, onde o túnel sai a céu aberto, o chão dele"""
    s, l = np.broadcast_arrays(np.asarray(s, float), np.asarray(l, float)); z = np.array(_liso(s, l), float); m = np.hypot(s - ORIG['toca'][0], l - ORIG['toca'][1]) < .9
    if m.any(): x, y = C.COSTA.lugar(s[m], l[m]); z[m] = np.minimum(z[m] + monte(x, y), aberto(x, y)) 
    return z
def aberto(x, y):
    """altura do chão do túnel onde ele já não tem teto; longe dele, infinito"""
    d, w = boca(x, y); zc, h, a = tunel(d); q = (np.abs(w) / a) ** 2.3; alto = np.clip(1 - q, 0, 1) ** (1 / 2.3) * h; H = topo(x, y); return np.where((q < 1) & (d > -.24) & (d < .2) & (ORIG['z'] + zc + alto > H - .003), ORIG['z'] + zc - alto, 99.)


def usa():
    """liga o lugar na costa: dali em diante costa.altura já tem o monte e a boca"""
    global _liso
    C.usa('agua'); import roteiro; roteiro.ondas()
    for k, (s, l) in dict(k3=K3, k0=K0).items(): ORIG[k] = C.lugar(s, l)
    x, y = mundo(*TOCA); ORIG['toca'] = [float(v) for v in C.COSTA.beira(x, y)]; C.altura_sl = altura_sl; g = np.linspace(-.3, .3, 31); X, Y = np.meshgrid(g, g); ORIG['z'] = float(np.mean(base(x + X, y + Y)))
def com_pedra(x, y, t=0.):
    """o chão para a mão e a pata: a areia mais a pedra chata"""
    a, b = local(x, y); a, b = (a - PEDRA['em'][0]) / PEDRA['raio'][0], (b - PEDRA['em'][1]) / PEDRA['raio'][1]; z = C.altura(x, y); k = 1 - sobe(.86, 1.04, (np.abs(a) ** 3 + np.abs(b) ** 3) ** (1 / 3)); return z + k * np.maximum(nivel_pedra() - z, 0)
def nivel_pedra(): x, y = mundo(*PEDRA['em']); return float(C.altura(np.array(x), np.array(y))) + PEDRA['topo']


def casca(passo=.004, meio=.46):
    """a toca como superfície fechada: o que é areia menos o túnel. Devolve pontos e quatro-lados. A borda cai exatamente na altura da praia"""
    x0, y0 = mundo(*(TOCA - M * .12)); n = int(2 * meio / passo) + 1; gx, gy = x0 - meio + passo * np.arange(n), y0 - meio + passo * np.arange(n); z0, z1 = ORIG['z'] - .135, ORIG['z'] + .165; gz = np.arange(z0, z1, passo); X, Y = np.meshgrid(gx, gy, indexing='ij'); H = topo(X, Y); R = np.empty((n, n, len(gz)), np.float32)
    d, w = boca(X, Y); perto = (d > -.30) & (d < FUNDO + .04) & (np.abs(w) < .2)
    for k, z in enumerate(gz):
        f = H - z; v = np.full(X.shape, -1.); v[perto] = vazio(X[perto], Y[perto], z); v[~perto] = -.05; h = .010; u = np.clip(.5 + .5 * (f + v) / h, 0, 1); R[:, :, k] = -v * u + f * (1 - u) - h * u * (1 - u)          # mínimo macio: a beira da boca sai arredondada, como areia firme
    return rede(R, np.array((gx[0], gy[0], gz[0])), passo)
def rede(R, o, p):
    """redes de superfície: um ponto por casa atravessada, no meio dos cruzamentos; um quatro-lados por aresta atravessada"""
    D = R > 0; n = np.array(R.shape); S = np.zeros(tuple(n - 1) + (3,), np.float32); N = np.zeros(tuple(n - 1), np.float32); c = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; cubo = lambda A, q: A[q[0]:n[0] - 1 + q[0], q[1]:n[1] - 1 + q[1], q[2]:n[2] - 1 + q[2]]
    for a in c:
        for e in range(3):
            if a[e]: continue
            b = list(a); b[e] = 1; m = cubo(D, a) != cubo(D, b); ra, rb = cubo(R, a)[m], cubo(R, b)[m]; u = ra / (ra - rb); q = np.tile(np.array(a, np.float32), (len(u), 1)); q[:, e] = u; S[m] += q; N[m] += 1
    m = N > 0; ix = np.full(tuple(n - 1), -1, np.int64); ix[m] = np.arange(int(m.sum())); P = (np.argwhere(m) + S[m] / N[m][:, None]) * p + o; Q = []
    for e in range(3):
        f, g = (e + 1) % 3, (e + 2) % 3; A, B = np.take(D, range(0, n[e] - 1), e), np.take(D, range(1, n[e]), e); I = np.argwhere(A != B); I = I[(I[:, f] > 0) & (I[:, g] > 0) & (I[:, f] < n[f] - 1) & (I[:, g] < n[g] - 1)]; V = []
        for df, dg in ((1, 1), (0, 1), (0, 0), (1, 0)): J = I.copy(); J[:, f] -= df; J[:, g] -= dg; V.append(ix[tuple(J.T)])
        V = np.stack(V, 1); fora = A[tuple(I.T)]; V[~fora] = V[~fora][:, ::-1]; Q.append(V)
    return P, np.concatenate(Q)
