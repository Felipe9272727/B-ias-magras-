# compara.py <saida.txt> <trilha.flac|wav>...: leitura de maquina (AST e CLAP) do trecho de andar (0 a 6,3 s) e do de puxar areia (13 a 17,5 s) de cada versao da pista
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from folha import le, SR
from ouvido import Ouvido
F = ['a small crab walking on dry sand', 'a person walking on sand', 'a person walking on gravel', 'a horse trotting', 'an insect or tiny animal scuttling', 'a small animal digging in sand', 'a person digging with a shovel', 'white noise or spray', 'a quiet beach with distant waves', 'wind', 'rain', 'fire crackling']
o = Ouvido(F); out = open(sys.argv[1], 'w')
for p in sys.argv[2:]:
    x = le(p, 1)
    for n, a, b in (('andar', 0, 6.3), ('puxar', 13, 17.5)):
        A, C, _ = o.ouve(x[int(a * SR):int(b * SR)], 5); l = f'{os.path.basename(p):34s} {n}: AST ' + ', '.join(f'{k} {v}' for k, v in A) + ' | CLAP ' + ', '.join(f'{k} {v}' for k, v in C); print(l, flush=True); out.write(l + '\n')
