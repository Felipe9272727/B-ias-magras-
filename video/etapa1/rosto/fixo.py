"""fixo.py: a parte do rosto que não mexe. Parte do próprio escaneamento em volume, tira as folhas rasgadas, abre o lugar dos olhos e das portinhas,
e devolve uma malha limpa que continua usando a foto original (mesmo UV) onde a superfície é a original."""
from blend import *
import contornos as K
H = .2; LO = np.array([-47.03, -46.02, -6.01]); HI = np.array([47., -3., 52.])
E_ = np.array
OLHO = {'E': dict(base=E_([.6254, -1.1804, 1.2062]), ponta=E_([.929, -1.3118, 1.6038])), 'D': dict(base=E_([-.5801, -1.2084, 1.2173]), ponta=E_([-.8509, -1.357, 1.6381]))}
# zonas em que a captura falhou: centro, semieixos (unidade do arquivo)
ZONAS = [((1.27, -.92, 1.17), (.18, .30, .19)), ((-1.235, -.95, 1.17), (.18, .30, .19)), ((-.93, -1.10, 1.22), (.30, .15, .18)), ((.96, -1.05, 1.24), (.22, .13, .15)), ((.017, -.80, 1.46), (.17, .75, .17)), ((.33, -1.34, 1.20), (.20, .12, .11)), ((-.30, -1.34, 1.20), (.20, .12, .11)),
         ((1.42, -.50, .70), (.13, .26, .75)), ((-1.42, -.50, .70), (.13, .26, .75)), ((.017, -1.08, .28), (.17, .28, .16)), ((.45, -1.30, 1.10), (.10, .12, .10)), ((-.42, -1.30, 1.10), (.10, .12, .10))]

from recorte import regiao, apaga

def eixos(n, lo=LO, h=H): return [lo[k] + np.arange(n[k]) * h for k in range(3)]

def bloco(a, b, n):
    """recorte do volume entre dois cantos (mm)"""
    i = np.clip(np.floor((np.minimum(a, b) - LO) / H).astype(int), 0, n); j = np.clip(np.ceil((np.maximum(a, b) - LO) / H).astype(int) + 1, 0, n); return tuple(slice(p, q) for p, q in zip(i, j))

def frente(s):
    """profundidade (y, mm) da primeira superfície vista de frente, na grade x, z do volume"""
    d = s < 0; j = d.argmax(1); tem = d.any(1); j = np.where(tem, j, 1).clip(1); i, k = np.indices(j.shape); a, b = s[i, j - 1, k], s[i, j, k]; y = LO[1] + (j - 1 + np.where(a != b, a / np.where(a != b, a - b, 1), 0)) * H; return np.where(tem, y, np.nan)

def le2(Y, P, ordem=1): return nd.map_coordinates(Y, [(P[:, 0] - LO[0]) / H, (P[:, 1] - LO[2]) / H], order=ordem, mode='nearest')

class Ajuste:
    """superfície lisa (polinômio em x e z) que passa pela frente do escaneamento dentro de um contorno, sem ligar para rasgo"""
    def __init__(s, Y, contornos, margem=.5, grau=3, passo=.2, extra=0.):
        Q = []
        for c in contornos:
            g = np.stack(np.meshgrid(np.arange(c[:, 0].min(), c[:, 0].max(), passo), np.arange(c[:, 1].min(), c[:, 1].max(), passo)), -1).reshape(-1, 2); g = g[em_poligono(g, c)]; d = np.sqrt(((g[:, None] - c[None, ::3]) ** 2).sum(-1).min(1)); Q.append(g[d > margem])
        q = np.concatenate(Q); y = le2(Y, q); ok = np.isfinite(y); q, y = q[ok], y[ok]; s.c, s.e = q.mean(0), q.std(0).max() * 2; s.k = [(i, j) for i in range(grau + 1) for j in range(grau + 1 - i)]; A = s.base(q); w = np.ones(len(y))
        for _ in range(12): s.x = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)[0]; r = np.abs(A @ s.x - y); w = 1 / np.maximum(r, .05) ** .5
        s.erro = float(np.median(r)); s.extra = extra; s.n = len(y)
    def base(s, q): t = (np.asarray(q) - s.c) / s.e; return np.stack([t[:, 0] ** i * t[:, 1] ** j for i, j in s.k], 1)
    def __call__(s, q): return s.base(q) @ s.x + s.extra

