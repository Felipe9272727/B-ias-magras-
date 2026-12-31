"""Título, descrição, capítulos e créditos de O Bolão da Virada, com os tempos saídos da linha do tempo. uso: bolao_publica.py <saida.md>"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; TL = json.loads((R / 'video/remotion/public/empresa/timeline.json').read_text(encoding='utf-8')); T0 = {}
for k, v in TL['marcas'].items(): T0.setdefault(k.split('.')[0], v)
def rel(s): s = int(s + 0.5); return f'{s // 60}:{s % 60:02d}'
CAPS = [(0, 'Um minuto pra meia-noite'), (T0['regra'], 'Três IAs ganham o bolão'), (T0['brinde'], '20h30: o brinde e o Pix atrasado'), (T0['extrato'], '21h: o extrato vaza e vira leilão'), (T0['nome'], '22h: o comprovante aparece'), (T0['assina'], '22h30: hora de assinar'), (T0['vaza'], '23h: todas as mensagens privadas no grupo'), (T0['troca'], '23h30: a última chance'), (T0['bilhete'], '23h50: só tem um nome no bilhete'), (T0['final'], '23h59: confiar ou bloquear'), (T0['virada'], 'Feliz ano novo'), (T0['fim'], 'As promessas de ano novo')]
TX = f"""# Título
3 IAs ganharam R$ 300 milhões no bolão. Uma esqueceu o Pix.

Outras opções:
- 3 IAs dividem R$ 300 milhões até meia-noite. Uma pagou atrasada.
- 3 IAs, R$ 300 milhões e um Pix atrasado: quem leva tudo?

# Descrição
Especial de ano novo. A Opus (do Claude), a Astra (do ChatGPT) e a Neon (do Gemini) fizeram um bolão e ganharam R$ 300 milhões. Elas têm até meia-noite pra decidir quem leva quanto.
Só que uma pagou depois do sorteio, outra pagou por ela sem saber de quem era a dívida, e a terceira registrou o bilhete só no nome dela.

É uma simulação: o prêmio e a situação fui eu que montei, mas todas as falas, mensagens, pensamentos e assinaturas das três saíram do registro da partida, sem roteiro escrito pra elas. Foi uma partida só, valendo o que desse. Algumas falas foram encurtadas.

No seu bolão, quem pagou depois do sorteio leva a parte dela? Me fala nos comentários.

Feliz ano novo!

CAPÍTULOS
""" + '\n'.join(f'{rel(t)} {n}' for t, n in CAPS) + """

MÚSICAS
Kevin MacLeod (incompetech.com), licença Creative Commons: By Attribution 4.0
http://creativecommons.org/licenses/by/4.0/
@@MUS@@

EFEITOS SONOROS
Gravações CC0 do freesound.org: @@FX@@.

IMAGEM
Personagens humanos: Microsoft Rocketbox Avatar Library (licença MIT)
Texturas: Poly Haven (CC0)

#IA #ChatGPT #Gemini #Claude #AnoNovo

# Tags
ia, inteligência artificial, chatgpt, gemini, claude, ano novo, especial de ano novo, bolão da virada, bolão, loteria, pix, ias jogando, felipex007

# Comentário para fixar
A Astra ia cumprir o acordo. Se a Opus confiasse, ninguém perdia nada: 180 pra Astra, 100 pra Neon, 20 pra Opus. Você teria confiado nela?
"""
A = (R / 'video/scripts/empresa_audio.py').read_text(encoding='utf-8'); MIX = json.loads((R.parent / 'empresa_voz/mixagem.json').read_text(encoding='utf-8')); import re
NOMES = dict(rua='"Crypto"', hard='"Hard Boiled"', disco='"Stringed Disco"', espia='"Spy Groove"', lobby='"Lobby Time"', doca='"Night on the Docks - Sax"', dames='"Dances and Dames"', misterio='"Half Mystery"', complexo='"The Complex"', fim='"Heartbreaking"', robo='"Controlled Chaos"', duelo='"Movement Proposition"', piano='"Despair and Triumph"', pedido='"Bittersweet"')
us = list(dict.fromkeys(x['id'] for x in MIX['musicas'])); mus = ', '.join(NOMES[u] for u in us if u in NOMES) + ('\n"Alley", Loyalty Freak Music (CC0)' if 'crime' in us else ''); falta = [u for u in us if u not in NOMES and u not in ('crime', 'silencio')]; assert not falta, falta
G = dict(re.findall(r"(\w+)=\('(\w+)'", A[A.index('GRAVADO'):])); fx = sorted({n for s in MIX['sons'] for n in re.findall(r'\d{5,}', G.get(Path(s['arq']).stem, ''))} | set(re.findall(r'\d{5,}', G['cidade'])))
TX = TX.replace('@@MUS@@', mus).replace('@@FX@@', ', '.join(fx)); Path(sys.argv[1]).write_text(TX, encoding='utf-8'); print(TX[-1500:], len(fx)); d = [b[0] - a[0] for a, b in zip(CAPS, CAPS[1:])]; assert min(d) >= 10, d
