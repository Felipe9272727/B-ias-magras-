# cameras_a.py: luz e câmeras da Cena A (20 s). Metros, segundos, graus. Serve para qualquer quadros por segundo.
# Palco: buraco na origem; o bicho entra pela direita (+X) e anda para -X numa linha uns 6 cm ATRÁS do buraco (y = +0,058),
# de frente para a câmera (-Y). Assim as pinças trabalham na frente do rosto, como nas metas, e não de lado.
# Lentes de verdade em sensor Super 35: macro 15 mm (P1), macro 35 mm (P2, P3, P4) e macro 60 mm (R).
import math

LUZ = dict(hdri='autumn_field_puresky', azimute=200, pontos=2.5, compensa=0.0)
PLANOS = [('P1', 0, 4), ('P2', 4, 9), ('P3', 9, 15), ('P4', 15, 20)]
LINHA_Y = .058          # por onde anda o centro do casco
PROVA = 361             # quadro da prova (30 por segundo): a pinça põe a trouxa


def _olha(pos, inclina, gira=0):
    """ponto para onde a câmera aponta: inclina = graus para baixo; gira = graus para a esquerda a partir de +Y"""
    i, g = math.radians(inclina), math.radians(90 + gira)
    return (pos[0] + math.cos(i) * math.cos(g), pos[1] + math.cos(i) * math.sin(g), pos[2] - math.sin(i))


def camera(nome, t, corpo):
    """corpo(t) = (x, y, z) do centro do casco, já alisado no tempo (quem calcula é o render.py, sempre com a cena inteira).
    Devolve pos, alvo (ponto no meio do quadro), mm, foco (ponto nítido) e abertura. Função só de t: nunca do pedaço nem da máquina."""
    if nome == 'P1':                                                    # parada, 9,5 cm do chão, como na meta A1
        pos = (.066, -.180, .095)
        return dict(pos=pos, alvo=_olha(pos, 15), mm=15, foco=(.10, LINHA_Y - .03, .045), abertura=16)
    if nome == 'P2':                                                    # acompanha no trilho, rente ao chão, 3/4 pela frente
        x, y, _ = corpo(t); a, d = math.radians(235), .285
        pos = (x + d * math.cos(a), y + d * math.sin(a), .036)
        return dict(pos=pos, alvo=(x - .004, y - .012, .030), mm=35, foco=(x - .012, y - .030, .03), abertura=16)
    if nome == 'P3':                                                    # de frente, como na meta A2; aproxima 8 mm em 6 s
        k = (t - 9) / 6; pos = (.002, -.232 + .008 * k, .071)
        return dict(pos=pos, alvo=_olha(pos, 10.5), mm=35, foco=(.01, .008, .01), abertura=16)
    if nome == 'P4':                                                    # do alto, 3/4: o buraco some debaixo da areia; aproxima 8 mm
        k = (t - 15) / 5; a, d, h = math.radians(247), .232 - .008 * k, .150 - .005 * k
        return dict(pos=(d * math.cos(a), d * math.sin(a), h), alvo=(.0, .018, .006), mm=35, foco=(0, 0, .002), abertura=16)
    if nome == 'R':                                                     # rosto no maior close (meta A3): prova de pele e de rosto
        x, y, z = corpo(t); pos = (x, y - .030 - .172, z + .012)
        return dict(pos=pos, alvo=(x, y - .030, z + .004), mm=60, foco=(x + .021, y - .030, z + .01), abertura=22)
    raise KeyError(nome)
