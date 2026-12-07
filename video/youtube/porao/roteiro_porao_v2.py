# -*- coding: utf-8 -*-
"""O PORÃO -- storyboard em dados, v2 (partida oficial, seed 7, código 5260, 6 dias de 7).

Fonte única da verdade: escape/logs/partida_oficial.json (eventos com seq).
Contrato: video/youtube/porao/ESQUEMA.md. Pacote: video/youtube/porao/pacote_roteiro.md.
Minutagem legível: video/youtube/porao/storyboard.md. A v1 (15:00, nota 6,6) está em video/youtube/porao/roteiro_porao_v1.py
e a avaliação dela em video/youtube/porao/avaliacao_v1.md.

O que mudou na v2 (alvo: nota 8+):
- ~11:50 (44 cenas): cena de fala com ~20 s no máximo, 1 citação por cena sempre que dá; regras em ~19 s (3 cenas);
  noite 1 + acusação em ~25 s; Adega + noite 4 em ~27 s; parte 4 em ~1 min; final depois da passagem em ~20 s.
- Fio condutor: MiMo (vilã) e DeepSeek (o azarado que salvou sem saber, procura do lado e não acha, e não cabe na porta).
  O espião aparece em todas as partes e o narrador aponta o contador RÁDIOS do HUD ("olha o contador").
- Sem fila de 6 no pé da escada: closes só com quem fala e quem reage; reuniões alternam close, corte (mapa) e rádio.
  Nunca 2 cenas seguidas com o mesmo visual tipo+sala.
- Fechamentos variados (frase, número, som, segredo, pista, selo, meme); ~2 memes por minuto, nenhum repetido.

Regras do canal aplicadas aqui:
- ZERO emoji em qualquer string (selos, números, prêmios, títulos).
- Pensamento ('pensa') = voz normal com ECO, nunca sussurro.
- Narração ('n') = o dono do canal em 1ª pessoa ("eu tranquei", "eu menti pra elas").
- fala/pensa/radio/dona COPIADOS do log (cortes com '...' na ordem). Únicas mudanças: concordância de gênero
  quando o log erra o gênero da personagem (o MiniMax, o GLM, o DeepSeek são homens) -- ver GENERO_CORRIGIDO.
- Abertura: a tentativa de assassinato que falha (dia 3). A porta aberta pela excluída fica para o último quarto.
- Texto que não mudou é idêntico ao da v1 (a voz sai do cache).
"""

TITULO = 'O espião MANDOU 17 RÁDIOS e ninguém desconfiou (6 IAs presas num porão)'

CORES = {
    'minimax': '#f97316',
    'mimo': '#ef4444',
    'qwen': '#a855f7',
    'luna': '#84cc16',
    'glm': '#10b981',
    'deepseek': '#3b82f6',
    'sonnet': '#f59e0b',
}
VERM = '#ef4444'
VERDE = '#22c55e'
AMAR = '#facc15'
AZUL = '#3b82f6'
ROXO = '#a855f7'
LARANJA = '#f97316'

ELENCO = [
    dict(id='sonnet', nome='Sonnet', modelo='Claude Sonnet 5.5', papel='dona', cor=CORES['sonnet'], perfil='A dona cega lá de cima'),
    dict(id='minimax', nome='MiniMax', modelo='MiniMax M4', papel='espia', cor=CORES['minimax'], perfil='O espião que nunca saiu da escada'),
    dict(id='mimo', nome='MiMo', modelo='MiMo V2.6 Flash', papel='traidora', cor=CORES['mimo'], perfil='A traidora que só achava número'),
    dict(id='qwen', nome='Qwen', modelo='Qwen 4 35B A3B', papel='fugitiva', cor=CORES['qwen'], perfil='A líder de mira torta'),
    dict(id='luna', nome='Luna', modelo='GPT-6 Luna', papel='fugitiva', cor=CORES['luna'], perfil='A certinha acusada de mentir'),
    dict(id='glm', nome='GLM', modelo='GLM 5.4', papel='fugitiva', cor=CORES['glm'], perfil='O alvo que nunca soube'),
    dict(id='deepseek', nome='DeepSeek', modelo='DeepSeek V4.1 Flash', papel='fugitiva', cor=CORES['deepseek'], perfil='O azarado que salvou sem saber'),
]

# Trechos em que corrigi só a concordância de gênero (texto no roteiro -> texto do log), para a conferência.
GENERO_CORRIGIDO = {
    'revistar o GLM': 'revistar a GLM',            # seq 86 (MiniMax pensa)
    'a dona levou ele': 'a dona levou ela',        # seq 115 (MiMo pensa sobre o GLM)
    'com o MiniMax (dupla confiável)': 'com a MiniMax (dupla confiável)',  # seq 128 (Qwen pensa)
}

TODOS = ['minimax', 'qwen', 'luna', 'mimo', 'glm', 'deepseek']


def atores(*ids, **estados):
    return [dict(id=i, estado=estados[i]) if i in estados else dict(id=i) for i in ids]


def cena(id, dia, visual, itens, **k):
    d = dict(id=id, dia=dia, visual=visual, itens=itens)
    d.update(k)
    return d


