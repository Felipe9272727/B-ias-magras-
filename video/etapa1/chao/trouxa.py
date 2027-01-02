"""A provisão: um maço torto de alga seca, dobrado três vezes sobre si e amarrado por tiras que se cruzam. 3 cm, sem furo no meio; as
pontas soltas saem todas do mesmo lado. Metros.

Referencial da trouxa: a origem é o ponto de pega, na dobra mais fina do maço, onde a pinça aperta; X = ao longo da corda nessa dobra;
Y = para o meio do maço; Z = para cima quando ela está deitada. Na pega a corda afina para `APERTO` em qualquer direção de dedo.
Duas poses prontas (matriz 4x4, a origem é sempre a pega): `pendurada(ponto, gira)` na pinça, com o maço para baixo; `deitada()` no fundo do
buraco; `solta(de, u)` leva de uma à outra (u de 0 a 1) quando os dedos abrem.
"""
import numpy as np
from fios import fios, junta_malhas, treme

GROSSO = .0033                  # meia grossura da corda de alga que se dobra
APERTO = .0062                  # grossura onde a pinça segura
DIAMETRO = .026                 # comprimento do maço, sem as pontas soltas

# a corda do maço: vai, dobra na pega, volta por cima cruzando, dobra na outra ponta e morre no miolo (milímetros)
_PONTOS = np.array([(6.2, 27.5, -2.6), (5.2, 21., -3.1), (1.6, 14., -3.3), (-2.6, 7.6, -2.6), (-3.6, 2.6, -1.1), (0., 0., 0.), (3.9, 2.9, 1.2), (3.7, 8.2, 2.7), (.3, 14.2, 3.5), (-3.9, 20.2, 3.0), (-4.9, 25.2, 1.5),
                    (-1.6, 28.4, .2), (2.5, 25.4, .6), (2.9, 20., 1.0), (-.2, 15.2, .3), (-3.2, 11.2, .1), (-2.2, 7.4, .6)]) * [.90, .88, .70] / 1000


