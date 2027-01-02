"""atlas.py: foto própria da parte parada do rosto. Divide a malha em cartas vistas de frente, de cima, de baixo e dos lados, lê a foto do escaneamento em cada ponto
e conserta: onde a captura falhou preenche com a cor em volta, tira o brilho de estúdio preso, clareia o miolo da boca e pinta a pele do fundo."""
from forma2 import *
from boca import sem_brilho, LUM
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
import contornos as K
DENS = 22.
def _u(v): v = np.array(v, float); return v / np.linalg.norm(v)
DIR = np.stack([_u(v) for v in ((0, -1, .05), (0, -.30, 1), (0, -.45, -1), (1, -.45, 0), (-1, -.45, 0))]); PESO = np.array([1.14, 1., 1., 1., 1.])

def rotulos(V, Q, N):
    """uma direção por quadrilátero, em manchas grandes"""
    p = (N @ DIR.T) * PESO; r = p.argmax(1); n = len(V); k = len(DIR)
    def votos(r, peso): return np.bincount((Q * k + r[:, None]).ravel(), np.repeat(peso, 4), n * k).reshape(n, k)
    um = np.ones(len(Q))
    for _ in range(10): v = votos(r, um)[Q].sum(1); r = np.where(p > .10, v / 16 + 1.2 * p, -9).argmax(1)
    for _ in range(4):
        c = ilhas(Q, r, n); g = np.bincount(c); peq = g[c] < 260
        if not peq.any(): break
        v = votos(r, (~peq).astype(float))[Q].sum(1); novo = np.where(v.sum(1) > 0, v.argmax(1), r); r = np.where(peq, novo, r)
    return r, ilhas(Q, r, n)

def ilhas(Q, r, n):
    k = len(DIR); nos = Q * k + r[:, None]; i = np.concatenate([nos[:, 0], nos[:, 1], nos[:, 2]]); j = np.concatenate([nos[:, 1], nos[:, 2], nos[:, 3]]); l = connected_components(csr_matrix((np.ones(len(i)), (i, j)), (n * k, n * k)), False)[1]; return np.unique(l[nos[:, 0]], return_inverse=True)[1]

def espalha(V, Q, r, c, larg=4096):
    """põe cada carta num canto da folha; devolve coordenada (ponto de imagem) por canto de face e o tamanho"""
    X = np.zeros((len(Q), 4, 2))
    for d in range(len(DIR)): a = np.array([1., 0, 0]) if d in (0, 1, 2) else np.cross([0, 0, 1.], DIR[d]); a -= DIR[d] * (a @ DIR[d]); a /= np.linalg.norm(a); b = np.cross(DIR[d], a); m = r == d; X[m] = np.stack([V[Q[m]] @ a, V[Q[m]] @ b], -1) * DENS
    nc = c.max() + 1; lo = np.full((nc, 2), 1e9); hi = -lo
    for k in range(4): np.minimum.at(lo, c, X[:, k]); np.maximum.at(hi, c, X[:, k])
    t = np.ceil(hi - lo).astype(int) + 9; larg = max(larg, int(t[:, 0].max()) + 2); o = np.argsort(-t[:, 1]); px = py = alt = 0; can = np.zeros((nc, 2))
    for i in o:
        if px + t[i, 0] > larg: px, py, alt = 0, py + alt, 0
        can[i] = px, py; px += t[i, 0]; alt = max(alt, t[i, 1])
    return X - lo[c][:, None] + can[c][:, None] + 4, (py + alt, larg)

