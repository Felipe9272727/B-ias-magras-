"""boca.py: terceiros maxilípedes (portinhas com placa, crista, pelo e palpo) e as peças de trás, em mm no eixo do arquivo."""
from fixo import *
from forma2 import *
PX = 40; XZ0 = np.array([-.58, -.07]) * U; XZ1 = np.array([.62, 1.07]) * U; WH = np.ceil((XZ1 - XZ0) * PX).astype(int); AVESSO = 520   # colunas a mais, à direita, com a pele de trás das placas
LUM = np.array([.2126, .7152, .0722]); FECHA = 1.15          # mm que cada portinha anda para o meio: o animal guardado está com a boca entreaberta, o vivo não

def mapa_frente(ft):
    """foto de frente da boca, tirada do próprio escaneamento sem as folhas rasgadas. linha 0 = z mais baixo"""
    x = XZ0[0] + (np.arange(WH[0]) + .5) / PX; z = XZ0[1] + (np.arange(WH[1]) + .5) / PX; X, Z = np.meshgrid(x, z); O = np.stack([X, np.full_like(X, -62.), Z], -1).reshape(-1, 3); f, L = ft.raio(O, np.array([0, 1., 0]), 60); return ft.cor(f, L).reshape(WH[1], WH[0], 3).astype(np.float32), (f >= 0).reshape(WH[1], WH[0]), L[:, 1].reshape(WH[1], WH[0])

def sem_brilho(C, raio_mm=.34, px=PX, teto=.36):
    """tira o brilho de estúdio preso na foto: ponto muito mais claro que a vizinhança cai para perto dela; creme estourado volta para cor de casca"""
    L = C @ LUM; k = 4; h, l = -(-L.shape[0] // k) * k, -(-L.shape[1] // k) * k; L0 = np.pad(L, ((0, h - L.shape[0]), (0, l - L.shape[1])), 'edge'); b = L0.reshape(h // k, k, l // k, k).mean((1, 3)); r = max(1, int(round(raio_mm * px / k))); m = nd.percentile_filter(b, 42, size=2 * r + 1); m = nd.gaussian_filter(m, 1.); m = nd.zoom(m, k, order=1)[:L.shape[0], :L.shape[1]]; x = L / (1.45 * m + .010); C = C * np.where(x > 1, (1 + .33 * (x - 1)) / np.maximum(x, 1e-6), 1)[..., None]
    L = C @ LUM; return C * (np.where(L > teto, teto + (L - teto) * .42, L) / np.maximum(L, 1e-5))[..., None]

def relevo_da_foto(C, px=PX):
    """altura relativa: o que é mais claro que a volta está mais alto (grânulo), de 0,03 a 0,3 mm"""
    g = np.log(C @ LUM + .02); return np.clip(nd.gaussian_filter(g, .03 * px) - nd.gaussian_filter(g, .27 * px), -.7, .75)

def foto_boca(C, rng, isq=()):
    """acabamento da foto das placas: preto de animal guardado vira castanho, mais a faixa do avesso"""
    L = C @ LUM; h, l = L.shape; n = lambda e: (lambda g: g / g.std())(nd.gaussian_filter(rng.standard_normal((h, l + AVESSO)).astype(np.float32), e * PX)); n1, n2, n3 = n(.9), n(.22), n(.07); k = (1 - suave(L, .010, .060))[..., None] * .85; C = C + k * np.array([.046, .0245, .0125]) * np.exp(.3 * n2[:, :l])[..., None]; av = np.array([.215, .128, .066]) * np.exp(.34 * n1 + .16 * n2 + .08 * n3)[:, l:, None]; F = [C, av]
    for q in isq: f = np.zeros((h, q.shape[1], 3)); f[:] = np.median(q.reshape(-1, 3), 0); f[:q.shape[0]] = q; F.append(f)
    return (.85 * np.concatenate(F, 1)).astype(np.float32)   # 15% mais escura que a foto do animal guardado

def na_foto(M, P2, px=PX):
    return nd.map_coordinates(M, [(P2[:, 1] - XZ0[1]) * px - .5, (P2[:, 0] - XZ0[0]) * px - .5], order=1, mode='nearest')

def uv_foto(p, t, col=0):
    """frente e parede leem a foto; o verso lê a faixa do avesso; a placa de dentro lê a faixa dela (começa na coluna col). t = largura e altura da foto"""
    P2, v = p['P2'], p['verso']; t = np.asarray(t); a = ((P2 - p['isquio']) * PX + 10 + np.array([col, 0])) / t if 'isquio' in p else (P2 - XZ0) * PX / t; q = (P2 - P2.min(0)) * PX + np.array([WH[0] + 12, 10]); return np.where((v >= .99)[:, None] if p.get('avesso', 1) else False, q / t, a)

def perto_da_linha(P, L): return cKDTree(L).query(P)[0]

COR = dict(preto=(.020, .0125, .0080), escuro=(.050, .0270, .0135), pardo=(.115, .060, .026), castanho=(.215, .112, .043), ouro=(.43, .245, .092))
def tinta(n, nome, rng, varia=.3): return np.array(COR[nome]) * (1 + varia * rng.standard_normal((n, 1))).clip(.35, 1.9)
def mistura(n, a, b, chance, rng, varia=.3): return np.where(rng.random((n, 1)) < chance, tinta(n, b, rng, varia), tinta(n, a, rng, varia))

def solta(P, lugar, D, comp, raio, curva, cor, rng, aneis=6, lados=4):
    """fios com a cor guardada por ponto: base escura, ponta mais clara"""
    f = fios(P, D, comp, raio, curva, rng, aneis, lados); f['cor'] = np.repeat(cor, aneis * lados, 0) * (.75 + 1.05 * f['s'][:, None]); return f

def no_contorno(c, n, rng, filtro=None):
    """raízes no contorno c com a normal para fora"""
    c = horario(c); t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); N = np.stack([t[:, 1], -t[:, 0]], 1); i = np.arange(len(c)); i = i if filtro is None else i[filtro(c, N)]; i = rng.choice(i, n); return c[i] + N[i] * rng.normal(0, .04, (n, 1)), N[i]

