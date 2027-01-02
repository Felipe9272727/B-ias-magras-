"""Cameras dos planos sem bicho da abertura. Um plano por vez: quem manda e a variavel PLANO (abertura.sh). Todos comecam em t = 0 e tem 12 quadros de sobra."""
import math, os
import numpy as np
SOL = dict(hdri='autumn_field_puresky', azimute=225, pontos=2.3, compensa=0., rebate=0.)
LUZES = dict(m_costa=SOL, x1_mundo_cima=dict(SOL, hdri='syferfontein_6d_clear_puresky', azimute=45, pontos=2.0), m_sol_nasce=dict(SOL, hdri='qwantani_sunrise_puresky', azimute=90 + 64, pontos=.6, compensa=-.25), m_junco=dict(SOL, hdri='kloofendal_38d_partly_cloudy_puresky', azimute=200, pontos=2.1), m_floresta=dict(SOL, hdri='syferfontein_18d_clear_puresky', azimute=48, pontos=1.7), n0_olho=dict(SOL, hdri='kloofendal_overcast_puresky', azimute=-60, pontos=1.9), o0_olho=dict(SOL, hdri='kloofendal_48d_partly_cloudy_puresky', azimute=-75, pontos=1.9), m_recife=dict(SOL, hdri='kloofendal_48d_partly_cloudy_puresky', azimute=65, pontos=1.9, compensa=.55))
QUADROS = dict(m_costa=153, x1_mundo_cima=207, m_recife=174, m_junco=156, m_floresta=238, m_sol_nasce=184, n0_olho=29, o0_olho=39)
PLANO = os.environ.get('PLANO', 'm_costa'); LUZ = LUZES.get(PLANO, SOL); PLANOS = [(PLANO, 0., (QUADROS[PLANO] + 12) / 30.)]; SENSOR = 24.89


JUNCO = -61.                # para onde olha o campo de junco, em graus a partir do norte


def treme(t, k, n=3): return sum(math.sin(t * (1.1 + .83 * i) + 2.4 * i + k) / (1 + i) for i in range(n)) / 1.6      # balanco lento de quem voa: nunca parado, nunca aos trancos
def olha(pos, gira, desce, mm, foco=30., abertura=16):
    g, p = math.radians(gira), math.radians(desce); d = (math.sin(g) * math.cos(p), math.cos(g) * math.cos(p), -math.sin(p)); ponto = lambda f: tuple(a + f * b for a, b in zip(pos, d)); return dict(pos=tuple(pos), alvo=ponto(1.), mm=mm, abertura=abertura, foco=ponto(foco), sensor=SENSOR)

_l = np.arange(-20, 60, .5); _s = np.interp(_l, (-20, -7, 6, 12, 17, 21, 27, 40), (4.9, 4.8, 4.75, 4.55, 4.0, 3.95, 4.5, 4.8)); CAMINHO_COSTA = _l, np.convolve(np.r_[[_s[0]] * 12, _s, [_s[-1]] * 12], np.hanning(27)[1:-1] / np.hanning(27).sum(), 'same')[12:-12]      # passa entre a pedra grande e a agua


def m_costa(t):
    import costa as C                                                                  # a praia toda e vista por um olho pequeno: voando a 80 cm do chao, a onda de 25 cm fica do tamanho de uma onda de verdade
    l = -7. + 7.2 * t; s = float(np.interp(l, *CAMINHO_COSTA)); x, y = C.COSTA.lugar(s, l); return olha((float(x), float(y), C.NIVEL + float(C.perfil(np.array(s))) + 1.30 + .07 * treme(t, 1.)), 1. + .9 * t + .5 * treme(t, 3.), 7.5 + .4 * treme(t, 5.), 20, 12.)
def x1_mundo_cima(t): d = 250. * t - 1500.; g = math.radians(-44.); return olha((d * math.sin(g), d * math.cos(g), 2300. + 12. * treme(t, 2.)), -46.5 + .75 * t + .25 * treme(t, 4.), 9.6 - .15 * t, 21, 9000.)
def m_recife(t): y = .1 + .56 * t; return olha((.55 * math.sin(.30 * y + .4) + .03 * y + .02 * treme(t, 0.), y, -2.78 + .045 * treme(t, 2.) + .012 * t), 4. - 1.3 * t + .8 * treme(t, 4.), 7.5 - .25 * t + .5 * treme(t, 1.), 18, 3.2, 8)
def m_sol_nasce(t):
    import costa as C
    s = 5.35 - .055 * t; x, y = C.COSTA.lugar(s, .30 + .05 * t); return olha((float(x), float(y), C.NIVEL + float(C.perfil(np.array(s))) + .27 + .012 * t + .006 * treme(t, 2.)), -61. + .25 * t + .2 * treme(t, 1.), 5.2 - .15 * t, 30, 2.6, 8)
def m_junco(t): g = math.radians(JUNCO); d = .95 * t; return olha((d * math.sin(g), d * math.cos(g), 1.72 + .05 * t + .03 * treme(t, 1.)), JUNCO - 2.5 + .8 * t + .5 * treme(t, 3.), 4.2 - .2 * t + .4 * treme(t, 5.), 24, 7., 11)
def m_floresta(t): return olha((.35 * treme(t, 2.) + .12 * t, 1.25 * t, 15.6 - .30 * t + .10 * treme(t, 1.)), -3. + .75 * t + .4 * treme(t, 3.), 11.5 - .25 * t + .3 * treme(t, 5.), 24, 40.)
def n0_olho(t): return olha((.0125 - .006 * t + .0004 * treme(t, 1.), -.600 + .020 * t, .0045 + .0004 * treme(t, 3.)), -.25 * t, .3, 85, .555 - .02 * t, 16)
def o0_olho(t): return olha((.0035 - .0030 * t + .0002 * treme(t, 1.), -.262 + .016 * t, .0010 + .0002 * treme(t, 3.)), .5 * t, .2, 100, .2605 - .016 * t, 25)
def camera(nome, t, corpo): return globals()[nome](t)
