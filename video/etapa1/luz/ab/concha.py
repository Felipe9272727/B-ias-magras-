"""A concha com a comida: meia concha de bivalve virada para cima (4,8 cm), com tiras de alga e lascas de peixe. Feita por conta, nada de fora."""
import math
import numpy as np, bpy
import praia
from pincel import Mat, V
LARG, FUNDO = .048, .0125


def tigela():
    """malha da valva: contorno oval com o bico atrás; costelas e anéis de crescimento saem do bico, como na concha de verdade. Duas faces e beira grossa"""
    n, m = 70, 260; p = np.linspace(0, 1, n)[:, None]; a = np.linspace(0, 2 * np.pi, m, endpoint=False)[None]; bico = np.exp(-np.square((np.angle(np.exp(1j * (a + np.pi / 2)))) / .30)); R = 1 + .035 * np.cos(a * 2) + .07 * bico + .012 * np.sin(a * 3 + 1); x, y = p * R * np.cos(a), p * R * .86 * np.sin(a) + .0; ux, uy = 0., -.90
    fi = np.arctan2(x - ux, y - uy); d = np.hypot(x - ux, y - uy); g = np.linspace(-1.75, 1.75, 400); s_, c_ = np.sin(g), np.cos(g); q = np.linspace(.02, 2.1, 300)[:, None]; dentro_ = (np.hypot(q * s_, (uy + q * c_) / .86) < 1.0); longe = np.maximum((dentro_ * q).max(0), .05); u = np.clip(d / np.interp(fi, g, longe), 0, 1)          # u: 0 no bico, 1 na beira, seguindo a costela
    e = LARG / 2; z = FUNDO * p ** 2.3 + FUNDO * .10 * bico * p ** 6 + .0006 * np.sin(a * 2 + .5) * p ** 4; some = sobe_(.06, .30, u); cost = .5 + .5 * np.cos(fi * 30); anel = .5 + .5 * np.sin(u ** 1.2 * 40 + .6 * np.sin(fi * 2)); rel = (.00050 * cost + .00020 * anel) * some
    fora = np.stack([x * e, y * e, z - .0012 - rel], -1); dentro = np.stack([x * e * .985, y * e * .985, z + .00045 * (cost - .5) * sobe_(.55, 1., p) + .0003 * p ** 8], -1); P = np.concatenate([dentro.reshape(-1, 3), fora.reshape(-1, 3)]); i = np.arange(n - 1)[:, None] * m; c = np.arange(m)[None]; c1 = (c + 1) % m; A = np.stack([i + c, i + m + c, i + m + c1, i + c1], -1).reshape(-1, 4); k = n * m; b = (n - 1) * m + np.arange(m); b1 = (n - 1) * m + (np.arange(m) + 1) % m
    Q = np.concatenate([A, A[:, ::-1] + k, np.stack([b, b + k, b1 + k, b1], 1)]); P[:, 2] -= P[:, 2].min(); return P, Q, np.concatenate([np.ones(k), np.zeros(k)]), np.tile(u.ravel(), 2)
def sobe_(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


def fita(g, comp, larg, seca):
    """uma folha de alga: lâmina com grossura, nervura alta no meio, veias para os lados, beira crespa e mordidas. Devolve pontos, faces e o desenho das veias"""
    n, m = 150, 31; u = np.linspace(0, 1, n); w = np.linspace(-1, 1, m); liso = lambda r, k: np.convolve(g.normal(0, 1, n + 2 * r), np.hanning(2 * r + 1) / np.sqrt(np.square(np.hanning(2 * r + 1)).sum()), 'same')[r:-r] * k
    gira = liso(30, .55); sob = liso(22, 1.); p = np.cumsum(np.stack([np.cos(gira), np.sin(gira), 0 * u], 1), 0) * comp / n; p -= p.mean(0); t = np.stack([-np.sin(gira), np.cos(gira), 0 * u], 1)
    L_ = larg * (np.sin(np.pi * np.clip(u * .94 + .03, 0, 1)) ** .55)[:, None] * np.stack([1 + .12 * liso(9, 1.) + .025 * liso(3, 1.) for _ in (0, 1)], 1)          # cada beira com o seu recorte
    for _ in range(g.integers(2, 4)): c, r, l = g.uniform(.15, .9), g.uniform(.030, .060), g.integers(2); d = np.clip(1 - np.square((u - c) / r), 0, 1); L_[:, l] *= 1 - g.uniform(.35, .75) * np.sqrt(d) * (1 + .15 * np.sin(u * 400))          # mordida: meia lua arrancada da beira
    meia = np.where(w[None] < 0, L_[:, :1], L_[:, 1:]); P = p[:, None] + t[:, None] * (w[None, :, None] * meia[..., None]); f = g.uniform(0, 6, 4); aw = np.abs(w)[None]; U = u[:, None]; veio = np.exp(-np.square(w[None] * meia / .00028)); lado = np.exp(-np.square((((U * 15 - aw * 1.5 + .25 * np.sign(w)[None]) % 1) - .5) / .085)) * (1 - aw) ** .4 * (aw > .04)
    crespo = (.0009 + .0009 * seca) * aw ** 2.2 * (np.sin(U * 27 + f[0] + 1.3 * np.sign(w)[None]) + .4 * np.sin(U * 49 + f[1])); enrola = (.28 + .5 * seca) * larg * aw ** 2 * (.6 + .6 * np.sin(U * 5 + f[2])); P[:, :, 2] = .0026 * np.abs(sob)[:, None] + crespo + enrola + .00022 * veio + .00008 * lado
    g_ = (.00030 * (1 - .55 * aw) + .00045 * veio) * np.ones((n, 1)); B = P.copy(); B[:, :, 2] -= g_; k = n * m; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); cima = np.stack([i, i + m, i + m + 1, i + 1], 1); volta = np.r_[np.arange(m), np.arange(1, n) * m + m - 1, (n - 1) * m + np.arange(m - 2, -1, -1), np.arange(n - 2, 0, -1) * m]; v2 = np.roll(volta, -1)
    return np.concatenate([P.reshape(-1, 3), B.reshape(-1, 3)]), np.concatenate([cima, cima[:, ::-1] + k, np.stack([volta, v2, v2 + k, volta + k], 1)]), np.tile(np.maximum(veio, .6 * lado).ravel(), 2)
