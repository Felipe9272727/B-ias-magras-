# acaba.py: acabamento das pecas. lima = achata os tocos de cerda rasgada do escaneamento; assa = textura nova para os pesos leves; costas = linha por onde a carapaca vai abrir
import numpy as np, bpy
from scipy.spatial import cKDTree
from mathutils.bvhtree import BVHTree
from malha import media_vizinho, relevo


def tocos(V, F, A, limiar, fixo, largo=2.2e-3, so_fora=False):
    """pontos de toco: altura acima da casca alisada em mancha PEQUENA. Quina e serrilha de verdade formam mancha comprida e ficam; so o que passa de 4x o limiar sai de qualquer jeito"""
    from scipy.sparse.csgraph import connected_components
    r, _ = relevo(V, F, A, 30); r = r if so_fora else np.abs(r); m = np.zeros(len(V), bool)
    for k in (1., 1.5, 2.2, 3., 4.):
        i = np.flatnonzero((r > limiar * k) & ~fixo)
        if not len(i): break
        if k == 4.: m[i] = True; break
        g, c = connected_components(A[i][:, i], directed=False); hi = np.full((g, 3), -np.inf); lo = -hi
        np.maximum.at(hi, c, V[i]); np.minimum.at(lo, c, V[i]); m[i[(np.linalg.norm(hi - lo, axis=1) < largo)[c]]] = True
    return m


def lima(V, F, limiar, longe_de=(), raio=3e-3, rodadas=6, so_fora=False, onde=None):
    """o toco e a volta dele viram superficie lisa; beira e pontas ficam como estao. devolve V, quantos pontos mexeu"""
    from recorte import voltas_da_borda
    n = len(V); A = media_vizinho(n, F); fixo = np.zeros(n, bool)
    for l in voltas_da_borda(F): fixo[l] = True
    for p in longe_de: fixo |= np.linalg.norm(V - p, axis=1) < raio
    for _ in range(3): fixo = (A @ fixo.astype(float)) > 0
    if onde is not None: fixo |= ~onde(V)
    V = V.astype(float).copy(); tudo = np.zeros(n, bool)
    for _ in range(rodadas):
        m = tocos(V, F, A, limiar, fixo, so_fora=so_fora)
        if not m.any(): break
        for _ in range(3): m = (A @ m.astype(float)) > 0
        m &= ~fixo; X = V.copy()
        for _ in range(250): X[m] = (A @ X)[m]
        V = X; tudo |= m
    return V, int(tudo.sum())


def beiras_lisas(V, F, voltas=30, teto=6e-4):
    """alisa a beira de cada junta (o recorte deixou serrilha) e leva a vizinhanca junto, caindo a zero em poucos pontos"""
    from recorte import voltas_da_borda
    from junta import alisa_laco
    V = V.astype(float).copy(); A = media_vizinho(len(V), F); d = np.zeros_like(V); pr = []
    for l in voltas_da_borda(F):
        if len(l) < 20: continue
        k = alisa_laco(V[l], voltas) - V[l]; c = np.linalg.norm(k, axis=1, keepdims=True); k *= np.minimum(1, teto / np.maximum(c, 1e-12)); pr.append((l, k))
    for _ in range(25):
        for l, k in pr: d[l] = k
        d = A @ d
    for l, k in pr: d[l] = k
    return V + d


def sem_lasca(P, parte=.04):
    """tira pedaco de malha que nao encosta no resto da peca. devolve quantas faces sairam"""
    from malha import pedacos
    F = P['F']; _, c = pedacos(len(P['V']), F); q = np.bincount(c[F[:, 0]]); fica = q[c[F[:, 0]]] >= parte * len(F); fora = int((~fica).sum())
    if fora:
        F = F[fica]; u, i = np.unique(F, return_inverse=True); P['V'] = P['V'][u]; P['F'] = i.reshape(-1, 3).astype(F.dtype); P['U'] = P['U'][fica]; P['M'] = P['M'][fica]
    return fora


