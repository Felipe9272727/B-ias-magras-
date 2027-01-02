"""O bicho filmado: esqueleto com medidas próprias, câmera e projeção. Só numpy.
Unidade = largura do casco (L), medida entre os dois cantos da frente. Corpo: +X = lado esquerdo do bicho (E), -Y = frente, +Z = costas;
os quatro cantos do casco moram no plano z = 0 do corpo e o meio deles é a origem. Mundo: areia em z = 0.
q = uma linha por quadro (NV números); g = o que não muda no trecho (NG números: câmera, forma do casco, comprimento de cada osso)."""
import numpy as np

PATAS = ('E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4')
JUNTAS = ('anca', 'joelho', 'tornozelo', 'garra', 'ponta')
JPIN = ('cotovelo', 'punho', 'base_dedo', 'ponta_fixa', 'ponta_movel')
NOMES = ['casco_fe', 'casco_fd', 'casco_te', 'casco_td', 'casco_meio_frente', 'olho_E_base', 'olho_E_ponta', 'olho_D_base', 'olho_D_ponta']
NOMES += [f'pata_{p}_{j}' for p in PATAS for j in JUNTAS] + [f'pinca_{l}_{j}' for l in 'ED' for j in JPIN]
NP = len(NOMES)                                                # 59
LADO = np.array([1., 1, 1, 1, -1, -1, -1, -1])

# ------------------------------------------------------------ colunas de q
CAM, COR = slice(0, 6), slice(6, 12)                            # câmera: giro (3) e passo (3) em relação ao primeiro quadro | corpo: x, y, z, rola, arfa, gira
ANG = ('gira', 'tomba', 'ergue', 'joelho', 'tornozelo', 'unha', 'lado')   # sete ângulos por pata
PAT = lambda l: 12 + 7 * l
PIN = lambda c: 68 + 8 * c                                      # por pinça: mero (2), carpo (2), palma (3), dedo (1)
OLH = lambda c: 84 + 2 * c                                      # por olho: para a frente, para fora
NV = 88
# ------------------------------------------------------------ colunas de g
# 0 elevação da câmera, 1 rolagem, 2 log foco (pontos), 3 log distância, 4 meio comprimento do casco, 5 meia largura atrás, 6-7 meio da frente (y, z),
# 8-10 base do olho, 11 log haste, 12-23 ancas (4 x 3, iguais nos dois lados), 24-55 log dos ossos (8 x 4), 56-58 ombro da pinça, 59-70 pinças (2 x 6)
NG = 71

r_ = np.radians
# pose de descanso e folga de cada ângulo de pata (graus): gira, tomba, ergue, joelho, tornozelo, unha, lado
NEUTRO = r_(np.array([[38., 0, 42, 62, 12, 8, 0], [12., 0, 45, 62, 12, 8, 0], [-18., 0, 45, 62, 12, 8, 0], [-48., 0, 38, 58, 12, 8, 0]]))
FOLGA = r_(np.array([32., 16, 28, 34, 15, 18, 6]))
LIM = r_(np.array([[-65., 65], [-50, 50], [-35, 100], [0, 130], [-28, 55], [-32, 65], [-22, 22]]))      # gira: em volta do descanso
ANCA0 = np.array([[.45, .22, -.28], [.44, .30, -.20], [.39, .37, -.09], [.29, .39, -.02]])     # do caranguejo escaneado: as patas saem da metade de trás, a 1 embaixo e a 4 em cima
OSSO0 = np.log(np.array([[.66, .30, .44, .34], [.76, .32, .50, .38], [.74, .32, .48, .38], [.58, .26, .36, .30]]))
OMBRO0 = np.array([.22, -.24, -.17])
PINCA0 = np.array([np.log(.42), np.log(.26), np.log(.34), .11, np.log(.66), np.log(.34)])


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def base_de(e):
    """direção e duas perpendiculares"""
    e = unit(e)
    a = unit(np.cross([0, 0, 1.], e))
    return e, a, np.cross(e, a)


MERO0, CARPO0 = base_de([.78, -.55, -.28]), base_de([-.18, -.82, -.52])
PALMA0 = unit([-.38, -.30, -.87])
_b = np.array([.55, -.75, 0.])
DEDO0 = unit(_b - (_b @ PALMA0) * PALMA0)