def risca(X, T_, forma):
    """pinta triângulos na folha: devolve ponto de imagem (linha, coluna), triângulo e pesos"""
    a, b, c = X[:, 0], X[:, 1], X[:, 2]; x0, y0 = np.ceil(np.minimum(np.minimum(a, b), c) - .5 - .6).astype(int).T; x1, y1 = np.floor(np.maximum(np.maximum(a, b), c) - .5 + .6).astype(int).T; w, h = x1 - x0 + 1, y1 - y0 + 1; n = w * h; f = np.repeat(np.arange(len(X)), n); o = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n); i, j = y0[f] + o // w[f], x0[f] + o % w[f]
    P = np.stack([j + .5, i + .5], 1); e1, e2 = b - a, c - a; d = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; d = np.where(np.abs(d) < 1e-9, 1e-9, d); q = P - a[f]; u = (q[:, 0] * e2[f, 1] - q[:, 1] * e2[f, 0]) / d[f]; v = (e1[f, 0] * q[:, 1] - e1[f, 1] * q[:, 0]) / d[f]; lim = np.clip(.6 / np.sqrt(np.abs(d[f]) + 1e-6), 0, .5); ok = (u >= -lim) & (v >= -lim) & (u + v <= 1 + lim) & (i >= 0) & (j >= 0) & (i < forma[0]) & (j < forma[1]); dentro = np.minimum(np.minimum(u, v), 1 - u - v)[ok]; k = np.argsort(dentro, kind='stable'); u, v = np.clip(u[ok][k], 0, 1), np.clip(v[ok][k], 0, 1); return i[ok][k], j[ok][k], f[ok][k], np.stack([1 - u - v, u, v], 1) / np.maximum(1, u + v)[:, None] if False else np.stack([1 - u - v, u, v], 1)

def nuvem(forma, rng, *escalas):
    """ruído em manchas (desvio 1), escalas em mm"""
    s = np.zeros(forma, np.float32)
    for e, p in escalas: k = max(1, int(e * DENS / 3)); h, l = forma[0] // k + 3, forma[1] // k + 3; g = nd.gaussian_filter(rng.standard_normal((h, l)).astype(np.float32), max(.6, e * DENS / k * .42)); g /= g.std(); g = nd.zoom(g, k, order=1)[:forma[0], :forma[1]] if k > 1 else g[:forma[0], :forma[1]]; s += p * g
    return s

