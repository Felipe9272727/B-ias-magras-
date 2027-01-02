"""m_recife: recife raso e vazio. A luz que danca e o sol passando por uma superficie ondulada calculada (recife_pecas.Ondas); a mesma superficie aparece por cima."""
import math, time
import numpy as np, bpy
import cameras, praia, recife_pecas as R
from ar import Agua
from pincel import Mat, V
T = {}; FORTE = 8.


def sorte(m): n = m.guarda.get('#ob') or m.no('ObjectInfo'); m.guarda['#ob'] = n; return V(m, n.outputs['Random'])
def material_coral(ag, nome, pares, fura=0., rel=.0012, esc=260.):
    """pares = cores (base, ponta) sorteadas por colonia"""
    m = Mat('coral_' + nome); p = m.attr('ponta'); g = m.no('TexCoord'); o = V(m, g.outputs['Object']); q = sorte(m); a = m.ruido(o, 22., 3, .6); b = m.ruido(o, esc, 2, .6); n = len(pares); base, fim = (m.rampa(q, [((i + .001) / n, c[k]) for i, c in enumerate(pares)], 'CONSTANT') for k in (0, 1)); c = m.cor(base, fim, m.corta(p + (a - .5) * .5)); c = m.vezes(c, (.60 + .8 * a) * (.75 + .5 * b)); ne = m.relevo(b, rel, .8); s = m.solido(ag.tinge(m, c), .62, ne, Specular_IOR_Level=.25); return m.sai(ag.nevoa(m, m.mistura(s, m.passa_luz(ag.tinge(m, m.vezes(c, 1.3)), ne), fura) if fura else s))
def material_chao(ag):
    m = Mat('fundo_recife'); k = m.attr('pedra'); p = m.geo(); a, b, c, d = m.ruido(p, 1.7, 4, .6), m.ruido(p, 9., 5, .62), m.ruido(p, 60., 4, .6), m.ruido(p, 420., 2, .6); areia = m.cor((.46, .385, .275), (.60, .52, .39), a); areia = m.vezes(areia, (.80 + .36 * c) * (.72 + .56 * d)); areia = m.cor(areia, (.10, .085, .07), m.passo(.70, .76, m.ruido(p, 95., 2)) * .7)
    pedra = m.cor((.085, .075, .050), (.19, .165, .095), b); pedra = m.cor(pedra, (.30, .135, .150), m.passo(.55, .64, m.ruido(p, 3.1, 4, .6)) * .75); pedra = m.cor(pedra, (.10, .125, .040), m.passo(.53, .63, m.ruido(p, 4.3, 4, .62)) * .8); pedra = m.cor(pedra, (.40, .36, .28), m.passo(.60, .68, m.ruido(p, 7.7, 3)) * .5); pedra = m.vezes(pedra, (.45 + 1.1 * c) * (.7 + .6 * d))
    f = m.passo(.30, .55, k + (b - .5) * .5); n = m.relevo(c * .010 + d * .0016 + b * .02 * f, 1., .8); return m.sai(ag.nevoa(m, m.solido(ag.tinge(m, m.cor(areia, pedra, f)), .85, n, Specular_IOR_Level=.2)))
def material_cima(ag):
    m = Mat('superficie'); n = m.relevo(m.ruido(m.geo(), 14., 3, .5), .004, .5); g = m.no('BsdfGlass'); g.inputs['Roughness'].default_value = .02; g.inputs['IOR'].default_value = 1.333; m.poe(g.inputs['Normal'], n); return m.sai(ag.nevoa(m, V(m, g.outputs[0])))
def imagem_viva(no, nome, a):
    T.setdefault('velhas', []).append(no.image); no.image = praia.imagem(nome, a)
    while len(T['velhas']) > 9: v = T['velhas'].pop(0); v and bpy.data.images.remove(v)
def objeto(cena, nome, me, mat=None): mat and me.materials.append(mat); o = bpy.data.objects.new(nome, me); cena.collection.objects.link(o); return o
def peca(nome, p, mat): me = praia.malha_faces(nome, p[0], p[1]); praia.atributo(me, 'ponta', p[2]); me.materials.append(mat); return me