# segundo maxilípede: lóbulo comprido atrás de cada portinha (lido na fresta do escaneamento e nas fotos do animal vivo)
LOBULO = [(-.060, .790), (-.095, .825), (-.150, .810), (-.195, .735), (-.228, .620), (-.246, .500), (-.246, .390), (-.222, .300), (-.185, .235), (-.150, .225), (-.135, .285), (-.128, .380), (-.118, .480), (-.103, .590), (-.080, .700)]

def pinta_isquio(C, foto_c, rng):
    """foto da placa de dentro: o escaneamento guardado não a mostra. Creme tirado da placa vizinha, com o miúdo dela, e castanho nas emendas. devolve faixa, relevo, distância até as peças da frente e canto"""
    c = C['chapa']; c0 = c.min(0); w, h = np.ceil((c.max(0) - c0) * PX).astype(int) + 20; g = np.stack(np.meshgrid((np.arange(w) - 9.5) / PX + c0[0], (np.arange(h) - 9.5) / PX + c0[1]), -1).reshape(-1, 2); T_ = cKDTree(np.concatenate([C[k] for k in ('mero', 'barra', 'folha')])); dentro = lambda P: np.any([em_poligono(P, C[k]) for k in ('mero', 'barra', 'folha')], 0)
    def dk(P): d = T_.query(P)[0]; return np.where(dentro(P), 0, d)
    d = dk(g).reshape(h, w); bd = cKDTree(c).query(g)[0].reshape(h, w); i0, i1 = (((np.array([C['mero'][:, k].min(), C['mero'][:, k].max()]) - XZ0[k]) * PX).astype(int) for k in (0, 1)); m = (i0 + np.array([0, i0[1] - i0[0]])); x0 = int(i0[0] + .34 * (i0[1] - i0[0])); z0 = int(i1[0] + .52 * (i1[1] - i1[0])); P_ = foto_c[z0:z0 + 130, x0:x0 + 110]; L = P_ @ LUM; det = np.clip(P_ / np.maximum(np.stack([nd.gaussian_filter(P_[..., e], .45 * PX) for e in range(3)], -1), .004), .45, 1.9); tom = np.median(P_.reshape(-1, 3), 0); tom = tom * np.clip(.235 / max(float(tom @ LUM), 1e-3), .7, 1.6); tom = .45 * tom + .55 * np.array([.43, .305, .175]); n = lambda e: (lambda q: q / q.std())(nd.gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), e * PX)); n1, n2, n3 = n(1.5), n(.35), n(.09); cheia = lambda D, a, b: np.pad(D, ((a, max(0, h - D.shape[0])), (b, max(0, w - D.shape[1])), (0, 0)), 'symmetric')[:h, :w]; mk = suave(n(1.1), -.25, .25)[..., None]; det = (cheia(det, 37, 61) * mk + cheia(det.transpose(1, 0, 2)[:, ::-1], 83, 19) * (1 - mk)) ** .8; emenda = np.exp(-(d / (.55 + .16 * n1.clip(-2, 2))) ** 2); beira = np.exp(-(bd / (.38 + .12 * n2.clip(-2, 2))).clip(0, 9) ** 2); man = suave(n1 + .7 * n2, .55, 1.7); I = tom * det * np.exp(.13 * n1 + .09 * n2 + .05 * n3)[..., None]; cast = np.array([.115, .054, .022]) * np.exp(.3 * n2)[..., None]
    f = np.clip(.85 * emenda + .50 * beira + .34 * man, 0, .93)[..., None]; I = (I * (1 - f) + cast * f).astype(np.float32); return I, relevo_da_foto(I), dk, c0

