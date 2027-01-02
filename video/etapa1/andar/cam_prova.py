"""Câmeras PROVISÓRIAS do relógio 3, só para as provas daqui (juizes/DECISAO_v21.md): P1 a 17 graus de altura e fora do frontal, P2 três quartos pelo lado E a 27 graus, P3 de cima em
diagonal, P4 girado 30 graus. O bloco LUZ manda nas câmeras de verdade. P1 acompanha o bicho de longe; as outras ficam paradas."""
import math
import chao
_p = chao.relogio()['planos']
PLANOS = [(n, *_p[n]) for n in ('P1', 'P2', 'P3', 'P4')]
# giro (0 = de frente para o bicho, positivo = para o lado E), altura em graus, distância, alvo, mm
VE = dict(P1=(-16, 17, .56, None, 40), P2=(38, 27, .40, (.012, .030, .012), 38), P3=(-24, 50, .36, (.000, .020, .004), 38), P4=(30, 30, .40, (.000, .028, .010), 40))


def camera(n, t, corpo=None):
    g, h, d, alvo, mm = VE[n]
    if alvo is None:
        x = corpo(t)[0] if corpo else .25
        alvo = (.55 * x - .01, .040, .016)
    g, h = math.radians(g), math.radians(h)
    return dict(pos=(alvo[0] + d * math.cos(h) * math.sin(g), alvo[1] - d * math.cos(h) * math.cos(g), alvo[2] + d * math.sin(h)), alvo=alvo, mm=mm)
