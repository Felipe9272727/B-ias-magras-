"""m_floresta: mata umida que desce ate o mar, vista por cima das copas de uma clareira, com nevoa baixa entre os troncos. Arvores e samambaias do Poly Haven."""
import math, time
import numpy as np, bpy
import cameras, livres, praia
from ar import Bruma
from mundo import fbm, ruido, sobe
from pincel import Mat
T = {}; MAR = -47.; J = (-300., 600., -60., 560.)


def vale(y): return 7. * np.sin(y / 41. + .6) + 3. * np.sin(y / 17.)
def solo(x, y):
    """encosta que desce para +Y ate o mar: um vale no meio, lombos dos lados"""
    d = x - vale(y); return -.150 * np.maximum(y, -40.) - 9. * sobe(150., 330., y) + 26. * sobe(18., 150., np.abs(d)) * (1 - .55 * sobe(120, 420, y)) - 2.2 * np.exp(-np.square(d / 7.)) + 7. * fbm(x / 62., y / 62., 301, 4) + 1.1 * fbm(x / 9., y / 9., 305, 4)
def material_solo(ar):
    m = Mat('solo'); p = m.geo(); a, b, c = m.ruido(p, .35, 5, .6), m.ruido(p, 3.1, 5, .62), m.ruido(p, 21., 4, .6); cor = m.cor((.055, .038, .022), (.030, .048, .014), m.passo(.42, .60, a * .6 + b * .4)); cor = m.cor(cor, (.115, .075, .036), m.passo(.56, .68, c) * .6); cor = m.vezes(cor, .45 + 1.1 * b); return m.sai(ar.nevoa(m, m.solido(cor, .8, m.relevo(b * .09 + c * .025, 1., .9), Specular_IOR_Level=.3)))
def material_mar(ar):
    m = Mat('mar_mata'); t = T['tm'] = m.valor(); p = m.geo(); x, y, z = m.sep(p); d = m.longe(); n = m.relevo(m.ruido(m.vec(x * .6 + t, y, t * .4), .22, 5, .62) * 1.1, 1., m.reta(300., 5000., d, .6, .15)); return m.sai(ar.nevoa(m, m.mistura(m.difuso((.010, .040, .050)), m.brilho((1, 1, 1), .14, n), m.fresnel(n)), .25))


