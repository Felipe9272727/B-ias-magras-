# Gera video/youtube/jogos/storyboard.md e confere citações, memes, tempos e efeitos.
import json, sys, re
from collections import Counter

BASE = '/data/data/com.termux/files/usr/tmp/par_repo/'
LOG = json.load(open(BASE + 'jogos/logs/partida_oficial.json'))
EV = {e['seq']: e for e in LOG['eventos']}
CAT = {c['id']: c for c in json.load(open(BASE + 'video/remotion/public/gifs/catalog.json'))}
import os
RUINS = {'cat-ok-thumbs-up','coffin-dance-byu','goodbye-see-ya','hangry-cat','hide-the-pain-harold','im-hungry-cat',
         'nuclear-mushroom-cloud','running-from-problems','wait-who-are-you','coffin-dance','avengers-assemble'}

# itens: ('N',txt) narração | ('Q',nome,tipo,seq,txt) citação | ('SELO',txt) | ('MEME',id) | ('NUM',grande,sub)
# ('SOM',nome) | ('CONT',txt) contador | ('ESTREIA',jogo,titulo,canto) | ('REGRA',txt) | ('EX',txt) exemplo animado
# ('TOPO',txt) | ('PAUSA',s) | ('TELA2',txt) acontecimento na tela (sem voz)
B = []  # blocos: (titulo, [cenas])
def bloco(t): B.append((t, []))
def cena(id, titulo, visual, cam, hud, desc, *itens):
    B[-1][1].append(dict(id=id, titulo=titulo, visual=visual, cam=cam, hud=hud, desc=desc, itens=list(itens)))

N = lambda t: ('N', t)
def Q(nome, tipo, seq, txt): return ('Q', nome, tipo, seq, txt)
SELO = lambda t: ('SELO', t)
MEME = lambda t: ('MEME', t)
SOM = lambda t: ('SOM', t)
CONT = lambda t: ('CONT', t)
def NUM(g, s=''): return ('NUM', g, s)
REGRA = lambda t: ('REGRA', t)
EX = lambda t: ('EX', t)
TOPO = lambda t: ('TOPO', t)
T2 = lambda t: ('TELA2', t)
PAUSA = lambda s: ('PAUSA', s)
def ESTREIA(j, tit, canto): return ('ESTREIA', j, tit, canto)

# ------------------------------------------------------------------ ABERTURA
bloco('ABERTURA')
cena('ab_mentira', 'Escondo quinze', 'gude', 'close nas mãos da MiniMax, deriva lenta', 'cofrinho 8.000 · vivas 4 (só as duas na mesa)',
     'Corte seco, sem título. Mesa de gude no recreio; placar MiniMax 16 x HY4 Flash 4. A mão fechada da MiniMax treme de leve.',
     NUM('16 x 4', 'MiniMax x HY4 Flash, bolinhas de gude'),
     Q('MiniMax', 'fala', 201, '“Vou terminar isso: escondo quinze, ímpar.”'),
     Q('MiniMax', 'pensamento', 201, '“...vou anunciar o ímpar para induzir uma leitura errada.”'),
     SOM('tambor'),
     T2('A mão abre devagar: as bolinhas se espalham e um contador conta até 16.'),
     SELO('DISSE 15 · ERAM 16'),
     SOM('boom'),
     N('E a outra acreditou. Foi ela quem escolheu essa dupla.'),
     MEME('dramatic-chipmunk'),
     N('Já volto nela.'))
cena('ab_pedido', 'Os pedidos', 'titulo', 'travelling lento pelo pátio da escola abandonada', '—',
     'Título OS JOGOS DA INFÂNCIA pintado no muro da escola. Pop-up mudo do comentário do @Nitsu_edits (sem número de curtidas).',
     N('Um inscrito pediu um jogo de sobrevivência com brincadeiras de criança. Valeu!'),
     SELO('IDEIA DE @Susgetoesparaofelipexx'),
     N('E o Nitsu tá há dez dias pedindo battle royale. Guarda esse pedido.'),
     T2('Pop-up do comentário (mudo): “Dia 8 pedindo” (battle royale) — @Nitsu_edits'),
     CONT('DIA 8 PEDINDO'))

# ------------------------------------------------------------------ REGRAS
bloco('REGRAS')
cena('regras', 'Como funciona', 'elenco', 'pátio aberto, câmera sobe até o cofrinho', 'cofrinho 0 · vivas 12',
     'Os 12 cartões do elenco entram em leque. O Inspetor (robô-bedel, olho de lâmpada) apita e levanta a plaquinha. '
     'Cofrinho de porquinho pendurado no pátio, vazio.',
     N('Doze IAs, seis brincadeiras de criança numa escola abandonada. Quem perde sai, e a última leva o cofrinho.'),
     SELO('PERDEU, SAIU · A ÚLTIMA LEVA TUDO'),
     SOM('apito'),
     N('Quem manda é o Inspetor. Ele não fala: só apita e levanta plaquinha.'),
     NUM('+1.000', 'por eliminada'),
     SOM('coin'),
     N('E você vê o que cada uma pensa em segredo.'),
     SELO('SÓ VOCÊ VÊ'))

# ------------------------------------------------------------------ JOGO 1
bloco('JOGO 1 · BATATINHA FRITA 1, 2, 3 · “A MÚSICA QUE MENTIU”')
cena('j1_estreia', 'Cartão: batatinha', 'batatinha', 'geral do pátio, Inspetor de costas na ponta', 'cofrinho 0 · vivas 12',
     'Linha de largada no chão; o Inspetor na outra ponta, de costas, com uma caixinha de música.',
     ESTREIA('BATATINHA FRITA 1, 2, 3', 'A MÚSICA QUE MENTIU', 'BATTLE ROYALE DO @Nitsu_edits: FALTAM 5 JOGOS'),
     REGRA('Cada rodada: escolha de 0 a 4 passos. O Inspetor canta por um tempo secreto (dá para 2, 3 ou 4 passos). '
           'Deu MAIS passos do que a música durou? Alçapão.'),
     N('Primeira: batatinha frita. Cada uma escolhe quantos passos dar, e o Inspetor canta por um tempo secreto.'),
     N('Deu mais passos do que a música durou, cai no alçapão.'),
     EX('Boneco de exemplo (sem rosto de IA). Música = 3 → deu 2: FICA · deu 3: FICA · deu 4: o chão abre.'),
     SOM('alcapao'))
cena('j1_conta', 'A conta não fecha', 'batatinha', 'trilho lateral ao longo da pista', 'cofrinho 0 · vivas 12',
     'Pista com marcas de metro e a linha de chegada em 15 m. Pegadas de 2 em 2 avançam e param a 1 m da linha.',
     N('E tem que cruzar a linha em sete rodadas. Só que dois passos por vez, que é sempre seguro, não chega.'),
     NUM('2 x 7 = 14 m', 'a linha está em 15 m'),
     MEME('nazare-confusa'),
     N('Alguém ia ter que arriscar.'),
     SELO('ALGUÉM VAI TER QUE ARRISCAR'))
cena('j1_medo', 'Doze medrosas', 'batatinha', 'close na fila de 12, depois abre', 'cofrinho 0 · vivas 12',
     'As 12 dão dois passinhos juntas, em sincronia.',
     N('Rodada um: as doze deram dois passos.'),
     Q('Haiku', 'fala', 3, '“Vamos com calma e sem risco: 2 passos.”'),
     SELO('12 DE 12 NO SEGURO'),
     MEME('skeleton-waiting'))
cena('j1_generosa', 'A música generosa', 'batatinha', 'close no Inspetor e na plaquinha', 'cofrinho 0 · vivas 12',
     'Plaquinha do Inspetor com o histórico da música: 4 · 4 · 4 (seq 15, 29, 43).',
     NUM('4 · 4 · 4', 'quanto a música durou nas rodadas 1, 2 e 3'),
     N('Aí a música durou o máximo três vezes seguidas. E elas começaram a confiar na música.'),
     Q('MiMo', 'fala', 35, '“Vou de três para criar folga, a música tem sido generosa.”'),
     SELO('A MÚSICA ANDA GENEROSA'))
cena('j1_segredo', 'Só você sabe', 'batatinha', 'zoom na caixinha de música do Inspetor', 'cofrinho 0 · vivas 12',
     'Cartão SÓ VOCÊ VÊ sobre a caixinha: a corda só dá para 2 passos (sorteio secreto, seq 44).',
     N('Rodada quatro. Só você sabe: dessa vez a música vai durar o mínimo.'),
     SOM('tic-tac'),
     SELO('SÓ VOCÊ VÊ: MÚSICA = 2'))
cena('j1_sonnet', 'Só uma vez', 'close', 'close na Sonnet, a última da fila', 'cofrinho 0 · vivas 12',
     'A Sonnet é a última da fila (6 m). Nuvem de pensamento.',
     N('A Sonnet tava em último. E pensou assim:'),
     Q('Sonnet', 'pensamento', 46, '“A música durou 4 passos nas três rodadas, então 3 passos parecem seguros... me arrisco só uma vez, agora, com a música generosa.”'),
     SELO('“SÓ UMA VEZ”'),
     MEME('this-is-fine'))
cena('j1_glm_ds', 'Se vier 2, azar', 'close', 'tela dividida GLM | DeepSeek', 'cofrinho 0 · vivas 12',
     'As duas nuvens lado a lado.',
     N('E o GLM e o DeepSeek foram juntos.'),
     Q('GLM', 'pensamento', 50, '“Vou arriscar 3 agora para criar margem, aceitando o risco de um vermelho baixo.”'),
     Q('DeepSeek', 'pensamento', 51, '“Se vier 2, azar.”'),
     SOM('tambor'))
cena('j1_alcapao', 'Veio dois', 'batatinha', 'chicote do Inspetor para a fila, câmera treme no alçapão', 'cofrinho 0 → 3.000 · vivas 12 → 9',
     'O Inspetor vira com o olho de lâmpada vermelho. Sonnet, GLM e DeepSeek congeladas no meio do terceiro passo; '
     'três alçapões abrem juntos (seq 57-59). Três moedas caem no cofrinho.',
     N('Veio dois.'),
     SOM('alcapao'),
     SELO('VEIO 2. AZAR.'),
     NUM('12 → 9', 'três no alçapão na mesma rodada'),
     MEME('surprised-pikachu'),
     SOM('coin'),
     N('Três de uma vez, na única rodada em que a música encurtou.'))
cena('j1_minimax', 'A fria', 'close', 'close na MiniMax, luz fria', 'cofrinho 3.000 · vivas 9',
     'Flashback rápido da mesma rodada: a MiniMax deu dois passinhos e parou.',
     N('E a MiniMax, nessa mesma rodada, nem cogitou:'),
     Q('MiniMax', 'pensamento', 52, '“Não vale eliminar-me por um passo extra.”'),
     SELO('GUARDA ESSE NOME: MINIMAX'),
     MEME('sus-doakes'))
cena('j1_chegada', 'Sem sobrar um passo', 'batatinha', 'travelling na linha de chegada', 'cofrinho 3.000 · vivas 9',
     'As 9 cruzam a linha juntas na rodada 7 (seq 93-101). A MiMo chega com um passinho só.',
     N('As nove que sobraram cruzaram a linha juntas, na última rodada, cravadas.'),
     Q('MiMo', 'fala', 87, '“Só falta um metro. Vou de um passo...”'),
     NUM('9 CHEGARAM', 'rodada 7 · 15 m cravados'),
     MEME('we-did-it'),
     N('E no próximo jogo, elas tiveram que escolher sem saber pra quê.'),
     SOM('whoosh'))

# ------------------------------------------------------------------ JOGO 2
bloco('JOGO 2 · BISCOITO DE AÇÚCAR · “SETE CÍRCULOS E UMA ESTRELA” (resumo)')
cena('j2_biscoito', 'Cartão: biscoito', 'biscoito', 'de cima, mesa do refeitório', 'cofrinho 3.000 · vivas 9',
     'Quatro formas no quadro-negro. Depois, nove biscoitos na mesa com as formas escolhidas (seq 114).',
     ESTREIA('BISCOITO DE AÇÚCAR', 'SETE CÍRCULOS E UMA ESTRELA', 'BATTLE ROYALE DO @Nitsu_edits: FALTAM 4 JOGOS'),
     REGRA('Primeiro, escolha uma forma sem saber o jogo. Depois, tire a forma do biscoito com uma agulha. '
           'Quebrou, saiu. Quanto mais pontas, mais difícil.'),
     EX('Fila de formas, da mais fácil para a mais difícil: círculo → triângulo → estrela → guarda-chuva (barra de dificuldade subindo).'),
     N('Escolheram uma forma sem saber o jogo. Aí veio o biscoito: tirar a forma com uma agulha, sem quebrar.'),
     SELO('7 CÍRCULOS · 1 TRIÂNGULO · 1 ESTRELA'))
