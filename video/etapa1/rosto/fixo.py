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
        s.erro = float(np.median(r)); s.extra = extra; s.n = len(y); s.q = q[::3]
    def base(s, q): t = (np.asarray(q) - s.c) / s.e; return np.stack([t[:, 0] ** i * t[:, 1] ** j for i, j in s.k], 1)
    def __call__(s, q): return s.base(q) @ s.x + s.extra
    def preso(s, q):
        """igual, mas fora da área medida segue a altura da beira mais próxima, sem disparar"""
        q = np.asarray(q, float); base = s.q[:: max(1, len(s.q) // 420)]; alt = s(base); z = np.zeros(len(q)); d0 = np.zeros(len(q))
        for a in range(0, len(q), 4000): d = np.sqrt(((q[a:a + 4000, None] - base[None]) ** 2).sum(-1)); m = d.min(1); w = np.exp(-((d - m[:, None]) / 2.6) ** 2); z[a:a + 4000] = (w * alt).sum(1) / w.sum(1); d0[a:a + 4000] = m
        k = suave(d0, .5, 2.2); return np.where(k < 1, s(np.where((k < 1)[:, None], q, base[0])), 0) * (1 - k) + z * k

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

def capsula(s, n, A, B, r0, r1):
    """tira uma cápsula de A a B (mm), de raio r0 a r1"""
    r = max(r0, r1); b = bloco(np.minimum(A, B) - r - .5, np.maximum(A, B) + r + .5, n); g = np.stack(np.meshgrid(*[eixos(n)[k][b[k]] for k in range(3)], indexing='ij'), -1); t = np.clip((g - A) @ (B - A) / ((B - A) @ (B - A)), 0, 1); menos(s, b, (np.linalg.norm(g - A - t[..., None] * (B - A), axis=-1) - (r0 + (r1 - r0) * t)).astype(np.float32))

def para_fora(V, F):
    """faces olhando para fora (volume positivo)"""
    return F if (np.cross(V[F[:, 0]], V[F[:, 1]]) * V[F[:, 2]]).sum() > 0 else F[:, ::-1]

def gira_em(V, pivo, eixo, graus):
    a = np.asarray(eixo, float) / np.linalg.norm(eixo); t = math.radians(graus); q = V - pivo; return pivo + q * math.cos(t) + np.cross(a, q) * math.sin(t) + a * (q @ a)[:, None] * (1 - math.cos(t))

def tira_olho(s, n, med, folga=.13, passos=14):
    """tira a haste escaneada e abre o lugar do olho novo, com folga pequena, em pé, deitado e no caminho entre os dois"""
    o = med['oco']; F = para_fora(o['V'], o['F']); A, e1 = med['pivo'], med['eixos'][0]; a = med['eixos'][1]
    for g in np.linspace(0, med['deita'], passos):
        V = gira_em(o['V'], A, e1, g); b = bloco(V.min(0) - .8, V.max(0) + .8, n); lo = np.array([LO[k] + b[k].start * H for k in range(3)]); m = tuple(x.stop - x.start for x in b); d = sinal(voxeliza(V, F, lo, H, m), H); menos(s, b, (d - folga).astype(np.float32))
        if g == 0:   # em pé: o que sobrou da haste escaneada em volta da nova também sai, mas só fora do soquete
            c = o['V'].mean(0); L = np.linalg.norm(med['centro'] - A) + 4.2; p0, p1 = A + med['eixo_haste'] * 3.0, A + med['eixo_haste'] * L; capsula(s, n, p0, p1, 3.0, 3.9)

def casca_fixa(s, orig, ft, w, rasgado):
    """malha da superfície, encostada de volta no escaneamento onde ele é bom"""
    V, Q = rede(s, LO, H); c = V[Q].mean(1) / U; Nq = normais(V, Q); fica = regiao(c, .02) & ~((c[:, 1] > -.70) & (c[:, 2] > 1.2) & (np.abs(c[:, 0] - K.MEIO) > .19) & (Nq[Q].mean(1)[:, 2] > .55)); V, Q, _ = compacta(V, Q[fica]); diz('rede', len(V), len(Q))
    f, L, d = ft.perto(V, 2.5); A = vizinhos(len(V), Q); zona = le(w, LO, H, V); N = normais(V, Q); bom = (f >= 0) & (d < .32) & (zona < .6) & ((ft.N[f] * N).sum(1) > .3); D = np.where(bom[:, None], L - V, 0.); D = alisa(A, D, 2, .5); V2 = V + D
    tira = alisa(A, V2, 2, .35); V2 = np.where(bom[:, None], V2 * .75 + tira * .25, tira); diz('encostou', round(float(bom.mean()), 3))
    # beira: um fio acima do corpo (0,1 mm), para as duas malhas não se atravessarem na emenda
    from scipy.spatial import cKDTree
    e = np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), 1); u, k = np.unique(e, axis=0, return_counts=True); b = np.unique(u[k == 1]); db = cKDTree(V2[b]).query(V2)[0]; V2 = V2 + N * (.11 * (1 - suave(db, 1.0, 2.6)))[:, None]; diz('beira', len(b))
    return V2, Q, f, L, d

