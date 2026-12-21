"""Mostra as partidas do log: ver.py N [N2...]"""
import json, sys, pathlib
d = json.load(open(pathlib.Path(__file__).parent / 'logs' / 'campeonato_21.json'))
ps = d['partidas'] if isinstance(d, dict) else d
for p in ps:
    if str(p['n']) not in sys.argv[1:]: continue
    print('\n#####', p['n'], p['tipo'], p['palavra'], p.get('parecida') or '', '| imp', p['impostora'], '|', p.get('resultado'), p.get('chute') or p.get('chutes') or '', p.get('placar_depois'))
    for x in p['dicas']: print(f" D{x['rodada']} {x['ia']}={x['dica']} | pal:{x.get('palpite')} susp:{x.get('suspeita')} | {x['pensamento']}")
    for x in p.get('conversa', []): print(f" C {x['ia']}: {x['fala']} || {x['pensamento']} {x.get('palpite') or ''}")
    for k, v in p.get('votos', {}).items(): print(f" V {k}->{v['voto']} | {v['motivo']} | {v['pensamento']}")
    for k, v in p.get('reacoes', {}).items(): print(f" R {k}: {v['fala']} || {v.get('anotacao')}")
