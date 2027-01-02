"""Separa os quadros soltos do 2D (vistas1.json) em trechos de um quadro só.   python3 fotos.py <vistas.json> <pasta de saida>   escreve foto_<tempo>.json e imprime os nomes"""
import json, sys
d = json.load(open(sys.argv[1]))
# pés no chão: conferido na imagem (bicho parado, pontas na areia) só nestes quadros; nos outros não se sabe
PARADO = (9.8, 103.0)
for k, t in enumerate(d['tempos']):
    P = {n: [v[k]] for n, v in d['pontos'].items()}
    ap = {n[:-6]: '#' if t in PARADO and v[0][0] is not None else '?' for n, v in P.items() if n.startswith('pata') and n.endswith('_ponta')}
    x = {a: b for a, b in d.items() if a not in ('tempos', 'pontos', 'erro_px')}
    x.update(trecho='foto', versao='%s (%s)' % (d['versao'], t), t0=t, t1=t, fps=25., fundo=[], pontos=P, apoio=ap, largura_casco_px=330.)
    json.dump(x, open(f'{sys.argv[2]}/foto_{t}.json', 'w'))
    print(f'foto_{t}')
