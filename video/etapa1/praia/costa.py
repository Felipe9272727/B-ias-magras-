"""A forma da praia dos Kravi, so numpy (serve para a pata, para a malha e para o bloco do chao). Metros e segundos.

    import costa; costa.usa('agua')        onde fica a origem do mundo: 'agua' (na beira, z = 0) ou 'toca' (no buraco da cena A, areia alta)
    costa.altura(x, y, t)   costa.normal(x, y, t)     o chao liso de grao, para a pata pisar
    costa.agua(x, y, t)                               metros de agua em cima dele (0 quando seco ou so molhado)
    costa.dobra(x, y)                                 quanto somar na altura da areia do bloco CHAO para ela seguir a praia e sumir embaixo da minha a ~6 m do buraco

Mundo: +Y e o eixo da camera (azimute 325 em La Tejita, sul de Tenerife), o mar fica em -X.
Praia: s = metros subindo a praia a partir da linha d'agua parada; l = metros ao longo dela."""
import math
import numpy as np
import onda as O
lad, sobe = O.lad, O.sobe
FI = math.radians(6.8); CF, SF = math.cos(FI), math.sin(FI)
ORIGENS = dict(agua=4.0, toca=11.2)                      # metros da origem ate a linha d'agua parada
S0, NIVEL, COSTA, ONDE = 0., 0., None, ''                # quem preenche e usa()
EMENDA = (5.0, 7.0)                                      # m do buraco: a areia do bloco CHAO some embaixo da minha entre estes raios


class Costa:
    """linha d'agua: reta perto da camera, depois a curva real da baia (Copernicus)"""
    def __init__(c, S0):
        P = np.array([(-S0 / CF + SF / CF * a, a) for a in (-60, -40, -20, 0, 20, 40)] + [(a - (S0 - 3.2) / CF, b) for a, b in ((3.4, 65), (-.9, 103), (-25, 154), (-60, 204), (-124, 284), (-223, 399), (-370, 532), (-505, 594), (-662, 628), (-900, 650))], float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); R = []
        for i in range(1, len(Q) - 2):
            a, b, d, e = Q[i - 1:i + 3]; d1, d2, d3 = (np.linalg.norm(v - u) ** .5 for u, v in ((a, b), (b, d), (d, e))); m1 = ((b - a) / d1 - (d - a) / (d1 + d2) + (d - b) / d2) * d2; m2 = ((d - b) / d2 - (e - b) / (d2 + d3) + (e - d) / d3) * d2; u = np.linspace(0, 1, 200, endpoint=False)[:, None]
            R.append((2 * b - 2 * d + m1 + m2) * u ** 3 + (-3 * b + 3 * d - 2 * m1 - m2) * u ** 2 + m1 * u + b)
        R = np.vstack(R); L = np.r_[0, np.cumsum(np.hypot(*np.diff(R, axis=0).T))]; l = np.arange(0, L[-1], .25); x = np.interp(l, L, R[:, 0]); y = np.interp(l, L, R[:, 1]); k = np.argmin(x * x + y * y); c.l = l - l[k] + x[k] * SF + y[k] * CF; c.x, c.y = x, y; n = np.hypot(np.gradient(x), np.gradient(y)); c.tx, c.ty = np.gradient(x) / n, np.gradient(y) / n
    def em(c, l): return [np.interp(l, c.l, v) for v in (c.x, c.y, c.tx, c.ty)]
    def lugar(c, s, l): x, y, tx, ty = c.em(l); return x + s * ty, y - s * tx
    def beira(c, x, y):
        x = np.asarray(x, float); y = np.asarray(y, float); l = np.interp(y, c.y, c.l)
        for _ in range(6): cx, cy, tx, ty = c.em(l); l = l + np.clip((x - cx) * tx + (y - cy) * ty, -30, 30)
        cx, cy, tx, ty = c.em(l); return (x - cx) * ty - (y - cy) * tx, l


_sp = np.arange(-60, 420, .02); _inc = np.where(_sp < 0, 0, .119 - .107 * sobe(6.6, 9.4, _sp) + .11 * sobe(21, 30, _sp) * (1 - sobe(36, 46, _sp))); _inc[_sp < 0] = 0; _zp = np.cumsum(_inc) * .02; _zp -= np.interp(0., _sp, _zp)      # zero na linha d'agua: areia e agua usam o mesmo leito
def perfil(s): s = np.asarray(s); return np.where(s < 0, O.fundo(s), np.interp(s, _sp, _zp))
def usa(onde):
    global S0, NIVEL, COSTA, ONDE; S0 = ORIGENS[onde]; NIVEL = -float(perfil(np.array(S0))); COSTA = Costa(S0); ONDE = onde
usa('agua')
def lugar(s, l): x, y = COSTA.lugar(s, l); return float(x), float(y)