def distancia(c, xs, zs):
    """distância com sinal (mm) até o contorno c, na grade xs por zs: negativo dentro"""
    from scipy.spatial import cKDTree
    g = np.stack(np.meshgrid(xs, zs, indexing='ij'), -1).reshape(-1, 2); d = cKDTree(c).query(g)[0]; d[em_poligono(g, c)] *= -1; return d.reshape(len(xs), len(zs))

def volume(P, F0):
    n = np.ceil((HI - LO) / H).astype(int) + 1; s = sinal(voxeliza(P, F0, LO, H, n), H); a = abre(s, .3, H); s1 = nd.gaussian_filter(a, .7); s2 = nd.gaussian_filter(abre(s, .8, H), 2.2); diz('volume', n.tolist())
    w = np.zeros(tuple(n), np.float32); ex = eixos(n)
    for c, e in ZONAS:
        c, e = E_(c) * U, E_(e) * U; b = bloco(c - e * 1.25, c + e * 1.25, n); g = np.meshgrid(*[ex[k][b[k]] for k in range(3)], indexing='ij', sparse=True); r = np.sqrt(sum(((g[k] - c[k]) / e[k]) ** 2 for k in range(3))); w[b] = np.maximum(w[b], 1 - suave(r, .8, 1.2))
    return s, a, (s1 * (1 - w) + s2 * w).astype(np.float32), w, n

def menos(s, b, corte):
    """tira do volume o que está dentro de corte (distância com sinal, mm), só no bloco b"""
    s[b] = np.maximum(s[b], -corte)

def tira_olhos(s, n):
    """tira as hastes e deixa um soquete redondo onde a base nova encaixa"""
    for l, o in OLHO.items():
        A, B = o['base'] * U, o['ponta'] * U; a = (B - A) / np.linalg.norm(B - A); L = np.linalg.norm(B - A); p0, p1 = A - a * .4, B + a * 1.; b = bloco(np.minimum(p0, p1) - 5, np.maximum(p0, p1) + 5, n); g = np.stack(np.meshgrid(*[eixos(n)[k][b[k]] for k in range(3)], indexing='ij'), -1); t = np.clip((g - p0) @ a / np.linalg.norm(p1 - p0), 0, 1)
        d = np.linalg.norm(g - p0 - t[..., None] * (p1 - p0), axis=-1); menos(s, b, d - (2.75 + 1.1 * suave(t, .12, .3)))

def casca_fixa(s, orig, ft, w, rasgado):
    """malha da superfície, encostada de volta no escaneamento onde ele é bom"""
    V, Q = rede(s, LO, H); c = V[Q].mean(1) / U; Nq = normais(V, Q); fica = regiao(c, .02) & ~((c[:, 1] > -.70) & (c[:, 2] > 1.2) & (np.abs(c[:, 0] - K.MEIO) > .19) & (Nq[Q].mean(1)[:, 2] > .55)); V, Q, _ = compacta(V, Q[fica]); diz('rede', len(V), len(Q))
    f, L, d = ft.perto(V, 2.5); A = vizinhos(len(V), Q); zona = le(w, LO, H, V); N = normais(V, Q); bom = (f >= 0) & (d < .32) & (zona < .6) & ((ft.N[f] * N).sum(1) > .3); D = np.where(bom[:, None], L - V, 0.); D = alisa(A, D, 2, .5); V2 = V + D
    tira = alisa(A, V2, 2, .35); V2 = np.where(bom[:, None], V2 * .75 + tira * .25, tira); diz('encostou', round(float(bom.mean()), 3)); return V2, Q, f, L, d

def uv_da_foto(ft, V, Q):
    """UV original esticado a partir do triângulo mais próximo do meio de cada face nova"""
    c = V[Q].mean(1); f, L, d = ft.perto(c, 5.); f = np.maximum(f, 0); a, b, e = ft.V[ft.F[f, 0]], ft.V[ft.F[f, 1]], ft.V[ft.F[f, 2]]; n = np.cross(b - a, e - a); A = np.maximum((n * n).sum(1), 1e-12); k = Q.shape[1]; uv = np.zeros((len(Q), k, 2))
    for j in range(k):
        p = V[Q[:, j]]; v = (np.cross(p - a, e - a) * n).sum(1) / A; w = (np.cross(b - a, p - a) * n).sum(1) / A; lim = 4.; v, w = np.clip(v, -lim, lim), np.clip(w, -lim, lim); uv[:, j] = ft.UV[f, 0] * (1 - v - w)[:, None] + ft.UV[f, 1] * v[:, None] + ft.UV[f, 2] * w[:, None]
    return uv, ft.M[f], f, L, d
