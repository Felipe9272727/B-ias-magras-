# custo.py <tempos.jsonl>: separa o tempo do quadro em parte fixa (mover a areia, entregar a cena, montar a arvore) e parte que cresce com pixels x amostras
import json, sys
import numpy as np
L = [json.loads(l) for l in open(sys.argv[1])]; L = [x for x in L if x['s'] < 3000]; nomes = sorted({(x['nome'], x['linhas'], x['amostras']) for x in L})
for n, h, a in nomes: s = [x['s'] for x in L if x['nome'] == n]; print('CUSTO %-10s %4d linhas %3d amostras: mediana %.1f s, de %.1f a %.1f (%d quadros)' % (n, h, a, np.median(s), min(s), max(s), len(s)))
y = [(np.median([x['s'] for x in L if x['nome'] == n]), (h / 1080) ** 2 * a / 64) for n, h, a in nomes if n not in ('principal', 'guia')]
if len(y) >= 2: A = np.array([[1, v] for _, v in y]); c = np.linalg.lstsq(A, np.array([v for v, _ in y]), rcond=None)[0]; print('CUSTO conta: fixo %.1f s + %.1f s por janela de 1080 linhas a 64 amostras' % tuple(c))
