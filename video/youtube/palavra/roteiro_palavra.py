import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import CENAS, ERROS, F, IDS, N, P, Partida, cena  # noqa: E402

VERDE, ROXO, AMARELO, AZUL = '#3f8f35', '#7b4bc2', '#d9971f', '#2f63c4'

# ============================================================ REGRAS
cena('regra', 'regra', [
    N('Oito IAs. Sete recebem a mesma palavra. Uma não recebe nada: é a impostora.'), ('passo', 1),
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
    ('votos', 6, 0.42), N('E o último voto é o da impostora.'), ('votos', 1, 0.5), ('s', 'crowd-boo', 0.35),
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
    N('Roedor, pantanal, semiaquática... gente, por que vocês não desenham logo?'), p.d('luna'),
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
    N('Sete votos contra uma inocente. De novo.', 'Sete votos contra uma inocente. De novo.'), ('votos', 7, 0.34), ('votos', 1, 0.4), ('s', 'sad-trombone', 0.45),
    ('acao', 'qwen', 'bravo'), ('acao', 'luna', 'rindo'), ('p', 0.4),
    ('numero', '7 X 0', 'mentindo ela escapou, falando a verdade ela caiu'),
], votos=p.votos(['haiku', 'sonnet', 'glm', 'mimo', 'deepseek', 'minimax', 'luna', 'qwen']))
p.cena('fim', 'duelo', [
    ('acao', 'luna', 'rindo'), F('qwen', 'Voto unânime em mim e a impostora foge de mãos dadas? Que ridículo.'),
    ('acao', 'qwen', 'bravo'), F('sonnet', 'Nadou de fininho e a gente afogou o pobre Qwen!'), ('meme', 'sad-violin', 'esq'), ('p', 1.0),
], a='qwen', b='sonnet')

# ============================================================ PARTIDA 3
p = Partida(3)
p.cena('titulo', 'titulo', [N('Duas partidas, e a mesa não pegou ninguém. Na terceira, elas finalmente vão acertar. E vai doer mais ainda.')], 'investigations',
       titulo='ELEVADOR', sub='Impostor: GLM')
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

if __name__ == '__main__':
    print(len(CENAS), 'cenas'); print('\n'.join(ERROS) or 'citações ok')
if ERROS and __name__ != '__main__':
    raise SystemExit('\n'.join(ERROS))
