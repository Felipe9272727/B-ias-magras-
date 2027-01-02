# remendo.py: fecha o que o escaneamento nao viu (o lado do braco da pinca que encostava no corpo, o vao do abdome) com superficie lisa, e tira a foto
# do remendo do proprio bicho: cada ponto copia a casca de verdade que fica do outro lado da beira
import numpy as np
import bmesh, bpy
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, diags
from mathutils.bvhtree import BVHTree
from junta import tampa, uni, ordena_normais


def enche(P, aresta=7e-4, grosso=190, alisa=500):
    """superficie lisa que fecha o laco P. devolve (pontos todos: laco + novos, faces no sentido do laco)"""
    n = len(P); m = min(n, grosso); idx = np.unique(np.round(np.arange(m) * n / m).astype(int)); m = len(idx); t = tampa(P[idx]); bm = bmesh.new(); vs = [bm.verts.new(p) for p in P]; bm.verts.ensure_lookup_table()
    def miolo(a, b):   # pontos finos entre dois pontos grossos vizinhos
        if (a + 1) % m != b: return []
        i, j = idx[a], idx[b] if b else n; return list(range(i + 1, j))
    for i, j, k in t.tolist():
        pol = [idx[i]] + miolo(i, j) + [idx[j]] + miolo(j, k) + [idx[k]] + miolo(k, i)
        try: bm.faces.new([vs[q] for q in pol])
        except ValueError: pass
    del vs   # as operacoes do bmesh podem refazer pontos: daqui em diante a beira e reconhecida pela conta, nao pela referencia
    bmesh.ops.triangulate(bm, faces=bm.faces[:], ngon_method='BEAUTY')
    def relaxa(k):
        for _ in range(k):
            for v in bm.verts:
                if not v.is_boundary and v.link_edges:
                    q = v.co * 0
                    for e in v.link_edges: q = q + e.other_vert(v).co
                    v.co = v.co * .4 + q * (.6 / len(v.link_edges))
    for lim in (4., 2.8, 2., 1.5, 1.35, 1.35):
        es = [e for e in bm.edges if not e.is_boundary and e.calc_length() > aresta * lim]
        if es: bmesh.ops.subdivide_edges(bm, edges=es, cuts=1); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bmesh.ops.beautify_fill(bm, faces=bm.faces[:], edges=[e for e in bm.edges if not e.is_boundary], method='ANGLE'); relaxa(6)
    bm.verts.index_update(); C = np.array([v.co[:] for v in bm.verts], float); beira = np.array([v.is_boundary for v in bm.verts]); G = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    dist, qual = cKDTree(P).query(C); ordem = np.full(len(C), -1); ok = beira & (dist < 1e-6); ordem[ok] = qual[ok]; uso = np.zeros(len(C), bool); uso[G] = True; novos = np.flatnonzero((ordem < 0) & uso); ordem[novos] = n + np.arange(len(novos))
    if ok.sum() != n: print('   enche: beira com', int(ok.sum()), 'de', n, 'pontos; fora do lugar', int((beira & ~ok).sum()))
    X = np.r_[P, C[novos]]; F = ordem[G]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]; k = len(X)
    e = np.unique(np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1), axis=0); A = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (k, k)).tocsr(); A = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    for _ in range(alisa): X[n:] = (A @ X)[n:]
    return X, F


def fundura(X, P):
    return cKDTree(P).query(X)[0]


def empurra(X, F, P, quanto, raio=2.5e-3, sentido=None):
    """estufa o remendo para o lado da normal (quanto > 0), morrendo na beira"""
    N = ordena_normais(X, F) if sentido is None else np.broadcast_to(sentido, X.shape); return X + N * (quanto * (1 - np.exp(-(fundura(X, P) / raio) ** 2)))[:, None]


