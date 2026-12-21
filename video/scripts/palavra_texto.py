"""Imprime a timeline como texto corrido com tempos (para revisão)."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
import importlib.util, sys
sys.path.insert(0, str(R / 'video/youtube/palavra'))
import roteiro_palavra as r
tl = json.load(open(R / 'video/remotion/public/timeline_palavra.json'))['cenas']
ini = 0
for c, t in zip(r.CENAS, tl):
    print(f"\n[{ini//1800}:{ini//30%60:02d}] {c['id']} ({t['visual']['tipo']}, {t['dur']/30:.0f}s) {c['visual'].get('titulo') or ''} {c['visual'].get('sub') or ''}")
    for it in c['itens']:
        k = it[0]
        if k == 'n': print('  NARRADOR:', it[1])
        elif k in ('fala', 'pensa'): print(f"  {it[1].upper()} {'(pensamento, eco)' if k == 'pensa' else 'diz'}: {it[2]}")
        elif k == 'dica': print(f"  dica {it[1]}: {it[2]}" + (f" [na tela: ela acha que é {it[3]['palpite']}]" if it[3].get('palpite') else ''))
        elif k in ('selo', 'meme', 'numero', 'votos'): print(f"  <{k}: {' / '.join(str(x) for x in it[1:] if x)}>")
    ini += t['dur']