def saia(V, T_, uvt, aneis=((.45, .24), (1.5, .62), (3.0, 1.15))):
    """aba que continua a beira da casca para fora e para baixo, com a cor da própria beira: entra por baixo do corpo e fecha as frestas da emenda. aneis: (para fora, para dentro) em mm"""
    N = np.zeros_like(V); c = np.cross(V[T_[:, 1]] - V[T_[:, 0]], V[T_[:, 2]] - V[T_[:, 0]]); [np.add.at(N, T_[:, k], c) for k in range(3)]; N /= np.maximum(1e-12, np.linalg.norm(N, axis=1, keepdims=True))
    a, b, o = np.concatenate([T_[:, [0, 1, 2]], T_[:, [1, 2, 0]], T_[:, [2, 0, 1]]]).T; u = np.concatenate([uvt[:, [0, 1]], uvt[:, [1, 2]], uvt[:, [2, 0]]]); m = len(V); chave = np.minimum(a, b) * m + np.maximum(a, b); _, inv, n = np.unique(chave, return_inverse=True, return_counts=True); s = n[inv.ravel()] == 1; a, b, o, u = a[s], b[s], o[s], u[s]
    t = V[b] - V[a]; t /= np.maximum(1e-9, np.linalg.norm(t, axis=1, keepdims=True)); f = (V[a] + V[b]) / 2 - V[o]; f -= (f * t).sum(1, keepdims=True) * t; D = np.zeros_like(V); np.add.at(D, a, f); np.add.at(D, b, f)
    for _ in range(12): E = D.copy(); np.add.at(E, a, D[b]); np.add.at(E, b, D[a]); D = E / np.maximum(1e-12, np.linalg.norm(E, axis=1, keepdims=True))
    D -= (D * N).sum(1, keepdims=True) * N; D /= np.maximum(1e-9, np.linalg.norm(D, axis=1, keepdims=True)); i = np.unique(np.r_[a, b]); novo = np.full(m, -1); novo[i] = np.arange(len(i)); q = len(i); e_ = np.where(V[i, 2] > .35 * U, 1., .6)[:, None]; Vn = [V, V[i]] + [V[i] + (D[i] * x - N[i] * y) * e_ for x, y in aneis]; Tn, Un = [T_], [uvt]   # embaixo, perto das coxas, a aba é mais curta
    for k in range(len(aneis)): A, B_ = m + k * q + novo[a], m + k * q + novo[b]; C, E = A + q, B_ + q; Tn += [np.c_[B_, A, C], np.c_[B_, C, E]]; Un += [np.stack([u[:, 1], u[:, 0], u[:, 0]], 1), np.stack([u[:, 1], u[:, 0], u[:, 1]], 1)]
    return np.concatenate(Vn), np.concatenate(Tn), np.concatenate(Un)

def sem_lasca(V, Q, minimo=1500):
    """tira pedaço solto (lasca de captura boiando perto da boca)"""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    a, b = np.r_[Q[:, 0], Q[:, 1], Q[:, 2]], np.r_[Q[:, 1], Q[:, 2], Q[:, 3]]; _, r = connected_components(csr_matrix((np.ones(len(a), np.int8), (a, b)), (len(V), len(V))), False); n = np.bincount(r); diz('pedaços', np.sort(n)[::-1][:8].tolist()); V, Q, _ = compacta(V, Q[n[r[Q[:, 0]]] >= minimo]); return V, Q

def forro(P, F, V, T_, uvt, fundo=.5):
    """atrás do primeiro dente a beira do escaneamento é rasgada: o próprio escaneamento, 0,5 mm para dentro, tampa a fresta pelos dois lados. cor: a do ponto do rosto mais perto"""
    from scipy.spatial import cKDTree
    c = P[F].mean(1) / U; k = (np.abs(c[:, 0] - K.MEIO) > 1.0) & (np.abs(c[:, 0] - K.MEIO) < 1.47) & (c[:, 2] > .85) & (c[:, 1] < -.50) & (c[:, 1] > -1.05); k[k] = regiao(c[k], .05) & ~regiao(c[k], -.12); G, H_, us = compacta(P, F[k]); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P); [np.add.at(N, F[:, e], n) for e in range(3)]; N = N[us]; N /= np.maximum(1e-12, np.linalg.norm(N, axis=1, keepdims=True)); G = G - N * fundo
    u = np.zeros((len(V), 2)); u[T_.ravel()] = uvt.reshape(-1, 2); i = cKDTree(V).query(G[H_].mean(1))[1]; diz('forro', len(H_)); return G, H_, np.repeat(u[i][:, None], 3, 1)

def uv_da_foto(ft, V, Q):
    """UV original esticado a partir do triângulo mais próximo do meio de cada face nova"""
    c = V[Q].mean(1); f, L, d = ft.perto(c, 5.); f = np.maximum(f, 0); a, b, e = ft.V[ft.F[f, 0]], ft.V[ft.F[f, 1]], ft.V[ft.F[f, 2]]; n = np.cross(b - a, e - a); A = np.maximum((n * n).sum(1), 1e-12); k = Q.shape[1]; uv = np.zeros((len(Q), k, 2))
    for j in range(k):
        p = V[Q[:, j]]; v = (np.cross(p - a, e - a) * n).sum(1) / A; w = (np.cross(b - a, p - a) * n).sum(1) / A; lim = 4.; v, w = np.clip(v, -lim, lim), np.clip(w, -lim, lim); uv[:, j] = ft.UV[f, 0] * (1 - v - w)[:, None] + ft.UV[f, 1] * v[:, None] + ft.UV[f, 2] * w[:, None]
    return uv, ft.M[f], f, L, d
