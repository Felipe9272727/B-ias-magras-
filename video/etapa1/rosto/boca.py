"""boca.py: terceiros maxilípedes (portinhas com placa, crista, pelo e palpo), em mm no eixo do arquivo."""
from fixo import *
from forma2 import *
PX = 40; XZ0 = np.array([-.58, -.07]) * U; XZ1 = np.array([.62, 1.07]) * U; WH = np.ceil((XZ1 - XZ0) * PX).astype(int)
LUM = np.array([.2126, .7152, .0722])

def mapa_frente(ft):
    """foto de frente da boca, tirada do próprio escaneamento sem as folhas rasgadas. linha 0 = z mais baixo"""
    x = XZ0[0] + (np.arange(WH[0]) + .5) / PX; z = XZ0[1] + (np.arange(WH[1]) + .5) / PX; X, Z = np.meshgrid(x, z); O = np.stack([X, np.full_like(X, -62.), Z], -1).reshape(-1, 3); f, L = ft.raio(O, np.array([0, 1., 0]), 60); return ft.cor(f, L).reshape(WH[1], WH[0], 3).astype(np.float32), (f >= 0).reshape(WH[1], WH[0]), L[:, 1].reshape(WH[1], WH[0])

def sem_brilho(C, raio_mm=.34, px=PX, teto=.36):
    """tira o brilho de estúdio preso na foto: ponto muito mais claro que a vizinhança cai para perto dela; creme estourado volta para cor de casca"""
    L = C @ LUM; k = 4; h, l = (L.shape[0] // k) * k, (L.shape[1] // k) * k; b = L[:h, :l].reshape(h // k, k, l // k, k).mean((1, 3)); r = max(1, int(round(raio_mm * px / k))); m = nd.percentile_filter(b, 42, size=2 * r + 1); m = nd.gaussian_filter(m, 1.); m = nd.zoom(m, (L.shape[0] / m.shape[0], L.shape[1] / m.shape[1]), order=1); x = L / (1.45 * m + .010); C = C * np.where(x > 1, (1 + .33 * (x - 1)) / np.maximum(x, 1e-6), 1)[..., None]
    L = C @ LUM; return C * (np.where(L > teto, teto + (L - teto) * .42, L) / np.maximum(L, 1e-5))[..., None]

def relevo_da_foto(C, px=PX):
    """altura relativa: o que é mais claro que a volta está mais alto (grânulo), de 0,03 a 0,3 mm"""
    g = np.log(C @ LUM + .02); return np.clip(nd.gaussian_filter(g, .03 * px) - nd.gaussian_filter(g, .27 * px), -.7, .75)

def na_foto(M, P2, px=PX):
    return nd.map_coordinates(M, [(P2[:, 1] - XZ0[1]) * px - .5, (P2[:, 0] - XZ0[0]) * px - .5], order=1, mode='nearest')

def uv_foto(P2): return (P2 - XZ0) * PX / WH

def perto_da_linha(P, L): return cKDTree(L).query(P)[0]

COR = dict(preto=(.010, .0075, .006), escuro=(.022, .013, .008), pardo=(.075, .038, .016), castanho=(.150, .075, .028), ouro=(.330, .185, .070))
def tinta(n, nome, rng, varia=.3): return np.array(COR[nome]) * (1 + varia * rng.standard_normal((n, 1))).clip(.35, 1.9)

def solta(P, lugar, D, comp, raio, curva, cor, rng, aneis=6, lados=4):
    """fios com a cor guardada por ponto"""
    f = fios(P, D, comp, raio, curva, rng, aneis, lados); f['cor'] = np.repeat(cor, aneis * lados, 0) * (1 + .9 * f['s'][:, None]); return f

def no_contorno(c, n, rng, filtro=None):
    """raízes no contorno c com a normal para fora"""
    c = horario(c); t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); N = np.stack([t[:, 1], -t[:, 0]], 1); i = np.arange(len(c)); i = i if filtro is None else i[filtro(c, N)]; i = rng.choice(i, n); return c[i] + N[i] * rng.normal(0, .04, (n, 1)), N[i]

def mandibula_de_pelo(Y, fora_de, s, rng):
    return None

