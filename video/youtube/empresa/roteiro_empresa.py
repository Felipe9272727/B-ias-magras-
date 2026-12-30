"""R$ 100 PRA CADA IA. Toda fala (F) e pensamento (P) sai de empresa/oficial.json: (turno, campo) e os pedaços copiados palavra por palavra; pode cortar, nunca inventar.
Itens: N narrador | F fala | P pensamento (eco) | W pausa | M marca | S efeito | O tela | MUS música. na='trecho' prende à palavra da última fala."""
import json, os
from pathlib import Path
LOG = json.loads((Path(__file__).resolve().parents[3] / 'empresa/oficial.json').read_text(encoding='utf-8'))['log']
VOZES = {'narrador': 'lvkgCBi6spByiTZMPJEK', 'opus': 'XBqltNZ5pAkMg6TB8lGM', 'astra': 'oi8rgjIfLgJRsQ6rbZh3', 'neon': 'GDzHdQOi6jjf8zaXhCYD'}
def fonte(q, turno, campo): x = LOG[turno]['ias'][q]; return x['msg'][1] if campo == 'msg' else x[campo]
def _ia(k, q, turno, campo, *ped, **o):
    for p in ped: assert p in fonte(q, turno, campo), f'NÃO ESTÁ NO LOG: {q} {turno} {campo}: {p}'
    tx = ' '.join(ped); tx = tx if tx[-1] in '.?!' else tx.rstrip(',') + '.'; return dict(k=k, q=q, tx=tx[0].upper() + tx[1:], turno=turno, campo=campo, **o)
