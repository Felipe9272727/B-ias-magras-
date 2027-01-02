"""Prepara o json do 2D para o ajuste: põe a medida dos ossos do animal filmado (com a folga dela) e acerta o peso de cada ponto pelos avisos de quem marcou.
    python3 medida.py <pontos.json> <medida.json> <saida.json>"""
import json, sys
d, m = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
d.update({k: m[k] for k in ('ossos', 'folga_ossos', 'forma', 'folga_forma')})
for n, V in d['pontos'].items():
    fora = n.startswith('pinca') or (n.startswith('olho') and n.endswith('ponta'))      # não servem
    fora = fora or n in ('casco_te', 'casco_td')                                        # ombro do contorno: muda de lugar na casca conforme o ângulo, não é um ponto
    k = 1.
    for p in V:
        if fora or p[0] is None:
            p[:] = [None, None, 0, 0]
        else:                                                                           # de 0,30 a 0,45 pode estar errado: pesa pouco
            p[3] = round(k * max(.04, min(1., (p[3] - .28) / .32)) * p[3] ** .5, 3)
json.dump(d, open(sys.argv[3], 'w'))
