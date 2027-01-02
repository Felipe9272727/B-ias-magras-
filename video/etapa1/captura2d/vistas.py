"""Quadros soltos marcados a mao -> json/<nome>.json (sem rastreio). uso: python3 vistas.py vistas1 <versao>"""
import json
import os
import sys

import marcas as K

AQUI = os.path.dirname(os.path.abspath(__file__))
nome, versao = sys.argv[1], int(sys.argv[2])
cab, M = K.le(nome)
ts = sorted({t for v in M.values() for t in v})
F = json.load(open(f'{AQUI}/fontes.json', encoding='utf-8'))[cab['video']]
P = {}
for n in K.NOMES:
    P[n] = []
    for t in ts:
        m = M[n].get(t)
        P[n].append([None, None, 0, 0.0] if m is None else [m[0], m[1], 1, 0.9 if m[2] == 1 else 0.45])
J = {'video': cab['video'], 'autor': F['autor'], 'licenca': F['licenca'], 'pagina': F.get('pagina'), 'trecho': nome, 'versao': versao, 'tipo': 'quadros soltos', 'tempos': ts,
     'largura': 1920, 'altura': 1080, 'nota': cab['nota'], 'erro_px': {'0.9': 5, '0.45': 15}, 'pontos': P}
json.dump(J, open(f'{AQUI}/json/{nome}.json', 'w'), separators=(',', ':'), ensure_ascii=False)
for k, t in enumerate(ts):
    print(t, sum(v[k][2] for v in P.values()), 'pontos')
