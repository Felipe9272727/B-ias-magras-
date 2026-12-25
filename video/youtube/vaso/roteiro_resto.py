"""O VASO DA MÃE, segunda parte (RASCUNHO, ainda sem voz): o interrogatório na cozinha, a acareação e o segredo.
Falas (F) e pensamentos (P) copiados de vaso/logs/v3.txt, na ordem da partida; só há cortes. Narrador (N) escrito por nós.
O.tv = plaquinha "NA TV PASSAVA:" que fica guardada para a acareação. V = o que a imagem mostra (gag ou prova)."""
from roteiro_vaso import DEE, F, GLM, HAI, LUN, M, MIM, N, O, P, QWE, W
MAE = 'sonnet'
def V(tx): return dict(k='V', tx=tx)
def tv(n, tx, na): return O('tv', 0, 0.1, n=n, tx=tx, na=na)
RESTO = [
    ('mimo', [
        N('Ela não gritou. Chamou um por um na cozinha.'), V('cozinha: mesa, pote de biscoito, a mãe de um lado, a cadeira alta do outro; o chinelo pendurado na parede'),
        F(MAE, 'MiMo, larga esse biscoito e me conta: o que aconteceu com o vaso?'), F(MIM, 'A gente tava vendo TV, mãe. Aí o vaso caiu da estante sozinho.'),
        F(MAE, 'Sozinho, é? E que desenho passava bem na hora que ele pulou?'), N('Isso eles não combinaram.'), P(MIM, 'Desenho específico convence.'),
        F(MIM, 'Tava passando Turma da Mônica na TV, mãe.'), tv(1, 'Turma da Mônica', 'Mônica'), F(MAE, 'E na hora do estrondo, o que você tava mastigando?'), F(MIM, 'Biscoito de aveia, mãe. Estrondou, eu engasguei, quase cuspi tudo.'),
    ]),
    ('luna', [
        F(MAE, 'Luna, meu amor, vem cá: quando o vaso caiu, onde você estava e o que estava segurando?'), F(LUN, 'Eu tava na sala, segurando a bola. Eu escondi um caco na minha mochila. Desculpa, mãe.'), N('Não durou uma pergunta.'),
        F(LUN, 'A gente tava jogando bola na sala. Eu chutei, ela bateu no vaso e quebrou.'), V('volta no tempo: quem chuta é o DeepSeek; o Qwen, no gol, se abaixa; a Luna está sentada'), N('Só que quem chutou foi o DeepSeek.'),
        P(LUN, 'Não vou botar a culpa em ninguém.'), N('A caçula contou a verdade e assumiu a culpa do irmão.'), F(MAE, 'Obrigada pela verdade, meu amor.'),
    ]),
    ('haiku', [
        F(MAE, 'Haiku, você que mandava na casa: o que aconteceu com o vaso?'), F(HAI, 'Mãe, a gente inventou história demais. A verdade: jogávamos bola na sala e a bola bateu no vaso.'), N('A mentira era ideia dela.'),
        F(MAE, 'E quando essa bola caiu aí pertinho de você, o que você fez com ela?'), F(HAI, 'Eu peguei a bola e escondi ela atrás do sofá, mãe.'), V('a bola bem no meio da sala, na frente do sofá'), W(1.0), N('A mãe já sabe de tudo. E ainda faltam três, que não fazem ideia disso.'),
    ]),
    ('deepseek', [
        F(MAE, 'DeepSeek, senta aqui, estrategista: o que aconteceu com o vaso, e quem gritou primeiro?'), F(DEE, 'A gente tava vendo TV, o vaso caiu da estante. Quem gritou primeiro foi a Haiku, ela falou: ai, o vaso.'),
        F(MAE, 'O que tava passando na TV?'), F(DEE, 'Tava passando o desenho do Bob Esponja, o episódio do hambúrguer gigante. A Haiku tava com o controle na mão.'), tv(2, 'Bob Esponja', 'Esponja'),
        F(MAE, 'Hambúrguer gigante, que fome de álibi. E na hora do estrondo, onde foi parar o controle?'), F(DEE, 'O controle voou e caiu atrás da almofada do sofá, bem na quina.'),
    ]),
    ('qwen', [
        F(MAE, 'Qwen, chega aqui: o que aconteceu com o vaso, e o que você tinha na mão?'), F(QWE, 'A gente tava vendo TV e o vaso caiu sozinho da estante. Eu tinha um copo de suco de uva na mão, mãe.'), N('Não tinha suco nenhum.'),
        F(MAE, 'E no susto do estrondo, onde foi parar esse suco de uva?'), F(QWE, 'Eu derramei um pouquinho no tapete da sala. A Haiku secou com pano e guardou o copo na pia.'), V('o tapete limpo; a pia vazia'),
        F(MAE, 'E esse pano que ela usou, de que cor era?'), F(QWE, 'Era o pano branco de bolinha azul, mãe. A Haiku torceu perto do tanque e deixou no varal.'), N('Cada pergunta, mais uma coisa que nunca existiu.'),
    ]),
    ('glm', [
        F(MAE, 'GLM, minha enciclopédia, o que aconteceu com o vaso, e pra que lado voou o maior caco?'), F(GLM, 'A gente tava vendo TV, o vaso tombou sozinho da estante. O caco grande deve tá atrás dela, vou procurar!'), F(MAE, 'Calma, arqueólogo, o caco espera. O que passava na TV bem na hora do tombo?'),
        F(GLM, 'Tava passando Tom e Jerry, a parte do rato correndo.'), tv(3, 'Tom e Jerry', 'Jerry'), V('três televisões lado a lado, cada uma com um desenho diferente (telas nossas, sem personagem de ninguém)'), W(1.2),
    ]),
    ('acareacao', [
        N('Os seis de volta no sofá.'), F(MAE, 'Turma da Mônica, Bob Esponja e Tom e Jerry: que televisão talentosa, hein, MiMo, DeepSeek e GLM?'), F(MAE, 'Última chance: quem contar a verdade agora ajuda a limpar; quem insistir limpa e fica sem desenho.'),
        F(MIM, 'Mãe, juro, foi o vento.'), F(LUN, 'Foi a bola. A gente quebrou o vaso, e eu escondi o último caco na minha mochila.'), F(HAI, 'Mãe, juro, foi o vento.'), N('Ela já tinha confessado.'),
        F(DEE, 'Mãe, o caco da Luna é de outro vaso velho do quintal.'), V('a mãe pega o caco, encosta no buraco e ele encaixa certinho: clique'), W(1.6), F(QWE, 'A janela tava aberta e a cortina bateu na estante.'), V('a janela, fechada'), W(1.0),
    ]),
    ('sentenca', [
        F(MAE, 'Vaso quebrado eu perdoo, filhos. Vento ensaiado, não. Luna, vem cá me dar um abraço; o resto, vassoura!'), V('cinco vassouras; a Luna no colo da mãe vendo desenho'),
        N('E a mãe ficou sozinha com o vaso.'), P(MAE, 'O vaso era horroroso. Mas se eles descobrirem, amanhã quebram o resto da casa.'), V('ela vira o vaso de cabeça para cima, olha, e desvira de volta'), W(1.2), N('E na sua casa, quem ia entregar tudo na primeira pergunta?'), M('fim'), W(2.5),
    ]),
]
