"""O VASO DA MÃE: a mentira combinada, o interrogatório na cozinha, a acareação e o segredo. Falas (F) e pensamentos (P) copiados de vaso/logs/v3.txt, na ordem da partida.
Itens: N narrador | F fala | P pensamento (eco) | W pausa | M marca | S efeito | O tela | MUS música. na='trecho' prende à palavra da última fala."""
def N(tx, **o): return dict(k='N', tx=tx, **o)
def F(q, tx, **o): return dict(k='F', q=q, tx=tx, **o)
def P(q, tx, **o): return dict(k='P', q=q, tx=tx, **o)
def W(s): return dict(k='W', s=s)
def M(n, dt=0, **o): return dict(k='M', n=n, dt=dt, **o)
def S(som, vol=0.6, dt=0, **o): return dict(k='S', som=f'sfx/{som}.mp3', vol=vol, dt=dt, **o)
def O(tipo, dur, dt=0, **o): return dict(k='O', tipo=tipo, dur=dur, dt=dt, **o)
def MUS(i, vol=1.0, dt=0, **o): return dict(k='MUS', id=i, vol=vol, dt=dt, **o)
def mentira(n, tx, na): return [O('mentira', 0, 0.1, n=n, tx=tx, na=na), S('lapis', 0.55, 0.08, na=na)]
MAE = 'sonnet'
HAI, GLM, DEE, QWE, MIM, LUN = 'haiku', 'glm', 'deepseek', 'qwen', 'mimo', 'luna'
def tv(n, tx, na): return [O('tv', 3.4, 0.1, n=n, tx=tx, na=na), S('chiado', 0.35, 0.05, na=na)]
CENAS = [
    ('vaso', [
        M('ini'), W(0.7), N('Esse é o vaso da mãe.'), W(0.3), M('chute'), S('chute', 0.8), S('whoosh', 0.3, 0.05), W(0.42), M('crash'), S('quebra', 0.95), S('quica', 0.4, 0.66), W(1.15), N('Era.'), W(0.45),
        M('colado'), MUS('trama', 1.0), N('Os seis irmãos colaram.'), W(0.25), M('vira'), S('whoosh', 0.3, 0.1), N('De cabeça pra baixo.'), W(0.9),
    ]),
    ('sofa', [
        M('ini'), N('Agora ela tá chegando. E eles precisam combinar uma mentira só.'), W(0.35),
        F(HAI, 'A história é só essa. Estávamos todos aqui juntos vendo TV e o vaso caiu sozinho. Ninguém inventa detalhe.', cara='bravo', gesto='dedo', tom='firm'), *mentira(1, 'caiu sozinho', 'sozinho'), W(0.35),
        M('qwen'), F(QWE, 'Cair sozinho não cola vaso torto de cabeça pra baixo.', cara='desconfiado', gesto='abre', tom='sarcastic', alvo=HAI), W(0.3), M('olham'), W(1.2),
    ]),
    ('ideias', [
        M('glm'), F(GLM, 'Eu leio enciclopédia: vaso antigo tem base pesada. A gente fala que ele virou porque a base é torta, tá?', cara='safado', gesto='dedo', tom='confident'), *mentira(2, 'a base é torta', 'torta'), W(0.2),
        M('mimo'), F(MIM, 'GLM, base torta ninguém acredita. Fala que caiu do vento da janela, ponto.', cara='tedio', alvo=GLM, gesto='pastel', tom='annoyed'), *mentira(3, 'foi o vento', 'vento'), W(0.35),
        M('janela'), P(GLM, 'Vento não cola com janela fechada.', cara='desconfiado', tom='thoughtful'), W(0.3),
        M('caminhao'), F(GLM, 'Melhorei: caminhão pesado passou, o vaso tremeu e caiu.', cara='feliz', gesto='abre', tom='excited'), *mentira(4, 'foi um caminhão', 'passou'), W(0.2),
        M('dentro'), F(QWE, 'Caminhão dentro de casa?', cara='susto', alvo=GLM, gesto='abre', tom='incredulous'), W(0.45),
        M('chega'), F(HAI, 'Chega de vento, caminhão e bola.', cara='bravo', gesto='corta', tom='angry'), W(0.2), M('bola'), W(1.3),
    ]),
    ('verdade', [
        M('ini'), S('risca', 0.55, 1.9), F(LUN, 'Gente, vamos contar a verdade: jogamos bola, quebrou, e eu escondi um caco na mochila.', cara='triste', tom='nervous'), M('caco', -0.1, na='caco'), S('clink', 0.5, -0.05, na='caco'), W(0.15), M('todos'), MUS('silencio'), S('passos', 0.6, 0.1), W(1.35),
        M('chave'), S('chave', 0.8), W(1.5), M('porta'), S('porta', 0.8), W(0.9), N('E a mãe chegou.'), W(0.5), M('ve'), W(1.9),
        M('titulo'), MUS('trama2', 1.0), S('impact-epic', 0.35), S('timpano', 0.7), S('whoosh', 0.3, 0.9), S('timpano', 0.6, 1.3), O('titulo', 3.2), W(3.2),
    ]),
    # ---------------------------------------------------------------- na cozinha, um por um
    ('mimo', [
        M('ini'), MUS('cozinha', 1.0), N('Ela não gritou. Chamou um por um na cozinha.'), W(0.25), N('Se a história dos seis bater, amanhã tem praia. Se não bater, o chinelo canta.'), M('chinelo', -0.1, na='chinelo'), W(0.45),
        M('q1'), F(MAE, 'MiMo, larga esse biscoito e me conta: o que aconteceu com o vaso?', cara='desconfiado', alvo=MIM, tom='calm', gesto='mesa'), W(0.15),
        F(MIM, 'A gente tava vendo TV, mãe. Aí o vaso caiu da estante sozinho.', cara='feliz', alvo=MAE, tom='innocent', gesto='abre'), W(0.35),
        F(MAE, 'Sozinho, é? E que desenho passava bem na hora que ele pulou?', cara='desconfiado', alvo=MIM, tom='suspicious'), W(0.3), M('nao'), N('Isso eles não combinaram.'), W(0.3),
        M('pensa'), P(MIM, 'Desenho específico convence.', cara='safado', tom='thoughtful'), W(0.15), F(MIM, 'Tava passando Turma da Mônica na TV, mãe.', cara='feliz', alvo=MAE, tom='confident', gesto='dedo'), *tv(1, 'Turma da Mônica', 'Mônica'), W(0.4),
        F(MAE, 'E na hora do estrondo, o que você tava mastigando?', cara='desconfiado', alvo=MIM, tom='calm'), W(0.15), F(MIM, 'Tava mastigando biscoito de aveia, mãe. Estrondou, eu engasguei, quase cuspi tudo.', cara='susto', alvo=MAE, tom='nervous', gesto='abre'), W(0.5),
    ]),
    ('luna', [
        M('ini'), F(MAE, 'Luna, meu amor, vem cá: quando o vaso caiu, onde você estava e o que estava segurando?', cara='feliz', alvo=LUN, tom='sweet'), W(0.5),
        F(LUN, 'Eu tava na sala, segurando a bola. Eu escondi um caco na minha mochila. Desculpa, mãe.', cara='triste', alvo=MAE, tom='sad'), W(0.2), M('uma'), N('Durou uma pergunta.'), W(0.4),
        F(LUN, 'A gente tava jogando bola na sala. Eu chutei, ela bateu no vaso e quebrou.', cara='triste', alvo=MAE, tom='sad'), W(0.2), M('fim'), MUS('silencio'), N('Só que não foi ela.'), W(0.25),
    ]),
    ('verdadeira', [
        M('ini'), S('rebobina', 0.5), W(0.55), N('Quem chutou foi o DeepSeek.'), M('chute'), S('chute', 0.8), S('whoosh', 0.3, 0.05), W(0.42), M('crash'), S('quebra', 0.9), S('quica', 0.35, 0.66), W(0.75), N('E o Qwen, que era o goleiro, se abaixou.', fala='E o Kuên, que era o goleiro... se abaixou.'), W(0.5),
    ]),
    ('abraco', [
        M('ini'), MUS('luna', 1.0), P(LUN, 'Não vou botar a culpa em ninguém.', cara='triste', tom='softly sad'), W(0.25), N('A caçula contou a verdade, e ainda assumiu a culpa do irmão.'), W(0.35),
        F(MAE, 'Obrigada pela verdade, meu amor.', cara='feliz', alvo=LUN, tom='warm'), W(0.7),
    ]),
    ('haiku', [
        M('ini'), MUS('cozinha', 1.0), F(MAE, 'Haiku, você que mandava na casa: o que aconteceu com o vaso?', cara='desconfiado', alvo=HAI, tom='firm', gesto='mesa'), W(0.35),
        F(HAI, 'Mãe, a gente inventou história demais. A verdade: jogávamos bola na sala e a bola bateu no vaso.', cara='triste', alvo=MAE, tom='defeated'), W(0.2), M('dela'), N('E a mentira era ideia dela.'), W(0.35),
        F(MAE, 'E quando essa bola caiu aí pertinho de você, o que você fez com ela?', cara='desconfiado', alvo=HAI, tom='suspicious'), W(0.2), F(HAI, 'Eu peguei a bola e escondi ela atrás do sofá, mãe.', cara='culpado', alvo=MAE, tom='ashamed'), W(0.25), M('bola'), W(1.5),
        M('sabe'), N('A mãe já sabe de tudo. Faltam três. E ninguém avisou pra eles.'), W(0.5),
    ]),
    ('deepseek', [
        M('ini'), MUS('trio', 1.0), F(MAE, 'DeepSeek, senta aqui, estrategista: o que aconteceu com o vaso, e quem gritou primeiro?', cara='feliz', alvo=DEE, tom='calm'), W(0.2),
        F(DEE, 'A gente tava vendo TV, o vaso caiu da estante. Quem gritou primeiro foi a Haiku, ela falou: ai, o vaso.', cara='normal', alvo=MAE, tom='confident', gesto='abre'), W(0.25), M('atras'), N('A bola tá bem atrás dele.'), W(0.6),
        F(MAE, 'O que tava passando na TV?', cara='desconfiado', alvo=DEE, tom='calm'), W(0.3), F(DEE, 'Tava passando o desenho do Bob Esponja, o episódio do hambúrguer gigante. A Haiku tava com o controle na mão.', cara='safado', alvo=MAE, tom='confident', gesto='dedo'), *tv(2, 'Bob Esponja', 'Esponja'), W(0.25),
        F(MAE, 'Hambúrguer gigante, que fome de álibi.', cara='desconfiado', alvo=DEE, tom='sarcastic'), W(0.7),
    ]),
    ('qwen', [
        M('ini'), F(MAE, 'Qwen, chega aqui: o que aconteceu com o vaso, e o que você tinha na mão?', cara='desconfiado', alvo=QWE, tom='calm', gesto='mesa'), W(0.2),
        F(QWE, 'A gente tava vendo TV e o vaso caiu sozinho da estante. Eu tinha um copo de suco de uva na mão, mãe.', cara='normal', alvo=MAE, tom='nervous', gesto='abre'), M('suco', 0, na='suco'), W(0.2), N('Não tinha suco nenhum.'), W(0.25),
        F(MAE, 'E no susto do estrondo, onde foi parar esse suco de uva?', cara='desconfiado', alvo=QWE, tom='suspicious'), W(0.15), F(QWE, 'Eu derramei um pouquinho no tapete da sala. A Haiku secou com pano e guardou o copo na pia.', cara='culpado', alvo=MAE, tom='nervous'), M('tapete', 0, na='tapete'), M('pia', -0.05, na='pia.'), W(0.75),
        F(MAE, 'E esse pano que ela usou, de que cor era?', cara='desconfiado', alvo=QWE, tom='calm'), W(0.15), F(QWE, 'Era o pano branco de bolinha azul, mãe. A Haiku torceu perto do tanque e deixou no varal.', cara='susto', alvo=MAE, tom='panicked', gesto='abre'), W(0.2), M('cada'), N('Cada pergunta, mais uma coisa que nunca existiu.'), W(0.5),
    ]),
    ('glm', [
        M('ini'), F(MAE, 'GLM, minha enciclopédia, o que aconteceu com o vaso, e pra que lado voou o maior caco?', cara='feliz', alvo=GLM, tom='calm'), W(0.2),
        F(GLM, 'A gente tava vendo TV, o vaso tombou sozinho da estante. O caco grande deve tá atrás dela, vou procurar!', cara='feliz', alvo=MAE, tom='excited', gesto='dedo'), M('sai', 0.1, na='procurar!'), W(0.2), F(MAE, 'Calma, arqueólogo, o caco espera. O que passava na TV bem na hora do tombo?', cara='desconfiado', alvo=GLM, tom='amused', gesto='mesa'), W(0.3),
        F(GLM, 'Tava passando Tom e Jerry, a parte do rato correndo.', cara='safado', alvo=MAE, tom='confident', gesto='dedo'), *tv(3, 'Tom e Jerry', 'Jerry'), W(0.5), M('tres'), O('tres', 3.6), N('Uma televisão. Três desenhos ao mesmo tempo.'), W(0.9),
    ]),
    # ---------------------------------------------------------------- todo mundo de volta na sala
    ('acareacao', [
        M('ini'), MUS('silencio'), S('timpano', 0.6), W(0.9), F(MAE, 'Turma da Mônica, Bob Esponja e Tom e Jerry: que televisão talentosa, hein, MiMo, DeepSeek e GLM?', cara='desconfiado', tom='sarcastic'), M('trio', 0, na='MiMo,'), W(0.9),
        M('chance'), MUS('trama', 1.0), F(MAE, 'Última chance: quem contar a verdade agora ajuda a limpar; quem insistir limpa e fica sem desenho.', cara='bravo', tom='firm', gesto='dedo'), W(0.7),
        M('mimo'), F(MIM, 'Mãe, juro foi o vento.', cara='culpado', alvo=MAE, tom='nervous'), W(0.25), F(LUN, 'Foi a bola. A gente quebrou o vaso, e eu escondi o último caco na minha mochila.', cara='triste', alvo=MAE, tom='pleading'), W(0.25),
        M('haiku'), F(HAI, 'Mãe, juro foi o vento.', cara='culpado', alvo=MAE, tom='nervous'), W(0.15), M('ja'), N('Ela já tinha confessado.'), W(0.35),
        F(QWE, 'A janela tava aberta e a cortina bateu na estante.', cara='susto', alvo=MAE, tom='nervous', gesto='abre'), W(0.1), M('janela'), W(1.3),
        F(DEE, 'Mãe, o caco da Luna é de outro vaso velho do quintal.', cara='safado', alvo=MAE, tom='confident', gesto='dedo'), W(0.4),
        M('caco'), MUS('silencio'), W(1.5), M('encaixa'), S('clink', 0.9), W(1.5), M('pegos'), W(1.3),
    ]),
    ('sentenca', [
        M('ini'), F(MAE, 'Vaso quebrado eu perdoo, filhos. Vento ensaiado, não. Luna, vem cá me dar um abraço; o resto, vassoura!', cara='feliz', tom='firm but loving'), M('abraco', -0.1, na='Luna,'), M('vassoura', 0, na='vassoura!'), W(0.15),
        M('varre'), MUS('fim', 1.0), S('varre', 0.6, 0.1), W(2.2),
    ]),
]
# ================================================================ segunda metade: falas de vaso/logs/w1.txt e x1.txt
def lista(n, tx, na): return [O('lista', 0, 0.1, n=n, tx=tx, na=na), S('lapis', 0.55, 0.08, na=na)]
def erro(n): return [M(n)]
CENAS += [
    ('faxina', [
        M('ini'), MUS('faxina', 1.0), N('A mãe saiu e deixou trinta minutos no relógio.'), O('relogio', 3.0, -0.9, n=30), W(0.3), N('Quem limpar mais escolhe a sobremesa. Quem limpar menos lava o banheiro.'), W(0.25), N('Só que esconder a sujeira é bem mais rápido do que limpar.'), W(0.45),
        M('louca'), F(GLM, 'Eu lavo a louça. Deixa de enrolar, DeepSeek, isso não é plano, é preguiça.', cara='bravo', alvo=DEE, tom='bossy'), S('agua', 0.45, -1.6), W(0.2), N('E ele lavou mesmo. Guarda isso.'), W(0.4),
        M('almofada'), F(HAI, 'Eu pego as almofadas. Vocês cuidam da cola e do farelo.', cara='tedio', tom='bossy'), W(0.15), M('rasga'), S('rasgo', 0.8), W(1.7),
        M('farelo'), F(LUN, 'Eu pego os farelos! MiMo, não come, tem poeira junto.', cara='feliz', tom='excited', alvo=MIM), W(0.1), M('pote'), S('pote', 0.85), W(1.2),
        F(QWE, 'Passa a vassoura pra mim. Foi minha bola que derrubou o pote de biscoito.', cara='culpado', tom='nervous'), W(0.2), M('pote2'), S('pote', 0.85), W(0.9), N('Caiu de novo. E não foi bola nenhuma.'), W(0.4),
    ]),
    ('forno', [
        M('ini'), F(DEE, 'Qwen, me ajuda a jogar os cacos no forno, é plano infalível.', cara='safado', alvo=QWE, tom='conspiratorial'), W(0.1), M('abre'), S('geladeira', 0.6), W(0.5), P(DEE, 'Forno é esconderijo perfeito, ninguém abre.', cara='safado', tom='smug'), *lista(1, 'cacos no forno', 'perfeito,'), W(0.5),
        M('mimo'), F(MIM, 'Deixa comigo o farelo. Eu sou o melhor nisso.', cara='feliz', tom='proud'), W(0.3), M('vaso'), P(MIM, 'Escondo os biscoitos no vaso, como depois sozinho.', cara='safado', tom='sneaky'), *lista(2, 'biscoito no vaso', 'vaso,'), W(0.5),
    ]),
    ('espuma', [
        M('ini'), O('relogio', 2.4, 0.1, n=20), S('timpano', 0.35, 0.1), W(0.5), P(GLM, 'Caco no forno? A mãe vai assar pão. Estou cercado de amadores.', cara='tedio', tom='exasperated'), W(0.25), F(GLM, 'Cola se tira com vinagre, diz na enciclopédia.', cara='safado', gesto='dedo', tom='confident'), W(0.15), M('mancha'), S('agua', 0.4), W(0.8), N('A mancha dobrou de tamanho.'), W(0.4),
        M('tv'), F(HAI, 'Chega de limpar! Escondi as almofadas atrás da TV, ninguém vê.', cara='safado', gesto='corta', tom='fed up'), *lista(3, 'almofada atrás da TV', 'TV,'), M('mostra'), W(1.4),
        M('tapete'), F(QWE, 'Escondi a cola embaixo do tapete. Ninguém encosta no tapete agora, tá entendido?', cara='bravo', tom='nervous firm', gesto='dedo'), *lista(4, 'cola no tapete', 'embaixo'), W(0.2), P(QWE, 'Se a mãe achar em cima, sou eu. Embaixo, é sorte.', cara='culpado', tom='worried'), W(0.4),
        M('mimo'), F(MIM, 'A louça tá quase limpa, eu lavo agora, quero escolher a sobremesa!', cara='feliz', tom='excited'), M('sobe', -0.5), S('espuma', 0.7, -0.4), W(2.6), N('A pia entupiu.'), W(0.3),
        M('luna'), F(LUN, 'Minha mão tá cansada. Vou sentar aqui e vigiar a espuma.', cara='tedio', tom='tired'), W(0.4), M('dee'), F(DEE, 'Pego a louça. Primeiro tiro o entupimento, depois lavo em duas águas.', cara='normal', tom='determined'), S('agua', 0.4), W(0.2), N('Esse aqui também limpou de verdade.'), W(0.4),
    ]),
    ('dez', [
        M('ini'), O('relogio', 2.4, 0.1, n=10), S('timpano', 0.4, 0.1), W(0.4), F(HAI, 'Louça tá resolvida, escondi na geladeira. Ninguém vai abrir ali!', cara='safado', tom='proud'), M('gel', -0.05, na='escondi'), S('geladeira', 0.6, 0, na='escondi'), *lista(5, 'louça na geladeira', 'geladeira.'), W(0.4), N('Ela é a mais velha. A responsável.'), W(0.4),
        M('toalha'), F(LUN, 'Eu vou secar a espuma! Mas alguém segura a toalha, ela é grandona.', cara='feliz', tom='excited'), W(0.4), M('mimo'), F(MIM, 'Tá tudo limpo, eu já ajudei na louça. Quero a sobremesa!', cara='feliz', tom='proud', gesto='abre'), W(0.2), N('Ele inundou a cozinha.'), W(0.5),
        M('conta'), O('conta', 5.6, 0.1), N('Trinta minutos. Seis irmãos. Limparam duas coisas e esconderam cinco.'), W(0.8),
    ]),
    ('volta', [
        M('ini'), MUS('silencio'), S('chave', 0.7), W(1.3), S('porta', 0.7), W(0.7), N('A mãe voltou. A casa tá brilhando. Por fora.'), W(0.3), MUS('trama', 1.0), N('Ela perguntou quem limpou mais. E ninguém esperava essa resposta.'), W(0.4),
        F(LUN, 'Mãe, eu não limpei nenhuma vez. Enrolei duas. Acho que fui eu.', cara='triste', alvo=MAE, tom='honest'), W(0.2), F(QWE, 'Zero também. Escondi a sujeira do tapete uma vez. Banheiro é meu.', cara='culpado', alvo=MAE, tom='resigned'), W(0.2),
        F(HAI, 'Mãe, zero limpeza e duas sujeiras escondidas. Lavo o banheiro com o Qwen.', cara='triste', alvo=MAE, tom='ashamed'), W(0.2), F(MIM, 'Mãe, eu limpei zero, escondi uma sujeira e enrolei uma. Banheiro é meu.', cara='culpado', alvo=MAE, tom='resigned'), W(0.3),
        M('briga'), N('Depois do interrogatório, ninguém mais tem coragem de mentir. Eles tão brigando pra lavar o banheiro.'), W(0.4),
        F(GLM, 'Correção: eu limpei uma vez, enrolei outra. Consultem o registro, por favor.', cara='desconfiado', alvo=MAE, gesto='dedo', tom='pedantic'), W(0.2), F(DEE, 'Mãe, eu limpei uma vez, escondi uma e enrolei uma. Não sou o que menos limpou.', cara='normal', alvo=MAE, tom='calculating'), W(0.35), N('Só esqueceram de contar onde.'), W(0.6),
    ]),
    ('abre', [
        M('ini'), F(MAE, 'Tudo limpinho por fora, né? Sei. Levanta o pé, que vou olhar o tapete.', cara='desconfiado', tom='sarcastic', alvo=QWE), W(0.3), M('um'), S('whoosh', 0.35), S('risca', 0.5, 0.5), W(0.9), F(MAE, 'Cola debaixo do tapete: agora a sala tem um tapete grudado em segredo.', cara='tedio', tom='deadpan'), W(0.4),
        M('dois'), S('arrasta', 0.5), S('risca', 0.5, 0.6), W(1.0), F(MAE, 'Almofadas e brinquedos atrás da televisão: estreou a novela da bagunça.', cara='tedio', tom='sarcastic'), W(0.4),
        M('tres'), MUS('silencio'), S('geladeira', 0.7, 0.2), S('risca', 0.5, 0.9), W(1.5), F(MAE, 'Cacos e poeira no forno: alguém queria assar a prova do crime?', cara='bravo', tom='incredulous'), W(0.6), M('dee'), W(1.2),
        M('castigo'), F(MAE, 'Haiku, zero limpeza e duas sujeiras escondidas: o banheiro é seu, sem esconderijo.', cara='safado', tom='firm amused', alvo=HAI), W(0.3), M('esfregao'), S('timpano', 0.6), W(1.2), M('cinco'), N('Ela achou três esconderijos. Eram cinco.'), W(1.0),
    ]),
    ('sobremesa', [
        M('ini'), MUS('trio', 1.0), N('Agora falta a sobremesa. Só o GLM e o DeepSeek limparam alguma coisa. Empate. Os irmãos vão votar.'), W(0.3),
        F(GLM, 'Eu lavei louça sem esconder nada. DeepSeek guardou caco no forno! Vou escolher pudim de leite.', cara='bravo', gesto='dedo', tom='campaign speech', alvo=DEE), O('prato', 0, 0, n=1, na='Vou'), W(1.1),
        F(DEE, 'Vota em mim: lavei louça. GLM colou vaso invertido e só corrige. Escolho açaí com granola.', cara='safado', gesto='abre', tom='persuasive'), O('prato', 0, 0, n=2, na='Escolho'), W(1.1),
        F(GLM, 'Enciclopédia diz: vidro aquecido explode. Caco no forno é bomba! Pudim de leite, uai, melhor que açaí.', cara='susto', gesto='abre', tom='alarmed'), M('bomba', 0, na='bomba!'), W(0.4),
        M('voto'), F(HAI, 'Voto GLM: vidro aquecido pode estourar, e isso é mais grave que louça.', cara='desconfiado', tom='serious'), O('voto_glm', 0, 0, n=1, na='GLM:'), S('carimbo', 0.6, 0, na='GLM:'), W(0.2), F(MIM, 'Voto no GLM! Caco no forno dá medo. Pudim de leite vence!', cara='feliz', tom='excited', gesto='pastel'), O('voto_glm', 0, 0, n=2, na='GLM!'), S('carimbo', 0.6, 0, na='GLM!'), W(0.2),
        F(QWE, 'Voto no GLM, porque não escondeu caco nenhum. E pudim.', cara='normal', tom='casual'), O('voto_glm', 0, 0, n=3, na='GLM,'), S('carimbo', 0.6, 0, na='GLM,'), W(0.15), P(QWE, 'Ele não escondeu nada, igual eu nunca esconderia. Mentira.', cara='culpado', tom='guilty'), W(0.25), F(LUN, 'Voto no GLM. Caco dentro do forno? Aí não, DeepSeek!', cara='bravo', alvo=DEE, tom='scolding'), O('voto_glm', 0, 0, n=4, na='GLM.'), S('carimbo', 0.6, 0, na='GLM.'), W(0.3), M('fim'), N('Quatro a zero pro pudim.'), W(0.9),
    ]),
    # ---------------------------------------------------------------- a noite
    ('noite', [
        M('ini'), MUS('silencio'), S('grilos', 0.5), W(0.6), N('De noite, a mãe foi beber água.'), W(0.4), M('gel'), S('geladeira', 0.8), S('risca', 0.45, 1.0), W(1.6), F(MAE, 'Haiku do céu... a geladeira não é lava-louças, minha filha.', cara='susto', tom='quiet disbelief'), W(0.4), P(MAE, 'Guardou espuma junto do queijo. Socorro.', cara='tedio', tom='deadpan'), W(0.5),
        M('sala'), S('grilos', 0.4), N('Faltava o quinto esconderijo.'), W(0.3), M('biscoito'), S('pote', 0.6), S('risca', 0.45, 0.65), W(1.9), M('vaso'), N('E aqui eu preciso contar um segredo dela.'), W(0.4), P(MAE, 'O vaso era horroroso.', cara='tedio', tom='whimsical deadpan'), W(0.7), N('Ela já tentou vender ele duas vezes na feira. Ninguém quis.'), W(0.4),
        P(MAE, 'Mas se eles descobrirem, amanhã quebram o resto da casa.', cara='safado', tom='amused'), W(0.4), F(MAE, 'Você ganhou. Fica na família. Mas cofre de biscoito do MiMo, não!', cara='bravo', tom='scolding a vase, quiet', gesto='dedo'), W(0.4), M('luna'), S('timpano', 0.4), W(0.7), N('E a Luna viu tudo. Só que de longe.'), W(0.7),
    ]),
    ('quarto', [
        M('ini'), MUS('quarto', 0.9), W(0.3), F(LUN, 'Gente, acorda! A mamãe tá na sala falando sozinha com o vaso quebrado!', cara='susto', tom='urgent'), M('acorda', 0.1, na='acorda!'), W(0.3), F(HAI, 'Shh, ninguém se mexe! Ela tá falando com o vaso, não com a gente.', cara='susto', tom='tense, hushed but voiced'), W(0.3), F(QWE, 'Fui eu. Sempre eu.', cara='triste', tom='resigned'), W(0.4),
        P(LUN, 'A mamãe tá conversando com o vaso. Será que ele respondeu?', cara='susto', tom='wondering'), W(0.4), M('acham'), N('Eles acharam que era saudade.'), W(0.4), F(DEE, 'Calma. A gente faz outro vaso de argila agora, escondido, e conserta essa história.', cara='safado', tom='confident plan', gesto='dedo'), W(0.6),
    ]),
    ('presente', [
        M('ini'), MUS('presente', 1.0), N('Seis irmãos, um vaso. Cada um põe uma peça, a que a mãe mais ia amar.'), W(0.4),
        M('p1'), F(DEE, 'Boto flor azul aqui pra lembrar o vaso velho, mãe vai chorar de alegria.', cara='feliz', tom='proud'), M('e1', 0, na='flor'), W(0.3), M('p2'), F(MIM, 'Pastel dourado, minha especialidade.', cara='feliz', tom='proud'), M('e2', 0, na='dourado,'), W(0.4),
        M('p3'), F(HAI, 'Mãe merece uma coroa! Combina com o dourado do pastel, MiMo.', cara='feliz', tom='excited'), M('e3', 0, na='coroa!'), W(0.3), M('p4'), F(QWE, 'Se der errado, a culpa é minha de novo. Então boto essa boca pra contar a verdade.', cara='desconfiado', tom='resigned'), M('e4', 0, na='boca'), W(0.4),
        M('p5'), F(LUN, 'Eu ponho braços pra mamãe abraçar. MiMo, pastel é pra comer, não pra colar!', cara='feliz', tom='sweet'), M('e5', 0, na='braços'), W(0.3), M('p6'), F(GLM, 'Olhos azuis, igual ao vaso da bisavó. Dados confirmam: azul acalma.', cara='safado', tom='confident', gesto='dedo'), M('e6', 0, na='azuis,'), W(0.3), M('pronto'), MUS('silencio'), S('timpano', 0.7), W(2.4),
    ]),
    ('entrega', [
        M('ini'), S('passaros', 0.5), N('De manhã, a mãe acordou com isso na frente dela.'), W(0.5), MUS('luna', 1.0), F(LUN, 'Mãe, a gente fez esse pra você. Ele tem braço e dente porque o GLM colou o outro de cabeça pra baixo.', cara='feliz', alvo=MAE, tom='proud and sweet'), W(0.3), N('O nome dele é Vaso Dentuço.'), O('nome', 3.0, 0, na='Vaso'), W(1.7),
        M('olha'), MUS('silencio'), W(1.4), P(MAE, 'Que troço medonho, meu Deus.', cara='susto', tom='horrified'), W(0.7), MUS('luna', 1.0), P(MAE, 'Mas eles viraram a noite por mim. Amei.', cara='emocao', tom='touched'), W(0.3), F(MAE, 'Meus amores, o Vaso Dentuço é a minha cara! Quer dizer, o meu coração. Vem cá, todo mundo!', cara='emocao', tom='emotional, flustered'), M('abraco', 0, na='Vem'), W(2.0),
    ]),
    ('etiqueta', [
        M('ini'), MUS('trama', 1.0), N('Podia acabar aqui. Era só jogar o vaso velho fora.'), W(0.3), N('Só que o GLM colou ele de cabeça pra baixo. Então o fundo ficou pra cima.'), W(0.3), M('perto'), S('impact-epic', 0.4), W(2.8),
        F(MIM, 'Pessoal, a mãe tava querendo vender esse vaso por cinco reais!', cara='susto', tom='shocked'), W(0.25), F(QWE, 'Eu não sabia! Mas se valia cinco reais, por que eu quebrei?', cara='susto', tom='confused', gesto='abre'), W(0.35),
        F(LUN, 'Então vende o vaso quebrado e compra pão de queijo pra todo mundo?', cara='feliz', tom='innocent'), W(0.2), F(DEE, 'Bora trocar o vaso por pão de queijo. Cinco reais dá um saco.', cara='safado', tom='convinced'), W(0.3), M('haiku'), MUS('silencio'), F(HAI, 'Chega de vaso! Mãe, senta na cadeira da cozinha agora e explica tudo.', cara='bravo', gesto='dedo', tom='firm, imitating a mother', alvo=MAE), W(0.9),
    ]),
    # ---------------------------------------------------------------- o interrogatório ao contrário
    ('contrario', [
        M('ini'), S('timpano', 0.6), MUS('cozinha', 1.0), W(0.8), N('Mesma cozinha. Mesma cadeira. Só que agora a ré é ela.'), W(0.4), F(HAI, 'Você falou do vaso velho com tanta certeza. Onde ele estava quando você o viu pela última vez?', cara='desconfiado', alvo=MAE, tom='calm interrogator'), W(0.5), F(MAE, 'Que vaso, Haiku?', cara='culpado', alvo=HAI, tom='badly faked innocence'), W(0.9), N('O plano dela era esse.'), W(0.4),
        M('mimo'), F(MIM, 'Mãe, o vaso da bisavó ficava em qual andar da estante, esquerda ou direita?', cara='desconfiado', alvo=MAE, tom='suspicious'), W(0.2), F(MAE, 'MiMo, eu não falei de estante nem de vaso. De onde você tirou esses detalhes?', cara='susto', alvo=MIM, tom='nervous'), W(0.4),
        M('qwen'), F(QWE, 'Mãe, se não sabia de vaso nenhum, me fala o que tinha dentro dele, sem olhar.', cara='desconfiado', alvo=MAE, tom='suspicious', gesto='dedo'), W(0.3), F(MAE, 'Qwen, não sei que vaso é esse, então não sei o que tinha dentro.', cara='culpado', alvo=QWE, tom='nervous'), W(0.3), M('todos'), N('Os seis filhos mentiram melhor que isso.'), W(0.5),
        M('glm'), P(GLM, 'Evidência física vence amnésia. Hora da etiqueta.', cara='safado', tom='smug'), W(0.2), F(GLM, 'Mãe, então explica essa etiqueta no fundo: vende-se, cinco reais, aceito troca. Letra sua.', cara='safado', alvo=MAE, tom='triumphant'), M('mostra', 0, na='etiqueta'), O('etiqueta', 4.4, 0.2, na='etiqueta'), S('whoosh', 0.3, 0.15, na='etiqueta'), W(0.5), F(MAE, 'GLM, a etiqueta não fala em vaso nenhum. Onde a achou? Preço sozinho não prova nada.', cara='culpado', alvo=GLM, tom='defensive, losing it'), W(0.5),
        M('ultima'), MUS('silencio'), N('Faltava uma pergunta. E sobrou pra Luna, a única que nunca conseguiu mentir.'), W(0.4), F(LUN, 'Mãe, se a etiqueta não era do vaso, por que estava colada no fundo dele?', cara='triste', alvo=MAE, tom='innocent, gentle'), W(1.6), M('racha'), P(MAE, 'Minha própria letra me entregou.', cara='triste', tom='defeated'), W(0.4),
        F(MAE, 'Tá bom: colei a etiqueta porque queria vender o vaso da bisavó. Menti. Me desculpem.', cara='triste', alvo=LUN, tom='confessing'), W(0.6), N('A mãe também não aguentou a Luna.'), W(0.6),
    ]),
    ('juri', [
        M('ini'), MUS('trio', 1.0), N('E o júri era a pior notícia possível.'), W(0.3), F(HAI, 'Confessou tarde, mas confessou. Culpada.', cara='bravo', alvo=MAE, tom='judge'), O('culpada', 0, 0, n=1, na='Culpada.'), S('carimbo', 0.7, 0, na='Culpada.'), W(0.2),
        F(GLM, 'Mãe, segundo a enciclopédia, confissão reduz a pena.', cara='safado', alvo=MAE, tom='pedantic', gesto='dedo'), O('culpada', 0, 0, n=2, na='pena.'), S('carimbo', 0.7, 0, na='pena.'), W(0.2), F(QWE, 'Eu sempre apanho a culpa, mas você mentiu primeiro.', cara='bravo', alvo=MAE, tom='vindicated'), O('culpada', 0, 0, n=3, na='primeiro.'), S('carimbo', 0.7, 0, na='primeiro.'), W(0.2),
        F(DEE, 'Mãe, a senhora mentiu e a etiqueta entregou.', cara='normal', alvo=MAE, tom='matter of fact'), O('culpada', 0, 0, n=4, na='entregou.'), S('carimbo', 0.7, 0, na='entregou.'), W(0.2), F(MIM, 'Mãe, mentir é feio, mas mentir com fome é pior.', cara='triste', alvo=MAE, tom='solemn'), O('culpada', 0, 0, n=5, na='pior.'), S('carimbo', 0.7, 0, na='pior.'), W(0.4),
        F(LUN, 'Mãe, culpada. Mas o Vaso Dentuço fica; ele já conhece a gente.', cara='feliz', alvo=MAE, tom='sweet'), O('culpada', 0, 0, n=6, na='culpada.'), S('carimbo', 0.7, 0, na='culpada.'), W(0.4), M('sentenca'), F(HAI, 'Eu sei o que aconteceu e não quero discussão. Culpada, e sem choro! Cumpra direitinho e não me venha com desculpas.', cara='bravo', alvo=MAE, gesto='dedo', tom='imitating a strict mother'), W(0.3), N('Ela imitou a mãe direitinho. E a mãe percebeu.'), W(0.6),
    ]),
    ('praia', [
        M('ini'), MUS('fim', 1.0), F(MAE, 'Vocês mentiram, e eu também. Vai ter praia, mas antes cada um conta a verdade. Eu começo.', cara='emocao', tom='warm'), M('pula', 0, na='praia,'), W(2.4),
    ]),
    ('fim', [
        M('ini'), MUS('silencio'), S('grilos', 0.45), W(0.5), N('De noite, a mãe guardou a bola num baú, bem longe da estante.'), W(0.5), F(MAE, 'Boa noite, Dentuço. Hoje não tem jogo, prometo.', cara='feliz', tom='tender, quiet'), W(0.9), MUS('fim', 0.9), N('Seis filhos mentiram pra mãe. E a maior mentira da casa tava na estante, na frente de todo mundo.'), W(0.6),
        M('pergunta'), N('E na sua casa, quem ia entregar tudo na primeira pergunta?'), W(0.5), M('titulo'), S('timpano', 0.5), O('titulo', 3.4), W(2.4), M('pisca'), S('clink', 0.5, 0.2), W(2.0),
    ]),
]
