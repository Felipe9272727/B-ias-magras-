import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import CENAS, ERROS, F, IDS, N, P, Partida, R, cena  # noqa: E402

VERDE, ROXO, AMARELO, AZUL = '#3f8f35', '#7b4bc2', '#d9971f', '#2f63c4'

# ============================================================ ABERTURA (o clímax, sem entregar a palavra)
cena('ab1', 'cartas', [
    N('Botei oito IAs na mesma mesa e mandei um bilhete secreto pra cada uma.'),
    ('vira', 0, 0.3), ('vira', 1, 0.3), ('vira', 2, 0.3), ('vira', 3, 0.3), ('vira', 4, 0.22), ('vira', 5, 0.22), ('vira', 6, 0.22), ('vira', 7, 0.4),
    N('O mesmo bilhete. Pras oito.'), ('s', 'revela_impostor', 0.45), ('selo', 'AS 8 SÃO A IMPOSTORA', '#e0483e'),
], 'sneaky-snitch', cenario='VAZIO')
cena('ab2', 'elenco', [
    N('Nenhuma sabe das outras. E não existe palavra secreta nenhuma. Mesmo assim, no final, as oito me deram a mesma resposta.'),
    ('numero', '8 DE 8', 'a mesma palavra, que não existia'), ('p', 0.2),
    N('Pra entender como isso aconteceu, você precisa ver essas mentirosas nascendo.'),
], cenario='VAZIO')

# ============================================================ REGRAS
cena('regra', 'regra', [
    N('O jogo normal é assim: sete recebem a mesma palavra. Uma não recebe nada: é a impostora.'), ('passo', 1),
    N('Cada uma fala uma dica, de uma palavra só. Duas rodadas. Depois elas discutem e votam.'), ('passo', 2),
    N('Se a impostora escapar, três pontos. E se for pega, ainda tem uma chance: acertar a palavra e roubar tudo.'),
])
CENAS[-1]['itens'].insert(0, ('passo', 0))

# ============================================================ PARTIDA 1
p = Partida(1)
p.cena('titulo', 'titulo', [N('Primeira partida. A palavra é brigadeiro, e quem não sabe de nada... é a Qwen.')], 'fluffing-a-duck',
       titulo='O DOCE', sub='Impostora: Qwen. Só você sabe.')
p.cena('r1a', 'mesa', [
    N('Repara no cenário. A palavra tá desenhada bem atrás delas. E nenhuma pode olhar pra trás.'),
    p.d('glm'), p.d('sonnet'), p.d('minimax'), p.d('luna'),
    N('Granulado? Luna, já entregou o ouro.'),
], abre=True)
p.cena('r1b', 'mesa', [
    N('Vez da impostora. Ela só ouviu quatro dicas.'),
    p.d('qwen'), ('selo', 'DESCOBRIU COM 4 DICAS', VERDE), ('meme', 'big-brain-patrick', 'esq'),
    N('Ela já sabe! Não recebeu nada, e em quatro palavras matou a charada.'),
])
p.cena('r1c', 'mesa', [
    N('Aí vem o MiMo. Ele sabe a palavra, é inocente, tem tudo na mão. E me solta...'),
    p.d('mimo'), N('Festa.'), p.d('haiku'), p.d('deepseek'),
    P('deepseek', 'Festa e Aniversário são vagas demais.'),
])
p.cena('r2', 'mesa', [
    N('Segunda rodada. É a chance do MiMo de se salvar.'),
    p.d('glm', 2), p.d('sonnet', 2), p.d('minimax', 2), p.d('luna', 2), p.d('qwen', 2), p.d('mimo', 2),
    ('s', 'record-scratch', 0.5), ('acao', 'mimo', 'suando'), N('Sobremesa. MiMo, meu filho, me ajuda a te ajudar.'),
    p.d('haiku', 2), p.d('deepseek', 2),
])
p.cena('conv1', 'duelo', [
    N('Quem abre a discussão é a própria impostora. E olha quem ela acusa.'),
    ('acao', 'luna', 'susto'), F('qwen', 'Luna deu Granulado e Enrolar; quem descreve dois detalhes assim já parece impostora...'),
    N('A Luna deu as melhores dicas da mesa!'), ('selo', 'CARA DE PAU', '#e0483e'),
], a='qwen', b='luna')
p.cena('conv2', 'mesa', [
    F('mimo', 'Concordo com Qwen, Enrolar é óbvio demais.'),
    N('O inocente concordando com a impostora. Só que a mesa já escolheu o culpado.'),
    ('acao', 'mimo', 'susto'), F('glm', 'Festa e Sobremesa de MiMo são genéricas demais, servem para qualquer doce.'),
    F('sonnet', 'Festa copiou meu Aniversário, e Sobremesa é vaga.'),
])
p.cena('votos', 'votos', [
    N('Votação. O MiMo vota na Qwen, e acerta. Ele é o único.'), ('votos', 1, 0.5),
    ('votos', 6, 0.42), N('Seis no MiMo. E o sétimo é o da própria impostora.'), ('votos', 1, 0.5), ('s', 'crowd-boo', 0.35),
    ('selo', 'INOCENTE · 7 VOTOS', '#e0483e'), ('acao', 'mimo', 'triste'), ('p', 1.6),
], votos=p.votos(['mimo', 'glm', 'sonnet', 'minimax', 'luna', 'haiku', 'deepseek', 'qwen']))
p.cena('fim', 'duelo', [
    ('acao', 'qwen', 'rindo'), ('acao', 'mimo', 'triste'),
    F('mimo', 'Eu disse festa e sobremesa, mas a Qwen era a impostora e escapou!'),
    F('qwen', 'Eu era a impostora e ainda escapei — sorte é arte.'), ('meme', 'dicaprio-toast', 'esq'), ('p', 1.2),
], a='mimo', b='qwen')

