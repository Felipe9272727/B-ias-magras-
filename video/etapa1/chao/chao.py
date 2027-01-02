"""Chão da Etapa 1. Metros e segundos. Só numpy: a mesma função serve para a pata, para a malha e para a areia.

    import chao
    chao.usa('teste')            # faixa de prova do andar (50 x 50 cm); sem isso vale a cena 'A'
    z = chao.altura(x, y, t)     # aceita número, lista ou matriz; devolve o mesmo formato
    n = chao.normal(x, y, t)     # o mesmo formato + (3,), sempre para cima
    chao.afunda(peso)            # quanto a ponta da pata entra na areia seca, em metros (peso em gramas)

O grão (0,2 a 2 mm) não entra em `altura`: ele só existe na imagem e passa no máximo 0,4 mm para cima dela.
"""
import json, os
import numpy as np

REPOUSO = np.radians(33.0)      # ângulo em que a areia seca para de escorrer
SUBIDA = np.radians(12.0)       # ladeira da faixa de teste


# ---------------------------------------------------------------- acaso e ruído, iguais em qualquer máquina
def relogio():
    """o tempo.json da cena A, com todos os tempos combinados. Procura ao lado, na pasta de material e, por fim, no ramo etapa1"""
    global _RELOGIO
    if _RELOGIO is None:
        aqui = os.path.dirname(os.path.abspath(__file__)); ph = os.environ.get('PH', '.')
        for arq in (os.path.join(aqui, '..', 'cena_a', 'tempo.json'), os.path.join(ph, 'tempo.json'), os.path.join('video', 'etapa1', 'cena_a', 'tempo.json')):
            if os.path.exists(arq): _RELOGIO = json.load(open(arq)); break
        else:
            import urllib.request
            _RELOGIO = json.loads(urllib.request.urlopen('https://raw.githubusercontent.com/Felipe9272727/B-ias-magras-/etapa1/video/etapa1/cena_a/tempo.json', timeout=60).read())
    return _RELOGIO


_RELOGIO = None


def acaso(i, j, semente=0):
    """número de 0 a 1 que só depende dos inteiros (i, j, semente)"""
    h = (np.asarray(i, np.int64) * 374761393 + np.asarray(j, np.int64) * 668265263 + int(semente) * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 15)) * 1103515245) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFFFF) / 16777216.0


def _grade(x, y, tamanho, semente, ang):
    x, y = (x * np.cos(ang) - y * np.sin(ang)) / tamanho, (x * np.sin(ang) + y * np.cos(ang)) / tamanho
    i, j = np.floor(x), np.floor(y)
    fx, fy = x - i, y - j
    i, j = i.astype(np.int64), j.astype(np.int64)
    u, v = (f * f * f * (f * (f * 6 - 15) + 10) for f in (fx, fy))

    def canto(a, b):
        g = 2 * np.pi * acaso(i + a, j + b, semente)
        return np.cos(g) * (fx - a) + np.sin(g) * (fy - b)
    return (canto(0, 0) * (1 - u) + canto(1, 0) * u) * (1 - v) + (canto(0, 1) * (1 - u) + canto(1, 1) * u) * v


