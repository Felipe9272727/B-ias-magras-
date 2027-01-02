"""A provisão: alga seca enrolada e torcida num rolo de 3 cm, com fiapos. Metros.

Referencial da trouxa: a origem é o ponto de pega, no meio da grossura do rolo, onde a pinça aperta; X = ao longo do rolo; Y = para o
meio da volta; Z = para cima quando ela está deitada. Ali o rolo afina para `APERTO` em qualquer direção de dedo.
Duas poses prontas (matriz 4x4, a origem é sempre a pega): `pendurada(ponto, gira)` na pinça, `deitada()` no fundo do buraco;
`solta(de, u)` leva de uma à outra (u de 0 a 1) quando os dedos abrem.
"""
import numpy as np
from fios import fios, junta_malhas, treme

RAIO = .0098                    # da volta do rolo
GROSSO = .0042                  # meia grossura do rolo
APERTO = .0062                  # grossura onde a pinça segura
DIAMETRO = .030


def _alma(u):
    """curva do meio do rolo: uma volta e um terço, a ponta de dentro some por baixo"""
    a = -.5 * np.pi + 2 * np.pi * 1.32 * (u - .36)
    r = RAIO * (1.08 - .30 * u + .05 * np.sin(5 * a)); z = .0016 * np.sin(a + .6) + .0052 * (u - .5) + .0006 * np.sin(3 * a + 1)
    return np.stack([r * np.cos(a), r * np.sin(a), z], -1)


def _rolo(u, rho, phi, voltas, aperta=True):
    """ponto a `rho` da alma e ângulo `phi`, torcendo junto com o rolo"""
    e = 1e-4; C = _alma(u); T = _alma(u + e) - _alma(u - e); T /= np.linalg.norm(T, axis=-1, keepdims=True)
    fora = np.stack([C[..., 0], C[..., 1], 0 * C[..., 0]], -1); fora /= np.linalg.norm(fora, axis=-1, keepdims=True)
    fora = fora - (fora * T).sum(-1, keepdims=True) * T; fora /= np.linalg.norm(fora, axis=-1, keepdims=True); lado = np.cross(T, fora)
    f = phi + 2 * np.pi * voltas * u
    cint = 1 - aperta * (1 - APERTO / (2 * GROSSO)) * np.exp(-((u - .36) / .045) ** 2)
    return C + (fora * np.cos(f)[..., None] + lado * np.sin(f)[..., None]) * (rho * cint)[..., None]