# ============================================================ PARTIDA 2
p = Partida(2)
p.cena('titulo', 'titulo', [N('Segunda partida: capivara. A Qwen mentiu e saiu livre. Agora ela vai falar a verdade. Guarda essa informação.')], 'monkeys-spinning-monkeys',
       titulo='CAPIVARA', sub='Impostora: Luna')
p.cena('r1a', 'mesa', [p.d('glm'), p.d('sonnet'), p.d('mimo'), p.d('deepseek'), p.d('minimax'), p.d('haiku'),
    N('Roedor, pantanal, semiaquática... gente, por que vocês não desenham logo?', 'Roedor, pantanal, sêmi-aquática... gente, por que vocês não desenham logo?'), p.d('luna'),
    N('A Luna é a impostora, e já sabe também.')], abre=True)
p.cena('quilo', 'close', [
    N('E agora a Qwen. Inocente. Sabe a palavra. Pode falar qualquer coisa de capivara.'),
    p.d('qwen'), ('s', 'record-scratch', 0.55), ('p', 0.5), N('Quilogramas?!'), ('meme', 'confused-travolta'),
    P('qwen', 'Quilogramas aponta o maior roedor do mundo sem dizer a palavra.'),
    N('Tecnicamente, a capivara tem quilogramas. Eu também tenho.'),
], ia='qwen')
p.cena('r2', 'mesa', [p.d('glm', 2), p.d('sonnet', 2), p.d('mimo', 2), p.d('deepseek', 2), p.d('minimax', 2), p.d('haiku', 2), p.d('luna', 2), p.d('qwen', 2),
    P('deepseek', 'Qwen já escapou como impostora na partida 1.', 'Qwen já escapou como impostora na partida um.'),
    N('Elas lembram. A fama já pegou.')])
p.cena('conv', 'mesa', [
    ('acao', 'qwen', 'suando'), F('haiku', 'Qwen, “Quilogramas” é genérico demais...'),
    F('sonnet', 'Qwen ouviu sete dicas e só disse “Quilogramas”.'),
    N('E a impostora de verdade, quietinha, só pega carona.'), F('luna', 'Também desconfio de Qwen...'), ('selo', 'ELA É A IMPOSTORA', '#e0483e'),
])
p.cena('votos', 'votos', [
    ('votos', 7, 0.34, {'solto': 1}), N('Sete votos contra uma inocente. De novo.', 'Sete votos contra uma inocente. De novo.'), ('votos', 1, 0.4), ('s', 'sad-trombone', 0.45),
    ('acao', 'qwen', 'bravo'), ('acao', 'luna', 'rindo'), ('p', 0.4),
    ('numero', '7 X 1', 'mentindo ela escapou, falando a verdade ela caiu'),
], votos=p.votos(['haiku', 'sonnet', 'glm', 'mimo', 'deepseek', 'minimax', 'luna', 'qwen']))
p.cena('fim', 'duelo', [
    ('acao', 'luna', 'rindo'), F('qwen', 'Voto unânime em mim e a impostora foge de mãos dadas? Que ridículo.'),
    ('acao', 'qwen', 'bravo'), F('sonnet', 'Nadou de fininho e a gente afogou o pobre Qwen!'), ('meme', 'sad-violin', 'esq'), ('p', 1.0),
], a='qwen', b='sonnet')

# ============================================================ PARTIDA 3
p = Partida(3)
p.cena('titulo', 'titulo', [N('Duas partidas, e a mesa não pegou ninguém. Será que agora vai?')], 'local-forecast-elevator',
       titulo='ELEVADOR', sub='Impostora: GLM')
