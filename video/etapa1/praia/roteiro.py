"""O que acontece nos tres planos da praia na demo: ondas, caminho do bicho e cameras. So numpy e math.
Hora = segundos da demo para (a) e (b), que sao a mesma cena sem corte no tempo; (c) tem a hora dele.
  a  0 a 6    praia larga, o bicho sai da agua andando de lado; uma onda sobe ate ele e volta
  b  6 a 10   rente ao chao: a pata pisa na areia, a proxima onda cobre a primeira marca e para antes da segunda
  c  38 a 45  do chao liso do buraco ate a praia inteira, vazia"""
import math
import numpy as np
import costa as C, onda as O

SENSOR = 24.89
LUZ = dict(hdri='autumn_field_puresky', azimute=225, pontos=2.3, compensa=0., rebate=0.); VISUAL = 'AgX - High Contrast'      # fixado para a demo inteira: cartao de 18% ao sol = 118 em 255
PLANOS = [('a', 0, 6), ('b', 6, 10), ('rente', 13, 15), ('mare', 16, 18), ('emenda', 60, 62), ('alto', 62, 64)]      # 'emenda' e so prova: 9 cm do chao, olhando o lugar onde a areia do CHAO vira a minha
AFUNDA = .0095                                 # m que a ponta entra na areia umida
UMIDA = .245                                   # ate este x (no caminho do bicho) a areia esta encharcada: a marca da pata enche de agua; dai em diante, nao
# (hora em que chega na linha d'agua, ate onde deve subir na frente do bicho (x em metros, no caminho dele), semente)
CAMINHO = ((-.215, .715), (.455, .640))        # de, ate (x, y) do centro do casco, em 10 s
ONDAS = ((-24.8, .10, 11), (-18.6, .21, 12), (-12.2, .385, 13), (-6.0, .17, 15), (.30, .285, 14), (6.15, .247, 16), (12.4, .05, 17), (18.5, .2, 18))


ONDAS_TOCA = ((14., 4.1, 11), (20.3, 3.7, 12), (26.8, 4.25, 13), (33.1, 3.8, 15), (38.9, 4.3, 14), (45.2, 3.9, 16), (55.0, 4.0, 17), (59.2, 4.2, 18))      # so para a prova da emenda: hora, ate onde sobe (m), semente


def no_caminho(x): (x0, y0), (x1, y1) = CAMINHO; return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
def ondas():
    """acerta a forca de cada onda para ela parar exatamente em x no caminho do bicho"""
    if C.ONDE == 'toca': O.usa(ONDAS_TOCA); return list(ONDAS_TOCA)
    R = []
    for T, x, k in ONDAS:
        s, l = (float(v) for v in C.COSTA.beira(x, no_caminho(x))); r = s
        for _ in range(12): O.ONDAS[:] = [(T, r, k)]; r += s - float(O.alcance(0, np.array(l)))
        R.append((T, r, k))
    O.usa(R); return R


def vai(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def _chao(x, y): return float(C.altura(np.array(x), np.array(y)))
def _olha(x, y, h, gira, desce, mm, abertura, foco, t=0.):
    """camera a h metros do chao, virada `gira` graus para a direita de +Y, `desce` graus para baixo; foco = metros no eixo"""
    z = (0. if C.ONDE == 'toca' and math.hypot(x, y) < 3 else _chao(x, y)) + h; g, p = math.radians(gira), math.radians(desce); d = (math.sin(g) * math.cos(p), math.cos(g) * math.cos(p), -math.sin(p)); return dict(pos=(x, y, z), alvo=tuple(a + b for a, b in zip((x, y, z), d)), mm=mm, abertura=abertura, foco=tuple(a + foco * b for a, b in zip((x, y, z), d)), sensor=SENSOR)
def camera(nome, t):
    if nome == 'a': u = t / 6.; return _olha(-.050 + .070 * u, .130 + .045 * u, .176 - .010 * u, -2.2 + 2.0 * u, 11.6 - .2 * u, 21, 11, .57 - .035 * u)
    if nome == 'b':                                                                  # mira na marca mais nova e anda com ela: (.24, .58), que a onda apaga, e depois (.28, .60), que fica
        k = float(O.sobe(6.3, 9.3, t)); x, y = .222 + .060 * k, .600; d, p, g = .262 - .028 * k, math.radians(24. + 16. * k), 10. + 3. * k; q = math.radians(g)
        return _olha(x - d * math.cos(p) * math.sin(q), y - d * math.cos(p) * math.cos(q), d * math.sin(p), g, math.degrees(p), 30, 11, d)      # de cima: de raspao so se ve a parede clara do buraco
    if nome == 'rente': u = (t - 13) / 2.; x, y = C.COSTA.lugar(4.47, -9.0 + .05 * u); return _olha(float(x), float(y), .056 + .004 * u, -31. + 1.5 * u, 7.6, 28, 13, .24 + .03 * u)
    if nome == 'mare': l = 4.30 + .06 * (t - 16); x, y = C.COSTA.lugar(float(O.mare(np.array(4.4))) + .45, l); return _olha(float(x), float(y), .068, -40., 7.4, 70, 11, .63)
    if nome == 'emenda': u = (t - 60) / 2.; return _olha(.25 + .05 * u, 4.55, .09, -4., 6.5, 24, 11, 1.35)
    if nome == 'alto': u = (t - 62) / 2.; return _olha(-.1, -1.2, .12 + 1.7 * u, -8., 13., 24, 11, .5 + 4.5 * u)      # sobe do chao: o sorteio de graos precisa de um comeco perto
    raise KeyError(nome)


def livre(x, y, r):
    """nada do que o mar largou pode estar no caminho do bicho nem na frente da lente"""
    a, b = np.array(CAMINHO[0]), np.array(CAMINHO[1]); p = np.array((x, y)); u = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1.1); d = np.hypot(*(p - a - u * (b - a))); return d > .125 + r and math.hypot(x + .015, y - .05) > .30 + r and math.hypot(x - .55, y - .40) > .24 + r
