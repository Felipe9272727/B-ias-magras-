"""pelos.py: cerdas da parte parada do rosto (em volta da boca, beira das paredes laterais, órbita). mm, eixo do arquivo."""
from forma2 import *
from boca import tinta, solta, mistura
import contornos as K

class Frente:
    """acha a superfície nova olhando de frente (ou de outra direção)"""
    def __init__(s, V, Q):
        from mathutils.bvhtree import BVHTree
        s.b = BVHTree.FromPolygons(V.tolist(), Q.tolist())
    def __call__(s, P2, olha=(0, 1., 0), de=62.):
        """P2 (n,2) = x, z em unidade do arquivo"""
        o = np.stack([P2[:, 0] * U, np.zeros(len(P2)), P2[:, 1] * U], 1); d = np.array(olha, float); d /= np.linalg.norm(d); o = o + np.array([0, -45., 0]) - d * (de - 45); L = np.zeros((len(o), 3)); N = np.zeros((len(o), 3)); ok = np.zeros(len(o), bool)
        for i, p in enumerate(o.tolist()):
            r = s.b.ray_cast(p, d.tolist(), 80)
            if r[0] is not None: L[i], N[i], ok[i] = r[0], r[1], True
        N = np.where(((N * d).sum(1) > 0)[:, None], -N, N); return L[ok], N[ok], ok

def faixa(pontos, n, larg, rng):
    """n pontos espalhados em volta de uma linha (unidade do arquivo)"""
    L = K.curva(pontos, .004, False); P, T_ = na_linha(L, n, rng); return P + np.stack([-T_[:, 1], T_[:, 0]], 1) * rng.normal(0, larg, (n, 1)), T_

def pelos_fixos(V, Q, rng, tapado=None):
    f = Frente(V, Q); S = []; m = K.MEIO; frente_ = np.array([0, -1., 0]); cima = np.array([0, 0, 1.])
    def poe(P2, d, comp, raio, cor, curva=(0, 0, 0), espalha=.25, normal=.3, aneis=6, olha=(0, 1., 0), varia=.35):
        L, N, ok = f(P2, olha); n = len(L)
        if not n: return
        D = np.asarray(d, float); D = D[ok] if D.ndim == 2 else np.broadcast_to(D, (n, 3)); D = D / np.linalg.norm(D, axis=1, keepdims=True) + normal * N + espalha * rng.standard_normal((n, 3)); c = np.asarray(curva, float) * rng.uniform(.4, 1.2, (n, 1)) + .12 * rng.standard_normal((n, 3)); S.append(solta(L - N * .04, None, D, rng.uniform(*comp, n), rng.uniform(*raio, n), c, mistura(n, *cor, rng, varia) if isinstance(cor, tuple) else tinta(n, cor, rng, varia), rng, aneis))
    for sx in (-1, 1):
        esp = lambda L: [(m + sx * abs(x - m), z) for x, z in L]
        # leque embaixo das mandíbulas
        P, _ = faixa([(-.002, .412), (-.078, .372)] if sx < 0 else [(.036, .424), (.100, .384)], 90, .006, rng); poe(P, (sx * .9, -.35, -.55), (1.6, 3.2), (.014, .022), ('castanho', 'ouro', .4), (sx * .1, .25, -.25), .16, .1, 8)
        # pelúcia escura entre as portinhas, embaixo
        n = 420; P = np.stack([m + sx * rng.uniform(0, .17, n), rng.uniform(.13, .40, n)], 1); poe(P, (sx * .25, -.7, -.65), (.55, 1.05), (.016, .025), ('pardo', 'castanho', .5), (0, .1, -.35), .3, .35)
        # beira de dentro da parede lateral: pente curto virado para a portinha
        P, _ = faixa([(-.487, .30), (-.490, .44), (-.488, .58), (-.478, .70), (-.462, .80)] if sx < 0 else [(.521, .30), (.524, .44), (.522, .58), (.512, .70), (.496, .80)], 260, .004, rng); poe(P, (-sx * .8, -.45, .05), (.45, .95), (.015, .024), ('castanho', 'ouro', .6), (0, -.1, -.1), .16, .15)
        # franja embaixo da parede lateral
        P, _ = faixa(esp([(-.52, .262), (-.66, .246), (-.82, .242), (-.98, .250), (-1.12, .275)]), 430, .010, rng); poe(P, (-sx * .1, -.35, -.95), (.8, 1.8), (.015, .025), ('castanho', 'ouro', .45), (0, .25, -.1), .18, .2, 7)
        # tufo preto na ponta de dentro da crista de baixo do olho
        P, _ = faixa(esp([(-.36, .955), (-.42, .945), (-.49, .955)]), 120, .014, rng); poe(P, (sx * .1, -.8, -.45), (.6, 1.1), (.015, .023), ('preto', 'pardo', .6), (0, .1, -.4), .28, .3)
        # pelos do exopodito, para cima e para fora
        n = 190; P = np.stack([m + sx * rng.uniform(.415, .495, n), rng.uniform(.20, .43, n)], 1); poe(P, (sx * .15, -.55, .75), (.55, 1.15), (.012, .018), 'castanho', (0, .1, .1), .25, .25)
        # beira de baixo da órbita
        P, _ = faixa(esp([(-.56, 1.045), (-.70, 1.030), (-.86, 1.030), (-1.02, 1.055), (-1.15, 1.095)]), 150, .008, rng); poe(P, (0, -.55, .8), (.28, .62), (.010, .016), 'castanho', (0, -.1, .1), .25, .2)
        # cerdas soltas na casca da parede lateral, poucas e curtas
        n = 120; P = np.stack([m + sx * rng.uniform(.55, 1.2, n), rng.uniform(.3, .95, n)], 1); poe(P, (-sx * .1, -.5, -.8), (.16, .34), (.007, .011), 'castanho', (0, .2, 0), .2, .4, 4)
    return junta_pecas(*S)