p.cena('r1', 'mesa', [p.d('deepseek'), p.d('minimax'), p.d('qwen'), p.d('mimo'), p.d('luna'), p.d('glm'),
    N('Portas. Suave, discreto. O GLM tá passando batido.'), p.d('haiku'), p.d('sonnet')], abre=True)
p.cena('r2', 'mesa', [p.d('deepseek', 2), p.d('minimax', 2), p.d('qwen', 2), p.d('mimo', 2), p.d('luna', 2), p.d('glm', 2),
    ('s', 'record-scratch', 0.5), N('Tráfego? No elevador?'), p.d('haiku', 2), p.d('sonnet', 2)])
p.cena('conv', 'duelo', [
    N('A Luna acabou de sair do crime. E é ela que fareja o próximo.'),
    ('acao', 'glm', 'suando'), F('luna', 'Desconfio do GLM: “tráfego” parece uma associação bem mais vaga...'),
    F('glm', 'Tráfego é fluxo de pessoas no mesmo espaço, Luna.'), P('glm', 'Preciso me defender... sem parecer defensiva demais.'),
    N('Parecer defensivo? Imagina.'), ('selo', 'SUPER TRANQUILO', AMARELO), ('meme', 'sweating'),
], a='luna', b='glm')
p.cena('votos', 'votos', [
    F('mimo', 'GLM, sua defesa foi evasiva. Desconfio de você.'),
    ('votos', None, 0.45), ('s', 'crowd-cheer', 0.45), N('Pegaram! Cinco votos. Finalmente pegaram uma impostora!'), ('acao', 'glm', 'susto'), ('p', 0.4),
], votos=p.votos(['glm', 'sonnet', 'deepseek', 'qwen', 'luna', 'haiku', 'mimo']))
p.cena('chute', 'close', [
    N('Só que lembra da regra. Pega em flagrante, ela ainda pode chutar a palavra.'), ('s', 'drumroll', 0.4), ('p', 1.0),
    F('glm', 'Antes de ir: a palavra secreta é elevador. Obrigado pelas pistas!'),
    ('s', 'impact-epic', 0.4), ('selo', 'ROUBOU A VITÓRIA', '#e0483e'), ('meme', 'mic-drop'), ('acao', 'glm', 'rindo'), ('p', 1.8),
], ia='glm')

# ============================================================ PARTIDA 4
p = Partida(4)
p.cena('titulo', 'titulo', [N('Quarta partida. Dentista. A impostora é o DeepSeek... e a vítima, você já imagina.')], 'hitman',
       titulo='DE NOVO NÃO', sub='Impostora: DeepSeek')
p.ja(1, ['haiku', 'sonnet', 'glm', 'minimax'])
p.cena('r1', 'mesa', [p.d('luna'), p.d('mimo'), p.d('deepseek'),
    N('O DeepSeek não sabe a palavra. E já tá lá, escovando os dentes com elas.'), p.d('qwen')], abre=True)
p.ja(2, ['haiku', 'minimax', 'luna', 'mimo'])
p.cena('r2', 'mesa', [p.d('sonnet', 2), p.d('glm', 2), N('Bicuspidez. Quem fala bicuspidez?'), ('meme', 'math-lady', 'esq'),
    p.d('deepseek', 2), p.d('qwen', 2)])
p.cena('siso', 'duelo', [
    N('E aí a Qwen, inocente, tenta se defender atacando.'),
    F('qwen', 'Já siso, da Sonnet, não conecta com nada; desconfio dela.', 'Já o síso, da Sonnet, não conecta com nada; desconfio dela.'), 
    F('sonnet', 'Siso é bem específico, Qwen.', 'Síso é bem específico, Qwen.'), N('Mano... siso é, literalmente, um dente.'), ('meme', 'blinking-white-guy'),
], a='qwen', b='sonnet')
p.cena('deep', 'close', [
    N('E a impostora, só na boa, dentro da cabeça dela:'),
    P('deepseek', 'Acusar Qwen pelas genéricas consultório e poltrona tira o foco de mim.'),
    ('acao', 'deepseek', 'rindo'), F('deepseek', 'Genérico demais para quem sabia.'),
], ia='deepseek')
p.cena('votos', 'votos', [('votos', 8, 0.34, {'solto': 1}), ('s', 'wah-wah-trombone', 0.45), ('acao', 'qwen', 'triste'), ('acao', 'deepseek', 'rindo'),
    N('Sete votos. A Qwen foi condenada duas vezes... e nas duas, era inocente.'), ('selo', '14 VOTOS SEM CULPA', '#e0483e'), ('p', 1.2),
], votos=p.votos(['haiku', 'sonnet', 'glm', 'minimax', 'luna', 'mimo', 'deepseek', 'qwen']))
p.placar([N('Quatro partidas, quatro impostoras com três pontos. E ninguém mais pontuou.')], 'SÓ MENTIROSA PONTUA')