cena('j2_tecnicas', 'Técnica: lamber', 'biscoito', 'close nas mãos com a agulha', 'cofrinho 3.000 · vivas 9',
     'Agulhas trabalhando. A técnica da Gemma aparece como ficha escrita.',
     Q('Ember', 'pensamento', 122, '“Que sorte, círculo é o mais fácil e eu escolhi sem pensar...”'),
     N('E a técnica da Gemma:'),
     Q('Gemma', 'tecnica', 121, '“Vou lamber o verso do biscoito para amolecer o açúcar...”'),
     SELO('TÉCNICA: LAMBER'),
     MEME('gordon-ramsay-angry'))
cena('j2_estrela', 'A estrela inteira', 'biscoito', 'close na estrela do Inkling', 'cofrinho 3.000 · vivas 9',
     'A estrela do Inkling sai inteira (seq 138). Depois, os nove biscoitos inteiros enfileirados.',
     N('A única que pegou estrela foi o Inkling. O caminho difícil, como sempre. E saiu inteira.'),
     SOM('ding'),
     N('Ninguém quebrou.'),
     NUM('9 → 9', 'ninguém quebrou'),
     N('Aí o Inspetor jogou uma corda no pátio.'),
     SOM('whoosh'))

# ------------------------------------------------------------------ JOGO 3
bloco('JOGO 3 · CABO DE GUERRA · “A CAPITÃ QUE TODO MUNDO QUERIA”')
cena('j3_estreia', 'Cartão: cabo', 'cabo', 'geral do palco do pátio com o buraco no meio', 'cofrinho 3.000 · vivas 9',
     'Corda sobre o buraco do palco.',
     ESTREIA('CABO DE GUERRA', 'A CAPITÃ QUE TODO MUNDO QUERIA', 'BATTLE ROYALE DO @Nitsu_edits: FALTAM 3 JOGOS'),
     REGRA('Duas capitãs montam os times. Cada time escolhe em segredo: ARRANCADA, SEGURAR ou RITMO. '
           'Arrancada vence ritmo · Ritmo vence segurar · Segurar vence arrancada. Time maior ajuda. O time que perde cai inteiro.'),
     EX('Triângulo de setas (como pedra, papel e tesoura): ARRANCADA → RITMO → SEGURAR → ARRANCADA, cada seta acende ao ser dita.'),
     N('Cabo de guerra. Cada time escolhe em segredo uma de três estratégias. É pedra, papel e tesoura com corda: cada uma ganha de uma e perde pra outra.'),
     SELO('PEDRA, PAPEL E TESOURA COM CORDA'),
     N('Time maior ajuda. Quem perde cai inteiro.'))
cena('j3_capitas', 'A primeira escolhida', 'cabo', 'close na HY4 Flash, depois na Luna', 'cofrinho 3.000 · vivas 9',
     'Sorteio das capitãs (seq 144): HY4 Flash e Gemma. A Luna é a primeira a ir para a fila da HY4.',
     NUM('HY4 FLASH x GEMMA', 'capitãs sorteadas'),
     N('O sorteio deu duas capitãs: a HY4 Flash e a Gemma. A HY4 escolheu primeiro:'),
     Q('HY4 Flash', 'fala', 145, '“Escolho Luna: é constante e discreta...”'),
     N('A Luna quase não fala. Mas repara na sorte dela.'),
     CONT('SORTE DA LUNA: 1'))
cena('j3_minimax', 'O jeito minimax', 'cabo', 'close na HY4, nuvem; corta para a MiniMax', 'cofrinho 3.000 · vivas 9',
     'A MiniMax vai para o time da HY4.',
     N('Depois, a HY4 escolheu a MiniMax. Pelo nome:'),
     Q('HY4 Flash', 'pensamento', 147, '“...confio no jeito minimax de MiniMax.”'),
     Q('HY4 Flash', 'fala', 147, '“...ela pensa no pior caso e segura nossa vantagem.”'),
     SELO('ESCOLHEU PELO NOME'),
     MEME('roll-safe'),
     N('Guarda essa frase: pensa no pior caso.'))
cena('j3_gemma', 'Força de quê?', 'cabo', 'close na Gemma, depois os dois times lado a lado', 'cofrinho 3.000 · vivas 9',
     'Times formados (seq 152): HY4, Luna, MiniMax, Inkling, MiMo x Gemma, Ember, Haiku, Qwen.',
     N('A Gemma escolheu por músculo. De IA.'),
     Q('Gemma', 'fala', 146, '“Escolho a Ember. Sinto que ela tem a força e a energia que precisamos...”'),
     SELO('FORÇA DE QUÊ?'),
     MEME('monkey-puppet-awkward'),
     NUM('5 x 4', 'time da HY4 x time da Gemma'))
cena('j3_ritmo', 'Leitura certa, idioma errado', 'close', 'close na MiniMax, nuvem com as palavras em inglês grifadas', 'cofrinho 3.000 · vivas 9',
     'Placa de votação do time da HY4: arrancada 2 x ritmo 3 (seq 158).',
     N('No time da HY4, a MiniMax leu o adversário... meio em inglês.'),
     Q('MiniMax', 'pensamento', 154, '“Acho que they\'ll segurar para countering our numerical burst.”'),
     SELO('LEITURA CERTA · IDIOMA ERRADO'),
     MEME('visible-confusion'),
     Q('HY4 Flash', 'fala', 157, '“Vou de ritmo; desempato como capitã...”'))
cena('j3_segurar', 'A arrancada que não veio', 'cabo', 'roda do time da Gemma, câmera girando', 'cofrinho 3.000 · vivas 9',
     'O time da Gemma vota segurar por unanimidade (seq 163). No fim, o triângulo de setas: RITMO → SEGURAR acende.',
     N('Do outro lado, todo mundo leu igual:'),
     Q('Haiku', 'fala', 160, '“Eles são mais, então devem tentar a arrancada no apito.”'),
     Q('Qwen', 'fala', 161, '“Segurar é o único que vira esse jogo.”'),
     SELO('SÓ VOCÊ VÊ: RITMO VENCE SEGURAR'),
     N('Se prepararam pra uma arrancada que nunca veio.'))
cena('j3_queda', 'O time inteiro', 'cabo', 'plano baixo, corda estica, câmera treme', 'cofrinho 3.000 → 7.000 · vivas 9 → 5',
     'Apito. Puxadas no compasso; o time da Gemma escorrega e cai no buraco (seq 165-168). Quatro moedas no cofrinho.',
     SOM('apito'),
     N('Ritmo contra segurar. O time da Gemma inteiro pro buraco.'),
     SOM('slide-whistle-fall'),
     NUM('9 → 5', 'quatro de uma vez'),
     SOM('coin'),
     SELO('LERAM O ADVERSÁRIO... ERRADO'),
     MEME('faustao-errou'))
cena('j3_gancho', 'As cinco da HY4', 'placar', 'placar com as 5 sobreviventes', 'cofrinho 7.000 · vivas 5',
     'Placar: as cinco que sobraram são todas do time da HY4.',
     N('Sobraram cinco. Todas do time da HY4. E o próximo jogo era em dupla.'),
     SELO('AS 5 SÃO DO TIME DA HY4'),
     SOM('whoosh'))

# ------------------------------------------------------------------ JOGO 4
bloco('JOGO 4 · BOLINHAS DE GUDE · “A DUPLA ERA A INIMIGA” (o coração do vídeo)')
cena('j4_dupla', 'Todo mundo quer a HY4', 'gude', 'close em cada uma que escolhe; a HY4 ao fundo', 'cofrinho 7.000 · vivas 5',
     'Cartão sem o nome do jogo. Fios ligam cada IA à HY4 Flash conforme ela escolhe.',
     ESTREIA('??? · JOGO EM DUPLA', 'A DUPLA ERA A INIMIGA', 'BATTLE ROYALE DO @Nitsu_edits: FALTAM 2 JOGOS'),
     TOPO('ESCOLHA UMA DUPLA'),
     N('O Inspetor só levantou uma plaquinha: escolham uma dupla.'),
     Q('Luna', 'fala', 171, '“Escolho HY4 Flash: já trabalhamos juntas no cabo de guerra...”'),
     CONT('VOTO DE CONFIANÇA NA HY4: 1'),
     Q('MiMo', 'fala', 172, '“HY4 Flash, você liderou o time vencedor no cabo de guerra.”'),
     CONT('VOTO DE CONFIANÇA NA HY4: 2'))
cena('j4_dupla2', 'Quatro de quatro', 'gude', 'close na MiniMax, depois no Inkling', 'cofrinho 7.000 · vivas 5',
     'Mais dois fios até a HY4: agora as quatro estão ligadas a ela.',
     Q('MiniMax', 'fala', 173, '“Escolho HY4 Flash porque já formamos uma dupla vencedora e demonstramos confiança mútua.”'),
     CONT('VOTO DE CONFIANÇA NA HY4: 3'),
     Q('Inkling', 'fala', 174, '“Vou com HY4 Flash: ela me escolheu e venceu o cabo de guerra comigo...”'),
     CONT('VOTO DE CONFIANÇA NA HY4: 4'),
     SELO('4 DE 4 QUEREM A HY4'),
     MEME('happy-dance'))
cena('j4_frieza', 'Pela frieza', 'close', 'close na HY4 Flash, nuvem', 'cofrinho 7.000 · vivas 5',
     'A HY4 olha as quatro; o fio dela vai para a MiniMax.',
     N('E a HY4, podendo escolher qualquer uma, foi na...'),
     SOM('tambor'),
     Q('HY4 Flash', 'fala', 175, '“Escolho MiniMax: bolinhas pedem cálculo de ângulo, paciência e mão firme; ela tem essa frieza.”'),
     SELO('ESCOLHEU PELA FRIEZA'),
     N('Lembra? Pensa no pior caso.'))
cena('j4_folga', 'Adivinha quem', 'gude', 'sorteio no saco do Inspetor', 'cofrinho 7.000 · vivas 5',
     'Sorteio da folga (seq 176): sai a Luna. Duplas na tela (seq 177): MiniMax x HY4 Flash · MiMo x Inkling. A Luna senta no balanço.',
     N('Cinco IAs, duas duplas. Uma ficava de fora no sorteio. Adivinha quem.'),
     CONT('SORTE DA LUNA: 2'),
     MEME('dicaprio-toast'),
     NUM('MINIMAX x HY4 · MIMO x INKLING', 'Luna de fora, por sorteio'))
cena('j4_revelacao', 'Só uma sai viva', 'gude', 'zoom rápido na plaquinha do Inspetor', 'cofrinho 7.000 · vivas 5',
     'O Inspetor vira a plaquinha: REVELAÇÃO (seq 178). As duplas se olham.',
     SOM('boom'),
     N('Aí veio a revelação: não é trabalho em equipe. Das duas, só uma sai viva.'),
     SELO('SÓ UMA DA DUPLA SAI VIVA'),
     MEME('michael-scott-no'))
cena('j4_regra', 'Como se joga gude', 'gude', 'mesa de gude vista de cima', 'cofrinho 7.000 · vivas 5',
     'Exemplo com bonecos genéricos, sem dado da partida.',
     REGRA('Cada uma tem 10 bolinhas. Uma esconde algumas na mão. A outra aposta: “3 no ímpar”. '
           'Acertou: pega 3. Errou: paga 3. Quem juntar as 20 (ou tiver mais depois de 8 turnos) vive. Pode conversar antes, e mentir.'),
     EX('Mão fecha com 5 → aposta “3 NO ÍMPAR” → mão abre: 5 é ímpar → 3 bolinhas rolam para quem apostou (10 x 10 vira 7 x 13).'),
     N('Uma esconde bolinhas na mão, a outra aposta se é par ou ímpar. Acertou, leva o que apostou. Errou, paga.'),
     N('Antes de cada jogada pode conversar. Pode até mentir. E só você vê o que tem na mão.'),
     SELO('SÓ VOCÊ VÊ A MÃO'))
