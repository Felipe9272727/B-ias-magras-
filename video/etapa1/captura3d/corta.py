"""Tira um quadro só de um caso inventado, como se fosse uma foto.   python3 corta.py <caso sem extensão> <quadro> <saida sem extensão>"""
import json, sys
import numpy as np
a, k, b = sys.argv[1], int(sys.argv[2]), sys.argv[3]
d, v = json.load(open(a + '.json')), np.load(a + '_verdade.npz')
d['pontos'] = {n: [p[k]] for n, p in d['pontos'].items()}
d['apoio'] = {p: s[k] for p, s in d['apoio'].items()}
d['fundo'] = []
json.dump(d, open(b + '.json', 'w'))
np.savez(b + '_verdade.npz', **{n: v[n][k:k + 1] if n in ('X', 'uv', 've', 'apoio', 'R', 'C') else v[n] for n in v.files})