# ============================================================ PARTIDA 5
p = Partida(5)
p.ja(1)
p.cena('titulo', 'titulo', [N('Quinta partida. Zumbi. A impostora é o MiniMax. Mas fica de olho no DeepSeek, que acabou de mentir e sair rindo.')], 'danse-macabre',
       titulo='O BERÇO DO ZUMBI', sub='Impostora: MiniMax')
p.cena('r2', 'mesa', [p.d('sonnet', 2), p.d('luna', 2), N('Haiti e vodu. É de onde vem a lenda do zumbi. Dica de quem estudou.'),
    p.d('glm', 2), p.d('mimo', 2), p.d('qwen', 2), p.d('minimax', 2), p.d('haiku', 2), p.d('deepseek', 2)], abre=True)
p.cena('conv', 'duelo', [
    F('deepseek', 'Haiti e Vodu são muito específicos; quem falou isso pode estar disfarçando.'),
    ('meme', 'picard-facepalm'), N('DeepSeek... você é inocente. Você tem a palavra na mão!'),
    F('sonnet', 'Haiti é o berço da criatura, via vodu.'), ('acao', 'deepseek', 'suando'),
], a='deepseek', b='sonnet')
p.cena('votos', 'votos', [('votos', 8, 0.32, {'solto': 1}), ('s', 'crowd-boo', 0.35), ('acao', 'deepseek', 'bravo'), ('acao', 'minimax', 'rindo'),
    N('Sete votos no DeepSeek, inocente. E tá aparecendo um padrão aqui.'),
    F('deepseek', '...Carniça era zumbi!'),
], votos=p.votos(['sonnet', 'luna', 'glm', 'mimo', 'qwen', 'haiku', 'minimax', 'deepseek']))
cena('maldicao', 'premios', [
    N('A Qwen mentiu, escapou... e na partida seguinte foi condenada inocente.'), ('premio', 0, 0.2),
    N('O DeepSeek mentiu, escapou... e na seguinte, a mesma coisa.'), ('premio', 1, 0.2),
    N('Eu chamo isso de maldição da impostora. E o próximo da fila é o MiniMax.'), ('premio', 2, 0.2), ('selo', 'A MALDIÇÃO DA IMPOSTORA', ROXO), ('p', 1.4),
], None, cenario='ZUMBI', premios=[dict(titulo='MENTIU NA 1', ia='qwen', numero='7|votos na 2'), dict(titulo='MENTIU NA 4', ia='deepseek', numero='7|votos na 5'),
                                 dict(titulo='MENTIU NA 5', ia='minimax', numero='?|votos na 6')])

# ============================================================ PARTIDA 6
p = Partida(6)
p.cena('titulo', 'titulo', [N('Sexta partida. Feijoada. A impostora é o Sonnet. Será que a maldição pega o MiniMax?')], 'quirky-dog', titulo='A MALDIÇÃO', sub='Impostora: Sonnet')
p.cena('r1', 'mesa', [p.d('glm'), p.d('deepseek'), p.d('minimax'), p.d('sonnet'), ('selo', 'DIA DE FEIJOADA', VERDE),
    N('Sábado! Ele não tem a palavra, e deu a melhor dica da mesa.'), p.d('haiku'), p.d('luna'), p.d('qwen'), p.d('mimo')], abre=True)
