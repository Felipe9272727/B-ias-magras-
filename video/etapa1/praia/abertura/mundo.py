"""O mundo visto do alto, so numpy: relevo real do sul da Islandia encolhido na horizontal, com campo, floresta, deserto claro e gelo pintados por cima. Metros; +Y = norte, origem no mar, embaixo da camera."""
import math
import numpy as np
SEM = 9.6                                   # escolhida olhando o mapa: baia no meio, ponta dos dois lados
ENCOLHE, SOBE = .60, 1.45                     # o relevo fica mais perto e mais alto: o gelo precisa aparecer no fundo do quadro
LON0, LAT0 = -17.98, 63.4275                   # origem
RT = 6371000 / .87


def sobe(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def _gira(i, j, k): h = (i * 374761393 + j * 668265263 + k * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffff) * (2 * math.pi / 65536)
def ruido(x, y, k=0):
    """ruido de gradiente, de -1 a 1, sem ladrilho"""
    i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); a, b = (x - i).astype(np.float32), (y - j).astype(np.float32); u, v = a * a * a * (a * (a * 6 - 15) + 10), b * b * b * (b * (b * 6 - 15) + 10)
    def canto(di, dj): g = _gira(i + di, j + dj, k).astype(np.float32); return np.cos(g) * (a - di) + np.sin(g) * (b - dj)
    return 1.5 * ((canto(0, 0) * (1 - u) + canto(1, 0) * u) * (1 - v) + (canto(0, 1) * (1 - u) + canto(1, 1) * u) * v)
def fbm(x, y, k=0, n=5, cai=.5):
    s, a, t = 0., 1., 0.
    for q in range(n): s = s + a * ruido(x, y, k + q); t += a; a *= cai; x, y = (x * .8253 - y * .5646) * 2.03 + 11.3, (x * .5646 + y * .8253) * 2.03 + 7.1
    return s / t
def borra(a, r):
    for ax in (0, 1):
        for _ in range(2): c = np.cumsum(np.concatenate([np.repeat(np.take(a, [0], ax), r + 1, ax), a, np.repeat(np.take(a, [-1], ax), r, ax)], ax), ax, dtype=np.float64); n = a.shape[ax]; a = ((np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, np.arange(n), ax)) / (2 * r + 1)).astype(np.float32)
    return a


