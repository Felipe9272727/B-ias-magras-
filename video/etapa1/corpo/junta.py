# junta.py: a geometria de uma junta, so numpy. Eixo achado pelos dois condilos da beira; pele (dobra) que e a superficie que a beira da filha varre
# quando gira, entao escorrega sobre ela mesma e nunca abre; copo por dentro da peca mae; tampa de area minima
import numpy as np


def uni(v):
    v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def gira(X, p, a, t):
    """gira pontos em volta do eixo (p, a) por t radianos (um so, ou um por ponto)"""
    r = X - p; t = np.broadcast_to(np.asarray(t, float), X.shape[:-1])[..., None]; c, s = np.cos(t), np.sin(t)
    return p + r * c + np.cross(np.broadcast_to(a, r.shape), r) * s + (r @ a)[..., None] * a * (1 - c)


def laco(P):
    """centro, normal (aponta para a peca dona do laco), comprimento, peso por ponto"""
    d = np.roll(P, -1, 0) - P; l = np.linalg.norm(d, axis=1); w = (l + np.roll(l, 1)) / 2; c = (P * w[:, None]).sum(0) / w.sum()
    return c, uni(np.cross(P - c, np.roll(P, -1, 0) - c).sum(0)), float(l.sum()), w


def base(e):
    u = np.cross(e, [0, 0, 1.]) if abs(e[2]) < .9 else np.cross(e, [0, 1., 0]); u = uni(u); return u, np.cross(e, u)


def condilos(P, e, janela=45.):
    """os dois pontos da beira da mae que avancam para a filha, um de cada lado: e neles que a junta gira"""
    c, _, L, w = laco(P); u, v = base(e); q = P - c; f = np.arctan2(q @ v, q @ u); h = q @ e
    A = np.stack([np.ones_like(f), np.cos(f), np.sin(f), np.cos(2 * f), np.sin(2 * f)], 1); k = np.linalg.lstsq(A * np.sqrt(w)[:, None], h * np.sqrt(w), rcond=None)[0]
    f2 = np.arctan2(k[4], k[3]) / 2; r = h - A[:, :3] @ k[:3]; forca = np.hypot(k[3], k[4]); pts = []
    for g in (f2, f2 + np.pi):
        d = np.degrees(np.abs((f - g + np.pi) % (2 * np.pi) - np.pi)); nota = np.where(d < janela, r - 4e-4 * (d / janela) ** 2, -9); i = int(np.argmax(nota)); z = np.exp(-(np.linalg.norm(P - P[i], axis=1) / 7e-4) ** 2); pts.append((P * z[:, None]).sum(0) / z.sum())
    return np.array(pts), float(forca)


def reparte(P, n):
    """n pontos igualmente espacados no laco, e a fracao percorrida de cada ponto antigo e novo"""
    l = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1); s = np.r_[0, np.cumsum(l)]; t = np.arange(n) / n * s[-1]; Q = np.r_[P, P[:1]]
    return np.stack([np.interp(t, s, Q[:, d]) for d in range(3)], 1), s[:-1] / s[-1], t / s[-1]


def costura(na, nb, ta, tb):
    """triangulos entre dois lacos (a: perto da casca, b: o seguinte), com a face virada para fora. ta, tb = fracao percorrida, as duas comecando juntas"""
    F = []; i = j = 0
    while i < na or j < nb:
        x = ta[i + 1] if i + 1 < na else 1.; y = tb[j + 1] if j + 1 < nb else 1.
        if j >= nb or (i < na and x <= y): F.append((na * 0 + (i + 1) % na, i % na, na + j % nb)); i += 1
        else: F.append((i % na, na + j % nb, na + (j + 1) % nb)); j += 1
    return np.array(F)


def alisa_laco(X, voltas):
    for _ in range(voltas): X = .5 * X + .25 * (np.roll(X, 1, 0) + np.roll(X, -1, 0))
    return X


