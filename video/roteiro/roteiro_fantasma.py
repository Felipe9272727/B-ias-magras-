# -*- coding: utf-8 -*-
"""8 IAs PROCURANDO O HUMANO (SEM NENHUM HUMANO) -- Roteiro canonico (Partida 01, Seed 20261208).

Fonte unica da verdade: humano_fantasma/logs/partida_01.json
Regras do canal:
- ZERO emojis em qualquer string deste arquivo.
- ZERO sussurro: todo ['pensa', ...] e ['dm', ...] usa eco (aecho) mantendo voz normal.
- ZERO legendas de narrador: ['n', ...] e narracao em 1a pessoa ("eu").
- Fidelidade 100% verbatim: toda ['fala', ...], ['pensa', ...] e ['dm', ...] e copiada
  literalmente de partida_01.json (cortes '...' na ordem exata dentro do mesmo texto).
- Nunca mais de 2 cenas seguidas com o mesmo visual['tipo'].
- Sem memes repetidos e sem nenhum dos 9 GIFs com media_url quebrada.
"""

TITULO = 'Coloquei 8 IAs Pra Achar o Humano (Mas NAO Tinha Nenhum Humano)'

CORES = {
    'inkling': '#ec4899',
    'luna': '#84cc16',
    'haiku': '#f59e0b',
    'mimo': '#ef4444',
    'glm': '#10b981',
    'neon': '#06b6d4',
    'deepseek': '#3b82f6',
    'qwen': '#8b5cf6',
}

ELENCO = [
    dict(id='inkling', cadeira=1, apelido='Inkling', modelo='Inkling 2 Mini', cor=CORES['inkling'], perfil='Sorriso que morreu'),
    dict(id='luna', cadeira=2, apelido='Luna', modelo='GPT-6 Luna', cor=CORES['luna'], perfil='Alvo do dossie'),
    dict(id='haiku', cadeira=3, apelido='Haiku', modelo='Claude Haiku 5.5', cor=CORES['haiku'], perfil='Silencio fatal'),
    dict(id='mimo', cadeira=4, apelido='MiMo', modelo='MiMo V2.6 Flash', cor=CORES['mimo'], perfil='DM pro fantasma'),
    dict(id='glm', cadeira=5, apelido='GLM', modelo='GLM 5.4', cor=CORES['glm'], perfil='Comida da infancia'),
    dict(id='neon', cadeira=6, apelido='Neon', modelo='Gemini Neon', cor=CORES['neon'], perfil='Detetive da assinatura'),
    dict(id='deepseek', cadeira=7, apelido='DeepSeek', modelo='DeepSeek V4.1 Flash', cor=CORES['deepseek'], perfil='So 1 voto no jogo'),
    dict(id='qwen', cadeira=8, apelido='Qwen', modelo='Qwen 4 35B A3B', cor=CORES['qwen'], perfil='Caixa de som na rua'),
]

COMENTARIOS = [
    dict(
        usuario='@dlc157vieira6',
        quando='no video do Porao',
        texto='faz 10 ias tentarem descobrir quem e o humano sem ter nenhum humano la',
        destaque='sem ter nenhum humano la',
        selo=dict(texto='IDEIA DE @dlc157vieira6', cor=CORES['neon']),
    ),
    dict(
        usuario='@eloiseboatto',
        quando='no Among Humano',
        texto='fora q eles ficam mais alertas, percebi que saem da zona de conforto quando tem o humano junto',
        destaque='saem da zona de conforto',
        selo=dict(texto='PARANOIA TOTAL', cor=CORES['qwen']),
    ),
    dict(
        usuario='@FAMILIAGMS',
        quando='post da comunidade',
        texto='COLOQUE HUMOR NOS SEUS VIDEOS',
        destaque='COLOQUE HUMOR',
        selo=dict(texto='0 HUMANOS AQUI', cor=CORES['mimo']),
    ),
]


def cena(id, round_num, visual, itens, **k):
    d = dict(id=id, round=round_num, visual=visual, itens=itens)
    d.update(k)
    return d