def monta(cena, op, plano):
    t0 = time.time(); g = np.random.default_rng(33); cena.cycles.transparent_max_bounces = 24; fala = lambda *a: print('[mata %.0fs]' % (time.time() - t0), *a, flush=True)
    u = (np.arange(1024) + .5) / 1024; X, Y = np.meshgrid(J[0] + u * J[1], J[2] + u * J[3]); ar = T['ar'] = Bruma(cena, 5200., praia.imagem('solo_alto', solo(X, Y)), J, H=3.6, forca=.62); xs, ys = praia.grade(0., .16, .02, -300., 300., 22.), praia.grade(30., .16, .02, -30., 500., 34.); X, Y = np.meshgrid(xs, ys); me = praia.malha_grade('solo', *X.shape); praia.poe_co(me, X, Y, np.maximum(solo(X, Y), MAR - 4.)); me.materials.append(material_solo(ar)); me.update(); cena.collection.objects.link(bpy.data.objects.new('solo', me))
    r = np.geomspace(120., 30000., 500)[:, None]; a = np.radians(np.linspace(-65, 65, 500))[None]; me = T['mar'] = praia.malha_grade('mar_mata', 500, 500); praia.poe_co(me, r * np.sin(a), r * np.cos(a), MAR - r * r / 2 / (6371000 / .87) + 0 * a); me.materials.append(material_mar(ar)); me.update(); cena.collection.objects.link(bpy.data.objects.new('mar_mata', me))
    feitos = set(); P = {k: livres.traz(n, 2 * 10 ** 6 if k == 'alta' else 10 ** 6, so=n if k in ('alta', 'media', 'copa') else None) for k, n in (('alta', 'jacaranda_tree'), ('media', 'tree_small_02'), ('copa', 'island_tree_01'), ('nova', 'pachira_aquatica_01'), ('feto', 'fern_02'), ('moita', 'shrub_02'), ('folhao', 'anthurium_botany_01'))}; [livres.na_bruma(me, ar, feitos) for L in P.values() for me, _ in L]; L = P['nova']; P['nova'] = [(a, h, next(b for b, _ in L if b.name == a.name.replace('leaves', 'bark'))) for a, h in L if 'leaves' in a.name]; fala('modelos', {k: len(v) for k, v in P.items()})
    cam = np.array([cameras.m_floresta(t)['pos'] for t in np.linspace(0, 8.4, 12)]); T['vivos'] = []; cont = {}
    def poe(k, x, y, s, afunda, mexe):
        L = P[k]; me, alto, *mais = L[g.integers(len(L))]; z = float(solo(np.array(x), np.array(y))); o = bpy.data.objects.new(f'{k}_{cont.get(k, 0)}', me); cena.collection.objects.link(o); M = praia.Matrix.Translation((x, y, z - afunda * s)) @ praia.Matrix.Rotation(g.normal(0, .05), 4, 'X') @ praia.Matrix.Rotation(g.normal(0, .05), 4, 'Y') @ praia.Matrix.Rotation(g.random() * 6.283, 4, 'Z') @ praia.Matrix.Scale(s, 4); o.matrix_world = M; T['vivos'].append((o, M, mexe, g.random() * 6.283, g.uniform(.7, 1.3)))
        for b in mais: q = bpy.data.objects.new(o.name + '_tronco', b); cena.collection.objects.link(q); q.matrix_world = M; T['vivos'].append((q,) + T['vivos'][-1][1:])
        cont[k] = cont.get(k, 0) + 1
    pes = np.zeros((0, 3)); N = 9000; xs, ys = g.uniform(-230, 230, N), 2 + 345 * g.random(N) ** .8; zs = solo(xs, ys); dv = np.abs(xs - vale(ys))
    for i in range(N):
        x, y, z = xs[i], ys[i], zs[i]
        if z < MAR + 2.5 or abs(x) > 34 + .75 * y or dv[i] < 5.5 + 3. * g.random(): continue
        k = ('alta', 'media', 'media', 'copa', 'copa')[g.integers(5)]; s = {'alta': g.uniform(.48, .85), 'media': g.uniform(1.9, 3.1), 'copa': g.uniform(1.7, 2.7)}[k]; L = P[k]; topo = z + max(a[1] for a in L) * s; r = {'alta': 9., 'media': 1.55, 'copa': 2.3}[k] * s * .62; d = np.hypot(cam[:, 0] - x, cam[:, 1] - y)
        if len(pes) and (np.hypot(pes[:, 0] - x, pes[:, 1] - y) < (pes[:, 2] + r) * .72).any(): continue
        if d.min() < r * 1.7 + 3. or (topo > np.interp(d.min(), (0, 20, 60, 160), cam[:, 2].min() - np.array([5., 3.2, 2., -2.])) and abs(x) < .33 * y + 7.): continue
        pes = np.vstack([pes, [x, y, r]]); poe(k, x, y, s, .06 if k != 'alta' else .25, .010)
    for k, n, de, ate, s0, s1, mexe in (('feto', 2600, 1., 62., .9, 2.1, .035), ('moita', 900, 2., 70., .7, 1.5, .03), ('nova', 420, 4., 85., 1.0, 2.3, .02), ('folhao', 500, 1., 40., .9, 1.8, .03)):
        for _ in range(n):
            y = de + (ate - de) * g.random() ** .75; x = g.normal(0, 1) * (6 + .42 * y); dist = np.hypot(cam[:, 0] - x, cam[:, 1] - y).min()
            if dist > 1.2 and float(solo(np.array(x), np.array(y))) > MAR + 2: poe(k, x, y, g.uniform(s0, s1), .02, mexe)
    fala('plantadas', cont)
def plano(cena, nome, quadros): T['ar'].ceu()
def atualiza(cena, t):
    t0 = time.time(); T['ar'].t.s.default_value = T['tm'].s.default_value = t
    for o, M, k, f, w in T['vivos']: a = k * (math.sin(t * 1.3 * w + f) + .5 * math.sin(t * 2.7 * w + 2 * f)); o.matrix_world = M @ praia.Matrix.Rotation(a, 4, 'X') @ praia.Matrix.Rotation(a * .6, 4, 'Y')
    print('PREPARA t=%.2f %.1f s' % (t, time.time() - t0), flush=True)
