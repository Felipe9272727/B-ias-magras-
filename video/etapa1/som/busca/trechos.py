# trechos.py <pasta> <id,id,...> [dmin dmax junta acima]: lista os pedacos de som separados por silencio em cada gravacao
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from folha import le
from acha import trechos
F = json.load(open(sys.argv[1] + '/fichas.json')); k = [float(v) for v in sys.argv[3:]]
for i in sys.argv[2].split(','):
    R, c = trechos(le(f'{sys.argv[1]}/{i}.flac', 1), *k); print(f'{i} {F[i]["titulo"][:44]} fundo {c} | ' + ' '.join(f'{a:g}-{b:g}({p:.0f},{n},{ce/1000:.1f}k,{m})' for a, b, p, n, ce, m in R))
