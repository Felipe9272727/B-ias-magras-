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

ABA = .11      # quanto a casca continua por baixo do corpo (unidade do arquivo): 3 mm
def casca_fixa(s, orig, ft, w, rasgado):
    """malha da superfície, encostada de volta no escaneamento onde ele é bom. No alto e nos lados ela continua 3 mm por baixo do corpo, seguindo a própria curva (aba)"""
    from scipy.spatial import cKDTree
    V, Q = rede(s, LO, H); c = V[Q].mean(1) / U; Nq = normais(V, Q)[Q].mean(1); xm = np.abs(c[:, 0] - K.MEIO)
    def fica(e): return regiao(c, .02 + e) & ~((c[:, 1] > -.70 + e) & (c[:, 2] > 1.2) & (xm > .19 + e) & (Nq[:, 2] > .55))
    dentro = fica(0.); k = dentro | (fica(ABA) & (c[:, 2] > .85) & (xm < 1.47)); V, Q, _ = compacta(V, Q[k]); d_ = np.zeros(len(V), bool); d_[Q[dentro[k]]] = True; diz('rede', len(V), len(Q), 'aba', int((~d_).sum()))
    f, L, d = ft.perto(V, 2.5); A = vizinhos(len(V), Q); zona = le(w, LO, H, V); N = normais(V, Q); bom = (f >= 0) & (d < .32) & (zona < .6) & ((ft.N[f] * N).sum(1) > .3); D = np.where(bom[:, None], L - V, 0.); D = alisa(A, D, 2, .5); V2 = V + D
    tira = alisa(A, V2, 2, .35); V2 = np.where(bom[:, None], V2 * .75 + tira * .25, tira); diz('encostou', round(float(bom.mean()), 3))
    # beira: um fio acima do corpo (0,1 mm); a aba desce 0,55 mm em 0,6 mm e chega a 0,9 mm de fundo
    so = Q[d_[Q].all(1)]; e = np.sort(np.concatenate([so[:, [0, 1]], so[:, [1, 2]], so[:, [2, 3]], so[:, [3, 0]]]), 1); u, n_ = np.unique(e, axis=0, return_counts=True); b = np.unique(u[n_ == 1]); db = cKDTree(V[b]).query(V)[0]; sobe = .11 * (1 - suave(db, 1.0, 2.6)); desce = .11 - .55 * suave(db, 0, .6) - .46 * suave(db, .6, 3.); N2 = alisa(A, N, 6, .5); N2 /= np.maximum(1e-9, np.linalg.norm(N2, axis=1, keepdims=True)); V2 = V2 + np.where(d_[:, None], N * sobe[:, None], N2 * desce[:, None]); diz('beira', len(b))
    return V2, Q, f, L, d

def sem_lasca(V, Q, minimo=1500):
    """tira pedaço solto (lasca de captura boiando perto da boca)"""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import connected_components
    a, b = np.r_[Q[:, 0], Q[:, 1], Q[:, 2]], np.r_[Q[:, 1], Q[:, 2], Q[:, 3]]; _, r = connected_components(csr_matrix((np.ones(len(a), np.int8), (a, b)), (len(V), len(V))), False); n = np.bincount(r); diz('pedaços', np.sort(n)[::-1][:8].tolist()); V, Q, _ = compacta(V, Q[n[r[Q[:, 0]]] >= minimo]); return V, Q

def uv_da_foto(ft, V, Q):
    """UV original esticado a partir do triângulo mais próximo do meio de cada face nova"""
    c = V[Q].mean(1); f, L, d = ft.perto(c, 5.); f = np.maximum(f, 0); a, b, e = ft.V[ft.F[f, 0]], ft.V[ft.F[f, 1]], ft.V[ft.F[f, 2]]; n = np.cross(b - a, e - a); A = np.maximum((n * n).sum(1), 1e-12); k = Q.shape[1]; uv = np.zeros((len(Q), k, 2))
    for j in range(k):
        p = V[Q[:, j]]; v = (np.cross(p - a, e - a) * n).sum(1) / A; w = (np.cross(b - a, p - a) * n).sum(1) / A; lim = 4.; v, w = np.clip(v, -lim, lim), np.clip(w, -lim, lim); uv[:, j] = ft.UV[f, 0] * (1 - v - w)[:, None] + ft.UV[f, 1] * v[:, None] + ft.UV[f, 2] * w[:, None]
    return uv, ft.M[f], f, L, d
