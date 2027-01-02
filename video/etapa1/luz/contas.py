# contas.py: contas sem Blender, só numpy. O render.py e o rascunho.py usam as mesmas, para o rascunho nunca mentir sobre a câmera.
import math
import numpy as np
SENSOR = 24.89                                                           # Super 35, mm


def caminho(d):
    """corpo(t): centro do casco alisado (média em sino de 0,5 s), sempre com a cena INTEIRA: dá igual em qualquer pedaço"""
    if not d or 'corpo' not in d['pecas']: return lambda t: (0.0, .058, .045)
    P = d['mundo'][:, d['pecas'].index('corpo'), :3, 3].astype(np.float64); s = .5 * d['qps']; n = int(4 * s); g = np.exp(-.5 * (np.arange(-n, n + 1) / s) ** 2); g /= g.sum(); n = min(n, len(P) - 1); g = g[len(g) // 2 - n:len(g) // 2 + n + 1]; g /= g.sum()
    Q = np.stack([np.convolve(np.pad(P[:, k], n, mode='reflect', reflect_type='odd'), g, 'valid') for k in range(3)], 1); tt = np.arange(len(Q)) / d['qps']
    return lambda t: tuple(float(np.interp(t, tt, Q[:, k])) for k in range(3))


def borrao(mm, abertura, foco, distancia, largura_px=1920, sensor=SENSOR):
    """tamanho em pixels do borrão de um ponto que está a `distancia` metros, com o foco em `foco` metros"""
    return (mm / abertura) * abs(distancia - foco) / distancia * (mm / 1000 / foco) / sensor * largura_px


class Olho:
    """a câmera de cameras_*.py vista pela conta: serve para projetar pontos e para saber o que aparece"""
    def __init__(s, c, W=1920, H=1080):
        p, a = np.array(c['pos'], float), np.array(c['alvo'], float); f = a - p; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1.)); r /= np.linalg.norm(r); s.pos, s.f, s.W, s.H, s.c = p, f, W, H, c
        s.R = np.stack([r, np.cross(r, f), -f], 1); s.F = W * c['mm'] / c.get('sensor', SENSOR); s.tx, s.ty, s.px = W / 2 / s.F, H / 2 / s.F, 1 / s.F; s.foco = float((np.array(c['foco'], float) - p) @ f)

    def tela(s, P):
        """pontos do mundo -> x, y em pixels (y para baixo) e distância no eixo, em metros"""
        q = (np.asarray(P, float) - s.pos) @ s.R; d = -q[..., 2]; k = s.F / np.where(np.abs(d) < 1e-6, 1e-6, d); return s.W / 2 + q[..., 0] * k, s.H / 2 - q[..., 1] * k, d

    def borra(s, d): return borrao(s.c['mm'], s.c['abertura'], s.foco, d, s.W, s.c.get('sensor', SENSOR))


class OlhoDoPlano:
    """a câmera de um plano INTEIRO (17 posições): os grãos sorteados por ela servem para todos os quadros do plano, em qualquer máquina.
    Mesmas propriedades do areia.Olho do bloco CHÃO: pos, R, tx, ty, px, ve()."""
    def __init__(s, percurso, W=1920, H=1080):
        s.olhos = [Olho(c, W, H) for c in percurso]; m = s.olhos[len(s.olhos) // 2]; s.pos, s.R, s.tx, s.ty = np.mean([o.pos for o in s.olhos], 0), m.R, m.tx, m.ty; s.px = min(o.px for o in s.olhos); s.foco = m.foco

    def ve(s, x, y, z, folga=.015):
        sim, perto = np.zeros(np.shape(x), bool), np.full(np.shape(x), 1e9)
        for o in s.olhos:
            p = np.stack([x, y, z], -1) - o.pos; q = p @ o.R; d = -q[..., 2]; v = (d > .004) & (np.abs(q[..., 0]) < o.tx * np.maximum(d, 0) + folga) & (np.abs(q[..., 1]) < o.ty * np.maximum(d, 0) + folga); sim |= v; perto = np.where(v, np.minimum(perto, d), perto)
        return sim, np.where(sim, perto, -1.)