def constroi(lado, Y, foto_h, rng):
    """as duas peças de um lado: portinha e palpo. Y = profundidade da frente do volume limpo. devolve partes (dicionários) e medidas"""
    sx = -1 if lado == 'D' else 1; fora = np.array([sx, 0, 0.]); dentro = -fora; frente_ = np.array([0, -1., 0]); cima = np.array([0, 0, 1.])
    C = {k: K.curva(getattr(K, k)[lado], .085 / U) * U for k in ('mero', 'barra', 'folha', 'carpo', 'dedo', 'chapa')}; Ln = {k: K.curva(getattr(K, k)[lado], .1 / U, False) * U for k in ('crista1', 'crista2', 'sulco')}
    am, ab, af = Ajuste(Y, [C['mero']], .7, 3), Ajuste(Y, [C['barra']], .35, 2), Ajuste(Y, [C['folha']], .5, 2); at = Ajuste(Y, [C['mero'], C['barra'], C['folha']], .4, 4); ac = Ajuste(Y, [C['carpo']], .5, 2); print('AJUSTE', lado, {k: (v.n, round(v.erro, 3)) for k, v in dict(mero=am, barra=ab, folha=af, tudo=at, carpo=ac).items()})
    H_ = lambda amp: (lambda P2: amp * na_foto(foto_h, P2))
    def topo_mero(P):
        g = lambda k, w: np.exp(-(perto_da_linha(P, Ln[k]) / w) ** 2); return am(P) - .30 * g('crista1', .62) - .26 * g('crista2', .66) + .26 * g('sulco', .42)
    def topo_folha(P): return af(P)
    mero = chapa(C['mero'], topo_mero, .48, 1.45, .105, rng, H_(.105)); barra = chapa(C['barra'], lambda P: ab(P) - .05, .46, 1.3, .10, rng, H_(.06)); folha = chapa(C['folha'], topo_folha, .42, 1.25, .12, rng, H_(.09)); base_ = chapa(C['chapa'], lambda P: at(P) + .80, .5, 1.15, .2, rng, H_(.05))
    meio = lambda P: ac(P) + 1.05; carpo = almofada(C['carpo'], meio, 1.12, 1.15, .11, rng, H_(.085), larg=2.0); jD = C['dedo'].mean(0)
    if lado == 'D': md = Ajuste(Y, [C['dedo']], .22, 1); dedo = almofada(C['dedo'], lambda P: md(P) + .62, .68, .7, .09, rng, H_(.04))
    else:   # espelho de verdade do lado D, lendo a foto do lado D
        Dc = K.curva(K.dedo['D'], .085 / U) * U; md = Ajuste(Y, [Dc], .22, 1); acD = Ajuste(Y, [K.curva(K.carpo['D'], .085 / U) * U], .5, 2); j = np.array([[-.118, .93]]) * U; jE = np.array([[.118, .925]]) * U; de = float(ac(jE)[0] - acD(j)[0]); vira_ = lambda P: np.stack([2 * K.MEIO * U - P[:, 0], P[:, 1]], 1); dedo = almofada(C['dedo'], lambda P: md(vira_(P)) + de + .62, .68, .7, .09, rng, lambda P2: .04 * na_foto(foto_h, vira_(P2))); dedo['P2'] = vira_(dedo['P2'])
    # o carpo encosta no mero por baixo e o dedo nasce de dentro do carpo
    porta = [dict(p, mat=0) for p in (mero, barra, folha)] + [dict(base_, mat=1)]; palpo = [dict(carpo, mat=0), dict(dedo, mat=0)]
    # ---------- pelos da portinha
    kd = {k: cKDTree(C[k]) for k in ('mero', 'barra', 'folha')}; n = 9000; c = C['chapa']; P = rng.uniform(c.min(0) - .3, c.max(0) + .3, (n, 2)); ok = em_poligono(P, c)
    for k in kd: ok &= ~(em_poligono(P, C[k]) & (kd[k].query(P)[0] > .06))
    P = P[ok]; P = P[:2600]; n = len(P); db = cKDTree(c).query(P)[0]; r = np.clip(.5 - db, 0, .5); y = at(P) + .80 + .5 - np.sqrt(.25 - r ** 2) + .02; baixo = P[:, 1] / U < .42; fl = np.where(baixo[:, None], .35 * dentro - .9 * cima, .62 * dentro - .62 * cima); D = .85 * frente_ + .42 * fl + .30 * rng.standard_normal((n, 3)); pel = solta(np.stack([P[:, 0], y, P[:, 1]], 1), None, D, rng.uniform(.62, 1.12, n), rng.uniform(.018, .028, n), .45 * fl + .28 * rng.standard_normal((n, 3)), tinta(n, 'escuro', rng, .45), rng)
    F_ = [pel]
    def beira(k, topo, n, cor, comp, filtro=None, f=.55, desce=.28, peso=1., espalha=.28, rr=(.014, .022), cai=.25):
        q, N = no_contorno(C[k], n, rng, filtro); N3 = np.stack([N[:, 0], 0 * N[:, 0], N[:, 1]], 1); d = peso * N3 + f * frente_ + espalha * rng.standard_normal((n, 3)); raiz = np.stack([q[:, 0], topo(q) + desce + rng.uniform(-.08, .12, n), q[:, 1]], 1) - N3 * .05; F_.append(solta(raiz, None, d, rng.uniform(*comp, n), rng.uniform(*rr, n), -cai * cima * rng.uniform(.3, 1., (n, 1)) + .16 * rng.standard_normal((n, 3)), tinta(n, cor, rng), rng))
    zm = C['mero'][:, 1].min(); beira('mero', topo_mero, 130, 'castanho', (.7, 1.35), lambda c, N: c[:, 1] < zm + 1.1, .7, .25, 1., .35); beira('mero', topo_mero, 150, 'pardo', (.35, .6), lambda c, N: (N @ np.array([-sx, -.6]) > .8), .55, .30)
    beira('mero', topo_mero, 70, 'castanho', (.5, .9), lambda c, N: N[:, 0] * sx > .75, .9, .42, .6); beira('barra', lambda q: ab(q), 420, 'pardo', (.32, .62), None, .75, .34); beira('folha', topo_folha, 420, 'pardo', (.35, .70), None, .7, .30)
    # cerdas finas e claras que passam da crista do mero, poucas e compridas
    q, t = na_linha(Ln['crista2'], 26, rng, .12); F_.append(solta(np.stack([q[:, 0], topo_mero(q) + .05, q[:, 1]], 1), None, .9 * frente_ + .35 * fora + .3 * rng.standard_normal((26, 3)), rng.uniform(.45, .85, 26), .012, -.3 * cima + .15 * rng.standard_normal((26, 3)), tinta(26, 'castanho', rng), rng))
    porta += [dict(f, mat=2) for f in F_]; F_ = []
    def beirac(n, cor, comp, filtro, f, fundo_, rr, espalha=.3, cai=.15):
        q, N = no_contorno(C['carpo'], n, rng, filtro); N3 = np.stack([N[:, 0], 0 * N[:, 0], N[:, 1]], 1); raiz = np.stack([q[:, 0], meio(q) + rng.uniform(*fundo_, n), q[:, 1]], 1) - N3 * .18; F_.append(solta(raiz, None, N3 + f * frente_ + espalha * rng.standard_normal((n, 3)), rng.uniform(*comp, n), rng.uniform(*rr, n), -cai * cima + .2 * rng.standard_normal((n, 3)), tinta(n, cor, rng, .4), rng))
    beirac(1100, 'preto', (.7, 1.35), lambda c, N: (N @ np.array([sx * .55, 1.]) > .25), .35, (-.55, .9), (.018, .027)); beirac(120, 'castanho', (.35, .7), lambda c, N: N[:, 1] < -.2, .5, (-.3, .4), (.012, .018))
    pt = C['dedo'][np.argmin(C['dedo'][:, 1])]; n = 30; yp = float((md(np.array([[2 * K.MEIO * U - pt[0], pt[1]]])) + de if lado == 'E' else md(pt[None]))[0]) + .62; raiz = np.array([pt[0], yp, pt[1]]) + np.stack([rng.uniform(0, .55, n) * sx * .5, rng.uniform(-.25, .25, n), rng.uniform(.05, .75, n)], 1); F_.append(solta(raiz, None, -cima + .35 * dentro + .35 * frente_ + .28 * rng.standard_normal((n, 3)), rng.uniform(1.1, 1.9, n), rng.uniform(.013, .019, n), .25 * dentro + .12 * rng.standard_normal((n, 3)), tinta(n, 'ouro', rng), rng, 8))
    palpo += [dict(f, mat=2) for f in F_]
    # ---------- dobradiça: reta que acompanha a beira de fora, um pouco atrás da placa
    z0, z1 = .20 * U, .80 * U; x0, x1 = ((-.385, -.452) if lado == 'D' else (.419, .487)); p0 = np.array([x0 * U, 0, z0]); p1 = np.array([x1 * U, 0, z1]); p0[1] = at(p0[None, [0, 2]])[0] + 1.3; p1[1] = am(p1[None, [0, 2]])[0] + 1.3; e1 = (p1 - p0) / np.linalg.norm(p1 - p0) * sx; pj = np.array([(-.288 if lado == 'D' else .322) * U, 0, (.838 if lado == 'D' else .846) * U]); pj[1] = meio(pj[None, [0, 2]])[0]
    med = dict(pivo=p0 + (p1 - p0) * .08, eixos=[e1, np.array([1., 0, 0])], limites=[[-3, 48], [-4, 24]], palpo=dict(pivo=pj, eixos=[np.array([0, sx * 1., 0]), np.array([1., 0, 0])], limites=[[-22, 30], [-10, 35]]), topo=at, carpo=ac, C=C); return porta, palpo, med