class Mundo:
    def __init__(m, arq):
        d = np.load(arq); m.z = d['z'].astype(np.float32) / 10; m.lon0, m.lat0, (m.du, m.dv) = float(d['lon0']), float(d['lat0']), d['passo']; mar = (m.z < .25).astype(np.float32); m.mar = borra(mar, 1); m.orla = borra(mar, 9); m.praia = borra(mar, 13); m.orla2 = borra(mar, 40); m.alto = borra(m.z, 6); m.meio = borra(m.z, 28); m.largo = borra(m.z, 45)
    def _le(m, a, x, y):
        u = (LON0 + x / ENCOLHE / (111320 * math.cos(math.radians(63.5))) - m.lon0) / m.du - .5; v = (m.lat0 - LAT0 - y / ENCOLHE / 111320) / m.dv - .5; v = np.abs(v); u = np.clip(u, 0, a.shape[1] - 1.01); v = np.clip(v, 0, a.shape[0] - 1.01); i, j = u.astype(int), v.astype(int); p, q = (u - i).astype(np.float32), (v - j).astype(np.float32); return (a[j, i] * (1 - p) + a[j, i + 1] * p) * (1 - q) + (a[j + 1, i] * (1 - p) + a[j + 1, i + 1] * p) * q
    def costa(m, x, y):
        """a costa de verdade e quase reta: aqui o mapa entorta perto do mar e ganha baia e ponta. Devolve o y onde ler o relevo"""
        beira = 1 - sobe(5000., 12000., y); return y + beira * (2500. * ruido(x / 3300. + SEM, y / 9000., 301) + 900. * ruido(x / 1400., y / 2600., 302) + 190. * ruido(x / 560., y / 700., 303) + 70. * ruido(x / 210., y / 260., 304))
    def __call__(m, x, y, r):
        """altura, cor (linear), e (mar, orla, mata, gelo) em cada ponto; r = distancia ate a camera, para apagar o detalhe que nao se ve"""
        yb = m.costa(x, y); k = x / 1000., y / 1000.; z = m._le(m.z, x, yb); alto, largo = m._le(m.alto, x, yb), m._le(m.largo, x, yb); mar, orla, orla2 = m._le(m.mar, x, yb), m._le(m.orla, x, yb), m._le(m.orla2, x, yb); g, f, e = fbm(k[0] / 9, k[1] / 9, 1), fbm(k[0] / 2.2, k[1] / 2.2, 20, 6), fbm(k[0] / .42, k[1] / .42, 40, 4)
        incl = np.hypot(m._le(np.abs(np.gradient(m.alto, axis=1)), x, yb), m._le(np.abs(np.gradient(m.alto, axis=0)), x, yb)) / 22.; perto = 1 - sobe(9e3, 22e3, r)
        terra = 1 - sobe(.40, .60, m._le(m.praia, x, yb) + .05 * e); praia = sobe(.004, .10, orla2 + .05 * f + .02 * e) * terra * (1 - sobe(25, 60, z)); praia = np.maximum(praia, sobe(.25, .5, f - .5 * g) * sobe(0., .02, orla2) * terra * (1 - sobe(12, 30, z)) * .8)
        dx, dy = (x + 5200.) / 6500., (y - 12800.) / 5200.; deserto = sobe(.25, -.25, dx * dx + dy * dy - 1 + .9 * f + .5 * g) * terra * (1 - praia) * (1 - sobe(110, 230, z))
        frio = z + 150 * f + 90 * g; fino = fbm(k[0] / .9, k[1] / .9, 310, 5); gelo = sobe(.40, .60, (z + 200 * sobe(560, 700, largo) - 560) / 760. + .55 * fino + .22 * f - .75 * sobe(.30, .80, incl + .2 * fino) + .1); mata = sobe(-.18, .12, .55 * f + .8 * g + .55 * sobe(20, 140, z) - .12 + .45 * sobe(-9000, -14000, x)) * terra * (1 - praia) * (1 - deserto) * (1 - sobe(330, 470, frio)) * (1 - sobe(.55, .85, incl)) * (1 - gelo)
        rocha = np.maximum(sobe(.28, .60, incl + .12 * f), sobe(380, 620, frio)) * (1 - gelo) * terra
        copa = ruido(x / 17., y / 17., 60) * .6 + ruido(x / 9., y / 9., 61) * .4; duna = np.abs(ruido(x / 340. + 1.2 * f, y / 150. + .8 * g, 70)); longe = sobe(18e3, 34e3, r); alto = alto * (1 - longe) + m._le(m.meio, x, yb) * longe; h = alto * (SOBE + 1.5 * sobe(15e3, 34e3, r)) + (z - alto) * (1.25 - .55 * sobe(9e3, 20e3, r)) + 9. * f * sobe(.05, .3, incl) + 26 * e * sobe(.2, .6, incl) + mata * (9 + 8. * copa * perto) + deserto * (16 * (1 - duna) ** 2 + 2.) + terra * 1.2 * e; h = (h + 3.) * terra - (1 - terra) * 14.
        c = lambda *v: np.array(v, np.float32); mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]; u = e * .5 + .5; cor = mix(c(.085, .105, .030), c(.215, .185, .065), np.clip(u + .5 * f, 0, 1)); cor = mix(cor, c(.50, .385, .235) * (.86 + .28 * duna[..., None]), deserto); cor = mix(cor, mix(c(.014, .030, .010), c(.034, .056, .016), np.clip(u + .6 * copa * perto, 0, 1)), mata)
        cor = mix(cor, mix(c(.060, .050, .043), c(.115, .092, .072), np.clip(.5 + .8 * f + .4 * e, 0, 1)), rocha); cor = mix(cor, mix(c(.012, .0115, .013), c(.028, .026, .027), u), praia); cor = mix(cor, mix(c(.62, .72, .82), c(.84, .86, .88), np.clip(.6 + f, 0, 1)), gelo)
        fio = np.abs(ruido(x / 2600. + .5 * f, y / 700. + .9 * f, 90)) ; rio = (1 - sobe(.0, .035, fio)) * terra * (1 - sobe(25, 70, z)) * (1 - deserto); cor = mix(cor, c(.030, .045, .050), rio * .9); m.aberto = orla2; return h.astype(np.float32), cor.astype(np.float32), np.stack([1 - terra, orla, rio, gelo], -1).astype(np.float32)


def leque(nr, na, a0=-108., a1=12., r0=900., r1=78000.): r = np.geomspace(r0, r1, nr)[:, None]; a = np.radians(np.linspace(a0, a1, na))[None]; return r * np.sin(a), r * np.cos(a), np.broadcast_to(r, (nr, na)), r * r / 2 / RT