class Foto:
    """folha nova de textura para os remendos"""
    def __init__(s, imagens, lado=1024, dens=7000.):
        s.im = imagens; s.lado = lado; s.dens = dens; s.T = np.full((lado, lado, 3), .05, np.float32); s.x = s.y = s.alt = 2

    def cor(s, V, F, U, M, bvh, Q):
        C = np.zeros((len(Q), 3), np.float32)
        for i, q in enumerate(Q):
            p, _, f, _ = bvh.find_nearest(q)
            a, b, c = V[F[f]]; v0, v1, v2 = b - a, c - a, np.array(p) - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; z = max(d00 * d11 - d01 * d01, 1e-20); w1 = min(max((d11 * d20 - d01 * d21) / z, 0), 1); w2 = min(max((d00 * d21 - d01 * d20) / z, 0), 1 - w1)
            u = U[f][0] * (1 - w1 - w2) + U[f][1] * w1 + U[f][2] * w2; I = s.im[M[f]]; h, w = I.shape[:2]; C[i] = I[int(np.clip(u[1] * h, 0, h - 1)), int(np.clip(u[0] * w, 0, w - 1))]
        return C

    def veste(s, X, F, P, V, Fr, Ur, Mr, escuro=1., longe=.016):
        """foto das faces F (pontos X) copiando a casca de verdade (V, Fr, Ur, Mr): anda na casca, a partir da beira P, a mesma distancia que o ponto esta para dentro. devolve uv por canto"""
        from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
        from scipy.sparse.csgraph import dijkstra
        from malha import grafo
        c = X.mean(0); w = np.linalg.svd(X - c, full_matrices=False)[2]; S = (X - c) @ w[:2].T; mi = S.min(0); tam = np.ceil((S.max(0) - mi) * s.dens).astype(int) + 7
        if s.x + tam[0] > s.lado - 2: s.x = 2; s.y += s.alt; s.alt = 0
        assert s.y + tam[1] <= s.lado - 2, 'folha de remendo cheia'
        g = np.stack(np.meshgrid(np.arange(tam[0]), np.arange(tam[1])), -1).reshape(-1, 2); p = (g - 3) / s.dens + mi; Q = LinearNDInterpolator(S, X)(p); ruim = np.isnan(Q[:, 0]); Q[ruim] = NearestNDInterpolator(S, X)(p[ruim])
        arco = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = arco[-1] + np.linalg.norm(P[0] - P[-1]); di, i = cKDTree(P).query(Q)
        na = cKDTree(V).query(P)[1]; D, _, fo = dijkstra(grafo(V, Fr), directed=False, indices=na, min_only=True, return_predecessors=True, limit=longe); ok = np.isfinite(D) & (fo >= 0); qual = {}
        for k, v in enumerate(na.tolist()): qual.setdefault(v, k)
        a = arco[[qual[int(f)] for f in fo[ok]]]; d = D[ok]; W = V[ok]; volta = np.r_[a, a[a < 4e-3] + L, a[a > L - 4e-3] - L]; dd = np.r_[d, d[a < 4e-3], d[a > L - 4e-3]]; WW = np.r_[W, W[a < 4e-3], W[a > L - 4e-3]]
        T = np.stack([volta, dd], 1) + np.random.default_rng(3).normal(0, 1e-7, (len(dd), 2)); q = np.stack([arco[i], np.minimum(di, longe * .97)], 1); E = LinearNDInterpolator(T, WW)(q); r = np.isnan(E[:, 0]); E[r] = NearestNDInterpolator(T, WW)(q[r])
        C = s.cor(V, Fr, Ur, Mr, BVHTree.FromPolygons(V.tolist(), Fr.tolist()), E) * (1 - (1 - escuro) * (1 - np.exp(-di / 3e-3)))[:, None]
        s.T[s.y:s.y + tam[1], s.x:s.x + tam[0]] = C.reshape(tam[1], tam[0], 3); uv = ((S - mi) * s.dens + 3 + .5 + [s.x, s.y]) / s.lado; s.x += int(tam[0]) + 2; s.alt = max(s.alt, int(tam[1]) + 2); return uv[F]

    def imagem(s, nome='krav_cor_2'):
        im = bpy.data.images.new(nome, s.lado, s.lado, alpha=False); px = np.ones((s.lado, s.lado, 4), np.float32); px[..., :3] = s.T; im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im


def le_imagem(nome):
    im = bpy.data.images[nome]; w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); return px.reshape(h, w, 4)[..., :3].copy()