def graozinhos(g, alvo, n):
    """grãos de areia que o vento largou na comida e na concha: um cristal torto em cada ponto sorteado"""
    u, v = np.meshgrid(np.linspace(0, np.pi, 6), np.linspace(0, 2 * np.pi, 8, endpoint=False), indexing='ij'); b = np.stack([np.sin(u) * np.cos(v), np.sin(u) * np.sin(v), np.cos(u)], -1).reshape(-1, 3); i = (np.arange(5)[:, None] * 8 + np.arange(8)).ravel(); j = (np.arange(5)[:, None] * 8 + (np.arange(8) + 1) % 8).ravel(); F = np.stack([i, i + 8, j + 8, j], 1); V_, Q = [], []
    for k, q in enumerate(alvo[g.integers(len(alvo), size=n)]): r = .00013 * np.exp(g.normal(0, .38)); V_.append(b * r * g.uniform(.7, 1.3, 3) * (1 + .22 * np.sin(b @ g.normal(0, 3., 3) + g.uniform(0, 6)))[:, None] + q + (0, 0, r * .6)); Q.append(F + 48 * k)
    return np.concatenate(V_), np.concatenate(Q)
def lasca(g, comp):
    """pedaço de peixe: naco cortado, achatado, com as lâminas da carne aparecendo de lado e uma face de pele"""
    n, m = 44, 40; u, v = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, m, endpoint=False), indexing='ij'); pw = lambda a, k: np.sign(a) * np.abs(a) ** k; x = pw(np.cos(u), .42); y = pw(np.sin(u), .42) * pw(np.cos(v), .45); z = pw(np.sin(u), .42) * pw(np.sin(v), .45); f = g.uniform(0, 6.28, 6)
    lam = ((x * 2.1 + .55 * np.abs(y) + .25 * z + f[0]) % .5) / .5; deg = .11 * lam * (np.abs(z) < .97); torto = .10 * np.sin(x * 2.3 + f[1]) + .07 * np.sin(y * 3.1 + x * 1.7 + f[2]) + .05 * np.sin(x * 7.3 + y * 5.1 + f[3]); larg = .34 * (1 - .28 * x + .12 * np.sin(x * 3. + f[4])); P = np.stack([x * .5 * comp * (1 + .5 * torto), y * larg * comp * (1 - deg + torto), (z * .145 * (1 - .8 * deg + torto) + .07 * np.sin(x * 1.9 + f[5]) * (.6 + .4 * y)) * comp], -1).reshape(-1, 3)
    i = np.arange(n - 1)[:, None] * m + np.arange(m); j = np.arange(n - 1)[:, None] * m + (np.arange(m) + 1) % m; return P, np.stack([i, i + m, j + m, j], -1).reshape(-1, 4), (z < -.6).ravel()


