"""Procura o lugar e a altura da areia cavada para a mão de verdade cobrir a trouxa (usa a conta rápida de trator.py). Roda na nuvem.
Uso: busca_montes.py <andar.npz> <pasta de saída> semente=1 minutos=15 fundo=.0162 teto=16 sombra=.15 nome=b1
O que vale ponto: areia em cima da trouxa no pior lugar (meta 5 mm, folga para a simulação com grãos). O que tira: monte que encosta na mão que desce com a
trouxa (folga_maos.npy), sombra fora da cova, relevo no fim, altura acima do teto"""
import multiprocessing as mp, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, puxa, trator
from trator import X, Y, D, GX, GY

A = dict(a.split('=', 1) for a in sys.argv[3:]); chao.usa('A'); K = trator.formas(np.load(sys.argv[1], allow_pickle=False)); FOLGA = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'folga_maos.npy')) / 10.; TETO, PESO_S = float(A.get('teto', 16)), float(A.get('sombra', .15)); FUNDO = A.get('fundo', 'livre')
puxa.AFUNDA = float(A.get('afunda', puxa.AFUNDA))
# cada medida: menor, maior, começo (milímetros)
M = [('1x0', -78, -38, -52), ('1y0', -24, 20, -3), ('1x1', -46, -27, -37), ('1y1', -16, 18, 2), ('1h0', 3, 19, 11), ('1h1', 3, 19, 13),
     ('2x0', 40, 78, 64), ('2y0', -32, 8, -14), ('2x1', 26, 46, 36), ('2y1', -24, 12, -6), ('2h0', 2, 13, 8), ('2h1', 2, 13, 9),
     ('3x0', 20, 52, 41), ('3y0', -52, -18, -38), ('3x1', 10, 36, 29), ('3y1', -36, -14, -22), ('3h0', 0, 12, 6), ('3h1', 0, 12, 7),
     ('topo', 1.5, 9, 6), ('fora', .40, 1, .65), ('fundo', 12.5, 16.2, 15)]
LO, HI, X0 = (np.array([m[k] for m in M], float) for k in (1, 2, 3))


def poe(v):
    v = np.asarray(v, float); chao.MONTES = tuple(tuple(float(q) / 1e3 for q in v[6 * k:6 * k + 6]) for k in range(3)); chao.TOPO = (float(v[18]) / 1e3, float(v[19])); chao.FUNDO = float(FUNDO) if FUNDO != 'livre' else float(v[20]) / 1e3


def sombra(H):
    """casas sem sol (225 graus, 18,4 de altura)"""
    s = np.zeros(H.shape, bool); d = D * 2 ** .5 * np.tan(np.radians(18.4))
    for k in range(1, 44): s[k:, k:] |= H[:-k, :-k] > H[k:, k:] + k * d + .05
    return s


def nota(u, tudo=False):
    fora = np.maximum(u - 1, 0) + np.maximum(-u, 0); v = LO + (HI - LO) * np.clip(u, 0, 1); poe(v); r = trator.roda(K, .60, .45, .30); m = chao.monte(X / 1e3, Y / 1e3) * 1e3; bate = np.maximum(r['ini'] - (FOLGA - 1.), 0)[m > .6]; R = np.hypot(X, Y); s = float((sombra(r['ini']) & (R > 32)).sum()) * D * D / 100; c0, cm = r['cobre']; p2, p98 = r['relevo']
    n = min(c0, 5.) + .35 * min(cm, 6.) - PESO_S * max(s - 6, 0) - .12 * bate.sum() / 10 - .5 * max(bate.max(initial=0), 0) - .5 * max(-4 - p2, 0) - .5 * max(p98 - 6., 0) - .6 * max(m.max() - TETO, 0) - 20 * (fora ** 2).sum()
    return (n, dict(**trator.resumo(r), sombra=round(s, 1), bate=round(float(bate.max(initial=0)), 1), alto=round(float(m.max()), 1), areia=round(float(m.sum()) * D * D / 1e3, 1)), r) if tudo else n


