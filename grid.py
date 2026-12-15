from pathlib import Path
from course import wr,read,L,road
names='GPT Claude Gemini Qwen DeepSeek MiMo Kimi Llama Gemma Inkling'.split()
models=['gpt-6.2-sol','anthropic/claude-haiku-5.5','google/gemini-4-hydrogen','qwen/qwen4-35b-a3b','deepseek/deepseek-v4.1-flash','xiaomi/mimo-v2.6-flash','moonshotai/kimi-k3','meta-llama/llama-4-maverick','google/gemma-4-31b-it','thinkingmachines/inkling-2-small']
colors='14e3a3 ff8038 35c8ff be81ff 5270ff ffd526 ff74ba aff442 ff3c53 f5f0e9'.split()
stripes='fff1bd fef1dd 283ea2 471876 e9fffc 212249 9a135a 213847 fff8ee 251746'.split()
numbers=[7,42,10,35,88,13,3,44,31,2]
signs=['Coroa','Raposa','Cometa','Gato','Maré','Pintinho','Laço','Espiga','Cereja','Tinta']
seed=710031
codes='PEDAGIO ESTILINGUE NEVE PULA ECO FAIXA VOLANTE ROUBO PLUMA IMPOSTO MOLAS RETORNO'.split()
menu={
'PEDAGIO':('Pedágio','A cada 12s o líder recebe limite de 90 km/h por 3s.'),
'ESTILINGUE':('Estilingue','A cada 2s o último recebe 2s de turbo.'),
'NEVE':('Pista de sabão','Menos aderência em todas as curvas.'),
'PULA':('Pula-pula','Rampas extras na praia e na descida. Um salto limpo dá impulso.'),
'ECO':('Nitro em dobro','Dois usos de nitro por volta para cada um.'),
'FAIXA':('Faixa VIP','Faixa esquerda acelera 10% nas retas.'),
'VOLANTE':('Mão trocada','Volante invertido por 0,65 s na entrada de curvas fechadas.'),
'ROUBO':('Rouba-turbo','Bater atrás transfere velocidade de quem tá na frente pra quem encosta.'),
'PLUMA':('Gravidade lunar','Gravidade de salto cai para 40%. Pousou torto, roda.'),
'IMPOSTO':('Multa de pódio','A cada 20 s os três primeiros freiam por 1 s.'),
'MOLAS':('Para-choque de mola','Contato entre carros joga os dois pros lados com força.'),
'RETORNO':('Bate e volta','Uma vez por setor, bater no muro dá um turbo em vez de frear.')}
phases=(0,990,2010)
pace=['poupar','normal','ataque','ceder']
lanes=['livre','esquerda','centro','direita','feira']
moves=['vacuo','fechar','nitro','pular','escudo']
def timecode(t):return '%02d:%02d'%(t//60,t%60)
