"""Põe dentro do json do trecho a medida dos ossos do animal filmado (medida.json), com a folga dela.   python3 medida.py <pontos.json> <medida.json> <saida.json>"""
import json, sys
d, m = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
d.update({k: m[k] for k in ('ossos', 'folga_ossos', 'forma', 'folga_forma')})
json.dump(d, open(sys.argv[3], 'w'))
