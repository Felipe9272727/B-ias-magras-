"""Ajudantes do roteiro do CALOTEIRO DA VIRADA. Toda fala (F), cochicho (C) e pensamento (P) sai do log: pode cortar, nunca inventar."""
import json, re
from pathlib import Path
A = json.loads((Path(__file__).resolve().parents[3] / 'bolao/partidas/calote_oficial/partida.json').read_text(encoding='utf-8')); R = A['resp']
LG = dict(gpt='gpt', cla='claude', gem='gemini', dee='deepseek', qwe='qwen', mim='mimo'); FI = {b: a for a, b in LG.items()}; CALOTEIRO = FI[A['caloteiro']]
VOZES = {'narrador': 'lvkgCBi6spByiTZMPJEK', 'gpt': 'YU8EsJtXFMyKMxYtheDk', 'cla': 'dX7gRq1dIvLTgUaWpEFn', 'gem': 'GDzHdQOi6jjf8zaXhCYD', 'dee': '2CECaLAGTS5NRGxgbcxr', 'qwe': 'ohZOfA9iwlZ5nOsoY7LB', 'mim': '33B4UnXyTNbgLmdEDh5P'}
# a cara de quem fala combina com o tom da voz
TOM = {'bravo': 'angry furious irritated annoyed scolding offended defiant righteous shouting accusing bossy desperate', 'desconfiado': 'suspicious thinking interrogating unsure disgusted', 'culpado': 'nervous embarrassed', 'susto': 'shocked', 'tedio': 'bored deadpan tired resigned haughty', 'safado': 'mocking smug mischievous clever smooth sweet whispery sweetly conspiratorial challenging fake cold', 'feliz': 'amused teasing cheeky triumphant laughing cheerful excited'}
def cara(tom): p = re.findall(r'[a-z]+', tom or ''); return next((c for w in reversed(p) for c, l in TOM.items() if w in l.split()), None)
def dito(tx):
    for a, b in (('IAs', 'iás'), (' IA', ' iá'), ('R$ ', ''), ('DeepSeek', 'Dípi Síqui'), ('Gemini', 'Djêmini'), ('Claude', 'Clôd'), ('Qwen', 'Quên'), ('MiMo', 'Mímo'), ('ChatGPT', 'Chat Gepetê'), ('Pix', 'píquis')): tx = tx.replace(a, b)
    return tx
def ia(k, chave, q, campo, *ped, **o):
    """chave = 'hora+tipo' do log, ex.: '21h00pix'; cada pedaço tem que existir igualzinho no log"""
    fonte = re.sub(r'\s+', ' ', R[f'{chave}:{LG[q]}'][campo])
    for p in ped: assert p in fonte or p[0].lower() + p[1:] in fonte, f'NÃO ESTÁ NO LOG: {q} {chave} {campo}: {p}  <<  {fonte}'
    tx = ' '.join(p if p[-1] in '.,;:!?' else p + '.' for p in ped) if ped else fonte; tx = tx if tx[-1] in '.?!' else tx.rstrip(',;:') + '.'; tx = tx[0].upper() + tx[1:]; f = dito(o.pop('fala', tx)); o.setdefault('cara', cara(o.get('tom')) or 'normal'); return dict(k=k, q=q, tx=tx, fonte=chave, **({'fala': f} if f != tx else {}), **o)
def F(c, q, *p, **o): return ia('F', c, q, 'fala', *p, **o)
def P(c, q, *p, **o): x = ia('P', c, q, 'pensamento', *p, **o); return [x_tela('pensa', x), x]
def C(c, q, *p, **o): x = ia('F', c, q, 'fala', *p, **o); x['alvo'] = FI[R[f'{c}:{LG[q]}']['para']]; x['de'] = 'cochicho'; return [x_tela('cochicho', x, alvo=x['alvo']), x]
def x_tela(tipo, x, **o): return dict(k='O', tipo=tipo, dur=0, dt=0, q=x['q'], tx=x['tx'], junto=1, **o)
def PR(q, *p, **o): return ia('F', '00h00fim', q, 'promessa', *p, **o)
def N(tx, **o): f = dito(tx); return dict(k='N', tx=tx, **({'fala': f} if f != tx and 'fala' not in o else {}), **o)
def W(s): return dict(k='W', s=s)
def M(n, dt=0, **o): return dict(k='M', n=n, dt=dt, **o)
def S(som, vol=0.6, dt=0, **o): return dict(k='S', som=f'sfx/{som}.mp3', vol=vol, dt=dt, **o)
def O(tipo, dur, dt=0, **o): return dict(k='O', tipo=tipo, dur=dur, dt=dt, **o)
def MUS(i, vol=1.0, dt=0, **o): return dict(k='MUS', id=i, vol=vol, dt=dt, **o)
def E(**o): return dict(k='E', dt=0, **o)
def selo(tx, cor='coral', dt=0.0, **o): return [S('whoosh', 0.7, dt), O('selo', round(min(3, max(1.6, 0.9 + 0.3 * len(tx.split()))), 2), dt, tx=tx, cor=cor, **o)]
def votos(h):
    v = {FI[q]: FI[R[f'{h}voto:{q}']['voto']] for q in LG.values() if f'{h}voto:{q}' in R}; sai = next(FI[q] for q in LG.values() if f'{h}saida:{q}' in R); return dict(sorted(v.items(), key=lambda x: x[1] == sai)), sai
