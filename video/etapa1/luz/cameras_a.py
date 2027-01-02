# cameras_a.py: luz e câmeras da Cena A (20 s). Metros, segundos, graus. Serve para qualquer quadros por segundo.
# Palco: buraco na origem; o bicho entra pela direita (+X) e anda para -X numa linha 6 a 8 cm ATRÁS do buraco, de frente para a câmera (-Y).
# Assim as pinças trabalham na frente do rosto, como nas metas, e não de lado.
# Lentes que existem, em sensor Super 35 (24,89 mm): 15 mm macro (P1), 24 mm (P2, P4), 35 mm macro (P3) e 60 mm macro (R).
# Depois de mexer aqui: python3 rascunho.py ... confere em segundos, sem Blender, se olhos, trouxa e pinças ficam dentro do quadro.
import math

LUZ = dict(hdri='autumn_field_puresky', azimute=200, pontos=2.5, compensa=0.0)
PLANOS = [('P1', 0, 4), ('P2', 4, 9), ('P3', 9, 15), ('P4', 15, 20)]
LINHA_Y = .080          # por onde anda o centro do casco (o plano 'cenaA' do ANDAR usa 0,082 a 0,084)
PROVA = 361             # quadro da prova (30 por segundo): a pinça põe a trouxa


def _olha(pos, inclina, gira=0):
    """ponto para onde a câmera aponta: inclina = graus para baixo; gira = graus para a esquerda a partir de +Y"""
    i, g = math.radians(inclina), math.radians(90 + gira)
    return (pos[0] + math.cos(i) * math.cos(g), pos[1] + math.cos(i) * math.sin(g), pos[2] - math.sin(i))


def _vai(t, a, b):
    """0 antes de a, 1 depois de b; no meio acelera e freia como mão de gente (sem degrau de velocidade nem de aceleração)"""
    u = min(max((t - a) / (b - a), 0.), 1.); return u * u * u * (u * (6 * u - 15) + 10)


def _mistura(p, q, k): return tuple(a + (b - a) * k for a, b in zip(p, q))


def camera(nome, t, corpo):
    """corpo(t) = (x, y, z) do centro do casco, já alisado no tempo (quem calcula é o contas.py, sempre com a cena inteira).
    Devolve pos, alvo (ponto no meio do quadro), mm, foco (ponto nítido) e abertura. Função só de t: nunca do pedaço nem da máquina."""
    if nome == 'P1':                                                    # parada, 9 cm do chão (meta A1)
        pos = (.086, -.152, .088)
        return dict(pos=pos, alvo=_olha(pos, 15), mm=15, foco=(.10, LINHA_Y - .03, .035), abertura=16)
    if nome == 'P2':                                                    # acompanha no trilho, 3/4 pela frente, patas inteiras no quadro (meta C1)
        x, y, _ = corpo(t); a, d = math.radians(235), .262; pos = (x + d * math.cos(a), y + d * math.sin(a), .074)
        return dict(pos=pos, alvo=_olha(pos, 11.5, 235 - 270 + 1), mm=24, foco=(x - .020, y - .040, .02), abertura=14)
    if nome == 'P3':                                                    # de frente e mais do alto: a pinça solta a trouxa no fundo do buraco (meta A2)
        k = _vai(t, 9, 15); pos = (.002, -.246 + .010 * k, .122 - .003 * k)
        return dict(pos=pos, alvo=_olha(pos, 20), mm=35, foco=(.0, .012, .005), abertura=16)
    if nome == 'P4':                                                    # baixa e mais longe: rosto e buraco juntos (meta C2); nos 2 s finais o foco desce para a areia lisa (meta C3)
        pos = (-.030, -.196, .076); f = _mistura((-.01, .036, .02), (-.004, -.010, .0), _vai(t, 17.9, 18.9))
        return dict(pos=pos, alvo=_olha(pos, 13, -6), mm=24, foco=f, abertura=8)
    if nome == 'R':                                                     # rosto no maior close (meta A3): prova de pele e de rosto
        x, y, z = corpo(t); pos = (x, y - .030 - .172, z + .012)
        return dict(pos=pos, alvo=(x, y - .030, z + .004), mm=60, foco=(x + .021, y - .030, z + .01), abertura=22)
    raise KeyError(nome)