def amostra(P, Q, im):
    """cor da casca de verdade (peca P, malha cheia) no ponto mais perto de cada Q"""
    V, F, U, M = P; bvh = BVHTree.FromPolygons(V.tolist(), F.tolist()); K = np.zeros((len(Q), 3)); T = np.zeros(len(Q), int)
    for i, q in enumerate(Q.tolist()): p, _, f, _ = bvh.find_nearest(q); K[i] = p; T[i] = f
    a, b, c = V[F[T, 0]], V[F[T, 1]], V[F[T, 2]]; v0, v1, v2 = b - a, c - a, K - a; d = lambda x, y: (x * y).sum(1); d00, d01, d11, d20, d21 = d(v0, v0), d(v0, v1), d(v1, v1), d(v2, v0), d(v2, v1); z = np.maximum(d00 * d11 - d01 ** 2, 1e-20); w1 = np.clip((d11 * d20 - d01 * d21) / z, 0, 1); w2 = np.clip((d00 * d21 - d01 * d20) / z, 0, 1 - w1)
    u = U[T, 0] * (1 - w1 - w2)[:, None] + U[T, 1] * w1[:, None] + U[T, 2] * w2[:, None]; C = np.zeros((len(Q), 3), np.float32)
    for k, I in enumerate(im): s = M[T] == k; h, w = I.shape[:2]; C[s] = I[np.clip(u[s, 1] % 1. * h, 0, h - 1).astype(int), np.clip(u[s, 0] % 1. * w, 0, w - 1).astype(int)]   # a uv do escaneamento passa de 1 e da a volta na foto; cortar na borda manchava
    return C


def abre_uv(objs, lado, diz):
    """uv em que dois triangulos nunca dividem um pixel: cada par mora numa caixa so dele, do tamanho da area. Nenhuma sobreposicao e margem igual para todos"""
    At, U = [], []
    for o, _ in objs.values():
        m = o.data; k = len(m.polygons); f = np.empty(k * 3, int); m.loops.foreach_get('vertex_index', f); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); X = v.reshape(-1, 3)[f].reshape(k, 3, 3); den = np.zeros(len(m.vertices)); m.attributes['dentro'].data.foreach_get('value', den)
        L = np.stack([np.linalg.norm(X[:, (c + 2) % 3] - X[:, (c + 1) % 3], axis=1) for c in range(3)], 1); reto = np.argmax(L, 1)   # o canto do maior angulo vira o canto reto
        ar = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 2; At.append(np.c_[np.maximum(L.max(1) * .7, np.sqrt(2 * ar)) * np.where(den[f].reshape(k, 3).max(1) > .5, .5, 1.), reto])
    A = np.concatenate(At); ordem = np.argsort(-A[:, 0], kind='stable'); n = len(A); lo, hi = 1., 1e6
    def arruma(d):
        t = np.clip(np.round(A[ordem, 0] * d), 2, 96).astype(int); cx = []; x = y = alt = 0
        for p in range(0, n, 2):
            b = t[p] + 5
            if x + b > lado: x = 0; y += alt; alt = 0
            alt = max(alt, b); cx.append((x, y, t[p])); x += b
        return cx, y + alt
    for _ in range(24):
        d = (lo * hi) ** .5
        if arruma(d)[1] <= lado: lo = d
        else: hi = d
    cx, h = arruma(lo); assert h <= lado, 'nao coube'; R = np.zeros((n, 3, 2))
    for p, (x, y, t) in enumerate(cx):
        b = t + 5
        for q, pts in ((2 * p, ((1.5, 1.5), (1.5 + t, 1.5), (1.5, 1.5 + t))), (2 * p + 1, ((b - 1.5, b - 1.5), (b - 1.5 - t, b - 1.5), (b - 1.5, b - 1.5 - t)))):
            if q < n:
                g = ordem[q]; r = int(A[g, 1])
                for c in range(3): R[g, (r + c) % 3] = (x + pts[c][0], y + pts[c][1])
    a = 0
    for o, _ in objs.values(): k = len(o.data.polygons); o.data.uv_layers.active.data.foreach_set('uv', (R[a:a + k] / lado).ravel()); o.data.update(); a += k
    diz('uv propria', n, 'triangulos', 'pixels por mm %.1f' % (lo / 1000))


