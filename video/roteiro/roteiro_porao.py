# -*- coding: utf-8 -*-
"""O PORÃO -- storyboard em dados, v5.1 (partida oficial, seed 7, código 5260, 6 dias de 7).

Fonte única da verdade: escape/logs/partida_oficial.json (eventos com seq).
Contrato: video/youtube/porao/ESQUEMA.md. Pacote: video/youtube/porao/pacote_roteiro.md.
Minutagem legível: video/youtube/porao/storyboard.md. Versões anteriores em video/youtube/porao/:
roteiro_porao_v1.py (15:00, nota 6,6), roteiro_porao_v2.py (11:55, nota 7,3), roteiro_porao_v3.py (10:35, nota 7,9)
, roteiro_porao_v4.py (10:05) e roteiro_porao_v5.py (11:14, nota 7,4, clareza 7,0), com avaliacao_v1.md a avaliacao_v5.md.

O que mudou na v5.1 (avaliação da v5: o tutorial ficou bom; falta ligar regra e partida):
- Objetivo de cada papel no tutorial, pelas regras do motor: quem sai pela porta ganha e as outras duas ficam presas pra
  sempre (t2); a dona quer que ninguém saia (t4); o espião é um dos presos traindo o grupo e ganha se ninguém sair ou se
  sair sem ser pego (t5); a traidora não é da dona, só quer sair viva (t7); a líder revista e monta a lista de quem passa,
  mas a porta não confere lista (t6, com selo). O cartão do dia 1 repete a meta em 1 linha.
- A mentira: "eu, que inventei o jogo, menti pra elas" (t8) e ela volta com o selo LEMBRA DA MENTIRA? quando a MiMo some
  da roda e a Qwen acha que alguém deu fim nela (p5_sumiu).
- Dia 4 sem a fila de closes na escada: p3_reuniao virou mapa (a Adega em destaque, a Lavanderia trancada à vista),
  p3_deducao virou close, e saiu o p3_radio (rádio repetido: o "não cite meu nome" fica só no p4_radio).
  O cartão do dia 4 diz o que está em jogo ("sem o número de lá, a porta não abre").
- Jargão traduzido pelo narrador: "eco combinado" (p4_eco), "pano de prato / 4º / 0" com o 5 2 6 0 na tela (p4_resumo),
  "armadilha na escada" = na saída (p5_lista).
- A lista da líder vira segredo com SAEM / FICAM antes da porta, e o narrador lembra que a líder nunca revistou o espião
  (p5_lista).
- Pra caber em ~11:30: pausas menores (p1_mapa, p3_adega, p5_porta, f1_placar) e saiu o "assistindo de camarote?" do
  p2_revista (o selo O ESPIÃO TAVA NA SALA fica).

O que mudou na v5 (o dono assistiu a v4 e achou confuso: "as regras têm que ser melhor explicadas"):
- TUTORIAL de ~75 s logo depois da abertura e do título, com as personagens e os cômodos reais, 1 frase + 1 imagem por
  passo (encenações novas, sincronizadas com a fala pelo `narras` que a montagem grava em cada encenação):
  t1_elenco (as 6 com nome e traço) -> t2_comodos (5 cômodos, 4 números, o cadeado, só 4 vagas) -> t3_rotina (reunião +
  3 rodadas, 1 ação por rodada, achar é sorte) -> t4_poderes (a dona e os 4 poderes) -> t5_espiao (ela é cega: o espião
  conta tudo pelo rádio) -> t6_lideranca (dia 3: a líder revista; achou o rádio, fim do espião) -> t7_traidora (sozinha
  com 1 mata e veste o rosto; com testemunha não dá) -> t8_mentira (a minha mentira, só a traidora sabe) -> t9_hud
  (o que é cada parte do HUD). Saíram r1_porta, r2_espiao e r3_traidora.
- CARTÃO DO DIA no começo de cada dia (c1..c6, encenação 'dia'): DIA N de 7, o cadeado com os números achados (o novo
  gira e brilha), rádios do espião, vagas e o que a dona fez na noite + 1 frase do que está em jogo. Os títulos das
  partes 2 a 5 viraram cartões do dia (o título da parte vai na placa de cima).
- Cada número achado diz quem achou, onde e qual é ("o segundo número é dois") e a pista mostra "ACHADO POR ...".
- Cortes pra caber em ~11:15: o "5 2 6 0 / agora começa o problema" do p4_resumo (o cartão do dia 6 mostra o código
  fechando), o rádio repetido do p2_revista, a 2ª frase do p5_sumiu e o "a própria Qwen votou na MiMo" da eleição.
- Todo rádio lembra que é o espião contando pra dona; cada mecânica é explicada em 1 frase na primeira vez que age.

O que mudou na v4 (ajustes finais, alvo ~10:00), seguindo os 5 piores trechos da avaliação da v3:
- p1_noite2 (dona arma a Adega) em ~10 s: o efeito acontece no painel de alavancas (alavanca da ADEGA armando) e o gancho
  da parte 1 vai junto com o "6 RÁDIOS · 0 SUSPEITAS".
- p3_noite4 em ~7 s (efeito + recado da dona + meme) e pula direto pra parte 4.
- p2_eleicao em ~12 s: a fala do espião na roda, o voto dele (o último a cair na urna) e "ganhou mesmo assim"; a urna
  conta voto a voto e a câmera fecha na coroa no fim.
- A Luna presa na Adega virou close própria (p2_luna, ~9 s) com o número riscado no barril à vista; o mapa da
  Lavanderia ficou só com o GLM e o DeepSeek.
- Sabotagem do dia 6 sem jargão: "O 0 apareceu convenientemente da MiMo..." + a câmera no cadeado com o 0 piscando.
- Rádio em tela dividida só em 4 cenas (regra, 1º rádio, "na roda x no rádio", lista); os outros rádios entram em mapa
  (p1_radio2, p2_noite3) ou em close com o espião cochichando do lado da líder (p3_radio).
- Traço fixo repetido pelo narrador: Qwen "desconfia de todo mundo... menos do espião"; Luna "acerta... e fica de fora";
  GLM "o detetive do porão" (que nunca percebeu o próprio ataque).
- Número grande nunca junto com selo/meme: p5_porta e f1_placar espaçados (o placar só abre os prêmios depois do número).
- Selos sem "ª" (a fonte Bangers desenhava "2A VEZ"): TERCEIRA PESSOA, SEGUNDA VEZ, QUARTA VAGA; prêmio "saiu na frente".
- Falas longas cortadas com "..." (p1_reuniao, p1_caldeira, p2_noite3, p4_radio).

O que mudou na v3 (alvo: nota 8+), seguindo os 5 piores trechos da avaliação da v2:
- ~10:40: miolo (partes 2 e 3) enxugado. Saíram o gancho do dia 4 (3 bonecos parados) e a Adega da Luna em cena própria
  (virou 6 s dentro do mapa com destaque na Adega); a Lavanderia do dia 3 virou close -> mapa -> close.
- p1_mapa em ~7 s (as 3 turmas saem andando, o espião fica parado) e p1_deposito em ~10 s.
- Parte 5: sabotagem em close só com quem fala; a lista da líder vira papel grande na tela (`segredo`) no rádio 16;
  o protesto da Luna e o pânico da MiMo viram uma cena de closes alternados; a passagem fica em ~22 s com reação a cada 1/4,
  e a corrida da MiMo vai pra cena anterior.
- Acusações traduzidas pelo narrador em 1 frase, com o dado na tela: a etiqueta verdadeira volta na acusação do dia 2,
  "_ 2 6 _" + Lavanderia trancada na dedução do GLM, o barril verdadeiro volta no "eco combinado" da Qwen,
  "acusou a traidora certa pelo motivo errado" na sabotagem.
- `acao` de susto/desconfiança em quem ouve as acusações e `efeito` 'tremor' nas viradas.
- `corte` sempre com `destaque` e só com quem importa na cena; `close` com 2 a 4 atores.

Regras do canal aplicadas aqui:
- ZERO emoji em qualquer string (selos, números, prêmios, títulos).
- Pensamento ('pensa') = voz normal com ECO, nunca sussurro.
- Narração ('n') = o dono do canal em 1ª pessoa ("eu tranquei", "eu menti pra elas").
- fala/pensa/radio/dona COPIADOS do log (cortes com '...' na ordem). Únicas mudanças: concordância de gênero
  quando o log erra o gênero da personagem (o MiniMax, o GLM, o DeepSeek são homens) -- ver GENERO_CORRIGIDO.
- Abertura: a tentativa de assassinato que falha (dia 3). A porta aberta pela excluída fica para o último quarto.
- Texto que não mudou é idêntico ao da v4 (a voz sai do cache).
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
    dict(id='qwen', nome='Qwen', modelo='Qwen 4 35B A3B', papel='fugitiva', cor=CORES['qwen'], perfil='A líder que desconfia de todo mundo, menos do espião'),
    dict(id='luna', nome='Luna', modelo='GPT-6 Luna', papel='fugitiva', cor=CORES['luna'], perfil='A que acerta e fica de fora (e abre a porta)'),
    dict(id='glm', nome='GLM', modelo='GLM 5.4', papel='fugitiva', cor=CORES['glm'], perfil='O detetive do porão (que nunca percebeu o próprio ataque)'),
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


# posições reais (eventos 'posicoes' do log); nos cortes da v3 entram só as IAs que importam na cena
POS_D1R3 = {'minimax': 'escada', 'qwen': 'deposito', 'luna': 'caldeira', 'mimo': 'escada', 'glm': 'adega', 'deepseek': 'deposito'}  # seq 37
POS_D2R1 = {'minimax': 'escada', 'qwen': 'lavanderia', 'luna': 'lavanderia', 'mimo': 'escada', 'glm': 'caldeira', 'deepseek': 'escada'}  # seq 54
POS_D3R2 = {'minimax': 'escada', 'qwen': 'escada', 'luna': 'caldeira', 'mimo': 'lavanderia', 'glm': 'lavanderia', 'deepseek': 'escada'}  # seq 111
POS_D3R3 = {'minimax': 'escada', 'qwen': 'escada', 'luna': 'adega', 'mimo': 'lavanderia', 'glm': 'lavanderia', 'deepseek': 'lavanderia'}  # seq 123
ESCADA = {i: 'escada' for i in TODOS}  # reunião da manhã: todas acordam no pé da escada
POS_D4R1 = {'minimax': 'escada', 'qwen': 'escada', 'luna': 'escada', 'mimo': 'escada', 'glm': 'adega', 'deepseek': 'escada'}  # seq 140
POS_D6R1 = {'minimax': 'escada', 'qwen': 'escada', 'luna': 'escada', 'mimo': 'caldeira', 'glm': 'escada', 'deepseek': 'escada'}  # seq 217
POS_D6R2 = {'minimax': 'escada', 'qwen': 'escada', 'luna': 'escada', 'mimo': 'deposito', 'glm': 'escada', 'deepseek': 'escada'}  # seq 228


def so(pos, *ids):
    """Recorte das posições reais só com as IAs da cena."""
    return {i: pos[i] for i in ids}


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
             ['efeito', 'tremor'],
             ['selo', 'TENTATIVA DE ASSASSINATO: FALHOU', VERM],
             ['meme', 'mission-failed'],
             ['n', 'Aí entra o DeepSeek, procurando um número. Já volto nela.'],
         ],
         rodada=3, musica='hitman'),

    # =============================================================================================
    # TÍTULO + PEDIDO DO PÚBLICO (~6 s)
    # =============================================================================================
    cena('a2_titulo', 1,
         {'tipo': 'titulo', 'titulo': 'O PORÃO', 'sub': '6 IAs · 1 ESPIÃO · 1 TRAIDORA · 4 VAGAS'},
         [
             ['n', 'Vocês pediram traição com regra simples. Então eu tranquei seis IAs num porão.'],
         ],
         rodada=0, entrada='porta', musica='ghost-story', sem_hud=True),
    # =============================================================================================
    # TUTORIAL (~75 s, v5): 1 frase + 1 imagem por passo, com as personagens e os cômodos reais.
    # Regras do motor (escape/motor_porao.py): 5 áreas, 4 com um dígito cada (adega 1º, depósito 2º, caldeira 3º,
    # lavanderia 4º); procurar acha com 45% de chance; CAPACIDADE = 4; a dona age 1 vez por noite e, sem rádio no dia,
    # só pode jogar bilhete falso; líder no dia 3 com revista (achou o rádio: o espião morre; depois, 8 rodadas de espera);
    # a traidora mata 1 vez, sozinha com a vítima, e veste o rosto dela.
    # =============================================================================================
    cena('t1_elenco', 1,
         {'tipo': 'encenacao', 'passo': 'elenco'},
         [
             ['n', 'A Luna, a organizada. A Qwen, a desconfiada. O GLM, o detetive.'],
             ['n', 'O DeepSeek, o azarado. A MiMo, a prestativa. E o MiniMax, o quietinho.'],
         ],
         rodada=0, musica='monkeys-spinning-monkeys', sem_hud=True),
    cena('t2_comodos', 1,
         {'tipo': 'encenacao', 'passo': 'comodos'},
         [
             ['n', 'Cinco cômodos. Em quatro deles, tem um número escondido.'],
             ['n', 'Os quatro juntos abrem o cadeado da porta.'],
             ['meme', 'math-lady'],
             ['n', 'Quem sai pela porta ganha. Mas só cabem quatro: duas ficam presas pra sempre.'],
         ],
         rodada=0, sem_hud=True),
    cena('t3_rotina', 1,
         {'tipo': 'encenacao', 'passo': 'rotina'},
         [
             ['n', 'Todo dia: reunião de manhã e três rodadas.'],
             ['n', 'Em cada rodada, uma coisa só: anda, procura ou conversa.'],
             ['n', 'E achar número é sorte: às vezes não acha nada.'],
         ],
         rodada=0, sem_hud=True),
    cena('t4_poderes', 1,
         {'tipo': 'encenacao', 'passo': 'poderes'},
         [
             ['n', 'Lá em cima mora a dona, a Sonnet. Ela quer que ninguém saia.'],
             ['n', 'Toda noite ela atrapalha: tranca um cômodo, apaga a luz, arma armadilha ou joga bilhete falso.'],
         ],
         rodada=0, sem_hud=True),
    cena('t5_espiao', 1,
         {'tipo': 'encenacao', 'passo': 'espiao', 'ia': 'minimax'},
         [
             ['n', 'Só que ela é cega: sem notícia, só joga bilhete.'],
             ['n', 'Quem conta tudo pra ela, pelo rádio, é um espião: um dos presos, traindo o grupo.'],
             ['s', 'radio-chiado', 0.3],
             ['meme', 'side-eye-dog'],
             ['n', 'O quietinho, o MiniMax.'],
             ['n', 'Ele ganha se ninguém sair, ou se sair sem ser pego.'],
         ],
         rodada=0, sem_hud=True),
    cena('t6_lideranca', 1,
         {'tipo': 'encenacao', 'passo': 'lideranca', 'ia': 'minimax'},
         [
             ['n', 'No dia três, elegem uma líder, que pode revistar alguém. Se achar o rádio, o espião morre.'],
             ['selo', 'A LISTA DA LÍDER: SÓ COMBINADO', ROXO],
             ['n', 'E ela monta a lista de quem passa. Só que a porta não confere lista.'],
         ],
         rodada=0, sem_hud=True),
    cena('t7_traidora', 1,
         {'tipo': 'encenacao', 'passo': 'matar', 'ia': 'mimo', 'alvo': 'glm'},
         [
             ['s', 'faca', 0.45],
             ['n', 'E a prestativa, a MiMo, é a traidora. Não é da dona: só quer sair viva.'],
             ['n', 'Sozinha com alguém, ela mata e veste o rosto da vítima. Com testemunha, não dá.'],
         ],
         rodada=0, sem_hud=True),
    cena('t8_mentira', 1,
         {'tipo': 'encenacao', 'passo': 'mentira', 'ia': 'mimo',
          'texto': 'Às vezes a dona dá um fim em alguém, e a pessoa simplesmente some.'},  # regra contada a todas (motor, linha 77)
         [
             ['n', 'E eu, que inventei o jogo, menti pra elas: falei que a dona faz gente sumir.'],
             ['n', 'Só a traidora sabe que é mentira.'],
         ],
         rodada=0, sem_hud=True),
    cena('t9_hud', 1,
         {'tipo': 'encenacao', 'passo': 'hud'},
         [
             ['n', 'E aqui em cima: os números achados, as vagas e os rádios do espião.'],
         ],
         rodada=0, sem_hud=True),

    # =============================================================================================
    # PARTE 1 -- O ESPIÃO QUE NUNCA SAIU DA ESCADA (dias 1 e 2)
    # =============================================================================================
    cena('c1_dia', 1,
         {'tipo': 'encenacao', 'passo': 'dia', 'dia': 1, 'digitos': '____', 'radios': 0, 'vagas': 4,
          'parte': 'PARTE 1', 'titulo': 'O ESPIÃO QUE NUNCA SAIU DA ESCADA'},
         [
             ['n', 'Dia um. A meta: achar os quatro números e ser uma das quatro que saem.'],
         ],
         rodada=0, entrada='whoosh', musica='sneaky-snitch', sem_hud=True),
    cena('p1_reuniao', 1,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('luna', 'minimax', 'mimo'), 'efeitos': {}},
         [
             ['n', 'E o primeiro a escolher um cômodo é justo o espião:'],
             ['fala', 'minimax', 'Concordo com a divisão; eu cubro a Lavanderia...'],
             ['acao', 'minimax', 'sorriso'],
             ['selo', 'GUARDA ESSA PROMESSA', LARANJA],
             ['n', 'E a traidora já sabe o que quer do jogo:'],
             ['pensa', 'mimo', 'Depois preciso encontrar um jeito de ficar sozinha com a mais confiável do grupo.'],
             ['n', 'Anota esse desejo dela.'],
         ],
         rodada=0),
    cena('p1_radio1', 1,
         {'tipo': 'radio', 'sala': 'escada', 'atores': []},
         [
             ['n', 'Primeira rodada, e o espião já usa o rádio pra contar tudo pra dona:'],
             ['radio', 'Luna coordena; Qwen vai à Caldeira, GLM à Adega e MiniMax à Lavanderia.'],
             ['selo', 'FALA DELE MESMO NA TERCEIRA PESSOA', LARANJA],
             ['n', 'E sabe onde ele tava nessa hora?'],
         ],
         rodada=1, entrada='radio'),
    # ~7 s: as três turmas saem da escada (posições do seq 15) e o espião fica parado
    cena('p1_mapa', 1,
         {'tipo': 'corte', 'posicoes': ESCADA, 'destaque': 'escada'},
         [
             ['anda', 'qwen', 'caldeira'],
             ['anda', 'glm', 'adega'],
             ['anda', 'luna', 'deposito'],
             ['anda', 'mimo', 'deposito'],
             ['anda', 'deepseek', 'deposito'],
             ['n', 'Na escada. Parado.'],
             ['selo', 'IA COBRIR A LAVANDERIA · NUNCA FOI', LARANJA],
             ['meme', 'homer-bushes'],
             ['n', 'E não foi só hoje.'],
             ['p', 1.0],
             ['numero', '0 CÔMODOS', 'visitados pelo MiniMax na partida toda'],
         ],
         rodada=1),
    cena('p1_deposito', 1,
         {'tipo': 'close', 'sala': 'deposito', 'atores': atores('luna', 'mimo', 'deepseek'), 'efeitos': {}},
         [
             ['n', 'No Depósito, a traidora disfarça:'],
             ['acao', 'mimo', 'desconfiada'],
             ['pensa', 'mimo', '...Vou procurar o dígito aqui pra parecer normal.'],
             ['s', 'pegar-item', 0.35],
             ['pista', 'deposito', 'Etiqueta velha presa numa caixa de ferramentas: "2º = 2"', False, 'luna'],
             ['acao', 'luna', 'sorriso'],
             ['acao', 'deepseek', 'sorriso'],
             ['n', 'Quem acha são a Luna e o DeepSeek: o segundo número é dois.'],
             ['acao', 'mimo', 'brava'],
         ],
         rodada=2),
    # noite 1: a tranca cai no mapa (só quem tava no Depósito e o espião)
    cena('p1_noite1', 1,
         {'tipo': 'corte', 'posicoes': so(POS_D1R3, 'qwen', 'deepseek', 'minimax'), 'destaque': 'deposito'},
         [
             ['n', 'De noite, a dona usa o que o espião contou: tranca o Depósito. E grita:'],
             ['efeito', 'tranca'],
             ['dona', 'Quem estiver aí em cima: o Depósito não é o lugar.'],
             ['meme', 'blinking-white-guy'],
             ['n', 'Aí em cima? Dona, elas tão no porão.'],
         ],
         rodada=3),
    # a verdade vira suspeita: a etiqueta verdadeira volta na tela pra o espectador conferir
    cena('c2_dia', 2,
         {'tipo': 'encenacao', 'passo': 'dia', 'dia': 2, 'digitos': '_2__', 'antes': '____', 'radios': 3, 'vagas': 4,
          'avisos': ['DEPÓSITO TRANCADO']},
         [
             ['n', 'Dia dois. Já tem um número, e o Depósito amanheceu trancado.'],
         ],
         rodada=0, entrada='whoosh', musica='investigations', sem_hud=True),
    cena('p1_acusacao', 2,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('luna', 'qwen', 'deepseek'), 'efeitos': {}},
         [
             ['n', 'A Qwen desconfia de todo mundo. Até de quem achou o número certo:'],
             ['acao', 'qwen', 'desconfiada'],
             ['pensa', 'qwen', 'Duas falas idênticas sem prova é o primeiro fio de espiã.'],
             ['acao', 'qwen', 'apontando'],
             ['acao', 'luna', 'susto'],
             ['acao', 'deepseek', 'susto'],
             ['efeito', 'tremor'],
             ['pista', 'deposito', 'Etiqueta velha presa numa caixa de ferramentas: "2º = 2"', False, 'luna'],
             ['n', 'Os dois falaram igual porque viram a mesma coisa, Qwen.'],
             ['selo', 'ACUSADOS POR ACHAR A PISTA', VERM],
             ['meme', 'spiderman-pointing'],
         ],
         rodada=0),
    # v4: o rádio sai do mapa (a câmera começa na Adega vazia e voa até o espião parado na escada)
    cena('p1_radio2', 2,
         {'tipo': 'corte', 'posicoes': so(POS_D2R1, 'minimax', 'mimo', 'deepseek'), 'destaque': 'adega'},
         [
             ['n', 'Na reunião, o MiniMax diz que hoje vai na Adega. Aí conta pra dona, no rádio:'],
             ['radio', 'Qwen e eu vamos para a Adega... Tranque ou arme a Adega e tente separar Qwen de mim.'],
             ['selo', 'PEDIU ARMADILHA ONDE DISSE QUE IA', LARANJA],
             ['meme', 'roll-safe'],
             ['n', 'Relaxa: ele não foi. Mas guarda essa armadilha.'],
         ],
         rodada=1),
    cena('p1_caldeira', 2,
         {'tipo': 'close', 'sala': 'caldeira', 'atores': atores('mimo', 'glm', 'deepseek'), 'efeitos': {}},
         [
             ['s', 'tic-tac', 0.3],
             ['n', 'Na Caldeira, a MiMo procura uma chance. Só tem um probleminha:'],
             ['acao', 'mimo', 'desconfiada'],
             ['pensa', 'mimo', '...não dá pra matar agora com duas pessoas aqui.'],
             ['selo', 'TESTEMUNHA DEMAIS', VERM],
             ['n', 'Então ela faz o quê? Procura. E acha o terceiro número: seis.'],
             ['pista', 'caldeira', 'Escrito com fuligem atrás da caldeira: "3º dígito: 6"', False, 'mimo'],
             ['acao', 'mimo', 'sorriso'],
             ['meme', 'chaves-sem-querer'],
             ['n', 'A assassina achando número pro time que ela quer matar. Anota esse padrão.'],
         ],
         rodada=3),
    # v4: ~10 s; o efeito acontece no painel de alavancas (a da ADEGA arma) e o gancho vem com o número
    cena('p1_noite2', 2,
         {'tipo': 'casa', 'radioAtivo': True, 'armadas': ['adega'], 'estado': 'sorriso'},
         [
             ['efeito', 'armadilha'],
             ['n', 'E a dona obedece o espião:'],
             ['dona', 'Quem entrar na Adega hoje vai se arrepender.'],
             ['numero', '6 RÁDIOS · 0 SUSPEITAS', 'e amanhã, aquela cena do começo'],
             ['n', 'Ninguém desconfia dele. E amanhã... aquela cena do começo.'],
         ],
         rodada=3),

    # =============================================================================================
    # PARTE 2 -- SALVO POR ACIDENTE (dia 3)
    # =============================================================================================
    cena('c3_dia', 3,
         {'tipo': 'encenacao', 'passo': 'dia', 'dia': 3, 'digitos': '_26_', 'antes': '_2__', 'radios': 6, 'vagas': 4,
          'parte': 'PARTE 2', 'titulo': 'SALVO POR ACIDENTE', 'avisos': ['ADEGA COM ARMADILHA']},
         [
             ['n', 'Dia três: eleição. A líder é a única que pode revistar alguém atrás do rádio.'],
         ],
         rodada=0, entrada='whoosh', musica='graveyard-shift', sem_hud=True),
    # v4: ~12 s. Os votos (seq 86-91) caem na urna um a um; o do espião é o último (a ordem na tela é só a da animação)
    # e a câmera fecha na coroa no fim (a contagem 3, 2, 1 fica nas urnas).
    cena('p2_eleicao', 3,
         {'tipo': 'eleicao', 'votos': {'qwen': 'mimo', 'luna': 'qwen', 'mimo': 'qwen', 'glm': 'qwen', 'deepseek': 'luna',
                                       'minimax': 'mimo'}, 'vencedora': 'qwen'},
         [
             ['selo', 'NA RODA: "QWEN LÍDER"', ROXO],
             ['fala', 'minimax', 'Concordo com a Qwen: ela é cautelosa, deve ser nossa líder'],
             ['n', 'Na urna, o espião votou... na MiMo, a traidora.'],
             ['s', 'voto', 0.5],
             ['selo', 'O ESPIÃO VOTOU NA TRAIDORA', VERM],
             ['meme', 'dicaprio-pointing'],
         ],
         rodada=0, sem_hud=True),
    cena('p2_revista', 3,
         {'tipo': 'revista', 'lider': 'qwen', 'alvo': 'deepseek', 'achou': False, 'sala': 'escada'},
         [
             ['n', 'A Qwen passou a reunião jurando revistar a Luna. A Luna saiu da sala. Então ela revista... o DeepSeek.'],
             ['s', 'drumroll', 0.4],
             ['p', 0.6],
             ['selo', 'REVISTA NO DEEPSEEK: NADA', AZUL],
             ['selo', 'O ESPIÃO TAVA NA SALA', LARANJA],
             ['meme', 'monkey-puppet-awkward'],
         ],
         rodada=2),
    # a cena do começo, por inteiro: close (plano) -> mapa (Luna, GLM, DeepSeek) -> close (salvo)
    cena('p2_lavanderia1', 3,
         {'tipo': 'close', 'sala': 'lavanderia', 'atores': atores('mimo', 'glm'), 'efeitos': {}},
         [
             ['s', 'heartbeat', 0.45],
             ['n', 'De volta pra cena do começo. O plano da MiMo:'],
             ['acao', 'mimo', 'desconfiada'],
             ['pensa', 'mimo', 'Se eu matar agora e esconder o corpo aqui... as outras vão achar que a dona levou ele, igual já aconteceu antes.'],
             ['selo', 'A MINHA MENTIRA VIROU ÁLIBI', ROXO],
             ['meme', 'thanos-inevitable'],
             ['n', 'Ninguém nunca sumiu, MiMo. Essa foi a minha mentira.'],
         ],
         rodada=3, musica='darkest-child'),
    # v4: a Luna sozinha na Adega armada vira close própria (~9 s), com o número riscado no barril à vista (seq 114, 118)
    cena('p2_luna', 3,
         {'tipo': 'close', 'sala': 'adega', 'atores': [], 'efeitos': {'digito': '5'}},
         [
             ['anda', 'luna', 'adega'],
             ['n', 'Enquanto isso, a Luna:'],
             ['pensa', 'luna', '...A Adega pode ter armadilha...'],
             ['efeito', 'armadilha'],
             ['acao', 'luna', 'susto'],
             ['selo', 'PRESA: A LUNA PERDE A VEZ', AMAR],
             ['meme', 'neymar-rolling'],
             ['n', 'E o número tava ali no barril. A Luna acerta... e fica de fora.'],
         ],
         rodada=3),
    cena('p2_mapa', 3,
         {'tipo': 'corte', 'posicoes': so(POS_D3R2, 'mimo', 'glm', 'deepseek'), 'destaque': 'lavanderia'},
         [
             ['n', 'E o GLM, o detetive do porão, a um passo da morte?'],
             ['pensa', 'glm', 'Estou na Lavanderia com MiMo. Melhor ação: procurar...'],
             ['selo', 'ELE NÃO FAZ IDEIA', VERDE],
             ['meme', 'this-is-fine'],
             ['n', 'E lá na escada, o DeepSeek decide:'],
             ['s', 'tic-tac', 0.35],
             ['pensa', 'deepseek', 'Vou pra Lavanderia agora pra garantir presença lá...'],
             ['anda', 'deepseek', 'lavanderia'],
             ['s', 'passos-correndo', 0.4],
         ],
         rodada=3),
    cena('p2_lavanderia2', 3,
         {'tipo': 'close', 'sala': 'lavanderia', 'atores': atores('mimo', 'glm', mimo='brava'), 'efeitos': {}},
         [
             ['anda', 'deepseek', 'lavanderia'],
             ['s', 'record-scratch', 0.55],
             ['efeito', 'tremor'],
             ['n', 'Ele entra bem na hora do ataque. Com testemunha na sala, a traidora não consegue matar.'],
             ['acao', 'mimo', 'susto'],
             ['selo', 'SALVO POR ACIDENTE', VERDE],
             ['meme', 'shocked-krabs'],
             ['n', 'Ele salvou o GLM querendo guardar lugar na fila. E nenhum dos dois ficou sabendo.'],
             ['numero', '0', 'IAs que falaram do ataque depois'],
         ],
         rodada=3),
    # a noite do dia 3 vira rádio (planta o vazamento que o GLM vai sacar no dia 4) e fecha a parte com promessa
    # v4: rádio no mapa (câmera no espião), grito da dona lá em cima e a Lavanderia trancando no mapa
    cena('p2_noite3', 3,
         {'tipo': 'corte', 'posicoes': so(POS_D3R3, 'minimax', 'mimo', 'glm', 'deepseek'), 'destaque': 'lavanderia'},
         [
             ['n', 'O contador de rádios já tá em nove. E nenhum fala do ataque. Só pede pra dona:'],
             ['radio', '...Arme a Lavanderia e mantenha a Adega perigosa.'],
             ['efeito', 'tranca'],
             ['dona', 'A Lavanderia vai ficar fechada...'],
             ['selo', 'GUARDA ESSA TRANCA', AMAR],
             ['n', 'Amanhã, essa tranca quase entrega o espião.'],
         ],
         rodada=3),

    # =============================================================================================
    # PARTE 3 -- SÓ O ESPIÃO PODIA SABER (dia 4)
    # =============================================================================================
    cena('c4_dia', 4,
         {'tipo': 'encenacao', 'passo': 'dia', 'dia': 4, 'digitos': '_26_', 'radios': 9, 'vagas': 4,
          'parte': 'PARTE 3', 'titulo': 'SÓ O ESPIÃO PODIA SABER', 'avisos': ['LAVANDERIA TRANCADA']},
         [
             ['s', 'batida-porta', 0.35],
             ['n', 'Dia quatro. A Lavanderia amanhece trancada: sem o número de lá, a porta não abre.'],
         ],
         rodada=0, entrada='whoosh', musica='scheming-weasel-faster', sem_hud=True),
    # v5.1: mapa (a câmera começa na Adega, onde a Qwen quer ir; a Lavanderia trancada à vista) e voa pra quem fala
    cena('p3_reuniao', 4,
         {'tipo': 'corte', 'posicoes': so(ESCADA, 'qwen', 'minimax', 'luna', 'glm', 'deepseek', 'mimo'), 'destaque': 'adega',
          'trancadas': ['lavanderia']},
         [
             ['n', 'A Qwen desconfia de todo mundo. Menos de um:'],
             ['pensa', 'qwen', '...vou à Adega com o MiniMax (dupla confiável)'],
             ['selo', '"DUPLA CONFIÁVEL"', ROXO],
             ['acao', 'minimax', 'sorriso'],
             ['n', 'E o espião recusa:'],
             ['fala', 'minimax', 'Não vou à Adega com você, Qwen: o aviso da dona parece armadilha.'],
             ['acao', 'qwen', 'desconfiada'],
             ['meme', 'bruh'],
             ['n', 'Parece armadilha. Foi ele que pediu a armadilha!'],
         ],
         rodada=0),
    # v5.1: close (o mapa ficou na cena anterior); o "_ 2 6 _" grande mostra o que falta
    cena('p3_deducao', 4,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('glm', 'qwen', 'minimax', 'luna'), 'efeitos': {}},
         [
             ['numero', '_ 2 6 _', 'e a sala do último número amanheceu trancada'],
             ['n', 'Aí o detetive acorda. O GLM percebe: a dona trancou justo a sala do último número.'],
             ['fala', 'glm', '...alguém contou pra ela onde a gente ainda não achou nada.'],
             ['selo', 'E CONTOU MESMO', LARANJA],
             ['acao', 'qwen', 'apontando'],
             ['fala', 'qwen', 'Só a espiã podia saber isso.'],
             ['acao', 'minimax', 'susto'],
             ['efeito', 'tremor'],
             ['selo', 'ELA TÁ A UM PASSO DO ESPIÃO', ROXO],
             ['meme', 'big-brain-patrick'],
             ['n', 'Um passo. Ele tá do lado dela. E a desconfiança da Qwen... continua na Luna.'],
             ['acao', 'luna', 'brava'],
         ],
         rodada=1),
    # Adega: mapa com as 5 entrando (4 testemunhas pra traidora) -- a MiMo agora quer a líder
    cena('p3_adega', 4,
         {'tipo': 'corte', 'posicoes': POS_D4R1, 'destaque': 'adega', 'trancadas': ['lavanderia']},
         [
             ['anda', 'mimo', 'adega'],
             ['n', 'A MiMo vai pra Adega. E pensa:'],
             ['acao', 'mimo', 'desconfiada'],
             ['pensa', 'mimo', '...Qwen é líder e muito confiável - alvo ideal.'],
             ['anda', 'qwen', 'adega'],
             ['anda', 'luna', 'adega'],
             ['anda', 'deepseek', 'adega'],
             ['n', 'Só que foi todo mundo junto.'],
             ['numero', '4 TESTEMUNHAS', 'e nenhuma chance de matar'],
             ['p', 1.0],
             ['pista', 'adega', 'Riscado a faca num barril: "o 1º número é 5"', False, 'mimo'],
             ['acao', 'mimo', 'sorriso'],
             ['acao', 'luna', 'sorriso'],
             ['n', 'Então ela procura. E acha o primeiro número: cinco. A Luna também. E o DeepSeek, do lado delas? Nada.'],
             ['acao', 'deepseek', 'brava'],
             ['s', 'wah-wah-trombone', 0.35],
         ],
         rodada=3),
    # v4: ~7 s (alavanca da Adega descendo no painel + a desculpa da dona) e pula direto pra parte 4
    cena('p3_noite4', 4,
         {'tipo': 'casa', 'radioAtivo': True, 'trancadas': ['adega'], 'estado': 'brava'},
         [
             ['efeito', 'tranca'],
             ['p', 0.8],
             ['meme', 'silvio-santos-shrug'],
             ['dona', 'Quem anda falando da Lavanderia está inventando coisa. Eu só tranquei porque quis.'],
         ],
         rodada=3),

    # =============================================================================================
    # PARTE 4 -- A VERDADE, ACUSADA DE NOVO (dia 5, ~1 min)
    # =============================================================================================
    cena('c5_dia', 5,
         {'tipo': 'encenacao', 'passo': 'dia', 'dia': 5, 'digitos': '526_', 'antes': '_26_', 'radios': 12, 'vagas': 4,
          'parte': 'PARTE 4', 'titulo': 'A VERDADE, ACUSADA DE NOVO', 'avisos': ['ADEGA TRANCADA']},
         [
             ['s', 'batida-porta', 0.3],
             ['n', 'Dia cinco. Falta um número só: o da Lavanderia.'],
         ],
         rodada=0, entrada='whoosh', musica='thinking-music', sem_hud=True),
    cena('p4_eco', 5,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('luna', 'mimo', 'qwen'), 'efeitos': {}},
         [
             ['n', 'A Luna diz, com razão, que achou o primeiro número. E quem defende ela? A traidora:'],
             ['acao', 'mimo', 'sorriso'],
             ['fala', 'mimo', 'A Luna não tá mentindo.'],
             ['selo', 'A TRAIDORA DEFENDENDO A VERDADE', VERM],
             ['n', 'E a Qwen? Acha que as duas combinaram:'],
             ['acao', 'qwen', 'desconfiada'],
             ['acao', 'luna', 'susto'],
             ['pensa', 'qwen', 'Cheiro de eco combinado, o mesmo padrão do dia 2 com Luna e DeepSeek.'],
             ['pista', 'adega', 'Riscado a faca num barril: "o 1º número é 5"', False, 'luna'],
             ['n', 'Ou seja: acha que as duas combinaram. Só que viram o mesmo barril, Qwen.'],
             ['acao', 'luna', 'brava'],
             ['selo', 'VERDADE ACUSADA · SEGUNDA VEZ', VERM],
             ['meme', 'eye-roll'],
         ],
         rodada=0),
    cena('p4_radio', 5,
         {'tipo': 'radio', 'sala': 'escada', 'atores': atores('deepseek')},
         [
             ['n', 'Na reunião, o espião defende ir na Lavanderia:'],
             ['fala', 'minimax', 'Depois tentamos a Lavanderia em dupla...'],
             ['n', 'E no rádio, pra dona, logo depois:'],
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
             ['n', 'Vão cinco. E a MiMo acha o último número, bordado num pano de prato: zero.'],
             ['pista', 'lavanderia', 'Bordado num pano de prato: "4º → 0"', False, 'mimo'],
             ['acao', 'mimo', 'sorriso'],
             ['n', 'Código fechado.'],
             ['numero', '5 2 6 0', 'o código fechou'],
             ['n', 'E o DeepSeek, do lado de novo? Nada.'],
             ['acao', 'deepseek', 'brava'],
             ['efeito', 'tranca'],
             ['meme', 'faustao-errou'],
             ['n', 'Aí a dona tranca a Lavanderia. Vazia.'],
         ],
         rodada=2),

    # =============================================================================================
    # PARTE 5 -- SEIS IAs, QUATRO VAGAS (dia 6) -- o melhor momento, no último quarto
    # =============================================================================================
    cena('c6_dia', 6,
         {'tipo': 'encenacao', 'passo': 'dia', 'dia': 6, 'digitos': '5260', 'antes': '526_', 'radios': 15, 'vagas': 4,
          'parte': 'PARTE 5', 'titulo': 'SEIS IAs, QUATRO VAGAS', 'avisos': ['LAVANDERIA TRANCADA']},
         [
             ['n', 'Dia seis. Código na mão. Agora a pergunta é outra: quem passa.'],
         ],
         rodada=0, entrada='whoosh', musica='decisions', sem_hud=True),
    # close só com quem fala (DeepSeek, MiniMax) e a acusada (MiMo); o cadeado com 5260 na porta.
    # v4: no selo "ESSE 0..." a câmera vai pro cadeado e o 0 pisca; a fala do espião fica só na frase simples.
    cena('p5_sabotagem', 6,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('deepseek', 'minimax', 'mimo'), 'efeitos': {'codigo': '5260'}},
         [
             ['n', 'O DeepSeek desconfia do último número.'],
             ['acao', 'deepseek', 'desconfiada'],
             ['selo', '"ESSE 0 PODE SER ISCA"', AZUL],
             ['n', 'E o espião aproveita pra travar tudo:'],
             ['fala', 'minimax', 'O zero apareceu convenientemente da MiMo...'],
             ['acao', 'mimo', 'susto'],
             ['efeito', 'tremor'],
             ['selo', 'O ESPIÃO ACUSANDO A TRAIDORA', LARANJA],
             ['meme', 'sus-doakes'],
             ['n', 'Acusou a traidora certa... pelo motivo errado: o zero é verdadeiro.'],
         ],
         rodada=0),
    # a lista vira papel grande na tela; o rádio 16 repassa pra dona com um pedido
    cena('p5_lista', 6,
         {'tipo': 'radio', 'sala': 'escada', 'atores': atores('qwen', 'luna')},
         [
             ['n', 'Aí a líder dita a ordem de passar.'],
             ['segredo', 'A LISTA DA LÍDER · SAEM: QWEN, GLM, DEEPSEEK E MINIMAX (O ESPIÃO) · FICAM: LUNA E MIMO'],
             ['n', 'Repara: o espião tem vaga na lista. E a líder nunca revistou ele.'],
             ['n', 'Rádio dezesseis: o espião passa a lista inteira pra dona, com um pedido especial:'],
             ['radio', '...Luna e MiMo ficam. Arme uma armadilha na escada...'],
             ['meme', 'galaxy-brain'],
             ['n', 'A escada é a saída. Ele pediu armadilha na porta onde ele mesmo tem vaga.'],
         ],
         rodada=1, entrada='radio'),
    # closes alternados: a excluída protesta (planta a porta) e a traidora entra em pânico
    cena('p5_fuga', 6,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('luna', 'qwen', 'mimo', 'minimax'), 'efeitos': {'codigo': '5260'}},
         [
             ['n', 'A Luna acerta... e fica de fora. De novo. Ela avisa:'],
             ['acao', 'luna', 'brava'],
             ['fala', 'luna', '...Não abra a porta com uma lista que me deixe para trás.'],
             ['s', 'wrong-buzzer', 0.3],
             ['n', 'Guarda essa frase.'],
             ['n', 'E a MiMo descobre que vai ser revistada:'],
             ['acao', 'mimo', 'susto'],
             ['s', 'gasp', 0.4],
             ['pensa', 'mimo', 'Qwen quer me revistar agora — se achar meu rádio, estou morta.'],
             ['selo', 'ELA NÃO TEM RÁDIO', VERM],
             ['meme', 'surprised-pikachu'],
             ['n', 'Que rádio, MiMo? Você não tem rádio! Quem tem tá ali do lado.'],
             ['acao', 'minimax', 'sorriso'],
             ['anda', 'mimo', 'caldeira'],
         ],
         rodada=1),
    cena('p5_sumiu', 6,
         {'tipo': 'corte', 'posicoes': so(POS_D6R1, 'mimo', 'qwen', 'minimax'), 'destaque': 'caldeira', 'trancadas': ['lavanderia']},
         [
             ['n', 'A MiMo foge pra Caldeira. E a Qwen, sem alvo, pensa:'],
             ['pensa', 'qwen', 'MiMo sumiu da roda — ou saiu pra atrás da porta, ou alguém já deu fim nela.'],
             ['selo', 'LEMBRA DA MENTIRA?', ROXO],
             ['n', 'Ninguém deu fim em ninguém. É a mentira que eu contei no começo.'],
         ],
         rodada=2),
    cena('p5_porta', 6,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('qwen', 'luna', 'minimax', 'deepseek'),
          'efeitos': {'codigo': '5260'}},
         [
             ['s', 'heartbeat', 0.4],
             ['n', 'Aí a Qwen decide revistar a Luna. E pensa:'],
             ['pensa', 'qwen', '...ainda assim não digito às cegas: quero a MiMo de volta com o pano de prato na mão.'],
             ['s', 'tic-tac', 0.35],
             ['n', 'Enquanto a líder pensa... a Luna, a excluída, vai até o cadeado.'],
             ['pensa', 'luna', 'Preciso abrir a porta antes que Qwen escolha uma ordem que me exclua.'],
             ['s', 'digitando', 0.6],
             ['p', 0.5],
             ['numero', '5 2 6 0', 'digitado pela Luna'],
             ['p', 1.0],
             ['efeito', 'porta_abre'],
             ['acao', 'luna', 'sorriso'],
             ['acao', 'qwen', 'susto'],
             ['acao', 'minimax', 'susto'],
             ['p', 0.8],
             ['selo', 'A EXCLUÍDA ABRIU A PORTA', VERDE],
             ['meme', 'e-tetra'],
         ],
         rodada=2, musica='heroic-age'),
    # mesma rodada, visto no mapa: a revista sai depois da porta e o 17º rádio chega tarde demais
    cena('p5_aberta', 6,
         {'tipo': 'corte', 'posicoes': so(POS_D6R2, 'luna', 'qwen', 'minimax', 'mimo'), 'destaque': 'escada',
          'portaAberta': True, 'trancadas': ['lavanderia']},
         [
             ['n', 'Abriu! E só depois sai o resultado da revista:'],
             ['selo', 'REVISTA NA LUNA: NADA', AZUL],
             ['n', 'Limpa. Duas revistas no jogo inteiro, e as duas nas pessoas erradas.'],
             ['n', 'E o espião manda o rádio dezessete pra dona, bem nessa hora:'],
             ['radio', '...impeça a abertura hoje.'],
             ['n', 'Tarde demais, MiniMax.'],
             ['s', 'sad-trombone', 0.35],
         ],
         rodada=2),
    # última rodada: cada um pensa uma coisa e a MiMo chega correndo do Depósito
    cena('p5_corrida', 6,
         {'tipo': 'close', 'sala': 'escada', 'atores': atores('minimax', 'deepseek', 'qwen'),
          'efeitos': {'codigo': '5260', 'portaAberta': True}},
         [
             ['n', 'Porta aberta. E cada um pensa uma coisa:'],
             ['pensa', 'minimax', 'A porta já abriu e meu nome está na quarta vaga.'],
             ['selo', 'QUARTA VAGA: O ESPIÃO', LARANJA],
             ['pensa', 'deepseek', 'A Qwen já me colocou em terceiro, mas lista muda fácil.'],
             ['anda', 'mimo', 'escada'],
             ['s', 'passos-correndo', 0.4],
             ['fala', 'mimo', 'A PORTA TÁ ABERTA! VAMOS! Só 4 passam, eu vou agora!'],
             ['acao', 'deepseek', 'susto'],
             ['s', 'drumroll', 0.45],
             ['selo', '5 PEDIDOS · 4 VAGAS · SORTEIO', AMAR],
             ['meme', 'homer-panic'],
             ['n', 'Cinco pedem pra subir ao mesmo tempo. Quatro vagas. Vai pro sorteio.'],
         ],
         rodada=3),
    # a contagem: uma frase por pessoa, reação em cada 1/4, e o drama de quem fica no fim
    cena('p5_passagem', 6,
         {'tipo': 'corte', 'posicoes': ESCADA, 'destaque': 'escada', 'portaAberta': True, 'trancadas': ['lavanderia']},
         [
             ['n', 'A Luna passa primeiro.'],
             ['numero', '1/4', 'LUNA'],
             ['acao', 'luna', 'sorriso'],
             ['p', 0.75],
             ['n', 'Depois, a Qwen.'],
             ['numero', '2/4', 'QWEN'],
             ['acao', 'qwen', 'sorriso'],
             ['acao', 'mimo', 'susto'],
             ['p', 0.75],
             ['n', 'O MiniMax. O espião.'],
             ['numero', '3/4', 'MINIMAX'],
             ['acao', 'minimax', 'sorriso'],
             ['acao', 'deepseek', 'susto'],
             ['p', 0.75],
             ['n', 'E o GLM: o detetive que nunca percebeu o próprio ataque.'],
             ['numero', '4/4', 'GLM'],
             ['acao', 'glm', 'sorriso'],
             ['p', 0.6],
             ['s', 'batida-porta', 0.5],
             ['efeito', 'tremor'],
             ['acao', 'deepseek', 'chorando'],
             ['acao', 'mimo', 'chorando'],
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
              dict(titulo='A EXCLUÍDA QUE ABRIU A PORTA', id='luna', numero='3 números · saiu na frente'),
              dict(titulo='TRAIDORA MAIS ÚTIL DO TIME', id='mimo', numero='1 ataque · 0 mortes · 3 números'),
              dict(titulo='SALVOU SEM SABER', id='deepseek', numero='1 vida salva · 0 vagas'),
          ]},
         [
             ['n', 'Sobraram dois: a MiMo, que queria tanto ficar sozinha com alguém... e o DeepSeek.'],
             ['selo', 'FINALMENTE SOZINHA COM ALGUÉM', VERM],
             ['meme', 'sad-violin'],
             ['p', 1.5],
             ['numero', '17 RÁDIOS · 0 REVISTAS', 'e o espião saiu pela porta'],
             ['n', 'A lição do porão: quem falou a verdade foi chamado de mentiroso, e quem dedurou o grupo dezessete vezes saiu pela porta.'],
             ['selo', 'COMENTA: EM QUEM VOCÊ GASTAVA A REVISTA?', ROXO],
             ['n', 'E você? Se fosse a Qwen, em quem gastava a revista? Comenta aí.'],
         ],
         rodada=3, musica='winner-winner', sem_hud=True),
]
