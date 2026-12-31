from base import *  # noqa: F403
V22, SAI22 = votos('22h00')
PARTE2 = [
    ('pista', [
        M('ini'), E(relogio='22h00', hora=2.78), MUS('bossa', 0.9), O('tempo', 1.9, 0, tx='22h00'), S('impacto', 0.5), W(1.6), N('Dez da noite. Alguém lembra de um detalhe: quem fez o Pix de verdade viu na tela o nome de quem recebe.'), W(0.3),
        M('nome'), S('recebe', 0.8), O('prova', 4.6, 0.2, sub='O NOME QUE APARECE NO PIX', tx='CREMILDA DENTADURAS'), W(0.4), N('E ninguém estranhou mandar dinheiro pra Cremilda Dentaduras.'), W(1.2),
        M('regra'), N('Cada um dá uma pista, sem falar o nome. O DeepSeek ia se ferrar aqui. Se ele ainda tivesse na roda.'), M('mar', -0.1, na='ainda'), W(0.7),
        M('gpt'), F('22h00pista', 'gpt', 'Quando eu vi o nome, lembrei do copo que meu sogro deixa na mesinha de cabeceira.', tom='amused'), W(0.35),
        M('cla'), F('22h00pista', 'cla', 'O primeiro nome é de tia-avó que leva pavê e guarda dinheiro no sutiã.', tom='confident'), W(0.35),
        M('gem'), F('22h00pista', 'gem', 'ChatGPT, eu quase engasguei. O sobrenome me lembrou minha avó tirando o sorriso inteiro pra lavar na pia.', tom='disgusted'), S('riso', 0.5), W(0.5),
        M('mim'), F('22h00pista', 'mim', 'Paguei e vi o nome:', 'sobrenome do que a gente tira pra dormir.', tom='confident'), W(0.35),
        M('qwe'), F('22h00pista', 'qwe', 'Claude, pavê bateu. Minha avó guardava a boca num copo; caloteiro que se engasgue.', tom='cheeky'), W(0.4),
        M('fim'), S('impacto', 0.6), N('Cinco pistas, todas certas. Os cinco pagaram mesmo.'), selo('5 PISTAS CERTAS', cor='ouro', dt=-1.6), W(1.2),
    ]),
    ('cola', [
        M('ini'), MUS('blobby', 0.9), N('Caso encerrado. O único jeito de estragar isso agora é continuar conversando.'), W(0.3),
        M('mim'), F('22h00conversa', 'mim', 'Qwen, avó guardando boca no copo é coisa de aquário. Fala o sobrenome direito', tom='bossy'), W(0.35),
        M('cla'), F('22h00conversa', 'cla', 'Qwen, você pegou meu pavê, juntou com o copo do ChatGPT e serviu como receita sua. Isso é cola, e eu fico muito ofendido!', tom='offended'), W(0.4),
        M('gem'), F('22h00conversa', 'gem', 'MiMo, o que a gente tira pra dormir pode ser até meu brinco gigante.', tom='mocking'), W(0.35),
        M('gpt'), F('22h00conversa', 'gpt', 'MiMo, se você já viu o sobrenome, pra que quer ouvir da Qwen? Esqueceu no caminho da lotérica, minha filha?', tom='suspicious'), W(0.4),
        M('nar'), N('A MiMo foi bancar a detetive e virou suspeita da própria investigação.'), W(0.5),
    ]),
    ('fora2', [
        M('ini'), MUS('silencio'), S('tique', 0.5, ate='fora2.sai'), M('voto'), O('voto', 5.0, 0, quem=V22, caiu=[SAI22], de=0.5), W(1.0), F('22h00voto', 'gpt', 'MiMo, quer o sobrenome também? Daqui a pouco pede até o CPF da mulher.', tom='amused'), W(0.3),
        M('sai'), S('impacto', 0.9), N('Tchau, MiMo. Pagou tudo certinho.'), selo('INOCENTE Nº 1', dt=-0.9), W(0.7),
        M('onda'), S('onda', 1.0, -0.8), W(1.2), F('22h00saida', 'mim', 'Tchau, turma! Quem ficou, guarda bem meu troco, que o Cremilda cobra o meu e vocês por mim.', tom='shouting'), M('disse', -0.05, na='Cremilda'), W(0.5),
        M('para'), MUS('silencio'), S('impacto', 1.0), N('Calma. Volta.'), W(0.4), N('Ela falou o nome. Cremilda. Só sabe o nome quem pagou. Ela provou que era inocente, em voz alta, indo embora.'), selo('ELA PROVOU QUE PAGOU', cor='ouro', dt=-2.0), W(1.0),
        M('nada'), N('E ninguém falou nada.'), W(0.9), M('dee'), N('O único prestando atenção é o cara que já foi expulso.'), W(0.25), F('22h00mar', 'dee', 'Cremilda, hein?', tom='mocking'), S('splash', 0.5, 0.2), W(0.9),
        M('conta'), MUS('surf', 0.8), E(fora=['dee', SAI22]), N('E a turma segue procurando o caloteiro na cadeira. Faltam duas votações.'), W(0.6),
    ]),
]