def giro_eixo(w):
    """vetor de rotação (..., 3) -> matriz"""
    a = np.sqrt((w * w).sum(-1) + 1e-24)
    K = np.zeros(w.shape[:-1] + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -w[..., 2], w[..., 1], w[..., 2], -w[..., 0], -w[..., 1], w[..., 0]
    s, c = np.where(a < 1e-6, 1., np.sin(a) / a), np.where(a < 1e-6, .5, (1 - np.cos(a)) / (a * a))
    return np.eye(3) + s[..., None, None] * K + c[..., None, None] * (K @ K)


def corpo_R(rola, arfa, gira):
    """Rz(gira) . Ry(-rola) . Rx(-arfa), radianos; arfa > 0 = frente erguida, rola > 0 = lado esquerdo erguido"""
    cz, sz, cy, sy, cx, sx = np.cos(gira), np.sin(gira), np.cos(-rola), np.sin(-rola), np.cos(-arfa), np.sin(-arfa)
    R = np.empty(np.shape(gira) + (3, 3))
    R[..., 0, 0], R[..., 0, 1], R[..., 0, 2] = cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx
    R[..., 1, 0], R[..., 1, 1], R[..., 1, 2] = sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx
    R[..., 2, 0], R[..., 2, 1], R[..., 2, 2] = -sy, cy * sx, cy * cx
    return R


def pata(A, H, L):
    """A (..., 7) ângulos, H (..., 3) anca, L (..., 4) ossos; lado esquerdo. Devolve (..., 5, 3)"""
    ps, ta, t1 = A[..., 0], A[..., 1], A[..., 2]
    t2 = t1 - A[..., 3]
    t3 = t2 - A[..., 4]
    t4, ep = t3 - A[..., 5], A[..., 6]
    cp, sp, ct, st, z = np.cos(ps), np.sin(ps), np.cos(ta), np.sin(ta), np.zeros(A.shape[:-1])
    r = np.stack([cp, -sp, z], -1)                                # para fora
    u = np.stack([-st * sp, -st * cp, ct], -1)                    # para cima, no plano da pata (tomba > 0: joelho para a frente)
    m = np.stack([-ct * sp, -ct * cp, -st], -1)                   # para a frente, fora do plano
    d = lambda t: np.cos(t)[..., None] * r + np.sin(t)[..., None] * u
    ce, se = np.cos(ep)[..., None], np.sin(ep)[..., None]
    P = [np.broadcast_to(H, A.shape[:-1] + (3,))]
    for k, v in enumerate((d(t1), d(t2), ce * d(t3) + se * m, ce * d(t4) + se * m)):
        P.append(P[-1] + L[..., k, None] * v)
    return np.stack(P, -2)


def vai(b, a):
    """leva a direção de descanso b[0] pelo arco a (..., 2)"""
    f = np.sqrt((a * a).sum(-1) + 1e-24)
    s = np.where(f < 1e-6, 1., np.sin(f) / f)[..., None]
    return np.cos(f)[..., None] * b[0] + s * (a[..., :1] * b[1] + a[..., 1:] * b[2])


def pinca(A, O, G):
    """A (..., 8), O ombro (3), G (6). Lado esquerdo. Devolve (..., 5, 3)"""
    L = np.exp(G[[0, 1, 2, 4, 5]])
    E = O + L[0] * vai(MERO0, A[..., 0:2])
    W = E + L[1] * vai(CARPO0, A[..., 2:4])
    R = giro_eixo(A[..., 4:7])
    a, b = R @ PALMA0, R @ DEDO0
    B = W + L[2] * a + G[3] * b
    w = A[..., 7:8]
    return np.stack([E, W, B, W + L[3] * a, B + L[4] * (np.cos(w) * a + np.sin(w) * b)], -2)


def local(q, g):
    """os 59 pontos no referencial do corpo: (..., 59, 3)"""
    S = q.shape[:-1]
    X = np.zeros(S + (NP, 3))
    b, xt = g[4], g[5]
    X[..., 0, :], X[..., 1, :], X[..., 2, :], X[..., 3, :], X[..., 4, :] = (.5, -b, 0), (-.5, -b, 0), (xt, b, 0), (-xt, b, 0), (0, g[6], g[7])
    l = np.exp(g[11])
    for c, s in enumerate((1., -1.)):
        B, a, o = np.array([s * g[8], g[9], g[10]]), q[..., 84 + 2 * c], q[..., 85 + 2 * c]
        X[..., 5 + 2 * c, :] = B
        X[..., 6 + 2 * c, :] = B + l * np.stack([s * np.sin(o), -np.sin(a) * np.cos(o), np.cos(a) * np.cos(o)], -1)
    H = np.tile(g[12:24].reshape(4, 3), (2, 1))
    P = pata(q[..., 12:68].reshape(S + (8, 7)), H, np.exp(g[24:56]).reshape(8, 4))
    P[..., 0] *= LADO[:, None]
    X[..., 9:49, :] = P.reshape(S + (40, 3))
    for c, s in enumerate((1., -1.)):
        C = pinca(q[..., 68 + 8 * c:76 + 8 * c], g[56:59], g[59 + 6 * c:65 + 6 * c])
        C[..., 0] *= s
        X[..., 49 + 5 * c:54 + 5 * c, :] = C
    return X


def mundo(q, g, X=None):
    X = local(q, g) if X is None else X
    return np.einsum('...ij,...pj->...pi', corpo_R(q[..., 9], q[..., 10], q[..., 11]), X) + q[..., None, 6:9]


def camera(c, g):
    """c (..., 6) -> matriz mundo-câmera (x direita, y baixo, z para dentro) e centro"""
    e, ro, d = g[0], g[1], np.exp(g[3])
    R0 = np.array([[1, 0, 0], [0, -np.sin(e), -np.cos(e)], [0, np.cos(e), -np.sin(e)]])
    Rr = np.array([[np.cos(ro), -np.sin(ro), 0], [np.sin(ro), np.cos(ro), 0], [0, 0, 1]])
    return giro_eixo(c[..., :3]) @ (Rr @ R0), np.array([0, -d * np.cos(e), d * np.sin(e)]) + c[..., 3:6]


def projeta(X, c, g, tela):
    """X (..., P, 3) no mundo, c (..., 6): pontos na imagem (..., P, 2)"""
    R, C = camera(c, g)
    Y = np.einsum('...ij,...pj->...pi', R, X - C[..., None, :])
    z = np.maximum(Y[..., 2:], .05)
    return np.array([tela[0] / 2, tela[1] / 2]) + np.exp(g[2]) * Y[..., :2] / z


def no_chao(uv, c, g, tela, z=0.):
    """onde o raio do ponto (..., P, 2) fura o plano z: (..., P, 2)"""
    R, C = camera(c, g)
    d = np.concatenate([(uv - np.array([tela[0] / 2, tela[1] / 2])) / np.exp(g[2]), np.ones(uv.shape[:-1] + (1,))], -1)
    D = np.einsum('...ji,...pj->...pi', R, d)
    t = (z - C[..., None, 2]) / np.minimum(D[..., 2], -1e-3)
    return C[..., None, :2] + t[..., None] * D[..., :2]


def g_inicial(elev=40., foco=2600., L_px=420.):
    g = np.zeros(NG)
    g[0], g[2], g[3] = np.radians(elev), np.log(foco), np.log(foco / L_px)
    g[4:12] = .36, .34, -.44, -.03, .22, -.38, .03, np.log(.28)
    g[12:24], g[24:56], g[56:59], g[59:71] = ANCA0.ravel(), np.tile(OSSO0, (2, 1)).ravel(), OMBRO0, np.tile(PINCA0, 2)
    return g


def q_neutro(n):
    q = np.zeros((n, NV))
    q[:, 8], q[:, 10] = .52, np.radians(14)
    q[:, 12:68] = np.tile(NEUTRO, (2, 1)).ravel()
    q[:, [75, 83]] = -.2
    q[:, [85, 87]] = .15
    return q


def le(arq):
    """o json do 2D: uv (N, 59, 2), peso 0 a 1 (N, 59), chão (G, N, 2) com nan onde falta, apoio (N, 8): 1 chão, 0 ar, -1 não sei"""
    import json
    d = json.load(open(arq)) if isinstance(arq, str) else arq
    n = max(len(v) for v in d['pontos'].values())
    uv, w = np.zeros((n, NP, 2)), np.zeros((n, NP))
    for j, nome in enumerate(NOMES):
        for k, p in enumerate(d['pontos'].get(nome, [])):
            if p is None or p[0] is None or not np.isfinite(p[0] + p[1]):
                continue
            uv[k, j] = p[:2]
            w[k, j] = (1. if len(p) < 3 or p[2] else 0.) * (float(p[3]) if len(p) > 3 and p[3] is not None else 1.)
    F = [[(np.nan, np.nan) if x is None or x[0] is None or (len(x) > 2 and not x[2]) else x[:2] for x in p] for p in d.get('fundo', [])]
    if F and len(F) == n and any(len(p) != n for p in F):                 # veio por quadro, não por ponto: completa e vira
        m = max(len(p) for p in F)
        F = np.array([list(p) + [(np.nan, np.nan)] * (m - len(p)) for p in F], float).transpose(1, 0, 2)
    F = np.array(F, float).reshape(-1, n, 2) if len(F) else np.zeros((0, n, 2))
    ap = np.full((n, 8), -1)
    for l, p in enumerate(PATAS):
        s = d.get('apoio', {}).get(f'pata_{p}') or ''
        for k, c in enumerate(s[:n]):
            ap[k, l] = {'#': 1, '.': 0}.get(c, -1)
    sg = np.array([next((v for k, v in (d.get('erro_px') or {}).items() if nome.endswith(k)), 3.) for nome in NOMES])     # erro da marcação de cada tipo de ponto
    w = np.clip(w, 0, 1)
    return dict(n=n, uv=uv, w=w, p=w * 3. / np.maximum(sg, 2.), chao=F, apoio=ap, fps=float(d['fps']), tela=(float(d['largura']), float(d['altura'])), cru=d)
