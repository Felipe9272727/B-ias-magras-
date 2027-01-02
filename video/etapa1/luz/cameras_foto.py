# cameras_foto.py: a mesma câmera da foto real de comparação, para ver se a nossa luz e a nossa lente parecem fotografia.
# Foto: Blue Land Crab (Cardisoma guanhumi), Keenan Adams, U.S. Fish and Wildlife Service, domínio público.
# Dados gravados nela: Canon Rebel XSi (sensor de 22,2 mm), 260 mm, f/8, 1/500 s, ISO 200; sol duro vindo da esquerda da imagem.
import math
LUZ = dict(hdri='autumn_field_puresky', azimute=197, pontos=2.5)
PLANOS = [('G', 0, 20)]


def camera(nome, t, corpo):
    x, y, z = corpo(t); d, h = 2.68, math.radians(11)                   # casco de 8 cm ocupando 35% da largura, como na foto
    return dict(pos=(x + .05, y - d * math.cos(h), z + d * math.sin(h)), alvo=(x + .012, y, z - .012), mm=260, foco=(x, y - .030, z), abertura=8, sensor=22.2)
