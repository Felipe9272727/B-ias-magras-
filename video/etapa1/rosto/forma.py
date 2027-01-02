"""forma.py: contas de volume e de superfície do rosto (numpy + scipy).
Eixo de trabalho ("mm"): milímetros, com os eixos do ARQUIVO escaneado (frente em -Y, Z para cima, bicho com a frente uns 26 graus levantada).
Contorno desenhado à mão usa a unidade do arquivo (1 u = 27,826 mm), que é a da régua das folhas de inventário."""
import os, sys, math, time
PH, SAIDA = os.environ.get('PH', '.'), os.environ.get('SAIDA', '.')
sys.path.append(PH + '/pip')
import numpy as np
from scipy import ndimage as nd
U = 27.82608695652174
# arquivo -> contrato, copiado de corpo/base.json (bloco CORPO)
T = np.array([[0.02781905362347347, 0.0005982701989194766, 0.0001828758466881555, 0.00013673104012909004],
              [-0.0004589023749364054, 0.025043474345390143, -0.012120433846771859, 0.017947826086956522],
              [-0.0004251816276543316, 0.012114354328348663, 0.025047010901555394, -0.01182608695652174], [0, 0, 0, 1.]])
R = T[:3, :3] / (U / 1000); t0 = T[:3, 3]; T00 = time.time()

def diz(*a): print('%6.1f' % (time.time() - T00), *a, flush=True)
def para_mm(P): return (np.asarray(P, float) - t0) @ R * 1000            # contrato (m) -> mm no eixo do arquivo
def para_contrato(P): return np.asarray(P, float) @ R.T / 1000 + t0       # mm no eixo do arquivo -> contrato (m)
def dir_contrato(d): return np.asarray(d, float) @ R.T

def base(arq='corpo_base_v0.npz'):
    z = np.load(f'{PH}/{arq}'); uv = z['U'].astype(float); uv -= np.floor(uv.mean(1, keepdims=True))   # a segunda foto vem com u de 1 a 2
    return para_mm(z['V']), z['F'].astype(np.int64), uv, z['M'].astype(int), z['pelo'].astype(bool)

# ------------------------------------------------------------------ volume
def voxeliza(P, F, lo, h, n):
    """dentro/fora por contagem de voltas ao longo de y. Ponto da grade = lo + i h"""
    nx, ny, nz = n; q = (P - lo) / h; a, b, c = q[F[:, 0]], q[F[:, 1]], q[F[:, 2]]
    x0 = np.ceil(np.minimum(np.minimum(a[:, 0], b[:, 0]), c[:, 0])).astype(int).clip(0); x1 = np.floor(np.maximum(np.maximum(a[:, 0], b[:, 0]), c[:, 0])).astype(int).clip(None, nx - 1)
    z0 = np.ceil(np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])).astype(int).clip(0); z1 = np.floor(np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2])).astype(int).clip(None, nz - 1)
    w, v = x1 - x0 + 1, z1 - z0 + 1; ok = np.nonzero((w > 0) & (v > 0))[0]; cont = w[ok] * v[ok]; f = np.repeat(ok, cont); o = np.arange(cont.sum()) - np.repeat(np.cumsum(cont) - cont, cont)
    i, k = x0[f] + o // v[f], z0[f] + o % v[f]; d = (b[:, 0] - a[:, 0]) * (c[:, 2] - a[:, 2]) - (c[:, 0] - a[:, 0]) * (b[:, 2] - a[:, 2]); D = d[f]; D = np.where(np.abs(D) < 1e-12, 1e-12, D)
    px, pz = i - a[f, 0], k - a[f, 2]; s = (px * (c[f, 2] - a[f, 2]) - (c[f, 0] - a[f, 0]) * pz) / D; t = ((b[f, 0] - a[f, 0]) * pz - px * (b[f, 2] - a[f, 2])) / D; m = (s >= 0) & (t >= 0) & (s + t <= 1)
    y = a[f, 1] + s * (b[f, 1] - a[f, 1]) + t * (c[f, 1] - a[f, 1]); j = np.ceil(y[m]).clip(0, ny).astype(np.int64)
    g = np.bincount((i[m] * (ny + 1) + j) * nz + k[m], np.sign(D[m]), nx * (ny + 1) * nz).reshape(nx, ny + 1, nz); return np.cumsum(g, 1)[:, :ny] > .5

def sinal(d, h):
    """distância com sinal (mm): negativo dentro"""
    return (np.where(d, h / 2 - nd.distance_transform_edt(d) * h, 0) + np.where(d, 0, nd.distance_transform_edt(~d) * h - h / 2)).astype(np.float32)