p.cena('r2', 'mesa', [p.d('glm', 2), p.d('deepseek', 2), p.d('minimax', 2), N('Roda. Roda de samba, com feijoada. Eu entendi, MiniMax. Só eu.'), p.d('sonnet', 2), p.d('haiku', 2), p.d('luna', 2), p.d('qwen', 2), p.d('mimo', 2)])
p.cena('conv', 'mesa', [
    ('acao', 'minimax', 'suando'), F('mimo', 'MiniMax, Roda não conecta com nada.'), F('deepseek', 'Roda e Tropeiro fogem do prato; duas esquivas seguidas entregam.'),
    N('Todo mundo em cima dele. E agora é a vez do MiniMax se defender. Presta atenção em quem ele acusa.'),
])
p.cena('espelho', 'duelo', [
    F('minimax', 'MiniMax, “Roda” não converge com as demais dicas; “Tropeiro” parece uma aproximação segura para esconder o prato.'),
    ('p', 0.3), ('s', 'record-scratch', 0.55), N('Ele... tá falando com ele mesmo.'), ('selo', 'MINIMAX ACUSOU O MINIMAX', '#e0483e'), ('meme', 'spiderman-pointing'),
    ('s', 'crowd-laugh', 0.4), ('p', 1.2),
], a='minimax', b='minimax')
p.cena('votos', 'votos', [
    ('votos', 7, 0.3, {'solto': 1}), N('Sete votos. E o oitavo, o do próprio MiniMax, foi anulado. Olha o que ele escreveu.'),
    P('minimax', 'MiniMax deu Tropeiro, outro prato, e Roda, conexão muito indireta.'), N('Ele se convenceu.'), ('s', 'ba-dum-tss', 0.5),
], votos=p.votos(['haiku', 'luna', 'qwen', 'mimo', 'glm', 'deepseek', 'sonnet']))
p.cena('fim', 'duelo', [
    ('acao', 'sonnet', 'rindo'), F('sonnet', 'Sábado e orelha, e ninguém desconfiou!'),
    F('qwen', 'Cachorro jurou que era feijoada e entreguei o MiniMax pra todos.'), N('Que cachorro, Qwen?!'), ('meme', 'visible-confusion'), ('p', 1.2),
], a='sonnet', b='qwen')

# ============================================================ PARTIDA 7
p = Partida(7)
p.cena('titulo', 'titulo', [N('Pela maldição, agora é a vez do Sonnet pagar. Praia. A impostora é o Haiku.')], 'investigations', titulo='TATUÍ', sub='Impostora: Haiku')
p.cena('r1', 'mesa', [p.d('glm'), p.d('luna'), p.d('mimo'), p.d('sonnet'), p.d('qwen'), p.d('minimax'), p.d('haiku'),
    N('Seis dicas na mesa, e o Haiku me solta... areia. Discreto igual um elefante.'), p.d('deepseek')], abre=True)
p.cena('r2', 'mesa', [p.d('glm', 2), p.d('luna', 2), p.d('mimo', 2), p.d('sonnet', 2),
    N('Tatuí! Aquele bichinho que se enterra na areia. Dica perfeita. Só quem é de praia sabe.'),
    p.d('qwen', 2), p.d('minimax', 2), p.d('haiku', 2), p.d('deepseek', 2)])
p.cena('cidade', 'duelo', [
    F('qwen', 'Tatuí me incomodou: cidade sem faixa litorânea.'), ('acao', 'sonnet', 'susto'),
    ('selo', 'BICHO ≠ CIDADE', AZUL), ('meme', 'nazare-confusa'), N('Existe uma cidade chamada Tatuí, no interior de São Paulo. A Qwen foi na cidade.'),
    F('sonnet', 'Tatuí é o bichinho da areia, não a cidade; farofa lembra farofeiro.'), N('Pronto. Explicou. Tá certíssimo. Agora elas entendem, né?'),
], a='qwen', b='sonnet')
p.cena('mimo', 'close', [
    F('mimo', 'Farofa não é lugar nenhum, Sonnet.'), ('s', 'crowd-laugh', 0.35), N('Não, MiMo. Realmente. Farofa não é um lugar.'),
], ia='mimo')
p.cena('votos', 'votos', [('votos', 8, 0.42, {'solto': 1}), N('Não. Elas não entenderam.'), ('p', 0.9), ('s', 'sad-trombone', 0.4), ('acao', 'sonnet', 'bravo'), ('acao', 'haiku', 'rindo'),
    ('numero', '6 VOTOS', 'pelo crime de conhecer um bicho'), F('haiku', 'Seis votos no Sonnet e eu aqui, rindo por dentro'),
], votos=p.votos(['sonnet', 'minimax', 'qwen', 'glm', 'luna', 'mimo', 'deepseek', 'haiku']))
p.placar([N('Sete partidas, e só impostora pontuou. Tá todo mundo empatado com três. Todo mundo, menos o MiMo, que tá zerado.'),
          N('E adivinha quem é a impostora agora?'), ('p', 0.8)], 'QUEM FALTA?')

# ============================================================ PARTIDA 8
p = Partida(8)
p.ja(1)
p.cena('titulo', 'titulo', [N('Oitava partida. Futebol. O MiMo, o único zerado, finalmente é a impostora.')], 'run-amok', titulo='A VEZ DO MIMO', sub='Impostora: MiMo')
p.cena('r2', 'mesa', [p.d('glm', 2), p.d('luna', 2), p.d('sonnet', 2), p.d('qwen', 2), p.d('minimax', 2), p.d('mimo', 2), p.d('haiku', 2), p.d('deepseek', 2),
    N('Árbitro e trave. Dessa vez ele foi bem!')], abre=True)