def constroi(lado, Y, foto_h, rng, foto_c):
    """portinha, palpo e lóbulo de um lado. Y = profundidade da frente do volume limpo. devolve partes (dicionários) e medidas"""
    sx = -1 if lado == 'D' else 1; fora = np.array([sx, 0, 0.]); dentro = -fora; frente_ = np.array([0, -1., 0]); cima = np.array([0, 0, 1.])
    C = {k: K.curva(getattr(K, k)[lado], .085 / U) * U for k in ('mero', 'barra', 'folha', 'carpo', 'dedo', 'chapa')}; Ln = {k: K.curva(getattr(K, k)[lado], .1 / U, False) * U for k in ('crista1', 'crista2', 'sulco')}
    am, ab, af = Ajuste(Y, [C['mero']], .7, 3), Ajuste(Y, [C['barra']], .35, 2), Ajuste(Y, [C['folha']], .5, 2); at = Ajuste(Y, [C['mero'], C['barra'], C['folha']], .4, 4); ac = Ajuste(Y, [C['carpo']], .5, 2); print('AJUSTE', lado, {k: (v.n, round(v.erro, 3)) for k, v in dict(mero=am, barra=ab, folha=af, tudo=at, carpo=ac).items()})
    H_ = lambda amp: (lambda P2: amp * na_foto(foto_h, P2))
    def topo_mero(P):
        g = lambda k, w: np.exp(-(perto_da_linha(P, Ln[k]) / w) ** 2); return am(P) - .30 * g('crista1', .62) - .26 * g('crista2', .66) + .26 * g('sulco', .42)
    def topo_folha(P): return af(P)
    mero = chapa(C['mero'], topo_mero, .48, 1.45, .105, rng, H_(.105)); barra = chapa(C['barra'], lambda P: ab(P) - .05, .46, 1.3, .10, rng, H_(.06)); folha = chapa(C['folha'], topo_folha, .42, 1.25, .12, rng, H_(.09)); isq, hi, dk, c0 = pinta_isquio(C, foto_c, rng); topo_base = lambda P: at.preso(P) + .22 + .58 * np.exp(-(dk(P) / .75) ** 2) + .30 * np.exp(-((P[:, 0] - K.MEIO * U) / 1.1) ** 2); base_ = chapa(C['chapa'], topo_base, .62, 1.15, .13, rng, lambda P2: .075 * nd.map_coordinates(hi, [(P2[:, 1] - c0[1]) * PX + 9.5, (P2[:, 0] - c0[0]) * PX + 9.5], order=1, mode='nearest')); base_['isquio'] = c0
    meio = lambda P: ac(P) + 1.05; carpo = almofada(C['carpo'], meio, 1.12, 1.15, .11, rng, H_(.085), larg=2.0); carpo['avesso'] = 0
    if lado == 'D': md = Ajuste(Y, [C['dedo']], .22, 1); dedo = almofada(C['dedo'], lambda P: md(P) + .62, .68, .7, .09, rng, H_(.04)); de = 0.; vira_ = lambda P: P
    else:   # espelho de verdade do lado D, lendo a foto do lado D
        Dc = K.curva(K.dedo['D'], .085 / U) * U; md = Ajuste(Y, [Dc], .22, 1); acD = Ajuste(Y, [K.curva(K.carpo['D'], .085 / U) * U], .5, 2); j = np.array([[-.118, .93]]) * U; jE = np.array([[.118, .925]]) * U; de = float(ac(jE)[0] - acD(j)[0]); vira_ = lambda P: np.stack([2 * K.MEIO * U - P[:, 0], P[:, 1]], 1); dedo = almofada(C['dedo'], lambda P: md(vira_(P)) + de + .62, .68, .7, .09, rng, lambda P2: .04 * na_foto(foto_h, vira_(P2))); dedo['P2'] = vira_(dedo['P2'])
    dedo['avesso'] = 0
    # segundo maxilípede atrás da portinha
    lob = K.curva(LOBULO if lado == 'D' else K.espelha(LOBULO), .09 / U) * U; lc = lob.mean(0); lobulo = almofada(lob, lambda P: at.preso(P) + 3.0, .80, .7, .16, rng, None, larg=2.2); lobulo['P2'] = lobulo['P2'] - lob.min(0); lobulo['isquio'] = np.zeros(2); lobulo['avesso'] = 0
    porta = [dict(p, mat=0) for p in (mero, barra, folha, base_)]; palpo = [dict(carpo, mat=0), dict(dedo, mat=0)]; lobs = [dict(lobulo, mat=0)]
    # ---------- pelos da portinha
    kd = {k: cKDTree(C[k]) for k in ('mero', 'barra', 'folha')}; n = 9000; c = C['chapa']; P = rng.uniform(c.min(0) - .3, c.max(0) + .3, (n, 2)); ok = em_poligono(P, c)
    for k in kd: ok &= ~(em_poligono(P, C[k]) & (kd[k].query(P)[0] > .06))
    P = P[ok]; P = P[dk(P) < rng.uniform(.15, .95, len(P))][:1500]; n = len(P); db = cKDTree(c).query(P)[0]; r = np.clip(.5 - db, 0, .5); y = topo_base(P) + .5 - np.sqrt(.25 - r ** 2) + .02; baixo = P[:, 1] / U < .42; fl = np.where(baixo[:, None], .35 * dentro - .9 * cima, .62 * dentro - .62 * cima); D = .85 * frente_ + .42 * fl + .30 * rng.standard_normal((n, 3)); pel = solta(np.stack([P[:, 0], y, P[:, 1]], 1), None, D, rng.uniform(.40, .85, n), rng.uniform(.014, .023, n), .45 * fl + .28 * rng.standard_normal((n, 3)), mistura(n, 'pardo', 'castanho', .45, rng, .4), rng)
    F_ = [pel]
    def beira(k, topo, n, cor, comp, filtro=None, f=.55, desce=.28, peso=1., espalha=.28, rr=(.016, .026), cai=.25):
        q, N = no_contorno(C[k], n, rng, filtro); N3 = np.stack([N[:, 0], 0 * N[:, 0], N[:, 1]], 1); d = peso * N3 + f * frente_ + espalha * rng.standard_normal((n, 3)); raiz = np.stack([q[:, 0], topo(q) + desce + rng.uniform(-.08, .12, n), q[:, 1]], 1) - N3 * .05; F_.append(solta(raiz, None, d, rng.uniform(*comp, n), rng.uniform(*rr, n), -cai * cima * rng.uniform(.3, 1., (n, 1)) + .12 * rng.standard_normal((n, 3)), cor(n) if callable(cor) else tinta(n, cor, rng), rng))
    zm = C['mero'][:, 1].min(); ouro = lambda n: mistura(n, 'castanho', 'ouro', .5, rng); beira('mero', topo_mero, 150, ouro, (.7, 1.45), lambda c, N: c[:, 1] < zm + 1.3, .7, .25, 1., .28); beira('mero', topo_mero, 190, ouro, (.35, .75), lambda c, N: (N @ np.array([-sx, -.6]) > .8), .55, .30)
    beira('mero', topo_mero, 90, ouro, (.5, .95), lambda c, N: N[:, 0] * sx > .75, .9, .42, .6); beira('barra', lambda q: ab(q), 420, lambda n: mistura(n, 'pardo', 'castanho', .5, rng), (.32, .62), None, .75, .34); beira('folha', topo_folha, 420, lambda n: mistura(n, 'pardo', 'ouro', .4, rng), (.35, .80), None, .7, .30)
    beira('chapa', topo_base, 170, ouro, (.35, .80), lambda c, N: (N[:, 0] * sx < -.45) & (c[:, 1] > .2 * U), .9, .30, .35, .25, (.012, .019))
    # cerdas finas e claras que passam da crista do mero, poucas
    q, t = na_linha(Ln['crista2'], 26, rng, .12); F_.append(solta(np.stack([q[:, 0], topo_mero(q) + .05, q[:, 1]], 1), None, .9 * frente_ + .35 * fora + .3 * rng.standard_normal((26, 3)), rng.uniform(.40, .75, 26), .012, -.3 * cima + .15 * rng.standard_normal((26, 3)), tinta(26, 'ouro', rng), rng))
    porta += [dict(f, mat=2) for f in F_]; F_ = []
    def beirac(n, cor, comp, filtro, f, fundo_, rr, espalha=.3, cai=.15):
        q, N = no_contorno(C['carpo'], n, rng, filtro); N3 = np.stack([N[:, 0], 0 * N[:, 0], N[:, 1]], 1); raiz = np.stack([q[:, 0], meio(q) + rng.uniform(*fundo_, n), q[:, 1]], 1) - N3 * .18; F_.append(solta(raiz, None, N3 + f * frente_ + espalha * rng.standard_normal((n, 3)), rng.uniform(*comp, n), rng.uniform(*rr, n), -cai * cima + .2 * rng.standard_normal((n, 3)), cor(n), rng))
    beirac(480, lambda n: mistura(n, 'preto', 'pardo', .45, rng, .4), (.55, 1.05), lambda c, N: (N @ np.array([sx * .55, 1.]) > .25), .45, (-.55, .9), (.018, .027)); beirac(150, ouro, (.35, .75), lambda c, N: N[:, 1] < -.2, .5, (-.3, .4), (.013, .020))
    pt = C['dedo'][np.argmin(C['dedo'][:, 1])]; n = 34; yp = float(md(vira_(pt[None]))[0]) + de + .62; raiz = np.array([pt[0], yp, pt[1]]) + np.stack([rng.uniform(0, .55, n) * sx * .5, rng.uniform(-.25, .25, n), rng.uniform(.05, .75, n)], 1); F_.append(solta(raiz, None, -cima + .35 * dentro + .35 * frente_ + .28 * rng.standard_normal((n, 3)), rng.uniform(1.0, 1.8, n), rng.uniform(.014, .020, n), .25 * dentro + .12 * rng.standard_normal((n, 3)), tinta(n, 'ouro', rng), rng, 8))
    palpo += [dict(f, mat=2) for f in F_]
    n = 420; q, N = no_contorno(lob, n, rng, lambda c, N: N[:, 0] * sx < .2); N3 = np.stack([N[:, 0], 0 * N[:, 0], N[:, 1]], 1); lobs.append(dict(solta(np.stack([q[:, 0], at.preso(q) + 2.9 + rng.uniform(-.2, .3, n), q[:, 1]], 1) - N3 * .1, None, N3 + .8 * frente_ + .3 * rng.standard_normal((n, 3)), rng.uniform(.5, 1.2, n), rng.uniform(.014, .021, n), -.3 * cima + .15 * rng.standard_normal((n, 3)), mistura(n, 'castanho', 'ouro', .4, rng), rng), mat=2))
    # ---------- fecha a boca: tudo anda para o meio, menos a ponta do dedo, que já está lá
    def anda(x): return -sx * FECHA * suave(np.abs(x - K.MEIO * U), .6, 4.5)
    for p in porta + palpo: p['V'][:, 0] += anda(p['V'][:, 0])
    for k in C: C[k] = C[k].copy(); C[k][:, 0] += anda(C[k][:, 0])
    volta = lambda P: np.stack([P[:, 0] + sx * FECHA, P[:, 1]], 1); at2, am2, ac2 = (lambda P, g=g: g(volta(P)) for g in (at, am, ac)); meio2 = lambda P: ac2(P) + 1.05
    # ---------- dobradiça na beira de fora, rente à frente da placa: abre 72 graus sem bater na parede lateral
    d = -sx * FECHA; z0, z1 = .20 * U, .80 * U; x0, x1 = ((-.455, -.473) if lado == 'D' else (.492, .510)); q0 = np.array([[(-.335 if lado == 'D' else .365) * U + d, .26 * U]]); q1 = np.array([[(-.440 if lado == 'D' else .475) * U + d, .68 * U]]); p0 = np.array([x0 * U + d, at2(q0)[0] + .35, z0]); p1 = np.array([x1 * U + d, am2(q1)[0] + .35, z1]); e1 = (p1 - p0) / np.linalg.norm(p1 - p0) * sx; pj = np.array([(-.288 if lado == 'D' else .322) * U + d, 0, (.838 if lado == 'D' else .846) * U]); pj[1] = meio2(pj[None, [0, 2]])[0]
    pl = np.array([lc[0] - dentro[0] * 2.2, at.preso(lc[None])[0] + 3.4, .27 * U]); med = dict(pivo=p0 + (p1 - p0) * .08, eixos=[e1, np.array([1., 0, 0])], limites=[[-2, 78], [-4, 20]], palpo=dict(pivo=pj, eixos=[np.array([0, sx * 1., 0]), np.array([1., 0, 0])], limites=[[-30, 45], [-12, 35]]), lobulo=dict(pivo=pl, eixos=[np.array([0, 0, sx * 1.])], limites=[[-6, 14]]), topo=lambda P: at.preso(volta(P)), carpo=ac2, C=C, isquio=isq); return porta, palpo, lobs, med