def abre(s, r, h):
    """tira tudo que é mais fino que 2 r (folha rasgada, fiapo); devolve a distância com sinal do que sobra"""
    return (nd.distance_transform_edt(~(s < -r)) * h - r - h / 2).astype(np.float32)

def rede(s, lo, h):
    """superfície s = 0 em quadriláteros, um ponto por cubo (surface nets)"""
    g = s < 0; c = np.zeros(tuple(x - 1 for x in s.shape), np.uint8)
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1): c += g[a:g.shape[0] - 1 + a, b:g.shape[1] - 1 + b, d:g.shape[2] - 1 + d]
    at = (c > 0) & (c < 8); I = np.argwhere(at); id_ = np.full(c.shape, -1, np.int64); id_[at] = np.arange(len(I)); ac = np.zeros((len(I), 3)); w = np.zeros(len(I))
    for e in range(3):
        for a in (0, 1):
            for b in (0, 1):
                p = np.zeros(3, int); p[(e + 1) % 3], p[(e + 2) % 3] = a, b; q = p.copy(); q[e] = 1; sa, sb = s[tuple((I + p).T)], s[tuple((I + q).T)]; m = (sa < 0) != (sb < 0); k = np.where(m, sa / np.where(m, sa - sb, 1), 0); ac += m[:, None] * (p + k[:, None] * (q - p)); w += m
    V = lo + (I + ac / w[:, None]) * h; Q = []
    for e in range(3):
        u, v = (e + 1) % 3, (e + 2) % 3; A = [slice(None)] * 3; B = [slice(None)] * 3; A[e], B[e] = slice(0, -1), slice(1, None); m = g[tuple(A)] != g[tuple(B)]; E = np.argwhere(m); ok = (E[:, u] > 0) & (E[:, v] > 0) & (E[:, u] < s.shape[u] - 1) & (E[:, v] < s.shape[v] - 1); E = E[ok]
        k = []
        for du, dv in ((-1, -1), (0, -1), (0, 0), (-1, 0)): z = E.copy(); z[:, u] += du; z[:, v] += dv; k.append(id_[tuple(z.T)])
        k = np.stack(k, 1); fora = ~g[tuple(E.T)]; k[fora] = k[fora][:, ::-1]; Q.append(k)
    Q = np.concatenate(Q); return V, Q[(Q >= 0).all(1)]

def le(s, lo, h, P, ordem=1): return nd.map_coordinates(s, ((np.asarray(P) - lo) / h).T, order=ordem, mode='nearest')

# ------------------------------------------------------------------ superfície
def normais(V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; n = np.cross(b - a, c - a); N = np.zeros_like(V)
    if F.shape[1] == 4: n = np.cross(c - a, V[F[:, 3]] - b)
    for k in range(F.shape[1]):
        for d in range(3): N[:, d] += np.bincount(F[:, k], n[:, d], len(V))
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20)

def triang(Q): return np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]) if Q.shape[1] == 4 else Q

def vizinhos(n, F):
    from scipy.sparse import csr_matrix
    k = F.shape[1]; i = np.concatenate([F[:, j] for j in range(k)]); j = np.concatenate([F[:, (j + 1) % k] for j in range(k)]); A = csr_matrix((np.ones(2 * len(i)), (np.r_[i, j], np.r_[j, i])), (n, n)); A.data[:] = 1; g = np.asarray(A.sum(1)).ravel(); A.data /= np.repeat(np.maximum(g, 1), np.diff(A.indptr)); return A

def alisa(A, X, voltas, peso=.6):
    for _ in range(voltas): X = X + peso * (A @ X - X)
    return X

def compacta(V, F, *por_face):
    us = np.unique(F); n = np.full(len(V), -1); n[us] = np.arange(len(us)); return (V[us], n[F], us) + por_face

def em_poligono(P, G):
    """P (n,2) dentro do polígono G (m,2)"""
    d = np.zeros(len(P), bool); a = G; b = np.roll(G, -1, 0)
    for (x0, z0), (x1, z1) in zip(a, b):
        if z0 == z1: continue
        c = (P[:, 1] >= min(z0, z1)) & (P[:, 1] < max(z0, z1)); d ^= c & (P[:, 0] < x0 + (P[:, 1] - z0) / (z1 - z0) * (x1 - x0))
    return d