TAM = dict(lava=(.34, .334, .192), pedra_preta=(1.70, 2.39, .607), crista_preta=(1.18, 3.28, .331), matacao=(2.735, 2.274, .89), laje=(1.824, 1.393, .902), campo=(8., 12., 1.49), afloramento=(10., 8.75, 2.29), lava2=(6., 5., 3.32), seixos=(3., 2.52, .606))
# pedra: peca, s, l, giro z, tombo x, tombo y, tamanho, quanto aparece acima do chao ou da agua (m), claridade. O resto fica enterrado.
ROCHAS = [('lava', 4.2454, 1.0666, 40, 8, -6, .225, .0270, .075), ('lava', 4.1798, 0.9832, 200, 170, 12, .155, .0185, .070), ('lava', 4.3127, 1.0091, 310, -14, 20, .075, .0095, .080), ('lava', 4.44, .98, 120, 20, 160, .17, .018, .075), ('lava', 4.72, 1.75, 15, 5, 175, .42, .045, .070), ('lava', 4.98, 2.25, 260, -8, 14, .85, .095, .075), ('lava', 5.25, 2.65, 20, 160, 5, .5, .05, .07),
          ('lava', 3.5, 4.6, 75, 12, 9, .62, .07, .060), ('lava', 3.0, 11.6, 260, -8, 14, 1.5, .17, .058), ('lava', 3.6, 12.4, 20, 160, 5, 1.1, .12, .058), ('lava', 5.9, 6.2, 80, 30, 8, .9, .09, .075), ('seixos', 6.3, 12.5, 210, 0, 0, .8, .26, .080), ('pedra_preta', 2.75, 15.9, 30, 0, 6, 1.3, .50, .060), ('crista_preta', 2.6, 21., 100, 4, 0, 1.5, .34, .058), ('matacao', 5.2, 19., 200, 0, 0, .8, .46, .070), ('laje', .6, 31., 60, 6, -8, 1.7, .8, .052), ('matacao', -.6, 36., 20, 0, 4, 1.2, .75, .056),
          ('afloramento', 1.5, 60., 150, 0, 0, 1.15, 1.7, .052), ('lava2', -3., 64., 190, 0, 0, .8, 1.5, .052), ('campo', -9., 72., 35, 3, 0, 1.25, 1.35, .050), ('afloramento', -13., 78., 300, 0, 0, .9, 1.3, .060), ('afloramento', 6., 76., 20, 0, 0, 1.5, 2.1, .052),
          ('lava', 6.6, -7.4, 130, 8, 20, 1.3, .14, .075), ('lava', 4.9, -7.0, 250, -170, 8, .4, .04, .08), ('matacao', 7.6, -6.3, 90, 0, 0, .35, .2, .075), ('lava', 5.2, 5.25, 80, 30, 8, .14, .015, .07)]
PEDRAS = [(a[1], a[2], .24 * (TAM[a[0]][0] + TAM[a[0]][1]) * a[6]) for a in ROCHAS if TAM[a[0]][0] * a[6] < 2.6]      # (s, l, raio) das que cabem na malha fina: a agua cava em volta
TOCAS = ((6.05, 2.35, .050, .6), (6.9, 4.6, .060, 2.2), (6.5, 7.4, .045, -.9), (7.6, -5.6, .055, 1.4))      # buracos rasos na areia alta: s, l, raio, lado do monte
def relevo(s, l):
    """tudo o que nao e rampa lisa: risco de agua que desceu, marca das ondas velhas, ondulacao de vento, duna, buraco, cova em volta da pedra"""
    a, b, c, d = lad('calombo'), lad('mancha'), lad('duna'), lad('lobinho'); acima = s - O.mare(l); alto = sobe(-.05, .45, acima); z = (1 - alto) * (.00045 * a(s * .30, l * 1.6) + .0016 * b(s * .5, l * .5) * sobe(.5, 2.5, s))
    for i in (0, 1, 2): z = z + .0013 * np.exp(-np.square(np.clip((s - O.alcance(i, l)) / .008, -9, 9))) * (.55 + .45 * np.clip(d(l, 3. * i), -1, 1.5))
    z = z + .0042 * np.exp(-np.square(np.clip((acima + .03) / .03, -9, 9)))                                      # crista da mare cheia
    vento = sobe(1.0, 2.6, acima); fase = (s * .42 + l * .91) / .092 * 2 * np.pi + 2.2 * b(s * .9, l * .9) + .7 * a(s * .6, l * .6); vento = vento * (ONDE != 'toca'); z = z + vento * .0036 * (np.sin(fase) + .30 * np.sin(2 * fase + .9)) * np.clip(.55 + .45 * b(s * .7 + 3, l * .7), .05, 1.4)
    z = z + alto * (.0024 * a(s, l) + .010 * b(s * .6, l * .6) * sobe(.2, 1.5, acima)) + .10 * c(s, l) * sobe(9., 26., s) + .22 * c(s * .5, l * .5 + 9) * sobe(20., 34., s)
    for ps, pl, r in PEDRAS: d_ = np.hypot(s - ps, l - pl) / r; z = z - .14 * r * np.exp(-np.square((d_ - 1.02) / .34)) + .05 * r * np.exp(-np.square((d_ - 1.75) / .35))
    for ps, pl, r, g in TOCAS:
        ds, dl = s - ps, l - pl; d_ = np.hypot(ds, dl) / r * (1 + .10 * a(s * 2, l * 2)); lado = (ds * np.cos(g) + dl * np.sin(g)) / r; z = z - 1.05 * r * (1 - sobe(.35, 1.1, d_)) + .16 * r * np.exp(-np.square((d_ - 1.35) / .30)); m = np.exp(-np.square((lado - 2.1) / .9) - np.square((d_ - 2.1) / .9)); z = z + .42 * r * m * (1 + .35 * np.clip(d(s * 6, l * 6), -1.5, 2))
    return z