def assa(objs, cheias, lado, im, nome, diz):
    """objs = {peca: (objeto da casca leve, origem)}; cheias = {peca: (V, F, U, M)}. Abre uv nova para todas juntas e pinta uma textura so"""
    abre_uv(objs, lado, diz)
    T = np.zeros((lado, lado, 3), np.float32); cheio = np.zeros((lado, lado), bool); briga = 0; certo = cheio.copy()   # certo = miolo de um triangulo: a sobra da beira de outro nunca pinta por cima
    for n, (o, pv) in objs.items():
        m = o.data; k = len(m.polygons); u = np.empty(k * 6); m.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(k, 3, 2) * lado; f = np.empty(k * 3, int); m.loops.foreach_get('vertex_index', f); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); X = (v.reshape(-1, 3) + pv)[f].reshape(k, 3, 3); den = np.zeros(len(m.vertices)); m.attributes['dentro'].data.foreach_get('value', den); den = den[f].reshape(k, 3)
        px, pq, pd, pi = [], [], [], []
        for t in range(k):
            a, b, c = u[t]; lo = np.floor(u[t].min(0) - 1.5).astype(int); hi = np.ceil(u[t].max(0) + 1.5).astype(int); g = np.stack(np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)), -1).reshape(-1, 2); z = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(z) < 1e-9: continue
            q = g + .5 - a; w1 = (q[:, 0] * (c[1] - a[1]) - q[:, 1] * (c[0] - a[0])) / z; w2 = (q[:, 1] * (b[0] - a[0]) - q[:, 0] * (b[1] - a[1])) / z; w0 = 1 - w1 - w2; e = 1.5 * np.sqrt(max(np.ptp(u[t], 0).max(), 1) ** 2) / abs(z); s = (np.minimum(np.minimum(w0, w1), w2) > -max(e, 1e-3)) & (g >= 0).all(1) & (g < lado).all(1)
            pi.append(np.minimum(np.minimum(w0, w1), w2)[s] >= -1e-4); W = np.clip(np.stack([w0, w1, w2], 1)[s], 0, 1); W /= W.sum(1, keepdims=True); px.append(g[s]); pq.append(W @ X[t]); pd.append(W @ den[t])
        px, pq, pd, pi = np.concatenate(px), np.concatenate(pq), np.concatenate(pd), np.concatenate(pi); o_ = np.argsort(~pi, kind='stable'); px, pq, pd, pi = px[o_], pq[o_], pd[o_], pi[o_]; _, i = np.unique(px[:, 1] * lado + px[:, 0], return_index=True); briga += int((pi[i] & certo[px[i, 1], px[i, 0]]).sum()); i = i[pi[i] | ~certo[px[i, 1], px[i, 0]]]; px, pq, pd, pi = px[i], pq[i], pd[i], pi[i]; certo[px[pi, 1], px[pi, 0]] = True;  C = amostra(cheias[n], pq, im) * (1 - .55 * pd)[:, None]; T[px[:, 1], px[:, 0]] = C; cheio[px[:, 1], px[:, 0]] = True
    from scipy.ndimage import distance_transform_edt
    i = distance_transform_edt(~cheio, return_distances=False, return_indices=True); T = T[i[0], i[1]]; img = bpy.data.images.new(nome, lado, lado, alpha=False); p = np.ones((lado, lado, 4), np.float32); p[..., :3] = T; img.pixels.foreach_set(p.ravel()); img.update(); img.pack(); diz('assada', nome, 'cobertura', round(float(cheio.mean()), 2), 'miolo', round(float(certo.mean()), 2), 'pixels disputados por duas pecas', briga)
    iu = []   # confere: a cor lida pela uv no meio de cada triangulo tem de bater com a foto original no mesmo lugar
    for n, (o, pv) in objs.items():
        m = o.data; k = len(m.polygons); u = np.empty(k * 6); m.uv_layers.active.data.foreach_get('uv', u); u = u.reshape(k, 3, 2).mean(1) * lado; f = np.empty(k * 3, int); m.loops.foreach_get('vertex_index', f); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); den = np.zeros(len(m.vertices)); m.attributes['dentro'].data.foreach_get('value', den); fora = den[f].reshape(k, 3).max(1) < .5
        X = (v.reshape(-1, 3) + pv)[f].reshape(k, 3, 3).mean(1)[fora]; q = np.clip(u[fora].astype(int), 0, lado - 1); iu.append(np.abs(T[q[:, 1], q[:, 0]] - amostra(cheias[n], X, im)).max(1))
    iu = np.concatenate(iu); diz('conferencia da cor', nome, 'triangulos', len(iu), 'fora por mais de 0,15: %.1f%%' % (100 * (iu > .15).mean())); return img


def costas(V):
    """so a marca: valor por ponto do 'corpo', 1 em cima da linha do meio das costas (do quarto da frente ate a beira de tras), caindo a zero em 1,5 mm. V na pose do escaneamento, em metros"""
    meio = .0004; s = (V[:, 2] > .002) & (V[:, 1] > -.018) & (V[:, 1] < .034); return np.where(s, np.clip(1 - np.abs(V[:, 0] - meio) / 1.5e-3, 0, 1), 0.).astype(np.float32)