def suave(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ foto do escaneamento
class Foto:
    """lê a cor do escaneamento no ponto mais próximo da superfície original"""
    def __init__(s, V, F, UV, M, imagens):
        from mathutils.bvhtree import BVHTree
        s.V, s.F, s.UV, s.M, s.im = V, F, UV, M, imagens; s.N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); s.N /= np.maximum(np.linalg.norm(s.N, axis=1, keepdims=True), 1e-20); s.bvh = BVHTree.FromPolygons(V.tolist(), F.tolist())
    def perto(s, P, maximo=5.):
        n = len(P); f = np.full(n, -1); L = np.zeros((n, 3)); d = np.full(n, 1e9); acha = s.bvh.find_nearest
        for i, p in enumerate(P.tolist()):
            r = acha(p, maximo)
            if r[2] is not None: f[i] = r[2]; L[i] = r[0]; d[i] = r[3]
        return f, L, d
    def raio(s, O, D, maximo=60.):
        n = len(O); f = np.full(n, -1); L = np.zeros((n, 3)); tiro = s.bvh.ray_cast; D = np.broadcast_to(D, O.shape)
        for i, (o, d) in enumerate(zip(O.tolist(), D.tolist())):
            r = tiro(o, d, maximo)
            if r[2] is not None: f[i] = r[2]; L[i] = r[0]
        return f, L
    def cor(s, f, L):
        """cor linear no ponto L da face f"""
        C = np.zeros((len(f), 3)); ok = f >= 0; g = f[ok]; a, b, c = s.V[s.F[g, 0]], s.V[s.F[g, 1]], s.V[s.F[g, 2]]; n = np.cross(b - a, c - a); A = np.maximum((n * n).sum(1), 1e-20); p = L[ok]
        v = (np.cross(p - a, c - a) * n).sum(1) / A; w = (np.cross(b - a, p - a) * n).sum(1) / A; u = 1 - v - w; uv = s.UV[g, 0] * u[:, None] + s.UV[g, 1] * v[:, None] + s.UV[g, 2] * w[:, None]; r = np.zeros((len(g), 3))
        for k, I in enumerate(s.im):
            m = s.M[g] == k; h, l = I.shape[:2]
            if m.any(): r[m] = amostra(I, uv[m] * (l, h) - .5)
        C[ok] = r; return C

def amostra(I, q):
    """leitura cúbica (Catmull-Rom) de uma imagem (alt, larg, 3), linha 0 embaixo; q em pontos"""
    h, l = I.shape[:2]; i = np.floor(q).astype(int); f = q - i; o = 0
    def p(t): return (-.5 * t + t * t - .5 * t ** 3, 1 - 2.5 * t * t + 1.5 * t ** 3, .5 * t + 2 * t * t - 1.5 * t ** 3, -.5 * t * t + .5 * t ** 3)
    px, py = p(f[:, 0]), p(f[:, 1]); r = np.zeros((len(q),) + I.shape[2:])
    for b in range(4):
        for a in range(4): r += (px[a] * py[b])[:, None] * I[(i[:, 1] + b - 1).clip(0, h - 1), (i[:, 0] + a - 1).clip(0, l - 1)]
    return np.maximum(r, 0)

def linear(c): c = np.asarray(c, np.float32); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, None); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)

def preenche(I, tem, voltas=12):
    """completa os pontos sem cor com a média em volta, do grosso para o fino (push-pull)"""
    w = tem.astype(np.float32); a = [(I * w[..., None], w)]
    while min(a[-1][1].shape) > 2 and len(a) < voltas:
        x, y = a[-1]; h, l = y.shape; hh, ll = (h + 1) // 2, (l + 1) // 2; X = np.zeros((hh, ll, I.shape[2]), np.float32); Y = np.zeros((hh, ll), np.float32); yy, xx = np.arange(h) // 2, np.arange(l) // 2
        np.add.at(Y, (yy[:, None], xx[None]), y); [np.add.at(X[..., k], (yy[:, None], xx[None]), x[..., k]) for k in range(I.shape[2])]; m = np.minimum(1, Y); X = X / np.maximum(Y, 1e-9)[..., None] * m[..., None]; a.append((X, m))
    c = a[-1][0] / np.maximum(a[-1][1], 1e-9)[..., None]
    for x, y in a[-2::-1]:
        h, l = y.shape; up = nd.zoom(c, (h / c.shape[0], l / c.shape[1], 1), order=1)[:h, :l]; c = x + up * (1 - y)[..., None]
    return c

def imagens_base():
    """as duas fotos do escaneamento, lineares, na ordem dos materiais"""
    import bpy
    r = []
    for k in (0, 1): i = bpy.data.images[f'krav_cor_{k}']; l, h = i.size; a = np.empty(l * h * 4, np.float32); i.pixels.foreach_get(a); r.append(linear(a.reshape(h, l, 4)[..., :3]).astype(np.float32))
    return r
