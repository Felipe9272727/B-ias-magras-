# cameras_demo.py: as câmeras da demo de 45 s que não são da Cena A, com a mesma luz da sequência. Mesmo formato do cameras_a.py.
# Relógio de cada uma (segundos do próprio arquivo de movimento; quadro = 1 + tempo x qps):
#   D1  0 a 5    = demo 10 a 15   pinça esquerda de perto, espiral inteira, a pinça abre e fecha devagar (meta B3). Lê do movimento onde está a palma e para onde ela olha
#   D2  20 a 30  = demo 35 a 45   depois da Cena A, SEM o bicho (corpo=nenhum): a mesma câmera do fim do P4 segura o chão liso por 3 s e sobe devagar até a praia vazia.
#                                 É um plano só, sem corte, para os grãos não trocarem de lugar no meio.
#                                 Na subida a lente abre de 35 para 18 mm (zoom) e a câmera termina a 1,8 m, 10 graus para o mar: praia inteira, vazia, com o lugar da cova ainda no quadro
import math
import cameras_a as A
LUZ = A.LUZ; TOM = dict(D1=0., D2=A.TOM['P4']); PLANOS = [('D1', 0., 5.), ('D2', 20., 30.)]; SEGURA, FIM = 22.8, 29.7

COMECO = dict(pos=(-.0404, -.2470, .1782), alvo=(-.0039, .0120, .0210))                  # onde o P4 antigo terminava, congelado até o P4 novo ser aprovado. Depois a D2 tem de sair do fim do P4 novo, no mesmo ângulo


def _calma(u, r=.30):
    """de 0 a 1: arranca devagar, anda em velocidade constante e freia devagar (r = parte do tempo em cada ponta); nem a aceleração dá tranco"""
    u = min(max(u, 0.), 1.); v = 1. / (1. - r); s = lambda q: q ** 3 - q ** 4 / 2                     # integral de q²(3 - 2q)
    return v * r * s(u / r) if u < r else 1. - v * r * s((1 - u) / r) if u > 1 - r else v * (r / 2 + u - r)


def camera(nome, t, corpo):
    if nome == 'D1':
        c, n = corpo.marca(0., 5.); az = math.degrees(math.atan2(n[1], n[0])) % 360; az = min(max(az if az > 90 else az + 360, 285.), 335.); a, e = math.radians(az), math.radians(6.); k = A._vai(t, 0., 5.); d = .385 - .020 * k       # de frente para a marca, com o rosto entrando à esquerda
        r = (-math.sin(a), math.cos(a)); dr = .020; alvo = (c[0] - r[0] * dr, c[1] - r[1] * dr, c[2] - .013); pos = (alvo[0] + d * math.cos(e) * math.cos(a), alvo[1] + d * math.cos(e) * math.sin(a), alvo[2] + d * math.sin(e))
        return dict(pos=pos, alvo=alvo, mm=60, foco=c, abertura=16)
    if nome == 'D2':
        c = COMECO; k = _calma((t - SEGURA) / (FIM - SEGURA)); p0, a0 = c['pos'], c['alvo']; i0 = math.degrees(math.atan2(p0[2] - a0[2], math.dist(p0[:2], a0[:2]))); g0 = math.degrees(math.atan2(a0[1] - p0[1], a0[0] - p0[0])) - 90
        # recua e sobe juntos, cada vez mais depressa na escala (como a distância), e freia: o lugar enterrado continua embaixo no quadro até o fim
        e = (3.2 ** k - 1) / 2.2; pos = (p0[0] + .46 * e, p0[1] - 2.62 * e, p0[2] + 1.62 * e); mm = 35. * (18. / 35.) ** k; i = i0 + (14. - i0) * k; g = g0 + (10. - g0) * k
        f = .305 * (5. / .305) ** k; u = A._olha(pos, i, g); foco = tuple(p + (q - p) * f for p, q in zip(pos, u))
        return dict(pos=pos, alvo=u, mm=mm, foco=foco, abertura=16 - 8 * k)
    raise KeyError(nome)
