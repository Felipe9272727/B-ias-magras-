"""Tira um quadro só de um caso inventado, como se fosse uma foto.   python3 corta.py <caso sem extensão> <quadro> <saida sem extensão>"""
import json, sys
import numpy as np
a, k, b = sys.argv[1], int(sys.argv[2]), sys.argv[3]
d, v = json.load(open(a + '.json')), np.load(a + '_verdade.npz')
d['pontos'] = {n: [p[k]] for n, p in d['pontos'].items()}
d['apoio'] = {p: s[k] for p, s in d['apoio'].items()}
d['fundo'] = []
if len(sys.argv) > 4:                                             # erro de marca feita à mão, o mesmo medido no 2D
    rg, M = np.random.default_rng(k), dict(garra=4.7, ponta=5.1, joelho=8.6, tornozelo=11.)
    for i, (n, p) in enumerate(d['pontos'].items()):
        s = next((x for j, x in M.items() if n.endswith(j)), 7.) / 1.11 * np.exp(rg.normal(0, .8))
        e = v['uv'][k, i] + rg.normal(0, s, 2)
        ve = bool(v['ve'][k, i])
        d['pontos'][n] = [[float(e[0]), float(e[1]), int(ve), .7 if ve else 0.]]
    d.update(trecho='foto', versao='imitado', largura_casco_px=420.)
json.dump(d, open(b + '.json', 'w'))
np.savez(b + '_verdade.npz', **{n: v[n][k:k + 1] if n in ('X', 'uv', 've', 'apoio', 'R', 'C') else v[n] for n in v.files})