def monta(cena, op, plano):
    t0 = time.time(); fala = lambda *a: print('[recife %.0fs]' % (time.time() - t0), *a, flush=True); ag = T['ag'] = Agua(); g = np.random.default_rng(12); cena.cycles.transparent_max_bounces = 40
    xs, ys = praia.grade(0., .018, .025, -45., 45., 4.5), praia.grade(5.5, .018, .025, -4., 60., 7.); X, Y = np.meshgrid(xs, ys); z, m = R.altura(X, Y); me = praia.malha_grade('fundo_recife', *X.shape); praia.poe_co(me, X, Y, z); praia.atributo(me, 'pedra', m.ravel()); me.update(); objeto(cena, 'fundo_recife', me, material_chao(ag)); fala('fundo', X.shape)
    M = dict(galho=material_coral(ag, 'galho', [((.115, .085, .045), (.52, .45, .33)), ((.16, .115, .05), (.58, .50, .30)), ((.10, .085, .10), (.42, .36, .50)), ((.13, .12, .05), (.50, .50, .28))]), mesa=material_coral(ag, 'mesa', [((.13, .10, .055), (.40, .33, .20)), ((.11, .105, .06), (.36, .36, .21))]), bola=material_coral(ag, 'bola', [((.045, .06, .025), (.26, .25, .10)), ((.07, .045, .03), (.33, .23, .13)), ((.05, .05, .04), (.30, .28, .20))], rel=.0008, esc=420.), dedos=material_coral(ag, 'dedos', [((.13, .11, .05), (.44, .38, .19)), ((.12, .085, .075), (.42, .30, .25))]), leque=material_coral(ag, 'leque', [((.10, .035, .065), (.30, .10, .19)), ((.15, .085, .03), (.38, .24, .09))], .2), alga=material_coral(ag, 'alga', [((.045, .055, .016), (.17, .18, .05)), ((.07, .05, .018), (.22, .16, .05))], .45))
    P = dict(galho=[peca(f'galho{k}', R.galho(k, (.34, .42, .30, .5, .36)[k], (.011, .012, .009, .016, .010)[k], (4, 4, 4, 3, 4)[k], (.55, .45, .65, .5, .6)[k]), M['galho']) for k in range(5)], mesa=[peca(f'mesa{k}', R.mesa(k + 20, .42), M['mesa']) for k in range(3)], bola=[peca(f'bola{k}', R.bola(k + 30, .30, 170, .010, (15., 19., 12.)[k], (.72, .6, .85)[k]), M['bola']) for k in range(3)], dedos=[peca(f'dedos{k}', R.dedos(k + 40), M['dedos']) for k in range(3)]); T['vivos'] = []
    for nome, n, faz in (('leque', 3, lambda k: R.leque(k + 50, .5)), ('alga', 6, lambda k: R.alga(k + 60, 16 + 3 * k, .14 + .035 * k, .007 + .0012 * k))):
        P[nome] = []
        for k in range(n): p = faz(k); me = peca(f'{nome}{k}', p, M[nome]); P[nome].append(me); T['vivos'].append((me, p[0].copy(), 2.1 * k, 2.2 if nome == 'alga' else .55))
    fala('pecas', sum(len(v) for v in P.values())); cam = np.array([cameras.m_recife(t)['pos'] for t in np.linspace(-.3, 6.4, 40)]); N = 26000; x, y = g.uniform(-9, 9, N), g.uniform(-1., 19., N); z, m = R.altura(x, y); e = .05; nx, ny = (R.altura(x - e, y)[0] - R.altura(x + e, y)[0]) / 2 / e, (R.altura(x, y - e)[0] - R.altura(x, y + e)[0]) / 2 / e; tipo = R.fbm(x / 1.6, y / 1.6, 77, 3); acaso = g.random(N); dono, feitos, cont = [], np.zeros((0, 4)), {}
    for i in range(N):
        v = tipo[i] + .35 * (acaso[i] - .5); nome = None
        if m[i] > .62: nome = 'alga' if acaso[i] < .10 else 'leque' if acaso[i] < .125 else 'mesa' if v > .16 and acaso[i] < .50 else 'galho' if v > -.05 else 'bola' if acaso[i] < .50 else 'dedos'
        elif m[i] < .05 and acaso[i] < .012: nome = 'bola' if acaso[i] < .004 else 'alga'
        if not nome: continue
        tam = {'galho': .36, 'mesa': .42, 'bola': .30, 'dedos': .24, 'leque': .20, 'alga': .09}[nome]; k = g.integers(len(P[nome])); s = float(np.clip(math.exp(g.normal(0, .36)), .45, 2.1)) * (1. if nome != 'bola' else .8); r = tam * s; c = np.array([x[i], y[i], z[i] + r * .6])
        if len(feitos) and (np.hypot(feitos[:, 0] - x[i], feitos[:, 1] - y[i]) < (feitos[:, 3] + r) * (.55 if nome != 'alga' else .45)).any(): continue
        if np.linalg.norm(cam - c, axis=1).min() < r * 1.25 + .42: continue
        o = bpy.data.objects.new(f'{nome}_{i}', P[nome][k]); cena.collection.objects.link(o); inc = .55 if nome in ('galho', 'bola', 'dedos') else .2; n_ = praia.Vector((nx[i] * inc, ny[i] * inc, 1.)).normalized(); o.matrix_world = praia.Matrix.Translation((x[i], y[i], z[i] - .03 * s)) @ n_.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ praia.Matrix.Rotation(g.random() * 6.283 if nome != 'leque' else g.normal(0, .5), 4, 'Z') @ praia.Matrix.Scale(s, 4); feitos = np.vstack([feitos, [x[i], y[i], z[i], r]]); cont[nome] = cont.get(nome, 0) + 1
    fala('colonias', cont); ondas = T['ondas'] = R.Ondas()
    gx = praia.grade(0., .05, .03, -60., 60., 9.); gy = praia.grade(8., .05, .03, -12., 70., 12.); T['sx'], T['sy'] = np.meshgrid(gx, gy); me = T['cima'] = praia.malha_grade('superficie', *T['sx'].shape); o = objeto(cena, 'superficie', me, material_cima(ag)); o.visible_shadow = o.visible_diffuse = False
    q = Mat('peneira'); t = q.no('TexImage', interpolation='Cubic', extension='REPEAT'); px, py, pz = q.sep(q.geo()); q.poe(t.inputs[0], q.vec(px / ondas.lado, py / ondas.lado)); T['peneira'] = t; q.sai(q.transp(q.vm('MULTIPLY', V(q, t.outputs[0]), (.86, .97, 1.)))); q.mat.use_transparent_shadow = True; L = 90.; o = objeto(cena, 'peneira', praia.malha_faces('peneira', np.array([(-L, -L, .0), (L, -L, .0), (L, L, .0), (-L, L, .0)]) + (0, 0, .15), np.array([[0, 1, 2, 3]])), q.mat); o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = False
    r = Mat('raios'); T['dir'] = [r.valor(0.) for _ in range(3)]; dx, dy, dz = T['dir']; px, py, pz = r.sep(r.geo()); k = pz * -1. / dz; t = r.no('TexImage', interpolation='Cubic', extension='REPEAT'); r.poe(t.inputs[0], r.vec((px + dx * k) / ondas.lado, (py + dy * k) / ondas.lado)); T['raios'] = t; c = r.sep(V(r, t.outputs[0]))[0]; d = r.longe(); T['u'] = r.valor(1.); f = r.corta(c - .85, 0., 4.) * r.passo(.9, 3.2, d) * r.f('EXPONENT', d * -.085) * .034; r.mat.cycles.emission_sampling = 'NONE'; mr = r.sai(r.soma(r.transp(), r.emite(r.vec(f * .45, f * .95, f), T['u'])))
    for i, yy in enumerate(np.arange(1.6, 17., .55)): o = objeto(cena, f'raio_{i}', praia.malha_faces('raio', np.array([(-16, yy, -5.), (16, yy, -5.), (16, yy, .0), (-16, yy, .0)]), np.array([[0, 1, 2, 3]])), mr); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    p = Mat('longe_agua'); mp = p.sai(ag.nevoa(p, p.emite((0, 0, 0), 0.))); a = np.linspace(0, 2 * math.pi, 65)[:-1]; i = np.arange(64); j = (i + 1) % 64; o = objeto(cena, 'longe_agua', praia.malha_faces('longe_agua', np.concatenate([np.stack([44 * np.cos(a), 12 + 44 * np.sin(a), 0 * a + h], 1) for h in (-30., 3.)]), np.stack([i, j, j + 64, i + 64], 1)), mp); o.visible_shadow = o.visible_diffuse = False      # fecha o fundo com agua
    n = 2600; g = np.random.default_rng(3); T['cisco'] = np.stack([g.uniform(-4, 4, n), g.uniform(-.5, 9, n), g.uniform(-4., -.6, n)], 1), g.random((n, 3)) * 6.283; me = T['me_cisco'] = bpy.data.meshes.new('cisco'); me.vertices.add(n); praia.atributo(me, 'raio', .0006 * np.exp(g.normal(0, .5, n))); c = Mat('cisco'); mc = c.sai(ag.nevoa(c, c.mistura(c.difuso((.6, .6, .5)), c.passa_luz((.6, .6, .5)), .5))); o = objeto(cena, 'cisco', me); o.modifiers.new('pontos', 'NODES').node_group = praia.grupo_pontos(mc); fala('pronto')