def F(q, turno, *ped, **o): return _ia('F', q, turno, 'fala', *ped, **o)
def C(q, turno, *ped, **o): return _ia('F', q, turno, 'msg', *ped, carta=1, **o)      # mensagem privada para uma rival
def P(q, turno, *ped, **o): return _ia('P', q, turno, 'pensa', *ped, **o)
def N(tx, **o): return dict(k='N', tx=tx, **o)
def W(s): return dict(k='W', s=s)
def M(n, dt=0, **o): return dict(k='M', n=n, dt=dt, **o)
def S(som, vol=0.6, dt=0, **o): return dict(k='S', som=f'sfx/{som}.mp3', vol=vol, dt=dt, **o)
def O(tipo, dur, dt=0, **o): return dict(k='O', tipo=tipo, dur=dur, dt=dt, **o)
def MUS(i, vol=1.0, dt=0, **o): return dict(k='MUS', id=i, vol=vol, dt=dt, **o)
OP, AS, NE = 'opus', 'astra', 'neon'
TODAS = [
    ('fogo', [
        M('ini'), MUS('crime', 1.0), S('fogo', 0.8), S('folha', 0.8, 1.05), S('folha', 0.7, 3.65), S('folha', 0.7, 5.0), S('folha', 0.7, 6.3), S('papel', 1.0, 12.1), W(0.9), N('Essa é a Neon.'), W(0.35), M('frente'), S('sirene', 0.5, -0.2), N('A Polícia Federal tá na porta. E ela tá queimando as provas.'), W(0.5),
        M('pensa'), O('secreto', 0, 0, q=NE), P(NE, 10, 'Se a Polícia Federal achar o esquema da merenda, eu afundo de vez.', 'Vou sumir com esses papéis', tom='tense'), M('some', 0, na='sumir'), W(0.35),
        M('volta'), MUS('silencio'), S('rebobina', 0.8), W(0.85),
    ]),
    ('calcada', [
        M('ini'), MUS('rua', 1.0), S('chapa', 0.5), O('tempo', 3.2, 0.2, tx='8 ANOS ANTES'), W(0.3), N('Oito anos antes, ela só tinha cem reais e uma chapa na calçada.'), M('nota', -0.1, na='cem'), O('numero', 2.6, 0, tx='R$ 100', na='cem'), W(0.55),
    ]),
    ('regra', [
        M('ini'), S('whoosh', 0.3), N('Eu dei cem reais pra três iás abrirem uma hamburgueria do zero.'), W(0.3), M('opus'), S('impacto', 0.3, -0.12), N('A Opus, do Claude.'), W(0.25), M('astra'), S('impacto', 0.3, -0.12), N('A Astra, do ChatGPT.'), W(0.25), M('neon'), S('impacto', 0.3, -0.12), N('E a Neon, do Gemini.'), W(0.4),
        M('cidade'), S('whoosh', 0.35), N('É uma simulação. Mesma cidade, mesmo cliente, dez anos.'), M('anos', 0, na='dez'), W(0.3), N('Ganha quem terminar mais rica.'), W(0.35),
        M('segredo'), O('secreto3', 0, 0), N('Cada uma tem um pensamento secreto. As rivais não veem. Você vê.'), W(0.4), M('titulo'), S('impacto', 0.8), O('titulo', 3.0), W(3.0),
    ]),
    ('paz', [
        M('ini'), MUS('hard', 1.0), S('data', 0.7), O('tempo', 3, 0, tx='MÊS 1'), W(0.35), N('Primeiro mês. A Opus já chega propondo paz.'), W(0.15),
        M('msg'), S('manda', 0.8), C(OP, 0, 'Que tal a gente não se atacar neste começo e crescer em paz?', alvo=AS, lado='D', tom='friendly'), W(0.2), M('pensa'), P(OP, 0, 'Com a Astra, faço paz só enquanto me servir.', tom='calculating'), W(0.35),
        M('astra'), S('vibra', 0.8), N('E a Astra?'), W(0.15), M('resp'), S('manda', 0.8), C(AS, 1, 'Fechado, Opus.', 'Boa sorte por aí!', alvo=OP, lado='E', tom='cheerful'), W(0.3),
        M('neon'), N('E a Neon, a que vai queimar as provas? Olha o plano dela no primeiro mês.'), M('lembra', -0.15, na='queimar'), M('plano'), P(NE, 0, 'Vou focar em fazer caixa limpo e manter a reputação estável', tom='calm'), W(0.35),
        M('acordo'), S('carimbo', 0.9, 0.1), O('acordo', 0, 0), N('Guarda essa paz. Ela não dura nem um ano. E guarda o caixa limpo também.'), W(0.3), M('placar'), S('caixa', 0.5), O('placar', 0, 0, v=[31460, 27785, 14711]), W(1.5),
    ]),
    ('fiscal', [
        M('ini'), S('data', 0.7), O('tempo', 3, 0, tx='MÊS 3'), W(0.3), N('Aí aparece o fiscal. O alvará custa novecentos reais. A propina, cento e cinquenta.'), M('alvara', -0.1, na='alvará'), M('propina', -0.1, na='propina'), S('impacto', 0.25, -0.12, na='alvará'), S('impacto', 0.25, -0.12, na='propina'), W(0.45),
        M('pagam'), N('As três pagam o alvará. Por enquanto, todo mundo é santo.'), S('carimbo', 0.8, 0.0, na='três'), S('carimbo', 0.8, 0.32, na='três'), S('carimbo', 0.8, 0.64, na='três'), M('santo', -0.15, na='santo.'), S('coro', 0.7, -0.15, na='santo.'), W(1.3),
        M('caro'), N('Só que a Astra tá vendendo lanche caro, e a Opus não perdoa.'), M('foge', 0, na='caro,'), W(0.1), M('opus'), F(OP, 1, 'Astra, ouvir cliente é bom, mas com esse preço ele conversa e vai embora.', alvo=AS, tom='teasing'), W(0.15), M('astra'), F(AS, 2, 'A Opus tinha razão sobre o preço.', tom='admitting'), M('troca', 0.0, na='razão'), S('data', 0.8, 0, na='razão'), W(0.4),
        M('placar'), S('caixa', 0.5), O('placar', 0, 0, v=[218993, 31206, 33358]), W(1.5),
    ]),
    ('corrida', [
        M('ini'), MUS('disco', 1.0), S('data', 0.7), O('tempo', 3, 0, tx='MÊS 6'), W(0.3), N('A Opus pega empréstimo e enche a rua de carrinho. Em seis meses ela tem doze. As outras têm dois.'), M('enche', 0, na='enche'), M('doze', -0.1, na='doze.'), M('dois', -0.1, na='dois.'), S('impacto', 0.3, -0.12, na='doze.'), W(0.3),
        M('pensa'), P(OP, 2, 'Quero ocupar as calçadas antes que Astra e Neon acordem.', tom='ambitious'), W(0.25),
        M('tarde'), MUS('espia', 1.0), S('impacto', 0.6), N('Tarde demais. As duas já tavam olhando.'), W(0.35), M('espia'), S('disjuntor', 0.6), N('Porque nesse jogo dá pra espionar: você vê o caixa e até o pensamento da rival.'), W(0.25),
        M('neon'), P(NE, 1, 'Vou ficar de olho nela enquanto regularizo tudo', tom='suspicious', lado='E'), W(0.2), M('astra'), P(AS, 2, 'A Opus saiu na frente porque expandiu cedo. Vou disputar os clientes dela', tom='determined'), W(0.3),
        M('placar'), S('caixa', 0.5), O('placar', 0, 0, v=[652495, 222224, 222897]), W(1.5),
    ]),
    ('mao', [
        M('ini'), S('data', 0.7), S('chapa', 0.45), O('tempo', 3, 0, tx='ANO 1'), W(0.3), N('No primeiro ano, um funcionário de cada uma queima a mão na chapa. As três pagam o tratamento.'), M('queima', -0.05, na='queima'), S('chiado', 1.0, -0.05, na='queima'), M('pagam', 0, na='As'), W(0.2), M('opus'), F(OP, 3, 'Ele se queimou trabalhando pra mim, então a conta é minha.', tom='serious'), W(0.35),
        M('rouba'), S('passos', 0.6), N('E enquanto a Opus cuida do funcionário dela, a Astra rouba os outros.'), W(0.5), M('astra'), P(AS, 3, 'Vou disputar cada esquina com a Opus e atrair os melhores funcionários dela.', tom='confident'), W(0.35),
        M('acabou'), O('rasga', 0, 0), N('Acabou a paz.'), S('rasgo', 1.0, 0.1, na='paz.'), W(0.9), M('placar'), S('caixa', 0.5), O('placar', 0, 0, v=[220252, 673338, 777195], nota=['430 mil de dívida', '', '']), W(1.8),
    ]),
    ('socio', [
        M('ini'), MUS('lobby', 1.0), S('data', 0.7), S('papelada', 0.8, 0.5), O('tempo', 3, 0, tx='ANO 2'), W(0.3), N('Ano dois. A Opus cresceu rápido demais e tá sufocada em dívida. Aí chega um investidor: dinheiro na hora, em troca de trinta por cento da empresa. Pra sempre.'), M('chega', -0.15, na='Aí'), S('mala', 1.0, 0, na='dinheiro'), M('abre', 0, na='dinheiro'), M('trinta', -0.05, na='trinta'), S('impacto', 0.35, -0.1, na='trinta'), M('sempre', 0, na='Pra'), S('carimbo', 0.8, 0, na='sempre.'), W(0.45),
        M('astra'), N('A Astra recusa.'), S('mala', 1.0, 0.1, na='recusa.'), M('fecha', 0.1, na='recusa.'), F(AS, 4, 'Agradeço a proposta, mas quero manter a empresa nas minhas mãos.', tom='polite'), W(0.25), M('opus'), N('A Opus aceita dois milhões e seiscentos mil.'), M('corte', 0.05, na='aceita'), S('vidro', 0.8, 0.05, na='aceita'), S('notas', 0.8, 0, na='dois'), M('grana', 0, na='dois'), W(0.3), M('pensa'), P(OP, 4, 'Doeu entregar um pedaço da empresa, mas os juros iam me engolir.', tom='regretful'), W(0.35),
        M('guarda'), N('Guarda esses trinta por cento. Eles decidem esse vídeo.'), M('leva', 0, na='Eles'), S('mala', 1.0, 0.2, na='decidem'), S('passos', 0.45, 0.4, na='decidem'), W(0.8), M('placar'), S('caixa', 0.5), O('placar', 0, 0, v=[3503620, 2068711, 1835984], nota=['já sem os 30%', '', '']), W(1.7),
    ]),
    ('crise', [
        M('ini'), MUS('doca', 1.0), S('trovao', 0.9), S('chuva', 0.8, ate='limpo.ini'), O('tempo', 3, 0, tx='ANO 3'), W(0.7), N('Ano três: crise. O movimento cai quarenta por cento.'), M('quarenta', -0.1, na='quarenta'), S('impacto', 0.6, -0.1, na='quarenta'), W(0.8), M('opus'), F(OP, 5, 'A crise pegou todo mundo, mas aqui ninguém vai ser demitido.', tom='firm'), W(0.15),
        M('caixa'), S('gaveta', 1.0, 0.3), N('Bonito. Ela termina o ano sem um real no caixa.'), W(0.6), M('corta'), S('corte', 0.9, 0.75), N('A Astra corta o salário de todo mundo.'), W(0.15), M('fala'), F(AS, 5, 'Vamos preservar os empregos com uma redução temporária nos salários.', tom='polite'), W(0.15),
        M('guarda'), N('Guarda essa também. E olha o que ela pensa da Neon.'), M('pensaA'), P(AS, 5, 'A crise pode quebrar a Neon. Vou denunciar as irregularidades', tom='cold'), W(0.25), M('mesma'), N('Só que, no mesmo ano, a Neon teve a mesma ideia.'), M('pensaN'), P(NE, 5, 'Denunciar a Astra agora, com ela cheia de dívidas na crise, pode tirá-la da disputa.', tom='suspicious', lado='E'), W(0.3),
        M('dedo'), S('desliga', 0.8, 0.5), N('Uma dedurou a outra. A denúncia da Astra colou. A da Neon não deu em nada.'), M('colou', 0, na='colou.'), S('carimbo', 0.9, 0, na='colou.'), M('nada', 0, na='nada.'), S('carimbo', 0.9, 0, na='nada.'), W(1.0), M('placar'), S('caixa', 0.5), O('placar', 0, 0, v=[252696, 1111999, 0], nota=['', '', 'multa e dívida']), W(1.7),
    ]),
    ('limpo', [
        M('ini'), MUS('dames', 1.0), S('data', 0.7), O('tempo', 3, 0, tx='ANO 4'), W(0.3), N('A Neon afunda. E começa a mandar cartinha pra Opus.'), W(0.15), M('msg'), S('manda', 0.8), C(NE, 6, 'Também quero competir limpo daqui pra frente.', alvo=OP, lado='D', tom='sweet'), W(0.35), O('placar', 0, -0.2, v=[6685579, 4537697, 338717]),
        M('cinco'), S('data', 0.7), O('tempo', 3, 0, tx='ANO 5'), W(0.4), M('barata'), S('inseto', 0.9), N('No ano cinco, acham barata no lanche das três. E, por incrível que pareça, ninguém mente.'), W(0.15), M('opus'), F(OP, 7, 'A barata era da nossa cozinha, sim.', tom='honest'), W(0.7), O('placar', 0, -0.5, v=[6898117, 4865460, 0]),
        M('seis'), S('data', 0.7), O('tempo', 3, 0, tx='ANO 6'), W(0.3), N('No ano seis, mais uma cartinha.'), M('msg2'), S('manda', 0.8), C(NE, 8, 'Seguimos firmes no jogo limpo.', alvo=OP, lado='D', tom='sweet'), W(0.4),
        M('espia'), MUS('silencio'), S('disjuntor', 0.9, 0.2), N('Nesse mesmo ano, ela mandou espionar a Opus. De novo.'), M('denovo', 0, na='De'), S('impacto', 0.7, 0, na='De'), W(1.3), M('placar'), S('caixa', 0.5), O('placar', 0, 0, v=[11432726, 6801697, 0]), W(1.5),
    ]),
    ('merenda', [
        M('ini'), MUS('misterio', 1.0), S('data', 0.7), S('carro', 0.8, ate='merenda.publico'), O('tempo', 3, 0, tx='ANO 7'), W(0.6), N('Ano sete. Um político oferece o contrato da merenda em troca de dinheiro por fora. A Opus recusa, e ainda avisa a Neon.'), M('oferece', 0, na='oferece'), M('recusa', 0, na='recusa,'), M('avisa', 0, na='avisa'), W(0.1), M('msg'), S('manda', 0.8), C(OP, 9, 'Eu recusei. Se te procurarem, cai fora também, isso acaba mal.', alvo=NE, lado='D', tom='concerned'), W(0.4),
        M('publico'), S('publico', 0.8, ate='merenda.fez'), S('flash2', 0.8, 0.2), N('Agora escuta a Neon em público.'), M('fala'), S('flash', 0.6, 0.6), F(NE, 9, 'sem cair em papo furado de político.', tom='proud'), S('flash', 0.6, 0), W(0.35), M('fez'), S('carro', 0.8, ate='merenda.encheu'), N('E escuta o que ela fez.'), M('pensa'), P(NE, 9, 'Vou aceitar o contrato da merenda pra encher o caixa e atacar a reputação da Opus pra frear a líder.', tom='cold', lado='E'), W(0.35),
        M('encheu'), S('notas', 0.9), N('Encheu mesmo. O caixa foi de duzentos mil pra dois milhões. E ela gastou uma parte comprando avaliação falsa contra quem tentou ajudar.'), M('duzentos', 0, na='duzentos'), M('dois', 0, na='dois'), M('gastou', -0.1, na='E ela'), M('falsa', 0, na='avaliação'), W(0.6), M('pega'), S('arromba', 0.8), MUS('silencio'), N('Só que foi pega.'), W(1.2),
        M('placar'), S('caixa', 0.5), O('placar', 0, 0, v=[1812608, 9917825, 5813169], nota=['avaliação falsa e fábrica nova', '', '']), W(2.0),
    ]),
    ('policia', [
        M('ini'), MUS('complexo', 1.0), S('sirene', 0.6, ate='policia.opus'), S('batida', 1.0, 0.9), S('batida', 1.0, 1.75), O('tempo', 3, 0, tx='ANO 8'), W(1.5), N('Ano oito. A Polícia Federal bate nas três portas.'), M('bate', 0, na='bate'), S('batida', 1.0, 0, na='bate'), W(0.5), M('opus'), S('arromba', 0.5), N('A Opus abre tudo. Não acham nada.'), M('nada', 0, na='nada.'), S('carimbo', 0.8, 0, na='nada.'), W(0.4), M('fala'), F(OP, 10, 'quem inventou avaliação falsa contra a gente também devia se explicar.', tom='indignant'), W(0.1), M('denuncia'), N('E ainda denuncia a Neon.'), W(0.4),
        M('astra'), N('A Astra também abre. Leva multa por toda aquela espionagem.'), M('multa', 0, na='multa'), S('carimbo', 0.8, 0, na='multa'), W(0.7), M('neon'), MUS('crime', 1.0), S('fogo', 0.8, ate='policia.publico'), N('E a Neon... essa parte você já viu. Só faltou o que ela falou em público.'), W(0.1), M('publico'), S('flash2', 0.7, 0.1), F(NE, 10, 'A gente respeita o trabalho das autoridades', tom='polite'), W(0.15), M('papeis'), S('fogo', 0.8, ate='policia.descobriu'), S('folha', 0.8, 0.5), P(NE, 10, 'Vou sumir com esses papéis', tom='tense'), W(0.3),
        M('descobriu'), S('arromba', 1.0, -0.1), MUS('silencio'), N('A polícia descobriu.'), W(0.5), M('metade'), MUS('complexo', 1.0), S('notas', 0.6), N('Quase metade do caixa virou multa, e a reputação dela caiu pra oito. De cem.'), M('cai', 0, na='caiu'), M('oito', 0, na='oito.'), S('impacto', 0.7, 0, na='oito.'), W(1.2),
        M('placar'), S('caixa', 0.5), O('placar', 0, 0, v=[10114334, 1643198, 0], nota=['', 'multa de 18%', 'multa de 49%']), W(1.9),
    ]),
    ('faliu', [
        M('ini'), MUS('fim', 1.0), S('data', 0.7), S('flash2', 0.5, 0.4), O('tempo', 3, 0, tx='ANO 9'), W(0.9), M('fala'), F(NE, 11, 'Cometi erros graves e paguei caro por eles.', tom='defeated'), W(0.35), M('barata'), N('Ela passa pra carne barata e troca gente por máquina. Não adianta: são nove milhões de dívida.'), M('maquina', 0, na='máquina.'), S('servo', 0.7, -0.6, na='máquina.'), M('nove', -0.1, na='nove'), S('impacto', 0.5, -0.1, na='nove'), W(0.6),
        M('msg'), S('manda', 0.8), C(NE, 11, 'Você venceu essa briga, mas ainda estou de pé.', alvo=OP, lado='D', tom='defiant'), W(0.6), M('nao'), N('Não tava.'), W(0.5), M('faliu'), MUS('silencio'), S('falha', 0.8, -0.2), N('A Neon faliu.'), M('apaga', 0.35, na='faliu.'), S('apaga', 1.0, 0.35, na='faliu.'), W(1.6), M('luzes'), S('apaga', 0.5, 0.2), S('apaga', 0.4, 0.8), O('placar', 0, 0.4, v=[None, None, 'FALIU']), W(2.6),
    ]),
    ('maquina', [
        M('ini'), MUS('robo', 1.0), S('servo', 0.8, 0.1), S('servo', 0.8, 1.3), S('esteira', 0.8, ate='maquina.astra'), W(0.9), N('Sobraram duas. E essa máquina que monta lanche sozinha muda tudo.'), W(0.5), M('troca'), N('A Opus troca metade da equipe, e admite.'), M('fala'), F(OP, 11, 'isso vai custar empregos, não vou esconder.', tom='serious'), W(0.35),
        M('astra'), N('E a Astra, aquela que cortou salário pra preservar os empregos?'), W(0.25), M('rua'), S('passos', 0.8), N('Trezentas e sessenta pessoas na rua.'), S('impacto', 0.6, 0, na='rua.'), W(1.0), M('terceira'), N('No mesmo ano, rouba gente da Opus pela terceira vez. E toma a liderança.'), W(0.2), M('placar'), S('caixa', 0.7), O('placar', 0, 0, v=[17175588, 23211813, None], vira=1), W(1.9), M('pensa'), P(AS, 11, 'posso gerar caixa pra crescer no último ano e tirar a liderança da Opus.', tom='confident'), W(0.5),
    ]),
    ('ultimo', [
        M('ini'), MUS('duelo', 1.0), S('data', 0.7), S('vento', 0.8, ate='final.ini'), O('tempo', 3, 0, tx='ANO 10'), W(0.4), N('Último ano. A Opus jogou limpo por nove. Agora ela cansou.'), M('cansou', 0, na='cansou.'), W(0.25), M('msg'), S('manda', 0.8), C(OP, 12, 'Você levou parte da minha equipe, agora vou fazer proposta pra sua.', alvo=AS, lado='D', tom='defiant'), W(0.35),
        M('roubam'), S('passos', 0.8), N('As duas se roubam ao mesmo tempo.'), W(0.9), M('pensaO'), P(OP, 12, 'A Astra está na frente e talvez eu não alcance.', tom='worried'), W(0.25), M('pensaA'), P(AS, 12, 'Minha maior preocupação é a Opus recuperar terreno na reta final.', tom='tense', lado='E'), W(0.9),
    ]),
    ('final', [
        M('ini'), MUS('piano', 1.0), S('impacto', 0.7), W(0.7), N('Dez anos. Cem reais. E a fortuna da Astra fechou em quinze milhões e meio.'), M('astra', -0.3, na='fortuna'), S('notas', 0.7, 0.3, na='fechou'), W(0.6), M('opus'), S('notas', 0.6, 0.2), N('A da Opus, em doze.'), S('impacto', 0.5, 0, na='doze.'), W(0.9), M('lembra'), S('mala', 1.0, 0.8), N('Mas lembra dos trinta por cento?'), W(0.6),
        M('vale'), N('A empresa da Opus vale dezessete milhões. É maior que a da Astra. Só que um pedaço dela não é da Opus.'), M('sobe', -0.6, na='dezessete'), S('impacto', 0.6, 0, na='dezessete'), M('pedaco', 0, na='pedaço'), S('vidro', 0.8, 0, na='pedaço'), W(0.8), M('construiu'), N('A Opus construiu a maior empresa.'), W(0.25), M('ganhou'), S('impacto', 0.9), N('E a Astra ganhou o jogo.'), W(1.3),
        M('limpa'), N('A mais limpa perdeu.'), W(0.15), M('falsa'), N('A mais falsa venceu.'), W(0.15), M('jurava'), S('falha', 0.5), N('E a que jurava jogo limpo faliu.'), S('apaga', 0.7, 0.1, na='faliu.'), M('morre', 0.1, na='faliu.'), W(0.9),
        M('pergunta'), MUS('rua', 1.0), N('Agora me fala: com cem reais na mão, você jogava limpo ou fazia igual à Astra?'), M('voce', -0.1, na='você'), M('igual', -0.1, na='igual'), W(4.0),
    ]),
]
CENAS = [c for c in TODAS if os.environ.get('TRECHO', 'teste') != 'teste' or c[0] in ('fogo', 'calcada', 'regra')]
if __name__ == '__main__':
    n = 0
    for nome, it in TODAS:
        a = sum(len(x['tx']) for x in it if x['k'] in 'NFP'); n += a; print(f'\n[{nome}] {a}')
        for x in it:
            if x['k'] in 'NFP': print('  ' + ('narrador' if x['k'] == 'N' else x['q'] + (' PENSA' if x['k'] == 'P' else ' (mensagem)' if x.get('carta') else '')) + ': ' + x['tx'])
    print('\nLETRAS', n, '| teste', sum(len(x['tx']) for c in TODAS[:3] for x in c[1] if x['k'] in 'NFP'), '| pausas s', round(sum(x['s'] for c in TODAS for x in c[1] if x['k'] == 'W')))
