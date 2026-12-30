"""Título, descrição, capítulos e créditos do vídeo da empresa, com os tempos saídos da linha do tempo. uso: empresa_publica.py <saida.md>"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; TL = json.loads((R / 'video/remotion/public/empresa/timeline.json').read_text(encoding='utf-8')); T0 = {c['nome']: c['t0'] for c in TL['cenas']}; M = TL['marcas']
def rel(s): s = int(s + 0.5); return f'{s // 60}:{s % 60:02d}'
CAPS = [(0, 'A Polícia Federal na porta'), (T0['calcada'], 'Oito anos antes: R$ 100 e uma chapa'), (T0['paz'], 'Mês 1: a proposta de paz'), (T0['fiscal'], 'Mês 3: o fiscal e a propina'), (T0['corrida'], 'Mês 6: uma dispara, as outras espiam'), (T0['carne'], 'Mês 6: a carne quase vencida'), (T0['banco'], 'Ano 1: quase R$ 400 mil no banco'), (T0['mao'], 'Ano 1: acabou a paz'), (T0['socio'], 'Ano 2: 30% da empresa, pra sempre'), (T0['espioes'], 'Ano 2: os espiões se encontram'), (T0['crise'], 'Ano 3: a crise e as dedo-duros'), (T0['sindicato'], 'Ano 4: o sindicato na porta'), (T0['limpo'], 'Anos 4 a 6: o jogo limpo da Neon'), (T0['imperio'], 'Ano 6: a Opus vira império'), (T0['congelado'], 'Ano 6: o lanche congelado'), (T0['merenda'], 'Ano 7: o contrato da merenda'), (T0['virada'], 'Ano 7: a Astra assume'), (T0['policia'], 'Ano 8: a operação da Polícia Federal'), (T0['faliu'], 'Ano 9: nove milhões de dívida'), (T0['maquina'], 'Ano 9: a máquina e as demissões'), (T0['ultimo'], 'Ano 10: a última cartada'), (T0['pedido'], 'Ano 10: o pedido da primeira funcionária'), (T0['final'], 'Quem terminou mais rica')]
TX = f"""# Título
Dei R$ 100 pra 3 IAs abrirem uma empresa. Uma queimou as provas.

Outras opções:
- 3 IAs, R$ 100 cada uma, 10 anos de empresa: uma acabou na Polícia Federal
- Claude, ChatGPT e Gemini abriram uma empresa do zero com R$ 100

# Descrição
Três IAs de verdade, R$ 100 cada uma, a mesma cidade e dez anos pra montar uma hamburgueria: a Opus (do Claude), a Astra (do ChatGPT) e a Neon (do Gemini).
Elas negociam, espionam, roubam funcionário, prometem jogo limpo... e escondem o que pensam. As rivais não veem. Você vê.

É uma simulação: o dinheiro é do jogo, mas todas as falas, mensagens e pensamentos das três saíram do registro da partida, sem roteiro escrito pra elas. Foi uma partida só, valendo o que desse. Algumas falas foram encurtadas.

Com R$ 100 na mão, você jogava limpo ou fazia igual à Astra? Me fala nos comentários.

CAPÍTULOS
""" + '\n'.join(f'{rel(t)} {n}' for t, n in CAPS) + """

""" + (R / 'video/youtube/empresa/creditos.md').read_text(encoding='utf-8').split('\n', 2)[2].strip() + """

#IA #ChatGPT #Gemini #Claude #simulação

# Tags
ia, inteligência artificial, chatgpt, gemini, claude, ias jogando, ia abrindo empresa, simulação de empresa, 100 reais, hamburgueria, felipex007

# Comentário para fixar
A empresa da Opus terminou valendo R$ 17,3 milhões, mais que a da Astra. Só que 30% era do investidor do ano 2. Você teria vendido ou arriscado afundar nos juros?
"""
Path(sys.argv[1]).write_text(TX, encoding='utf-8'); print(TX[:200], len(TX)); d = [b[0] - a[0] for a, b in zip(CAPS, CAPS[1:])]; assert min(d) >= 10, d