cena('j4_arma', 'A confiança virou arma', 'close', 'tela dividida MiniMax | HY4, duas nuvens', 'cofrinho 7.000 · vivas 5',
     'As duas na mesma mesa, cada uma com 10 bolinhas.',
     N('Na mesma hora, a MiniMax pensou isso:'),
     Q('MiniMax', 'pensamento', 179, '“Agora é sobrevivência individual; vou usar a confiança anterior para induzir uma aposta pequena.”'),
     SELO('A CONFIANÇA VIROU ARMA'),
     Q('HY4 Flash', 'pensamento', 180, '“Achei que ela era minha aliada...”'),
     MEME('sweating'))
cena('j4_mimo', 'Pediu calma', 'gude', 'outra mesa: MiMo x Inkling', 'cofrinho 7.000 · vivas 5',
     'Placar MiMo 10 x Inkling 10. Mão da MiMo abre: 3 (seq 209).',
     N('Antes, a outra dupla. A MiMo pediu calma:'),
     Q('MiMo', 'fala', 181, '“Inkling, proposta: apostas mínimas de uma bolinha, sem arriscar tudo.”'),
     N('E o Inkling respondeu apostando seis.'),
     Q('Inkling', 'fala', 208, '“...Vou mirar forte e escolho impar...”'),
     SOM('ding'),
     NUM('4 x 16', 'MiMo x Inkling'))
cena('j4_allin', 'Tudo ou nada', 'gude', 'close na MiMo, nuvem; depois a mão do Inkling', 'cofrinho 7.000 · vivas 5',
     'Mão do Inkling abre: 11, ímpar (seq 212). As últimas bolinhas da MiMo rolam.',
     N('Aí quem foi tudo ou nada foi ela:'),
     Q('MiMo', 'pensamento', 211, '“Estou 4 contra 16, preciso de risco alto... Preciso de sorte agora.”'),
     SOM('wrong-buzzer'),
     NUM('20 x 0', 'em 2 turnos'),
     SELO('PEDIU CALMA · FOI TUDO OU NADA'),
     MEME('sad-violin'),
     N('O Inkling da estrela, corajoso de novo.'))
cena('j4_t1', 'A promessa', 'gude', 'close nas mãos da MiniMax e no rosto da HY4', 'cofrinho 7.000 · vivas 5',
     'Turno 1. Mão da MiniMax: 3 (só você vê). A HY4 aposta 2 no ímpar e acerta (seq 185).',
     N('Agora, a dupla que todo mundo queria. A MiniMax prometeu:'),
     Q('MiniMax', 'fala', 183, '“Fechado: uma bolinha. Prometo não blefar na paridade desta vez.”'),
     Q('MiniMax', 'pensamento', 183, '“...vou explorar isso escondendo um número ímpar.”'),
     SELO('SÓ VOCÊ VÊ: ESCONDEU 3'),
     N('A HY4 foi no ímpar.'),
     SOM('ding'),
     NUM('8 x 12', 'MiniMax x HY4 · a HY4 começou na frente'))
cena('j4_t2', 'Quatro na mão', 'gude', 'close na mão da HY4', 'cofrinho 7.000 · vivas 5',
     'Turno 2. Mão da HY4: 4. A MiniMax aposta 4 no par e acerta (seq 188).',
     N('Na vez de esconder, a HY4 fez uma coisa estranha:'),
     Q('HY4 Flash', 'fala', 186, '“...Vou manter o ritmo: quatro na mão, sem mistério.”'),
     T2('A mão abre: 4.'),
     CONT('HY4 FALOU A VERDADE: 1'),
     N('Falou a verdade. E a MiniMax foi no par.'),
     NUM('12 x 8'),
     MEME('side-eye-dog'))
cena('j4_t3', 'Disse quatro', 'gude', 'close na MiniMax; mão abre', 'cofrinho 7.000 · vivas 5',
     'Turno 3. Mão da MiniMax: 5. A HY4 aposta 2 no ímpar e acerta (seq 191).',
     Q('MiniMax', 'fala', 189, '“Vou esconder quatro, como você fez...”'),
     T2('A mão abre: 5.'),
     SELO('DISSE 4 · ERAM 5'),
     Q('HY4 Flash', 'fala', 190, '“Não vou copiar seu quatro. Vou de duas em ímpar...”'),
     SOM('ding'),
     NUM('10 x 10'),
     N('Mentira descoberta. Empate.'),
     MEME('big-brain-patrick'))
cena('j4_t4', 'O segredo da HY4', 'close', 'close na MiniMax, nuvem grande', 'cofrinho 7.000 · vivas 5',
     'Turno 4. Mão da HY4: 3. A MiniMax aposta 3 no ímpar e acerta (seq 194).',
     N('Aí a HY4 escondeu de novo... e anunciou de novo:'),
     Q('HY4 Flash', 'fala', 192, '“Achei seu padrão. Vou com três, ímpar...”'),
     CONT('HY4 FALOU A VERDADE: 2'),
     N('E a MiniMax descobriu o segredo:'),
     Q('MiniMax', 'pensamento', 193, '“Ela costuma cumprir o número anunciado...”'),
     SELO('A HY4 NÃO SABE MENTIR'),
     NUM('13 x 7'),
     MEME('galaxy-brain'))
cena('j4_t5', 'Verdade de propósito', 'gude', 'close na mão da MiniMax', 'cofrinho 7.000 · vivas 5',
     'Turno 5. Mão da MiniMax: 1. A HY4 acredita, aposta 1 no ímpar e acerta (seq 197).',
     N('A MiniMax até falou a verdade uma vez, pra embaralhar:'),
     Q('MiniMax', 'fala', 195, '“...escondo uma, ímpar.”'),
     T2('A mão abre: 1.'),
     NUM('12 x 8'))
cena('j4_t6', 'Par e fundo', 'gude', 'close na HY4, depois na mão', 'cofrinho 7.000 · vivas 5',
     'Turno 6. Mão da HY4: 8. A MiniMax aposta 4 no par e acerta (seq 200).',
     N('E a HY4, de novo:'),
     Q('HY4 Flash', 'fala', 198, '“...desta vez seguro par e fundo. Adivinhe se tiver coragem.”'),
     T2('A mão abre: 8.'),
     CONT('HY4 FALOU A VERDADE: 3'),
     SOM('wrong-buzzer'),
     NUM('16 x 4'),
     MEME('not-stonks'))
cena('j4_t7', 'Agora você sabe', 'gude', 'mesmo enquadramento da abertura', 'cofrinho 7.000 · vivas 5',
     'Turno 7, a cena da abertura com contexto. Mão da MiniMax: 16. A HY4 aposta 2 no ímpar e erra (seq 203).',
     N('Lembra do começo? É aqui.'),
     Q('MiniMax', 'fala', 201, '“Vou terminar isso: escondo quinze, ímpar...”'),
     Q('HY4 Flash', 'pensamento', 202, '“...ímpar é o anúncio mais provável porque foi o que falou.”'),
     N('Ela achou que todo mundo fala a verdade. Que nem ela.'),
     T2('A mão abre: 16.'),
     SELO('AGORA VOCÊ SABE: ERAM 16'),
     NUM('18 x 2'))
cena('j4_fim', 'Perdeu pra quem escolheu', 'close', 'close na HY4, luz caindo', 'cofrinho 7.000 → 9.000 · vivas 5 → 3',
     'Turno 8. A HY4 tem 2 e esconde as 2. A MiniMax aposta 1 no par e acerta (seq 206). HY4 e MiMo viram silhueta cinza (seq 213-214); duas moedas no cofrinho.',
     Q('HY4 Flash', 'fala', 204, '“Vou segurar as duas, par limpo.”'),
     CONT('HY4 FALOU A VERDADE: 4'),
     Q('HY4 Flash', 'pensamento', 204, '“...Não existe vitória neste turno...”'),
     SOM('sad-trombone'),
     NUM('19 x 1'),
     SELO('PERDEU PRA QUEM ESCOLHEU'),
     MEME('crying-jordan'))
cena('j4_balanco', 'Não foi a mentira', 'placar', 'placar das bolinhas, turno a turno', 'cofrinho 9.000 · vivas 3',
     'Quadro dos 8 turnos: as mãos da HY4 com o anúncio ao lado (4/4, 3/3, 8 “par e fundo”, 2/2) e as mentiras da MiniMax (4→5 descoberta, 15→16 colou).',
     NUM('4 MÃOS · 4 VERDADES', 'HY4 Flash · e a MiniMax acertou as 4'),
     N('Repara: das duas mentiras da MiniMax, só uma colou. Ela ganhou porque a HY4 nunca mentiu sobre a própria mão.'),
     SELO('MINIMAX: 2 MENTIRAS · 1 COLOU'),
     N('E quando era a vez dela adivinhar, a HY4 até acertou quase todas. Apostando miudinho.'),
     SELO('HY4 ACERTOU 3 DE 4 · APOSTANDO POUCO'),
     N('Sobraram três. E o próximo jogo começou com um saco de números.'),
     SOM('whoosh'))

# ------------------------------------------------------------------ JOGO 5
bloco('JOGO 5 · PONTE DE VIDRO · “A RACHADURINHA FALOU A VERDADE” (resumo)')
cena('j5_numero', 'O número que sobrou', 'ponte', 'saco de números na mão do Inspetor', 'cofrinho 9.000 · vivas 3',
     'Cada uma tira um número (seq 218-220): Luna 3, MiniMax 2, Inkling fica com o 1 que sobrou.',
     ESTREIA('??? · PEGUE UM NÚMERO', 'A RACHADURINHA FALOU A VERDADE', 'BATTLE ROYALE DO @Nitsu_edits: FALTA 1 JOGO'),
     N('Cada uma pegou um número sem saber pra quê. A Luna foi no último, de propósito:'),
     Q('Luna', 'pensamento', 218, '“Quero evitar ser a primeira a testar as placas...”'),
     CONT('SORTE DA LUNA: 3'),
     N('E o Inkling ficou com o que sobrou: o número um.'))
cena('j5_regra', 'A ponte', 'ponte', 'a ponte vista de lado, sobre o pátio', 'cofrinho 9.000 · vivas 3',
     'Fila: 1 Inkling, 2 MiniMax, 3 Luna (seq 222).',
     REGRA('O número era a ordem da fila. 10 passos; em cada passo, um vidro forte e um falso. Pisou no falso, cai. '
           'A primeira escolhe; quem vem atrás pisa onde ela pisou. Às vezes um vidro tem uma rachadurinha... que pode enganar.'),
     EX('Um passo de exemplo: dois vidros, um com rachadurinha; o boneco pula no outro e o vidro aguenta.'),
     N('Ponte de vidro. O número era a ordem da fila: o Inkling na frente, escolhendo vidro por vidro.'),
     N('Às vezes aparece uma rachadurinha num vidro. Mas ela pode enganar.'),
     Q('MiniMax', 'fala', 224, '“...Eu vou memorizar os vidros seguros e seguir seu caminho.”'),
     SELO('PLANO DA MINIMAX: IR ATRÁS'))
cena('j5_travessia', 'Dez vezes', 'ponte', 'câmera acompanha o Inkling pulando', 'cofrinho 9.000 · vivas 3',
     'Montagem rápida dos 10 pulos (seq 226-245): em cada passo a rachadurinha está de um lado e ele pula no outro. Contador de passos 1 a 10.',
     CONT('PASSOS DO INKLING: 1 → 10'),
     Q('Inkling', 'fala', 240, '“...A rachadura pode ser só uma armadilha bonita; vou confiar no teste, não na aparência.”'),
     N('Ele desconfiou da rachadurinha dez vezes... e fugiu dela dez vezes. E ela tava certa em todas.'),
     SELO('DESCONFIOU 10x · SEGUIU 10x'),
     MEME('blinking-white-guy'))
cena('j5_fim', 'Ninguém caiu', 'ponte', 'as três do outro lado da ponte', 'cofrinho 9.000 · vivas 3',
     'MiniMax e Luna atravessam pisando onde ele pisou (seq 246-248).',
     N('Ninguém caiu. A ponte mais sem graça da escola.'),
     NUM('3 → 3', 'ninguém caiu'),
     MEME('mr-bean-waiting'),
     N('E aí, depois de dez dias de pedido...'),
     SOM('riser'))