PELE_FUNDO = np.array([.050, .0265, .0155])
def assa(V, Q, ft, rng, diz=print):
    """devolve (foto linear, uv por canto de quadrilátero)"""
    N = np.cross(V[Q[:, 2]] - V[Q[:, 0]], V[Q[:, 3]] - V[Q[:, 1]]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); r, c = rotulos(V, Q, N); X, forma = espalha(V, Q, r, c); diz('atlas', forma, 'cartas', c.max() + 1, 'faces por direção', np.bincount(r, minlength=5).tolist())
    T2 = np.concatenate([X[:, [0, 1, 2]], X[:, [0, 2, 3]]]); TV = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); i, j, f, w = risca(T2, None, forma); g = i.astype(np.int64) * forma[1] + j; u, k = np.unique(g[::-1], return_index=True); k = len(g) - 1 - k; i, j, f, w = i[k], j[k], f[k], w[k]; P = (V[TV[f]] * w[..., None]).sum(1); NP = np.concatenate([N, N])[f]; diz('pontos de foto', len(P))
    of, L, d = ft.perto(P, 4.); C = np.concatenate([ft.cor(of[a:a + 400000], L[a:a + 400000]) for a in range(0, len(P), 400000)]); conc = np.where(of >= 0, (ft.N[np.maximum(of, 0)] * NP).sum(1), -1); diz('lida', round(float((d < .3).mean()), 3))
    def folha(x, v0=0.): I = np.full(forma + x.shape[1:], v0, np.float32); I[i, j] = x; return I
    tem = folha(np.ones(len(P))) > 0; D = folha(np.minimum(d, 9), 9.); bom = tem & (D < .30) & (folha(conc, -1.) > .30) & (folha(C.max(1)) > .0012); bom = nd.binary_opening(bom, iterations=1) & bom; I = folha(C); x, y, z = (folha(P[:, e] / U, -9.) for e in range(3)); xm = np.abs(x - K.MEIO); R_ = folha(r[f % len(Q)].astype(np.float32), -1.)
    # buraco da captura: cor de em volta com mancha miúda
    cheio = preenche(I, bom); gr = np.exp(.30 * nuvem(forma, rng, (.22, .7), (.6, .5), (.10, .5))); borda = nd.gaussian_filter(bom.astype(np.float32), 1.6); k = np.clip(borda * 1.9 - .45, 0, 1)[..., None] * bom[..., None]; I = I * k + cheio * gr[..., None] * (1 - k)
    # epístoma: a foto do lado esquerdo tem um remendo cinza de beira reta; entra a cor do mesmo ponto do lado direito
    s = lambda a, b, v: suave(v, a, b).astype(np.float32); ez = s(.060, .100, x) * s(.33, .25, x) * s(.90, .94, z) * s(1.17, 1.11, z) * s(-.80, -.90, y) * tem; furo = nd.gaussian_filter((tem & ~bom).astype(np.float32), .25 * DENS) * s(.90, .94, z) * s(1.34, 1.26, z) * s(-.90, -1.0, y) * s(.42, .34, xm) * tem; ez = np.maximum(ez, np.clip(furo * 2.2, 0, 1)); m = ez[i, j] > .004; diz('epístoma', int(m.sum()), 'pontos trocados')
    if m.any():
        Pm = P[m].copy(); Pm[:, 0] = 2 * K.MEIO * U - Pm[:, 0]; om, Lm, dm = ft.perto(Pm, 4.); Cm = ft.cor(om, Lm); serve = (om >= 0) & (dm < .45) & (Cm.max(1) > .0012); diz('espelho serve', round(float(serve.mean()), 3)); E_, t_ = np.zeros_like(I), np.zeros(forma, np.float32); im_, jm_ = i[m], j[m]; E_[im_, jm_] = np.where(serve[:, None], Cm, 0); t_[im_, jm_] = serve; E_ = preenche(E_, t_ > 0); I = I * (1 - ez[..., None]) + E_ * ez[..., None]
    # casquinha cinza de beira dura no meio da testa: vira pele castanha com a mesma claridade, mais macia
    faixa = s(.46, .32, xm) * s(.94, .98, z) * s(1.50, 1.36, z) * s(-.72, -.84, y); mx = I.max(-1); cinza = s(.40, .22, (mx - I.min(-1)) / np.maximum(mx, 1e-5)) * faixa; Lb = nd.gaussian_filter(I @ LUM, .40 * DENS); cb = nd.gaussian_filter(cinza, .08 * DENS)[..., None] * .85; I = I * (1 - cb) + (Lb * .5 + (I @ LUM) * .25)[..., None] * np.array([1.50, .92, .58]) * cb
    # brilho de estúdio preso: pontos e borrões claros sem cor, no miolo da boca, na testa e em volta da órbita
    s = lambda a, b, v: suave(v, a, b).astype(np.float32); miolo = s(.60, .50, xm) * s(1.02, .96, z) * s(-.16, -.06, z); testa = s(.95, 1.02, z) * s(.86, .66, xm) * s(-.62, -.86, y); lb = sem_brilho(I, .34, DENS, .40); q = np.clip(miolo + .8 * testa, 0, 1)[..., None]; I = I * (1 - q) + lb * q
    b = np.stack([nd.gaussian_filter(np.where(tem, I[..., e], cheio[..., e]), .45 * DENS) for e in range(3)], -1); b0 = .40; veu = np.array([.90, .97, 1.08]); v = np.clip((b[..., 2] - b0 * b[..., 0]) / (veu[2] - b0 * veu[0]) - .010, 0, None) * np.clip(testa + .35 * miolo * (z > .86), 0, 1); I = np.maximum(I - .85 * v[..., None] * veu, .22 * I)
    # boca: o preto do animal guardado vira castanho de bicho vivo; a mandíbula branca vira creme manchado
    L = I @ LUM; kb = miolo * (1 - s(.008, .050, L)) * .85; I = I + kb[..., None] * np.array([.046, .0245, .0125]) * gr[..., None]; gap = s(.33, .27, xm) * s(.34, .40, z) * s(.95, .88, z); cl = gap * s(.16, .40, L); man = np.exp(.20 * nuvem(forma, rng, (1.3, 1.), (.35, .5))); I = I * (1 - cl[..., None] * (1 - np.array([.66, .55, .415]) * man[..., None]))
    # fundo: pele escura e úmida onde a superfície é nova
    nv = nd.gaussian_filter(np.where(tem, np.clip(s(.45, 1.1, D), 0, 1), 0), 2.) / np.maximum(nd.gaussian_filter(tem.astype(np.float32), 2.), .05); pf = PELE_FUNDO * np.exp(.42 * nuvem(forma, rng, (1.1, .8), (.28, .6)))[..., None]; I = I * (1 - nv[..., None]) + pf * nv[..., None]
    I = preenche(np.where(tem[..., None], I, 0), tem); diz('atlas pronto'); return np.clip(I, 0, 1).astype(np.float32), X / np.array([forma[1], forma[0]])