def para_dentro(P, p, a):
    """em cada ponto da beira, a direcao que entra na junta sem andar no sentido do giro"""
    c, e, L, w = laco(P); T = uni(np.roll(P, -1, 0) - np.roll(P, 1, 0)); g = np.cross(a, P - p); gl = np.linalg.norm(g, axis=1, keepdims=True); G = g / np.maximum(gl, 1e-9)
    N = np.cross(T, G); s = np.linalg.norm(N, axis=1, keepdims=True); C = c - P; N = N / np.maximum(s, 1e-6) * np.sign((N * C).sum(1, keepdims=True)); K = C - (C * T).sum(1, keepdims=True) * T
    k = np.clip((s - .25) / .5, 0, 1) * np.clip(gl / 1.2e-3, 0, 1); return uni(alisa_laco(uni(k * N + (1 - k) * uni(K)), 6))


def saia(P, p, a, lim, passo=7e-4, fundo=2.6e-4, margem=14., n=None, chao=3, dentro=None, puxa=0., larg=5e-3, sai=None):
    """pele presa na filha. P = beira da filha (sentido das faces dela); lim = (min, max) em graus. devolve V, F, UV (mm ao longo, mm para dentro), s = mm desde a beira"""
    c, e, L, _ = laco(P); n = n or max(10, int(round(L / passo))); Q, ta, tb = reparte(P, n); D = para_dentro(Q, p, a); v = np.cross(a, Q - p) @ e; k = np.clip(v / 6e-4, -1, 1); k = .5 + .5 * np.sin(k * np.pi / 2)
    A = np.radians(k * (max(lim[1], 0) + margem) - (1 - k) * (max(-lim[0], 0) + margem)); A = alisa_laco(A[:, None], 2)[:, 0]
    if dentro is not None:   # a pele para onde sairia do bicho: nunca fura a casca do vizinho
        x = np.linspace(0, 1, 33)[1:]; r0 = np.linalg.norm(np.cross(a, Q - p), axis=1); W0 = np.stack([gira(Q + D * fundo, p, a, -A * k) for k in x]); ok = dentro(W0.reshape(-1, 3)).reshape(len(x), n) | (r0 * np.abs(A) * x[:, None] < 5e-4)
        ate = np.where(ok.all(0), 1., x[np.argmin(ok, 0)] - x[0]); ate = np.minimum(ate, np.minimum(np.roll(ate, 1), np.roll(ate, -1))); ate = np.minimum(ate, alisa_laco(ate[:, None], 6)[:, 0]); A = A * ate
    r = np.linalg.norm(np.cross(a, Q - p), axis=1); arco = r * np.abs(A); K = max(chao, int(np.ceil(arco.max() / passo))); V = [P]; S = [np.zeros(len(P))]; f = list(np.linspace(0, 1, K + 1)[1:])   # a pele nasce na propria beira (sem degrau), estufa um pouco e so depois afunda
    fu = [fundo * np.maximum(np.clip(arco * x / 8e-4, 0, 1), x) for x in f]; es = np.array([puxa * np.sin(np.pi * np.clip(arco * x / larg, 0, 1)) for x in f])
    if puxa and dentro is not None:   # so estufa onde ha folga debaixo da casca do vizinho
        ok = np.array([dentro(gira(Q + D * (u_ - e_)[:, None], p, a, -A * x)) for x, u_, e_ in zip(f, fu, es)]).astype(float); ok = np.minimum(ok, np.minimum(np.roll(ok, 1, 1), np.roll(ok, -1, 1)))
        for _ in range(4): g_ = np.pad(ok, ((1, 1), (0, 0)), mode='edge'); ok = np.minimum(ok, (ok * 2 + np.roll(ok, 1, 1) + np.roll(ok, -1, 1) + g_[:-2] + g_[2:]) / 6)
        es = es * ok
    poe = np.array(fu) - es
    W = np.stack([gira(Q + D * u_[:, None], p, a, -A * x) for x, u_ in zip(f, poe)]); foge = np.zeros_like(W)
    if sai is not None:   # onde o giro faria a pele furar a casca da mae, ela recua so o que fura, na direcao da casca (empurrar mais do que isso amassava a membrana e abria furo)
        for _ in range(3):
            k = sai((W + foge).reshape(-1, 3)).reshape(W.shape)
            if not k.any(): break
            for _ in range(3):
                viz = [np.roll(k, 1, 1), np.roll(k, -1, 1), np.concatenate([k[:1], k[:-1]]), np.concatenate([k[1:], k[-1:]])]
                for v_ in viz: maior = np.linalg.norm(v_, axis=2) * .7 > np.linalg.norm(k, axis=2); k = np.where(maior[..., None], v_ * .7, k)
            foge = foge + k; t_ = np.linalg.norm(foge, axis=2, keepdims=True); foge = foge * np.minimum(1, 3e-3 / np.maximum(t_, 1e-9))
        foge[0] *= .5
    for x, w_ in zip(f, W + foge): V.append(w_); S.append(arco * x + 1e-5)
    F = [costura(len(P), n, ta, tb)]; b = len(P); i = np.arange(n); m = (i + 1) % n
    for j in range(len(f) - 1): F.append(np.r_[np.stack([b + m, b + i, b + n + i], 1), np.stack([b + m, b + n + i, b + n + m], 1)]); b += n
    X = np.concatenate(V); S = np.concatenate(S); t = tampa(X[b:b + n]); F.append(t[:, ::-1] + b); u = np.concatenate([ta * L] + [tb * L] * len(f))
    return X, np.concatenate(F), np.stack([u, S], 1) * 1000, S