def materiais(seca):
    c = Mat('concha'); p = c.vezes(V(c, c.no('TexCoord').outputs['Object']), 1.); u, den = c.attr('raio'), c.attr('dentro'); a = c.f('SINE', u * 26. + c.ruido(p, 60., 2) * 3.) * .5 + .5; n1 = c.ruido(p, 190., 4, .62); n2 = c.ruido(p, 900., 3, .6); fora = c.cor(c.cor((.50, .40, .29), (.22, .135, .085), a * .75), (.11, .085, .062), c.passo(.52, .70, n1) * .7); dt = c.cor((.66, .60, .52), (.46, .36, .33), c.passo(.25, .0, u) * .7 + c.passo(.45, .75, n1) * .35); cor = c.cor(fora, dt, den); cor = c.vezes(cor, .78 + .44 * n2)
    n = c.relevo(n1 * .6 + n2 * .4, .00022, .8); mc = c.sai(c.mistura(c.solido(cor, c.num(.62, .34 + .16 * seca, den), n), c.passa_luz(cor, n), .10))
    a = Mat('comida_alga'); p = a.vezes(V(a, a.no('TexCoord').outputs['Object']), 1.); g = a.ruido(p, 260., 3, .6); g2 = a.ruido(p, 1500., 2, .6); cor = a.cor((.045, .080, .016), (.160, .210, .045), g) if seca < .5 else a.cor((.060, .072, .020), (.210, .185, .060), g); ve = a.attr('veio'); cor = a.cor(cor, (.20, .22, .080) if seca < .5 else (.26, .21, .10), ve * .55); morta = a.passo(.56, .74, a.ruido(p, 120., 3, .6)); cor = a.cor(cor, (.20, .105, .035), morta * (.25 + .4 * seca)); nn = a.relevo(g2 * .35 + g * .35 + ve * .5, .00022, .7); luz = a.vezes(a.cor(cor, (.30, .38, .05), .5), 1.5); ma = a.sai(a.mistura(a.solido(a.vezes(cor, (.75 + .5 * g2) * a.attr('tom')), .30 + .30 * seca, nn), a.passa_luz(luz, nn), .38))
    f = Mat('comida_peixe'); p = f.vezes(V(f, f.no('TexCoord').outputs['Object']), 1.); g = f.ruido(p, 420., 4, .65); x, y, z = f.sep(p); fib = f.ruido(f.vec(x * 500., y * 2400., z * 2400.), 1., 2, .5); pele = f.attr('pele'); carne = f.cor((.52, .34, .27), (.70, .56, .47), g) if seca < .5 else f.cor((.34, .175, .085), (.55, .36, .22), g); cor = f.cor(f.vezes(carne, .72 + .5 * fib), f.cor((.10, .12, .135), (.42, .45, .46), f.passo(.35, .7, g)), pele); nn = f.relevo(fib * .6 + g * .4, .00035, .8); b = f.solido(cor, .36 + .22 * seca, nn, Subsurface_Weight=.25, Subsurface_Scale=.0012); mp = f.sai(b); return mc, ma, mp


def faz(cena, seca=0.):
    """objeto 'concha' na origem, com a comida dentro como filha"""
    mc, ma, mp = materiais(seca); P, Q, den, u = tigela(); me = praia.malha_faces('concha', P, Q); praia.atributo(me, 'dentro', den.astype(np.float32)); praia.atributo(me, 'raio', u.astype(np.float32)); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.materials.append(mc); o = bpy.data.objects.new('concha', me); cena.collection.objects.link(o); g = np.random.default_rng(12); pontos = []
    def poe(nome, v, f, mat, lugar, **at):
        t1, t2, t3 = g.normal(0, .16), g.normal(0, .16), g.uniform(0, 6.28); R = np.array((praia.Matrix.Rotation(t3, 3, 'Z') @ praia.Matrix.Rotation(t1, 3, 'X') @ praia.Matrix.Rotation(t2, 3, 'Y'))); v = v @ R.T; v[:, 2] -= v[:, 2].min(); r = np.hypot(v[:, 0] + lugar[0], v[:, 1] + lugar[1]) / (LARG * .44); v[:, 2] += lugar[2] + .0095 * np.clip(r, 0, 1.) ** 2.4 - .012 * np.clip(r - 1.1, 0, 1) ** 1.5; pontos.append(v + np.array((lugar[0], lugar[1], 0.))); m = praia.malha_faces(nome, v + np.array((lugar[0], lugar[1], 0.)), f); [praia.atributo(m, k, x.astype(np.float32)) for k, x in at.items()]; m.polygons.foreach_set('use_smooth', np.ones(len(m.polygons), bool)); m.materials.append(mat); q = bpy.data.objects.new(nome, m); q.parent = o; cena.collection.objects.link(q)
    for k in range(8): v, f, ve = fita(g, .027 + .016 * g.random(), .0026 + .0014 * g.random(), seca); tom = .7 + .6 * g.random(); poe('comida_alga', v, f, ma, (g.normal(0, .0052), g.normal(.001, .0045), .0016 + .0010 * k), veio=ve, tom=np.full(len(v), tom))
    for a, b, h, c in ((-.007, .003, .0052, .019), (.008, .001, .0060, .016), (.001, -.007, .0074, .014), (.002, .008, .0085, .012)): v, f, pe = lasca(g, c); poe('comida_peixe', v, f, mp, (a, b, h), pele=pe)
    c = P[(den > .5) & (u > .25)]; alvo = np.concatenate([c[g.integers(len(c), size=500)]] + [q[:len(q) // 2][g.integers(len(q) // 2, size=90)] for q in pontos]); v, f = graozinhos(g, alvo, 190); s = Mat('comida_grao'); cl = s.ruido(s.vezes(V(s, s.no('TexCoord').outputs['Object']), 1.), 900., 1, .5); m = praia.malha_faces('comida_graos', v, f); m.polygons.foreach_set('use_smooth', np.ones(len(m.polygons), bool)); m.materials.append(s.sai(s.solido(s.cor((.05, .045, .042), (.42, .36, .30), s.passo(.42, .66, cl)), .55, None))); q = bpy.data.objects.new('comida_graos', m); q.parent = o; cena.collection.objects.link(q)
    return o
