"""forma2.py: peças feitas de contorno: placa com beira arredondada, almofada, haste torneada e fios. Tudo em mm."""
from forma import *
from scipy.spatial import Delaunay, cKDTree

def horario(c): return c if ((c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]).sum() > 0) else c[::-1]

def recheio(c, passo, aneis, rng):
    """pontos dentro do contorno: anéis perto da beira e malha de triângulos no meio. devolve pontos, distância até a beira e triângulos; os primeiros len(c) são a beira"""
    c = horario(c); t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([-t[:, 1], t[:, 0]], 1); kd = cKDTree(c); P = [c]; D = [np.zeros(len(c))]
    for r in aneis:
        q = c + n * r; d = kd.query(q)[0]; ok = (d > r * .93) & em_poligono(q, c); q = q[ok]
        if len(q): P.append(q); D.append(np.full(len(q), r))
    u = max(aneis) if len(aneis) else 0; x0, z0 = c.min(0); x1, z1 = c.max(0); h = passo * math.sqrt(3) / 2; g = [np.stack([np.arange(x0 + (k % 2) * passo / 2, x1, passo), np.full(len(np.arange(x0 + (k % 2) * passo / 2, x1, passo)), z0 + k * h)], 1) for k in range(int((z1 - z0) / h) + 1)]; g = np.concatenate(g); g = g + rng.uniform(-.12, .12, g.shape) * passo; g = g[em_poligono(g, c)]; d = kd.query(g)[0]; ok = d > u + passo * .55; P.append(g[ok]); D.append(d[ok]); P, D = np.concatenate(P), np.concatenate(D)
    T = Delaunay(P).simplices; a, b, e = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; ar = (b[:, 0] - a[:, 0]) * (e[:, 1] - a[:, 1]) - (e[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); T = np.where((ar < 0)[:, None], T[:, ::-1], T); T = T[(np.abs(ar) > 1e-7) & em_poligono((a + b + e) / 3, c)]; return c, P, D, T

def fura(c, P, D, r):
    """leva pontos colados na beira um pouco para dentro (para ler a cor de dentro da peça)"""
    kd = cKDTree(c); d, i = kd.query(P); t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([-t[:, 1], t[:, 0]], 1); k = np.clip(r - d, 0, None)[:, None]; return P + n[i] * k

def chapa(c, topo, raio, grossura, passo, rng, relevo=None, puxa=.14):
    """placa de verdade: frente com beira arredondada, parede e verso. topo(P) = y da frente (mm). devolve dict V, F, P2 (x, z para ler a foto), verso (0 frente .. 1 verso), d"""
    an = [raio * (1 - math.sin(math.radians(g))) for g in (66, 44, 22, 0)]; c, P, D, T = recheio(c, passo, an, rng); n = len(c); r = np.clip(raio - D, 0, raio); cai = raio - np.sqrt(np.maximum(raio ** 2 - r ** 2, 0)); y = topo(P) + cai; Q = fura(c, P, D, puxa)
    if relevo is not None: y = y - relevo(Q) * np.clip(D / (raio * .6), .15, 1)
    V = [np.stack([P[:, 0], y, P[:, 1]], 1)]; F = [T]; P2 = [Q]; ve = [np.zeros(len(P))]; dd = [D]; ant = np.arange(n); yb = topo(c) + raio; fundo = topo(c) + grossura; k = len(P); fl = np.linspace(0, 1, 5)[1:]; ib = np.arange(n); jb = (ib + 1) % n
    for f in fl:   # parede: entra um nada para dentro, como casca que afina; a textura continua para dentro da placa
        q = c + (Q[:n] - c) * (f * .9); V.append(np.stack([q[:, 0], yb + (fundo - yb) * f, q[:, 1]], 1)); P2.append(fura(c, c, None, puxa + f * (grossura - raio) * .9)); ve.append(np.full(n, f * .5)); dd.append(np.zeros(n)); novo = k + np.arange(n); F.append(np.stack([ant[ib], novo[jb], ant[jb]], 1)); F.append(np.stack([ant[ib], novo[ib], novo[jb]], 1)); ant = novo; k += n
    # verso: mesma planta, um pouco côncavo, com pontos só dele (outra parte da foto)
    yv = topo(P) + grossura - .35 * grossura * suave(D, 0, 2.2); borda = V[-1]; Vv = np.stack([P[:, 0], yv, P[:, 1]], 1); Vv[:n] = borda; V.append(Vv); P2.append(P); ve.append(np.ones(len(P))); dd.append(D); F.append(T[:, ::-1] + k)
    return dict(V=np.concatenate(V), F=vira(np.concatenate(F)), P2=np.concatenate(P2), verso=np.concatenate(ve), d=np.concatenate(dd))

def almofada(c, meio, frente, verso, passo, rng, relevo=None, larg=None, puxa=.14):
    """peça inchada: frente e verso em meia elipse a partir do contorno. meio(P) = y do plano do meio"""
    an = [0.02, .07, .16, .29, .46]; c, P, D, T = recheio(c, passo, an, rng); W = larg or float(D.max()); e = np.sqrt(np.maximum(1 - (1 - np.clip(D / W, 0, 1)) ** 2, 0)); ym = meio(P); Q = fura(c, P, D, puxa); n = len(c); m = len(P) - n; yf = ym - frente * e
    if relevo is not None: yf = yf - relevo(Q) * np.clip(D / .3, 0, 1)
    V = np.concatenate([np.stack([P[:, 0], yf, P[:, 1]], 1), np.stack([P[n:, 0], (ym + verso * e)[n:], P[n:, 1]], 1)]); mapa = np.r_[np.arange(n), len(P) + np.arange(m)]
    return dict(V=V, F=vira(np.concatenate([T, mapa[T][:, ::-1]])), P2=np.concatenate([Q, Q[n:]]), verso=np.r_[np.zeros(len(P)), np.ones(m)], d=np.r_[D, D[n:]])

def vira(F): return F          # em x, z com y para o fundo, sentido anti-horário já olha para -y

def junta_pecas(*L):
    """une dicionários de malha de triângulos com as mesmas chaves"""
    k = 0; F = []
    for p in L: F.append(p['F'] + k); k += len(p['V'])
    r = {c: np.concatenate([p[c] for p in L]) for c in L[0] if c != 'F'}; r['F'] = np.concatenate(F); return r

# ------------------------------------------------------------------ fios
def fios(P, D, comp, raio, curva, rng, aneis=6, lados=4, ponta=.12):
    """cada fio é um tubinho que afina. P raízes (mm), D direções, comp e raio por fio, curva = vetor que puxa a ponta (fração do comprimento)"""
    n = len(P); D = D / np.linalg.norm(D, axis=1, keepdims=True); comp, raio = np.broadcast_to(comp, n), np.broadcast_to(raio, n); s = np.linspace(0, 1, aneis); eixo = P[:, None] + D[:, None] * (s[None, :, None] * comp[:, None, None]) + curva[:, None] * (s[None, :, None] ** 2 * comp[:, None, None])
    tg = D[:, None] + 2 * curva[:, None] * s[None, :, None]; tg /= np.linalg.norm(tg, axis=2, keepdims=True); a = rng.standard_normal((n, 3)); a -= (a * D).sum(1, keepdims=True) * D; a /= np.linalg.norm(a, axis=1, keepdims=True); a = a[:, None] - (a[:, None] * tg).sum(2, keepdims=True) * tg; a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-9); b = np.cross(tg, a)
    r = raio[:, None] * (ponta + (1 - ponta) * (1 - s[None]) ** .8); g = np.arange(lados) * 2 * np.pi / lados; V = eixo[:, :, None] + r[:, :, None, None] * (np.cos(g)[None, None, :, None] * a[:, :, None] + np.sin(g)[None, None, :, None] * b[:, :, None]); V = V.reshape(-1, 3)
    i, j, l = np.meshgrid(np.arange(n), np.arange(aneis - 1), np.arange(lados), indexing='ij'); m = (l + 1) % lados; f = lambda q, w: ((i * aneis + q) * lados + w).ravel(); Q = np.stack([f(j, l), f(j, m), f(j + 1, m), f(j + 1, l)], 1); topo = ((np.arange(n) * aneis + aneis - 1) * lados)[:, None] + np.arange(lados)[None]
    F = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]], topo[:, [0, 1, 2]]] + ([topo[:, [0, 2, 3]]] if lados == 4 else [])); return dict(V=V, F=F, s=np.repeat(np.tile(s, n), lados), q=np.repeat(rng.random(n), aneis * lados))   # q = sorteio do fio: ralear e guardar q < p

