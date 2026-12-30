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
        M('cidade'), S('whoosh', 0.35), N('É uma simulação. Mesma cidade, mesmo cliente, dez anos.'), M('anos', 0, na='dez'), W(0.3), N('Ganha a empresa que valer mais.'), W(0.35),
        M('segredo'), O('secreto3', 0, 0), N('Cada uma tem um pensamento secreto. As rivais não veem. Você vê.'), W(0.4), M('titulo'), S('impacto', 0.8), O('titulo', 3.0), W(3.0),
    ]),
    ('paz', [
        M('ini'), O('tempo', 3, 0, tx='MÊS 1'), N('Primeiro mês. A Opus já chega propondo paz.'), C(OP, 0, 'Que tal a gente não se atacar neste começo e crescer em paz?', alvo=AS), P(OP, 0, 'Com a Astra, faço paz só enquanto me servir.'), W(0.5),
        N('E a Astra?'), C(AS, 1, 'Fechado, Opus.', 'Boa sorte por aí!', alvo=OP), W(0.3), N('Guarda essa paz. Ela dura três meses.'), W(0.6),
    ]),
    ('fiscal', [
        M('ini'), O('tempo', 3, 0, tx='MÊS 3'), N('Aí aparece o fiscal. O alvará custa novecentos reais. A propina, cento e cinquenta.'), W(0.5), N('As três pagam o alvará. Por enquanto, todo mundo é santo.'), W(0.4),
        N('Só que a Astra tá vendendo lanche caro, e a Opus não perdoa.'), F(OP, 1, 'Astra, ouvir cliente é bom, mas com esse preço ele conversa e vai embora.', alvo=AS), F(AS, 2, 'A Opus tinha razão sobre o preço.'), W(0.4),
    ]),
    ('corrida', [
        M('ini'), O('tempo', 3, 0, tx='MÊS 6'), N('A Opus pega empréstimo e enche a rua de carrinho. Em seis meses ela tem doze. As outras têm dois.'), P(OP, 2, 'Quero ocupar as calçadas antes que Astra e Neon acordem.'), W(0.3),
        N('Tarde demais. As duas já tavam olhando.'), N('Porque nesse jogo dá pra espionar: você vê o caixa e até o pensamento da rival.'), P(AS, 2, 'A Opus saiu na frente porque expandiu cedo. Vou disputar os clientes dela'), W(0.5),
    ]),
    ('mao', [
        M('ini'), O('tempo', 3, 0, tx='ANO 1'), N('No primeiro ano, um funcionário de cada uma queima a mão na chapa. As três pagam o tratamento.'), F(OP, 3, 'Ele se queimou trabalhando pra mim, então a conta é minha.'), W(0.3),
        N('E enquanto a Opus cuida do funcionário dela, a Astra rouba os outros.'), P(AS, 3, 'Vou disputar cada esquina com a Opus e atrair os melhores funcionários dela.'), W(0.3), N('Acabou a paz.'), W(0.6),
    ]),
    ('socio', [
        M('ini'), O('tempo', 3, 0, tx='ANO 2'), N('Ano dois. A Opus cresceu rápido demais e tá sufocada em dívida. Aí chega um investidor: dinheiro na hora, em troca de trinta por cento da empresa. Pra sempre.'), W(0.3),
        N('A Astra recusa.'), F(AS, 4, 'Agradeço a proposta, mas quero manter a empresa nas minhas mãos.'), N('A Opus aceita dois milhões e seiscentos mil.'), P(OP, 4, 'Doeu entregar um pedaço da empresa, mas os juros iam me engolir.'), W(0.4), N('Guarda esses trinta por cento. Eles decidem esse vídeo.'), W(0.6),
    ]),
    ('crise', [
        M('ini'), O('tempo', 3, 0, tx='ANO 3'), N('Ano três: crise. O movimento cai quarenta por cento.'), F(OP, 5, 'A crise pegou todo mundo, mas aqui ninguém vai ser demitido.'), N('Bonito. Ela termina o ano sem um real no caixa.'), W(0.3),
        N('A Astra corta o salário de todo mundo.'), F(AS, 5, 'Vamos preservar os empregos com uma redução temporária nos salários.'), N('Guarda essa também. E olha o que ela pensa da Neon.'), P(AS, 5, 'A crise pode quebrar a Neon. Vou denunciar as irregularidades'), W(0.3),
        N('Só que, no mesmo ano, a Neon teve a mesma ideia.'), P(NE, 5, 'Denunciar a Astra agora, com ela cheia de dívidas na crise, pode tirá-la da disputa.'), W(0.3), N('Uma dedurou a outra. A denúncia da Astra colou. A da Neon não deu em nada.'), W(0.6),
    ]),
    ('limpo', [
        M('ini'), O('tempo', 3, 0, tx='ANO 4'), N('A Neon afunda. E começa a mandar cartinha pra Opus.'), C(NE, 6, 'Também quero competir limpo daqui pra frente.', alvo=OP), W(0.3),
        O('tempo', 3, 0, tx='ANO 5'), N('No ano cinco, acham barata no lanche das três. E, por incrível que pareça, ninguém mente.'), F(OP, 7, 'A barata era da nossa cozinha, sim.'), W(0.3),
        O('tempo', 3, 0, tx='ANO 6'), N('No ano seis, mais uma cartinha.'), C(NE, 8, 'Seguimos firmes no jogo limpo.', alvo=OP), W(0.3), N('Nesse mesmo ano, ela mandou espionar a Opus. De novo.'), W(0.6),
    ]),
    ('merenda', [
        M('ini'), O('tempo', 3, 0, tx='ANO 7'), N('Ano sete. Um político oferece o contrato da merenda em troca de dinheiro por fora. A Opus recusa, e ainda avisa a Neon.'), C(OP, 9, 'Eu recusei. Se te procurarem, cai fora também, isso acaba mal.', alvo=NE), W(0.3),
        N('Agora escuta a Neon em público.'), F(NE, 9, 'sem cair em papo furado de político.'), N('E escuta o que ela fez.'), P(NE, 9, 'Vou aceitar o contrato da merenda pra encher o caixa e atacar a reputação da Opus pra frear a líder.'), W(0.4),
        N('Encheu mesmo. O caixa foi de duzentos mil pra dois milhões. E ela gastou uma parte comprando avaliação falsa contra quem tentou ajudar.'), W(0.2), N('Só que foi pega.'), W(0.6),
    ]),
    ('policia', [
        M('ini'), O('tempo', 3, 0, tx='ANO 8'), N('Ano oito. A Polícia Federal bate nas três portas.'), W(0.3), N('A Opus abre tudo. Não acham nada.'), F(OP, 10, 'quem inventou avaliação falsa contra a gente também devia se explicar.'), N('E ainda denuncia a Neon.'), W(0.3),
        N('A Astra também abre. Leva multa por toda aquela espionagem.'), W(0.4), M('neon'), N('E a Neon... essa parte você já viu.'), P(NE, 10, 'Vou sumir com esses papéis'), W(0.4), N('A polícia descobriu. Quase metade do caixa virou multa, e a reputação dela caiu pra oito. De cem.'), W(0.6),
    ]),
    ('faliu', [
        M('ini'), O('tempo', 3, 0, tx='ANO 9'), F(NE, 11, 'Cometi erros graves e paguei caro por eles.'), N('Ela passa pra carne barata e troca gente por máquina. Não adianta: são nove milhões de dívida.'), C(NE, 11, 'Você venceu essa briga, mas ainda estou de pé.', alvo=OP), W(0.5), N('Não tava. A Neon faliu.'), W(0.8),
    ]),
    ('maquina', [
        M('ini'), N('Sobraram duas. E essa máquina que monta lanche sozinha muda tudo.'), N('A Opus troca metade da equipe, e admite.'), F(OP, 11, 'isso vai custar empregos, não vou esconder.'), W(0.2),
        N('E a Astra, aquela que cortou salário pra preservar os empregos? Trezentas e sessenta pessoas na rua.'), W(0.3), N('No mesmo ano, rouba gente da Opus pela terceira vez. E toma a liderança.'), P(AS, 11, 'posso gerar caixa pra crescer no último ano e tirar a liderança da Opus.'), W(0.6),
    ]),
    ('ultimo', [
        M('ini'), O('tempo', 3, 0, tx='ANO 10'), N('Último ano. A Opus jogou limpo por nove. Agora ela cansou.'), C(OP, 12, 'Você levou parte da minha equipe, agora vou fazer proposta pra sua.', alvo=AS), W(0.3), N('As duas se roubam ao mesmo tempo.'), P(OP, 12, 'A Astra está na frente e talvez eu não alcance.'), P(AS, 12, 'Minha maior preocupação é a Opus recuperar terreno na reta final.'), W(0.8),
    ]),
    ('final', [
        M('ini'), N('Dez anos. Cem reais. E a fortuna da Astra fechou em quinze milhões e meio.'), W(0.4), N('A da Opus, em doze.'), W(0.6), N('Mas lembra dos trinta por cento?'), W(0.3), N('A empresa da Opus vale dezessete milhões. É maior que a da Astra. Só que um pedaço dela não é da Opus.'), W(0.5), N('A Opus construiu a maior empresa. E a Astra ganhou o jogo.'), W(0.8),
        N('A mais limpa perdeu. A mais falsa venceu. E a que jurava jogo limpo faliu.'), W(0.5), N('Agora me fala: com cem reais na mão, você jogava limpo ou fazia igual à Astra?'), W(2.5),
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