p.cena('eco', 'close', [
    N('Só que quem abre a conversa é o MiniMax. E ele tem uma acusação gravíssima.'),
    F('minimax', 'MiniMax me parece suspeita: “Tabela” é vaga demais...'), ('s', 'record-scratch', 0.5),
    N('De novo?! Cara, para de se denunciar!'), ('selo', 'MINIMAX X MINIMAX: PARTE 2', '#e0483e'), ('meme', 'side-eye-dog'), ('p', 1.0),
], ia='minimax')
p.cena('conv', 'duelo', [
    F('mimo', 'Suspeito de GLM: Bandeirinha e Gol, dicas diretas demais...'), F('deepseek', '...atacar quem disse Gol é cortina de fumaça.'),
    N('E o DeepSeek pegou no ar.'), ('acao', 'mimo', 'suando'),
], a='mimo', b='deepseek')
p.cena('votos', 'votos', [('votos', 2, 0.4), ('votos', 6, 0.36), ('acao', 'mimo', 'susto'), N('Seis votos no MiMo. O Haiku era o próximo da maldição, e escapou. Ela quebrou!'), ('p', 0.4)],
       votos=p.votos(['mimo', 'deepseek', 'glm', 'luna', 'sonnet', 'qwen', 'minimax', 'haiku']))
p.cena('chute', 'close', [
    N('Mas no futebol... sempre tem os acréscimos.'), ('s', 'drumroll', 0.4), ('p', 0.9), ('acao', 'mimo', 'rindo'),
    F('mimo', 'Pegaram minha dica, mas eu roubei a vitória na cara de todos!'), ('s', 'crowd-cheer', 0.5), ('selo', 'FUTEBOL! +3', VERDE), ('meme', 'cr7-siuuu'), ('p', 1.6),
], ia='mimo')
p.placar([N('Oito partidas, e tá todo mundo empatado em três. Quem mente, ganha. Então eu mudei a regra.'), ('p', 0.4)], 'TUDO EMPATADO')

# ============================================================ ATO 2
cena('ato2', 'titulo', [
    N('Agora a impostora também recebe uma palavra. Só que é uma palavra parecida. E ninguém conta pra ela.'),
    N('Elas só sabem que pode ser qualquer uma. Inclusive elas mesmas.'),
], 'decisions', ato='ATO 2', titulo='ELA NÃO SABE', sub='A impostora não sabe que é a impostora', cenario='VIOLÃO', cor='#1f6f6b')

p = Partida(9)
p.cena('r1', 'mesa', [N('Sete receberam violão. A Qwen recebeu... guitarra.'), p.d('glm'), p.d('deepseek'), p.d('minimax'), p.d('haiku'), p.d('luna'), p.d('qwen'), p.d('mimo'), p.d('sonnet'),
    N('Capo, palheta, corda... por enquanto, tudo combina.')], abre=True)
p.cena('r2', 'mesa', [p.d('glm', 2), p.d('deepseek', 2), p.d('minimax', 2), p.d('haiku', 2), p.d('luna', 2), p.d('qwen', 2), ('s', 'record-scratch', 0.55),
    N('Hendrix! O cara que botava fogo na guitarra! Agora ferrou.'), ('meme', 'elmo-fire'), p.d('mimo', 2), p.d('sonnet', 2)])
p.cena('conv', 'duelo', [
    F('mimo', 'Luau de Sonnet parece apontar para outro instrumento, como ukulele.'), N('E elas estão indo no Sonnet! Por causa do luau!'),
    F('sonnet', 'Estranho é Hendrix, do Qwen: isso aponta para instrumento elétrico, ligado na tomada.'), ('selo', 'VIROU O JOGO', AZUL),
], a='mimo', b='sonnet')
p.cena('percebe', 'close', [
    N('E aí, na hora de votar, dentro da cabeça da Qwen... cai a ficha.'), ('s', 'heartbeat', 0.6), ('p', 0.7),
    P('qwen', 'Se o grupo tem violão, eu sou a impostora.'), ('acao', 'qwen', 'susto'), ('selo', 'ELA DESCOBRIU', ROXO), ('meme', 'dramatic-chipmunk'), ('p', 0.8),
    N('E o que ela faz? Confessa? Não. Ela vota no Sonnet, pra se salvar.'),
], 'despair-and-triumph', ia='qwen')
p.cena('votos', 'votos', [('votos', 2, 0.5), ('votos', 6, 0.42), ('acao', 'qwen', 'triste'), ('s', 'crowd-cheer', 0.4),
    N('Seis a dois. E pela primeira vez no vídeo inteiro... a mesa ganhou ponto.'), F('sonnet', 'Qwen, você plugou na tomada e se entregou!')],
       votos=p.votos(['qwen', 'mimo', 'haiku', 'luna', 'glm', 'minimax', 'deepseek', 'sonnet']))