def cma(f, x, sig, fim, rng, lam=24):
    """estratégia de evolução com matriz de covariância (Hansen), o bastante para 21 medidas"""
    n = len(x); mu = lam // 2; w = np.log(mu + .5) - np.log(np.arange(1, mu + 1)); w /= w.sum(); me = 1 / (w ** 2).sum(); cs = (me + 2) / (n + me + 5); ds = 1 + cs + 2 * max(0, ((me - 1) / (n + 1)) ** .5 - 1); cc = (4 + me / n) / (n + 4 + 2 * me / n); c1 = 2 / ((n + 1.3) ** 2 + me); cmu = min(1 - c1, 2 * (me - 2 + 1 / me) / ((n + 2) ** 2 + me)); chi = n ** .5 * (1 - 1 / (4 * n) + 1 / (21 * n * n)); ps = pc = np.zeros(n); C = np.eye(n); melhor = (-1e9, x); g = 0
    while time.time() < fim:
        d, B = np.linalg.eigh(C); d = np.sqrt(np.maximum(d, 1e-12)); Z = rng.standard_normal((lam, n)); S = (Z * d) @ B.T; P = x + sig * S; v = np.array(f(list(P))); o = np.argsort(-v); g += 1
        if v[o[0]] > melhor[0]: melhor = (float(v[o[0]]), P[o[0]].copy())
        y = w @ S[o[:mu]]; x = x + sig * y; ps = (1 - cs) * ps + (cs * (2 - cs) * me) ** .5 * (B @ ((B.T @ y) / d)); h = np.linalg.norm(ps) < (1.4 + 2 / (n + 1)) * chi * (1 - (1 - cs) ** (2 * g)) ** .5; pc = (1 - cc) * pc + h * (cc * (2 - cc) * me) ** .5 * y; C = (1 - c1 - cmu) * C + c1 * np.outer(pc, pc) + cmu * (S[o[:mu]].T * w) @ S[o[:mu]]; C = (C + C.T) / 2; sig *= np.exp(min(1, (cs / ds) * (np.linalg.norm(ps) / chi - 1)))
        if g % 12 == 0: print('geracao', g, 'melhor', round(melhor[0], 2), 'passo', round(float(sig), 3), flush=True)
    return melhor


if __name__ == '__main__':
    trator.lib(); rng = np.random.default_rng(int(A.get('semente', 1))); u0 = (X0 - LO) / (HI - LO); t = time.time()
    with mp.Pool(os.cpu_count()) as pool: n, u = cma(lambda L: pool.map(nota, L), np.clip(u0 + .12 * rng.standard_normal(len(u0)), .05, .95), .18, t + 60 * float(A.get('minutos', 15)), rng)
    v = LO + (HI - LO) * np.clip(u, 0, 1); n, d, r = nota(u, True); print('NOTA', round(n, 2), d); print('TROCA', f"puxa.AFUNDA={puxa.AFUNDA};chao.TOPO={tuple(round(q, 4) for q in chao.TOPO)};chao.FUNDO={chao.FUNDO:.4f};chao.MONTES={tuple(tuple(round(q, 4) for q in m) for m in chao.MONTES)}".replace(' ', ''), flush=True)
    from PIL import Image
    def luz(H): gy, gx = np.gradient(H, D); L = np.array([-.671, -.671, .316]); c = np.clip((-gx * L[0] - gy * L[1] + L[2]) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1) * ~sombra(H) + .06; return Image.fromarray((np.clip(c * 1.5, 0, 1)[::-1] ** .6 * 255).astype('uint8')).resize((700, 450), Image.BICUBIC)
    F = Image.new('L', (1410, 450), 0); F.paste(luz(r['ini']), (0, 0)); F.paste(luz(r['H']), (710, 0)); F.save(f"{sys.argv[2]}/{A.get('nome', 'busca')}.jpg", quality=90)
