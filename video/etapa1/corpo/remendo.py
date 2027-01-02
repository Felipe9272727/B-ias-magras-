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
    """folha nova de textura para os remendos: a cor vem da beira e se espalha lisa para dentro; o grao fino vem de um quadrado de casca de verdade (o doador)"""
    def __init__(s, imagens, lado=2048, dens=14000.):
        s.im = imagens; s.lado = lado; s.dens = dens; s.T = np.full((lado, lado, 3), .05, np.float32); s.x = s.y = 2; s.alt = 0

    def cor(s, V, F, U, M, bvh, Q, D=None):
        C = np.zeros((len(Q), 3), np.float32); ok = np.zeros(len(Q), bool)
        for i, q in enumerate(Q):
            p, _, f, _ = bvh.find_nearest(q) if D is None else bvh.ray_cast(q, D)
            if f is None: continue
            a, b, c = V[F[f]]; v0, v1, v2 = b - a, c - a, np.array(p) - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; z = max(d00 * d11 - d01 * d01, 1e-20); w1 = min(max((d11 * d20 - d01 * d21) / z, 0), 1); w2 = min(max((d00 * d21 - d01 * d20) / z, 0), 1 - w1)
            u = U[f][0] * (1 - w1 - w2) + U[f][1] * w1 + U[f][2] * w2; I = s.im[M[f]]; h, w = I.shape[:2]; C[i] = I[int(np.clip(u[1] * h, 0, h - 1)), int(np.clip(u[0] * w, 0, w - 1))]; ok[i] = True
        return C, ok

    def grao(s, V, Fr, Ur, Mr, tiro):
        """quadrado de casca fotografado de frente, sem a cor de fundo: so o grao (1 = igual a media em volta). tiro = [x, y, z (mm), direcao, lado (mm)]"""
        from scipy.ndimage import gaussian_filter
        o = np.array(tiro[:3], float) / 1000; d = np.array(tiro[3:6], float); d /= np.linalg.norm(d); u = np.cross(d, [0, 0, 1.]) if abs(d[2]) < .9 else np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); v = np.cross(d, u); n = int(tiro[6] / 1000 * s.dens); g = (np.arange(n) - n / 2) / s.dens; Q = o + g[:, None, None] * v + g[None, :, None] * u
        C, ok = s.cor(V, Fr, Ur, Mr, BVHTree.FromPolygons(V.tolist(), Fr.tolist()), Q.reshape(-1, 3), d); C[~ok] = np.median(C[ok], 0) if ok.any() else .5; C = C.reshape(n, n, 3); q = 1.1e-3 * s.dens; fundo = np.stack([gaussian_filter(C[..., k], q, mode='reflect') for k in range(3)], -1); R = np.clip((C + .02) / (fundo + .02), .55, 1.7)
        print('   grao do doador', tiro, 'acertou', round(float(ok.mean()), 2), 'desvio', R.std((0, 1)).round(3).tolist()); return R / R.mean((0, 1))

    def veste(s, X, F, P, V, Fr, Ur, Mr, escuro=1., tiro=None):
        """foto das faces F (pontos X; os primeiros sao o laco P). devolve uv por canto"""
        from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
        from scipy.sparse.linalg import spsolve
        from scipy.ndimage import gaussian_filter1d
        from malha import cor_por_ponto
        c = X.mean(0); w = np.linalg.svd(X - c, full_matrices=False)[2]; S = (X - c) @ w[:2].T; mi = S.min(0); tam = np.ceil((S.max(0) - mi) * s.dens).astype(int) + 7
        if s.x + tam[0] > s.lado - 2: s.x = 2; s.y += s.alt; s.alt = 0
        assert s.x + tam[0] <= s.lado - 2 and s.y + tam[1] <= s.lado - 2, 'folha de remendo cheia'
        # cor da beira: media da casca entre 0,25 e 1,6 mm para fora, alisada ao longo do laco
        Cv = cor_por_ponto(len(V), Fr, Ur, Mr, s.im); uso = np.zeros(len(V), bool); uso[Fr] = True; iv = np.flatnonzero(uso); tv = cKDTree(V[iv]); db = cKDTree(P).query(V[iv])[0]; m = len(P); Cb = np.zeros((m, 3))
        for i, viz in enumerate(tv.query_ball_point(P, 1.6e-3)):
            viz = np.array(viz, int); k = viz[db[viz] > 2.5e-4]; k = k if len(k) else viz; Cb[i] = Cv[iv[k]].mean(0) if len(k) else np.nan
        bom = ~np.isnan(Cb[:, 0]); Cb[~bom] = np.median(Cb[bom], 0); Cb = gaussian_filter1d(Cb, 9, axis=0, mode='wrap')
        # espalha lisa para dentro (calor em equilibrio)
        n = len(X); e = np.unique(np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1), axis=0); q = 1 / np.maximum(np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1), 1e-5); A = coo_matrix((np.r_[q, q], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); L = (diags(np.asarray(A.sum(1)).ravel() + 1e-9) - A).tocsr(); C = np.zeros((n, 3)); C[:m] = Cb; lu = L[m:, m:].tocsc(); C[m:] = spsolve(lu, -L[m:, :m] @ Cb)
        g = np.stack(np.meshgrid(np.arange(tam[0]), np.arange(tam[1])), -1).reshape(-1, 2); p = (g - 3) / s.dens + mi; W = np.c_[C, cKDTree(P).query(X)[0]]; Z = LinearNDInterpolator(S, W)(p); ruim = np.isnan(Z[:, 0]); Z[ruim] = NearestNDInterpolator(S, W)(p[ruim]); K = Z[:, :3]
        if tiro is not None:
            R = s.grao(V, Fr, Ur, Mr, tiro); t = len(R); idx = g % (2 * t); idx = np.where(idx < t, idx, 2 * t - 1 - idx); K = K * R[idx[:, 1], idx[:, 0]]
        rg = np.random.default_rng(len(X)); from scipy.ndimage import gaussian_filter
        mancha = sum(gaussian_filter(rg.normal(size=(tam[1], tam[0])), z * s.dens) * z * s.dens * 3.5 * f for z, f in ((3e-3, .07), (1.1e-3, .05), (4e-4, .03))); K = K * (1 + mancha.ravel()[:, None]) * (1 - (1 - escuro) * (1 - np.exp(-Z[:, 3] / 3e-3)))[:, None]
        s.T[s.y:s.y + tam[1], s.x:s.x + tam[0]] = np.clip(K, 0, 1).reshape(tam[1], tam[0], 3); uv = ((S - mi) * s.dens + 3 + .5 + [s.x, s.y]) / s.lado; s.x += int(tam[0]) + 2; s.alt = max(s.alt, int(tam[1]) + 2); return uv[F]

    def imagem(s, nome='krav_cor_2'):
        im = bpy.data.images.new(nome, s.lado, s.lado, alpha=False); px = np.ones((s.lado, s.lado, 4), np.float32); px[..., :3] = s.T; im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im


def le_imagem(nome):
    im = bpy.data.images[nome]; w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); return px.reshape(h, w, 4)[..., :3].copy()