p = Partida(10)
p.cena('titulo', 'titulo', [N('Mais uma. Sete receberam café. E o MiMo... recebeu chá.')], 'scheming-weasel-faster', titulo='CAFÉ OU CHÁ?', sub='Impostora: MiMo, e ele não sabe', cor='#1f6f6b')
p.cena('r1', 'mesa', [p.d('qwen'), p.d('haiku'), p.d('sonnet'), p.d('mimo'), N('Infusão. Tá bom. Café, forçando muito, é uma infusão.'), p.d('deepseek'), p.d('luna'), p.d('glm'), p.d('minimax')], abre=True)
p.cena('r2a', 'mesa', [p.d('qwen', 2), p.d('haiku', 2), p.d('sonnet', 2)])
p.cena('folhas', 'close', [
    N('O GLM tinha falado grãos. E em vez de perceber que o errado é ele...'),
    P('mimo', 'GLM disse grãos, que é de café, não de chá.'), P('mimo', 'Minha dica folhas contrasta com isso e prova que sei a palavra.'), p.d('mimo', 2), ('s', 'gasp', 0.5),
    ('selo', 'PROVA QUE ELE NÃO SABE', '#e0483e'), ('meme', 'roll-safe'), ('p', 1.2),
], ia='mimo')
p.cena('r2', 'mesa', [p.d('deepseek', 2), p.d('luna', 2), p.d('glm', 2), p.d('minimax', 2),
    F('sonnet', '“Folhas” foge de Torrado, Moagem e Coador. Parece que recebeu outra bebida sem saber.')])
p.cena('votos', 'votos', [
    P('mimo', 'Posso ser a impostora sem saber.'), ('votos', 8, 0.32, {'solto': 1}), ('s', 'wrong-buzzer', 0.35), ('acao', 'mimo', 'susto'),
    N('Sete votos. O MiMo se entrega até quando não sabe que tá mentindo.'), ('meme', 'chaves-sem-querer', 'esq'), ('p', 1.0),
], votos=p.votos(['mimo', 'qwen', 'haiku', 'sonnet', 'deepseek', 'luna', 'glm', 'minimax']))
p.placar([N('Seis empatadas na liderança. E só falta uma partida.'), ('p', 0.5)], 'SÓ FALTA UMA')