# o que praia.foca precisa em cada plano: onde a malha e mais fina, tamanho da malha e dos graos, alcance das bolhas (rotulo maximo, l de, l ate)
FOCO = dict(a=dict(s=4.05, l=.50, fino=.0022, cresce=.0075, janela=(2.0, 3.4, -.5, 3.4), com_graos=(1, 2), bolhas=(1.9, .10, 3.0), rala=1.),
            b=dict(pisadas=True, s=4.15, l=.645, fino=.0007, cresce=.012, janela=(3.2, 1.7, .2, 1.7), com_graos=(2, 3), bolhas=(.60, .40, 1.30), menor_bolha=.0004, escala_bolha=.3, pelicula=1., volume=(.40, 1.00)),
            emenda=dict(s=10.9, l=6.0, fino=.0025, cresce=.0075, janela=(1.2, 4.2, 2., 16.), com_graos=(1, 2), longe=2.6, atras=6.),
            alto=dict(s=9.5, l=6.5, fino=.008, cresce=.011, com_graos=None), rente=dict(s=4.35, l=-8.75, fino=.0016, cresce=.0075, janela=(2.0, 3.4, -9.8, 3.4), com_graos=(1, 2), bolhas=(1.9, -8.9, -6.), atras=4.), mare=dict(s=4.75, l=4.75, fino=.0022, cresce=.0075, janela=(2.0, 3.6, 3.6, 3.4), com_graos=(1, 2), bolhas=None, atras=4.))      # rente, mare e emenda: so provas


def marcas(npz):
    """marcas que ficam na areia, tiradas do andar: [(x, y, encosta, levanta, fundo, direcao x, y, hora em que a onda cobre ou 99, enche de agua ou nao)]. So as que a onda do plano (a) nao lavou"""
    import chao; S = []
    for x, y, toca, solta, _, ux, uy in chao.pisadas_do_andar(npz):
        if solta < 5.3 or x < .07: continue
        s, l = (float(v) for v in C.COSTA.beira(x, y)); i = next(i for i, o in enumerate(O.ONDAS) if o[2] == 16); h = np.arange(toca, 11., .02); m = np.array([float(O.Onda(i, np.array([l]), t).frente[0]) for t in h]) > s + .002; S.append((x, y, toca, solta, AFUNDA, ux, uy, float(h[m][0]) if m.any() else 99., float(.92 - .12 * O.sobe(UMIDA, UMIDA + .09, x)) if x < UMIDA + .11 else 0.))
    return S


def andar():
    (x0, y0), (x1, y1) = CAMINHO; c = math.hypot(x1 - x0, y1 - y0); return dict(nome='praia', chao='praia', dur=10.2, qps=120, semente=21, rumo=27., afunda=.0055, arfa=29., pinca=dict(E=dict(pos=(.026, -.066, .005)), D=dict(pos=(.054, -.062, .008), rumo=(-.08, -.60, -.80))), andar=[dict(de=(x0, y0), ate=(x1 + .03 * (x1 - x0), y1 + .03 * (y1 - y0)), t=-.3, vel=c / 10.)], gestos=[])
