"""Como a areia volta para o buraco: caminho das pontas, no tempo da cena A. Serve à simulação da areia e a quem anima o bicho.

    ponta('pinca_D', 15.4)  -> (x, y, z), para onde puxa (x, y), ou None se a ferramenta está livre naquela hora
Enquanto o bloco do andar não entrega o arquivo dele, a simulação usa isto; com o arquivo pronto, usa as peças de verdade.
"""
import numpy as np
import chao, trouxa

ANTES, DEPOIS = .17, .15            # segundos descendo até a areia e saindo dela
CAI = (11.55, 12.03)                # a trouxa desce da pinça e assenta


def _mole(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def _nivel(x, y): return float(chao.altura(x, y, 0.))


def ponta(quem, t):
    for q, t0, t1, a, b, fundo, zb in chao.PUXADAS:
        if q != quem or not t0 - ANTES <= t <= t1 + DEPOIS: continue
        a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); za = zb if fundo is None else _nivel(*a) - fundo
        if t < t0: u = _mole((t - t0 + ANTES) / ANTES); p = a - d * .006 * (1 - u); z = za + .016 * (1 - u)
        elif t <= t1: u = (t - t0) / (t1 - t0); u = .35 * u + .65 * _mole(u); p = a + (b - a) * u; z = za + (zb - za) * u
        else: u = _mole((t - t1) / DEPOIS); p = b - d * .012 * u; z = zb + .020 * u
        return np.array([p[0], p[1], z]), d
    quem_aperta, t0, t1, t2, onde, fundo = chao.APERTO
    if quem == quem_aperta and t0 - ANTES <= t <= t2 + DEPOIS:
        z0 = .0005; z = z0 + .018 * (1 - _mole((t - t0 + ANTES) / (ANTES + .12))) - fundo * _mole((t - t0) / (t1 - t0)) + .022 * _mole((t - t2) / DEPOIS); return np.array([*onde, z]), np.array([0., -1.])
    return None


def provisao(t):
    """matriz 4x4 da trouxa enquanto ninguém a anima: desce da pinça e assenta no buraco"""
    M = trouxa.deitada(); M[2, 3] += .028 * (1 - _mole((t - CAI[0]) / (CAI[1] - CAI[0]))) + (1. if t < CAI[0] - .5 else 0.); return M


def capsulas(t):
    """(26, 8): duas pinças como lâmina de 5 dedos grossos, uma pata, e a trouxa em 15 bolas. Raio 0 = fora de cena"""
    K = np.zeros((26, 8)); k = 0
    for quem in ('pinca_D', 'pinca_E'):
        r = ponta(quem, t)
        if r is not None:
            p, d = r; lado = np.array([-d[1], d[0], 0]); tras = np.array([-d[0] * .30, -d[1] * .30, 1.]); tras /= np.linalg.norm(tras)
            for i in range(5): q = p + lado * .0036 * (i - 2) + np.array([0, 0, .0016]) - np.array([d[0], d[1], 0]) * .0008 * abs(i - 2); K[k + i] = [*q, *(q + tras * .024), .0016, .0034]
        k += 5
    r = ponta(chao.APERTO[0], t)
    if r is not None: p = r[0]; K[k] = [p[0], p[1], p[2] + .0011, p[0] - .006, p[1] + .004, p[2] + .030, .0011, .0026]
    k += 1; C, raio = trouxa.bolas(); M = provisao(t)
    if t >= CAI[0]: w = C @ M[:3, :3].T + M[:3, 3]; K[k:k + len(w)] = np.concatenate([w, w, raio[:, None], raio[:, None]], 1)
    return K
