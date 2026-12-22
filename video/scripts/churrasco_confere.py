"""Confere o roteiro do churrasco: toda fala e todo pensamento de IA tem que existir no log da partida; conta letras."""
import json, re, sys, unicodedata
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / 'video/youtube/churrasco'), str(R / 'video/scripts')]
from roteiro_churrasco import CENAS  # noqa: E402
from churrasco_voz import plano  # noqa: E402
L = {k: json.load(open(p)) for k, p in ((1, R / 'churrasco/logs/p1_7.json'), (2, R / 'churrasco/logs/p2_7.json')) if p.exists()}
nz = lambda s: re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]+', ' ', ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn'))).strip()  # noqa: E731
def textos(o, q, dono=None, chave=''):
    """(texto, é pensamento?) de cada coisa que q disse"""
    if isinstance(o, dict):
        d = o.get('ia', dono)
        for k, v in o.items(): yield from textos(v, q, k if k in 'haiku sonnet qwen luna mimo glm deepseek minimax felipe'.split() else d, k)
    elif isinstance(o, list):
        for v in o: yield from textos(v, q, dono, chave)
    elif isinstance(o, str) and dono == q: yield o, chave == 'pensamento'
nn = na = ruim = n = 0
for nome, it in CENAS:
    for x in plano(it):
        if x['k'] == 'N': nn += len(x.get('fala') or x['tx'])
        if x['k'] in 'FP':
            n += 1; na += len(x.get('fala') or x['tx'])
            if not any(nz(x['tx']) in nz(s) and p == (x['k'] == 'P') for s, p in textos(L[x.get('log', 1)], x['q'])): ruim += 1; print('NAO BATE', nome, x['q'], x['k'], x['tx'])
print(f'falas de IA {n}, fora do log {ruim} | letras: narrador {nn}, IAs {na}, total {nn + na}'); sys.exit(1 if ruim else 0)