def abre_lugar(s, n, med, Y):
    """abre no volume parado o lugar das portinhas: mapa de profundidade liso (até onde a frente recua), com o miolo do meio arredondado"""
    ex = eixos(n); xs, zs = ex[0], ex[2]; G = np.stack(np.meshgrid(xs, zs, indexing='ij'), -1).reshape(-1, 2); forma = (len(xs), len(zs)); ate = np.full(forma, -99.); Y0 = np.where(np.isfinite(Y), Y, 99.)
    for lado, m in med.items():
        C = m['C']; sx = -1 if lado == 'D' else 1; d = np.minimum.reduce([distancia(C[k], xs, zs) for k in ('mero', 'chapa', 'folha', 'barra')]); q = np.stack([G[:, 0].clip(C['chapa'][:, 0].min() - .3, C['chapa'][:, 0].max() + .3), G[:, 1].clip(C['chapa'][:, 1].min() - .3, C['mero'][:, 1].max() + .3)], 1); yf = m['topo'](q).reshape(forma)
        fundo_ = yf + 2.15 + 1.9 * suave(-d, .1, 2.6); ate = np.where(d < .25, np.maximum(ate, fundo_), ate)
        meio_ = ((G[:, 0] - K.MEIO * U) * sx < 9.5).reshape(forma) & (G[:, 1].reshape(forma) < .93 * U) & (G[:, 1].reshape(forma) > .08 * U); k = np.clip(1 - d / 1.5, 0, 1); borda = Y0 + 2.0 * k ** 2; ate = np.where(meio_ & (d >= .25) & (d < 1.5) & (Y0 < 90), np.maximum(ate, borda), ate)
        dc = np.minimum(distancia(C['carpo'], xs, zs) - .2 - .8 * suave(G[:, 1].reshape(forma), .93 * U, .98 * U), distancia(C['dedo'], xs, zs) - .45); q = np.stack([G[:, 0].clip(C['carpo'][:, 0].min() - 1, C['carpo'][:, 0].max() + 1), G[:, 1].clip(C['carpo'][:, 1].min() - 1, C['carpo'][:, 1].max() + 1)], 1); yc = m['carpo'](q).reshape(forma); ate = np.where(dc < 0, np.maximum(ate, yc + 2.5 + .5 * suave(-dc, 0, 1.2)), ate)
    tem = ate > -90; w = nd.gaussian_filter(tem.astype(float), 1.1); liso = nd.gaussian_filter(np.where(tem, ate, 0.), 1.1) / np.maximum(w, 1e-3); ate = np.where(tem, liso, -99.); b = (slice(None), slice(None), slice(None)); corte = (ex[1][None, :, None] - ate[:, None, :]).astype(np.float32); s2 = np.maximum(s, np.where(tem[:, None, :], -corte, -99)); i0, i1 = np.nonzero(tem.any(1))[0][[0, -1]]; k0, k1 = np.nonzero(tem.any(0))[0][[0, -1]]; b = (slice(max(0, i0 - 6), i1 + 7), slice(None), slice(max(0, k0 - 6), k1 + 7)); f = nd.gaussian_filter(s2[b], .75); w = nd.gaussian_filter(tem.astype(float), 2.)[b[0], b[2]]; w = np.clip(w * 1.6, 0, 1)[:, None, :]; s2[b] = s2[b] * (1 - w) + f * w; return s2.astype(np.float32), tem

def tira_prateleira(s, n):
    """tira a folha rasgada que ficou como prateleira embaixo das paredes laterais e deixa um sulco escuro"""
    ex = eixos(n)
    for sx in (-1, 1):
        for x0, x1 in ((.56, 1.22),):
            a = (K.MEIO + sx * x0) * U, (K.MEIO + sx * x1) * U; i = [int((v - LO[0]) / H) for v in (min(a), max(a))]; xs = ex[0][i[0]:i[1]]; d = np.minimum(xs - min(a), max(a) - xs); teto = (.222 * U) - 1.2 * (1 - suave(d, 0, 1.6)); z, x = ex[2][None, :], teto[:, None]; d2 = np.maximum(z - x, -3.5 * U * 0 - 99); corte = np.maximum(d2[:, None, :], (ex[1] - (-.86 * U))[None, :, None]); corte = np.maximum(corte, (-.02 * U - ex[2])[None, None, :]); s[i[0]:i[1]] = np.maximum(s[i[0]:i[1]], -corte.astype(np.float32))
    return s
