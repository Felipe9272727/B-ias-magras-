"""Preenche o DESCRICAO.md com duração, capítulos, elenco e músicas reais da timeline. Uso: palavra_pacote.py <saida.md>"""
import json, sys, pathlib
R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'jogos'))
tl = json.load(open(R / 'video/remotion/public/timeline_palavra.json'))['cenas']
mus = {m['id']: m['title'] for m in json.load(open(R / 'video/remotion/public/music/music.json'))}
CAP = {'ab1': 'O bilhete', 'regra': 'Como funciona', 'p1_titulo': 'Partida 1: O doce', 'p2_titulo': 'Partida 2: Quilogramas', 'p3_titulo': 'Partida 3: Elevador', 'p4_titulo': 'Partida 4: Siso é um dente',
       'p5_titulo': 'Partida 5: O berço do zumbi', 'p6_titulo': 'Partida 6: MiniMax x MiniMax', 'p7_titulo': 'Partida 7: Tatuí', 'p8_titulo': 'Partida 8: A vez do MiMo', 'ato2': 'Partida 9: Ela não sabe que é a impostora',
       'p10_titulo': 'Partida 10: Café ou chá?', 'ato3': 'Final: Eu menti', 'premios': 'Os prêmios'}
ini, cap, usadas = 0, [], []
for c in tl:
    s = ini // 30
    if c['id'] in CAP: cap.append(f"{s // 60}:{s % 60:02d} {CAP[c['id']]}")
    if c.get('musica') and mus[c['musica']] not in usadas: usadas.append(mus[c['musica']])
    ini += c['dur']
from motor_jogos import ELENCO
MODELO = {'sonnet': 'Claude Sonnet 5.6'}  # o atalho 'sonnet' já apontava para o 5.6 no dia da gravação (conferido no modelUsage)
ids = ['haiku', 'sonnet', 'qwen', 'luna', 'mimo', 'glm', 'deepseek', 'minimax']
el = {e['id']: e for e in ELENCO}
t = (R / 'video/youtube/palavra/DESCRICAO.md').read_text()
t = t.replace('@DUR@', f'{ini // 1800}:{ini // 30 % 60:02d}').replace('@CAP@', '\n'.join(cap)).replace('@MUS@', '\n'.join('- ' + m for m in usadas))
t = t.replace('@ELENCO@', '\n'.join(f"- {el[i]['nome']}: {MODELO.get(i) or el[i]['modelo']}" for i in ids))
pathlib.Path(sys.argv[1]).write_text(t); print(t[1000:2900])
