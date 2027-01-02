"""Como a areia volta para o buraco: caminho das pontas, no tempo da cena A. Serve à simulação da areia e a quem anima o bicho.

    ponta('pinca_D', 15.4)  -> (x, y, z) da ponta e para onde ela puxa (x, y); None se a ferramenta está livre naquela hora
As pinças vêm desta tabela. As oito patas vêm do arquivo do andar (`pernas`), quando ele existe; sem ele só há a pata do aperto.
"""
import numpy as np
import chao, trouxa

ANTES, DEPOIS = .17, .15            # segundos descendo até a areia e saindo dela
CAI = (11.55, 12.03)                # a trouxa desce da pinça e assenta
PATAS = ('E1', 'E2', 'E3', 'E4', 'D1', 'D2', 'D3', 'D4')


def _mole(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def _nivel(x, y): return float(chao.altura(x, y, 0.))


def _puxada(p):
    """lugar(u), rumo(u) e altura no começo e no fim de uma linha da tabela"""
    a, b = np.array(p[3]), np.array(p[4]); lado = np.array([a[1] - b[1], b[0] - a[0]]) * p[7]; za = p[6] if p[5] is None else _nivel(*a) - p[5]
    return (lambda u: a + (b - a) * u + lado * 4 * u * (1 - u)), (lambda u: (b - a) + lado * 4 * (1 - 2 * u)), za, p[6]


def ponta(quem, t, tudo=False):
    """`tudo`: devolve também se a pinça está deitada (True) ou em pé (False)"""
    L = [p for p in chao.PUXADAS if p[0] == quem]; r = None
    for p, q in zip([None] + L, L + [None]):                # p = puxada que acabou, q = a que vem
        if q and q[1] <= t <= q[2]: lugar, rumo, za, zb = _puxada(q); u = (t - q[1]) / (q[2] - q[1]); u = .35 * u + .65 * _mole(u); r = lugar(u), za + (zb - za) * u, rumo(u), q
        elif p and q and p[2] < t < q[1] and q[1] - p[2] <= ANTES + DEPOIS:        # emenda uma puxada na outra por cima da areia
            u = (t - p[2]) / (q[1] - p[2]); (l0, r0, _, z0), (l1, r1, z1, _) = _puxada(p), _puxada(q); w = _mole(u); r = l0(1.) + (l1(0.) - l0(1.)) * w, z0 + (z1 - z0) * w + .017 * np.sin(np.pi * u) ** .8, r0(1.) * (1 - w) + r1(0.) * w, q if u > .5 else p
        elif q and q[1] - ANTES <= t < q[1] and not (p and q[1] - p[2] <= ANTES + DEPOIS): lugar, rumo, za, _ = _puxada(q); u = _mole((t - q[1] + ANTES) / ANTES); d = rumo(0.); r = lugar(0.) - d / np.linalg.norm(d) * .006 * (1 - u), za + .016 * (1 - u), d, q
        elif p and p[2] < t <= p[2] + DEPOIS and not (q and q[1] - p[2] <= ANTES + DEPOIS): lugar, rumo, _, zb = _puxada(p); u = _mole((t - p[2]) / DEPOIS); d = rumo(1.); r = lugar(1.) - d / np.linalg.norm(d) * .012 * u, zb + .020 * u, d, p
        if r: lugar, z, d, p = r; r = np.array([lugar[0], lugar[1], z]), d / np.linalg.norm(d); return (*r, p[5] is None) if tudo else r
    quem_aperta, t0, t1, t2, onde, fundo = chao.APERTO
    if quem == quem_aperta and t0 - ANTES <= t <= t2 + DEPOIS:
        z0 = .0005; z = z0 + .018 * (1 - _mole((t - t0 + ANTES) / (ANTES + .12))) - fundo * _mole((t - t0) / (t1 - t0)) + .022 * _mole((t - t2) / DEPOIS); return np.array([*onde, z]), np.array([0., -1.])
    return None


def provisao(t):
    """matriz 4x4 da trouxa enquanto ninguém a anima: desce da pinça e assenta no buraco"""
    M = trouxa.deitada(); M[2, 3] += .028 * (1 - _mole((t - CAI[0]) / (CAI[1] - CAI[0]))) + (1. if t < CAI[0] - .5 else 0.); return M


_andar = None


def pernas(npz):
    """usa as pontas das oito patas do arquivo do andar (`ponta`, `qps`, `mundo`, `pecas`)"""
    global _andar
    nomes = [str(p) for p in npz['pecas']]; _andar = dict(qps=float(npz['qps']), ponta=np.asarray(npz['ponta'], float), junta=np.stack([np.asarray(npz['mundo'][:, nomes.index(f'pata_{p}_dactilo'), :3, 3], float) for p in PATAS], 1))


def _quadro(M, t): f = np.clip(t * _andar['qps'], 0, len(M) - 1.001); i = int(f); return M[i] + (M[i + 1] - M[i]) * (f - i)


LADOS = np.array([-9.5, -6.2, -3., 0., 3., 6.2, 9.5]) / 9.5          # sete dedos lado a lado fazem a pá da pinça
N_PINCA, N = 7, 2 * 7 + 8                                           # depois deles vem a trouxa, em 15 bolas


def capsulas(t):
    """(37, 8): duas pinças como pá curva de sete dedos (em pé 15 mm de largura, deitada 24), oito patas e a trouxa. Raio 0 = fora de cena"""
    K = np.zeros((N + 15, 8))
    for k, quem in ((0, 'pinca_D'), (N_PINCA, 'pinca_E')):
        r = ponta(quem, t, True)
        if r is None: continue
        p, d, deitada = r; meia, raio, sobe = (.0120, .0024, .0016) if deitada else (.0062, .0016, .0011); lado = np.array([-d[1], d[0], 0]); frente = np.array([d[0], d[1], 0]); tras = np.array([-d[0] * .30, -d[1] * .30, 1.]); tras /= np.linalg.norm(tras)
        for i, u in enumerate(LADOS): q = p + lado * meia * u + np.array([0, 0, raio + sobe * u * u]) - frente * (.20 * meia) * u * u; K[k + i] = [*q, *(q + tras * .024), raio, raio * 1.9]
    for i, pata in enumerate(PATAS):
        k = 2 * N_PINCA + i; r = ponta(pata, t)
        if r is not None: p = r[0]; K[k] = [p[0], p[1], p[2] + .0011, p[0] - .006, p[1] + .004, p[2] + .030, .0011, .0026]
        elif _andar: p, j = _quadro(_andar['ponta'][:, i], t), _quadro(_andar['junta'][:, i], t); e = (j - p) / np.linalg.norm(j - p); K[k] = [*(p + e * .0010), *j, .0010, .0024]
    C, raio = trouxa.bolas(); M = provisao(t)
    if t >= CAI[0]: w = C @ M[:3, :3].T + M[:3, 3]; K[N:N + len(w)] = np.concatenate([w, w, raio[:, None], raio[:, None]], 1)
    return K