def ruido(x, y, tamanho, semente=0):
    """ondulação lisa entre -1 e 1; `tamanho` é a distância média entre um morro e o vizinho, em metros.
    São duas grades giradas uma contra a outra: com uma só, o sol baixo desenhava um xadrez na areia"""
    x, y = np.asarray(x, float), np.asarray(y, float); g = 2.399963 * (semente + 1)
    return 1.1 * (_grade(x, y, tamanho, semente, g) + _grade(x + .37 * tamanho, y - .21 * tamanho, tamanho * .87, semente + 5003, g + .93))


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
ATRAS = .006                            # a parede de trás (+Y, para o lado do bicho) fica mais perto: a pinça não varre lá
FUNDO, BOCA = .0162, .027                # o buraco raso: 1,6 cm de fundo, uns 5,4 cm de boca; três puxadas e três alisadas o enchem
PARADA = (.015, .060)                   # onde o meio do corpo para: atrás do buraco, de frente para a câmera (-Y)
CORREDOR = (-.02, .125)                 # faixa de y por onde o bicho passa: nela não há nada mais alto que 2 mm
MONTES = ((-.0537, -.0008, -.0374, -.0052, .0060, .0149), (.0644, -.0123, .0334, -.0011, .0076, .0100), (.0501, -.0400, .0302, -.0212, .0055, .0110))     # areia cavada: um lábio só, encostado na boca, mais alto embaixo de cada puxada: ponta de fora (x, y), ponta de dentro (x, y), altura em cada ponta [, curva]. O da esquerda é o mais alto porque a sombra dele cai dentro da cova; os da direita são baixos para a cova ser a única mancha escura, e para a pinça parada não tocar neles
LEQUE = (.0052, .026)                   # o que ele jogou para fora ao cavar e não virou monte: camada rala e falhada que liga os montes à boca da cova. Altura média e até onde passa da boca, em metros; altura 0 desliga
CONCHA = (-.170, -.130)                 # a concha quebrada, 3 cm: marca o lugar na subida do fim e fica fora de P1 a P4 (região conferida pelo bloco LUZ, 4b5fc56)
PLANTA = ((-.190, -.006), (-.150, -.030), (-.112, -.046), (-.082, -.070), (-.052, -.086))      # o ramo rasteiro passa por aqui
PEDRAS = ((-.215, .285, .052), (.360, .430, .075), (-.120, .520, .030), (.215, .262, .017), (-.265, .100, .013), (.262, -.118, .010), (.175, .205, .008))     # basalto: x, y, raio
VENTO = (-.47, -.88)                    # para onde o vento sopra (atravessa as cristas)
LIMITE = (5., 7.)                       # o nosso relevo some entre estas distâncias do buraco; dali em diante é do bloco PRAIA
TUFOS = ((-.70, 1.02, .075, 1), (.98, 1.20, .095, 0), (-.98, .42, .060, 0), (.36, 1.78, .100, 1), (-1.45, 1.70, .150, 0), (1.75, 1.95, .150, 1), (-.28, 2.55, .140, 0), (1.05, 3.05, .190, 0), (-2.10, 3.10, .210, 1),
         (2.60, 3.40, .210, 0), (.10, 4.10, .200, 1), (-1.05, 4.50, .230, 0), (1.95, 4.70, .230, 1), (1.30, .30, .060, 1), (-1.9, .8, .11, 0))      # touceira seca: x, y, altura, tipo (0 capim seco, 1 rasteira)
TRILHAS = (((.47, .084), (.055, .064), .9), ((.50, .255), (-.42, .205), .65), ((-.44, -.055), (-.155, .44), .55), ((.46, -.150), (.155, -.205), .7), ((.30, .60), (.02, .30), .5))    # rastro antigo: de, até, quanto resta

def _antigas():
    """marcas que já estavam na areia, sorteadas uma vez: rastros, covinhas do vento e riscos de quem cavou"""
    s = lambda n, k: acaso(np.arange(n), 0 * np.arange(n) + k, 77)
    furos, riscos, k = [], [], 100
    for (x0, y0), (x1, y1), resta in TRILHAS:       # o bicho anda de lado: cada pata deixa a sua fileira
        c = np.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / c, (y1 - y0) / c; n = int(c / .046)
        for fila in (-.031, -.011, .013, .036):
            for lado in (-.32, .18):
                k += 10; ao = (np.arange(n) + .5 + lado + .30 * (s(n, k) - .5)) * c / n; d = fila + .007 * (s(n, k + 1) - .5); r = .0042 + .0026 * s(n, k + 2); f = r * (.30 + .16 * s(n, k + 3)) * resta; fica = s(n, k + 4) > .16
                x, y = x0 + ao * ux - d * uy, y0 + ao * uy + d * ux
                furos += [q for q, v in zip(zip(x, y, r, f, 0 * r + ux, 0 * r + uy, 1.1 + .5 * s(n, k + 5)), fica) if v]
                arrasta = fica & (s(n, k + 6) < .40); m = .004 + .005 * s(n, k + 7); g = np.arctan2(uy, ux) + .5 * (s(n, k + 8) - .5)
                riscos += [q for q, v in zip(zip(x + (r + m) * np.cos(g), y + (r + m) * np.sin(g), np.cos(g), np.sin(g), m, 0 * r + .0008, .0005 * resta * (.6 + .8 * s(n, k + 9)), 0 * r), arrasta) if v]
    n = 130; r = .08 + .62 * np.sqrt(s(n, 1)); a = 6.2832 * s(n, 2); raio = .006 + .013 * s(n, 3) ** 2
    furos += list(zip(r * np.cos(a), r * np.sin(a), raio, raio * (.06 + .09 * s(n, 4)), np.cos(a * 3), np.sin(a * 3), 1 + .5 * s(n, 5)))
    for g in range(17):                             # quem cavou passou as patas: feixes de 3 a 5 riscos quase paralelos, para fora
        v = acaso(g, np.arange(8), 78); a = 6.2832 * (g + .8 * v[0]) / 17; d = a + .9 * (v[1] - .5); n = 3 + int(3 * v[2]); c = .009 + .016 * v[3]; r0 = BOCA * 1.12 + .020 * v[4] ** 1.5 + c; vao = .0032 + .0016 * v[5]
        for m in range(n):
            w = acaso(m, np.arange(4) + 10 * g, 79); f = (m - (n - 1) / 2) * vao; ao = r0 + .010 * (w[0] - .5)
            riscos.append((ao * np.cos(a) - f * np.sin(d), ao * np.sin(a) + f * np.cos(d), np.cos(d), np.sin(d), c * (.45 + .75 * w[1]), .0008 + .0006 * w[2], .00014 + .00034 * w[3] ** 1.5, 30. * (v[6] - .5)))
    return np.array(furos), np.array(riscos)