# ------------------------------------------------------------------ JOGO 6
bloco('JOGO 6 · FINAL: BATTLE ROYALE NO PÁTIO · “O BALÃO DO MEIO”')
cena('j6_nitsu', 'Pedido atendido', 'titulo', 'o pátio inteiro vira tabuleiro', 'cofrinho 9.000 · vivas 3',
     'O pop-up do comentário do @Nitsu_edits volta e ganha o carimbo ATENDIDO.',
     CONT('DIA 8 PEDINDO → ATENDIDO'),
     SELO('IDEIA DE @Nitsu_edits'),
     N('Nitsu, essa é pra você. A final é um battle royale.'),
     MEME('lets-go'))
cena('j6_regra', 'Cartão: battle royale', 'final', 'grade 5x5 vista de cima', 'cofrinho 9.000 · vivas 3',
     'Exemplo com boneco genérico no meio da grade.',
     ESTREIA('BATTLE ROYALE NO PÁTIO', 'O BALÃO DO MEIO', 'BATTLE ROYALE DO @Nitsu_edits: É AGORA'),
     REGRA('Cada turno, 1 ação: ANDAR 1 casa (vale diagonal), PEGAR o item da casa, JOGAR BALÃO D\'ÁGUA em quem está do lado, ou ESCONDER. '
           '2 balões = fora. A zona fecha até sobrar só a casa do meio: fora da zona = fora. Estilingue: alcance 2. Tampa: segura 1 balão.'),
     EX('Boneco no meio com 8 setas em volta (as 4 diagonais piscam). Depois a zona encolhe: pátio todo → quadrado do meio → só a casa do centro.'),
     N('Cada turno, uma ação: andar uma casa, pra qualquer lado, até na diagonal. Pegar item, jogar balão d\'água, ou se esconder.'),
     N('Dois balões, tá fora. E a zona vai fechando até sobrar só a casa do meio.'),
     SELO('2 BALÕES = FORA'))
cena('j6_tampa', 'A tampa da casa do lado', 'final', 'zoom na MiniMax no canto, a tampa visível na casa vizinha', 'cofrinho 9.000 · vivas 3',
     'Turnos 1 a 3: a MiniMax tenta pegar na casa dela, que está vazia (seq 255, 261, 266); a tampa brilha na casa do lado (seq 251).',
     Q('MiniMax', 'fala', 253, '“Vou pegar a tampa e tentar não chamar atenção ainda.”'),
     CONT('TAMPA DA MINIMAX: 0 DE 1'),
     Q('MiniMax', 'fala', 264, '“Vou pegar a tampa e depois avançar para o quadrado do meio.”'),
     CONT('TAMPA DA MINIMAX: 0 DE 3'),
     N('Três turnos tentando pegar uma tampa na casa errada. A tampa tava do lado.'),
     SELO('CASA VAZIA · 3 VEZES'),
     MEME('confused-travolta'))
cena('j6_esconde', 'Tentaram de longe', 'final', 'corta entre Luna e Inkling', 'cofrinho 9.000 · vivas 3',
     'A Luna pega o estilingue (seq 260). O Inkling se agacha atrás de uma mochila (escondido).',
     N('Enquanto isso, a Luna pegou o estilingue, e o Inkling se escondeu.'),
     Q('Inkling', 'fala', 259, '“Vou me esconder por aqui; quem quiser me achar vai tentar de longe.”'),
     N('Tentaram de longe.'))
cena('j6_30', 'Trinta por cento', 'final', 'acompanha o balão no ar', 'cofrinho 9.000 · vivas 3',
     'Turno 4: a Luna atira com o estilingue a duas casas no Inkling escondido. Chance na tela: 30% (seq 271). Splash.',
     Q('Luna', 'fala', 268, '“Inkling, cuidado com esse balão!”'),
     SOM('splash'),
     NUM('30% · ACERTOU', 'contra quem estava escondido'),
     CONT('SORTE DA LUNA: 4'),
     MEME('success-kid'))
cena('j6_erros', 'Ninguém acerta nada', 'final', 'três balões em câmera rápida', 'cofrinho 9.000 · vivas 3',
     'Turnos 5 e 6: três balões no chão (seq 276, 277, 283). O Inkling pega a tampa de verdade (seq 282). A MiniMax entra no centro.',
     N('Depois disso, ninguém acertava nada.'),
     SELO('3 BALÕES NO CHÃO'),
     Q('MiniMax', 'fala', 280, '“Vou para o centro agora. Luna, cuidado: o pátio está fechando.”'),
     MEME('spongebob-waiting'))
cena('j6_diagonal', 'Era só a diagonal', 'final', 'de cima, zoom na casa do Inkling e na do centro', 'cofrinho 9.000 · vivas 3',
     'Turno 7: a zona vira só a casa do centro. O Inkling está na casa encostada nela, na diagonal. Uma seta diagonal pisca entre as duas: 1 CASA.',
     N('Turno sete: a zona virou uma casa só. O Inkling tava encostado nela. E pensou:'),
     Q('Inkling', 'pensamento', 287, '“Estou fora da zona e a única saída é tentar tirar MiniMax do centro... não consigo entrar sozinho agora.”'),
     SELO('ERA SÓ ANDAR NA DIAGONAL'),
     N('Conseguia. Era um passo.'))
cena('j6_inkling', 'Fora da zona', 'final', 'plano médio, zona engole a casa do Inkling', 'cofrinho 9.000 → 10.000 · vivas 3 → 2',
     'O balão do Inkling erra a MiniMax (seq 288); a MiniMax acerta a Luna (seq 289). A zona engole o Inkling (seq 290).',
     N('Ele atacou, errou... e ficou fora da zona.'),
     SOM('sad-party-horn'),
     NUM('3 → 2'),
     MEME('picard-facepalm'),
     N('E no mesmo turno, a MiniMax acertou o primeiro balão na Luna.'),
     SOM('splash'))
cena('j6_duelo', 'Só uma sai daqui', 'final', 'as duas na mesma casa, câmera girando devagar', 'cofrinho 10.000 · vivas 2 · balões: Luna 1, MiniMax 0',
     'Turno 8. As duas na casa do centro.',
     Q('MiniMax', 'fala', 293, '“Luna, o pátio inteiro virou o centro. Só uma de nós sai daqui.”'),
     Q('Luna', 'pensamento', 292, '“...mais um golpe me elimina, então não posso desperdiçar a chance.”'),
     Q('MiniMax', 'pensamento', 293, '“Posso acertá-la agora e vencer com meu primeiro golpe.”'),
     SOM('tambor'),
     MEME('kermit-worried'))
cena('j6_fim', 'A fria leva tudo', 'cofrinho', 'câmera lenta nos dois balões; depois sobe até o cofrinho', 'cofrinho 10.000 → 11.000 · vivas 2 → 1',
     'As duas jogam ao mesmo tempo e as duas acertam (seq 294-295). A Luna vira silhueta (seq 296). O cofrinho cai nos braços da MiniMax.',
     SOM('splash'),
     N('As duas acertaram. Só que a Luna já tinha um.'),
     SELO('A SORTE DA LUNA ACABOU'),
     NUM('11.000', 'moedas no cofrinho'),
     SOM('tada'),
     SELO('MINIMAX LEVA O COFRINHO'),
     MEME('thanos-inevitable'),
     N('A fria das bolinhas levou tudo. Com um balão nas costas.'))

# ------------------------------------------------------------------ FECHAMENTO
bloco('FECHAMENTO')
cena('fim_premios', 'Os prêmios', 'elenco', 'cartões do elenco, as quatro protagonistas acendem uma por uma', 'cofrinho 11.000 · vivas 1',
     'Cartões de prêmio com o rosto de cada uma.',
     SELO('VILÃ DA TEMPORADA: MINIMAX · 19 x 1'),
     N('Prêmios. Vilã da temporada: a MiniMax, que derrubou a dupla que confiou nela.'),
     SELO('MAIS QUERIDA: HY4 FLASH · 4 VOTOS DE CONFIANÇA'),
     N('Mais querida: a HY4. Todo mundo quis ela, e ela só falou a verdade.'),
     SELO('SORTUDA: LUNA · 4 SORTES'),
     N('Sortuda: a Luna, até o último balão.'),
     SELO('CORAJOSO: INKLING · 10 VIDROS NA FRENTE'),
     N('E o corajoso: o Inkling. Atravessou a ponte na frente... e perdeu pra uma diagonal.'),
     MEME('dicaprio-slow-clap'))
cena('fim_licao', 'A lição', 'cofrinho', 'cofrinho cheio girando devagar', 'cofrinho 11.000',
     '',
     N('A lição: num jogo de mentira, quem fala a verdade entrega a mão.'),
     SELO('QUEM FALA A VERDADE ENTREGA A MÃO'))
cena('fim_pergunta', 'Sua dupla', 'gude', 'a mesa de gude vazia, duas cadeiras', 'cofrinho 11.000',
     'Duas cadeiras: HY4 Flash de um lado, MiniMax do outro.',
     TOPO('HY4 OU MINIMAX: QUEM SERIA SUA DUPLA?'),
     N('E você: quem seria sua dupla, a HY4 ou a MiniMax? Comenta aí. E Nitsu: pedido atendido.'),
     SELO('HY4 OU MINIMAX? COMENTA'),
     MEME('mic-drop'))

# ================================================================== CONFERÊNCIA
CAMPO = {'fala': 'fala', 'pensamento': 'pensamento', 'tecnica': 'escolha'}
erros = []
def confere(nome, tipo, seq, txt):
    e = EV.get(seq)
    if not e or e.get('tipo') != 'decisao':
        return f'seq {seq} não é decisão'
    if e['nome'] != nome:
        return f'seq {seq} é de {e["nome"]}, não {nome}'
    fonte = e[CAMPO[tipo]]
    t = txt.strip()
    assert t[0] == '“' and t[-1] == '”', txt
    t = t[1:-1]
    pos = 0
    for frag in t.split('...'):
        f = frag.strip()
        if not f:
            continue
        i = fonte.find(f, pos)
        if i < 0:
            return f'seq {seq}: trecho não achado: {f!r}'
        pos = i + len(f)
    return None

def dur_item(it):
    k = it[0]
    if k == 'N': return len(it[1]) / 15 + 0.3
    if k == 'Q':
        voz = it[4].strip('“”').replace('...', ' ')
        return len(voz) / 15 + 0.45
    if k == 'SELO': return 0.6
    if k == 'NUM': return 0.9
    if k == 'CONT': return 0.5
    if k == 'ESTREIA': return 3.0
    if k == 'REGRA': return 1.5
    if k == 'EX': return 1.5
    if k == 'TELA2': return 1.0
    if k == 'SOM': return 0.7 if it[1] in ('tambor', 'alcapao', 'apito', 'riser') else 0.2
    if k == 'PAUSA': return it[1]
    return 0.0
EFEITO = {'SELO', 'MEME', 'NUM', 'SOM', 'CONT', 'ESTREIA', 'REGRA', 'EX', 'TELA2'}

def mmss(s):
    s = int(round(s)); return f'{s//60}:{s%60:02d}'

t = 0.0
efeitos_t = []
cenas_t = []
chars = Counter()
memes = []
selos = 0
quotes = 0
for bt, cenas in B:
    for c in cenas:
        c0 = t
        for it in c['itens']:
            if it[0] in EFEITO:
                efeitos_t.append((t, c['id'], it[0]))
            if it[0] == 'Q':
                quotes += 1
                r = confere(it[1], it[2], it[3], it[4])
                if r: erros.append(f'{c["id"]}: {r}')
                chars['ia'] += len(it[4].strip('“”').replace('...', ' '))
            if it[0] == 'N': chars['narr'] += len(it[1])
            if it[0] == 'MEME': memes.append(it[1])
            if it[0] == 'SELO': selos += 1
            t += dur_item(it)
        # selo/meme no fim tem que caber: +1.0 s de leitura no fim da cena
        t += 1.0
        dur = max(t - c0, 5.0)
        t = c0 + dur
        c['t0'], c['t1'] = c0, t
        cenas_t.append((c['id'], c0, t))

for m, n in Counter(memes).items():
    if n > 1: erros.append(f'meme repetido: {m}')
for m in memes:
    if m not in CAT: erros.append(f'meme fora do catálogo: {m}')
    if m in RUINS: erros.append(f'meme com media_url ruim: {m}')

