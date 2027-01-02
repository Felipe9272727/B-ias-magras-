"""Chão da Etapa 1. Metros e segundos. Só numpy: a mesma função serve para a pata, para a malha e para a areia.

    import chao
    chao.usa('teste')            # faixa de prova do andar (50 x 50 cm); sem isso vale a cena 'A'
    z = chao.altura(x, y, t)     # aceita número, lista ou matriz; devolve o mesmo formato
    n = chao.normal(x, y, t)     # o mesmo formato + (3,), sempre para cima
    chao.afunda(peso)            # quanto a ponta da pata entra na areia seca, em metros (peso em gramas)

O grão (0,2 a 2 mm) não entra em `altura`: ele só existe na imagem e passa no máximo 0,4 mm para cima dela.
"""
import numpy as np

REPOUSO = np.radians(33.0)      # ângulo em que a areia seca para de escorrer
SUBIDA = np.radians(12.0)       # ladeira da faixa de teste


# ---------------------------------------------------------------- acaso e ruído, iguais em qualquer máquina
def acaso(i, j, semente=0):
    """número de 0 a 1 que só depende dos inteiros (i, j, semente)"""
    h = (np.asarray(i, np.int64) * 374761393 + np.asarray(j, np.int64) * 668265263 + int(semente) * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 15)) * 1103515245) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFFFF) / 16777216.0


def ruido(x, y, tamanho, semente=0):
    """ondulação lisa entre -1 e 1; `tamanho` é a distância média entre um morro e o vizinho, em metros"""
    a = 2.399963 * (semente + 1)        # cada camada gira a sua grade, para as casas não se alinharem
    x, y = np.asarray(x, float) / tamanho, np.asarray(y, float) / tamanho
    x, y = x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a)
    i, j = np.floor(x), np.floor(y)
    fx, fy = x - i, y - j
    i, j = i.astype(np.int64), j.astype(np.int64)
    u, v = (f * f * f * (f * (f * 6 - 15) + 10) for f in (fx, fy))

    def canto(a, b):
        ang = 2 * np.pi * acaso(i + a, j + b, semente)
        return np.cos(ang) * (fx - a) + np.sin(ang) * (fy - b)
    return 1.5 * ((canto(0, 0) * (1 - u) + canto(1, 0) * u) * (1 - v) + (canto(0, 1) * (1 - u) + canto(1, 1) * u) * v)


def suave(v, de, ate):
    """0 antes de `de`, 1 depois de `ate`, sem quina"""
    u = np.clip((np.asarray(v, float) - de) / (ate - de), 0, 1)
    return u * u * (3 - 2 * u)


def _rampa(v, largura):
    """max(0, v) com a quina arredondada em `largura`"""
    return largura * np.logaddexp(0, v / largura)


def cova(r, fundo, boca, chato=.005, canto=.0025, inclina=REPOUSO):
    """perfil de buraco de areia seca: parede no ângulo de repouso, fundo arredondado e beira gasta"""
    parede = np.tan(inclina) * _rampa(r - chato, canto) - fundo
    z = -_rampa(-parede, canto)
    return z * suave(boca * 1.9 - r, 0, boca * .6)


# ---------------------------------------------------------------- faixa de teste do andar
# O bicho entra por +X e anda para -X: plano, ladeira de 12 graus, pedra de 1,5 cm, beira do buraco de 3 cm.
PLATO = .12 * np.tan(SUBIDA)
PEDRA = (-.055, -.030, .022, .015)      # x, y, raio, altura
BURACO_TESTE = (-.190, .015, .030)      # x, y, fundo


def _ladeira(x, y):
    return np.tan(SUBIDA) * (_rampa(.12 - x, .003) - _rampa(-x, .003))


def _pedra(x, y, cx=PEDRA[0], cy=PEDRA[1]):
    q = np.clip(1 - ((x - cx) ** 2 + (y - cy) ** 2) / PEDRA[2] ** 2, 0, 1)
    return PEDRA[3] * q * q


def _buraco_teste(x, y, cx=BURACO_TESTE[0], cy=BURACO_TESTE[1]):
    return cova(np.hypot(x - cx, y - cy), BURACO_TESTE[2], BURACO_TESTE[2] / np.tan(REPOUSO) + .005)


def _teste(x, y):
    return _ladeira(x, y) + _pedra(x, y) + _buraco_teste(x, y)