def bola(P, p, e, ang=62., passo=8e-4, fundo=3e-4, n=None):
    """pele de junta que gira para todo lado: da beira da filha, segue uma calota em volta do pivo para dentro da mae"""
    c, _, L, _ = laco(P); n = n or max(10, int(round(L / passo))); Q, ta, tb = reparte(P, n); r = Q - p; R = np.linalg.norm(r, axis=1); b = uni(np.cross(r, -e)); dentro = uni(-(r - (r @ e)[:, None] * e)); K = max(3, int(np.ceil(R.max() * np.radians(ang) / passo))); V = [P]; S = [np.zeros(len(P))]
    f = [0.] + list(np.linspace(0, 1, K + 1)[1:]); R2 = alisa_laco(R[:, None], 8)[:, 0]
    for x in f:
        t = np.radians(ang) * x; c_, s_ = np.cos(t), np.sin(t); g = r * c_ + np.cross(b, r) * s_; V.append(p + uni(g) * ((1 - x) * R + x * R2)[:, None] + dentro * fundo); S.append(R * t + 1e-5)
    F = [costura(len(P), n, ta, tb)]; b0 = len(P); i = np.arange(n); m = (i + 1) % n
    for j in range(len(f) - 1): F.append(np.r_[np.stack([b0 + m, b0 + i, b0 + n + i], 1), np.stack([b0 + m, b0 + n + i, b0 + n + m], 1)]); b0 += n
    X = np.concatenate(V); S = np.concatenate(S); F.append(tampa(X[b0:b0 + n])[:, ::-1] + b0); u = np.concatenate([ta * L] + [tb * L] * len(f)); return X, np.concatenate(F), np.stack([u, S], 1) * 1000, S


def esfera(P, p, e, R0=None, passo=8e-4, fundo=3e-4, n=None, mistura=35., polo=9., dentro=None):
    """pele de junta que gira e torce: da beira da filha, fecha uma bola em volta do pivo, do lado da mae (o polo fica em -e). A bola escorrega nela mesma em qualquer giro"""
    c, _, L, _ = laco(P); n = n or max(12, int(round(L / passo))); Q, ta, tb = reparte(P, n); r = Q - p; R = np.linalg.norm(r, axis=1); a = -uni(e); u = r / R[:, None]; w = uni(u - (u @ a)[:, None] * a); th = np.arccos(np.clip(u @ a, -1, 1))
    w = uni(alisa_laco(w, 4)); R0 = R0 or float(R.mean()); fim = np.minimum(np.radians(polo), th * .5); K = max(4, int(np.ceil(R0 * th.max() / passo))); V = [P]; S = [np.zeros(len(P))]; f = list(np.linspace(0, 1, K + 1)[1:])
    for x in f:
        t = th * (1 - x) + fim * x; q = np.clip((th - t) / np.radians(mistura), 0, 1); q = q * q * (3 - 2 * q); raio = (R + (R0 - R) * q) - fundo * np.clip(R * (th - t) / 8e-4, 0, 1); g = w * np.sin(t)[:, None] + a * np.cos(t)[:, None]
        if dentro is not None and x > 0:
            e_ = np.ones(n)
            for k in (.92, .84, .76, .68, .6, .52): fora = ~dentro(p + (raio * e_)[:, None] * g); e_[fora] = k
            for _ in range(4): e_ = np.minimum(e_, .5 * e_ + .25 * (np.roll(e_, 1) + np.roll(e_, -1)))
            raio = raio * e_
        V.append(p + raio[:, None] * g); S.append(raio * (th - t) + 1e-5)
    F = [costura(len(P), n, ta, tb)]; b0 = len(P); i = np.arange(n); m = (i + 1) % n
    for j in range(len(f) - 1): F.append(np.r_[np.stack([b0 + m, b0 + i, b0 + n + i], 1), np.stack([b0 + m, b0 + n + i, b0 + n + m], 1)]); b0 += n
    X = np.concatenate(V); S = np.concatenate(S); F.append(tampa(X[b0:b0 + n])[:, ::-1] + b0); u = np.concatenate([ta * L] + [tb * L] * len(f)); return X, np.concatenate(F), np.stack([u, S], 1) * 1000, S