def na_linha(L, n, rng, solto=0.):
    """n pontos sorteados ao longo de uma linha quebrada (m,k); devolve pontos e tangentes"""
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; u = np.sort(rng.uniform(0, l[-1], n)); P = np.stack([np.interp(u, l, L[:, k]) for k in range(L.shape[1])], 1); e = l[-1] * .004; T_ = np.stack([np.interp(u + e, l, L[:, k]) - np.interp(u - e, l, L[:, k]) for k in range(L.shape[1])], 1); T_ /= np.maximum(np.linalg.norm(T_, axis=1, keepdims=True), 1e-9); return P + rng.normal(0, solto, P.shape) if solto else P, T_

def na_malha(V, F, peso, n, rng):
    """n pontos sorteados na superfície, com a chance dada por ponto; devolve posição e normal"""
    c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); A = np.linalg.norm(c, axis=1); w = A * peso[F].mean(1); i = np.searchsorted(np.cumsum(w), rng.random(n) * w.sum()).clip(0, len(F) - 1); u, v = np.sqrt(rng.random(n)), rng.random(n); b = np.stack([1 - u, u * (1 - v), u * v], 1); return (V[F[i]] * b[..., None]).sum(1), c[i] / np.maximum(A[i], 1e-12)[:, None], float((w / 2).sum())