def abre_lugar(s, n, med, Y):
    """abre no volume parado o lugar das portinhas (mapa de profundidade liso) e arruma o miolo do meio: sem caroço rasgado e sem buraco"""
    ex = eixos(n); xs, zs = ex[0], ex[2]; G = np.stack(np.meshgrid(xs, zs, indexing='ij'), -1).reshape(-1, 2); forma = (len(xs), len(zs)); ate = np.full(forma, -99.); Y0 = np.where(np.isfinite(Y), Y, 99.); gx, gz = (G[:, k].reshape(forma) for k in (0, 1)); xm = np.abs(gx / U - K.MEIO)
    # miolo: superfície lisa pelas mandíbulas; o que passa muito dela é rasgo, o que afunda muito é buraco da captura
    cx = (xm < .30) & (gz > .05 * U) & (gz < 1. * U); porta_ = np.full(forma, 0.); porta_[cx] = np.mean([m['topo'](np.stack([gx[cx], gz[cx]], 1)) for m in med.values()], 0); alvo = porta_ + 4.5; alvo[~cx] = 0
    alvo = alvo + .45 * np.exp(-((gx - K.MEIO * U) / .32) ** 2) * suave(gz, .40 * U, .50 * U); dentro = (xm < .235) & (gz > .10 * U) & (gz < .965 * U); peso = (1 - suave(xm, .19, .235)) * suave(gz, .10 * U, .17 * U) * (1 - suave(gz, .90 * U, .965 * U)); Yn = np.clip(Y0, alvo - .30, alvo + .55); Yn = nd.gaussian_filter(np.where(dentro, Yn, Y0.clip(-60, 0)), .8); enche = np.where(dentro & (peso > .02), Yn + (1 - peso) * 2.5, 99.)   # some suave na beira
    i, k = np.nonzero(dentro.any(1))[0][[0, -1]], np.nonzero(dentro.any(0))[0][[0, -1]]; b = (slice(i[0], i[1] + 1), slice(None), slice(k[0], k[1] + 1)); y = ex[1][None, :, None]; s[b] = np.minimum(s[b], np.maximum(enche[b[0], b[2]][:, None, :] - y, y - (enche[b[0], b[2]][:, None, :] + 6)).astype(np.float32)); tira = np.where(dentro, Yn, -99.); s[b] = np.maximum(s[b], np.where((tira > -90)[b[0], b[2]][:, None, :] & (peso[b[0], b[2]][:, None, :] > .3), (tira[b[0], b[2]][:, None, :] - y), -99).astype(np.float32))
    Yn = np.where(dentro & (peso > .3), Yn, Y0)
    for lado, m in med.items():
        C = m['C']; sx = -1 if lado == 'D' else 1; d = np.minimum.reduce([distancia(C[k], xs, zs) for k in ('mero', 'chapa', 'folha', 'barra')]); cx = d < 2.; yf = np.zeros(forma); yf[cx] = m['topo'](np.stack([gx[cx], gz[cx]], 1))
        fundo_ = yf + 2.15 + 2.15 * suave(-d, .1, 2.4); ate = np.where(d < .25, np.maximum(ate, fundo_), ate)
        teto_ = ((gx - K.MEIO * U) * sx > -.2) & (xm < .25) & (gz > .74 * U) & (gz < .945 * U); q = np.stack([G[:, 0], G[:, 1]], 1)[teto_.ravel()]; yt = np.full(forma, -99.); yt[teto_] = m['topo'](q) + 2.7 - 1.3 * suave(xm[teto_], .17, .25); ate = np.maximum(ate, yt)
        meio_ = ((gx - K.MEIO * U) * sx < 9.5) & (gz < .93 * U) & (gz > .08 * U); k = np.clip(1 - d / 1.5, 0, 1); borda = Yn + 2.0 * k ** 2; ate = np.where(meio_ & (d >= .25) & (d < 1.5) & (Yn < 90), np.maximum(ate, borda), ate)
        dc = np.minimum(distancia(C['carpo'], xs, zs) - .22 - .12 * suave(gz, .93 * U, .98 * U), distancia(C['dedo'], xs, zs) - .22); q = np.stack([G[:, 0].clip(C['carpo'][:, 0].min() - 1, C['carpo'][:, 0].max() + 1), G[:, 1].clip(C['carpo'][:, 1].min() - 1, C['carpo'][:, 1].max() + 1)], 1); yc = m['carpo'](q).reshape(forma); ate = np.where(dc < 0, np.maximum(ate, yc + 1.55 + .85 * suave(-dc, 0, 1.0)), ate)
    tem = ate > -90; w = nd.gaussian_filter(tem.astype(float), 1.1); liso = nd.gaussian_filter(np.where(tem, ate, 0.), 1.1) / np.maximum(w, 1e-3); ate = np.where(tem, liso, -99.); corte = (ex[1][None, :, None] - ate[:, None, :]).astype(np.float32); s2 = np.maximum(s, np.where(tem[:, None, :], -corte, -99)); t2 = tem | dentro; i0, i1 = np.nonzero(t2.any(1))[0][[0, -1]]; k0, k1 = np.nonzero(t2.any(0))[0][[0, -1]]; b = (slice(max(0, i0 - 6), i1 + 7), slice(None), slice(max(0, k0 - 6), k1 + 7)); f = nd.gaussian_filter(s2[b], .75); w = nd.gaussian_filter(t2.astype(float), 2.)[b[0], b[2]]; w = np.clip(w * 1.6, 0, 1)[:, None, :]; s2[b] = s2[b] * (1 - w) + f * w; return s2.astype(np.float32), tem

