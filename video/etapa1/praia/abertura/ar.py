"""O ar entre a lente e as coisas, feito dentro do material (barato e sem grao). A cor do ar sai do proprio ceu, na direcao em que se olha, como em praia.py."""
import math
from pincel import Mat, Grupo, V
import praia


class Ar:
    """nevoa(m, s): o material `s` visto atraves do ar. alcance = metros ate sumir 63%; H = altura em que o ar sujo cai a 37%; olho = altura da camera"""
    ceu = praia.Praia.ceu
    def __init__(a, cena, alcance, H, olho, rente=0., alto_rente=70., tinta=1.):
        a.cena, a.com_ceu, a.fala = cena, False, lambda *x: print('[ar]', *x, flush=True); g = a.g = Grupo('ar_longe', (('cor', 'Shader'), ('mais', 'Float')), (('cor', 'Shader'),)); a.olho = g.valor(olho); d = g.longe(); x, y, z = g.sep(g.vm('SCALE', g.geo('Incoming'), -1.)); pz = g.sep(g.geo())[2] + d * d / (2 * 6371000 / .87)      # altura de verdade: a Terra e redonda
        dz = a.olho - pz; dz = g.cor(dz, 1., g.f('LESS_THAN', g.f('ABSOLUTE', dz), 1.)); dz = g.sep(dz)[0]; e = lambda h: g.f('EXPONENT', h / -H); k = g.f('ABSOLUTE', (e(pz) - e(a.olho)) * H / dz); tau = d * k / alcance
        bruma = e(pz * (H / alto_rente)) * rente * g.entra('mais') * (1. - g.f('EXPONENT', d / -6000.)); tau = tau + g.corta(bruma, 0., 3.)
        r, v, b = (1. - g.f('EXPONENT', tau * -q) for q in (.92, 1., 1.16)); u = g.f('ARCTAN2', y, x) / (2 * math.pi) + .5; t = g.no('TexImage', interpolation='Linear', extension='REPEAT'); g.poe(t.inputs[0], g.vec(u, .5)); a.no_ar = t; cr, cg, cb = g.sep(V(g, t.outputs[0])); preto = g.emite((0, 0, 0), 0.); g.sai(cor=g.soma(g.mistura(g.entra('cor'), preto, v), g.emite(g.vec(cr * r * tinta, cg * v * tinta, cb * b * tinta))))
    def nevoa(a, m, s, mais=1.): m.mat.cycles.emission_sampling = 'NONE'; return m.usa(a.g, cor=s, mais=mais)['cor']
