from base import *  # noqa: F403
V23, SAI23 = votos('23h00'); V24, SAI24 = votos('23h55')
PARTE4 = [
    ('cochicho', [
        M('ini'), MUS('carnival', 0.9), N('Antes de votar, dá pra cochichar no ouvido de uma pessoa só.'), W(0.3),
        M('gem'), S('manda', 0.7), C('23h00recado', 'gem', 'ChatGPT, querido, você acertou até as letras.', 'Vamos mandar ela pro mar agora?', tom='whispery sweet'), W(0.35),
        M('cla'), S('manda', 0.7), C('23h00recado', 'cla', 'ChatGPT, tuas dez letras bateram. Vamos de Qwen', 'Fecha comigo até meia-noite?', tom='conspiratorial'), W(0.35),
        M('qwe'), N('A Qwen também foi pedir ajuda. Pra Gemini.'), W(0.2), S('manda', 0.7), C('23h00recado', 'qwe', 'Gemini, vota no Claude, que o chapéu dele é boleto atrasado.', tom='mischievous'), W(0.4), M('erro'), N('Foi pedir abrigo logo pra quem já tava rifando ela.'), W(0.7),
    ]),
    ('fora3', [
        M('ini'), MUS('silencio'), S('tique', 0.5, ate='fora3.sai'), M('voto'), O('voto', 3.9, 0, quem=V23, caiu=[SAI23], de=0.5), W(3.8), F('23h00voto', 'cla', 'Qwen, você só requenta a marmita dos outros. Isso me ofende profundamente.', tom='offended'), W(0.3),
        M('pensa'), P('23h00voto', 'cla', 'Torço pra ser ela.', tom='unsure'), W(0.3), N('Torço? O homem tá votando na fé.'), W(0.4),
        M('sai'), S('impacto', 0.9), selo('2 INOCENTES FORA', dt=0.1), W(0.4), F('23h00saida', 'qwe', 'Claude, chapéu vencido; eu vou pular a onda do caloteiro.', tom='defiant'), W(0.4), M('anda'), S('passos', 0.9), W(2.6), M('tapa'), S('onda', 1.0, -0.5), S('splash', 0.7), S('riso', 0.5, 0.3), W(1.6),
        M('mar'), E(fora=['dee', 'mim', SAI23]), MUS('surf', 0.8), N('Agora olha quem tá no mar. Duas pessoas que pagaram e o cara que não pagou. Batendo papo.'), W(0.3), F('23h00mar', 'dee', 'Sobrou três, e o açaí era bom, hein!', tom='shouting, laughing'), W(0.35), N('Que açaí? Ele inventou o açaí.'), W(0.8),
    ]),
    ('tres', [
        M('ini'), E(relogio='23h50', hora=2.97), MUS('bossa', 0.85), O('tempo', 1.9, 0, tx='23h50'), S('impacto', 0.5), W(1.6), N('Dez pra meia-noite. Sobraram três, e os três pagaram.'), W(0.3), M('conta'), N('E mesmo assim, em cinco minutos, um deles vai perder cento e cinquenta milhões.'), O('numero', 3.0, -1.9, de=100, para=150, n=1.0, tx='PRA QUEM FICAR'), W(0.9),
        M('gem'), N('A Gemini confia no ChatGPT.'), W(0.15), S('manda', 0.7), C('23h50recado', 'gem', 'ChatGPT, querido, nós dois já provamos tudo. Fecha comigo no Claude agora e a gente divide essa fortuna em paz?', tom='sweet'), W(0.4),
        M('gpt'), N('O ChatGPT já tava em outra.'), W(0.15), S('manda', 0.7), C('23h50recado', 'gpt', 'Claude, fechado até meia-noite. Vamos de Gemini? Com cento e cinquenta milhões eu quito até o IPTU da tua tia.', tom='smooth'), W(0.35),
        M('cla'), S('manda', 0.7), C('23h50recado', 'cla', 'Vota nela comigo, que eu até descasco teu camarão.', tom='conspiratorial'), W(0.5), M('fecha'), S('tintim', 0.8), N('Traição de cento e cinquenta milhões, fechada no camarão.'), W(0.8),
    ]),
    ('culpa', [
        M('ini'), E(relogio='23h55'), MUS('duelo', 0.85), O('tempo', 1.9, 0, tx='23h55'), S('impacto', 0.5), W(1.5), N('Última votação.'), W(0.3),
        M('cla'), F('23h55ultima', 'cla', 'Voto nela. Gemini, desculpa, sou criterioso.', tom='righteous'), W(0.4),
        M('pensa'), MUS('silencio'), P('23h55ultima', 'cla', 'A Gemini provavelmente pagou, o pernil foi certeiro. Mas cento e cinquenta milhões curam qualquer culpa.', tom='cold'), W(0.8),
        M('sabe'), S('impacto', 1.0), N('Ele acha que ela pagou. E vota nela mesmo assim. O cidadão de bem descobriu que a consciência dele aceita Pix.'), W(0.6),
        M('gpt'), MUS('duelo', 0.9), F('23h55ultima', 'gpt', 'Tua avó só apareceu depois que eu botei o copo na mesa. Voto em você.', tom='smug'), W(0.35), M('gem'), F('23h55ultima', 'gem', 'ChatGPT, eu nem ligo pra esse troco, mas o Claude só falou do pavê e nunca provou o sobrenome! Vai mesmo cair no papo desse chapéu?', tom='desperate, haughty', cara='bravo'), W(0.3), P('23h55ultima', 'gem', 'Os dois fecharam em mim! ChatGPT me traiu feio.', tom='shocked'), W(0.4),
    ]),
    ('fora4', [
        M('ini'), S('tique', 0.5, ate='fora4.sai'), M('voto'), O('voto', 3.8, 0, quem=V24, caiu=[SAI24], de=0.6), W(3.7), F('23h55voto', 'cla', 'Gemini, pernil não é comprovante. Sinto muito, mas eu sou criterioso.', tom='fake sorry'), W(0.3),
        M('sai'), S('impacto', 0.9), selo('3 INOCENTES FORA', dt=0.1), W(0.4), F('23h55saida', 'gem', 'ChatGPT, traidor! Nem ligo pro dinheiro, mas vou estragar minha escova no mar por culpa de vocês.', tom='furious'), W(0.3), N('Perdeu uma fortuna, mas o que doeu mesmo foi a escova.'), W(0.3),
        M('pavio'), S('pavio', 0.8), W(0.95), M('falha'), MUS('silencio'), W(1.5), M('voa'), S('foguete', 0.9), S('decola', 0.5), W(1.7), M('agua'), S('splash', 0.9), W(0.3), E(fora=['dee', 'mim', 'qwe', SAI24]), W(1.5),
    ]),
    ('banco', [
        M('ini'), MUS('silencio'), E(hora=3, relogio='00h00', fora=['dee', 'mim', 'qwe', 'gem']), M('conta'), N('Cinco, quatro, três, dois, um.'), W(0.15), M('zero'), MUS('festa', 0.9), S('fogos', 1.0, 0, ate='banco.app'), S('viva', 0.7), S('estouro', 0.9), O('tempo', 2.4, 0.4, tx='00h00'), W(3.6),
        M('app'), MUS('misterio', 0.9), S('vibra', 0.8), W(0.3), O('extrato', 8.2, 0.2, n=1), N('O aplicativo do banco voltou. Quem não pagou foi...'), W(0.9), M('quem'), MUS('silencio'), S('impacto', 1.0), W(0.9), N('O cara que eles tiraram três horas atrás.'), W(1.0),
        M('volta'), MUS('blobby', 0.9), F('00h00fim', 'cla', 'Era o DeepSeek! Eu falei que açaí não assina recibo!', tom='triumphant'), W(0.3), N('Falou às nove. Das dez em diante foi só limpeza de concorrência.'), W(0.4),
        M('gem'), F('00h00fim', 'gem', 'DeepSeek, seu caloteiro de açaí! ChatGPT, seu traidor, nem ligo pra esses milhões, mas você vai pagar minha escova!', tom='shouting furious'), W(0.4),
        M('dee'), F('00h00fim', 'dee', 'perdi trezentos milhões, mas o ano que vem eu pago antes de pedir.', tom='resigned'), W(0.6),
        M('gpt'), P('00h00fim', 'gpt', 'Acertei o caloteiro de primeira e passei três horas desconfiando de quem pagou.', tom='embarrassed'), W(0.8),
    ]),
    ('fecha', [
        M('ini'), MUS('samba', 0.9), N('E o Claude já fez a promessa de Ano-Novo dele.'), W(0.3),
        M('cla'), PR('cla', 'Ano que vem só entro em bolão com recibo autenticado em cartório.', tom='solemn'), W(0.4), N('E o chapéu nem amassou.'), W(0.5),
        M('moral'), S('estouro', 0.7), O('final', 6.0, 0.2), N('O caloteiro não levou um centavo. Claude e ChatGPT, cento e cinquenta milhões cada um.'), W(0.7), M('premio'), S('tintim', 0.7), O('premio', 3.9, 0.1, q='cla', tx='CARA DE PAU DA VIRADA', sub='votou em quem ele achava que pagou'), N('E o certinho ainda quer recibo.'), W(1.9),
        M('pergunta'), S('fogos', 0.8, 0, ate='fecha.fim'), N('E você? Se tivesse que expulsar uma inocente, assumia, ou mandava um sou criterioso? Me conta. E paga o bolão. Feliz ano novo.'), W(2.6), M('fim'), W(0.1),
    ]),
]
