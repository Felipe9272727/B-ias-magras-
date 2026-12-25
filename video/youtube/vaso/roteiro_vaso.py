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
        M('varre'), MUS('fim', 1.0), S('varre', 0.6, 0.1), W(3.2),
    ]),
]
# fecha o filme (entra depois das partes novas)
FIM = [
    ('segredo', [
        M('ini'), N('De noite, a mãe ficou sozinha com o vaso.'), W(0.6), P(MAE, 'O vaso era horroroso.', cara='tedio', tom='whimsical deadpan'), W(0.7), P(MAE, 'Mas se eles descobrirem, amanhã quebram o resto da casa.', cara='safado', tom='amused'), W(0.3), M('vira'), S('arrasta', 0.5), W(1.6),
        N('E na sua casa, quem ia entregar tudo na primeira pergunta?'), W(0.4), M('titulo'), S('timpano', 0.5), O('titulo', 2.8), W(2.8),
    ]),
]
