"""Escolhe quadros para a prévia: um por cena, no meio do overlay mais cheio. Uso: palavra_quadros.py [prefixo de cena...]"""
import json, sys, pathlib
R = pathlib.Path(__file__).resolve().parents[1] / 'remotion'
ini, out = 0, []
for c in json.load(open(R / 'public/timeline_palavra.json'))['cenas']:
    if len(sys.argv) < 2 or any(c['id'].startswith(x) for x in sys.argv[1:]):
        o = [x for x in c['over'] if x['tipo'] in ('selo', 'meme', 'fala', 'pensa', 'numero', 'dica')]
        m = next((x for t in ('meme', 'numero', 'selo', 'pensa', 'fala', 'dica') for x in reversed(o) if x['tipo'] == t), None)
        f = min(c['dur'] - 3, m['at'] + m['dur'] // 2) if m else c['dur'] * 3 // 4
        out.append((ini + f) * 2); print(ini + f, c['id'], m and m['tipo'])
    ini += c['dur']
(R / 'palavra_quadros.txt').write_text(' '.join(map(str, out)) + '\n')