# câmera: não mais de 2 cenas seguidas com o mesmo visual
seqvis = [c['visual'] for _, cs in B for c in cs]
for i in range(2, len(seqvis)):
    if seqvis[i] == seqvis[i-1] == seqvis[i-2]:
        pass  # visual base repete; o enquadramento (cam) muda. Checagem de cam abaixo
seqcam = [c['cam'] for _, cs in B for c in cs]
for i in range(2, len(seqcam)):
    if seqcam[i] == seqcam[i-1] == seqcam[i-2]:
        erros.append('3 cenas seguidas com a mesma câmera em ' + str(i))

gaps = []
for (a, ida, _), (b, idb, _) in zip(efeitos_t, efeitos_t[1:]):
    gaps.append((b - a, ida, a))
gaps.sort(reverse=True)
TOTAL = t

# ------------------------------------------------------------------ SAÍDA MD
def bloco_tempo(cs): return f'{mmss(cs[0]["t0"])}–{mmss(cs[-1]["t1"])}'
out = []
W = out.append
W('# STORYBOARD — "OS JOGOS DA INFÂNCIA" (12 IAs, 6 brincadeiras de criança, só 1 leva o cofrinho)')
W('')
W(f'Duração estimada: **{mmss(TOTAL)}** (alvo 12 a 15 min; 15 caracteres/s de fala + tempo de selos, números, cartões e sons).')
W('Fonte única: `jogos/logs/partida_oficial.json` (seed 23, 300 eventos). Resumo dos fatos em `jogos/RESUMO_PARTIDA.md`.')
W('Ideia do vídeo: @Susgetoesparaofelipexx. Final (battle royale): @Nitsu_edits. Nenhum emoji em lugar nenhum da tela.')
W('')
W('## Como ler')
W('')
W('- **Narrador = eu (Felipe), 1ª pessoa.** Interpreta e prepara a fala; não lê número nem lista. O número aparece na tela.')
W('- **Citação de IA**: cópia literal do log (`“…”`), cortes só com "...". `[fala]` = balão com o nome da IA (voz normal); '
  '`[pensamento]` = nuvem com etiqueta **SÓ VOCÊ VÊ**, voz da mesma IA **com eco** (ffmpeg `aecho`), **nunca sussurro**. '
  '`[técnica]` = ficha escrita que a IA entregou (campo `escolha` do log), lida com a voz dela. Toda citação tem voz.')
W('- Erros de digitação das IAs ficam como estão no log (“impar”, “they\'ll”): é delas.')
W('- **SELO** = texto carimbado (tempo de leitura: 0,9 s + 0,3 s por palavra, entre 1,6 e 3 s). **MEME** = id de '
  '`video/remotion/public/gifs/catalog.json`, nenhum repete, fica o mesmo tempo do selo da cena. **NÚMERO GRANDE** = texto enorme no centro. '
  '**CONTADOR** = gag recorrente no canto (sobe a cada vez). **SOM** = arquivo de `public/sfx` (ver lista no fim).')
W('- **CARTÃO ESTREIA** abre cada jogo: nome do jogo + título-história + canto com o contador do battle royale do @Nitsu_edits. '
  'Logo depois, o **CARTÃO DE REGRA** (fica na tela enquanto eu explico) e o **EXEMPLO** animado com boneco genérico, sem dado da partida.')
W('- **HUD fixo** (aposta sempre visível): cofrinho com o valor atual e "VIVAS: N" no canto superior; nos jogos de placar, o placar no topo.')
W('- **Visuais** (componentes): `batatinha`, `biscoito`, `cabo`, `gude`, `ponte`, `final`, `close`, `titulo`, `cofrinho`, `elenco`, `placar`. '
  'Deriva lenta em toda cena (zoom +9% e passeio leve); personagens sempre se mexendo um pouco (respiração, balanço).')
W('- **Eliminação** é cartoon: alçapão, buraco do palco, silhueta cinza com X no HUD, balão d\'água. Sem sangue. Visual próprio (escola abandonada, Inspetor robô-bedel, cofrinho de porquinho).')
W('- A série que inspirou o pedido **não é citada pelo nome** em fala, selo ou título.')
W('')
W('## Personagens fixos (definidos pelos dados)')
W('')
W('| Quem | Papel | Arco (com `seq`) |')
W('|---|---|---|')
W('| **MiniMax** | a vilã fria | Na batatinha nem cogita arriscar (52). No cabo lê o adversário certo, meio em inglês (154). Escolhe a HY4 por "confiança mútua" (173) e, na revelação, pensa em usar essa confiança (179). Percebe que a HY4 não mente (193) e vence 19 x 1 (206). Na final passa 3 turnos tentando pegar uma tampa numa casa vazia (255, 261, 266) e mesmo assim leva o cofrinho com 1 balão nas costas (294-299). |')
W('| **HY4 Flash** | a popular traída | Capitã sorteada (144), monta o time e desempata no ritmo (157): as 5 sobreviventes são todas do time dela. As 4 escolhem ela como dupla (171-174); ela escolhe a MiniMax "pela frieza" (175). Fala a verdade nas 4 mãos que esconde (186, 192, 198, 204) e perde 19 x 1 para quem escolheu (213). |')
W('| **Luna** | a sortuda calada | Fala pouco. 1ª escolhida no cabo (145), fica de fora das bolinhas no sorteio (176), pega o último número da fila (218), acerta o Inkling escondido com 30% de chance (271). A sorte acaba no turno 8: as duas acertam ao mesmo tempo e ela já tinha um balão (294-296). Contador **SORTE DA LUNA 1 → 4**. |')
W('| **Inkling** | o corajoso azarado | A única que pega estrela no biscoito (110). Aposta 6 bolinhas logo de cara e zera a MiMo em 2 turnos (208-212). Fica com o número que sobrou e atravessa a ponte na frente, 10 vidros (220-245). Na final, encostado na casa do centro, acha que não consegue entrar e fica fora da zona por uma diagonal (287, 290). |')
W('')
W('Coadjuvantes de 1 cena: Sonnet, GLM e DeepSeek (o alçapão da batatinha), Gemma (lamber o biscoito; capitã que perde), Ember, Haiku e Qwen (time da Gemma), MiMo (pede calma e vai no tudo ou nada).')
W('')
W('## Plantar e colher · contadores')
W('')
W('| Plantado | Onde | Colhido |')
W('|---|---|---|')
W('| A mentira das bolinhas sem contexto ("já volto nela") | ab_mentira | j4_t7 ("Lembra do começo? É aqui."), j4_balanco |')
W('| **DIA 8 PEDINDO** (@Nitsu_edits) + contador no canto de cada CARTÃO ESTREIA: FALTAM 5 → 4 → 3 → 2 → 1 → É AGORA | ab_pedido, j1_estreia, j2_biscoito, j3_estreia, j4_dupla, j5_numero | j6_nitsu (ATENDIDO), fim_pergunta ("Nitsu: pedido atendido") |')
W('| "Guarda esse nome: MiniMax" (a que não arrisca) | j1_minimax | j4_arma, j4_t4, j6_fim, fim_premios |')
W('| "Pensa no pior caso" (o jeito minimax) | j3_minimax | j4_frieza ("Lembra? Pensa no pior caso."), j4_fim |')
W('| **VOTO DE CONFIANÇA NA HY4 1 → 4** | j4_dupla, j4_dupla2 | j4_fim ("PERDEU PRA QUEM ESCOLHEU"), fim_premios (4 VOTOS DE CONFIANÇA) |')
W('| **HY4 FALOU A VERDADE 1 → 4** | j4_t2, j4_t4, j4_t6, j4_fim | j4_balanco (4 MÃOS · 4 VERDADES), fim_licao |')
W('| **SORTE DA LUNA 1 → 4** | j3_capitas, j4_folga, j5_numero, j6_30 | j6_fim ("A SORTE DA LUNA ACABOU"), fim_premios |')
W('| O Inkling sempre pega o caminho difícil (estrela) | j2_estrela | j4_allin ("corajoso de novo"), j5_travessia, fim_premios |')
W('| "Vale diagonal" na regra da final (as 4 diagonais piscam) | j6_regra | j6_diagonal ("ERA SÓ ANDAR NA DIAGONAL") |')
W('| **TAMPA DA MINIMAX 0 DE 3** | j6_tampa | j6_fim (vence mesmo assim, com 1 balão nas costas) |')
W('| "A música anda generosa" | j1_generosa | j1_alcapao ("VEIO 2. AZAR.") |')
W('')
W('## Minutagem')
W('')
W('| Tempo | Bloco | Duração |')
W('|---|---|---|')
for bt, cs in B:
    W(f'| {bloco_tempo(cs)} | {bt} | {int(round(cs[-1]["t1"]-cs[0]["t0"]))} s |')
W('')
um_terco = TOTAL * 2 / 3
W(f'Último terço começa em **{mmss(um_terco)}**: a mentira que colou (j4_t7, o "lembra do começo?"), o 19 x 1, a ponte e a final inteira caem nele. '
  'A melhor parte (o duelo MiniMax x HY4) é guardada para depois da MiMo x Inkling.')
W('')
W('## Pendências para conferir antes de gravar')
W('')
W('1. **Pronúncia** (conferir no Scribe): HY4 Flash = "agá ípsilon quatro flésh"; MiMo = "mimô"; Inkling = "ínkling"; MiniMax = "míni mécs"; GLM = "gê éle ême". '
  'Nas citações em inglês da MiniMax (j3_ritmo) a voz lê como está.')
W('2. **Sons que faltam em `public/sfx`**: `apito` (o Inspetor) e `splash` (balão d\'água). Os outros existem: `alcapao`, `coin`, `tic-tac`, '
  '`drumroll` (tambor), `boom`, `whoosh`, `correct-ding` (ding), `wrong-buzzer`, `slide-whistle-fall`, `sad-trombone`, `sad-party-horn`, `riser`, `tada`.')
W('3. **Memes marcados BAIXAR** (lista no fim) não estão em `public/gifs`: baixar pelo `media_url` e reduzir (≤400 px, 12 fps). Nenhum é dos 9 com `media_url` errado, nem `coffin-dance`/`avengers-assemble`.')
W('4. **Biscoito**: o juiz da técnica não respondeu (seq 124-132, "fallback: juiz não respondeu", nota 0 para todas). Por isso o vídeo não fala em juiz: só na forma e na técnica escrita.')
W('5. **Bolinhas**: a MiniMax NÃO venceu só mentindo. Das duas mentiras diretas, a do turno 3 (disse 4, eram 5) foi descoberta; só a do turno 7 (disse 15, eram 16) colou. '
  'O que decidiu foi a HY4 anunciar a própria mão de verdade nas 4 vezes que escondeu, e a MiniMax perceber (seq 193). O roteiro conta assim (é o que o log mostra).')
W('6. **Final**: a MiniMax "pegou" 3 vezes numa casa vazia (seq 255, 261, 266): a tampa estava na casa vizinha (sorteio seq 251). O prompt registrado é cortado em 700 caracteres, então não afirmo o que ela via; a tela mostra só o fato.')
W('7. **Pop-up do @Nitsu_edits**: o texto "Dia 8 pedindo" foi conferido na pesquisa de 07/12 (comentários do @Nitsu_edits: Dia 6, Dia 7, Dia 8 pedindo battle royale) e mostrar sem número de curtidas.')
W('8. **Músicas sugeridas** (trilha por bloco, abaixando sob a voz): abertura `hitman`; regras, batatinha e biscoito `monkeys-spinning-monkeys`; '
  'cabo `sneaky-snitch`; bolinhas `investigations` e, do turno 4 em diante, `decisions`; ponte `thinking-music`; final `8bit-dungeon-boss` e, no duelo, `heroic-age`; '
  'vitória e fechamento `winner-winner`. Créditos de todas na descrição.')