def altura_sl(s, l):
    z = NIVEL + perfil(s); k = 1.
    if ONDE == 'toca': k = sobe(5.0, 7.0, np.hypot(np.asarray(s) - S0, l))
    z = z + k * relevo(s, l)
    return z + onda_do_chao(s, l) if ONDE == 'toca' else z
def onda_do_chao(s, l):
    """a marca de vento do bloco CHAO (a mesma conta, chao.marca_de_vento) seguindo de onde a dele some (4,4 a 5,6 m do buraco) ate 9,5 m; dali em diante ela e so pintada, porque a malha abre"""
    import chao
    s, l = np.broadcast_arrays(np.asarray(s, float), np.asarray(l, float)); r = np.hypot(s - S0, l); z = np.zeros(s.shape); m = (r > 4.4) & (r < 9.5)
    if not m.any(): return z
    x, y = COSTA.lugar(s[m], l[m]); onda = chao.marca_de_vento(x, y) if hasattr(chao, 'marca_de_vento') else .0078 * np.prod(chao._onda(x, y), 0); z[m] = onda * sobe(4.4, 5.6, r[m]) * (1 - sobe(7.5, 9.5, r[m])) * sobe(1.0, 2.6, s[m] - O.mare(l[m])); return z
def some(x, y):
    """0 perto do buraco, 1 longe; a passagem tem borda torta para ninguem achar a emenda"""
    return sobe(EMENDA[0], EMENDA[1], np.hypot(x, y) + .45 * lad('mancha')(x, y) + .22 * lad('calombo')(x, y) + .14 * lad('calombo')(x * 4.3 + 7., y * 4.3))
def dobra(x, y):
    """metros para somar na altura da areia do bloco CHAO: nada ate 1,2 m do buraco, depois a forma da praia; alem da emenda ela mergulha"""
    x = np.asarray(x, float); y = np.asarray(y, float); s, l = COSTA.beira(x, y); d = np.hypot(x, y); return (NIVEL + perfil(s)) * sobe(1.2, 4., d) - .04 * sobe(.5, 1., some(x, y)) - 1.5 * sobe(6.5, 8.5, d)      # a minha tem duna e a dele nao: 4 cm nao bastavam, e de longe a dele aflorava em manchas. As plantas e pedras dele acabam em 6,4 m
def minha(x, y):
    """a minha areia: igual a altura, so que perto do buraco ela mergulha embaixo da areia do bloco CHAO. No meio da passagem as duas tem a mesma altura"""
    z = altura(x, y); return z if ONDE != 'toca' else z - .04 * (1 - sobe(0., .5, some(x, y)))
def altura(x, y, t=0.): s, l = COSTA.beira(x, y); return altura_sl(s, l)
def normal(x, y, t=0., e=.004):
    x = np.asarray(x, float); y = np.asarray(y, float); n = np.stack([altura(x - e, y) - altura(x + e, y), altura(x, y - e) - altura(x, y + e), np.full(x.shape, 2 * e)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def agua(x, y, t):
    """metros de agua em cima do chao liso neste ponto (0 quando seco ou so molhado)"""
    s, l = COSTA.beira(x, y); s = np.asarray(s, np.float32); l = np.asarray(l, np.float32); W = O.na_rampa(l, t); h = np.zeros(s.shape, np.float32)
    for o in W: h = np.where(s < o.frente, np.maximum(o.lamina(s), 0), h)
    return np.maximum(h, O.mar(s, l, t)[0] - O.fundo(s) if np.any(s < .6) else 0) * (s < 8)
