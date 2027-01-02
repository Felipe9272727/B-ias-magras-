# cameras_demo.py: as câmeras da demo de 45 s que não são da Cena A, com a mesma luz da sequência. Mesmo formato do cameras_a.py.
# Relógio de cada uma (segundos do próprio arquivo de movimento; quadro = 1 + tempo x qps):
#   D1  0 a 5    = demo 10 a 15   pinça esquerda de perto, espiral inteira, a pinça abre e fecha devagar (meta B3). Lê do movimento onde está a palma e para onde ela olha
#   D2  20 a 27,2 (montagem de 02/01: 217 quadros)   depois da Cena A, SEM o bicho (corpo=nenhum): a mesma câmera do fim do P4 segura o chão liso por 3 s e sobe devagar até a praia vazia.
#                                 É um plano só, sem corte, para os grãos não trocarem de lugar no meio.
#                                 Na subida a lente abre de 50 para 18 mm (zoom) e a câmera termina a 1,8 m, 10 graus para o mar: praia inteira, vazia, com o lugar da cova ainda no quadro
import math
import cameras_a as A
LUZ = A.LUZ; PLANOS = [('D1', 0., 7.7), ('D2', 20., 30.)]; SEGURA, FIM = 21.7, 27.1

COMECO = A.camera('P4', A._plano('P4')[1], None)                                         # a D2 sai exatamente de onde o P4 termina: mesmo lugar, mira, lente, foco e exposição
FINAL = (.4196, -2.8670, 1.7982)                                                          # onde a câmera termina, a 1,8 m (o mesmo lugar de antes do P4 novo)


def _calma(u, r=.30):
    """de 0 a 1: arranca devagar, anda em velocidade constante e freia devagar (r = parte do tempo em cada ponta); nem a aceleração dá tranco"""
    u = min(max(u, 0.), 1.); v = 1. / (1. - r); s = lambda q: q ** 3 - q ** 4 / 2                     # integral de q²(3 - 2q)
    return v * r * s(u / r) if u < r else 1. - v * r * s((1 - u) / r) if u > 1 - r else v * (r / 2 + u - r)


def _na_tela(pos, i, g, mm, lugar=(0., 0., 0.)):
    """onde o lugar enterrado aparece (0,0 = centro), com a câmera em pos, inclinada i graus para baixo e girada g"""
    i, g = math.radians(i), math.radians(90 + g); d = [b - a for a, b in zip(pos, lugar)]; f = (math.cos(i) * math.cos(g), math.cos(i) * math.sin(g), -math.sin(i)); r = (math.sin(g), -math.cos(g), 0.); c = (math.sin(i) * math.cos(g), math.sin(i) * math.sin(g), math.cos(i))
    e = lambda w: sum(a * b for a, b in zip(w, d)); return mm * e(r) / e(f), mm * e(c) / e(f)


def _mira(pos, mm, u, v, i, g):
    """a inclinação e o giro que põem o lugar enterrado no ponto (u, v) da tela"""
    for _ in range(12):
        a = _na_tela(pos, i, g, mm); h = 1e-3; b, c = _na_tela(pos, i + h, g, mm), _na_tela(pos, i, g + h, mm); A, B, C, D = (b[0] - a[0]) / h, (c[0] - a[0]) / h, (b[1] - a[1]) / h, (c[1] - a[1]) / h; x, y = u - a[0], v - a[1]; n = A * D - B * C; i += (D * x - B * y) / n; g += (A * y - C * x) / n
    return i, g


TOM = dict(D1=.3, D2=lambda t: A.TOM['P4'] * (1. - _calma((t - SEGURA) / (FIM - SEGURA))))      # começa na exposição do P4 e volta a zero devagar, junto com a subida


def camera(nome, t, corpo):
    if nome == 'D1':
        c, n = corpo.marca(.7, 5.7); az = math.degrees(math.atan2(n[1], n[0])) % 360; az = min(max(az if az > 90 else az + 360, 240.), 335.); a, e = math.radians(az), math.radians(6.); k = (t - .7) / 5.; d = .385 - .025 * k       # de frente para a marca, com o rosto entrando à esquerda
        r = (-math.sin(a), math.cos(a)); dr = .020; alvo = (c[0] - r[0] * dr, c[1] - r[1] * dr, c[2] - .013); pos = (alvo[0] + d * math.cos(e) * math.cos(a), alvo[1] + d * math.cos(e) * math.sin(a), alvo[2] + d * math.sin(e))
        return dict(pos=pos, alvo=alvo, mm=60, foco=c, abertura=16)
    if nome == 'D2':
        c = COMECO; k = _calma((t - SEGURA) / (FIM - SEGURA)); p0, a0 = c['pos'], c['alvo']; i0 = math.degrees(math.atan2(p0[2] - a0[2], math.dist(p0[:2], a0[:2]))); g0 = math.degrees(math.atan2(a0[1] - p0[1], a0[0] - p0[0])) - 90
        # recua e sobe juntos, cada vez mais depressa na escala (como a distância), e freia: o lugar enterrado continua embaixo no quadro até o fim
        e = (3.2 ** k - 1) / 2.2; pos = tuple(p + (q - p) * e for p, q in zip(p0, FINAL)); mm = c['mm'] * (18. / c['mm']) ** k
        # a mira sai do lugar enterrado: na tela ele vai em linha reta de onde está no fim do P4 até onde fica na praia vazia, sem ir e voltar
        (u0, v0), (u1, v1) = _na_tela(p0, i0, g0, c['mm']), _na_tela(FINAL, 14., 10., 18.); i, g = _mira(pos, mm, u0 + (u1 - u0) * k, v0 + (v1 - v0) * k, i0 + (14. - i0) * k, g0 + (10. - g0) * k)
        f0 = sum((q - p) * (a - p) for p, a, q in zip(p0, a0, c['foco'])) / math.dist(p0, a0); f = f0 * (5. / f0) ** k; u = A._olha(pos, i, g); foco = tuple(p + (q - p) * f for p, q in zip(pos, u))
        return dict(pos=pos, alvo=u, mm=mm, foco=foco, abertura=16 - 8 * k)
    raise KeyError(nome)