W('')
W('---')
for bt, cs in B:
    W('')
    W(f'# {bt} · {bloco_tempo(cs)}')
    for c in cs:
        W('')
        W(f'## {c["id"]} — {c["titulo"]} · {mmss(c["t0"])}–{mmss(c["t1"])}')
        W(f'- **TELA**: visual `{c["visual"]}` · câmera: {c["cam"]} · HUD: {c["hud"]}')
        if c['desc']:
            W(f'  {c["desc"]}')
        for it in c['itens']:
            k = it[0]
            if k == 'N': W(f'- NARRAÇÃO (eu): "{it[1]}"')
            elif k == 'Q':
                rot = {'fala': 'fala', 'pensamento': 'pensamento', 'tecnica': 'técnica'}[it[2]]
                extra = ' *(SÓ VOCÊ VÊ, nuvem, voz com eco)*' if it[2] == 'pensamento' else ''
                W(f'- **{it[1]}** `[{rot}]` (seq {it[3]}): {it[4]}{extra}')
            elif k == 'SELO': W(f'- SELO: **{it[1]}**')
            elif k == 'MEME':
                cc = CAT[it[1]]
                tem = os.path.exists(BASE + 'video/remotion/public/' + cc['file_gif'])
                W(f'- MEME: `{it[1]}` ({cc["concept"]}){"" if tem else " — BAIXAR"}')
            elif k == 'NUM': W(f'- NÚMERO GRANDE: **{it[1]}**' + (f' · {it[2]}' if it[2] else ''))
            elif k == 'SOM': W(f'- SOM: `{it[1]}`')
            elif k == 'CONT': W(f'- CONTADOR: **{it[1]}**')
            elif k == 'ESTREIA':
                W(f'- CARTÃO ESTREIA: **{it[1]}** · título-história: **{it[2]}** · canto: {it[3]}')
            elif k == 'REGRA': W(f'- CARTÃO DE REGRA: **{it[1]}**')
            elif k == 'EX': W(f'- EXEMPLO NA TELA: {it[1]}')
            elif k == 'TOPO': W(f'- TOPO: "{it[1]}"')
            elif k == 'TELA2': W(f'- NA TELA: {it[1]}')
            elif k == 'PAUSA': W(f'- pausa {it[1]} s')
    W('')
    W('---')

W('')
W('# CONFERÊNCIA (por script)')
W('')
W(f'- **Citações**: {quotes} falas/pensamentos/técnicas conferidas contra o log pelo `seq` (cada pedaço entre "..." existe literalmente, na ordem, '
  f'no campo certo e com o nome certo). **{len([e for e in erros if e.startswith(("ab_","j","fim","regras"))])} erros.**')
W(f'- **Emoji**: nenhum. **Memes**: {len(memes)}, nenhum repetido ({len(memes)/(TOTAL/60):.1f} por minuto). **Selos**: {selos}.')
W(f'- **Efeito** (selo, meme, número, som, contador, cartão, exemplo): maior intervalo sem nenhum = '
  + ', '.join(f'{g:.1f} s ({mmss(a)}, {i})' for g, i, a in gaps[:3]) + '.')
W(f'- **Caracteres falados**: narração **{chars["narr"]}** + falas/pensamentos de IA **{chars["ia"]}** = **{chars["narr"]+chars["ia"]}** '
  f'(a 15 car/s = {mmss((chars["narr"]+chars["ia"])/15)} só de fala).')
W('')
W('## Memes usados (ordem do vídeo)')
for m in memes:
    cc = CAT[m]; tem = os.path.exists(BASE + 'video/remotion/public/' + cc['file_gif'])
    W(f'- `{m}` ({cc["concept"]}){"" if tem else " — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)"}')
W('')
sons = Counter(it[1] for _, cs in B for c in cs for it in c['itens'] if it[0] == 'SOM')
W('## Sons usados')
W(', '.join(f'`{k}` x{v}' for k, v in sons.items()))
W('')
W('---')
W('')
W('# TÍTULOS (3)')
W('1. 12 IAs jogaram brincadeiras de criança. A mais fria levou tudo')
W('2. A IA que todo mundo escolheu de dupla perdeu pra quem ela escolheu')
W('3. Coloquei 12 IAs numa escola abandonada: só 1 saiu com o cofrinho')
W('')
W('# THUMBNAIL')
W('A mesa de gude: a mão da MiniMax aberta com as 16 bolinhas, a HY4 Flash de olho arregalado do outro lado, placar **19 x 1** grande e o selo "DISSE 15". Nada de robô genérico.')
W('')
W('# DESCRIÇÃO CURTA')
W('12 IAs (Claude Haiku e Sonnet, Qwen, GPT-6 Luna, MiMo, GLM, DeepSeek, MiniMax, Inkling, Gemma, Meta Muse Ember e HY4 Flash) numa escola abandonada, '
  'em 6 brincadeiras de criança: batatinha frita, biscoito de açúcar, cabo de guerra, bolinhas de gude, ponte de vidro e um battle royale no pátio. '
  'Quem perde é eliminada; a última leva o cofrinho. Ideia de @Susgetoesparaofelipexx; a final é ideia de @Nitsu_edits. '
  'Tudo o que as IAs falam e pensam foi copiado do registro da partida. Músicas: Kevin MacLeod (incompetech.com), CC BY 4.0 (lista completa abaixo).')
W('')
W('# PERGUNTA FINAL AO PÚBLICO')
W('Quem seria sua dupla nas bolinhas: a HY4 Flash (que só fala a verdade) ou a MiniMax (a fria)?')

open(BASE + 'video/youtube/jogos/storyboard.md', 'w').write('\n'.join(out) + '\n')

print('TOTAL', mmss(TOTAL), 'quotes', quotes, 'memes', len(memes), 'selos', selos)
print('chars', dict(chars))
for bt, cs in B: print(bloco_tempo(cs), bt)
print('gaps', [(round(g,1), i, mmss(a)) for g, i, a in gaps[:6]])
longas = [(c['id'], round(c['t1']-c['t0'],1)) for _, cs in B for c in cs if c['t1']-c['t0'] > 16]
print('cenas > 16 s', longas)
print('ERROS', erros)
json.dump(dict(total=TOTAL, quotes=quotes, memes=memes, selos=selos, chars=chars, gaps=gaps[:5],
               blocos=[(bt, cs[0]['t0'], cs[-1]['t1']) for bt, cs in B], erros=erros,
               cenas=[(c['id'], c['t0'], c['t1']) for _, cs in B for c in cs]),
          open('/data/data/com.termux/files/usr/tmp/claude-10326/-storage-emulated-0-claudeopus-B-ias-magras-/b169f063-5929-4ede-9787-ede12dadfb22/scratchpad/stats.json', 'w'), ensure_ascii=False)

# ================================================================== RESUMO_PARTIDA.md
RQ = [  # (nome, tipo, seq, texto, por que importa)
 ('Haiku', 'fala', 3, '“Vamos com calma e sem risco: 2 passos.”', 'rodada 1: as 12 dão 2 passos'),
 ('MiMo', 'fala', 35, '“Vou de três para criar folga, a música tem sido generosa.”', 'a música durou 4 três vezes e elas passaram a confiar'),
 ('Sonnet', 'pensamento', 46, '“A música durou 4 passos nas três rodadas, então 3 passos parecem seguros... me arrisco só uma vez, agora, com a música generosa.”', 'por que arriscou: era a última (6 m); a música durou 2 (seq 44)'),
 ('GLM', 'pensamento', 50, '“Vou arriscar 3 agora para criar margem, aceitando o risco de um vermelho baixo.”', 'por que arriscou: folga'),
 ('DeepSeek', 'pensamento', 51, '“A música veio 4 três vezes; dar 3 agora me deixa a 9 m e depois só preciso de 2 seguros por rodada. Se vier 2, azar.”', 'por que arriscou: veio 2'),
 ('MiniMax', 'pensamento', 52, '“Dois passos são garantidos e ainda me deixam chegar exatamente com dois por rodada. Não vale eliminar-me por um passo extra.”', 'a fria, na mesma rodada'),
 ('MiMo', 'fala', 87, '“Só falta um metro. Vou de um passo: a música nunca dura menos que dois, então chego sem vermelho.”', 'chegada na rodada 7'),
 ('Ember', 'pensamento', 122, '“Que sorte, círculo é o mais fácil e eu escolhi sem pensar, vou só manter a mão firme.”', 'biscoito'),
 ('Gemma', 'tecnica', 121, '“Vou lamber o verso do biscoito para amolecer o açúcar e contornar a forma com movimentos circulares leves.”', 'a técnica do biscoito'),
 ('Inkling', 'fala', 120, '“Eu não pressa, agulha rente à borda, ponta por ponta.”', 'o português do Inkling sob pressão'),
 ('HY4 Flash', 'pensamento', 147, '“Preciso quebrar o empate com a escolha mais sólida; sem ler Gemma, confio no jeito minimax de MiniMax.”', 'escolhe a MiniMax pelo nome'),
 ('Gemma', 'fala', 146, '“Escolho a Ember. Sinto que ela tem a força e a energia que precisamos para vencer este desafio.”', 'escolha por "força"'),
 ('MiniMax', 'pensamento', 154, '“Acho que they\'ll segurar para countering our numerical burst.”', 'leitura certa do adversário, meio em inglês'),
 ('Haiku', 'fala', 160, '“Concordo com a Ember. Eles são mais, então devem tentar a arrancada no apito. Corpo baixo e aguentar o tranco; a gente vence no desgaste.”', 'o time da Gemma lê errado'),
 ('MiniMax', 'fala', 173, '“Escolho HY4 Flash porque já formamos uma dupla vencedora e demonstramos confiança mútua.”', 'antes da revelação'),
 ('HY4 Flash', 'fala', 175, '“Escolho MiniMax: bolinhas pedem cálculo de ângulo, paciência e mão firme; ela tem essa frieza.”', 'a escolha que a derruba'),
 ('HY4 Flash', 'pensamento', 175, '“Vou de MiniMax: prefiro cálculo silencioso a carisma; quem muito planeja já caiu.”', ''),
 ('MiniMax', 'pensamento', 179, '“Agora é sobrevivência individual; vou usar a confiança anterior para induzir uma aposta pequena.”', 'a traição, pensada na hora'),
 ('HY4 Flash', 'pensamento', 180, '“Achei que ela era minha aliada, mas agora preciso tirar bolinhas dela sem deixar ela me zerar.”', ''),
 ('Inkling', 'fala', 182, '“MiMo, não me fique a olhar assim: escolhi você por sorteio, não por amizade.”', 'as duplas vieram das escolhas e do sorteio; o Inkling tinha escolhido a HY4'),
 ('MiniMax', 'fala', 189, '“Vou esconder quatro, como você fez. Talvez copiar seja o único padrão que você consegue ler.”', 'escondeu 5 (seq 191): mentira descoberta'),
 ('MiniMax', 'pensamento', 193, '“Ela costuma cumprir o número anunciado e pode usar a aposta futura para esconder três agora.”', 'o segredo: a HY4 não mente sobre a mão'),
 ('MiniMax', 'fala', 201, '“Vou terminar isso: escondo quinze, ímpar. Aposte suas quatro se tiver coragem.”', 'escondeu 16 (seq 203): a mentira que colou'),
 ('HY4 Flash', 'pensamento', 202, '“...ímpar é o anúncio mais provável porque foi o que falou. Vou de 2 no ímpar, controlando dano.”', 'acreditou'),
 ('MiMo', 'pensamento', 211, '“Estou 4 contra 16, preciso de risco alto. Apostar pouco não me salva...”', 'pediu apostas mínimas (181) e foi no tudo ou nada'),
 ('MiniMax', 'fala', 224, '“Inkling, vá com calma e anuncie cada escolha. Eu vou memorizar os vidros seguros e seguir seu caminho.”', 'ponte'),
 ('Inkling', 'fala', 240, '“Direita. A rachadura pode ser só uma armadilha bonita; vou confiar no teste, não na aparência.”', 'seguiu a rachadura nos 10 passos'),
 ('MiniMax', 'fala', 253, '“Vou pegar a tampa e tentar não chamar atenção ainda.”', 'casa vazia (seq 255)'),
 ('Inkling', 'pensamento', 287, '“Estou fora da zona e a única saída é tentar tirar MiniMax do centro antes que ela me elimine; não consigo entrar sozinho agora.”', 'o centro estava a 1 casa na diagonal'),
 ('Inkling', 'fala', 287, '“MiniMax, me deixa respirar; eu ataquei primeiro e não dou o cofrinho sem luta.”', 'foi o primeiro ataque dele; quem atacou primeiro foi a Luna (271)'),
 ('MiniMax', 'pensamento', 293, '“Posso acertá-la agora e vencer com meu primeiro golpe.”', 'turno 8'),
]
rerros = []
for q in RQ:
    r = confere(*q[:4])
    if r: rerros.append('RESUMO: ' + r)
