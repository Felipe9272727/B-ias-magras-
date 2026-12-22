"""Confere o roteiro de A CEIA: toda fala de IA tem que existir no log; conta letras para a voz."""
import json, re, sys, unicodedata
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'video/youtube/natal'))
from roteiro_natal import CENAS  # noqa: E402
IDS = 'haiku sonnet qwen luna mimo glm deepseek minimax'.split()
L = {k: json.load(open(R / f'natal/logs/ceia_{k}.json')) for k in (1, 11)}
nz = lambda s: re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9\u4e00-\u9fff ]+', ' ', ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn'))).strip()  # noqa: E731
def textos(o, q, dono=None):
    if isinstance(o, dict):
        d = o.get('ia', dono)
        for k, v in o.items(): yield from textos(v, q, k if k in IDS else o.get('expulso') if k == 'fala_expulso' else d)
    elif isinstance(o, list):
        for v in o: yield from textos(v, q, dono)
    elif isinstance(o, str) and dono == q: yield o
nn = na = ruim = n = 0
for nome, it in CENAS:
    for x in it:
        if x['k'] == 'N': nn += len(x.get('fala') or x['tx'])
        if x['k'] in 'FP':
            n += 1; na += len(x.get('fala') or x['tx'])
            if not any(nz(x.get('orig') or x['tx']) in nz(s) for s in textos(L[x.get('log', 11)], x['q'])): ruim += 1; print('NAO BATE', nome, x['q'], x['tx'])
print(f'falas de IA {n}, fora do log {ruim} | letras: narrador {nn}, IAs {na}, total {nn + na}')
sys.exit(1 if ruim else 0)