class _Perto:
    """acha depressa os pontos em volta de um lugar, em qualquer ponto da praia (gavetas de 2 cm), sem varrer a malha inteira a cada marca.
    `onde` = os lugares que vão ser perguntados, [(x, y), ...]: só se guarda o que está a menos de `alcance` da faixa deles; sem ele, guarda tudo. `ate` era o raio antigo em volta da cova: aceito e ignorado"""
    N = 1 << 26          # colunas: cabem 670 km para cada lado

    def __init__(self, x, y, lado=.02, ate=None, *, onde=None, alcance=.10):
        x, y, self.lado = np.asarray(x), np.asarray(y), lado
        if onde is None: quem = np.arange(len(x))
        else: o = np.asarray(onde, float).reshape(-1, 2); a, b = (o.min(0) - alcance, o.max(0) + alcance) if len(o) else (np.zeros(2), np.zeros(2)); quem = np.flatnonzero((x > a[0]) & (x < b[0]) & (y > a[1]) & (y < b[1]))
        g = self._casa(x[quem]) * self.N + self._casa(y[quem]); ordem = np.argsort(g, kind='stable'); self.quem, self.g = quem[ordem], g[ordem]

    def _casa(self, v): return np.floor((np.asarray(v, float) + 1.2) / self.lado).astype(np.int64)

    def __call__(self, cx, cy, r):
        a, b = self._casa([cx - r, cx + r]); c, d = self._casa([cy - r, cy + r]); i = np.arange(a, b + 1) * self.N
        return np.concatenate([self.quem[p:q] for p, q in zip(np.searchsorted(self.g, i + c), np.searchsorted(self.g, i + d + 1))])


_marcas = None