# ---------------------------------------------------------------- cena A: areia alta e seca, buraco raso na origem
FUNDO, BOCA = .020, .034                # o buraco raso: 2 cm de fundo, uns 6,8 cm de boca
MONTE = (-.040, .046)                   # areia tirada do buraco, atrás e à esquerda dele


def _relevo(x, y):
    """ondulação de dezenas de centímetros e marca de vento de poucos centímetros, mais fraca onde o bicho pisoteou"""
    grande = .0095 * ruido(x, y, .42, 11) + .0040 * ruido(x, y, .17, 12)
    a = np.radians(28)                  # crista atravessada, para o sol de lado desenhar
    corta, longo = x * np.sin(a) + y * np.cos(a), x * np.cos(a) - y * np.sin(a)
    fase = corta / .078 + .55 * ruido(x, y, .24, 13) + .18 * ruido(x, y, .09, 14)
    s = np.sin(2 * np.pi * fase)
    onda = (s + .28 * np.sin(4 * np.pi * fase + .9)) * (1 + .45 * ruido(longo, corta, .16, 15))
    mancha = suave(ruido(x, y, .38, 16), -.45, .25) * suave(np.hypot(x - .02, (y - .01) * 1.25), .055, .17)
    miudo = .0011 * ruido(x, y, .031, 17) + .00045 * ruido(x, y, .012, 18)
    return grande + .0021 * onda * mancha + miudo


def _cena_a(x, y):
    r = np.hypot(x, y)
    torto = 1 + .10 * ruido(x, y, .035, 21) + .05 * ruido(x, y, .014, 22)
    dx, dy = x - MONTE[0], y - MONTE[1]
    a = np.radians(38)                  # o monte acompanha a beira do buraco
    dist = np.hypot((dx * np.cos(a) + dy * np.sin(a)) / 1.55, dy * np.cos(a) - dx * np.sin(a)) * torto
    monte = _rampa(.0125 - np.tan(REPOUSO) * _rampa(dist - .004, .003), .0012)
    beira = .0014 * np.exp(-((r * torto - BOCA * 1.12) / .007) ** 2)
    return _relevo(x, y) - _relevo(np.float64(0), np.float64(0)) + cova(r * torto, FUNDO, BOCA) + monte + beira


CHAOS = {'A': _cena_a, 'teste': _teste, 'plano': lambda x, y: 0 * x, 'ladeira': _ladeira,
         'obstaculo': lambda x, y: _pedra(x, y, 0, 0), 'buraco': lambda x, y: _buraco_teste(x, y, 0, 0)}
_qual = 'A'


def usa(nome):
    """escolhe o chão: 'A' (cena), 'teste' (faixa inteira) ou um trecho só: 'plano', 'ladeira', 'obstaculo', 'buraco'"""
    global _qual
    if nome not in CHAOS:
        raise KeyError(f'chão {nome!r} não existe; há {sorted(CHAOS)}')
    _qual = nome


def altura(x, y, t=0.0):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    return CHAOS[_qual](x, y)


def normal(x, y, t=0.0, passo=.0005):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    gx = (altura(x + passo, y, t) - altura(x - passo, y, t)) / (2 * passo)
    gy = (altura(x, y + passo, t) - altura(x, y - passo, t)) / (2 * passo)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def umido(x, y, t=0.0):
    """0 seca, 1 recém-cavada: a areia de baixo é úmida e escura, e aparece na parede do buraco e no monte"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    if _qual != 'A':
        return np.zeros_like(x)
    r = np.hypot(x, y) * (1 + .22 * ruido(x, y, .022, 51) + .12 * ruido(x, y, .008, 52))
    dentro = .85 * suave(BOCA * .92 - r, 0, .014)
    dx, dy = x - MONTE[0], y - MONTE[1]
    monte = .75 * suave(.030 - np.hypot(dx, dy) * (1 + .25 * ruido(x, y, .018, 53)), 0, .016) * (.75 + .5 * ruido(x, y, .010, 54))
    return np.clip(np.maximum(dentro, monte), 0, 1)


def afunda(peso=30.0):
    """a ponta entra de 1,5 a 4 mm na areia seca solta conforme o peso que recebe (em gramas)"""
    return float(np.clip(.0025 * (peso / 30.0) ** .6, .0015, .004))
