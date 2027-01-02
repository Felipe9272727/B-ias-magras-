"""x1_mundo_cima: o mundo vazio ao amanhecer, a 2300 m de altura. Terreno em mundo.py (numpy); aqui so malha, material e mar."""
import math, os, time
import numpy as np, bpy
import mundo, praia
from ar import Ar
from pincel import Mat
T = {}; RIO = (.030, .045, .050)


def material_terra(ar):
    m = Mat('mundo'); c = m.attr('cor', 'Vector'); mar, orla, rio, gelo = (m.attr(k) for k in ('mar', 'orla', 'rio', 'gelo')); p = m.geo(); d = m.longe(); perto = 1. - m.passo(7000., 20000., d)
    a, b = m.ruido(p, 1 / 38., 4, .6), m.ruido(p, 1 / 9., 3, .6); c = m.vezes(c, m.num(1., (.45 + 1.1 * a) * (.65 + .7 * b), perto)); n = m.relevo(a * 5. + b * 1.6, 1., m.num(0., .9, perto)); seco = 1. - rio
    s = m.solido(c, m.num(m.num(.12, .92, seco), .55, gelo), n, Specular_IOR_Level=m.num(.5, .22, seco)); return m.sai(ar.nevoa(m, s, .25 + 1.5 * m.passo(.40, .66, m.ruido(p, 1 / 2600., 4, .55))))
def material_mar(ar):
    m = Mat('mar_alto'); orla, t = m.attr('orla'), m.valor(); aberto = m.passo(.52, .66, m.attr('aberto') + .25 * (1. - orla)); T['t'] = t; p = m.geo(); x, y, z = m.sep(p); d = m.longe(); n = m.relevo(m.ruido(m.vec(x + t * 5., y, t * .35), 1 / 26., 5, .62) * 3.2 + m.ruido(m.vec(x, y + t * 3., t * .5), 1 / 7., 3, .6) * .8, 1., m.reta(2500., 16000., d, .75, .22)); F = m.fresnel(n)
    raso = m.passo(.03, .42, 1. - orla); cor = m.cor((.006, .026, .040), (.030, .085, .085), raso); agua = m.mistura(m.difuso(cor), m.brilho((1, 1, 1), m.reta(2500., 15000., d, .10, .24), n), F)
    q = m.ruido(p, 1 / 420., 3, .5); fase = (1. - orla) * 9. + q * 3.4 + t * .085; serra = m.f('FRACT', fase); faixa = m.passo(.62, .97, serra) * (1. - m.passo(.97, 1., serra)); quebra = aberto * m.passo(.16, .34, 1. - orla) * m.passo(.46, .58, m.ruido(p, 1 / 130., 4, .62) + .14 * m.passo(.35, .5, 1. - orla)); renda = m.passo(.30, .62, m.ruido(p, 1 / 11., 4, .65)); beira = m.passo(.44, .50, 1. - orla) * (.25 + .55 * aberto)
    esp = m.corta(m.corta(faixa * quebra + beira) * (.35 + .65 * renda)); return m.sai(ar.nevoa(m, m.mistura(agua, m.difuso((.78, .80, .80)), esp), .7))


def monta(cena, op, plano):
    t0 = time.time(); d = float(op.get('detalhe', 1)) ** .5; M = T['M'] = mundo.Mundo(os.path.join(os.environ['PH'], 'mundo.npz')); ar = T['ar'] = Ar(cena, 60000., 900., 2300., rente=.36, alto_rente=110.); cena.cycles.transparent_max_bounces = 16
    x, y, r, q = mundo.leque(int(2100 * d), int(3200 * d)); h, cor, e = M(x, y, r); h = h - q; me = praia.malha_grade('mundo', *x.shape); praia.poe_co(me, x, y, h); praia.atributo(me, 'cor', cor.reshape(-1, 3)); [praia.atributo(me, k, e[..., i].ravel()) for i, k in enumerate(('mar', 'orla', 'rio', 'gelo'))]; me.update(); me.materials.append(material_terra(ar)); cena.collection.objects.link(bpy.data.objects.new('mundo', me)); print('MUNDO', x.shape, round(time.time() - t0), 's', flush=True)
    x, y, r, q = mundo.leque(int(1300 * d), int(2000 * d), r0=700.); me = T['mar'] = praia.malha_grade('mar_alto', *x.shape); T['xy'] = x, y, r, q; [praia.atributo(me, k, M._le(a, x, M.costa(x, y)).ravel()) for k, a in (('orla', M.praia), ('aberto', M.orla2))]; me.materials.append(material_mar(ar)); cena.collection.objects.link(bpy.data.objects.new('mar_alto', me)); g = np.random.default_rng(4); T['ondas'] = [(a, 2 * math.pi / c, .0026 * c ** .9, f) for a, c, f in zip(g.normal(2.2, .45, 24), np.geomspace(60, 210, 24), g.random(18) * 6.28)]
def plano(cena, nome, quadros): T['ar'].ceu()
def atualiza(cena, t):
    x, y, r, q = T['xy']; z = np.zeros(x.shape, np.float32); some = (1 - mundo.sobe(6e3, 16e3, r)) * .8
    for a, k, h, f in T['ondas']: z += (h * np.cos(k * (x * math.cos(a) + y * math.sin(a)) - math.sqrt(9.81 * k) * t + f)).astype(np.float32)
    praia.poe_co(T['mar'], x, y, z * some - q); T['mar'].update(); T['t'].s.default_value = t