def _marcado(x, y):
    """soma das marcas antigas"""
    global _marcas
    if _marcas is None: _marcas = _antigas()
    z = np.zeros_like(x); F, R = _marcas
    if not len(x): return z
    a, b, c, d = x.min(), x.max(), y.min(), y.max(); longe = lambda M, r: np.maximum(np.maximum(a - M[:, 0], M[:, 0] - b), np.maximum(c - M[:, 1], M[:, 1] - d)) < r      # só as marcas que alcançam os pontos pedidos
    F, R = F[longe(F, 2.2 * F[:, 2] * F[:, 6] + .02)], R[longe(R, R[:, 4] + .024)]      # 2 cm a mais: a gaveta inteira, como sempre
    if not len(F) + len(R): return z
    perto = _Perto(x, y, onde=np.concatenate([F[:, :2], R[:, :2]]), alcance=.02 + max((2.2 * F[:, 2] * F[:, 6]).max(initial=0), R[:, 4].max(initial=0) + .004))
    for cx, cy, r, f, ux, uy, comprido in F:
        m = perto(cx, cy, 2.2 * r * comprido)
        if len(m):
            dx, dy = x[m] - cx, y[m] - cy; ao, fora = (dx * ux + dy * uy) / comprido, dy * ux - dx * uy
            q = np.hypot(ao, fora) / r * (1 + .26 * ruido(x[m], y[m], max(1.5 * r, .0065), 61))
            np.add.at(z, m, -f * np.clip(1 - q * q, 0, 1) ** 1.4 + .16 * f * np.exp(-((q - 1.25) / .34) ** 2))
    for cx, cy, ux, uy, c, l, f, curva in R:
        m = perto(cx, cy, c + .004)
        if len(m):
            dx, dy = x[m] - cx, y[m] - cy; ao = dx * ux + dy * uy; fora = (dy * ux - dx * uy - curva * ao * ao) / l
            np.add.at(z, m, f * suave(c - np.abs(ao), 0, .6 * c) * np.clip(1 + 1.1 * ruido(x[m], y[m], .0055, 63), .1, 2) * (.50 * np.exp(-((np.abs(fora) - 1.8) / .8) ** 2) - np.exp(-fora * fora)))
    return z


# ---------------------------------------------------------------- pegada: nasce no contato e desmancha quando a pata sai
_passos = []


def pisadas(lista):
    """contatos da pata com a areia: (x, y, toca, solta, peso em gramas, para onde empurra x, y). Vale para `altura` e para os grãos"""
    global _passos
    _passos = [tuple(float(v) for v in p) for p in lista]


def pisadas_do_andar(npz, peso=170.0):
    """tira a lista de contatos do arquivo do bloco do andar (`ponta`, `apoio`, `qps`)"""
    P, A, q = np.asarray(npz['ponta'], float), np.asarray(npz['apoio'], bool), float(npz['qps']); saida = []
    for k in range(A.shape[1]):
        a = np.concatenate([[0], A[:, k].astype(int), [0]]); d = np.diff(a)
        for i, f in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)):
            p = P[i:f, k].mean(0); vai = P[min(f, len(P) - 1), k] - P[max(f - 4, 0), k]; c = max(np.hypot(vai[0], vai[1]), 1e-6)
            saida.append((p[0], p[1], i / q, f / q if f < len(A) else 1e9, peso / max(A[i:f].sum(1).mean(), 1), vai[0] / c, vai[1] / c))
    return sorted(saida, key=lambda v: v[2])


def _na_reacao(x, y):
    """a areia simulada já conta com a pata que pisa aqui?"""
    r = _reacao(); return bool(r and r['patas'] and r['caixa'][0] < x < r['caixa'][3] and r['caixa'][1] < y < r['caixa'][4])


def passos():
    """as pisadas que esta conta desenha: todas, menos as que a areia simulada já traz prontas"""
    return [p for p in _passos if not _na_reacao(p[0], p[1])]


def _cratera(q, f):
    return -f * (1 - q) * (q < 1) + .26 * f * np.exp(-((q - 1.16) / .26) ** 2)


def _pisado(x, y, t):
    """quanto cada pisada muda a altura no instante t: cone no ângulo de repouso, beirinha em volta, mais alta do lado do empurrão"""
    z = np.zeros_like(x)
    vivos = [p for p in passos() if p[2] - .03 < t]
    if not vivos: return z
    perto = _Perto(x, y, onde=[p[:2] for p in vivos])
    for cx, cy, toca, solta, peso, ux, uy in vivos:
        f = afunda(peso); entra = suave(t, toca - .02, toca + .07); sai = suave(t, solta, solta + .16)
        f = f * entra * (1 - .22 * sai); r = (f / np.tan(REPOUSO) + .0012) * (1 + .12 * sai)
        m = perto(cx, cy, 2.4 * r)
        if len(m):
            dx, dy = x[m] - cx, y[m] - cy; d = np.hypot(dx, dy); q = d / r * (1 + .16 * ruido(x[m], y[m], .0050, 62))
            lado = 1 + .8 * (dx * ux + dy * uy) / np.maximum(d, 1e-6) * suave(q, .2, .9)
            np.add.at(z, m, np.where(q < 1, _cratera(q, f), _cratera(q, f) * lado))
    return z


_mapa = None


