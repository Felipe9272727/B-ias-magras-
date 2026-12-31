#!/usr/bin/env bash
# copia o log oficial para a árvore e mede cada cena do roteiro (letras / 14,5 por segundo + pausas)
cd "$(dirname "$0")"; mkdir -p ../../../bolao/partidas/calote_oficial; cp /storage/emulated/0/claudeopus/B-ias-magras-/bolao/partidas/calote_oficial/partida.json ../../../bolao/partidas/calote_oficial/
python3 - "$@" <<'P'
import sys, importlib; sys.path.insert(0,'.')
def pl(it):
    for x in it:
        if isinstance(x,list): yield from pl(x)
        else: yield x
tot=0; let=0
for m in sys.argv[1:]:
    mod=importlib.import_module(m); C=getattr(mod,'CENAS',None) or getattr(mod,m.upper())
    for nome,it in C:
        L=[x for x in pl(it) if x['k'] in 'NFP']; c=sum(len(x['tx']) for x in L); w=sum(x['s'] for x in pl(it) if x['k']=='W'); print(f"{nome:9} {len(L):3} falas {c/14.5+w+0.15*len(L):6.1f} s"); tot+=c/14.5+w+0.15*len(L); let+=c
print('total %d:%02d'%(tot//60,tot%60),'letras',let)
P
