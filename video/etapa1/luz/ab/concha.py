"""A concha com a comida: meia concha de bivalve virada para cima (4,8 cm), com tiras de alga e lascas de peixe. Feita por conta, nada de fora."""
import math
import numpy as np, bpy
import praia
from pincel import Mat, V
LARG, FUNDO = .048, .0125


def tigela():
    """malha da valva com costela e anel de crescimento, duas faces e beira grossa"""
    n, m = 90, 220; u = np.linspace(0, 1, n)[:, None]; v = np.linspace(-1, 1, m)[None]; ang = v * 1.95; raio = (.5 + .5 * np.cos(v * 1.25)) * .22 + .80; fx = u ** .9 * raio * np.sin(ang) * (1 - .10 * (np.abs(v) > .85) * (np.abs(v) - .85) / .15); fy = -.42 + u ** .9 * raio * np.cos(ang) * .86
    d = np.clip(1 - u, 0, 1); h = 1 - (1 - u ** 1.15) ** 1.0; z = h ** 2.1; cost = np.cos(ang * 23) * .5 + .5; anel = np.sin(u * 46 + 1.2 * np.sin(v * 3)) * .5 + .5; e = LARG / 2 / .98
    x, y, z = fx * e, fy * e, z * FUNDO + .0009 * np.sin(v * 5 + 1) * u; rel = (.00042 * cost + .00022 * anel) * np.clip(u * 3, 0, 1); beira = .00060 * cost * sobe_(.9, 1., u); fora = np.stack([x, y, z - .0011 - rel], -1); dentro = np.stack([x * .985, y * .985, z + beira - .0002 * cost * u], -1)
    P = np.concatenate([dentro.reshape(-1, 3), fora.reshape(-1, 3)]); i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel(); A = np.stack([i, i + m, i + m + 1, i + 1], 1); k = n * m; b = (n - 1) * m + np.arange(m - 1); Q = np.concatenate([A, A[:, ::-1] + k, np.stack([b, b + k, b + k + 1, b + 1], 1)])
    for c in (0, m - 1): r = np.arange(n - 1) * m + c; Q = np.concatenate([Q, np.stack([r, r + m, r + m + k, r + k], 1) if c else np.stack([r, r + k, r + m + k, r + m], 1)])
    P[:, 2] -= P[:, 2].min(); um = np.ones((n, 1)) @ np.ones((1, m)); return P, Q, np.concatenate([np.ones(n * m), np.zeros(n * m)]), np.tile((u * um).ravel(), 2)
def sobe_(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


def fita(g, comp, larg, seca):
    """uma tira de alga amassada: fita que dobra e ondula na beira"""
    n, m = 70, 9; u = np.linspace(0, 1, n); gira = np.cumsum(g.normal(0, 1, n)); gira = np.convolve(gira, np.ones(15) / 15, 'same') * .55; sob = np.convolve(g.normal(0, 1, n), np.hanning(19) / np.hanning(19).sum(), 'same') * 1.5; p = np.cumsum(np.stack([np.cos(gira), np.sin(gira), 0 * u], 1), 0) * comp / n; p -= p.mean(0); t = np.stack([-np.sin(gira), np.cos(gira), 0 * u], 1); w = np.linspace(-1, 1, m); L_ = larg * np.sin(np.pi * np.clip(u * .96 + .02, 0, 1)) ** .5
    f = g.uniform(0, 6, 3); P = p[:, None] + t[:, None] * (w[None, :, None] * L_[:, None, None]); P[:, :, 2] = .0035 * np.abs(sob)[:, None] + (.0009 + .0013 * seca) * np.sin(u[:, None] * 31 + f[0] + w * 1.5) * np.abs(w) + .0009 * seca * w ** 2; i = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)).ravel(); return P.reshape(-1, 3), np.stack([i, i + m, i + m + 1, i + 1], 1)
def lasca(g, comp):
    """pedaço de peixe: cunha de carne em lâminas, com um lado de pele"""
    n, m = 26, 20; u, v = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, m, endpoint=False), indexing='ij'); pw = lambda a, k: np.sign(a) * np.abs(a) ** k; x = pw(np.cos(u), .7); y = pw(np.sin(u), .7) * pw(np.cos(v), .6); z = pw(np.sin(u), .7) * pw(np.sin(v), .6); lam = .10 * np.abs(((x * 3.3 + .4 * y + g.random()) % 1) - .5); k = 1 + .12 * np.sin(x * 4 + g.random() * 6) * np.cos(y * 3); P = np.stack([x * .5 * comp, y * .30 * comp * (1 - .35 * x) * k, z * .17 * comp * (1 - lam * 1.6) * k], -1).reshape(-1, 3)
    i = np.arange(n - 1)[:, None] * m + np.arange(m); j = np.arange(n - 1)[:, None] * m + (np.arange(m) + 1) % m; return P, np.stack([i, i + m, j + m, j], -1).reshape(-1, 4), (z < -.35).ravel()


