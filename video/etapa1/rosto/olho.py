"""olho.py: haste com a pele do escaneamento e córnea própria. mm, eixo do arquivo.
Coordenada da haste: v = altura pelo eixo (mm), fi = volta (0 = frente); a ponta é meia bola."""
from fixo import *
from forma2 import *
from boca import sem_brilho, relevo_da_foto, tinta, solta, LUM
# beira da córnea lida no olho desenrolado: (fi, v)
BEIRA = {'E': [(-180, 10.8), (-160, 10.9), (-148, 11.2), (-141, 12.2), (-137, 13.4), (-133, 15.2), (-66, 15.2), (-61, 13.2), (-56, 12.0), (-45, 10.6), (-30, 9.4), (-15, 8.55), (0, 8.0), (15, 7.65), (30, 7.5), (42, 7.9), (55, 8.8), (70, 9.6), (90, 10.25), (120, 10.7), (150, 10.8), (180, 10.8)],
         'D': [(-180, 10.9), (-150, 11.0), (-120, 11.0), (-100, 10.9), (-85, 10.45), (-70, 9.8), (-55, 9.0), (-43, 8.2), (-32, 7.7), (-18, 8.2), (0, 8.85), (15, 9.4), (30, 10.0), (45, 10.9), (57, 12.0), (62, 13.3), (66, 15.2), (128, 15.2), (131, 13.6), (135, 12.3), (142, 11.5), (152, 11.0), (180, 10.9)]}
DEITA = {'E': np.array([.9975, .062, -.030]), 'D': np.array([-.9975, .062, -.030])}
RP = 2.6; V0 = -2.4; PXO = 44

def eixo_do_olho(l):
    A, B = OLHO[l]['base'] * U, OLHO[l]['ponta'] * U; L = np.linalg.norm(B - A); a = (B - A) / L; e1 = np.array([0, -1., 0]); e1 -= a * (a @ e1); e1 /= np.linalg.norm(e1); return A, a, L, e1, np.cross(a, e1)

def raios_da_haste(l, v, fi):
    """origem e direção do raio que sai do eixo na altura v e volta fi (radianos)"""
    A, a, L, e1, e2 = eixo_do_olho(l); th = np.clip((v - (L - RP)) / RP, 0, np.pi / 2); O = A + a * np.minimum(v, L - RP)[..., None]; d = np.cos(fi)[..., None] * e1 + np.sin(fi)[..., None] * e2; return O, d * np.cos(th)[..., None] + a * np.sin(th)[..., None]

def enche(X, tem, voltas=400):
    """completa buracos de um mapa que dá a volta no eixo 1"""
    X = np.where(tem, X, 0.) if X.ndim == 2 else np.where(tem[..., None], X, 0.); w = tem.astype(float); Y, W = X.copy(), w.copy()
    for s in (1, 2, 4, 8, 16, 32, 64):
        g = lambda q: nd.gaussian_filter(q, (s, s) + ((0,) if q.ndim == 3 else ()), mode=('nearest', 'wrap') + (('nearest',) if q.ndim == 3 else ())); gx, gw = g(X), g(w); f = (W < 1e-3) & (gw > 1e-3); Y[f] = gx[f] / (gw[f] if X.ndim == 2 else gw[f][:, None]); W[f] = 1
    return Y

def ico(n):
    f = (1 + 5 ** .5) / 2; V = np.array([(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)], float); F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]); V /= np.linalg.norm(V[0])
    for _ in range(n):
        e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); u, i = np.unique(np.sort(e, 1), axis=0, return_inverse=True); i = i.reshape(3, -1) + len(V); m = V[u].sum(1); V = np.concatenate([V, m / np.linalg.norm(m, axis=1, keepdims=True)]); a, b, c = F.T; x, y, z = i; F = np.concatenate([np.stack(t, 1) for t in ((a, x, z), (b, y, x), (c, z, y), (x, y, z))])
    return V, F

