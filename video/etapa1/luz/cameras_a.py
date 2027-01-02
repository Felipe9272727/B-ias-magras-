# cameras_a.py: luz e câmeras da Cena A (20 s). Metros, segundos, graus. Serve para qualquer quadros por segundo.
# Palco: buraco na origem; o bicho entra pela direita (+X) e anda para -X numa linha 6 a 8 cm ATRÁS do buraco, de frente para a câmera (-Y).
# Assim as pinças trabalham na frente do rosto, como nas metas, e não de lado.
# Lentes que existem, em sensor Super 35 (24,89 mm): 15 mm macro (P1), 24 mm (P2), 35 mm macro (P3, P4) e 60 mm macro (R).
# Direção de cada plano (azimute de onde a câmera olha; 270 = de frente): P1 270, P2 240, P3 210 a 40 graus de altura, P4 262 a 31 graus. Todo corte muda 30 graus ou mais, ou muda muito de tamanho.
# Depois de mexer aqui: python3 rascunho.py ... confere em segundos, sem Blender, se olhos, trouxa e pinças ficam dentro do quadro.
import json, math, os

LUZ = dict(hdri='autumn_field_puresky', azimute=225, pontos=2.3, compensa=0., rebate=0.)       # 225: com 200 a trouxa do P3 ficava 2% ao sol; com 225, 60%
# acerto de cor por plano, em pontos: a luz não muda, mas a mesma areia clareia quando a câmera fica de costas para o sol (P2) e escurece de lado (P3). Medido com mesma_areia.py: 1,4 ponto de diferença sem isto
TOM = dict(P1=0., P2=0., P3=0., P4=0.)          # escolha de 02/01/2027: um valor só na Cena A e na demo (cartão cinza de 18% em 118); acerto por plano mudaria o bicho
GRAOS = dict(P1='inst', P2='inst')        # P1 (10,4 GB numa malha só) e P2: cada grão é instância (8,8 GB de máquina em 1080 linhas); numa malha só seriam 11,4 e a máquina do Colab cairia. Os outros: malha só, mais rápida no processador
SEM_COSTA = ('P3', 'P4')                  # olham para baixo: nada além de 1 m aparece, então a costa nem é carregada
RELOGIO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cena_a', 'tempo.json')))      # um relógio só para todos os blocos
PLANOS = [(n, float(a), float(b)) for n, (a, b) in sorted(RELOGIO['planos'].items(), key=lambda p: p[1])]; M = RELOGIO['marcos']
PROVA = RELOGIO['quadro_prova']         # quadro = 1 + tempo x qps (30 por segundo): a pinça abriu e a trouxa está no fundo


def _olha(pos, inclina, gira=0):
    """ponto para onde a câmera aponta: inclina = graus para baixo; gira = graus para a esquerda a partir de +Y"""
    i, g = math.radians(inclina), math.radians(90 + gira)
    return (pos[0] + math.cos(i) * math.cos(g), pos[1] + math.cos(i) * math.sin(g), pos[2] - math.sin(i))


def _vai(t, a, b):
    """0 antes de a, 1 depois de b; no meio acelera e freia como mão de gente (sem degrau de velocidade nem de aceleração)"""
    u = min(max((t - a) / (b - a), 0.), 1.); return u * u * u * (u * (6 * u - 15) + 10)


def _plano(nome): return next((a, b) for n, a, b in PLANOS if n == nome)
def _mistura(p, q, k): return tuple(a + (b - a) * k for a, b in zip(p, q))


def _calmo(corpo, t, meia=.5):
    """x do casco alisado em meio segundo para cada lado: a câmera leva o rumo e as arrancadas, não cada tranco"""
    x = lambda v: corpo(v)[0] if v >= 0 else 2 * corpo(0.)[0] - corpo(-v)[0]; U = [(i + .5) / 24 * 2 - 1 for i in range(24)]; W = [1 + math.cos(math.pi * u) for u in U]; return sum(w * x(t + u * meia) for u, w in zip(U, W)) / sum(W)