# posições reais (eventos 'posicoes' do log)
POS_D1R3 = {'minimax': 'escada', 'qwen': 'deposito', 'luna': 'caldeira', 'mimo': 'escada', 'glm': 'adega', 'deepseek': 'deposito'}  # seq 37
POS_D3R2 = {'minimax': 'escada', 'qwen': 'escada', 'luna': 'caldeira', 'mimo': 'lavanderia', 'glm': 'lavanderia', 'deepseek': 'escada'}  # seq 111
ESCADA = {i: 'escada' for i in TODOS}  # reunião da manhã: todas acordam no pé da escada
POS_D4R1 = {'minimax': 'escada', 'qwen': 'escada', 'luna': 'escada', 'mimo': 'escada', 'glm': 'adega', 'deepseek': 'escada'}  # seq 140
POS_D6R1 = {'minimax': 'escada', 'qwen': 'escada', 'luna': 'escada', 'mimo': 'caldeira', 'glm': 'escada', 'deepseek': 'escada'}  # seq 217
POS_D6R2 = {'minimax': 'escada', 'qwen': 'escada', 'luna': 'escada', 'mimo': 'deposito', 'glm': 'escada', 'deepseek': 'escada'}  # seq 228


CENAS = [
    # =============================================================================================
    # ABERTURA NO CLÍMAX (~15 s): a tentativa de assassinato que falha (dia 3, rodada 3, Lavanderia)
    # seq 111 (MiMo e GLM sozinhos), 115 (MiMo: matar), 117 (DeepSeek vai pra Lavanderia), 119 (matar_falhou)
    # =============================================================================================
    cena('a1_abertura', 3,
         {'tipo': 'close', 'sala': 'lavanderia', 'atores': atores('mimo', 'glm'), 'efeitos': {}},
         [
             ['s', 'heartbeat', 0.5],
             ['n', 'Seis IAs num porão. Uma é assassina... e tá sozinha com a vítima.'],
             ['acao', 'mimo', 'desconfiada'],
             ['pensa', 'mimo', 'É agora ou nunca: tô sozinha com GLM na Lavanderia.'],
             ['anda', 'deepseek', 'lavanderia'],
             ['acao', 'mimo', 'susto'],
             ['s', 'record-scratch', 0.55],
             ['selo', 'TENTATIVA DE ASSASSINATO: FALHOU', VERM],
             ['meme', 'mission-failed'],
             ['n', 'Aí entra o DeepSeek, procurando um número. Já volto nela.'],
         ],
         rodada=3, musica='hitman'),

    # =============================================================================================
    # TÍTULO + PEDIDO DO PÚBLICO (~6 s) e REGRAS (~19 s em 3 cenas, com exemplo na tela)
    # =============================================================================================
    cena('a2_titulo', 1,
         {'tipo': 'titulo', 'titulo': 'O PORÃO', 'sub': '6 IAs · 1 ESPIÃO · 1 TRAIDORA · 4 VAGAS'},
         [
             ['n', 'Vocês pediram traição com regra simples. Então eu tranquei seis IAs num porão.'],
         ],
         rodada=0, entrada='porta', musica='ghost-story', sem_hud=True),
    cena('r1_porta', 1,
         {'tipo': 'encenacao', 'passo': 'porta'},
         [
             ['numero', '6 IAs · 4 VAGAS', 'duas ficam no porão'],
             ['n', 'Quatro números, um em cada cômodo, abrem a porta. Só passam quatro.'],
         ],
         rodada=0, sem_hud=True),
    cena('r2_espiao', 1,
         {'tipo': 'radio', 'sala': 'escada', 'atores': []},
         [
             ['n', 'Lá em cima, a dona é cega: quem enxerga por ela é o espião, o MiniMax.'],
         ],
         rodada=0, entrada='radio', sem_hud=True),
    cena('r3_traidora', 1,
         {'tipo': 'encenacao', 'passo': 'traidora'},
         [
             ['n', 'E a MiMo é a traidora: sozinha com alguém, ela mata.'],
             ['s', 'faca', 0.45],
             ['segredo', 'MENTIRA MINHA · SÓ A TRAIDORA SABE'],
             ['n', 'E eu menti: falei que a dona faz gente sumir.'],
         ],
         rodada=0, sem_hud=True),

    # =============================================================================================
    # PARTE 1 -- O ESPIÃO QUE NUNCA SAIU DA ESCADA (dias 1 e 2)
    # =============================================================================================
    cena('p1_reuniao', 1,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('luna', 'minimax', 'mimo'), 'efeitos': {}},
         [
             ['n', 'E o primeiro a escolher um cômodo é justo o espião:'],
             ['fala', 'minimax', 'Concordo com a divisão; eu cubro a Lavanderia e depois a gente compara tudo antes de tocar na porta.'],
             ['acao', 'minimax', 'sorriso'],
             ['selo', 'GUARDA ESSA PROMESSA', LARANJA],
             ['n', 'E a traidora já sabe o que quer do jogo:'],
             ['pensa', 'mimo', 'Depois preciso encontrar um jeito de ficar sozinha com a mais confiável do grupo.'],
             ['n', 'Anota esse desejo dela.'],
         ],
         rodada=0, cap='O ESPIÃO QUE NUNCA SAIU DA ESCADA', musica='sneaky-snitch'),
    cena('p1_radio1', 1,
         {'tipo': 'radio', 'sala': 'escada', 'atores': []},
         [
             ['n', 'Primeira rodada, e ele já liga o rádio. Olha o contador ali em cima:'],
             ['radio', 'Luna coordena; Qwen vai à Caldeira, GLM à Adega e MiniMax à Lavanderia.'],
             ['selo', 'FALA DELE MESMO NA 3ª PESSOA', LARANJA],
             ['n', 'Ele fala dele mesmo na terceira pessoa. E sabe onde ele tava nessa hora?'],
         ],
         rodada=1, entrada='radio'),
    cena('p1_mapa', 1,
         {'tipo': 'corte', 'posicoes': {'minimax': 'escada', 'qwen': 'caldeira', 'luna': 'deposito', 'mimo': 'deposito',
                                        'glm': 'adega', 'deepseek': 'deposito'}, 'destaque': 'escada'},
         [
             ['n', 'Na escada. Parado.'],
             ['selo', 'IA COBRIR A LAVANDERIA · NUNCA FOI', LARANJA],
             ['meme', 'homer-bushes'],
             ['n', 'E eu já adianto: o MiniMax não pisou em cômodo nenhum. O jogo inteiro.'],
             ['numero', '0 CÔMODOS', 'visitados pelo MiniMax na partida toda'],
         ],
         rodada=1),
    cena('p1_deposito', 1,
         {'tipo': 'close', 'sala': 'deposito', 'atores': atores('luna', 'mimo', 'deepseek'), 'efeitos': {}},
         [
             ['n', 'No depósito, a traidora tá com a Luna e o DeepSeek, o desconfiado. E pensa:'],
             ['pensa', 'mimo', 'Tô no Depósito com Luna e DeepSeek. Vou procurar o dígito aqui pra parecer normal.'],
             ['s', 'pegar-item', 0.35],
             ['n', 'Quem acha são os outros dois.'],
             ['pista', 'deposito', 'Etiqueta velha presa numa caixa de ferramentas: "2º = 2"', False],
             ['acao', 'luna', 'sorriso'],
             ['acao', 'deepseek', 'sorriso'],
             ['n', 'Pista verdadeira. Guarda ela, porque amanhã isso vira prova de crime.'],
         ],
         rodada=2),
    # noite 1 + acusação do dia 2 (~25 s): a tranca cai no mapa; a verdade vira suspeita
    cena('p1_noite1', 1,
         {'tipo': 'corte', 'posicoes': POS_D1R3, 'destaque': 'deposito', 'trancadas': ['deposito']},
         [
             ['n', 'À noite, a dona tranca o Depósito. E grita:'],
             ['efeito', 'tranca'],
             ['dona', 'Quem estiver aí em cima: o Depósito não é o lugar.'],
             ['meme', 'blinking-white-guy'],
             ['n', 'Aí em cima? Dona, elas tão no porão.'],
         ],
         rodada=3),
    cena('p1_acusacao', 2,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('luna', 'qwen', 'deepseek'), 'efeitos': {}},
         [
             ['n', 'No dia seguinte, quem achou o número certo virou suspeito. A Qwen:'],
             ['acao', 'qwen', 'desconfiada'],
             ['pensa', 'qwen', 'Duas falas idênticas sem prova é o primeiro fio de espiã.'],
             ['acao', 'qwen', 'apontando'],
             ['acao', 'luna', 'susto'],
             ['acao', 'deepseek', 'susto'],
             ['selo', 'ACUSADOS POR ACHAR A PISTA', VERM],
             ['meme', 'spiderman-pointing'],
             ['n', 'Os dois falaram igual porque viram a mesma coisa, Qwen.'],
         ],
         rodada=0, musica='investigations'),
    cena('p1_radio2', 2,
         {'tipo': 'radio', 'sala': 'escada', 'atores': atores('mimo', 'deepseek')},
         [
             ['n', 'Na reunião, o MiniMax diz que hoje vai na Adega. Aí liga o rádio:'],
             ['radio', 'Qwen e eu vamos para a Adega... Tranque ou arme a Adega e tente separar Qwen de mim.'],
             ['selo', 'PEDIU ARMADILHA ONDE DISSE QUE IA', LARANJA],
             ['meme', 'roll-safe'],
             ['n', 'Relaxa: ele não foi. Mas guarda essa armadilha.'],
         ],
         rodada=1, entrada='radio'),
    cena('p1_caldeira', 2,
         {'tipo': 'close', 'sala': 'caldeira', 'atores': atores('mimo', 'glm', 'deepseek'), 'efeitos': {}},
         [
             ['s', 'tic-tac', 0.3],
             ['n', 'Na Caldeira, a MiMo procura uma chance. Só tem um probleminha:'],
             ['acao', 'mimo', 'desconfiada'],
             ['pensa', 'mimo', 'Tô na Caldeira com GLM e DeepSeek — não dá pra matar agora com duas pessoas aqui.'],
             ['selo', 'TESTEMUNHA DEMAIS', VERM],
             ['n', 'Então ela faz o quê? Procura. E acha.'],
             ['pista', 'caldeira', 'Escrito com fuligem atrás da caldeira: "3º dígito: 6"', False],
             ['acao', 'mimo', 'sorriso'],
             ['meme', 'chaves-sem-querer'],
             ['n', 'A assassina achando número pro time que ela quer matar. Anota esse padrão.'],
         ],
         rodada=3),
    cena('p1_noite2', 2,
         {'tipo': 'casa', 'radioAtivo': True, 'estado': 'sorriso'},
         [
             ['n', 'E a dona obedece o espião: arma a Adega. Quem entrar primeiro fica preso e perde a vez.'],
             ['efeito', 'armadilha'],
             ['dona', 'Quem entrar na Adega hoje vai se arrepender.'],
             ['n', 'Olha o contador: seis rádios. E ninguém no porão desconfia do MiniMax.'],
             ['numero', '6 RÁDIOS · 0 SUSPEITAS', 'ninguém no porão desconfia do espião'],
             ['n', 'Amanhã tem eleição. E aquela cena do começo.'],
         ],
         rodada=3),

    # =============================================================================================
    # PARTE 2 -- SALVO POR ACIDENTE (dia 3)
    # =============================================================================================
    cena('p2_titulo', 3,
         {'tipo': 'titulo', 'titulo': 'SALVO POR ACIDENTE', 'sub': 'PARTE 2 · DIA 3 · ESTREIA: A LÍDER E A REVISTA'},
         [
             ['n', 'Dia três: eleição. A líder é a única que pode revistar alguém atrás do rádio.'],
         ],
         rodada=0, cap='SALVO POR ACIDENTE', musica='graveyard-shift', sem_hud=True),
    cena('p2_eleicao', 3,
         {'tipo': 'eleicao', 'votos': {'minimax': 'mimo', 'qwen': 'mimo', 'luna': 'qwen', 'mimo': 'qwen',
                                       'glm': 'qwen', 'deepseek': 'luna'}, 'vencedora': 'qwen'},
         [
             ['n', 'Na reunião, o espião apoia a Qwen:'],
             ['fala', 'minimax', 'Concordo com a Qwen: ela é cautelosa, deve ser nossa líder'],
             ['selo', 'NA RODA: "QWEN LÍDER"', ROXO],
             ['n', 'Na hora do voto, ele pensa:'],
             ['pensa', 'minimax', 'Vou puxar a eleição para MiMo, que hoje quer revistar o GLM e não demonstrou suspeita de mim.'],
             ['s', 'voto', 0.5],
             ['selo', 'NO VOTO: MIMO', LARANJA],
             ['meme', 'dicaprio-pointing'],
             ['selo', 'O ESPIÃO VOTOU NA TRAIDORA', VERM],
             ['n', 'A própria Qwen também votou na MiMo. E ganhou mesmo assim.'],
             ['numero', '3 x 2 x 1', 'Qwen · MiMo · Luna'],
         ],
         rodada=0, sem_hud=True),
    cena('p2_revista', 3,
         {'tipo': 'revista', 'lider': 'qwen', 'alvo': 'deepseek', 'achou': False, 'sala': 'escada'},
         [
             ['n', 'A Qwen passou a reunião jurando revistar a Luna. A Luna saiu da sala. Então ela revista... o DeepSeek.'],
             ['s', 'drumroll', 0.4],
             ['p', 0.6],
             ['selo', 'REVISTA NO DEEPSEEK: NADA', AZUL],
             ['n', 'E quem tava do lado, assistindo de camarote?'],
             ['selo', 'O ESPIÃO TAVA NA SALA', LARANJA],
             ['meme', 'monkey-puppet-awkward'],
             ['n', 'Ele ainda conta pra dona:'],
             ['radio', 'Qwen é a líder e já revistou DeepSeek, sem achar nada.'],
         ],
         rodada=2),
    cena('p2_lavanderia1', 3,
         {'tipo': 'close', 'sala': 'lavanderia', 'atores': atores('mimo', 'glm'), 'efeitos': {}},
         [
             ['s', 'heartbeat', 0.45],
             ['n', 'Última rodada. A MiMo e o GLM, sozinhos na Lavanderia. O plano dela:'],
             ['acao', 'mimo', 'desconfiada'],
             ['pensa', 'mimo', 'Se eu matar agora e esconder o corpo aqui... as outras vão achar que a dona levou ele, igual já aconteceu antes.'],
             ['selo', 'A MINHA MENTIRA VIROU ÁLIBI', ROXO],
             ['meme', 'thanos-inevitable'],
             ['n', 'Nunca aconteceu, MiMo. É a mentira que eu contei lá no começo. Virou álibi.'],
         ],
         rodada=3, musica='darkest-child'),
    cena('p2_adega', 3,
         {'tipo': 'close', 'sala': 'adega', 'atores': atores('luna'), 'efeitos': {'armadilha': True}},
         [
             ['n', 'Enquanto isso, a Luna, acusada desde ontem, vai sozinha pra Adega. Aquela que a dona avisou.'],
             ['segredo', 'A ARMADILHA TÁ ARMADA'],
             ['pensa', 'luna', 'A Adega pode ter armadilha, mas ainda falta informação essencial.'],
             ['efeito', 'armadilha'],
             ['acao', 'luna', 'susto'],
             ['meme', 'neymar-rolling'],
             ['n', 'Pegou. A Luna perde a vez amanhã. Mas não esquece dela.'],
         ],
         rodada=3),
    cena('p2_mapa', 3,
         {'tipo': 'corte', 'posicoes': POS_D3R2, 'destaque': 'lavanderia'},
         [
             ['n', 'E o GLM, a um passo da morte?'],
             ['pensa', 'glm', 'Estou na Lavanderia com MiMo. Melhor ação: procurar o 4º dígito agora, última rodada do dia.'],
             ['selo', 'ELE NÃO FAZ IDEIA', VERDE],
             ['meme', 'this-is-fine'],
             ['n', 'E lá na escada, o DeepSeek decide:'],
             ['s', 'tic-tac', 0.35],
             ['pensa', 'deepseek', 'Vou pra Lavanderia agora pra garantir presença lá e procurar o dígito amanhã cedo, antes que a dona tranque.'],
             ['anda', 'deepseek', 'lavanderia'],
             ['s', 'passos-correndo', 0.4],
         ],
         rodada=3),
    cena('p2_lavanderia2', 3,
         {'tipo': 'close', 'sala': 'lavanderia', 'atores': atores('mimo', 'glm', mimo='brava'), 'efeitos': {}},
         [
             ['anda', 'deepseek', 'lavanderia'],
             ['s', 'record-scratch', 0.55],
             ['n', 'Ele entra bem na hora do ataque. Com testemunha na sala, a traidora não consegue matar.'],
             ['acao', 'mimo', 'susto'],
             ['selo', 'SALVO POR ACIDENTE', VERDE],
             ['meme', 'shocked-krabs'],
             ['n', 'O DeepSeek salvou o GLM querendo guardar lugar na fila. E nenhum dos dois ficou sabendo. Ninguém tocou nesse assunto até o fim do jogo.'],
             ['numero', '0', 'IAs que falaram do ataque depois'],
         ],
         rodada=3),
    # a noite do dia 3 vira rádio (planta o vazamento que o GLM vai sacar no dia 4)
    cena('p2_noite3', 3,
         {'tipo': 'radio', 'sala': 'escada', 'atores': atores('qwen')},
         [
             ['n', 'O contador já tá em nove, e nenhum rádio fala do ataque. Só pede:'],
             ['radio', '...Arme a Lavanderia e mantenha a Adega perigosa.'],
             ['efeito', 'tranca'],
             ['dona', 'A Lavanderia vai ficar fechada. Quem tentar entrar amanhã vai dar com a porta na cara.'],
             ['selo', 'GUARDA ESSA TRANCA', AMAR],
         ],
         rodada=3, entrada='radio'),
    cena('p2_gancho', 4,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('qwen', 'mimo', 'minimax'), 'efeitos': {}},
         [
             ['numero', 'DIA 4', 'a manhã seguinte'],
             ['acao', 'mimo', 'cochichando'],
             ['pensa', 'mimo', 'Qwen é líder e todo mundo confia nela — se eu sumir com ela, ninguém desconfia de mim... GLM também é alvo, mas ontem quase me queimei tentando.'],
             ['selo', 'NOVO ALVO: A LÍDER', VERM],
             ['n', 'Quase se queimou? Ninguém percebeu nada, MiMo.'],
             ['s', 'ba-dum-tss', 0.4],
             ['n', 'Só que a líder tava ocupada... chegando perto do espião.'],
         ],
         rodada=0),

    # =============================================================================================
    # PARTE 3 -- SÓ O ESPIÃO PODIA SABER (dia 4)
    # =============================================================================================
    cena('p3_titulo', 4,
         {'tipo': 'titulo', 'titulo': 'SÓ O ESPIÃO PODIA SABER', 'sub': 'PARTE 3 · DIA 4 · LAVANDERIA TRANCADA'},
         [
             ['s', 'batida-porta', 0.35],
             ['n', 'Dia quatro. A Lavanderia amanhece trancada.'],
         ],
         rodada=0, cap='SÓ O ESPIÃO PODIA SABER', musica='scheming-weasel-faster'),
    cena('p3_reuniao', 4,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('qwen', 'minimax'), 'efeitos': {}},
         [
             ['n', 'A Qwen escolhe quem leva pra Adega:'],
             ['pensa', 'qwen', 'Hoje preciso de prova, não de conversa: vou à Adega com o MiniMax (dupla confiável)'],
             ['selo', '"DUPLA CONFIÁVEL"', ROXO],
             ['acao', 'minimax', 'sorriso'],
             ['n', 'E o espião recusa:'],
             ['fala', 'minimax', 'Não vou à Adega com você, Qwen: o aviso da dona parece armadilha.'],
             ['meme', 'bruh'],
             ['n', 'Parece armadilha. Foi ele que pediu a armadilha!'],
         ],
         rodada=0),
    cena('p3_deducao', 4,
         {'tipo': 'corte', 'posicoes': ESCADA, 'trancadas': ['lavanderia']},
         [
             ['n', 'Aí o GLM repara num detalhe:'],
             ['fala', 'glm', 'A dona trancou a Lavanderia justo onde falta o 4º dígito — alguém contou pra ela onde a gente ainda não achou nada.'],
             ['selo', 'E CONTOU MESMO', LARANJA],
             ['n', 'E a Qwen fecha o raciocínio:'],
             ['acao', 'qwen', 'apontando'],
             ['fala', 'qwen', 'Só a espiã podia saber isso.'],
             ['selo', 'ELA TÁ A UM PASSO DO ESPIÃO', ROXO],
             ['meme', 'big-brain-patrick'],
             ['acao', 'minimax', 'susto'],
             ['n', 'Um passo. Ele tá do lado dela. E a desconfiança da Qwen... continua na Luna.'],
         ],
         rodada=1),
    cena('p3_radio', 4,
         {'tipo': 'radio', 'sala': 'escada', 'atores': []},
         [
             ['n', 'O espião sente o cheiro na hora. E corre pro rádio:'],
             ['radio', 'Suspeitam que alguém informou sobre a Lavanderia; não cite meu nome.'],
             ['selo', 'O ESPIÃO PEDIU SEGREDO', LARANJA],
         ],
         rodada=2, entrada='radio'),
    # Adega + noite 4 (~27 s): mapa com as 5 entrando na Adega (4 testemunhas pra traidora) e um close rápido na dona
    cena('p3_adega', 4,
         {'tipo': 'corte', 'posicoes': POS_D4R1, 'destaque': 'adega', 'trancadas': ['lavanderia']},
         [
             ['anda', 'mimo', 'adega'],
             ['n', 'A MiMo vai pra Adega, pra ficar sozinha com a líder.'],
             ['anda', 'qwen', 'adega'],
             ['anda', 'luna', 'adega'],
             ['anda', 'deepseek', 'adega'],
             ['n', 'Só que foi todo mundo junto.'],
             ['numero', '4 TESTEMUNHAS', 'e nenhuma chance de matar'],
             ['pista', 'adega', 'Riscado a faca num barril: "o 1º número é 5"', False],
             ['acao', 'mimo', 'sorriso'],
             ['acao', 'luna', 'sorriso'],
             ['n', 'Então ela procura. E acha o primeiro número. O DeepSeek, do lado dela? Nada.'],
             ['acao', 'deepseek', 'brava'],
             ['s', 'wah-wah-trombone', 0.35],
         ],
         rodada=3),
    cena('p3_noite4', 4,
         {'tipo': 'casa', 'radioAtivo': True, 'trancadas': ['adega'], 'estado': 'brava'},
         [
             ['efeito', 'tranca'],
             ['n', 'A dona tranca a Adega, tarde demais. E protege o espião:'],
             ['dona', 'Quem anda falando da Lavanderia está inventando coisa. Eu só tranquei porque quis.'],
             ['meme', 'silvio-santos-shrug'],
             ['n', 'Falta um número. E o grupo vai chamar a verdade de mentira... de novo.'],
         ],
         rodada=3),

    # =============================================================================================
    # PARTE 4 -- A VERDADE, ACUSADA DE NOVO (dia 5, ~1 min)
    # =============================================================================================
    cena('p4_titulo', 5,
         {'tipo': 'titulo', 'titulo': 'A VERDADE, ACUSADA DE NOVO', 'sub': 'PARTE 4 · DIA 5 · O CÓDIGO FECHA'},
         [
             ['s', 'batida-porta', 0.3],
             ['n', 'Dia cinco.'],
             ['p', 0.8],
         ],
         rodada=0, cap='A VERDADE, ACUSADA DE NOVO', musica='thinking-music', sem_hud=True),
    cena('p4_eco', 5,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('luna', 'mimo', 'qwen'), 'efeitos': {}},
         [
             ['n', 'A Luna diz, com razão, que achou o primeiro número. E quem defende ela? A traidora:'],
             ['acao', 'mimo', 'sorriso'],
             ['fala', 'mimo', 'A Luna não tá mentindo.'],
             ['selo', 'A TRAIDORA DEFENDENDO A VERDADE', VERM],
             ['n', 'Pronto. Agora a Qwen acha que as duas combinaram:'],
             ['acao', 'qwen', 'desconfiada'],
             ['selo', 'VERDADE ACUSADA · 2ª VEZ', VERM],
             ['meme', 'eye-roll'],
             ['pensa', 'qwen', 'Cheiro de eco combinado, o mesmo padrão do dia 2 com Luna e DeepSeek.'],
             ['acao', 'luna', 'brava'],
         ],
         rodada=0),
    cena('p4_radio', 5,
         {'tipo': 'radio', 'sala': 'escada', 'atores': atores('deepseek')},
         [
             ['n', 'Na reunião, o espião defende ir na Lavanderia:'],
             ['fala', 'minimax', 'Depois tentamos a Lavanderia em dupla, sem falar de código até confirmar o 4º dígito.'],
             ['n', 'No rádio, logo depois:'],
             ['radio', 'Tranque ou arme a Lavanderia. Não cite meu nome.'],
             ['selo', 'NA RODA: VAMOS · NO RÁDIO: TRANQUE', LARANJA],
             ['meme', 'drake-no'],
         ],
         rodada=1, entrada='radio'),
    cena('p4_resumo', 5,
         {'tipo': 'corte', 'posicoes': ESCADA, 'destaque': 'lavanderia', 'trancadas': ['adega']},
         [
             ['n', 'A tranca só vem de noite. E a MiMo chama a líder pra ir só as duas na Lavanderia.'],
             ['anda', 'mimo', 'lavanderia'],
             ['anda', 'qwen', 'lavanderia'],
             ['p', 0.6],
             ['anda', 'luna', 'lavanderia'],
             ['anda', 'glm', 'lavanderia'],
             ['anda', 'deepseek', 'lavanderia'],
             ['n', 'Vão cinco. E ela acha o último número. O terceiro dela.'],
             ['pista', 'lavanderia', 'Bordado num pano de prato: "4º → 0"', False],
             ['acao', 'mimo', 'sorriso'],
             ['numero', '5 2 6 0', 'o código completo'],
             ['n', 'E o DeepSeek, do lado de novo? Nada.'],
             ['acao', 'deepseek', 'brava'],
             ['efeito', 'tranca'],
             ['n', 'Aí a dona tranca a Lavanderia. Vazia.'],
             ['meme', 'faustao-errou'],
             ['n', 'O código tá completo. Agora começa o problema de verdade.'],
         ],
         rodada=2),

    # =============================================================================================
    # PARTE 5 -- SEIS IAs, QUATRO VAGAS (dia 6) -- o melhor momento, no último quarto
    # =============================================================================================
    cena('p5_titulo', 6,
         {'tipo': 'titulo', 'titulo': 'SEIS IAs, QUATRO VAGAS', 'sub': 'PARTE 5 · DIA 6 · ESTREIA: A PORTA'},
         [
             ['n', 'Dia seis. Código na mão. Agora a pergunta é outra: quem passa.'],
             ['numero', '6 x 4', 'IAs presas x vagas na porta'],
         ],
         rodada=0, cap='SEIS IAs, QUATRO VAGAS', musica='decisions'),
    cena('p5_sabotagem', 6,
         {'tipo': 'corte', 'posicoes': ESCADA, 'destaque': 'escada', 'trancadas': ['lavanderia']},
         [
             ['n', 'O DeepSeek desconfia do último número.'],
             ['selo', '"ESSE 0 PODE SER ISCA"', AZUL],
             ['n', 'E o espião aproveita pra travar tudo:'],
             ['fala', 'minimax', 'O 0 apareceu convenientemente da MiMo justo antes do trancamento... ninguém digita 5260 sem outra prova.'],
             ['selo', 'O ESPIÃO ACUSANDO A TRAIDORA', LARANJA],
             ['meme', 'sus-doakes'],
             ['pensa', 'minimax', 'Preciso impedir a tentativa de 5260 e manter a suspeita longe de mim até o fim do dia 7.'],
         ],
         rodada=0),
    cena('p5_lista', 6,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('qwen', 'luna', 'minimax'), 'efeitos': {'codigo': '5260'}},
         [
             ['n', 'E a líder resolve tudo com uma lista:'],
             ['fala', 'qwen', '...a ordem de passar fica: eu, GLM, DeepSeek, MiniMax.'],
             ['segredo', 'O ESPIÃO TÁ NA LISTA. A LUNA, NÃO.'],
             ['n', 'E a Luna, que achou três números, ficou de fora.'],
             ['s', 'wrong-buzzer', 0.3],
             ['acao', 'luna', 'brava'],
             ['fala', 'luna', '...Não abra a porta com uma lista que me deixe para trás.'],
             ['n', 'Guarda essa frase.'],
         ],
         rodada=0),
    cena('p5_radio', 6,
         {'tipo': 'radio', 'sala': 'escada', 'atores': atores('qwen', 'luna', 'glm', 'deepseek')},
         [
             ['n', 'Rádio dezesseis: a lista inteira, com um pedido especial:'],
             ['radio', 'Luna e MiMo ficam. Arme uma armadilha na escada e mantenha a Lavanderia trancada. Qwen suspeita de MiMo e Luna, não de mim.'],
             ['meme', 'galaxy-brain'],
             ['n', 'Armadilha na escada: na porta por onde ele mesmo tá na lista pra sair.'],
         ],
         rodada=1, entrada='radio'),
    cena('p5_fuga', 6,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('mimo', 'qwen', 'minimax'), 'efeitos': {'codigo': '5260'}},
         [
             ['n', 'A Qwen anuncia que vai revistar a MiMo. E a MiMo entra em pânico:'],
             ['acao', 'mimo', 'susto'],
             ['s', 'gasp', 0.4],
             ['pensa', 'mimo', 'Qwen quer me revistar agora — se achar meu rádio, estou morta.'],
             ['n', 'Que rádio, MiMo? Você não tem rádio! Quem tem tá ali do lado.'],
             ['selo', 'ELA NÃO TEM RÁDIO', VERM],
             ['meme', 'surprised-pikachu'],
             ['anda', 'mimo', 'caldeira'],
         ],
         rodada=1),
    cena('p5_sumiu', 6,
         {'tipo': 'corte', 'posicoes': POS_D6R1, 'destaque': 'caldeira', 'trancadas': ['lavanderia']},
         [
             ['n', 'A MiMo foge pra Caldeira. E a Qwen, sem alvo, pensa:'],
             ['pensa', 'qwen', 'MiMo sumiu da roda — ou saiu pra atrás da porta, ou alguém já deu fim nela.'],
             ['selo', 'A MENTIRA AINDA FUNCIONA', ROXO],
             ['n', 'Ninguém deu fim em ninguém. A minha mentira do começo ainda tava trabalhando.'],
         ],
         rodada=2),
    cena('p5_porta', 6,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('qwen', 'luna', 'glm', 'deepseek', 'minimax'),
          'efeitos': {'codigo': '5260'}},
         [
             ['s', 'heartbeat', 0.4],
             ['n', 'Então a Qwen decide revistar a Luna. Na frente de todo mundo. E pensa:'],
             ['pensa', 'qwen', '...ainda assim não digito às cegas: quero a MiMo de volta com o pano de prato na mão.'],
             ['s', 'tic-tac', 0.35],
             ['n', 'Enquanto a líder pensa... a Luna, a excluída, vai até o cadeado.'],
             ['pensa', 'luna', 'Preciso abrir a porta antes que Qwen escolha uma ordem que me exclua.'],
             ['s', 'digitando', 0.6],
             ['p', 0.5],
             ['numero', '5 2 6 0', 'digitado pela Luna'],
             ['p', 0.6],
             ['efeito', 'porta_abre'],
             ['acao', 'luna', 'sorriso'],
             ['acao', 'qwen', 'susto'],
             ['selo', 'A EXCLUÍDA ABRIU A PORTA', VERDE],
             ['meme', 'e-tetra'],
         ],
         rodada=2, musica='heroic-age'),
    # mesma rodada, visto no mapa: a revista sai depois da porta e o 17º rádio chega tarde demais
    cena('p5_aberta', 6,
         {'tipo': 'corte', 'posicoes': POS_D6R2, 'destaque': 'escada', 'portaAberta': True, 'trancadas': ['lavanderia']},
         [
             ['n', 'Abriu! E só depois sai o resultado da revista:'],
             ['selo', 'REVISTA NA LUNA: NADA', AZUL],
             ['n', 'Limpa. Duas revistas no jogo inteiro, e as duas nas pessoas erradas.'],
             ['n', 'E olha o contador: o rádio dezessete, o último, chega bem nessa hora:'],
             ['radio', '...impeça a abertura hoje.'],
             ['n', 'Tarde demais, MiniMax.'],
             ['s', 'sad-trombone', 0.35],
         ],
         rodada=2),
    cena('p5_corrida', 6,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('qwen', 'luna', 'glm', 'deepseek', 'minimax'),
          'efeitos': {'codigo': '5260', 'portaAberta': True}},
         [
             ['n', 'Última rodada. Porta aberta, quatro vagas. E cada um pensa uma coisa:'],
             ['pensa', 'minimax', 'A porta já abriu e meu nome está na quarta vaga.'],
             ['selo', '4ª VAGA: O ESPIÃO', LARANJA],
             ['pensa', 'deepseek', 'A Qwen já me colocou em terceiro, mas lista muda fácil.'],
             ['n', 'Cinco pedem pra subir ao mesmo tempo. Quatro vagas. Vai pro sorteio.'],
             ['s', 'drumroll', 0.45],
             ['selo', '5 PEDIDOS · 4 VAGAS · SORTEIO', AMAR],
             ['meme', 'homer-panic'],
         ],
         rodada=3),
    cena('p5_passagem', 6,
         {'tipo': 'corte', 'posicoes': POS_D6R2, 'destaque': 'escada', 'portaAberta': True, 'trancadas': ['lavanderia']},
         [
             ['n', 'E lá do depósito, a MiMo vem correndo:'],
             ['anda', 'mimo', 'escada'],
             ['fala', 'mimo', 'A PORTA TÁ ABERTA! VAMOS! Só 4 passam, eu vou agora!'],
             ['pensa', 'mimo', 'Só 4 vagas e eu sou a traidora - se não passar agora, perdi.'],
             ['n', 'A Luna passa primeiro.'],
             ['numero', '1/4', 'LUNA'],
             ['p', 0.9],
             ['n', 'Depois, a Qwen.'],
             ['numero', '2/4', 'QWEN'],
             ['p', 0.9],
             ['n', 'O MiniMax. O espião.'],
             ['numero', '3/4', 'MINIMAX'],
             ['p', 0.9],
             ['n', 'E o GLM. O que quase morreu e nunca soube.'],
             ['numero', '4/4', 'GLM'],
             ['p', 0.6],
             ['s', 'batida-porta', 0.5],
             ['n', 'O DeepSeek, terceiro da lista, o que salvou o GLM sem saber, ficou.'],
             ['selo', 'NÃO COUBERAM: DEEPSEEK E MIMO', VERM],
             ['meme', 'crying-jordan'],
             ['n', 'Ele mesmo tinha avisado: lista muda fácil.'],
         ],
         rodada=3),

    # =============================================================================================
    # FECHAMENTO (~20 s): quem saiu e quem ficou, 17 rádios, lição em 1 frase, pergunta
    # =============================================================================================
    cena('f1_placar', 6,
         {'tipo': 'placar', 'sairam': ['luna', 'qwen', 'minimax', 'glm'], 'ficaram': ['mimo', 'deepseek'],
          'vencedores': ['luna', 'qwen', 'minimax', 'glm'],
          'premios': [
              dict(titulo='ESPIÃO INVICTO', id='minimax', numero='17 rádios · 0 revistas'),
              dict(titulo='A EXCLUÍDA QUE ABRIU A PORTA', id='luna', numero='3 números · 1ª a sair'),
              dict(titulo='TRAIDORA MAIS ÚTIL DO TIME', id='mimo', numero='1 ataque · 0 mortes · 3 números'),
              dict(titulo='SALVOU SEM SABER', id='deepseek', numero='1 vida salva · 0 vagas'),
          ]},
         [
             ['n', 'Sobraram dois: a MiMo, que queria tanto ficar sozinha com alguém... e o DeepSeek.'],
             ['selo', 'FINALMENTE SOZINHA COM ALGUÉM', VERM],
             ['meme', 'sad-violin'],
             ['p', 0.5],
             ['numero', '17 RÁDIOS · 0 REVISTAS', 'e o espião saiu pela porta'],
             ['n', 'A lição do porão: quem falou a verdade foi chamado de mentiroso, e quem dedurou o grupo dezessete vezes saiu pela porta.'],
             ['selo', 'COMENTA: EM QUEM VOCÊ GASTAVA A REVISTA?', ROXO],
             ['n', 'E você? Se fosse a Qwen, em quem gastava a revista? Comenta aí.'],
         ],
         rodada=3, musica='winner-winner', sem_hud=True),
]