def constroi_olho(l, ft, rng):
    """devolve partes da peça (pele, córnea, fios), a foto da haste (alt, larg, 3 linear) e as medidas"""
    A, a, L, e1, e2 = eixo_do_olho(l); vt = L + RP * (np.pi / 2 - 1); nf = 768; nv = int((vt - V0) * PXO); v = V0 + (np.arange(nv) + .5) / PXO; fi = (np.arange(nf) + .5) / nf * 2 * np.pi - np.pi; VV, FI = np.meshgrid(v, fi, indexing='ij')
    O, D = raios_da_haste(l, VV, FI); f, q = ft.raio(O.reshape(-1, 3), D.reshape(-1, 3), 9); r = np.where(f >= 0, np.linalg.norm(q - O.reshape(-1, 3), axis=1), 0).reshape(nv, nf); C = ft.cor(f, q).reshape(nv, nf, 3); bom = (f >= 0).reshape(nv, nf) & (r < 3.55) & (r > .8) & (VV > .2); bom = nd.binary_erosion(bom, iterations=6); print('OLHO', l, 'foto', C.shape, 'com foto', round(float(bom.mean()), 3), 'vt', round(vt, 2))
    # raio liso
    R_ = enche(r, bom); R_ = nd.gaussian_filter(R_, (.30 * PXO, nf * 7 / 360), mode=('nearest', 'wrap')); nominal = 2.45; k = suave(VV, .2, 2.6); R_ = R_ * k + nominal * (1 - k); baixo = VV < 0; R_ = np.where(baixo, nominal * np.sqrt(np.maximum(1 - (VV / (V0 - .02)) ** 2, .0004)), R_)
    # na ponta todos os raios se encontram: iguala perto do polo
    k = suave(VV, vt - 1.3, vt); R_ = R_ * (1 - k) + R_[nv - int(1.3 * PXO)].mean() * k
    # distância até a beira da córnea, com sinal (positivo dentro), no espaço
    bf, bv = np.array(BEIRA[l], float).T; vb = nd.gaussian_filter1d(np.interp(np.degrees(fi), bf, bv), 17, mode='wrap'); dentro = VV > np.minimum(vb, 15.05)[None]; P = O + D * R_[..., None]; borda = dentro ^ nd.binary_erosion(dentro, border_value=1); from scipy.spatial import cKDTree
    pb = P[borda & (VV > 6)]; b = cKDTree(pb[::3]).query(P[::4, ::4].reshape(-1, 3))[0].reshape(P[::4, ::4].shape[:2]); b = nd.zoom(b, (nv / b.shape[0], nf / b.shape[1]), order=1); b = np.where(dentro, b, -b); b = nd.gaussian_filter(b, 9, mode=('nearest', 'wrap'))
    # foto da pele: some com o brilho preso e com a córnea escaneada
    C = enche(C, bom & (b < -.18)); C = sem_brilho(C, .42, PXO, .42); h = relevo_da_foto(C, PXO); aro = np.exp(-((b + .30) / .17) ** 2)[..., None]; C = C * (1 - .55 * aro) + .55 * aro * np.array([.30, .125, .045]); esc = suave(b, -.20, -.02)[..., None]; C = C * (1 - .93 * esc) + .93 * esc * np.array([.016, .010, .007]); pe = (1 - suave(VV, .5, 3.1))[..., None]; vq = VV + .16 * np.sin(FI * 2 + .7) + .09 * np.sin(FI * 5 + VV * 1.9) + .10 * np.sin(VV * 2.3); ru = np.sin(vq * 2 * np.pi / .62) * (.55 + .45 * np.sin(FI * 3 + VV * 1.3)) + .5 * np.sin(vq * 2 * np.pi / .27 + 2 * np.sin(FI * 4)) * np.clip(np.sin(FI * 2 - VV), 0, 1); C = C * (1 - .92 * pe) + .92 * pe * np.array([.108, .050, .026]) * (1 + .12 * ru + .28 * np.sin(FI * 2 + VV))[..., None].clip(.4, 1.6)   # pé da haste: pele mole com ruga
    # pele: grade (v, fi) mais grossa
    gv = np.r_[np.linspace(0, nv - 1, 230)].astype(int); gf = np.arange(0, nf, 4); rs = (R_ + .05 * np.exp(-((b + .22) / .13) ** 2) - .55 * suave(b, -.03, .40) + .028 * h + .026 * ru * pe[..., 0])[np.ix_(gv, gf)]; P = O[np.ix_(gv, gf)] + D[np.ix_(gv, gf)] * rs[..., None]; m, n = rs.shape; V = np.concatenate([P.reshape(-1, 3), (A + a * (V0 - .01))[None], P[-1].mean(0)[None]]); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); k = (j + 1) % n; Q = np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], -1).reshape(-1, 4); F = triang(Q); cn = np.stack([gf[j], np.where(k == 0, nf, gf[k]), np.where(k == 0, nf, gf[k]), gf[j]], -1).reshape(-1, 4) + .5; cv = np.stack([gv[i], gv[i], gv[i + 1], gv[i + 1]], -1).reshape(-1, 4) + .5; uq = np.stack([cn / nf, cv / nv], -1); uv = np.concatenate([uq[:, [0, 1, 2]], uq[:, [0, 2, 3]]])
    j = np.arange(n); k = (j + 1) % n; F = np.concatenate([F, np.stack([np.full(n, m * n), k, j], 1), np.stack([np.full(n, m * n + 1), (m - 1) * n + j, (m - 1) * n + k], 1)]); uv = np.concatenate([uv, np.full((n, 3, 2), .002), np.full((n, 3, 2), .998)]); pele = dict(V=V, F=F, uvf=uv, mat=0)
    # córnea: bola facetada em volta do bulbo, só onde é córnea
    from mathutils.bvhtree import BVHTree
    ps = O[::4, ::4] + D[::4, ::4] * R_[::4, ::4, None]; m, n = ps.shape[:2]; i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); k = (j + 1) % n; Qs = np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], -1).reshape(-1, 4); bico = [[(m - 1) * n + e, (m - 1) * n + (e + 1) % n, m * n] for e in range(n)]; tr = BVHTree.FromPolygons(ps.reshape(-1, 3).tolist() + [ps[-1].mean(0).tolist()], Qs.tolist() + bico); Ce = A + a * 11.3; dv, Fi = ico(6); p = np.zeros_like(dv); ok = np.zeros(len(dv), bool)
    for t, d in enumerate(dv.tolist()):
        x = tr.ray_cast(Ce.tolist(), d, 9)
        if x[0] is not None: p[t] = x[0]; ok[t] = True
    bb = np.full(len(dv), -9.); dd, ii = cKDTree(ps.reshape(-1, 3)).query(p[ok], 4); w = 1 / np.maximum(dd, 1e-4); bb[ok] = (b[::4, ::4].reshape(-1)[ii] * w).sum(1) / w.sum(1); rc = np.linalg.norm(p - Ce, axis=1); Ai = vizinhos(len(dv), Fi); rc = np.where(ok, rc, rc[ok].mean()); rc = alisa(Ai, rc, 14, .6); bb = alisa(Ai, bb, 2, .5); rc = rc + .34 * (1 - np.exp(-np.maximum(bb, 0) / .9)) - .03 - .55 * suave(-bb, 0, .45); fica = (bb[Fi] > -.42).all(1); Vc, Fc, us = compacta(Ce + dv * rc[:, None], Fi[fica])
    # eixo da córnea e coordenada plana das facetas (mesma área em toda parte), em mm
    cc = (dv[us] * np.clip(bb[us], 0, 1)[:, None]).sum(0); frente_ = -np.array([0, 1., 0]); cc = cc / np.linalg.norm(cc) * .5 + frente_ * .7; cc /= np.linalg.norm(cc); u1 = np.cross([0, 0, 1.], cc); u1 /= np.linalg.norm(u1); u2 = np.cross(cc, u1); z = dv[us] @ cc; s_ = np.sqrt(2 / np.maximum(1 + z, .02)); pl = np.stack([dv[us] @ u1, dv[us] @ u2], 1) * s_[:, None] * 3.1; cor = dict(V=Vc, F=Fc, uv=pl, mat=1, beira=bb[us])
    # poucos pelinhos na língua de pele e no pé da haste
    fs = []; sg = 1 if l == 'E' else -1
    for n_, (fa, fb), (va, vb_), cp in ((7, (-95, -62), (12.4, 15), (.35, .75)), (5, (-120, -75), (9., 12), (.22, .45))):
        fx = np.radians(rng.uniform(fa, fb, n_)) * sg; vx = rng.uniform(va, vb_, n_); o, d = raios_da_haste(l, vx, fx); i = ((vx - V0) * PXO).astype(int).clip(0, nv - 1); j = ((fx + np.pi) / (2 * np.pi) * nf).astype(int) % nf; fs.append(solta(o + d * (R_[i, j] - .02)[:, None], None, d + .9 * a + .2 * rng.standard_normal((n_, 3)), rng.uniform(*cp, n_), rng.uniform(.010, .015, n_), .3 * a + .08 * rng.standard_normal((n_, 3)), tinta(n_, 'castanho', rng), rng))
    # volume que o olho ocupa, para abrir o soquete na medida
    gv, gf = np.linspace(0, nv - 1, 90).astype(int), np.arange(0, nf, 8); ro = (R_ + .34 * suave(b, 0, 1.))[np.ix_(gv, gf)]; Po = O[np.ix_(gv, gf)] + D[np.ix_(gv, gf)] * ro[..., None]; m, n = ro.shape; i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); k = (j + 1) % n; Fo = triang(np.stack([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j], -1).reshape(-1, 4)); j = np.arange(n); k = (j + 1) % n; oco = dict(V=np.concatenate([Po.reshape(-1, 3), Po[0].mean(0)[None], Po[-1].mean(0)[None]]), F=np.concatenate([Fo, np.stack([np.full(n, m * n), k, j], 1), np.stack([np.full(n, m * n + 1), (m - 1) * n + j, (m - 1) * n + k], 1)]))
    la = DEITA[l]; n1 = np.cross(a, la); ang = math.degrees(math.asin(np.linalg.norm(n1))); ang = ang if a @ la > 0 else 180 - ang; n1 /= np.linalg.norm(n1)
    med = dict(pivo=A, eixos=[n1, a * sg], limites=[[-18, round(ang + 4)], [-45, 45]], deita=ang, centro=Ce, cornea=cc, oco=oco, eixo_haste=a); return [pele, cor] + [dict(f, mat=2) for f in fs], C.astype(np.float32), med