def _curva(P, n=1600):
    """curva lisa que passa pelos pontos, com passo igual, e um referencial que não torce de graça"""
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); s = np.linspace(0, len(P) - 1 - 1e-9, 6 * n); k = s.astype(int); f = (s - k)[:, None]; a, b, c, d = (Q[k + j] for j in range(4))
    C = .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); u = np.linspace(0, 1, n)
    C = np.stack([np.interp(u, L / L[-1], C[:, j]) for j in range(3)], 1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.empty_like(C); v = np.cross(T[0], [0, 0, 1.]); v /= np.linalg.norm(v)
    for j in range(n): v = v - v @ T[j] * T[j]; v = v / np.linalg.norm(v); N[j] = v
    return u, C, N, np.cross(T, N), L[-1], s


_U, _C, _N, _B, COMPRIDO, _ = _curva(_PONTOS)
PEGA = float(_U[np.argmin(np.linalg.norm(_C, axis=1))])


def _em(M, u): u = np.asarray(u, float); return np.stack([np.interp(u, _U, M[:, j]) for j in range(3)], -1)


def _alma(u): return _em(_C, u)


def _rolo(u, rho, phi, voltas, aperta=True):
    """ponto a `rho` da alma e ângulo `phi`, torcendo junto com a corda"""
    f = phi + 2 * np.pi * voltas * u; cint = 1 - aperta * (1 - APERTO / (2 * GROSSO)) * np.exp(-((u - PEGA) / .035) ** 2); return _alma(u) + (_em(_N, u) * np.cos(f)[..., None] + _em(_B, u) * np.sin(f)[..., None]) * (rho * cint)[..., None]


def _casca(y, ang, folga=1.):
    """ponto por fora do maço inteiro: y = altura ao longo dele (0 na pega, 1 no fim), ang = volta em torno"""
    meio = np.stack([.0004 * np.sin(5 * y), .0255 * y, .0003 * np.cos(4 * y)], -1); cheio = np.clip(np.sin(np.pi * np.clip(.13 + .80 * y, 0, 1)), 0, 1) ** .55
    return meio + np.stack([.0078 * cheio * folga * np.cos(ang), 0 * y, .0059 * cheio * folga * np.sin(ang)], -1)


def monta(semente=7, grossos=30, finos=26, tiras=7, fiapos=58, n=110):
    """devolve V, F, fio (número do fio), ao (0 a 1 ao longo) e tipo (0 corda, 1 tira, 2 fiapo, 3 amarra)"""
    g = np.random.default_rng(semente); P = []; u = np.linspace(0, 1, n)[None]
    # cordões: o corpo da corda. Três feixes não morrem no miolo: saem do maço pelo mesmo lado, como pontas soltas
    S = grossos + finos; gordo = (np.arange(S) < grossos)[:, None]; k = np.arange(S)[:, None]
    rho = GROSSO * np.sqrt(np.where(gordo, (k + .5) / grossos, (k - grossos + .5) / finos) * .92 + .05) * (1 + .12 * np.sin(u * 27 + g.uniform(0, 6.28, (S, 1)))); fi = k * 2.399963 + g.normal(0, .30, (S, 1))
    a0, a1 = g.uniform(.02, .10, (S, 1)), g.uniform(.90, 1.0, (S, 1)); U = a0 + (a1 - a0) * u; C = _rolo(U, rho, fi + 0 * U, 2.6 + g.normal(0, .10, (S, 1))) + treme(U, semente + 1, S, 3.4, .00034)
    feixe = np.full(S, -1); feixe[g.permutation(S)[:12]] = np.repeat([0, 1, 2], 4); rumo = np.array([(.50, .74, .42), (.92, .30, .48), (-.25, .90, .50)]); rumo /= np.linalg.norm(rumo, axis=1, keepdims=True); curva = np.array([(-.5, .6, -.35), (.2, 1.0, -.25), (-.9, -.2, -.30)]); longe = np.array([.0120, .0088, .0066]); base = np.array([.0040, .0228, -.0012])
    ponta = lambda b, v, q, D, L: q + D * (L * v)[:, None] + curva[b] * (L * .62 * v ** 2)[:, None] + treme(v[None], semente + 40 + b, 1, 1.1, .0011)[0] * (v * v)[:, None]
    for s in np.flatnonzero(feixe >= 0):
        b = feixe[s]; v = np.clip((.16 - u[0]) / .16, 0, 1); fora = ponta(b, v, base + g.normal(0, .0008, 3), rumo[b] + g.normal(0, .09, 3), longe[b] * g.uniform(.45, 1.0)); w = np.clip(v / .35, 0, 1)[:, None]; w = w * w * (3 - 2 * w); C[s] = C[s] * (1 - w) + fora * w
    larg = np.where(gordo, g.uniform(.00050, .00088, (S, 1)), g.uniform(.00022, .00038, (S, 1))) * (.10 + .90 * np.sin(np.pi * np.clip(u * .97 + .015, 0, 1)) ** .40) * (1 + .15 * np.sin(u * 53 + g.uniform(0, 6.28, (S, 1))) + .10 * np.sin(u * 121 + g.uniform(0, 6.28, (S, 1))))
    V, F, fio, ao = fios(C, larg, larg * g.uniform(.38, .80, (S, 1)), 8, g.uniform(0, 6.28, S), g.uniform(1, 5, S), .16); P.append((V, F, fio, ao, np.zeros(len(V))))
    # tiras: fitas chatas e enrugadas que dão a volta no maço em diagonal, metade para cada lado, e por isso se cruzam
    S = tiras; lado = np.where(np.arange(S) % 2, -1., 1.)[:, None]; y0 = np.linspace(.10, .62, S)[:, None] + g.normal(0, .03, (S, 1)); y = y0 + g.uniform(.24, .44, (S, 1)) * u; ang = g.uniform(0, 6.28, (S, 1)) + lado * 2 * np.pi * g.uniform(.75, 1.25, (S, 1)) * u
    C = _casca(y, ang, .93 + .05 * np.sin(u * 19 + g.uniform(0, 6.28, (S, 1)))) + treme(y, semente + 2, S, 5, .00040); larg = g.uniform(.0010, .0019, (S, 1)) * (.15 + .85 * np.sin(np.pi * np.clip(u * .97 + .015, 0, 1)) ** .5) * (1 + .22 * np.sin(u * 61 + g.uniform(0, 6.28, (S, 1))))
    V, F, fio, ao = fios(C, larg, .00017, 8, g.uniform(-.25, .25, S) + np.pi / 2, g.uniform(-.25, .25, S), .55); P.append((V, F, fio + 100, ao, np.ones(len(V))))
    # em cada ponta solta vai também uma tira larga e mole
    v = np.linspace(-.25, 1, n); C = np.stack([ponta(b, v, base, rumo[b], longe[b] * 1.05) for b in range(3)]); larg = np.array([.0013, .0010, .0011])[:, None] * (.35 + .65 * np.sin(np.pi * np.clip(u * .90 + .06, 0, 1)) ** .6) * (1 + .20 * np.sin(u * 23 + np.arange(3)[:, None] * 2)); V, F, fio, ao = fios(C, larg, .00017, 8, [.3, 1.2, 2.2], [.35, -.45, .30], .6); P.append((V, F, fio + 150, ao, np.ones(len(V))))
    # fiapos: finos, curvos, para todo lado
    S = fiapos; U0 = g.uniform(.04, .96, (S, 1)); pe = _rolo(U0, GROSSO * g.uniform(.7, 1.05, (S, 1)), g.uniform(0, 6.28, (S, 1)), 2.6)
    d = pe - np.array([0, .0128, 0]); d = d / (np.linalg.norm(d, axis=2, keepdims=True) + 1e-9) + g.normal(0, .8, (S, 1, 3)); d /= np.linalg.norm(d, axis=2, keepdims=True)
    k = g.normal(size=(S, 1, 3)).clip(-1.2, 1.2); comp = g.uniform(.0025, .0075, (S, 1)); C = pe + d * (comp * u)[..., None] + k * (comp * .38 * u ** 2)[..., None] + treme(u + 0 * comp, semente + 3, S, 1.4, .00018) * (u ** .5)[..., None]
    V, F, fio, ao = fios(C, g.uniform(.00007, .00017, (S, 1)) * (1 - .6 * u), None, 5); P.append((V, F, fio + 200, ao, 2 * np.ones(len(V))))
    # amarra: a mesma fita dá duas voltas apertadas um pouco abaixo da pega
    volta = 2 * np.pi * 2.3 * u + .5; C = _casca(.245 + .030 * u + .012 * np.sin(volta + 1.), volta, .90 + .03 * np.sin(volta * 2)); V, F, fio, ao = fios(C, .00085 * (1 + .14 * np.sin(u * 37)), .00018, 8, np.pi / 2, 0., .3); P.append((V, F, fio + 300, ao, 3 * np.ones(len(V))))
    return junta_malhas(P)


def deitada(x=.002, y=-.001, z=None, gira=-1.95, tomba=.12, afunda=.0022):
    """matriz 4x4 da trouxa pousada no buraco da cena A: o meio do maço fica em (x, y); `z` = altura do meio (padrão: assentada `afunda` metros dentro da areia fofa)"""
    c, s, a, b = np.cos(gira), np.sin(gira), np.cos(tomba), np.sin(tomba); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, a, -b], [0, b, a]]); C, r = bolas(); W = C @ R.T; W = W - W.mean(0) + [x, y, 0]
    if z is None: import chao; z = float(np.max(chao.altura(W[:, 0], W[:, 1], 0., parada=True) - W[:, 2] + r)) - afunda
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.array([x, y, z]) - R @ C.mean(0); return M


def pendurada(ponto=(0., 0., 0.), gira=0.):
    """matriz 4x4 da trouxa pendurada pela pega: o maço desce em pé, embaixo da pinça; `gira` em volta da vertical"""
    c, s = np.cos(gira), np.sin(gira); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]]); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = ponto; return M


def solta(de, u, ate=None):
    """entre a pose `de` (4x4) e a pose `ate` (padrão: deitada), girando pelo caminho mais curto; u de 0 a 1"""
    ate = deitada() if ate is None else ate; R = ate[:3, :3] @ de[:3, :3].T; ang = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)); M = np.eye(4); M[:3, 3] = de[:3, 3] + (ate[:3, 3] - de[:3, 3]) * u
    if ang < 1e-6: M[:3, :3] = ate[:3, :3]; return M
    w = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(ang)); K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); a = ang * u
    M[:3, :3] = (np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K) @ de[:3, :3]; return M


def bolas(n=18):
    """forma simples para a areia bater: (centro, raio) ao longo da corda"""
    return _alma(np.linspace(.05, .97, n)), np.full(n, GROSSO * 1.02)