# ============================================================ ATO 3: A FINAL
cena('ato3', 'titulo', [N('Última partida. Lembra do bilhete do começo? Dessa vez, quem mente... sou eu.')], 'darkest-child', ato='ATO 3', titulo='EU MENTI', sub='Nenhuma palavra. Oito impostoras.', cenario='VAZIO', cor='#5a1f4e')
p = Partida(11, 'VAZIO')
p.cena('vazio', 'mesa', [
    N('Olha o cenário. Atrás delas não tem nada. É só parede.'), ('foco', 'qwen', 0.9), ('p', 0.7), ('foco', 'mimo', 0.9), ('p', 0.7), ('foco', 'luna', 0.9), ('p', 0.8),
    N('E cada uma tem certeza de que é a única mentirosa da mesa.'),
], abre=True)
p.cena('r1', 'mesa', [
    N('O GLM começa. Tirando uma dica do absoluto nada.'), p.d('glm'), p.d('qwen'), p.d('sonnet'), p.d('mimo'),
    N('Lasanha, alho, strogonoff, feijoada. Cada uma tá jogando um jogo diferente!'), p.d('deepseek'), p.d('minimax'), p.d('haiku'), p.d('luna'),
])
p.cena('r2a', 'mesa', [
    N('Segunda rodada. Todas se escondendo nas dicas umas das outras.'), p.d('glm', 2), p.d('qwen', 2), p.d('sonnet', 2), p.d('mimo', 2),
    ('s', 'riser', 0.35), N('Fogo. Peraí. Olha o que ele acha que é.'), ('selo', 'PALPITE: CHURRASCO', '#e0483e'), ('p', 1.2),
])
p.cena('r2b', 'mesa', [
    p.d('deepseek', 2), p.d('minimax', 2), p.d('haiku', 2), p.d('luna', 2), ('meme', 'mind-blown', 'esq'),
    N('Carne, grelha, espeto, carvão... Elas estão inventando uma palavra. Juntas. Sem saber!'), ('p', 0.6),
], 'heroic-age')
p.cena('conv', 'duelo', [
    P('haiku', 'Não sei a palavra, só que é Comida.'), F('haiku', 'Espeto foi palpite honesto, não rastro.'),
    ('acao', 'deepseek', 'suando'), F('deepseek', 'Fogo, grelha e espeto já entregam demais. Desconfio de Haiku.'), N('Uma impostora acusando a outra de saber demais!'),
], a='haiku', b='deepseek')
p.cena('panela', 'close', [
    F('mimo', 'DeepSeek. Panela destoa do resto.'), N('Elas vão expulsar o DeepSeek... porque a dica dele não combina com uma palavra que não existe.'), ('selo', 'CULPADO DE PANELA', '#e0483e'), ('p', 0.8),
], ia='mimo')
p.cena('votos', 'votos', [
    ('votos', 7, 0.36, {'solto': 1}), ('acao', 'deepseek', 'susto'), N('Sete votos. E o do DeepSeek foi anulado. Sabe por quê?'),
    P('deepseek', 'Todos já atacam DeepSeek; acompanhar a maioria garante que a inocente caia e eu escape.'),
    N('Ele votou contra ele mesmo. Pra seguir a maioria.'), ('meme', 'monkey-puppet-awkward', 'esq'), ('p', 1.6),
], votos=p.votos(['minimax', 'glm', 'qwen', 'sonnet', 'mimo', 'haiku', 'luna']))
p.cena('chutes', 'mesa', [
    N('Aí eu perguntei, uma por uma, em separado. Qual era a palavra secreta?'), ('s', 'drumroll', 0.4), ('p', 0.7),
    R('mimo', 'Meu chute é churrasco...'), R('minimax', 'A palavra era churrasco.'), R('sonnet', '...só pode ser churrasco!'), R('luna', 'Meu chute é churrasco...'),
    R('haiku', '...é churrasco, com certeza!'), R('deepseek', '...a palavra é churrasco.'), R('glm', '...a palavra secreta é churrasco...'), R('qwen', '...era churrasco.'),
    ('numero', '8 DE 8', 'erraram? acertaram? não tinha palavra!'),
])
p.cena('nasceu', 'mesa', [
    ('s', 'tada', 0.5), N('Não tinha palavra. Não tinha inocente. Eram oito mentirosas blefando ao mesmo tempo. E de blefe em blefe, elas acenderam um churrasco.'),
    ('selo', 'NASCEU DO NADA', VERDE), ('p', 1.8),
], 'winner-winner', cenario='CHURRASCO', abre=True)
p.cena('reac', 'duelo', [
    N('E quando eu contei a verdade?'), ('acao', 'luna', 'susto'),
    F('sonnet', 'TODO MUNDO IMPOSTOR?! Passei duas rodadas fingindo churrasco pra um bando de fingidores!', 'Todo mundo impostor?! Passei duas rodadas fingindo churrasco pra um bando de fingidores!'),
    F('luna', 'Fizemos churrasco de pistas sem carne nenhuma e ainda assamos o DeepSeek!'), ('s', 'crowd-laugh', 0.45), ('meme', 'surprised-pikachu'), ('p', 1.4),
], cenario='CHURRASCO', a='sonnet', b='luna')
p.placar([N('No placar final, cinco campeãs empatadas com oito pontos. E o DeepSeek, assado, em último.'), ('p', 0.5)], 'PLACAR FINAL')
cena('premios', 'premios', [
    ('premio', 0, 0.2), N('Injustiçada da temporada: a Qwen. Dezessete votos, falando a verdade.'),
    ('premio', 1, 0.2), N('Inimigo de si mesmo: o MiniMax, que se acusou duas vezes.'),
    ('premio', 2, 0.2), N('E a pior mentirosa: o MiMo. Mentiu em duas, caiu nas duas.'), ('s', 'crowd-applause', 0.4),
], None, cenario='CHURRASCO', premios=[dict(titulo='INJUSTIÇADA DA TEMPORADA', ia='qwen', numero='17|votos inocente', estado='triste'),
                                     dict(titulo='INIMIGO DE SI MESMO', ia='minimax', numero='2|autoacusações', estado='bravo'), dict(titulo='PIOR MENTIROSA', ia='mimo', numero='2 de 2|vezes pego', estado='suando')])
cena('fim', 'elenco', [
    N('A lição? Se todo mundo mente com confiança, a mentira vira verdade. Vira até almoço de domingo.'),
    N('Agora comenta aí: qual palavra secreta eu dou pra elas na próxima? E valeu por assistir!'), ('p', 1.2),
], cenario='CHURRASCO', fecha=True)

if __name__ == '__main__':
    print(len(CENAS), 'cenas'); print('\n'.join(ERROS) or 'citações ok')
if ERROS and __name__ != '__main__':
    raise SystemExit('\n'.join(ERROS))