def _trilho(corpo):
    """P2: a câmera anda junto com o bicho e para ANTES dele, para a freada acontecer dentro do quadro. Lê a posição do corpo no arquivo do movimento"""
    if getattr(corpo, 'trilho', None) is None:
        a = dict((n, x) for n, x, _ in PLANOS)['P2']; fim = M['parado'] - .30; ini = fim - .80; n = int(round((fim - a) * 120)); X = [corpo(a)[0]]
        for i in range(n): t0, t1 = a + i / 120, a + (i + 1) / 120; X.append(X[-1] + (corpo(t1)[0] - corpo(t0)[0]) * (1 - _vai((t0 + t1) / 2, ini, fim)))
        corpo.trilho = (a, X)
    return corpo.trilho


def camera(nome, t, corpo):
    """corpo(t) = (x, y, z) do centro do casco, lido do arquivo do movimento e já alisado (contas.py, sempre com a cena inteira).
    Devolve pos, alvo (ponto no meio do quadro), mm, foco (ponto nítido) e abertura. Função só de t: nunca do pedaço nem da máquina."""
    if nome == 'P1':                                                    # acompanha: primeiro quem é e o que carrega, grande no quadro; depois a câmera passa um pouco à frente e a cova entra pela esquerda
        x = _calmo(corpo, t - .08) - (.030 + .107 * _vai(t, .7, 2.8) - .050 * _vai(t, 2.8, 4.2)); pos = (x, -.392, .122)
        return dict(pos=pos, alvo=_olha(pos, 10.0), mm=24, foco=(x + .06, .050, .025), abertura=16)
    if nome == 'P2':                                                    # três quartos baixo; acompanha no trilho e para um pouco antes do bicho; a beira do buraco entra pela esquerda
        a, X = _trilho(corpo); k = min(max((t - a) * 120, 0.), len(X) - 1); i = min(int(k), len(X) - 2); x = X[i] + (X[i + 1] - X[i]) * (k - i); y = corpo(M['parado'] + 1)[1]; ang, d = math.radians(240), .262; pos = (x - .030 - .023 * _vai(t, 4.8, 6.5) + d * math.cos(ang), y + d * math.sin(ang), .060)
        return dict(pos=pos, alvo=_olha(pos, 8.5, 240 - 270), mm=24, foco=(x - .025, y - .035, .025), abertura=14)
    if nome == 'P3':                                                    # do lado da pinça parada, alta: a trouxa inteira no fundo da cova, a pinça que a solta e os dois olhos. Deste lado a areia ao sol casa com a de P2 e P4
        k = _vai(t, *_plano('P3')); a = (.006, .031, .010); d = .416 - .018 * k; e, g = math.radians(40), math.radians(210)
        return dict(pos=(a[0] + d * math.cos(e) * math.cos(g), a[1] + d * math.cos(e) * math.sin(g), a[2] + d * math.sin(e)), alvo=a, mm=35, foco=(.003, .006, .006), abertura=16)
    if nome == 'P4':                                                    # quase de frente, a 31 graus: a beira da frente da cova não tapa a trouxa; olhos em cima, o monte de onde a areia sai à esquerda; quase parada
        k = _vai(t, *_plano('P4')); pos = _mistura((-.0418, -.2570, .1842), (-.0404, -.2470, .1782), k)
        return dict(pos=pos, alvo=(-.0039, .0120, .0210), mm=35, foco=(-.003, .012, .003), abertura=16)
    if nome == 'R':                                                     # rosto no maior close (meta A3): prova de pele e de rosto
        x, y, z = corpo(t); pos = (x, y - .030 - .172, z + .012)
        return dict(pos=pos, alvo=(x, y - .030, z + .004), mm=60, foco=(x + .021, y - .030, z + .01), abertura=22)
    raise KeyError(nome)
