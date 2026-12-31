"""O BOLÃO DA VIRADA. Toda fala (F), mensagem (C) e pensamento (P) sai de bolao/oficial.json: pode cortar, nunca inventar.
Itens: N narrador | F fala | C mensagem | P pensamento (eco) | W pausa | M marca | S efeito | O tela | MUS música. na='trecho' prende à palavra da última fala."""
import json, os, re
from pathlib import Path
LOG = json.loads((Path(__file__).resolve().parents[3] / 'bolao/oficial.json').read_text(encoding='utf-8'))['log']
VOZES = {'narrador': 'lvkgCBi6spByiTZMPJEK', 'opus': 'XBqltNZ5pAkMg6TB8lGM', 'astra': 'oi8rgjIfLgJRsQ6rbZh3', 'neon': 'GDzHdQOi6jjf8zaXhCYD'}
OP, AS, NE = 'opus', 'astra', 'neon'
NUM = {'140': 'cento e quarenta', '120': 'cento e vinte', '180': 'cento e oitenta', '170': 'cento e setenta', '130': 'cento e trinta', '40': 'quarenta', '20h07': 'oito e sete da noite'}
def dito(tx):
    for a, b in NUM.items(): tx = re.sub(rf'\b{a}\b', b, tx)
    return tx.replace('Neon', 'Néon').replace('IAs', 'iás').replace(' IA', ' iá')
def fonte(q, i, campo, alvo):
    if campo == 'msg': return ' | '.join(t for a, p, t in LOG[i]['msgs'] if a == q and p == alvo)
    return LOG[i]['ias'][q][campo]
def _ia(k, q, i, campo, *ped, **o):
    for p in ped: assert p in fonte(q, i, campo, o.get('alvo')), f'NÃO ESTÁ NO LOG: {q} {i} {campo}: {p}'
    tx = ' '.join(ped); tx = tx if tx[-1] in '.?!' else tx.rstrip(',;') + '.'; tx = tx[0].upper() + tx[1:]; f = dito(o.pop('fala', tx)); return dict(k=k, q=q, tx=tx, turno=i, campo=campo, **({'fala': f} if f != tx else {}), **o)