def copo(P, N, aneis=((1.3e-4, 0.), (2.2e-4, 6e-4), (5e-4, 1.3e-3)), passo=8e-4, n=None, fecha=True, labio=None):
    """parede de dentro da peca mae, atras da beira. P = beira da mae no sentido das faces dela; N = normal da casca em cada ponto. devolve V, F, indice do ponto da beira de onde sai cada ponto"""
    c, e, L, _ = laco(P); T = uni(np.roll(P, -1, 0) - np.roll(P, 1, 0)); N = uni(alisa_laco(N, 4)); G = uni(alisa_laco(uni(np.cross(N, T)), 6)); n = n or max(8, int(round(L / passo))); _, ta, tb = reparte(P, n); pega = np.clip(np.searchsorted(ta, tb, 'right') - 1, 0, len(P) - 1)
    V = [P]; I = [np.arange(len(P))]
    if labio is not None:   # labio mole: a beira da mae cresce ate quase encostar na pele da filha, que escorrega por ela em qualquer giro
        for b_, desce in ((1., 0.), (.95, 5e-4)): V.append((P + labio * b_ + G * desce)[pega]); I.append(pega)
        aneis = aneis[1:]
    for esp, desce in aneis: V.append(reparte(P - N * esp + G * desce, n)[0]); I.append(pega)
    F = [costura(len(P), n, ta, tb)]; b = len(P); i = np.arange(n); m = (i + 1) % n
    for _ in range(len(V) - 2): F.append(np.r_[np.stack([b + m, b + i, b + n + i], 1), np.stack([b + m, b + n + i, b + n + m], 1)]); b += n
    X = np.concatenate(V)
    if fecha: F.append(tampa(X[b:b + n])[:, ::-1] + b)
    return X, np.concatenate(F), np.concatenate(I)


def tampa(P):
    """triangulos de area minima que fecham o laco, so com os pontos dele, no sentido do laco"""
    n = len(P)
    if n < 3: return np.zeros((0, 3), int)
    if n == 3: return np.array([[0, 1, 2]])
    W = np.zeros((n, n)); K = np.zeros((n, n), int)
    for g in range(2, n):
        i = np.arange(n - g); m = i[:, None] + np.arange(1, g)[None]; k = (i + g)[:, None]; a, b, c = P[i][:, None], P[m], P[i + g][:, None]
        ar = np.linalg.norm(np.cross(b - a, c - a), axis=2); per = np.linalg.norm(b - a, axis=2) + np.linalg.norm(c - b, axis=2); z = W[i[:, None], m] + W[m, k] + ar + 2e-5 * per; q = np.argmin(z, 1); W[i, i + g] = z[np.arange(len(i)), q]; K[i, i + g] = m[np.arange(len(i)), q]
    F = []; pilha = [(0, n - 1)]
    while pilha:
        i, k = pilha.pop()
        if k - i < 2: continue
        m = int(K[i, k]); F.append((i, m, k)); pilha += [(i, m), (m, k)]
    return np.array(F)


def ordena_normais(V, F):
    c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3):
        for d in range(3): N[:, d] += np.bincount(F[:, k], c[:, d], len(V))
    return uni(N)
