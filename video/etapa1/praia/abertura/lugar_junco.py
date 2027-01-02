"""m_junco: o campo de junco, no meio do mesmo mundo do voo alto, com a calota de gelo atras. Perto, cada haste e um fio que o vento dobra; longe, o campo e malha."""
import math, os, time
import numpy as np, bpy
import cameras, fios, mundo, praia, lugar_mundo
from ar import Ar
from mundo import fbm, ruido, sobe
from pincel import Mat, V
T = {}; AQUI = (-16200., 4800.); GIRA = math.radians(cameras.JUNCO); ALTO = 1.05


def chao(x, y): return 1.5 * fbm(x / 70., y / 70., 201, 3) + .12 * fbm(x / 6., y / 6., 205, 3) - 1.5 * float(fbm(np.zeros(1), np.zeros(1), 201, 3)[0])
def fios_de(cena, nome, me, mat):
    """as arestas da malha `me` (atributos raio e cor) viram cabelo de verdade. So objeto do tipo Curves sai grosso no Cycles; por isso a malha fica escondida e um Curves vazio a le"""
    fonte = bpy.data.objects.new(nome + '_malha', me); cena.collection.objects.link(fonte); fonte.hide_render = True; g = bpy.data.node_groups.new('fios', 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links; z, a, c, r, s, m = (N.new(k) for k in ('NodeGroupOutput', 'GeometryNodeObjectInfo', 'GeometryNodeMeshToCurve', 'GeometryNodeInputNamedAttribute', 'GeometryNodeSetCurveRadius', 'GeometryNodeSetMaterial')); a.transform_space = 'ORIGINAL'; a.inputs['Object'].default_value = fonte; r.data_type = 'FLOAT'; r.inputs['Name'].default_value = 'raio'; m.inputs['Material'].default_value = mat
    L.new(a.outputs['Geometry'], c.inputs['Mesh']); L.new(c.outputs[0], s.inputs['Curve']); L.new(next(q for q in r.outputs if q.name == 'Attribute' and q.enabled), s.inputs['Radius']); L.new(s.outputs[0], m.inputs['Geometry']); L.new(m.outputs[0], z.inputs[0]); h = bpy.data.hair_curves.new(nome); h.materials.append(mat); o = bpy.data.objects.new(nome, h); cena.collection.objects.link(o); o.modifiers.new('fios', 'NODES').node_group = g; return o
def planta(cena, nome, F, mat):
    me = bpy.data.meshes.new(nome); v, e = F.em(0.), F.arestas(); me.vertices.add(len(v)); me.edges.add(len(e)); me.edges.foreach_set('vertices', e.ravel()); me.vertices.foreach_set('co', v.ravel()); praia.atributo(me, 'raio', F.raio); praia.atributo(me, 'cor', F.cor); me.update(); fios_de(cena, nome, me, mat); T.setdefault('fios', []).append((me, F))
def material_fio(ar, luz=.38):
    m = Mat('haste'); c = m.attr('cor', 'Vector'); s = m.mistura(m.solido(c, .48, None, Specular_IOR_Level=.35), m.passa_luz(m.vezes(c, 1.5)), luz); return m.sai(ar.nevoa(m, s, .4))
def cores(n, g, x, y):
    """verde, palha e castanho em manchas"""
    f = np.clip(.5 + .9 * fbm(x / 9., y / 9., 210, 3) + g.normal(0, .22, n), 0, 1)[:, None]; seco = (g.random(n) < .16)[:, None]; c = np.array([.085, .125, .030]) * (1 - f) + np.array([.225, .215, .070]) * f; return np.where(seco, np.array([.36, .275, .130]), c) * g.uniform(.75, 1.2, (n, 1))


def monta(cena, op, plano):
    t0 = time.time(); d = float(op.get('detalhe', 1)); g = np.random.default_rng(21); M = mundo.Mundo(os.path.join(os.environ['PH'], 'mundo.npz')); ar = T['ar'] = Ar(cena, 42000., 900., 2., rente=.22, alto_rente=60.); cena.cycles_curves.shape = 'RIBBONS'; cena.cycles.transparent_max_bounces = 16; base = float(M(np.full((1, 1), AQUI[0]), np.full((1, 1), AQUI[1]), np.full((1, 1), 9e3))[0][0, 0])
    nr, na = int(1700 * d ** .5), int(1900 * d ** .5); r = np.geomspace(.6, 76000., nr)[:, None]; a = (GIRA + np.radians(np.linspace(-46, 46, na)))[None]; x, y = r * np.sin(a), r * np.cos(a); R_ = np.broadcast_to(r, x.shape); h, cor, e = M(x + AQUI[0], y + AQUI[1], np.maximum(R_, 3000.)); k = sobe(500., 2200., R_); perto = chao(x, y); dossel = ALTO * .78 * sobe(26., 60., R_) * (1 + .22 * ruido(x / 1.1, y / 1.1, 220) + .25 * ruido(x / 5., y / 5., 221)); h = (h - base) * k + (perto + dossel) * (1 - k) - r * r / 2 / mundo.RT
    f = np.clip(.5 + .9 * fbm(x / 9., y / 9., 210, 3) * (1 - sobe(200, 900, R_)) + .8 * fbm(x / 160., y / 160., 212, 4), 0, 1)[..., None]; verde = (np.array([.060, .085, .022]) * (1 - f) + np.array([.175, .165, .055]) * f) * (.30 + .70 * sobe(20., 60., R_))[..., None]; kc = sobe(1500., 5200., R_ * (1 + .5 * fbm(x / 1400., y / 1400., 213, 4)))[..., None]; cor = (verde * (1 - kc) + cor * kc).astype(np.float32)
    me = praia.malha_grade('campo', *x.shape); praia.poe_co(me, x, y, h); praia.atributo(me, 'cor', cor.reshape(-1, 3)); [praia.atributo(me, q, (e[..., i] * kc[..., 0]).ravel()) for i, q in enumerate(('mar', 'orla', 'rio', 'gelo'))]; me.update(); me.materials.append(lugar_mundo.material_terra(ar)); cena.collection.objects.link(bpy.data.objects.new('campo', me)); print('CAMPO', x.shape, round(time.time() - t0), 's', flush=True)
    mat = material_fio(ar); cam = np.array([cameras.m_junco(t)['pos'][:2] for t in (0., 5.6)]); n = int(230000 * d); r, a = fios.cunha(n, .5, 95., 46., 1.35, g); x, y = r * np.sin(a + GIRA), r * np.cos(a + GIRA); tufo = ruido(x / .55, y / .55, 230); ok = (tufo + .9 * g.random(n) > -.05); r, x, y = r[ok], x[ok], y[ok]; n = len(r); alt = ALTO * np.exp(g.normal(0, .17, n)) * (1 + .22 * ruido(x / 3.3, y / 3.3, 231)); q = ((cam[0] - cam[1])[None] * 0 + np.stack([x, y], 1)); u = np.clip(((q - cam[0]) @ (cam[1] - cam[0])) / ((cam[1] - cam[0]) @ (cam[1] - cam[0])), 0, 1); dist = np.hypot(*(q - cam[0] - u[:, None] * (cam[1] - cam[0])).T); ok = dist > .38; r, x, y, alt = r[ok], x[ok], y[ok], alt[ok]; n = len(r); raio = .0019 * np.maximum(1., r / 7.) ** .78 * g.uniform(.75, 1.25, n); c = cores(n, g, x, y); z = chao(x, y); planta(cena, 'junco', fios.Fios(np.stack([x, y, z], 1), alt, raio, c, 7, .15, 1., 31), mat)
    i = np.flatnonzero((r < 22) & (g.random(n) < .30)); b = 5; j = np.repeat(i, b); T['flor'] = (i, b, g.normal(0, .010, (len(j), 2, 3)) + np.array([[0, 0, 0], [0, 0, .022]])); me = bpy.data.meshes.new('flor'); N = len(j) * 2; me.vertices.add(N); me.edges.add(len(j)); me.edges.foreach_set('vertices', np.arange(N, dtype=np.int32)); praia.atributo(me, 'raio', np.repeat(.0032 * np.maximum(1, r[j] / 9) ** .7, 2)); praia.atributo(me, 'cor', np.repeat(np.array([.105, .058, .026]) * g.uniform(.7, 1.5, (len(j), 1)), 2, 0)); fios_de(cena, 'flor', me, mat); T['me_flor'] = me; print('JUNCO', n, 'hastes', len(i), 'com flor', round(time.time() - t0), 's', flush=True)
def plano(cena, nome, quadros): T['ar'].ceu()
def atualiza(cena, t):
    t0 = time.time()
    for me, F in T['fios']: v = F.em(t); me.vertices.foreach_set('co', v.ravel()); me.update()
    i, b, d = T['flor']; p = v.reshape(F.N, F.n, 3)[i][:, 5]; T['me_flor'].vertices.foreach_set('co', (np.repeat(p, b, 0)[:, None] + d).astype(np.float32).ravel()); T['me_flor'].update(); print('PREPARA t=%.2f %.1f s' % (t, time.time() - t0), flush=True)