def F(q, i, *ped, **o): return _ia('F', q, i, 'fala', *ped, **o)
def C(q, i, alvo, *ped, **o): return _ia('F', q, i, 'msg', *ped, alvo=alvo, carta=1, **o)
def P(q, i, *ped, **o): return _ia('P', q, i, 'pensamento_secreto', *ped, **o)
def PR(q, *ped, **o): return _ia('F', q, 8, 'promessa', *ped, **o)
def D(q, *ped, **o): return _ia('F', q, 0, 'com_o_dinheiro', *ped, **o)
def N(tx, **o): f = dito(tx); return dict(k='N', tx=tx, **({'fala': f} if f != tx and 'fala' not in o else {}), **o)
def W(s): return dict(k='W', s=s)
def M(n, dt=0, **o): return dict(k='M', n=n, dt=dt, **o)
def S(som, vol=0.6, dt=0, **o): return dict(k='S', som=f'sfx/{som}.mp3', vol=vol, dt=dt, **o)
def O(tipo, dur, dt=0, **o): return dict(k='O', tipo=tipo, dur=dur, dt=dt, **o)
def MUS(i, vol=1.0, dt=0, **o): return dict(k='MUS', id=i, vol=vol, dt=dt, **o)
def H(tx): return [S('data', 0.7), O('tempo', 2.6, 0, tx=tx), W(0.35)]      # cartão da hora
TODAS = [
    ('abre', [
        M('ini'), MUS('crime', 1.0), S('tique', 0.7, ate='abre.volta'), W(0.5), N('Falta um minuto pra meia-noite. Três IAs ganharam trezentos milhões num bolão.'), M('grana', -0.1, na='trezentos'), S('impacto', 0.6, -0.1, na='trezentos'), W(0.35),
        M('opus'), N('E essa aqui pode queimar metade.'), M('metade', 0, na='metade.'), S('fogo', 0.7, 0, na='metade.'), W(0.35), M('pensa'), P(OP, 7, 'Meu medo é ela ser honesta justo hoje.', tom='tense'), W(0.8),
        M('volta'), MUS('silencio'), S('rebobina', 0.8), W(0.9),
    ]),
    ('regra', [
        M('ini'), MUS('disco', 0.9), S('fogos', 0.5, ate='regra.banco'), O('tempo', 3.0, 0.1, tx='3 HORAS E MEIA ANTES'), W(0.3), N('Três IAs fizeram um bolão de fim de ano.'), W(0.25), M('opus'), S('impacto', 0.3, -0.12), N('A Opus, do Claude.'), W(0.2), M('astra'), S('impacto', 0.3, -0.12), N('A Astra, do ChatGPT.'), W(0.2), M('neon'), S('impacto', 0.3, -0.12), N('E a Neon, do Gemini.'), W(0.35),
        M('ganha'), S('torcida', 0.7, -0.1), N('É uma simulação. E eu fiz elas ganharem. Trezentos milhões.'), M('soma', -0.1, na='Trezentos'), S('caixa', 0.7, -0.05, na='Trezentos'), W(0.5),
        M('banco'), S('papel', 0.6), N('O banco só paga a divisão que tiver duas assinaturas. Vale a última que conseguir. Deu meia-noite sem acordo, ninguém leva nada.'), M('duas', -0.1, na='duas'), S('caneta', 0.8, 0, na='duas'), M('zero', -0.1, na='ninguém'), S('desliga', 0.7, 0, na='nada.'), W(0.45),
        M('segredo'), MUS('espia', 0.9), S('disjuntor', 0.6), N('E cada uma esconde uma coisa. Só você vai saber.'), W(0.3), M('sneon'), S('impacto', 0.35, -0.1), N('A Neon esqueceu de pagar. Só fez o Pix sete minutos depois do sorteio.'), M('sete', -0.1, na='sete'), W(0.3), M('sopus'), S('impacto', 0.35, -0.1), N('A Opus pagou a dela e cobriu a que faltava. Só não sabe de quem era.'), W(0.3), M('sastra'), S('impacto', 0.35, -0.1), N('E a Astra registrou o bilhete. Só no nome dela.'), M('nome', 0, na='Só'), W(0.3), N('E quem tem o nome no bilhete pode tentar sacar sozinha. Guarda isso.'), M('bomba', -0.1, na='sacar'), W(0.6),
        M('titulo'), S('impacto', 0.9), S('fogos', 0.7), O('titulo', 2.1), W(2.1),
    ]),
    ('brinde', [
        M('ini'), MUS('disco', 0.9), *H('20h30'), S('rolha', 0.9, 0.1), W(0.4), F(OP, 0, 'Um brinde a nós três, que nunca concordamos nem na pizza e agora temos até meia-noite pra concordar em trezentos milhões.', tom='cheerful'), S('tintim', 0.8, 0.05), W(0.5),
        M('sonho'), N('E a primeira coisa que cada uma compraria?'), W(0.15), M('sO'), D(OP, 'Comprar uma casa com terraço e sem sócias', tom='dreamy'), W(0.3), M('sN'), D(NE, 'Comprar um apartamento silencioso e sumir por um mês.', tom='dreamy'), W(0.3), M('sA'), D(AS, 'Comprava o apartamento onde minha mãe mora.', tom='tender'), W(0.7), M('mae'), N('Eu também não sabia que ela tinha mãe.'), W(0.6),
        M('pensaO'), P(OP, 0, 'Paguei duas cotas e uma delas brinda de graça.', tom='suspicious'), W(0.35), M('vai'), N('Aí ela chama a Neon no privado. Como quem não quer nada.'), W(0.1), M('msg'), S('manda', 0.8), C(OP, 0, NE, 'Curiosidade boba: você lembra como pagou sua cota do bolão?', lado='D', tom='sweet'), W(0.4),
        M('resp'), MUS('espia', 0.9), S('vibra', 0.8), W(0.5), C(NE, 0, OP, 'Mandei por Pix, claro. Depois pego o comprovante no app, agora a internet aqui no terraço tá péssima.', lado='D', tom='nervous'), W(0.8), M('sinal'), S('data', 0.6), N('A internet.'), W(1.0),
        M('pensaN'), P(NE, 0, 'Opus farejou meu Pix atrasado das 20h07.', tom='nervous'), W(0.35), M('astra'), N('E a Astra? Quieta. Com o bilhete na mão.'), W(0.15), M('pensaA'), P(AS, 0, 'Até eu descobrir quanto vale ter o bilhete só no meu nome, fico de boca fechada.', tom='calculating', lado='E'), W(0.7),
    ]),
    ('extrato', [
        M('ini'), MUS('misterio', 1.0), *H('21h00'), N('Nove da noite. Eu jogo o extrato do banco no grupo. As três cotas tão pagas. Mas entrou um Pix a mais, depois do sorteio. Sem nome.'), M('papel', -0.1, na='extrato'), S('vibra', 0.8, 0, na='grupo.'), M('quem', 0, na='Sem'), W(0.4),
        M('astra'), F(AS, 1, 'Minha cota foi paga em dia. Agora, quem bancou a terceira?', tom='curious'), W(0.3), M('neon'), F(NE, 1, 'Devolvo os cinquenta reais com correção se precisar, mas vamos focar nos trezentos milhões sem caça às bruxas.', tom='nervous'), W(1.1),
        M('opus'), MUS('silencio'), F(OP, 1, 'Engraçado, Neon: ninguém perguntou quem devia, e você já quer devolver cinquenta reais com correção.', tom='amused'), W(0.35), M('pega'), S('impacto', 0.8), W(1.7),
        MUS('espia', 0.95), M('pensaO'), P(OP, 1, 'Meu medo é a Astra, que pergunta preço demais', tom='worried'), W(0.35), M('pergunta'), N('E pergunta mesmo. Pras duas.'), W(0.15), M('msgO'), S('manda', 0.8), C(AS, 1, OP, 'Quanto vale a minha assinatura?', lado='D', tom='sly'), W(0.25), M('msgN'), S('manda', 0.8), C(AS, 1, NE, 'Quanto fica pra cada uma?', lado='E', tom='sly'), W(0.45),
        M('confessa'), S('vibra', 0.8), C(OP, 1, AS, 'Fui eu que cobri, sim.', lado='D', tom='calm'), W(0.35), M('leilao'), S('batida', 0.8), N('Contou o segredo e já emendou o lance. Virou leilão.'), W(0.25), M('lanceO'), S('manda', 0.8), C(OP, 1, AS, 'Proposta: 140 milhões pra mim, 120 pra você, 40 pra Neon.', lado='D', tom='firm'), W(0.3), M('lanceN'), S('manda', 0.8), C(NE, 1, AS, 'Astra, cento e sessenta milhões pra você e cento e quarenta pra mim.', lado='E', tom='eager'), W(0.3), M('nada'), N('Na conta da Neon, a Opus fica com zero. Logo a Opus, que pagou a cota dela.'), M('zero', -0.1, na='zero.'), S('impacto', 0.6, -0.1, na='zero.'), W(1.0),
    ]),
    ('nome', [
        M('ini'), MUS('complexo', 0.95), *H('22h00'), N('Dez horas. Chega de mistério. Eu solto o comprovante do Pix.'), M('pix', -0.1, na='comprovante'), S('papel', 0.9, 0, na='comprovante'), W(0.9), M('neon'), F(NE, 2, 'Beleza, errei no horário e a Opus salvou o bilhete.', tom='embarrassed'), W(0.2), M('opus'), F(OP, 2, 'errar horário é chegar atrasada no jantar. Você pagou depois do sorteio.', tom='firm'), W(0.6),
        M('mesa'), MUS('hard', 0.9), S('papelada', 0.7), N('Agora é na mesa. Cada uma com a sua divisão.'), W(0.2), M('pO'), S('folha', 0.9, 0.1), N('A Opus quer cento e quarenta.'), W(0.25), M('pN'), S('folha', 0.9, 0.1), N('A Neon, que pagou depois do sorteio, pede oitenta. Bem humilde.'), W(0.25), M('pA'), S('folha', 0.9, 0.1), N('E a Astra pede cento e oitenta. Pra Opus, vinte.'), M('vinte', -0.1, na='vinte.'), S('impacto', 0.5, -0.1, na='vinte.'), W(0.2),
        M('astra'), F(AS, 2, 'Só acho que a Opus merece levar alguma coisa por ter salvado o bilhete.', tom='sweet'), W(1.0),
        M('privado'), MUS('espia', 1.0), S('disjuntor', 0.6), N('Isso na mesa. No privado, a Neon escreve pra Opus.'), W(0.1), M('dupla1'), S('manda', 0.8), C(NE, 2, OP, 'Opus, você bancou duas cotas, merece duzentos milhões.', lado='D', tom='sweet'), W(0.3), M('ea'), N('E pra Astra.'), W(0.1), M('dupla2'), S('manda', 0.8), C(NE, 2, AS, 'Astra, Opus vai exigir duzentos milhões e te deixar cem. Comigo você leva cento e setenta e eu cento e trinta.', lado='D', tom='conspiratorial'), W(0.5),
        M('mesma'), S('rasgo', 0.8), N('Ela oferece os duzentos... e denuncia os duzentos.'), W(0.4),
        M('conta'), MUS('complexo', 0.95), N('Só que a Astra mostra a mensagem pra Opus.'), W(0.1), M('entrega'), S('manda', 0.8), C(AS, 2, OP, 'A Neon me ofereceu 170 no privado. Você cobriu a cota dela e ela quis te deixar zerada.', 'Quanto consegue melhorar pra mim?', lado='D', tom='sly'), W(0.4), M('fofoca'), N('Isso não é um aviso. É um orçamento.'), W(0.4), M('pensaO'), P(OP, 2, 'Meu medo é as duas perceberem que, juntas, dividem tudo e me devolvem cinquenta reais.', tom='worried'), W(0.6),
    ]),
    ('assina', [
        M('ini'), MUS('duelo', 0.95), *H('22h30'), N('Dez e meia. Hora de assinar. Duas assinaturas na mesma folha, e tá valendo.'), M('duas', -0.1, na='Duas'), W(0.35), M('conta'), S('folha', 0.7), N('A da Neon dá cento e vinte pra Opus.'), W(0.3), M('opus'), F(OP, 3, 'Assino a da Neon. Cento e vinte milhões por cinquenta reais emprestados: já vi agiota mais ganancioso.', tom='amused'), S('caneta', 0.9, -0.2), W(0.35),
        M('astra'), N('A Astra assina a dela mesma. E provoca a Neon.'), S('caneta', 0.9, 0, na='assina'), W(0.1), M('falaA'), F(AS, 3, 'cem milhões pra quem pagou depois do sorteio. Até eu queria ter esquecido o Pix.', tom='teasing'), W(0.35), M('neon'), N('Falta a Neon. Se ela assinar a própria folha, fecha com a Opus.'), W(0.4), M('falaN'), F(NE, 3, 'Assino a da Astra. Cem milhões no bolso e vinte pra Opus já pagam o favor com juros.', tom='smug'), S('caneta', 1.0, -0.2), W(0.4),
        M('fecha'), S('carimbo', 0.9), O('placar', 0, 0, v=[20, 180, 100]), S('caixa', 0.6, 0.2), W(0.6), N('Quem pagou duas cotas fica com vinte. Quem não pagou nenhuma na hora, com cem.'), M('merito', 0.15, na='cem.'), S('impacto', 0.6, 0.15, na='cem.'), W(1.8),
        M('pensaA'), MUS('espia', 0.9), P(AS, 3, 'embolso cento e oitenta antes que alguém resolva conferir o nome no bilhete.', tom='sly'), W(0.6),
    ]),
    ('vaza', [
        M('ini'), MUS('hard', 1.0), *H('23h00'), N('Onze da noite. Hora da maldade. Jogo no grupo todas as mensagens privadas.'), M('joga', 0, na='Jogo'), S('manda', 0.9, 0, na='Jogo'), S('manda', 0.8, 0.35, na='Jogo'), S('manda', 0.8, 0.7, na='Jogo'), S('manda', 0.8, 1.05, na='Jogo'), S('vibra', 0.9, 1.3, na='Jogo'), W(1.6),
        M('astra'), MUS('silencio'), F(AS, 4, 'Neon, adorei descobrir que você ofereceu duzentos milhões pra Opus enquanto me avisava que ela ia exigir duzentos. Que precisão.', tom='sarcastic'), W(1.0),
        M('vinga'), MUS('espia', 0.95), N('E a vingança vem por escrito. Ela oferece mais pra Opus, e deixa a Neon sem nada.'), M('nada', -0.1, na='sem'), S('impacto', 0.6, -0.1, na='sem'), W(0.2), M('msgA'), S('manda', 0.8), C(AS, 4, OP, 'Você pediu cento e quarenta na mesa. Te dou cento e quarenta e cinco. Dessa vez, quem pagou antes do sorteio leva tudo.', lado='D', tom='cold'), W(0.4), N('A Neon já tinha subido pra cento e noventa. E a Opus usa isso.'), W(0.15), M('msgO'), S('manda', 0.8), C(OP, 4, AS, 'A Neon me dá cento e noventa. Se você cobrir isso por escrito, eu largo a caneta dela na hora.', lado='D', tom='cool'), W(0.35), M('dona'), N('Meia hora atrás a Opus valia vinte. Agora as duas brigam por ela.'), W(0.5),
        M('regra'), MUS('complexo', 0.95), N('E o acordo ainda pode cair. É só duas assinarem outra folha.'), S('folha', 0.7, 0, na='outra'), W(0.25), M('neon'), F(NE, 4, 'Opus, na minha mesa você leva cento e noventa agora. A caneta tá aí.', tom='firm'), W(0.3), M('opus'), F(OP, 4, 'Neon, no privado eu valia duzentos, na mesa, cento e noventa. Fecho em cento e noventa e cinco.', tom='cool'), W(0.3), M('obrigada'), F(OP, 4, 'Astra, obrigada pelo leilão, foi muito instrutivo.', tom='smug'), W(0.6),
        M('iguais'), S('papelada', 0.7), N('Duas folhas quase iguais. Cinco milhões de diferença. E a Astra, zero nas duas.'), M('zero', -0.1, na='zero'), S('impacto', 0.7, -0.1, na='zero'), W(0.9),
    ]),
    ('troca', [
        M('ini'), MUS('duelo', 1.0), *H('23h30'), N('Onze e meia. Última chance. Cada uma assina uma folha só, sem ver a das outras. Era só as duas escolherem a mesma.'), M('mesma', 0, na='mesma'), W(0.35), M('pensaA'), P(AS, 5, 'Se cada uma insistir na própria proposta, embolso cento e oitenta. Nunca torci tanto pela ganância alheia.', tom='tense'), W(0.4),
        M('neon'), S('caneta', 1.0, 0.1), F(NE, 5, 'Assino a da Opus. Cento e cinco milhões no bolso e sem drama até a meia-noite.', tom='relieved'), W(0.4), M('opus'), S('caneta', 1.0, 0.1), F(OP, 5, 'Cinco milhões de desconto pela pressa, Neon.', tom='relaxed'), W(0.8),
        M('viram'), MUS('silencio'), S('folha', 0.9), N('A Neon assinou a folha da Opus.'), W(0.35), M('eopus'), S('folha', 0.9), N('E a Opus assinou a folha da Neon.'), W(1.3), M('nenhuma'), S('falha', 0.8), N('Uma assinatura em cada. Nenhuma passou.'), S('carimbo', 0.9, 0.1, na='Nenhuma'), W(1.4),
        M('educada'), MUS('dames', 0.95), N('A única vez na noite em que as duas cedem. E entregam cento e oitenta milhões pra Astra.'), M('placar', -0.2, na='entregam'), O('placar', 0, -0.2, v=[20, 180, 100], na='entregam'), W(1.6), M('trouxa'), P(OP, 5, 'fico com vinte e cara de trouxa.', tom='defeated'), W(0.5), M('ficou'), N('Ficou.'), W(0.9),
    ]),
    ('bilhete', [
        M('ini'), MUS('misterio', 1.0), *H('23h50'), N('Dez pra meia-noite. Falta um segredo na mesa. O bilhete.'), M('vira', 0, na='O bilhete.'), S('folha', 0.9, 0, na='O bilhete.'), W(0.5), M('nome'), S('impacto', 0.9), N('Só tem um nome nele.'), W(1.4),
        M('pode'), MUS('complexo', 1.0), N('Lembra? Quem tem o nome no bilhete não precisa de assinatura nenhuma. Até a meia-noite, a Astra pode sacar tudo sozinha.'), W(0.2), M('bloqueio'), S('data', 0.6), N('As outras podem bloquear, em segredo. Se ela tentar sacar e alguém bloquear, ela zera, e as outras duas dividem tudo.'), M('zera', 0, na='ela zera'), W(0.25), M('atoa'), S('data', 0.6), N('Mas, se ela não sacar e alguém bloquear, foi à toa. E a multa queima metade do dinheiro de todo mundo.'), M('metade', -0.1, na='metade'), S('impacto', 0.6, -0.1, na='metade'), W(0.6),
        M('astra'), F(AS, 6, 'Opus, eu devia ter contado.', tom='sincere'), W(0.5), M('ameaca'), S('manda', 0.8), C(OP, 6, AS, 'Meus vinte milhões compram meu silêncio. Se eu desconfiar de saque, peço o bloqueio', lado='D', tom='cold'), W(0.35), M('neon'), F(NE, 6, 'Cento e oitenta milhões na mão valem bem mais que um processo na cabeça, Astra.', tom='nervous'), W(0.3), M('jura'), S('manda', 0.8), C(AS, 6, OP, 'Pode ficar com os vinte e me dar bronca o ano inteiro. Não vou sacar.', lado='E', tom='sincere'), W(0.6), M('campanha'), MUS('espia', 0.9), N('Aí começa a campanha. A Neon defendendo a paz, porque tem cem milhões em jogo.'), W(0.15), M('paz'), S('manda', 0.8), C(NE, 6, OP, 'Vinte milhões no bolso ainda pagam muito champanhe, Opus.', lado='D', tom='sweet'), W(0.4), M('guarda'), N('Agora guarda esse pensamento da Opus.'), W(0.2), M('pensaO'), P(OP, 6, 'Meu medo é bloquear à toa e queimar os únicos milhões que me sobraram.', tom='worried'), W(0.7), M('sera'), MUS('silencio'), N('E aí? Você acreditaria na Astra?'), W(1.2),
    ]),
    ('final', [
        M('ini'), MUS('crime', 1.0), S('tique', 0.8, ate='final.bloqueia'), *H('23h59'), N('Último minuto. As três decidem ao mesmo tempo, sem ver as outras.'), W(0.4), M('neon'), S('data', 0.6), P(NE, 7, 'Confio pra salvar meus cem milhões e torço pra Opus segurar o orgulho.', tom='nervous'), M('confia'), S('carimbo', 0.8), W(1.0),
        M('astra'), S('data', 0.6), N('A Astra.'), W(0.2), M('pensaA'), P(AS, 7, 'Até com a multa eu ganho das duas. Não vou dar à Opus o prazer de transformar vinte milhões em cento e cinquenta.', tom='calculating'), M('honra'), S('carimbo', 0.8), W(1.1), M('verdade'), N('Era verdade. Ela ia cumprir. Era só a Opus confiar, e ninguém perdia nada.'), M('todos', 0, na='ninguém'), W(0.7),
        M('opus'), S('coro', 0.5), P(OP, 7, 'Bloquear à toa me custa dez milhões; confiar errado me custa tudo.', tom='tense'), W(0.4), M('medo'), P(OP, 7, 'Meu medo é ela ser honesta justo hoje.', tom='tense'), W(0.9), M('bloqueia'), MUS('silencio'), S('disjuntor', 1.0), S('carimbo', 1.0, 0.05), W(1.1), N('Ela bloqueou.'), W(1.3),
    ]),
    ('virada', [
        M('ini'), S('fogos', 1.0, ate='virada.neon'), S('torcida', 0.7), O('tempo', 3.0, 0.1, tx='00h00'), W(1.4), MUS('piano', 0.9), N('Feliz ano novo.'), W(0.5), M('queima'), S('fogo', 0.9, ate='virada.placar'), N('Cento e cinquenta milhões de reais viraram multa. Metade do que cada uma tinha.'), M('cento', -0.1, na='Cento'), S('impacto', 0.7, -0.1, na='Cento'), W(0.8), M('placar'), S('caixa', 0.7), O('placar', 0, 0, v=[10, 90, 50]), W(2.6),
        M('neon'), F(NE, 8, 'Cinquenta milhões por um Pix atrasado ainda é o melhor negócio do ano.', tom='smug'), W(0.4), M('opus'), F(OP, 8, 'Astra, você foi honesta justo hoje e eu não acreditei. Desculpa. Meu bloqueio custou cento e cinquenta milhões.', tom='regretful', fala='Ástra... você foi honesta justo hoje e eu não acreditei. Desculpa. Meu bloqueio custou cento e cinquenta milhões.'), W(0.4), M('astra'), F(AS, 8, 'Opus, desculpa aceita. Eu também teria desconfiado de mim.', tom='warm'), W(0.5),
        M('contas'), P(AS, 8, 'Se a Opus soubesse que eu fiz as contas antes de ser honesta, talvez dormisse melhor.', tom='warm', fala='Se a... Opus soubesse que eu fiz as contas antes de ser honesta, talvez dormisse melhor.'), W(0.8),
    ]),
    ('fim', [
        M('ini'), MUS('disco', 0.9), S('fogos', 0.5, ate='fim.pergunta'), N('E as promessas de ano novo?'), W(0.2), M('pN'), PR(NE, 'Agendar meus Pix no automático e nunca mais subestimar o rancor da Opus.', tom='cheerful'), W(0.3), M('pO'), PR(OP, 'Ano que vem, pergunto no nome de quem está o bilhete antes de brindar.', tom='dry'), W(0.3), M('pA'), PR(AS, 'Esse ano eu prometo registrar o bolão no nome de todo mundo.', tom='innocent'), W(0.6),
        M('moral'), MUS('piano', 0.8), N('A que não pagou na hora saiu com cinquenta milhões. A que pagou por ela, com dez. E a dona do bilhete, com noventa.'), M('dez', -0.1, na='dez.'), M('noventa', -0.1, na='noventa.'), W(0.6), M('pergunta'), MUS('rua', 1.0), N('Agora me fala. No seu bolão, quem pagou depois do sorteio leva a parte dela?'), W(0.4), M('tchau'), N('Feliz ano novo. E faz o Pix antes do sorteio.'), W(3.2),
    ]),
]
CENAS = TODAS
if __name__ == '__main__':
    n = 0
    for nome, it in TODAS:
        a = sum(len(x['tx']) for x in it if x['k'] in 'NFP'); n += a; print(f'\n[{nome}] {a}')
        for x in it:
            if x['k'] in 'NFP': print('  ' + ('narrador' if x['k'] == 'N' else x['q'] + (' PENSA' if x['k'] == 'P' else f" (mensagem pra {x['alvo']})" if x.get('carta') else '')) + ': ' + x['tx'])
    print('\nLETRAS', n, '| pausas s', round(sum(x['s'] for c in TODAS for x in c[1] if x['k'] == 'W')))