def torneada(eixo, raio, lados=24, tampa=True, achata=None, up=(0, -1., 0)):
    """tubo em volta de uma linha (m,3) com raio por ponto; achata = (fator) no segundo eixo"""
    m = len(eixo); t = np.gradient(eixo, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); a = np.zeros((m, 3)); u = np.array(up, float)
    for i in range(m): u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u); a[i] = u
    b = np.cross(t, a); g = np.arange(lados) * 2 * np.pi / lados; k = 1. if achata is None else np.broadcast_to(achata, m)[:, None, None]; V = eixo[:, None] + raio[:, None, None] * (np.cos(g)[None, :, None] * a[:, None] + k * np.sin(g)[None, :, None] * b[:, None]); V = V.reshape(-1, 3); i, l = np.meshgrid(np.arange(m - 1), np.arange(lados), indexing='ij'); q = (l + 1) % lados; Q = np.stack([i * lados + l, i * lados + q, (i + 1) * lados + q, (i + 1) * lados + l], -1).reshape(-1, 4); F = triang(Q)
    if tampa: V = np.concatenate([V, eixo[:1], eixo[-1:]]); c0, c1 = m * lados, m * lados + 1; l = np.arange(lados); q = (l + 1) % lados; F = np.concatenate([F, np.stack([np.full(lados, c0), q, l], 1), np.stack([np.full(lados, c1), (m - 1) * lados + l, (m - 1) * lados + q], 1)])
    s = np.r_[np.repeat(np.linspace(0, 1, m), lados), 0, 1] if tampa else np.repeat(np.linspace(0, 1, m), lados); return dict(V=V, F=F, s=s)