def monta(semente=7, grossos=34, finos=30, laminas=4, fiapos=64, n=90):
    """devolve V, F, fio (número do fio), ao (0 a 1 ao longo) e tipo (0 fita, 1 lâmina, 2 fiapo, 3 amarra)"""
    g = np.random.default_rng(semente); P = []
    u = np.linspace(0, 1, n)[None]

    def solta_ponta(C, S, quanto, sai):
        """as pontas escapam do rolo: seguem a tangente, abrem em leque e caem um pouco"""
        for lado in (0, 1):
            t = np.clip((u - (1 - sai)) / sai, 0, 1) if lado else np.clip((sai - u) / sai, 0, 1)
            d = g.normal(size=(S, 1, 3)) * [1, 1, .6]; d /= np.linalg.norm(d, axis=2, keepdims=True)
            C = C + d * (quanto * g.uniform(.25, 1.1, (S, 1)) * t ** 1.8)[..., None]
        return C
    # cordões: o corpo do rolo, cada um ocupando um lugar na grossura dele
    S = grossos + finos; gordo = (np.arange(S) < grossos)[:, None]; k = np.arange(S)[:, None]
    rho = GROSSO * np.sqrt(np.where(gordo, (k + .5) / grossos, (k - grossos + .5) / finos) * .90 + .06) * (1 + .09 * np.sin(u * 23 + g.uniform(0, 6.28, (S, 1)))); fi = k * 2.399963 + g.normal(0, .25, (S, 1))
    a0, a1 = g.uniform(-.02, .10, (S, 1)), g.uniform(.90, 1.02, (S, 1)); U = a0 + (a1 - a0) * u
    C = solta_ponta(_rolo(U, rho, fi + 0 * U, 2.1 + g.normal(0, .07, (S, 1))), S, .0056, .13) + treme(U, semente + 1, S, 2.6, .00026)
    larg = np.where(gordo, g.uniform(.00050, .00082, (S, 1)), g.uniform(.00022, .00036, (S, 1))) * (.12 + .88 * np.sin(np.pi * np.clip(u * .97 + .015, 0, 1)) ** .40) * (1 + .13 * np.sin(u * 41 + g.uniform(0, 6.28, (S, 1))) + .09 * np.sin(u * 97 + g.uniform(0, 6.28, (S, 1))))
    V, F, fio, ao = fios(C, larg, larg * g.uniform(.55, .85, (S, 1)), 8, g.uniform(0, 6.28, S), g.uniform(1, 4, S), .10); P.append((V, F, fio, ao, np.zeros(len(V))))
    # lâminas: poucas folhas enrugadas que abraçam o rolo por fora
    S = laminas; a0 = g.uniform(.0, .55, (S, 1)); U = a0 + g.uniform(.20, .36, (S, 1)) * u
    C = _rolo(U, GROSSO * g.uniform(.98, 1.10, (S, 1)) + 0 * U, g.uniform(0, 6.28, (S, 1)) + 0 * U, 2.1) + treme(U, semente + 2, S, 7, .00035)
    larg = g.uniform(.0009, .0015, (S, 1)) * np.sin(np.pi * np.clip(u * .96 + .02, 0, 1)) ** .6 * (1 + .26 * np.sin(u * 47 + g.uniform(0, 6.28, (S, 1))))
    V, F, fio, ao = fios(C, larg, .00016, 8, g.uniform(-.5, .5, S), g.uniform(-.3, .3, S), 1.0); P.append((V, F, fio + 100, ao, np.ones(len(V))))
    # fiapos: finos, curvos, para todo lado
    S = fiapos; U0 = g.uniform(.02, .98, (S, 1)); pe = _rolo(U0, GROSSO * g.uniform(.7, 1.05, (S, 1)), g.uniform(0, 6.28, (S, 1)), 2.1)
    d = pe - _alma(U0); d = d / (np.linalg.norm(d, axis=2, keepdims=True) + 1e-9) + g.normal(0, .8, (S, 1, 3)); d /= np.linalg.norm(d, axis=2, keepdims=True)
    k = g.normal(size=(S, 1, 3)).clip(-1.2, 1.2); comp = g.uniform(.0025, .0080, (S, 1)); C = pe + d * (comp * u)[..., None] + k * (comp * .38 * u ** 2)[..., None] + treme(u + 0 * comp, semente + 3, S, 1.4, .00018) * (u ** .5)[..., None]
    V, F, fio, ao = fios(C, g.uniform(.00007, .00017, (S, 1)) * (1 - .6 * u), None, 5); P.append((V, F, fio + 200, ao, 2 * np.ones(len(V))))
    # amarra: duas voltas de fita apertando o rolo ao lado da pega
    volta = 2 * np.pi * 2.3 * u; U = .475 + .016 * u + .004 * np.sin(volta * .5); C = _rolo(U, GROSSO * 1.09 + .0002 * np.sin(volta * 2.), volta, 0., False)
    V, F, fio, ao = fios(C, .00075 * (1 + .12 * np.sin(u * 37)), .00018, 8, 1.57, 0., .1); P.append((V, F, fio + 300, ao, 3 * np.ones(len(V))))
    V, F, fio, ao, tipo = junta_malhas(P)
    return V - _alma(np.array([.36]))[0], F, fio, ao, tipo


def deitada(x=0., y=0., z=-.0104, gira=2.3, tomba=-.13):
    """matriz 4x4 da trouxa pousada no buraco da cena A: o meio do rolo fica em (x, y, z), um pouco tombado"""
    c, s, a, b = np.cos(gira), np.sin(gira), np.cos(tomba), np.sin(tomba); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, a, -b], [0, b, a]]); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.array([x, y, z]) - R @ bolas()[0].mean(0); return M


def pendurada(ponto=(0., 0., 0.), gira=0.):
    """matriz 4x4 da trouxa pendurada pela pega: a volta do rolo fica em pé, embaixo da pinça; `gira` em volta da vertical"""
    c, s = np.cos(gira), np.sin(gira); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]]); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = ponto; return M


def solta(de, u, ate=None):
    """entre a pose `de` (4x4) e a pose `ate` (padrão: deitada), girando pelo caminho mais curto; u de 0 a 1"""
    ate = deitada() if ate is None else ate; R = ate[:3, :3] @ de[:3, :3].T; ang = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)); M = np.eye(4); M[:3, 3] = de[:3, 3] + (ate[:3, 3] - de[:3, 3]) * u
    if ang < 1e-6: M[:3, :3] = ate[:3, :3]; return M
    w = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(ang)); K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); a = ang * u
    M[:3, :3] = (np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K) @ de[:3, :3]; return M


def bolas(n=15):
    """forma simples para a areia bater: (centro, raio) ao longo do rolo"""
    u = np.linspace(.03, .97, n); return _alma(u) - _alma(np.array([.36]))[0], np.full(n, GROSSO * .96)