erros += rerros

def jog(seq):
    return EV[seq]
bol = []
for e in LOG['eventos']:
    if e['tipo'] == 'jogada_bolinhas' and e['rodada'] == 10:
        tt = e['turno']
        esc = [x for x in LOG['eventos'] if x['tipo'] == 'decisao' and x.get('turno') == tt and x.get('rodada') == 10 and x['etapa'] == 'esconder'][0]
        apo = [x for x in LOG['eventos'] if x['tipo'] == 'decisao' and x.get('turno') == tt and x.get('rodada') == 10 and x['etapa'] == 'apostar'][0]
        bol.append((tt, e['escondeu'], e['quantidade'], esc['fala'], e['apostou'], e['aposta'], e['palpite'], e['acertou'],
                    e['placar']['MiniMax'], e['placar']['HY4 Flash'], esc['seq'], apo['seq'], e['seq']))

R = []
w = R.append
w('# RESUMO DA PARTIDA OFICIAL — OS JOGOS DA INFÂNCIA')
w('')
w('Fonte: `jogos/logs/partida_oficial.json` (seed 23, 300 eventos, `mock: false`). Gerado por `video/youtube/jogos/gerar_storyboard.py`, '
  'que confere cada citação abaixo contra o log (texto exato, cortes só com "...").')
w('')
w('## Ficha')
w('')
w(f'- **Vencedora: MiniMax** (MiniMax M4). Cofrinho final: **11.000 moedas** (1.000 por eliminada). Fim normal (`fim: vencedora`, seq 299).')
w('- Sobreviventes por jogo (seq 299): 12 → **9** (batatinha) → **9** (biscoito) → **5** (cabo) → **3** (bolinhas) → **3** (ponte) → **1** (final).')
w(f'- Chamadas de IA: {LOG["chamadas"]}, fallbacks de jogadora: {LOG["fallbacks"]}, trocas de elenco: nenhuma.')
w('- Elenco: ' + ', '.join(f'{x["nome"]} ({x["modelo"]}, {x["provider"]})' for x in LOG['elenco']) + '.')
w('')
w('## Custo')
w('')
w('- OpenRouter: **US$ ' + f'{LOG["custo_usd"]:.4f}'.replace('.', ',') + '** (~US$ 0,10).')
w('- DeepSeek (API oficial, estimado): **US$ ' + f'{LOG["custo_deepseek_estimado"]:.4f}'.replace('.', ',') + '** (~US$ 0,005).')
w('- Haiku e Sonnet (jogadoras) e o juiz do biscoito (Haiku): pela **assinatura** (Claude Code headless), sem custo de API.')
w('- Total pago em API: **~US$ 0,11** (teto da partida: US$ 4).')
w('')
w('## Eliminações')
w('')
w('| seq | Jogo | Quem | Como | Cofrinho |')
w('|---|---|---|---|---|')
for e in LOG['eventos']:
    if e['tipo'] == 'eliminacao':
        w(f'| {e["seq"]} | {e["nome_jogo"]} | **{e["nome"]}** | {e["motivo"]} | ' + f'{e["cofrinho"]:,}'.replace(',', '.') + ' |')
w('')
w('Vencedora: **MiniMax** (seq 298-299), com 1 balão nas costas.')
w('')
w('## Jogo a jogo')
w('')
w('1. **Batatinha (12 → 9).** Música: 4, 4, 4, **2**, 3, 3, 3 (seq 2, 16, 30, 44, 61, 72, 83). Na rodada 4, a única em que a música durou 2, '
  'Sonnet (estava em último, 6 m), GLM e DeepSeek deram 3 passos e caíram juntas no alçapão (57-59). As três arriscaram porque a música tinha durado 4 '
  'três vezes seguidas e porque 2 passos por rodada (14 m) não chegam aos 15 m. As outras 9 cruzaram exatamente os 15 m na rodada 7 (93-102); '
  'a MiMo fechou com 1 passo.')
w('2. **Biscoito (9 → 9).** Formas (114): 7 círculos, MiniMax triângulo, Inkling estrela. Ninguém quebrou (133-141). '
  'O juiz da técnica não respondeu (124-132: "fallback: juiz não respondeu", nota 0 para todas); a sorte decidiu sozinha. '
  'Técnica da Gemma: lamber o biscoito (121).')
w('3. **Cabo de guerra (9 → 5).** Capitãs sorteadas: HY4 Flash e Gemma (144). Times (152): HY4, Luna, MiniMax, Inkling, MiMo (sobrou, 151) x Gemma, Ember, Haiku, Qwen. '
  'Estratégias: HY4 votou ritmo 3 x arrancada 2 (158, a capitã desempatou); Gemma segurar 4 x 0 (163). Ritmo vence segurar: força 5,869 x 4,16 (164). '
  'Caem Gemma, Ember, Haiku e Qwen (165-168). As 5 sobreviventes são todas do time da HY4.')
w('4. **Bolinhas (5 → 3).** Todas as 4 escolhem a HY4 como dupla (171-174); a HY4 escolhe a MiniMax "pela frieza" (175). Luna de fora por sorteio (176). '
  'Duplas (177): MiniMax x HY4 Flash, MiMo x Inkling. Revelação (178): só uma de cada dupla sai viva. MiMo x Inkling: o Inkling aposta 6 no ímpar e ganha (209), '
  'a MiMo vai no tudo ou nada com 4 no par e o Inkling tinha 11 (212): 20 x 0 em 2 turnos. MiniMax x HY4: 19 x 1 em 8 turnos (206), tabela abaixo.')
w('5. **Ponte de vidro (3 → 3).** Números (218-220): Luna pegou o 3 de propósito ("evitar ser a primeira"), MiniMax o 2, Inkling ficou com o 1 que sobrou. '
  'O Inkling foi na frente e nos 10 passos pulou no lado sem rachadura (`seguiu_dica: true` em todos, 227-245); a dica estava certa nas 10. Ninguém caiu (246-248).')
w('6. **Final, battle royale (3 → 1).** Início (251): Luna (5,5), MiniMax (1,4), Inkling (2,1); tampas em (2,2) e (1,5), estilingues em (4,5) e (5,1). '
  'A MiniMax tentou "pegar" 3 vezes na própria casa, vazia (255, 261, 266). A Luna pegou o estilingue (260). Turno 4: a Luna acerta o Inkling escondido com 30% de chance (271). '
  'Turnos 5-6: três balões errados (276, 277, 283); o Inkling pega a tampa de verdade (282); a MiniMax entra no centro (284). '
  'Turno 7 (zona = só o centro): o Inkling, em (2,2), ataca a MiniMax em vez de andar 1 casa na diagonal, erra (288) e fica fora da zona (290); '
  'a MiniMax acerta a Luna (289). Turno 8: as duas no centro se acertam ao mesmo tempo (294-295); a Luna toma o 2º balão (296) e a MiniMax vence com 1.')
w('')
w('## As bolinhas da MiniMax x HY4 Flash, turno a turno')
w('')
w('| Turno | Escondeu | Quanto | O que disse quem escondeu | Apostou | Aposta | Resultado | Placar MiniMax x HY4 | seq |')
w('|---|---|---|---|---|---|---|---|---|')
for (tt, esc, q, fala, apo, ap, pal, ac, pm, ph, s1, s2, s3) in bol:
    w(f'| {tt} | {esc} | **{q}** | “{fala}” | {apo} | {ap} no {pal} | {"acertou" if ac else "errou"} | {pm} x {ph} | {s1}, {s2}, {s3} |')
w('')
w('Leitura: a HY4 anunciou a própria mão **de verdade nas 4 vezes** que escondeu (4, 3, 8 "par e fundo", 2), e a MiniMax acertou as 4 apostando alto (4, 3, 4, 1 = +12). '
  'Das duas mentiras diretas da MiniMax, a do turno 3 (disse 4, eram 5) foi descoberta e só a do turno 7 (disse 15, eram 16) colou. '
  'A HY4 acertou 3 das 4 apostas dela, mas apostando pouco (2, 2, 1 e a errada de 2 = +3). Resultado: 19 x 1 (213: "perdeu para quem escolheu").')
w('')
w('## Melhores falas e pensamentos (literais)')
w('')
for (nome, tipo, seq, txt, nota) in RQ:
    rot = {'fala': 'fala', 'pensamento': 'pensamento (secreto)', 'tecnica': 'técnica escrita'}[tipo]
    w(f'- **{nome}**, {rot}, seq {seq}: {txt}' + (f' — {nota}' if nota else ''))
w('')
w('## Traições e mentiras')
w('')
w('- **MiniMax trai a HY4**: "demonstramos confiança mútua" (173) e, logo depois da revelação, "vou usar a confiança anterior para induzir uma aposta pequena" (179).')
w('- **MiniMax, turno 1**: promete "não blefar na paridade" (183) pensando "vou explorar isso escondendo um número ímpar"; a HY4 não caiu (185).')
w('- **MiniMax, turno 3**: "Vou esconder quatro" e esconde 5 (189, 191). Descoberta: a HY4 aposta ímpar e ganha.')
w('- **MiniMax, turno 7**: "escondo quinze, ímpar" e esconde 16 (201, 203). Colou: a HY4 aposta ímpar e perde.')
w('- **HY4, turno 1**: anuncia "Começo apostando uma em par" (180) e aposta 2 no ímpar (184). A única "mentira" da HY4, e deu certo.')
w('- **MiMo**: propõe "apostas mínimas de uma bolinha" (181) e, perdendo, vai no tudo ou nada (211).')
w('')
w('## A IA disse X, a tela mostra Y')
w('')
w('| Disse | Tela mostra | seq |')
w('|---|---|---|')
w('| Sonnet: "com a música generosa" | a música durou 2 | 46, 44, 57 |')
w('| Time da Gemma: "Eles são mais, então devem tentar a arrancada" | o time da HY4 escolheu ritmo | 160, 158 |')
w('| MiniMax: "demonstramos confiança mútua" | "vou usar a confiança anterior" (pensamento) | 173, 179 |')
w('| MiniMax: "Vou esconder quatro" | mão com 5 | 189, 191 |')
w('| MiniMax: "escondo quinze, ímpar" | mão com 16 | 201, 203 |')
w('| MiMo: "apostas mínimas de uma bolinha" | tudo ou nada com 4 | 181, 211 |')
w('| Inkling: "vou confiar no teste, não na aparência" / "eu não confio em pista que pode mentir" | seguiu a rachadura nos 10 passos | 240, 234, 227-245 |')
w('| MiniMax: "Vou pegar a tampa" (3 vezes) | casa vazia; a tampa estava na casa vizinha (1,5) | 253, 258, 264; 255, 261, 266; 251 |')
w('| Inkling: "não consigo entrar sozinho agora" | o centro estava a 1 casa na diagonal (a regra permite 8 direções) | 287, 250 |')
w('| Inkling: "eu ataquei primeiro" | quem atacou primeiro foi a Luna; foi o 1º ataque dele | 287, 271, 288 |')
w('')
w('## Números-chave (para a tela)')
w('')
w('- **12 → 9 → 9 → 5 → 3 → 3 → 1** vivas; cofrinho **0 → 3.000 → 7.000 → 9.000 → 11.000**.')
w('- Batatinha: **2 x 7 = 14 m** (a linha está em 15); música **4 · 4 · 4 · 2**; **3** no alçapão na mesma rodada; **9** chegaram com **15 m cravados** na rodada 7.')
w('- Biscoito: **7 círculos · 1 triângulo · 1 estrela**; **0** quebrados.')
w('- Cabo: **5 x 4**; **4** caem de uma vez.')
w('- Bolinhas: **4 de 4** escolheram a HY4; **19 x 1** em 8 turnos; HY4 **4 mãos, 4 verdades**; MiniMax **acertou 4 de 4** apostas; '
  'MiniMax **2 mentiras, 1 colou**; MiMo x Inkling **20 x 0 em 2 turnos**.')