def tira_prateleira(s, n):
    """tira a folha rasgada que ficou como prateleira embaixo das paredes laterais e deixa um sulco escuro até a coxa da pinça"""
    ex = eixos(n)
    for sx in (-1, 1):
        a = (K.MEIO + sx * .535) * U, (K.MEIO + sx * 1.24) * U; i = [int((v - LO[0]) / H) for v in (min(a), max(a))]; xs = ex[0][i[0]:i[1]]; d = np.minimum(xs - min(a), max(a) - xs); xm = np.abs(xs / U - K.MEIO); teto = np.interp(xm, [.53, .65, .80, .95, 1.10, 1.24], [.215, .212, .205, .200, .175, .16]) * U - 1.6 * (1 - suave(d, 0, 1.8)); tras = np.interp(xm, [.53, .65, .80, .95, 1.10, 1.24], [-.80, -.775, -.775, -.70, -.64, -.60]) * U
        corte = np.maximum(ex[2][None, None, :] - teto[:, None, None], ex[1][None, :, None] - tras[:, None, None]); corte = np.maximum(corte, .025 * U - ex[2][None, None, :]); s[i[0]:i[1]] = np.maximum(s[i[0]:i[1]], -corte.astype(np.float32))
    return s

def fossa(s, n):
    """fossa da antênula: o vão embaixo da testa, mais fundo que o da captura"""
    for c, e in (((.262, -1.335, 1.168), (.120, .070, .036)), ((-.228, -1.335, 1.168), (.120, .070, .036))):
        c, e = E_(c) * U, E_(e) * U; b = bloco(c - e * 1.3, c + e * 1.3, n); g = np.meshgrid(*[eixos(n)[k][b[k]] for k in range(3)], indexing='ij', sparse=True); r = np.sqrt(sum(((g[k] - c[k]) / e[k]) ** 2 for k in range(3))); menos(s, b, ((r - 1) * e.min()).astype(np.float32))
    return s
