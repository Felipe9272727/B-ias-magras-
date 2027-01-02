# audicao.py <biblioteca> <anima.npz> <planos.json> <saida>: o mesmo andar com cada grupo de toques, para comparar; folha com onda, espectro e o palpite das maquinas
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import monta_som as M
from monta_som import SR, grava
from folha import faixa, junta
from ouvido import Ouvido
bib, anima, planos, saida = sys.argv[1:5]; F = sorted({s['familia'] for s in json.load(open(bib + '/indice.json'))['sons'] if s['familia'][0] == 't'}); T = []; L = []
O = Ouvido(['a small crab walking on dry sand', 'many small legs walking on sand', 'an insect or tiny animal scuttling', 'a person walking on sand', 'a person walking on gravel', 'a person walking on dry leaves', 'footsteps on wood', 'typing on a keyboard', 'tapping on a table', 'mouse clicks', 'rain drops', 'fire crackling', 'a horse trotting', 'vinyl record crackle', 'eating chips', 'rustling paper', 'writing with a pencil', 'a clock ticking', 'stones hitting each other', 'popcorn popping'])
M.EVENTOS['solta'] = []
for f in F:
    for c, alvo in (('com', -30.), ('sem', -90.)):
        t, m, r = M.monta(bib, anima, None, planos, 7.4, 7, False, alvo, {'pata_areia': f})
        x = t.mean(1)
        if c == 'com': grava(f'{saida}/{f}.wav', t); k = r
        a, b, n = O.ouve(x); L.append((f, c, a[:4], b[:5])); print(f, c, 'AST', a[:4], 'CLAP', b[:5], flush=True)
        if c == 'sem': T.append(faixa(x, 990, f'{f}  {k["toques"]} toques, total {k["volume"]["total"]} LUFS, patas {k["volume"]["patas"]}, pico {k["pico_real"]}, acima da cama {k["toque_acima_da_cama_db"]}', ['AST ' + ', '.join(f'{u} {v}' for u, v in a[:4]), 'CLAP ' + ', '.join(f'{u} {v}' for u, v in b[:4])], he=100))
print(junta(T, 2, f'{saida}/audicao.jpg'))