def plano(cena, nome, quadros):
    s = bpy.data.objects['SOL']; s.data.energy *= FORTE; d = s.rotation_quaternion @ praia.Vector((0, 0, 1)); [setattr(v.s, 'default_value', a) for v, a in zip(T['dir'], d)]; T['u'].s.default_value = T['ag'].brilho(cena); T['d'] = d; print('SOL', [round(a, 3) for a in d], 'forca', s.data.energy, flush=True)
def atualiza(cena, t):
    t0 = time.time(); o = T['ondas']; h, sx, sy = o.em(t); c = o.luz(sx, sy); imagem_viva(T['peneira'], 'peneira_%.3f' % t, np.clip(c / FORTE, 0, 1)); b = c.reshape(256, 4, 256, 4).mean((1, 3)); imagem_viva(T['raios'], 'raios_%.3f' % t, b)
    i, j = (np.floor((T[k] / o.lado % 1) * o.n).astype(int) % o.n for k in ('sx', 'sy')); praia.poe_co(T['cima'], T['sx'], T['sy'], h[j, i]); T['cima'].update()
    for me, v, f, k in T['vivos']: a, b = R.sway(v[:, 2], t, f); w = v.copy(); w[:, 0] += k * a; w[:, 1] += k * b; me.vertices.foreach_set('co', w.astype(np.float32).ravel()); me.update()
    p, f = T['cisco']; p = p + .05 * np.sin(t * .7 + f) + np.array([.05, .02, -.012]) * t; T['me_cisco'].vertices.foreach_set('co', p.astype(np.float32).ravel()); T['me_cisco'].update(); print('PREPARA t=%.2f %.1f s' % (t, time.time() - t0), flush=True)