def usa_mapa(d):
    """guarda o mapa do que a areia simulada mudou: {caixa, t0, mapa_cel, mapa_qps, patas, muda, marca}, de um arquivo de buraco.py"""
    global _mapa
    _mapa = dict(marca=str(d['marca']), caixa=np.array(d['caixa'], float), t0=float(d['t0']), cel=float(d['mapa_cel']), qps=float(d['mapa_qps']), patas=bool(d['patas']), muda=np.cumsum(d['muda'], 0, dtype=np.int32) * 2e-5)


def _reacao():
    """o mapa em uso; sem nenhum dado, vale reacao_altura.npz desta pasta. CHAO_SEM_REACAO=1 deixa de fora"""
    global _mapa
    if _mapa is None:
        arq = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reacao_altura.npz'); _mapa = {}
        if os.path.exists(arq) and not os.environ.get('CHAO_SEM_REACAO'): usa_mapa(np.load(arq))
    return _mapa


def _reagiu(x, y, t):
    """quanto as puxadas, a trouxa e as patas perto do buraco já mudaram a altura no instante t"""
    z = np.zeros_like(x); r = _reacao()
    if not r or t <= r['t0']: return z
    M, c, cel = r['muda'], r['caixa'], r['cel']; u, v = (x - c[0]) / cel - .5, (y - c[1]) / cel - .5; m = np.flatnonzero((u > 0) & (v > 0) & (u < M.shape[2] - 1) & (v < M.shape[1] - 1))
    if not len(m): return z
    f = min((t - r['t0']) * r['qps'], len(M) - 1.); q = min(int(f), len(M) - 2); H = M[q] + (M[q + 1] - M[q]) * (f - q); u, v = u[m], v[m]; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
    z[m] = (H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b; return z


def _ao_vento(x, y, cx, cy, r):
    """pedra e concha seguram areia: fosso raso em volta e cauda do lado abrigado"""
    dx, dy = x - cx, y - cy; ao, fora = dx * VENTO[0] + dy * VENTO[1], dy * VENTO[0] - dx * VENTO[1]
    cauda = .22 * r * np.exp(-(fora / (.62 * r)) ** 2) * suave(ao, .2 * r, 1.0 * r) * np.exp(-np.maximum(ao - r, 0) / (1.5 * r))
    fosso = .10 * r * np.exp(-((np.hypot(dx, dy) / r - 1.22) / .30) ** 2) * suave(-ao, -1.1 * r, .2 * r)
    return (cauda - fosso) * suave(6 * r - np.hypot(dx, dy), 0, 2 * r)


def _fase_da_onda(x, y):
    a = np.radians(28)                  # crista atravessada, para o sol de lado desenhar
    corta, longo = x * np.sin(a) + y * np.cos(a), x * np.cos(a) - y * np.sin(a)
    fase = corta / .082 + 1.35 * ruido(x, y, .85, 19) + .62 * ruido(x, y, .26, 13) + .18 * ruido(x, y, .09, 14)          # o espaço entre as ondas muda de um lugar para outro
    return fase, 1 + .40 * ruido(longo, corta, .16, 15)


def _onda(x, y):
    """marca de vento, que vezes a altura em metros dá o relevo; e quanto dela sobrou (0 onde o bicho pisoteou). Do lado de onde vem o vento sobe devagar; do lado de trás cai num terço do caminho, com a crista viva"""
    fase, alto = _fase_da_onda(x, y); u = fase - np.floor(fase); atras = .32
    crista = np.where(u < atras, (u / atras) ** 1.25, ((1 - u) / (1 - atras)) ** 1.45)
    return 1.38 * (crista - .42) * alto, suave(ruido(x, y, .38, 16), -.75, .05) * suave(np.maximum(np.abs(x - .05) / 1.9, np.abs(y - .035)), .075, .190)          # fora do corredor pisoteado


def _onda_perto(x, y):
    """a marca de vento antiga, redonda e baixa, que vale só onde `_ja_feito`"""
    fase, alto = _fase_da_onda(x, y); return (np.sin(2 * np.pi * fase) + .32 * np.sin(4 * np.pi * fase + .9)) * alto


def _ja_feito(x, y):
    """1 onde o movimento do bicho já está feito em cima deste chão (60 cm em volta da cova e a faixa por onde ele entra): ali a areia não muda mais. Cai até 0 nos 40 cm seguintes, com beira torta"""
    d = np.minimum(np.hypot(x, y) - .60, np.hypot(np.maximum(np.abs(x - .29) - .45, 0), np.maximum(np.abs(y - .07) - .13, 0)))
    de = .20 * np.clip(.5 + .55 * ruido(x, y, .17, 2201) + .25 * ruido(x, y, .06, 2202), 0, 1); return 1 - suave(d, de, de + .20)


def altura_da_onda(x, y):
    """altura da marca de vento em metros, fora do chão já pisado: 3,4 mm até 1,5 m da cova e 7,8 mm de 3,6 m em diante. O relevo é altura_da_onda * onda * mancha, com os dois últimos de `_onda`; a praia usa a mesma conta"""
    return .0034 + .0044 * suave(np.hypot(np.asarray(x, float) - .05, np.asarray(y, float) - .05), 1.5, 3.6)


def marca_de_vento(x, y):
    """o relevo da marca de vento, em metros, já com a parte antiga que vale onde o bicho pisa"""
    onda, mancha = _onda(x, y); p = _ja_feito(x, y); alta = altura_da_onda(x, y); perto = alta - .0024 * (1 - suave(np.hypot(x - .05, y - .05), .35, 1.3))          # quase liso em volta da cova
    return (onda * alta * (1 - p) + _onda_perto(x, y) * perto * p) * mancha


def _relevo(x, y):
    """ondulação de dezenas de centímetros, marca de vento de poucos centímetros e aspereza miúda"""
    return .0100 * ruido(x, y, .46, 11) + .0042 * ruido(x, y, .19, 12) + marca_de_vento(x, y) + .0011 * ruido(x, y, .031, 17) + .0006 * ruido(x, y, .013, 18)


def _montinhos(x, y):
    """de 70 cm em diante a areia sobe e desce em montinhos baixos, e cada touceira segura o seu, com cauda para onde o vento sopra"""
    r = np.hypot(x - .05, y - .05); z = np.zeros_like(x); m = np.flatnonzero(r > .60)
    if not len(m): return z
    a, b = x[m], y[m]; u, v = a * VENTO[0] + b * VENTO[1], b * VENTO[0] - a * VENTO[1]; d = ruido(u / 1.35, v, 1.55, 81); w = ruido(u / 1.2, v, .62, 82); s = (.050 * np.maximum(d, -.35) + .020 * w) * suave(r[m], .70, 2.1)
    for cx, cy, alto, _ in TUFOS:
        dx, dy = a - cx, b - cy; ao, fora = dx * VENTO[0] + dy * VENTO[1], dy * VENTO[0] - dx * VENTO[1]; c = np.where(ao > 0, 2.9, 1.3) * alto; s = s + .30 * alto * np.exp(-(ao / c) ** 2 - (fora / (1.15 * alto)) ** 2)
    z[m] = s; return z


TOPO = (.009, .4244)                      # metade da largura do topo chato do monte, e inclinação do lado de fora: 1 = a do repouso; menos = areia jogada para longe, que desce devagar e faz pouca sombra


def _cordao(x, y, k):
    """(distância até o eixo do monte k, altura do eixo no ponto mais próximo)"""
    x0, y0, x1, y1, a0, a1 = MONTES[k][:6]; ex, ey = x1 - x0, y1 - y0
    if len(MONTES[k]) > 6 and MONTES[k][6]:          # monte em arco, com a mesma conta de `curva` do puxa.py: o mais perto de 14 pedaços retos
        c = MONTES[k][6]; T = np.linspace(0, 1, 15); px, py = x0 + ex * T - ey * c * 4 * T * (1 - T), y0 + ey * T + ex * c * 4 * T * (1 - T); x, y = np.asarray(x, float), np.asarray(y, float); d, u = np.full(x.shape, 9.), np.zeros(x.shape)
        for i in range(14): a, b = px[i + 1] - px[i], py[i + 1] - py[i]; w = np.clip(((x - px[i]) * a + (y - py[i]) * b) / (a * a + b * b), 0, 1); e = np.hypot(x - px[i] - w * a, y - py[i] - w * b); m = e < d; d, u = np.where(m, e, d), np.where(m, T[i] + w / 14, u)
        return d, (a0 + (a1 - a0) * u) * (.55 + .45 * suave(u, 0, .40))
    u = np.clip(((x - x0) * ex + (y - y0) * ey) / (ex * ex + ey * ey), 0, 1); return np.hypot(x - x0 - u * ex, y - y0 - u * ey), (a0 + (a1 - a0) * u) * (.55 + .45 * suave(u, 0, .40))          # a ponta de fora morre no chão


def _lado_de_fora(x, y, k):
    """1 do lado do monte que não dá para a cova nem para o sol (+X +Y nos montes da direita), 0 do outro"""
    x0, y0, x1, y1 = MONTES[k][:4]; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; return suave((x - mx) * .707 + (y - my) * .707, -.004, .012) if mx > 0 else suave(-(x - mx), .006, .020)


def monte(x, y):
    """altura da areia cavada em volta do buraco"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); z = np.zeros(x.shape); perto = np.hypot(x, y) < .14
    if not perto.any(): return z
    X, Y = x[perto], y[perto]; h = np.zeros(len(X))
    for k in range(len(MONTES)):
        d, alto = _cordao(X, Y, k); d = d * (1 + .16 * ruido(X, Y, .024, 23 + 30 * k) + .06 * ruido(X, Y, .010, 26 + 30 * k)); alto = alto * (1 + .22 * ruido(X, Y, .020, 24 + 30 * k) + .10 * ruido(X, Y, .009, 27 + 30 * k)) + .0008 * ruido(X, Y, .0065, 25 + 30 * k)
        h = np.maximum(h, np.maximum(_rampa(alto - np.tan(REPOUSO) * _rampa(d - TOPO[0], .0025) * (1 if TOPO[1] == 1 else 1 - (1 - TOPO[1]) * _lado_de_fora(X, Y, k)), .0010) - .0005, 0))
    z[perto] = np.maximum(h, _leque(X, Y)); return z


def _leque(x, y):
    """areia jogada em punhados em volta da boca: mais grossa do lado dos montes, rala e falhada entre eles, e nada do lado do bicho, onde ele pisa"""
    alto, vai = LEQUE
    if not alto: return np.zeros_like(x)
    r = np.hypot(x, y); lado = np.zeros_like(x)
    for k in range(len(MONTES)): m = (np.array(MONTES[k][:2]) + 2 * np.array(MONTES[k][2:4])) / 3; lado = np.maximum(lado, np.exp(-(np.arccos(np.clip((x * m[0] + y * m[1]) / (r * np.hypot(*m) + 1e-9), -1, 1)) / .62) ** 2))
    fim = BOCA + vai * (.45 + .55 * lado) * (1 + .55 * ruido(x, y, .021, 121)); punhado = .62 + .75 * ruido(x, y, .013, 122) + .35 * ruido(x, y, .0055, 123)
    return alto * np.maximum(punhado, 0) * (.25 + .95 * lado) * suave(r, BOCA * .80, BOCA * 1.12) * (1 - suave(r, fim - .012, fim)) * (1 - suave(y, .022, .040))


def _raio_da_cova(x, y):
    r0 = np.hypot(x, y); return r0 * (1 + .09 * ruido(x, y, .034, 21) + .05 * ruido(x, y, .013, 22)) + ATRAS * np.maximum(y, 0) / np.maximum(r0, 1e-9) * suave(r0, 0, .010)


def sem_cova(x, y):
    """a mesma areia como era antes de o bicho cavar: o nível a que ela tem de voltar"""
    x, y = np.asarray(x, float), np.asarray(y, float); return altura(x, y, 0., parada=True) - monte(x, y) - cova(_raio_da_cova(x, y), FUNDO, BOCA)


def _cena_a(x, y):
    r = _raio_da_cova(x, y)
    beira = .0010 * np.exp(-((r - BOCA * 1.10) / .006) ** 2)
    z = (_relevo(x, y) + _montinhos(x, y) - _relevo(np.zeros(1), np.zeros(1))[0]) * (1 - suave(np.hypot(x, y), *LIMITE)) + cova(r, FUNDO, BOCA) + monte(x, y) + beira + _marcado(x, y)
    for cx, cy, raio in PEDRAS + ((*CONCHA, .0097),):
        m = np.flatnonzero((np.abs(x - cx) < 6 * raio) & (np.abs(y - cy) < 6 * raio))
        if len(m): z[m] += _ao_vento(x[m], y[m], cx, cy, raio) * (1 - suave(y[m], .17, .30) if (cx, cy, raio) == PEDRAS[1] else 1)          # no filme a pedra 1 mora em outro lugar (LUZ, PEDRA_MUDA): sem ela, o fosso e a cauda pareciam uma cratera. Na faixa onde o bicho pisa nada muda
    return z


CHAOS = {'A': _cena_a, 'teste': _teste, 'plano': lambda x, y: 0 * x, 'ladeira': _ladeira,
         'obstaculo': lambda x, y: _pedra(x, y, 0, 0), 'buraco': lambda x, y: _buraco_teste(x, y, 0, 0)}
_qual = 'A'


def usa(nome):
    """escolhe o chão: 'A' (cena), 'teste' (faixa inteira) ou um trecho só: 'plano', 'ladeira', 'obstaculo', 'buraco'"""
    global _qual
    if nome not in CHAOS:
        raise KeyError(f'chão {nome!r} não existe; há {sorted(CHAOS)}')
    _qual = nome


_dobra = None


def usa_dobra(f):
    """f(x, y) somada à altura além de 1,2 m do buraco: a forma da praia (costa.dobra, do bloco PRAIA). Areia, pedra e tufo acompanham"""
    global _dobra
    _dobra = f


def mexida(x, y, t):
    """quanto pisadas e areia simulada já mudaram a altura no instante t"""
    u, v = np.ravel(x).astype(float), np.ravel(y).astype(float); return (_pisado(u, v, t) + (_reagiu(u, v, t) if _qual == 'A' else 0)).reshape(np.shape(x))


def altura(x, y, t=0.0, parada=False):
    """altura da areia no instante t; `parada=True` dá só o chão antes de alguém mexer"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    u, v = x.ravel(), y.ravel(); z = CHAOS[_qual](u, v)
    if _dobra:
        m = np.flatnonzero(np.hypot(u, v) > 1.2)
        if len(m): z[m] += _dobra(u[m], v[m])
    if not parada: z = z + _pisado(u, v, t) + (_reagiu(u, v, t) if _qual == 'A' else 0)
    return z.reshape(x.shape)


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
    antes = os.environ.get('CHAO_MOLHA') == 'antes'; dentro = .85 * suave(BOCA * (.92 if antes else 1.12) - r, 0, .014 if antes else .008)          # a parede inteira, até a beira
    monte = np.zeros_like(x); perto = np.hypot(x, y) < .16
    if perto.any():
        X, Y = x[perto], y[perto]; h = np.zeros(len(X))
        for k in range(len(MONTES)):
            d, alto = _cordao(X, Y, k); d = d * (1 + .22 * ruido(X, Y, .018, 53 + 30 * k)); h = np.maximum(h, .80 * suave(1.55 * alto - d, 0, .010) * (.72 + .55 * ruido(X, Y, .010, 54 + 30 * k)))
        monte[perto] = np.maximum(h, .50 * suave(_leque(X, Y), .0006, .0030))          # a camada jogada secou mais: é fina
    return np.clip(np.maximum(dentro, monte), 0, 1)


def afunda(peso=30.0):
    """a ponta entra de 2 a 6 mm na areia seca solta conforme o peso que recebe (em gramas); 30 g dá 3,6 mm"""
    return float(np.clip(.0036 * (peso / 30.0) ** .6, .002, .006))


# ---------------------------------------------------------------- dentro do Blender
_montado = None


def monta(cena, detalhe='media', t=0.0, **opcoes):
    """põe o chão na cena. detalhe = 'aberta' (câmera a uns 40 cm), 'media' (20 cm) ou 'macro' (8 cm).
    quadros=(1, 60, 120): momentos da câmera que o sorteio de grãos deve cobrir; coisas=False tira planta, pedra e concha; provisao=False tira a trouxa"""
    global _montado
    import areia
    _montado = areia.monta(cena, detalhe, t, **opcoes)
    return _montado


def atualiza(t):
    """leva pegadas, areia simulada e grãos soltos ao instante t (chamar depois de cena.frame_set)"""
    import bpy
    _montado.atualiza(bpy.context.scene, t)
