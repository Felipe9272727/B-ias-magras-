# cameras_a.py: luz e câmeras da Cena A (20 s). Metros, segundos, graus. Serve para qualquer quadros por segundo.
# Palco: buraco na origem; o bicho entra pela direita (+X) e anda para -X numa linha 6 a 8 cm ATRÁS do buraco, de frente para a câmera (-Y).
# Assim as pinças trabalham na frente do rosto, como nas metas, e não de lado.
# Lentes que existem, em sensor Super 35 (24,89 mm): 20 mm (P1), 28 mm (P2), 35 mm macro (P3), 50 mm macro (P4) e 60 mm macro (R).
# Direção de cada plano (azimute de onde a câmera olha; 270 = de frente): P1 247 a 17 graus de altura, P2 305 a 27, P3 210 a 40, P4 298 a 25. Todo corte muda mais de 55 graus, sempre do mesmo lado da linha em que o bicho anda.
# Depois de mexer aqui: python3 rascunho.py ... confere em segundos, sem Blender, se olhos, trouxa e pinças ficam dentro do quadro.
import json, math, os

LUZ = dict(hdri='autumn_field_puresky', azimute=225, pontos=2.3, compensa=0., rebate=0.)       # 225: com 200 a trouxa do P3 ficava 2% ao sol; com 225, 60%
# acerto de cor por plano, em pontos: a luz não muda, mas a mesma areia clareia quando a câmera fica de costas para o sol (P2) e escurece de lado (P3). Medido com mesma_areia.py: 1,4 ponto de diferença sem isto
TOM = dict(P1=-.25, P2=.4, P3=0., P4=.25)          # pontos de exposição por plano, decididos em 02/01/2027: P2 e P4 olham a areia de costas para o sol; sem isto ela muda 2,7 vezes no corte P1-P2. Só aqui: a cor final (cor_final.py, 0,6) vem depois e não mexe no brilho
GRAOS = {}                                # plano que precisar de instâncias para caber na memória: dict(P2='inst'). Na T4 a malha única poupa 27 s por quadro em P1: as instâncias são reentregues à placa a cada quadro
SEM_COSTA = ('P2', 'P3', 'P4')            # olham para baixo: nada além de 1 m aparece, então a costa nem é carregada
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


def _de(alvo, az, el, d):
    """lugar da câmera: a d metros do alvo, vista do azimute az, el graus acima"""
    a, e = math.radians(az), math.radians(el); return (alvo[0] + d * math.cos(e) * math.cos(a), alvo[1] + d * math.cos(e) * math.sin(a), alvo[2] + d * math.sin(e))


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
    if nome == 'P1':                                                    # do lado da cova, a uns 17 graus de altura e 25 fora do frontal: a cova perto e legível no terço esquerdo desde o começo, o vulcão no fundo, e o bicho entra pela direita e cresce vindo para cá
        k = _vai(t, *_plano('P1')); pos = _mistura((-.045, -.290, .130), (.000, -.225, .114), k)
        return dict(pos=pos, alvo=_olha(pos, 11. + 3.6 * k, -30.3 + 5.6 * k), mm=18, foco=_mistura((.20, .02, .02), (.12, .03, .02), k), abertura=16)
    if nome in ('P2', 'P2b'):                                           # três quartos pelo lado da pinça que carrega: a pinça livre fica atrás da cova; acompanha no trilho e para um pouco antes do bicho
        a, X = _trilho(corpo); k = min(max((t - a) * 120, 0.), len(X) - 1); i = min(int(k), len(X) - 2); x = X[i] + (X[i + 1] - X[i]) * (k - i); y = corpo(M['parado'] + 1)[1]
        az, el, d_, mm = (305, 31, .378, 28) if nome == 'P2' else (325, 29, .37, 28); al = (x - .009 - .022 * _vai(t, 4.8, 6.9), y - .028 + .006 * _vai(t, 4.8, 6.9), .014 + .004 * _vai(t, 4.8, 6.9))
        return dict(pos=_de(al, az, el, d_), alvo=al, mm=mm, foco=(x + .010, y - .045, .022), abertura=16)
    if nome == 'P3':                                                    # do lado da pinça parada, alta: a trouxa inteira no fundo da cova, a pinça que a solta e os dois olhos. Deste lado a areia ao sol casa com a de P2 e P4
        k = _vai(t, *_plano('P3')); a = (.006, .031, .010); d = .446 - .018 * k; e, g = math.radians(40), math.radians(210)
        return dict(pos=(a[0] + d * math.cos(e) * math.cos(g), a[1] + d * math.cos(e) * math.sin(g), a[2] + d * math.sin(e)), alvo=a, mm=35, foco=(.003, .006, .006), abertura=16)
    if nome in ('P4', 'P4b'):                                           # fora do eixo e com lente mais longa, para a altura do monte aparecer contra a sombra. Para de andar em 18,7 s: dali em diante ela funde com a D2 (fusao.sh)
        k = _vai(t, _plano('P4')[0], 18.7); az, el, d_, al = (298, 25, .515, (.0115, .0295, .0215)) if nome == 'P4' else (242, 21, .50, (.002, .026, .020))
        return dict(pos=_de(al, az, el, d_ - .018 * k), alvo=al, mm=50, foco=(-.003, .012, .006), abertura=16)
    if nome == 'R':                                                     # rosto no maior close (meta A3): prova de pele e de rosto
        x, y, z = corpo(t); pos = (x, y - .030 - .172, z + .012)
        return dict(pos=pos, alvo=(x, y - .030, z + .004), mm=60, foco=(x + .021, y - .030, z + .01), abertura=22)
    raise KeyError(nome)