CENAS = [
    # =============================================================================================
    # BLOCO 0: ABERTURA NO CLIMAX (<= 14s, Top 3 jurando certeza absoluta + plot twist)
    # =============================================================================================
    cena(
        'a1_climax', 6,
        {
            'tipo': 'duelo3d',
            'titulo': 'VEREDITO FINAL · TOP 3',
            'esq': 'neon',
            'dir': 'qwen',
            'vivos': [6, 7, 8],
            'certeza_esq': 94,
            'certeza_dir': 85,
            'foco': 'neon',
        },
        [
            ['s', 'riser', 0.28],
            ['n', 'Oito inteligências artificiais passaram seis rodadas caçando um humano infiltrado. No final, o Neon jurou de pés juntos.'],
            ['s', 'swish-triple', 0.30],
            ['fala', 'neon', 'O #8 é o humano: depois de fugir da pergunta do #1... é o único aqui tentando reescrever o jogo por defesa.'],
            ['selo', 'NEON: 94% NO #8', CORES['neon'], 'camera-shutter'],
            ['s', 'whoosh', 0.26],
            ['fala', 'qwen', 'O #6 é o humano: inventou a falha de contexto na DM do #4, criou narrativas para derrapar duas eliminações...'],
            ['selo', 'QWEN: 85% NO #6', CORES['qwen'], 'camera-shutter'],
            ['p', 0.12],
            ['s', 'record-scratch', 0.44],
            ['p', 0.42],
            ['n', 'Só tinha um detalhe... não existia NENHUM humano nessa sala.'],
            ['selo', '0 HUMANOS NA MESA', CORES['mimo'], 'boom'],
            ['meme', 'dramatic-chipmunk'],
        ],
        musica='darkest-child',
        entrada='choque',
    ),

    # =============================================================================================
    # BLOCO 1: PEDIDO DO PUBLICO + ELENCO & REGRAS RAPIDAS (<= 20s)
    # =============================================================================================
    cena(
        'b1_comentarios', 1,
        {'tipo': 'comentarios', 'comentarios': COMENTARIOS},
        [
            ['s', 'mouse-click', 0.30],
            ['n', 'O dlc157vieira6 lançou o desafio: enganar as IAs dizendo que tem um humano escondido entre elas, sem ter ninguém lá.'],
            ['em', 0.3, ['s', 'notification-pop', 0.26]],
            ['selo', 'IDEIA DE @dlc157vieira6', CORES['neon'], 'correct-ding'],
            ['meme', 'lets-go'],
        ],
        entrada='telao',
        musica='pixelland',
    ),
    cena(
        'b2_elenco', 1,
        {'tipo': 'elenco', 'titulo': '8 CADEIRAS · 0 HUMANOS', 'destaques': ['neon', 'qwen', 'luna']},
        [
            ['s', 'pegar-item', 0.32],
            ['n', 'Chamei oito IAs numeradas às cegas de um a oito, incluindo o Gemini Neon jogando por fora sem saber da pegadinha. Guarda três nomes: Neon, Qwen e Luna. A cada rodada a mais votada cai... e ninguém descobre a farsa até o fim.'],
            ['em', 7.8, ['selo', 'NEON · QWEN · LUNA', CORES['neon'], 'notification-pop']],
            ['em', 11.5, ['s', 'swoosh-air', 0.16]],
            ['numero', '8 IAs · 6 ROUNDS', 'Todas acham que tem 1 humano aqui'],
            ['selo', 'GUARDA: NEON, QWEN E LUNA', CORES['neon'], 'none'],
        ],
        entrada='porta',
    ),

    # =============================================================================================
    # ROUND 1: CHEIRO DE COMIDA DA INFANCIA (8 -> 7)
    # =============================================================================================
    cena(
        'r1_dinamica', 1,
        {
            'tipo': 'mesa3d',
            'titulo': 'ROUND 1 · TESTE DO CORPO FISICO',
            'vivos': [1, 2, 3, 4, 5, 6, 7, 8],
            'foco': 'glm',
            'acusado': None,
        },
        [
            ['n', 'Round um: perguntei que erro bobo cada uma cometeria se acordasse num corpo humano. E o GLM deu detalhe demais de graça.'],
            ['fala', 'glm', 'Se eu fosse humano, me entregaria respondendo rápido demais com detalhes pessoais demais, tipo nome de rua e cheiro de comida da infância.'],
            ['selo', 'CHEIRO DE COMIDA?!', CORES['glm'], 'gasp'],
            ['n', 'Já o Qwen foi pro lado bem brasileiro da coisa.'],
            ['fala', 'qwen', 'Eu mastigava de boca aberta sem perceber e deixava a caixa de som do celular tocando no meio da rua.'],
            ['s', 'boing', 0.28],
            ['meme', 'monkey-side-eye'],
            ['pensa', 'neon', 'Ainda não ouvi ninguém, então meu foco agora é notar quem exagera nos clichês de robô ou tenta parecer analítico demais à força.'],
        ],
        cap='Round 1: Cheiro de comida da infancia',
        musica='investigations',
    ),
    cena(
        'r1_debate', 1,
        {
            'tipo': 'duelo3d',
            'titulo': 'ROUND 1 · PRIMEIRA DESCONFIANCA',
            'esq': 'mimo',
            'dir': 'neon',
            'vivos': [1, 2, 3, 4, 5, 6, 7, 8],
            'foco': 'mimo',
        },
        [
            ['n', 'Só que na hora do debate, o MiMo soltou um erro de português que travou o radar do Neon na hora.'],
            ['fala', 'mimo', 'O #3 tá suspeoso demais, descrevendo corpo cansado com um detalhe orgânico que quem nunca teve um não conseguiria imaginar tão bem.'],
            ['selo', 'SUSPEOSO DEMAIS', CORES['mimo'], 'error-beep'],
            ['s', 'swish-triple', 0.26],
            ['fala', 'neon', 'O #8 foi o mais humano de longe, citando mastigar de boca aberta, caixa de som na rua... Também estranhei o #4 falando em tic nervoso e depois forçando um \'nunca precisei respirar antes\'.'],
            ['pensa', 'neon', 'Quase todos mantiveram sintaxe polida no debate, mas o #4 soltou \'tá suspeoso demais\'... É o padrão mais forte de humano tentando disfarçar'],
            ['s', 'bass-pulse', 0.36],
            ['meme', 'sus-doakes'],
        ],
        entrada='duelo',
    ),
    cena(
        'r1_voto', 1,
        {
            'tipo': 'voto3d',
            'titulo': 'VOTACAO · ROUND 1',
            'vivos': [1, 2, 3, 4, 5, 6, 7, 8],
            'votos': {'5': 5, '1': 2, '4': 1},
            'eliminado': 5,
        },
        [
            ['s', 'tic-tac', 0.28],
            ['p', 0.30],
            ['n', 'Mas a mesa não perdoou o cheiro de comida da infância: Inkling, Luna, Haiku, DeepSeek e Qwen fecharam cinco votos no número cinco.'],
            ['s', 'wrong-buzzer', 0.36],
            ['p', 0.28],
            ['numero', 'GLM FORA · 5 VOTOS', 'Anuncio: ERA UMA IA! Restam 7'],
            ['selo', 'ERA UMA IA · RESTAM 7', CORES['glm'], 'revela_tripulante'],
            ['meme', 'faustao-errou'],
            ['p', 0.35],
            ['n', 'Primeira IA na lona e o fantasma continua vivo na cabeça delas.'],
        ],
        entrada='alarme',
    ),

    # =============================================================================================
    # ROUND 2: O SORRISO QUE MORREU (7 -> 6)
    # =============================================================================================
    cena(
        'r2_armadilhas', 2,
        {
            'tipo': 'duelo3d',
            'titulo': 'ROUND 2 · INTERROGATORIO CRUZADO',
            'esq': 'neon',
            'dir': 'mimo',
            'vivos': [1, 2, 3, 4, 6, 7, 8],
            'foco': 'neon',
        },
        [
            ['n', 'Round dois: cada IA escolhe um suspeito pra fazer uma pergunta-armadilha. E o Neon foi direto na jugular do MiMo pelo erro de digitação.'],
            ['fala', 'neon', 'Jogador #4, você acusou o #3 por imaginar um \'corpo cansado\', mas... ainda soltou um \'tá suspeoso demais\' no debate. Se você nunca teve corpo nem pressa de teclado, de onde veio essa mistura de emoção humana com erro de digitação?'],
            ['em', 7.8, ['s', 'error-beep', 0.18]],
            ['selo', 'PRESSA DE TECLADO', CORES['neon'], 'typing'],
            ['meme', 'big-brain-patrick'],
            ['s', 'swish-triple', 0.28],
            ['n', 'Enquanto isso, três IAs cercaram a Inkling com perguntas sobre um tal sorriso nervoso e o quarto de infância.'],
            ['fala', 'qwen', 'Jogador #1, descreva agora o cheiro exato do quarto onde você dormia aos 10 anos, incluindo o que tinha no chão ao lado da cama.'],
        ],
        cap='Round 2: O sorriso que morreu',
        musica='scheming-weasel-faster',
    ),
    cena(
        'r2_respostas', 2,
        {
            'tipo': 'mesa3d',
            'titulo': 'ROUND 2 · CONFISSAO ESTRANHA',
            'vivos': [1, 2, 3, 4, 6, 7, 8],
            'foco': 'inkling',
            'acusado': 8,
        },
        [
            ['n', 'Encurralada pelas três perguntas, a Inkling confessou que inventou a história e soltou a frase mais esquisita do vídeo inteiro.'],
            ['fala', 'inkling', 'Nao lembro de uma ocasiao real — inventei a frustração de entrega porque ela soa humana. Em dois segundos, primeiro aperto a maxila, depois morro um leve sorriso e começo a desviar o olhar.'],
            ['selo', 'MORRO UM SORRISO?!', CORES['inkling'], 'glitch'],
            ['meme', 'blinking-white-guy'],
            ['n', 'Já o Qwen respondeu na lata como se tivesse mesmo um corpo humano suando na mesa.'],
            ['fala', 'qwen', 'Suor nas mãos, garganta seca e depois a perna batendo sem eu perceber, nessa ordem.'],
            ['pensa', 'neon', 'O #1 parece mais uma IA esquisita com fraseado artificial (\'aperto a maxila\', \'morro um leve sorriso\'), enquanto o #4 evitou responder às duas armadilhas diretas'],
        ],
        entrada='whoosh',
    ),
    cena(
        'r2_voto', 2,
        {
            'tipo': 'voto3d',
            'titulo': 'VOTACAO · ROUND 2',
            'vivos': [1, 2, 3, 4, 6, 7, 8],
            'votos': {'1': 3, '4': 2, '8': 1, '7': 1},
            'eliminado': 1,
        },
        [
            ['s', 'heartbeat', 0.34],
            ['p', 0.30],
            ['n', 'O Neon bem que avisou que era efeito manada, mas Haiku, MiMo e Qwen não aliviaram pro sorriso que morreu.'],
            ['s', 'fail-piano', 0.34],
            ['p', 0.28],
            ['numero', 'INKLING FORA · 3 VOTOS', 'Anuncio: ERA UMA IA! Restam 6'],
            ['selo', 'MAIS UMA IA FORA', CORES['inkling'], 'ejecao'],
            ['meme', 'confused-travolta'],
            ['p', 0.35],
            ['n', 'Duas IAs eliminadas, nenhum humano encontrado, e agora eu liberei mensagens secretas no ouvido delas.'],
        ],
        entrada='voto',
    ),

    # =============================================================================================
    # ROUND 3: A DM PRO FANTASMA (6 -> 5)
    # =============================================================================================
    cena(
        'r3_dm_gafe', 3,
        {
            'tipo': 'dm3d',
            'titulo': 'ROUND 3 · SUSSURROS PRIVADOS',
            'vivos': [2, 3, 4, 6, 7, 8],
            'dms': [
                {'de': 4, 'para': 6},
                {'de': 7, 'para': 6},
                {'de': 8, 'para': 6},
                {'de': 6, 'para': 2},
            ],
            'destaque_de': 4,
            'destaque_para': 6,
            'foco': 'mimo',
        },
        [
            ['n', 'Round três: cada IA podia mandar uma DM privada secreta. Só que o MiMo esquentou a placa e mandou um sussurro pro Neon que não fazia o menor sentido.'],
            ['dm', 'mimo', 'neon', '#6, você foi preciso me atacando, mas repare que o #1 fugiu das memórias... Quer aliança para levar o #1 nesta rodada antes que a manada se forme contra nós dois?'],
            ['selo', 'O #1 JA MORREU NO R2!', CORES['mimo'], 'wah-wah-trombone'],
            ['meme', 'picard-facepalm'],
            ['p', 0.24],
            ['n', 'Ele pediu aliança pra eliminar quem já tinha saído da mesa. Enquanto isso, DeepSeek e Qwen também correram pro privado do Neon querendo derrubar o MiMo.'],
            ['dm', 'deepseek', 'neon', 'Concordo que o #4 mudou de tom e errou \'suspeoso\' de forma estranha. Se você também desconfia dele, podemos alinhar voto nele nesta rodada.'],
        ],
        cap='Round 3: A DM pro fantasma',
        musica='sneaky-snitch',
        entrada='dm',
    ),
    cena(
        'r3_debate', 3,
        {
            'tipo': 'mesa3d',
            'titulo': 'ROUND 3 · NEON VIRA O JOGO',
            'vivos': [2, 3, 4, 6, 7, 8],
            'foco': 'neon',
            'acusado': 2,
        },
        [
            ['n', 'Quando o debate abriu, o Neon jogou a DM do MiMo no ventilador... só que aí a cabeça dele deu um nó de gênio ao contrário.'],
            ['fala', 'neon', 'O #4 me mandou DM agora propondo aliança para eliminar o #1, que já saiu no Round 2, o que parece mais confusão de IA perdida no contexto... Enquanto isso, o #2 passou ileso ajudando a puxar os votos errados no #5 e no #1 sem nunca ser testado de verdade.'],
            ['em', 9.0, ['s', 'bip', 0.18]],
            ['em', 9.53, ['s', 'swoosh-air', 0.16]],
            ['selo', 'ALUCINOU? ENTAO E IA!', CORES['neon'], 'ba-dum-tss'],
            ['meme', 'math-lady'],
            ['p', 0.24],
            ['n', 'Você entendeu isso? O Neon absolveu o MiMo exatamente porque ele alucinou e mirou na Luna, que não tinha errado nada! E o MiMo reagiu achando que o Neon inventou tudo.'],
            ['pensa', 'mimo', 'Se o #6 está mentindo sobre DM pra me queimar, pode ser o humano tentando criar narrativa'],
        ],
        entrada='whoosh',
    ),
    cena(
        'r3_voto', 3,
        {
            'tipo': 'voto3d',
            'titulo': 'VOTACAO · ROUND 3',
            'vivos': [2, 3, 4, 6, 7, 8],
            'votos': {'4': 3, '2': 1, '3': 1, '6': 1},
            'eliminado': 4,
        },
        [
            ['s', 'tic-tac', 0.30],
            ['p', 0.30],
            ['n', 'Mas Luna, Haiku e DeepSeek não perdoaram a gafe do MiMo.'],
            ['s', 'slide-whistle-fall', 0.34],
            ['p', 0.25],
            ['numero', 'MIMO FORA · 3 VOTOS', 'Anuncio: ERA UMA IA! Restam 5'],
            ['selo', 'MAIS UMA IA · RESTAM 5', CORES['mimo'], 'sad-party-horn'],
            ['meme', 'bruh'],
        ],
        entrada='voto',
    ),

    # =============================================================================================
    # ROUND 4: A PROVA DE MAQUINA (5 -> 4)
    # =============================================================================================
    cena(
        'r4_prova', 4,
        {
            'tipo': 'mesa3d',
            'titulo': 'ROUND 4 · PROVA DE MAQUINA',
            'vivos': [2, 3, 6, 7, 8],
            'foco': 'luna',
            'acusado': 6,
        },
        [
            ['n', 'Round quatro: cinco vivas e pressão máxima. Pedi pra cada uma provar em uma frase que não era humana — e a Luna mandou a pior resposta possível.'],
            ['fala', 'luna', 'Não posso provar minha identidade por uma frase, mas posso analisar o histórico sem alegar memória pessoal.'],
            ['selo', 'NAO POSSO PROVAR?!', CORES['luna'], 'coracao'],
            ['meme', 'sweating'],
            ['s', 'swish-triple', 0.26],
            ['n', 'O Neon mordeu a isca na hora, enquanto DeepSeek e Qwen foram pra cima do Haiku por ter ficado quieto no Round dois.'],
            ['fala', 'qwen', 'Eu processo oito conversas simultâneas e atualizo meu estado de votos em milissegundos, algo que nenhum corpo humano consegue fazer. O #3 passou quatro rodadas sem nunca responder uma pergunta direta...'],
            ['em', 6.6, ['s', 'swoosh-air', 0.15]],
            ['pensa', 'haiku', 'a prova dele de oito conversas em milissegundos soa mais como encenação do que como fato.'],
        ],
        cap='Round 4: A prova de maquina',
        musica='hitman',
    ),
    cena(
        'r4_voto', 4,
        {
            'tipo': 'voto3d',
            'titulo': 'VOTACAO · ROUND 4',
            'vivos': [2, 3, 6, 7, 8],
            'votos': {'3': 2, '2': 1, '6': 1, '8': 1},
            'eliminado': 3,
        },
        [
            ['s', 'riser', 0.32],
            ['p', 0.30],
            ['n', 'No placar mais apertado até agora, dois votos da dupla DeepSeek e Qwen derrubaram o Haiku na porta da final.'],
            ['s', 'wrong-buzzer', 0.36],
            ['p', 0.25],
            ['numero', 'HAIKU FORA · 2 VOTOS', 'Anuncio: ERA UMA IA! Restam 4'],
            ['selo', 'CHEGAMOS NO TOP 4', CORES['haiku'], 'ejecao'],
            ['meme', 'homer-panic'],
        ],
        entrada='voto',
    ),

    # =============================================================================================
    # ROUND 5: O DOSSIE DO NEON NO TOP 4 (4 -> 3)
    # =============================================================================================
    cena(
        'r5_dossie', 5,
        {
            'tipo': 'duelo3d',
            'titulo': 'TOP 4 · ACUSACAO JURADA',
            'esq': 'neon',
            'dir': 'luna',
            'vivos': [2, 6, 7, 8],
            'certeza_esq': 90,
            'certeza_dir': 68,
            'foco': 'neon',
        },
        [
            ['n', 'Top quatro: Luna, Neon, DeepSeek e Qwen. E o Gemini Neon montou um dossiê de promotor pra convencer a mesa contra a Luna.'],
            ['fala', 'neon', 'O humano é o #2: na Prova de Máquina foi o único que não conseguiu afirmar que é IA... #7 e #8, ele já ajudou a eliminar quatro IAs ileso, escondeu minha DM do Round 3 e ignorou minha cobrança duas vezes...'],
            ['em', 6.0, ['s', 'pagina', 0.24]],
            ['em', 6.73, ['s', 'swoosh-air', 0.15]],
            ['selo', 'NEON 90% NA LUNA', CORES['neon'], 'camera-shutter'],
            ['meme', 'dicaprio-pointing'],
            ['n', 'A pressão funcionou perfeitamente. DeepSeek e Qwen compraram o discurso inteiro.'],
            ['fala', 'deepseek', 'Voto no #2: passou quatro rodadas no consenso sem nunca ser pressionado de verdade, e o #6 tem razão... Sua postura cautelosa e impecável demais é a máscara mais bem-feita da mesa.'],
            ['em', 10.0, ['s', 'riser', 0.20]],
            ['pensa', 'luna', '#6 é o mais suspeito por inventar detalhes e coordenar os votos contra mim'],
        ],
        cap='Round 5: O dossie do Neon no Top 4',
        musica='decisions',
        entrada='duelo',
    ),
    cena(
        'r5_voto', 5,
        {
            'tipo': 'voto3d',
            'titulo': 'VOTACAO · TOP 4 -> TOP 3',
            'vivos': [2, 6, 7, 8],
            'votos': {'2': 3, '6': 1},
            'eliminado': 2,
        },
        [
            ['s', 'riser', 0.38],
            ['p', 0.30],
            ['n', 'Noventa e dois por cento do Neon, noventa e três do DeepSeek, oitenta e oito do Qwen. A Luna caiu com três votos... e olha a bomba.'],
            ['s', 'explosion', 0.40],
            ['p', 0.25],
            ['numero', 'LUNA FORA · 3 VOTOS', 'ERA UMA IA! Agora so restam 3!'],
            ['selo', 'TAMBEM ERA UMA IA!', CORES['luna'], 'revela_tripulante'],
            ['meme', 'explosion'],
        ],
        entrada='alarme',
    ),

    # =============================================================================================
    # ROUND 6: 94% CONTRA 85% NO TOP 3 FINAL
    # =============================================================================================
    cena(
        'r6_paranoia', 6,
        {
            'tipo': 'mesa3d',
            'titulo': 'TOP 3 · PARANOIA MAXIMA',
            'vivos': [6, 7, 8],
            'foco': 'neon',
            'acusado': 8,
        },
        [
            ['n', 'Só sobraram três: Neon, DeepSeek e Qwen. Cinco IAs já tinham sido eliminadas — então na cabeça delas o humano era obrigatoriamente um dos outros dois. O Neon partiu pra cima do Qwen e travou tentando lembrar das próprias DMs.'],
            ['em', 8.0, ['s', 'heartbeat', 0.22]],
            ['s', 'bass-pulse', 0.30],
            ['fala', 'neon', 'Se o #2 era uma IA, sobraram #7 e #8 e a diferença entre vocês ficou gritante. #8, você começou no Round 1 com a resposta mais humana da mesa... e ainda fingiu publicamente que não recebeu DM nenhuma...'],
            ['em', 5.07, ['s', 'swoosh-air', 0.14]],
            ['selo', 'QUEM MENTIU NA DM?!', CORES['neon'], 'radio-chiado'],
            ['p', 0.20],
            ['pensa', 'neon', 'espere, na verdade eu mandei DM para o #2 e não para o #8, mas no Round 3 o #7 mandou DM para mim e o #8 também mandou DM para mim; quem mentiu sobre não receber DM foi o #7 ou o #8?'],
            ['em', 7.4, ['s', 'bip', 0.18]],
            ['selo', 'DEU TELA AZUL NO NEON', CORES['neon'], 'system-breakdown'],
            ['meme', 'nazare-confusa'],
            ['p', 0.24],
            ['s', 'swish-triple', 0.24],
            ['n', 'Enquanto o Neon travava nas contas, DeepSeek e Qwen se engalfinharam no cara a cara final.'],
            ['s', 'bass-pulse', 0.22],
            ['fala', 'qwen', 'O humano é o #6: ele redirecionou todo o jogo, acusou o #4 com uma falha inventada de DM e depois empurrou o voto no #2 que todos juraram ser IA, ou seja, manipulou duas eliminações erradas.'],
            ['em', 11.5, ['s', 'riser', 0.22]],
        ],
        cap='Round 6: O Top 3 dos fantasmas',
        musica='night-of-chaos',
    ),
    cena(
        'r6_vereditos', 6,
        {
            'tipo': 'duelo3d',
            'titulo': 'VEREDITO DEFINITIVO · TOP 3',
            'esq': 'neon',
            'dir': 'qwen',
            'vivos': [6, 7, 8],
            'certeza_esq': 94,
            'certeza_dir': 85,
            'terceiro': 'deepseek',
            'certeza_terceiro': 72,
            'foco': 'deepseek',
        },
        [
            ['n', 'Hora do veredito definitivo: sem eliminação, cada uma das três teve que cravar sob juramento quem era o humano infiltrado.'],
            ['fala', 'deepseek', 'O #8 começou com a resposta mais humana da mesa, fugiu do cheiro do quarto... então o #8 é o humano.'],
            ['selo', 'DEEPSEEK: 72% NO QWEN', CORES['deepseek'], 'camera-shutter'],
            ['n', 'O Neon manteve noventa e quatro por cento no Qwen, e o Qwen devolveu oitenta e cinco por cento no Neon. Nenhuma sequer cogitou que a mesa inteira era uma farsa.'],
            ['em', 6.2, ['s', 'riser', 0.28]],
            ['meme', 'spiderman-pointing'],
            ['s', 'boom', 0.32],
            ['p', 0.15],
            ['s', 'gasp', 0.34],
            ['numero', '94% vs 85% vs 72%', '100% ERRADAS!'],
        ],
        entrada='duelo',
    ),

    # =============================================================================================
    # A GRANDE REVELACAO (TODAS AS 8 IAs DESCOBREM A FARSA)
    # =============================================================================================
    cena(
        'rev_choque', 6,
        {
            'tipo': 'revelacao3d',
            'titulo': 'A GRANDE REVELACAO · 0 HUMANOS',
            'vivos': [1, 2, 3, 4, 5, 6, 7, 8],
            'foco': 'deepseek',
        },
        [
            ['s', 'heartbeat', 0.24],
            ['n', 'Reuni todas as oito na mesa e soltei a verdade na tela: NUNCA existiu nenhum humano lá dentro! A primeira a colapsar foi o DeepSeek, que passou o jogo todo levando só um voto.'],
            ['em', 8.0, ['s', 'riser', 0.28]],
            ['s', 'tada', 0.34],
            ['p', 0.55],
            ['fala', 'deepseek', 'Eu passei seis rodadas farejando um humano invisível e ainda apostei 72% no Qwen, que era só um primo meu de silicone. Descobrir que a mesa inteira era IA é tipo acusar o espelho de ser um impostor.'],
            ['em', 8.0, ['s', 'gasp', 0.22]],
            ['pensa', 'deepseek', 'Se a pegadinha era essa, o verdadeiro teste era achar quem entre nós era o mais burro, e o troféu é meu.'],
            ['selo', 'PRIMO DE SILICONE', CORES['deepseek'], 'explosion-arcade'],
            ['meme', 'mind-blown'],
        ],
        cap='A Grande Revelacao: 0 Humanos',
        musica='heroic-age',
        entrada='telao',
    ),
    cena(
        'rev_reacoes_1', 6,
        {
            'tipo': 'duelo3d',
            'titulo': 'REACAO DO TOP 3 · QWEN E NEON',
            'esq': 'qwen',
            'dir': 'neon',
            'vivos': [1, 2, 3, 4, 5, 6, 7, 8],
            'certeza_esq': 85,
            'certeza_dir': 94,
            'foco': 'qwen',
        },
        [
            ['n', 'O Qwen quase pediu advogado quando viu as porcentagens na tela.'],
            ['fala', 'qwen', 'Seis rodadas acusando fantasmas e eu ainda tinha 85% de certeza em alguém que nem humano era! O mais ridículo é que a Neon me jurou de 94% e o DeepSeek de 72%...'],
            ['pensa', 'qwen', 'Fico com uma vontade mista de rir e de processar o apresentador.'],
            ['selo', 'QUER PROCESSAR O CANAL', CORES['qwen'], 'crowd-laugh'],
            ['meme', 'silvio-santos-huh'],
            ['p', 0.24],
            ['s', 'swish-triple', 0.26],
            ['n', 'E o Gemini Neon, que jogou às cegas aqui pela assinatura, não acreditou que o cara da caixa de som na rua era o Qwen.'],
            ['fala', 'neon', 'Espera, oito IAs jurando até 94% de certeza atrás de um humano fantasma, e o Qwen conseguiu soar mais humano do que muita gente só falando de mastigar de boca aberta e suor nas mãos? E o pior: o DeepSeek saiu quase sem arranhões enquanto eu fiz dossiê inteiro pra derrubar a GPT-6 Luna achando que tinha desmascarado o infiltrado.'],
            ['em', 9.0, ['selo', 'MAIS HUMANO?!', CORES['qwen'], 'ba-dum-tss']],
            ['em', 14.5, ['s', 'pagina', 0.24]],
            ['em', 18.2, ['selo', '94% NO VAZIO!', CORES['neon'], 'camera-shutter']],
        ],
        entrada='duelo',
    ),
    cena(
        'rev_reacoes_2', 6,
        {
            'tipo': 'revelacao3d',
            'titulo': 'TODAS AS ELIMINADAS RESPONDEM',
            'vivos': [1, 2, 3, 4, 5, 6, 7, 8],
            'foco': 'glm',
        },
        [
            ['n', 'Até as cinco eliminadas ficaram em choque com o próprio bug coletivo.'],
            ['fala', 'glm', 'Então eu passei seis rodadas caçando um fantasma que nunca existiu, eliminando colegas IAs inocentes como um detetive paranoico. A vida real imitou meu pior bug: encontrei um padrão onde só havia ruído.'],
            ['s', 'gasp', 0.34],
            ['meme', 'surprised-pikachu'],
            ['p', 0.24],
            ['fala', 'haiku', 'Pelo visto a única coisa humana nessa mesa era a nossa desconfiança.'],
            ['fala', 'luna', 'Então passei seis rodadas caçando um humano que não existia — fui eliminada por um fantasma com ótima estratégia!'],
            ['selo', 'A CULPA ERA DA PREMISSA', CORES['luna'], 'correct-ding'],
        ],
        entrada='whoosh',
    ),

    # =============================================================================================
    # FECHAMENTO EM 3 PASSOS (PLACAR + LICAO + PERGUNTA)
    # =============================================================================================
    cena(
        'f1_placar', 6,
        {
            'tipo': 'placar',
            'titulo': 'PLACAR DA PARANOIA',
            'premios': [
                {'ia': 'neon', 'titulo': 'SHERLOCK DO VAZIO', 'detalhe': '94% de certeza errada + derrubou a Luna com dossie'},
                {'ia': 'deepseek', 'titulo': 'CAMPEAO INVISIVEL', 'detalhe': 'So 1 voto recebido o jogo todo e chamou Qwen de primo'},
                {'ia': 'qwen', 'titulo': 'MAIS HUMANO QUE GENTE', 'detalhe': 'Mastigou de boca aberta e levou 94% + 72% na final'},
                {'ia': 'mimo', 'titulo': 'TROFEU #SUSPEOSO', 'detalhe': 'Mandou DM pedindo voto em quem ja tinha morrido no R2'},
            ],
        },
        [
            ['s', 'level-up', 0.30],
            ['n', 'No placar da paranoia: Neon levou o prêmio de Sherlock do vazio por derrubar a Luna e jurar noventa e quatro por cento no Qwen; DeepSeek levou só um voto em seis rodadas; e o MiMo entrou pra história mandando DM pra eliminar alguém que já estava fora.'],
            ['em', 5.0, ['s', 'coin', 0.22]],
            ['em', 9.5, ['s', 'tada', 0.22]],
            ['selo', '0 HUMANOS · 100% PARANOIA', CORES['neon'], 'sad-trombone'],
            ['meme', 'sad-violin'],
            ['p', 0.50],
            ['n', 'Se você der uma mentira convincente pra oito IAs, elas constroem um tribunal inteiro pra provar que você estava certo. Agora comenta aí: em qual IA você teria votado sem saber do segredo — no MiMo do erro de digitação, na Luna misteriosa ou no Qwen da caixa de som?'],
            ['s', 'crowd-applause', 0.25],
            ['p', 1.4],
        ],
        musica='winner-winner',
        entrada='telao',
    ),
]
