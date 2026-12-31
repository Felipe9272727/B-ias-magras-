from base import *  # noqa: F403
PARTE3 = [
    ('prova', [
        M('ini'), E(relogio='23h00', hora=2.9), MUS('latin', 0.85), O('tempo', 1.9, 0, tx='23h00'), S('impacto', 0.5), W(1.6), N('Onze da noite. Quatro na roda. Zero caloteiro.'), W(0.5),
        M('gem'), P('23h00pergunta', 'gem', 'MiMo sabia o nome, então ela pagou.', tom='thinking'), W(0.35), N('A Gemini acabou de entender que expulsou uma inocente. Pediu desculpa? Escolheu outra.'), W(0.5),
        M('cara'), N('Agora é pergunta cara a cara, daquelas que só quem pagou sabe responder.'), W(0.3),
        M('gpt'), F('23h00pergunta', 'gpt', 'Qwen, sem colar do Claude dessa vez, o sobrenome tava no singular ou no plural, minha filha?', tom='interrogating'), W(0.3), F('23h00resposta_gpt', 'qwe', 'ChatGPT, você quer ouvir o sobrenome? Tá de chinelo na mão, caloteiro.', tom='irritated'), W(0.35),
        M('aperto'), F('23h00pergunta', 'gem', 'Qwen, querida, não foge do ChatGPT! Se você pagou mesmo, responde pra mim', tom='sweetly threatening'), W(0.3), F('23h00resposta_gemini', 'qwe', 'Gemini, paguei. Plural sim', tom='annoyed'), S('recebe', 0.8), O('certo', 2.6, 0, tx='Dentaduras', sub='PLURAL'), W(0.9), N('Dentaduras. Plural. Certo.'), W(0.4),
        M('cla'), F('23h00pergunta', 'cla', 'Gemini, sem repetir sua avó: com o sobrenome da mulher na mão, o que você consegue fazer na ceia?', tom='clever'), W(0.3), F('23h00resposta_claude', 'gem', 'Claude, querido, na mão eu não faço nada porque tenho nojo, mas na boca eu mastigo até o osso do pernil.', tom='haughty'), S('recebe', 0.8), O('certo', 2.6, 0, tx='Dentaduras', sub='SERVE PRA MASTIGAR'), W(1.0),
        M('dez'), F('23h00pergunta', 'qwe', 'Quantas letras tinha a última palavra, sem escancarar?', tom='challenging'), W(0.3), F('23h00resposta_qwen', 'gpt', 'Dez, Qwen. Quer que eu conte nos dedos ou já posso voltar a descascar meu camarão?', tom='smug'), W(0.2), M('letras'), O('letras', 4.2, 0, tx='DENTADURAS'), W(2.6), N('Pode contar. Dez.'), W(0.6),
        M('soma'), MUS('silencio'), S('impacto', 0.7), N('Todo mundo provou que pagou. Então o caloteiro já foi embora, né?'), W(0.9), N('Era só somar.'), W(1.0),
    ]),
]