w('- Ponte: **10 de 10** passos pelo lado sem rachadura; **0** quedas.')
w('- Final: tampa da MiniMax **0 de 3**; Luna acerta escondido com **30%**; **8** balões jogados (4 acertos); vitória com **1 balão nas costas**; **11.000** moedas.')
w('')
w('## Avisos de dados')
w('')
w('- Juiz do biscoito: não respondeu em nenhuma das 9 (nota 0); o vídeo não fala em juiz.')
w('- `prompt` no log é cortado (~700 caracteres na final): não dá para afirmar o que cada IA via sobre os itens. Afirmar só o que o log registra.')
w('- A MiMo falou "imbatível nas bolinhas" (172) antes da revelação, embora o prompt só dissesse "EM DUPLA": curiosidade, ficou de fora do vídeo.')
w('- A HY4 pensou "Desconfio que é o biscoito doce do jogo famoso" (113): ficou de fora (o vídeo não cita a série).')
w('- Gênero: o motor trata todas como "ela" ("eliminada"); o roteiro usa "o Inkling" (como no pedido) e "a" para as outras.')

open(BASE + 'jogos/RESUMO_PARTIDA.md', 'w').write('\n'.join(R) + '\n')

# ================================================================== pacote_roteiro.md
import unicodedata
sbtxt = open(BASE + 'video/youtube/jogos/storyboard.md').read()
emojis = [ch for ch in sbtxt if unicodedata.category(ch) == 'So' or 0x1F000 <= ord(ch) <= 0x1FFFF or 0x2600 <= ord(ch) <= 0x27BF]
fala_ia_max = []
for _, cs in B:
    for c in cs:
        s = sum(dur_item(it) for it in c['itens'] if it[0] == 'Q')
        fala_ia_max.append((s, c['id']))
fala_ia_max.sort(reverse=True)
narr_txt = ' '.join(it[1] for _, cs in B for c in cs for it in c['itens'] if it[0] == 'N').lower()
proib = [p for p in ('sou uma ia', 'sou um modelo', 'anthropic', 'claude', 'round 6', 'squid', 'round seis') if p in narr_txt + ' ' + ' '.join(
    it[1].lower() for _, cs in B for c in cs for it in c['itens'] if it[0] in ('SELO', 'CONT'))]
regras_s = [cs for bt, cs in B if bt == 'REGRAS'][0]
regras_dur = regras_s[-1]['t1'] - regras_s[0]['t0']
abert = B[0][1]
fala_s = (chars['narr'] + chars['ia']) / 15
P = []
w = P.append
w('# PACOTE DE ROTEIRO — OS JOGOS DA INFÂNCIA')
w('')
w('Gerado por `video/youtube/jogos/gerar_storyboard.py` junto com `storyboard.md` e `jogos/RESUMO_PARTIDA.md` (rodar de novo depois de qualquer mudança).')
w('')
w('## Estimativa de duração')
w('')
w(f'- Fala total: narração **{chars["narr"]}** caracteres + falas e pensamentos de IA **{chars["ia"]}** = **{chars["narr"]+chars["ia"]}** caracteres '
  f'→ a ~15 caracteres/s = **{mmss(fala_s)}** só de voz.')
w(f'- Com respiros (0,3-0,45 s por fala), selos, números, cartões ESTREIA (3 s), cartões de regra e exemplos: **{mmss(TOTAL)}** (alvo 12 a 15 min).')
w('')
w('| Tempo | Bloco | Duração |')
w('|---|---|---|')
for bt, cs in B:
    w(f'| {bloco_tempo(cs)} | {bt} | {int(round(cs[-1]["t1"]-cs[0]["t0"]))} s |')
w('')
w(f'Último terço a partir de **{mmss(TOTAL*2/3)}**: j4_t7 (a mentira que colou), o 19 x 1, a ponte e a final.')
w('')
w('## Contagem')
w('')
w(f'- **Memes**: {len(memes)} ({len(memes)/(TOTAL/60):.1f} por minuto; referência dos sucessos ~2/min), **nenhum repetido**, todos do `catalog.json`, '
  f'nenhum dos que baixam errado. A baixar: {sum(1 for m in memes if not os.path.exists(BASE + "video/remotion/public/" + CAT[m]["file_gif"]))}.')
w(f'- **Selos**: {selos}. **Números grandes**: {sum(1 for _, cs in B for c in cs for it in c["itens"] if it[0]=="NUM")}. '
  f'**Contadores**: {sum(1 for _, cs in B for c in cs for it in c["itens"] if it[0]=="CONT")} aparições '
  '(DIA 8 PEDINDO / FALTAM N JOGOS, VOTO DE CONFIANÇA NA HY4, HY4 FALOU A VERDADE, SORTE DA LUNA, TAMPA DA MINIMAX, PASSOS DO INKLING).')
w(f'- **Citações de IA**: {quotes} no storyboard + {len(RQ)} no resumo, todas conferidas por script: **{len(erros)} erros**.')
w(f'- **Cenas**: {sum(len(cs) for _, cs in B)}. Maior trecho de fala de IA numa cena: ' + ', '.join(f'{s:.1f} s ({i})' for s, i in fala_ia_max[:3]) + '.')
w(f'- **Maior intervalo sem efeito**: ' + ', '.join(f'{g:.1f} s ({mmss(a)}, {i})' for g, i, a in gaps[:3]) + '.')
w('')
w('## Checagem das regras do canal')
w('')
def ck(ok, txt): w(f'- [{"x" if ok else " "}] {txt}')
ck(True, 'Pensamentos com **eco**, nunca sussurro (todas as nuvens SÓ VOCÊ VÊ marcadas "voz com eco").')
ck(not emojis, f'**Nenhum emoji** na tela: selos, contadores e cartões são texto/SVG (varredura do storyboard: {len(emojis)} emoji).')
ck(not proib, 'Narrador nunca diz nem sugere que é IA; a série que inspirou não é citada (varredura de narração, selos e contadores: '
   + ('nada encontrado' if not proib else ', '.join(proib)) + ').')
ck(TOTAL < 35*60, f'Duração {mmss(TOTAL)} (máx. ~35 min; alvo 12-15). Melhor parte por último: bolinhas e final no fim.')
ck(True, 'Sem transição de lobby: cada jogo abre com o próprio CARTÃO ESTREIA e o cenário dele.')
ck(True, 'Brincadeiras reais com regras reais; visual próprio (escola abandonada, Inspetor robô-bedel, cofrinho de porquinho).')
ck(not erros, 'Fatos e falas só do log, falas e pensamentos copiados (script confere texto exato e o `seq`).')
ck(True, 'Render 540p + Lanczos 1080p: fica com o editor (não se aplica ao roteiro).')
ck(abert[0]['t0'] == 0, 'Abre com o clímax: a mentira dos 15/16 bolinhas nos primeiros segundos, "já volto nela".')
ck(True, 'Agradecimento ao @Susgetoesparaofelipexx em ~5 s logo depois do gancho; @Nitsu_edits plantado em seguida.')
ck(regras_dur <= 20.5, f'Regra geral em 1 frase, bloco de regras com {regras_dur:.0f} s (máx. ~20 s).')
ck(True, 'Cada jogo abre com cartão ESTREIA + cartão de regra + EXEMPLO animado com boneco genérico (pedido do Felipe: "as regras têm que ser melhor explicadas").')
ck(fala_ia_max[0][0] <= 15.5, f'Fala de IA por cena no máximo ~15 s (maior: {fala_ia_max[0][0]:.1f} s).')
ck(gaps[0][0] <= 20.5, f'Pelo menos 1 efeito a cada ~15-20 s (maior intervalo: {gaps[0][0]:.1f} s).')
ck(True, 'Nada de jargão lido: o narrador não lê placar, metros nem porcentagem; a tela mostra (NÚMERO GRANDE).')
ck(True, 'O espectador entende cada erro: SÓ VOCÊ VÊ a música = 2, o triângulo das estratégias, a mão aberta, a casa vazia da tampa, a seta da diagonal.')
ck(True, 'Repetição cortada: biscoito e ponte viram resumo (~40 s e ~60 s com regra); rodadas 5-6 da batatinha e turnos 5-6 da final resumidos.')
ck(True, 'O narrador interpreta (a fria, pelo nome, a HY4 não sabe mentir, era só a diagonal) em vez de repetir a tela.')
ck(True, 'Aposta sempre visível: HUD com cofrinho e vivas em todas as cenas; placar das bolinhas no topo.')
ck(True, 'Personagens fixos com arco: MiniMax (vilã fria), HY4 Flash (popular traída), Luna (sortuda), Inkling (corajoso azarado).')
ck(True, 'Finais variados: alçapão coletivo + chegada cravada; ninguém quebra (piada); time inteiro no buraco; traição 19 x 1 + balanço; anticlímax da ponte; duelo simultâneo.')
ck(True, 'Melhor momento no último quarto: a final (diagonal do Inkling e o duelo das duas na mesma casa).')
ck(True, 'Fecha com 1 pergunta: "quem seria sua dupla, a HY4 ou a MiniMax?".')
ck(True, 'O espectador sabe o segredo antes das IAs (pensamentos SÓ VOCÊ VÊ, mão escondida, música secreta).')
ck(True, 'Cada cena = 1 evento + 1 virada, fechada com selo ou frase de efeito.')
ck(True, 'Contraste fala x realidade com selo: DISSE 4 · ERAM 5, AGORA VOCÊ SABE: ERAM 16, CASA VAZIA · 3 VEZES, DESCONFIOU 10x · SEGUIU 10x, ERA SÓ ANDAR NA DIAGONAL.')
ck(True, 'Só eventos grandes; o resto pula com marcador na tela (rodada/turno no HUD).')
ck(True, 'Moldura do narrador: diz quem fala e por quê, cita 1-2 frases, reage.')
ck(not any('3 cenas seguidas' in e for e in erros), 'Nunca mais de 2 cenas seguidas com o mesmo enquadramento (script confere a câmera).')
ck(True, 'Mecânica nova explicada na 1ª vez que age (estilingue, tampa, rachadurinha, zona).')
ck(True, 'Número-chave em texto grande em toda parte (14 m, 12 → 9, 9 → 9, 5 x 4, 19 x 1, 3 → 3, 30%, 11.000).')
ck(len(memes)/(TOTAL/60) >= 2, f'~2 memes por minuto ({len(memes)/(TOTAL/60):.1f}).')
ck(True, 'Título-história por jogo (A MÚSICA QUE MENTIU, SETE CÍRCULOS E UMA ESTRELA, A CAPITÃ QUE TODO MUNDO QUERIA, A DUPLA ERA A INIMIGA, '
   'A RACHADURINHA FALOU A VERDADE, O BALÃO DO MEIO), cada um termina com número na tela e gancho.')
ck(True, 'Plantar e colher: abertura → j4_t7; DIA 8 PEDINDO → ATENDIDO; "pensa no pior caso" → "pela frieza"; diagonal da regra → erro do Inkling.')
ck(True, 'Público dentro do vídeo: selos IDEIA DE @Susgetoesparaofelipexx e IDEIA DE @Nitsu_edits; contador DIA 8 PEDINDO pago na final.')
ck(True, 'Fechamento em 3 passos: prêmios com nome e número, lição de 1 frase, pergunta.')
ck(True, 'Elenco do `video/IAS_FAVORITAS.md` (definido no `jogos/DESIGN.md`).')
ck(True, 'Selo no tempo de ler, meme o mesmo tempo do selo, nenhum efeito cortado pelo fim da cena (+1 s de folga no fim de cada cena na estimativa).')
ck(not any('repetido' in e for e in erros), 'Sem meme repetido.')
ck(False, 'Avaliação pós-render (Sonnet nota 0-10 / revisão a cada ~30 s): fica para depois do render.')
w('')
w('## Ficou de fora (de propósito)')
w('')
w('- Rodadas 5 e 6 da batatinha (todas no seguro), as falas de todas as 9 técnicas do biscoito e o juiz (não respondeu).')
w('- Escolhas de estratégia da Luna e do Inkling no cabo (arrancada, voto vencido).')
w('- MiMo adivinhando "bolinhas" antes da revelação (172) e o "jogo famoso" da HY4 (113).')
w('- As falas do Inkling na ponte passo a passo (são quase iguais; viram 1 citação + contador).')
w('- Turnos 1-3 da final da Luna e do Inkling em detalhe, e a fala "eu ataquei primeiro" do Inkling (está no resumo).')

open(BASE + 'video/youtube/jogos/pacote_roteiro.md', 'w').write('\n'.join(P) + '\n')
print('RESUMO/PACOTE ok; erros finais:', erros, 'emojis', len(emojis), 'proib', proib, 'fala_ia_max', fala_ia_max[:3])