def materiais(seca):
    c = Mat('concha'); p = c.vezes(V(c, c.no('TexCoord').outputs['Object']), 1.); u, den = c.attr('raio'), c.attr('dentro'); a = c.f('SINE', u * 34. + c.ruido(p, 60., 2) * 3.) * .5 + .5; n1 = c.ruido(p, 190., 4, .62); n2 = c.ruido(p, 900., 3, .6); fora = c.cor(c.cor((.50, .40, .29), (.22, .135, .085), a * .75), (.11, .085, .062), c.passo(.52, .70, n1) * .7); dt = c.cor((.66, .60, .52), (.46, .36, .33), c.passo(.25, .0, u) * .7 + c.passo(.45, .75, n1) * .35); cor = c.cor(fora, dt, den); cor = c.vezes(cor, .78 + .44 * n2)
    n = c.relevo(n1 * .6 + n2 * .4, .00022, .8); mc = c.sai(c.mistura(c.solido(cor, c.num(.62, .34 + .16 * seca, den), n), c.passa_luz(cor, n), .10))
    a = Mat('comida_alga'); p = a.vezes(V(a, a.no('TexCoord').outputs['Object']), 1.); g = a.ruido(p, 260., 3, .6); g2 = a.ruido(p, 1500., 2, .6); cor = a.cor((.030, .055, .012), (.115, .155, .035), g) if seca < .5 else a.cor((.030, .034, .014), (.150, .125, .050), g); nn = a.relevo(g2 * .5 + g * .5, .0003, .7); ma = a.sai(a.mistura(a.solido(a.vezes(cor, .75 + .5 * g2), .30 + .38 * seca, nn), a.passa_luz(cor, nn), .22))
    f = Mat('comida_peixe'); p = f.vezes(V(f, f.no('TexCoord').outputs['Object']), 1.); g = f.ruido(p, 420., 4, .65); x, y, z = f.sep(p); fib = f.ruido(f.vec(x * 500., y * 2400., z * 2400.), 1., 2, .5); pele = f.attr('pele'); carne = f.cor((.52, .34, .27), (.70, .56, .47), g) if seca < .5 else f.cor((.34, .175, .085), (.55, .36, .22), g); cor = f.cor(f.vezes(carne, .72 + .5 * fib), f.cor((.10, .12, .135), (.42, .45, .46), f.passo(.35, .7, g)), pele); nn = f.relevo(fib * .6 + g * .4, .00035, .8); b = f.solido(cor, .36 + .22 * seca, nn, Subsurface_Weight=.25, Subsurface_Scale=.0012); mp = f.sai(b); return mc, ma, mp


def faz(cena, seca=0.):
    """objeto 'concha' na origem, com a comida dentro como filha"""
    mc, ma, mp = materiais(seca); P, Q, den, u = tigela(); me = praia.malha_faces('concha', P, Q); praia.atributo(me, 'dentro', den.astype(np.float32)); praia.atributo(me, 'raio', u.astype(np.float32)); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.materials.append(mc); o = bpy.data.objects.new('concha', me); cena.collection.objects.link(o); g = np.random.default_rng(12)
    def poe(nome, v, f, mat, lugar, **at):
        t1, t2, t3 = g.normal(0, .25), g.normal(0, .25), g.uniform(0, 6.28); R = np.array((praia.Matrix.Rotation(t3, 3, 'Z') @ praia.Matrix.Rotation(t1, 3, 'X') @ praia.Matrix.Rotation(t2, 3, 'Y'))); v = v @ R.T; v[:, 2] -= v[:, 2].min(); r = np.hypot(v[:, 0] + lugar[0], v[:, 1] + lugar[1]) / (LARG * .44); v[:, 2] += lugar[2] + .0095 * np.clip(r, 0, 1.25) ** 2.4; m = praia.malha_faces(nome, v + np.array((lugar[0], lugar[1], 0.)), f); [praia.atributo(m, k, x.astype(np.float32)) for k, x in at.items()]; m.polygons.foreach_set('use_smooth', np.ones(len(m.polygons), bool)); m.materials.append(mat); q = bpy.data.objects.new(nome, m); q.parent = o; cena.collection.objects.link(q)
    for k in range(7): v, f = fita(g, .030 + .014 * g.random(), .0030 + .0014 * g.random(), seca); poe('comida_alga', v, f, ma, (g.normal(0, .0052), g.normal(.001, .0045), .0016 + .0011 * k))
    for a, b, h, c in ((-.007, .003, .0052, .019), (.008, .001, .0060, .016), (.001, -.007, .0074, .014), (.002, .008, .0085, .012)): v, f, pe = lasca(g, c); poe('comida_peixe', v, f, mp, (a, b, h), pele=pe)
    return o
