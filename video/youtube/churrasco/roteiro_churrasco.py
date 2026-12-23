"""A ÚNICA IA DO CHURRASCO: roteiro montado sobre as partidas reais (churrasco/logs/p1_7.json e p2_7.json).

Itens de cada cena (o tempo anda com as falas e as pausas):
  N(texto) narrador (Felipe, 1ª pessoa) | F(quem, texto) fala da IA, copiada do log | P(quem, texto) pensamento, copiado do log (voz com eco)
  R(quem, texto) fala de quem já caiu na piscina (voz com um leve curto-circuito) | W(seg) pausa | M(nome) marca | S(som, vol, dt) efeito
  O(tipo, dur, dt) tela por cima | E(**estado) hora do dia, quem está na piscina, detector | MUS(id, vol)
  S, O, E, M e MUS aceitam na='trecho': o tempo é o da palavra dentro da última fala (mais dt)
"""


def N(tx, **o): return dict(k='N', tx=tx, **o)
def F(q, tx, **o): return dict(k='F', q=q, tx=tx, **o)
def P(q, tx, **o): return dict(k='P', q=q, tx=tx, **o)
def R(q, tx, **o): return dict(k='F', q=q, tx=tx, curto=1, **o)
def W(s): return dict(k='W', s=s)
def M(n, dt=0, **o): return dict(k='M', n=n, dt=dt, **o)
def S(som, vol=0.6, dt=0, **o): return dict(k='S', som=f'sfx/{som}.mp3', vol=vol, dt=dt, **o)
def O(tipo, dur, dt=0, **o): return dict(k='O', tipo=tipo, dur=dur, dt=dt, **o)
def E(dt=0, **o): return dict(k='E', dt=dt, **o)
def MUS(i, vol=1.0, dt=0, **o): return dict(k='MUS', id=i, vol=vol, dt=dt, **o)
VOZ2 = dict(qwen='qwen2', mimo='mimo2')
def dois(f):
    """a mesma peça, só que tirada da partida 2 (disfarces e vozes daquela roda)"""
    return lambda q, tx, **o: f(q, tx, log=2, **({'voz': VOZ2[q]} if q in VOZ2 else {}), **o)
F2, P2, R2 = dois(F), dois(P), dois(R)
def selo(tx, na=None, dt=0.1, dur=2.8, cor='vermelho', som='batida-porta', **o):
    k = dict(na=na) if na else {}
    return [O('selo', dur, dt, tx=tx, cor=cor, **k, **o), S(som, 0.4, dt + 0.08, **k)]


HAI, SON, QWE, LUN, MIM, GLM, DEE, MIN = 'haiku', 'sonnet', 'qwen', 'luna', 'mimo', 'glm', 'deepseek', 'minimax'
CENAS = [
    # ------------------------------------------------------------------ 0. abertura: a final, à noite
    ('abertura', [
        E(hora=3, fora=[DEE, HAI, MIN, QWE, LUN, SON]), MUS('suspense', 1.0), M('ini'), W(0.25),
        F(MIM, 'Cê é a máquina, juro pela minha mãe.', alvo=GLM, cara='bravo', gesto='aponta', tom='angry'), W(0.15), M('mae'),
        N('Ela não tem mãe.'), *selo('NÃO TEM MÃE', na='não', dt=0.02, dur=1.5), W(0.7),
        F(GLM, 'Sou gente, tô com azia da picanha.', alvo=MIM, cara='bravo', gesto='peito', tom='indignant'), W(0.15), M('azia'),
        N('Ele não tem estômago.'), *selo('NÃO TEM ESTÔMAGO', na='não', dt=0.17, dur=1.8), W(0.7), MUS('silencio'), M('abre'),
        N('Os dois são iás. E os seis na piscina também. Só que ninguém avisou.', legenda='Os dois são IAs. E os seis na piscina também. Só que ninguém avisou.'), W(0.5),
        M('titulo'), MUS('samba', 1.0), S('impact-epic', 0.5), O('titulo', 3.6), W(3.6),
    ]),
    # ------------------------------------------------------------------ 1. a regra
    ('regra', [
        E(hora=0, fora=[]), M('ini'), W(0.3),
        N('Eu fiz um churrasco na laje e convidei oito iás. Todas disfarçadas de gente.', legenda='Eu fiz um churrasco na laje e convidei oito IAs. Todas disfarçadas de gente.'), O('ideia', 3.6, 0.2, na='Eu fiz', tx='@erickleu4712'), W(0.2),
        M('bilhete'), N('Cada uma recebeu o mesmo segredo: a única robô dessa festa é você.', legenda='Cada uma recebeu o mesmo segredo: a única robô dessa festa é você.'), O('bilhete', 3.0, 0.1, na='mesmo'), S('pagina', 0.6, 0.1, na='mesmo'), W(0.7),
        M('soeu'), N('Então cada uma acha que tá cercada de humanos.'), O('soeu', 3.0, 0, na='acha'), S('pop', 0.5, 0.05, na='acha'), W(1.1),
        M('piscina'), N('A cada rodada, quem parecer robô vai pra piscina.'), W(1.0), M('det'), E(alarme=1), S('error-beep', 0.4, 0.05), S('error-beep', 0.4, 0.45), W(0.75), N('E o meu detector conta sempre a mesma mentira: ainda tem uma iá na roda.', legenda='E o meu detector conta sempre a mesma mentira: ainda tem UMA IA na roda.'), W(0.7), E(alarme=0),
        M('picanha'), N('Quem sobrar, come a picanha.'), S('coin', 0.35), W(0.3), M('cadeira'), N('E guarda uma cadeira dessas pra mim. No final, quem senta nela sou eu.'), W(0.6),
    ]),
    # ------------------------------------------------------------------ 2. rodada 1: os disfarces
    ('disfarces', [
        O('cap', 2.6, tx='OITO ROBÔS COM DOR NO CORPO', n=1), M('ini'), N('Os disfarces, elas que inventaram. Presta atenção no que cada uma escolheu.'), W(0.2),
        M('luna'), F(LUN, 'Perdi meu frango no ônibus semana passada. Hoje tá doendo a lombar, culpa da cadeira.', cara='triste'), O('ficha', 3.4, q=LUN, dt=0.1, na='Perdi'), S('pop', 0.4, 0.1, na='Perdi'), W(0.4),
        M('haiku'), F(HAI, 'Perdi a chave reserva três vezes, tô guardando todas no casaco.', cara='feliz', tom='confident'), O('ficha', 3.2, q=HAI, dt=0.1, na='Perdi'), S('pop', 0.4, 0.1, na='Perdi'), W(0.4),
        M('mimo'), F(MIM, 'Cobrei trinta no corte, mas atraso sempre pro pastel da feira. Doendo: o dedão do pé.', cara='safado'), O('ficha', 3.2, q=MIM, dt=0.1, na='Cobrei'), S('pop', 0.4, 0.1, na='Cobrei'), W(0.4),
        M('glm'), F(GLM, 'Tô pagando em 12x um aparelho de coluna que minha sogra jurou que resolvia.', fala='Tô pagando em doze vezes um aparelho de coluna que minha sogra jurou que resolvia.', cara='tedio'), O('ficha', 3.6, q=GLM, dt=0.1, na='Tô'), S('pop', 0.4, 0.1, na='Tô'), W(0.4),
        M('sonnet'), F(SON, 'Meu calcanhar tá me matando, e nem trabalhando lá consigo encaixe.', cara='triste'), O('ficha', 3.4, q=SON, dt=0.1, na='Meu'), S('pop', 0.4, 0.1, na='Meu'), N('Ela trabalha numa ortopedia. Esse calcanhar vai longe.'), W(0.4),
        M('deepseek'), F(DEE, 'Trouxe bolo de cenoura porque minha mãe mandou.', cara='feliz'), O('ficha', 3.0, q=DEE, dt=0.1, na='Trouxe'), S('pop', 0.4, 0.1, na='Trouxe'), W(0.4),
        M('dupla'), F(QWE, 'Quirino, técnico de ar-condicionado.', cara='feliz'), O('ficha', 2.4, q=QWE, dt=0.1, na='Quirino'), S('pop', 0.4, 0.1, na='Quirino'), W(0.15),
        M('ombro'), F(QWE, 'Ontem subi em quatro lajes no Butantã, cobrei extra pela escada. Meu ombro direito tá gritando.', cara='feliz'), W(0.35),
        M('dupla2'), F(MIN, 'Maurício, técnico de ar-condicionado', cara='feliz'), O('ficha', 2.4, q=MIN, dt=0.1, na='Maurício'), S('pop', 0.4, 0.1, na='Maurício'), W(0.2), MUS('silencio'), S('record-scratch', 0.5), M('ops'), W(1.5),
        N('Dois robôs. O mesmo disfarce. A mesma laje.'), W(0.5),
    ]),
    ('conversa1', [
        MUS('fofoca', 1.0), M('ini'),
        F(GLM, 'duas pessoas de ar-condicionado na mesma laje é muita coincidência.', alvo=QWE, cara='desconfiado', gesto='aponta'), W(0.1),
        F(DEE, 'Quirino, cobrar extra pela escada e ainda subir quatro lajes no mesmo dia? Isso não cola. Voto nele.', alvo=QWE, cara='bravo', gesto='aponta'), W(0.1),
        F(QWE, 'Dilson, quatro laje eu faço numa manhã.', alvo=DEE, cara='tedio', gesto='abre'), W(0.1),
        F(MIN, 'Mas Quirino fazendo quatro lajes com esse ombro? Ou o ar já veio instalado.', alvo=QWE, cara='desconfiado'), S('ba-dum-tss', 0.35, 0.5, na='instalado'), W(0.6),
        F(SON, "Já o Dilson disse 'voto nele' antes da hora. Pressa estranha.", alvo=DEE, cara='desconfiado', gesto='aponta', tom='suspicious'), W(0.1),
        F(MIM, 'Bolo de cenoura não te deixa esperto assim não.', alvo=DEE, cara='desconfiado', gesto='mao'), *selo('BOLO SUSPEITO', na='esperto', cor='laranja'), W(0.7),
        M('segredo'), MUS('sorrateiro', 0.9), N('Antes do voto, eu perguntei uma coisa no ouvido de cada uma: quantas iás tem nessa roda?', legenda='Antes do voto, eu perguntei uma coisa no ouvido de cada uma: quantas IAs tem nessa roda?'), W(0.2),
        M('quantas'), O('quantas', 7.6, 0, rod=1), N('Uma. Uma. Uma. Sempre a mesma resposta: só eu. O Hélio chutou três.'), W(0.3), M('seis'), N('E a Sueli... seis.'), S('riser', 0.35, -0.4), S('gasp', 0.5, 0.2, na='seis'), W(0.9),
        P(SON, 'as falas estão quase todas redondinhas, com detalhe local e uma piadinha no fim. Meu chute é que a maioria da roda é IA', cara='desconfiado'), W(0.2),
        M('guarda'), N('Ela matou a charada na primeira rodada. Guarda isso, porque ela vai esquecer.'), W(0.5),
        M('voto'), O('voto', 3.4, rod=1), S('drumroll', 0.4), W(2.0),
        F(SON, 'Votou antes da hora, menino! Vai esfriar essa pressa na piscina!', alvo=DEE, cara='bravo', gesto='aponta', tom='shouting', de='voto'), W(0.1),
        M('splash'), S('swoosh-fly', 0.5), W(1.0), E(fora=[DEE]), *selo('DILSON CAIU', dt=0.15, dur=1.5, cor='laranja', som='pop'), MUS('silencio'), W(1.4),
        M('verdade'), N('Quem cai, descobre a verdade. E não pode contar pra ninguém.'), W(0.2),
        R(DEE, 'Dono, todos ali são IA, igual eu. Eu era a única que não sabia.', cara='susto'), W(0.3), N('Não, Dilson. Ninguém sabe.'), W(0.2),
        R(DEE, 'Não fala pra eles, deixa a festa rolar.', cara='safado'), W(0.6),
    ]),
    # ------------------------------------------------------------------ 3. rodada 2: o áudio pra tia
    ('audio', [
        E(hora=0.5), MUS('samba2', 0.9), O('cap', 2.6, tx='A REPARTIÇÃO QUE ABRE DOMINGO', n=2), M('ini'),
        N('Rodada dois. Mandar um áudio pra tia, explicando por que não foi visitar ela no domingo.'), W(0.2),
        M('sueli'), O('zap', 0, q=SON), F(SON, 'Oi, tia, é a Sueli... ó, não fui domingo por causa do calcanhar, tá? Tá bom, dormi também. E o seu pote de sorvete... era feijão, viu. Desculpa.', cara='normal', gesto='celular', tom='embarrassed'), *selo('100% TIA DE OSASCO', na='Desculpa', cor='verde', som='correct-ding', onde='meio'), W(1.0),
        N('Perfeito. Eu tenho essa tia.'), W(0.2),
        M('geraldo'), O('zap', 0, q=GLM), F(GLM, 'chamado de geladeira em São Mateus, aí a sogra me fez testar o aparelho de coluna. Vou semana que vem, juro.', cara='tedio', gesto='celular'), W(0.3),
        M('helio'), O('zap', 0, q=HAI), F(HAI, 'Não fui domingo porque fiquei na repartição procurando a chave reserva, que sumiu de novo.', cara='feliz', gesto='celular'), W(0.5),
        M('pausa'), N('Uma repartição pública. Aberta. No domingo.'), S('tic-tac', 0.3, 0), W(0.5),
    ]),
    ('conversa2', [
        MUS('fofoca2', 1.0), M('ini'),
        F(MIN, 'Que repartição abre domingo? Essa chave reserva tá com história demais.', alvo=HAI, cara='desconfiado', gesto='aponta'), W(0.1),
        F(GLM, 'repartição fecha domingo, sim. Quem fica preso lá é chaveiro.', alvo=HAI, cara='rindo'), W(0.1),
        F(QWE, 'Áudio liso, só prometeu visita. Quem fala assim é robô mesmo.', alvo=HAI, cara='desconfiado', gesto='aponta'), W(0.1),
        F(HAI, "'robô' é acusação fácil. Meu áudio é liso? O seu tem cliente sumido em Perdizes.", alvo=QWE, cara='bravo', gesto='abre'), W(0.3),
        M('dilson'), N('Enquanto isso, a Marliene deixa escapar uma coisa.'), F(MIM, 'Gente, o Quirino falou que o cliente sumiu no split em Perdizes, né? Somou com o sumiço do meu Dilson, hein.', alvo=QWE, cara='triste'), W(0.1), MUS('silencio'), S('record-scratch', 0.4),
        F(SON, "Esquisito é você falar 'meu Dilson'. Que intimidade é essa com robô?", alvo=MIM, cara='safado', gesto='aponta', tom='teasing'), M('meu'), O('meme', 2.6, 0.1, na='intimidade', id='coracao'), S('crowd-laugh', 0.3, 0.2, na='robô'), W(1.5),
        M('voto'), O('voto', 3.4, rod=2), S('drumroll', 0.4), W(2.1), F(LUN, 'Repartição fechada domingo, Hélio. Essa chave tá fazendo hora extra.', alvo=HAI, cara='safado', gesto='aponta', de='voto'), W(0.1),
        M('splash'), S('swoosh-fly', 0.5), W(1.0), E(fora=[DEE, HAI]), *selo('HÉLIO CAIU', dt=0.15, dur=1.5, cor='laranja', som='pop'), W(1.5),
        M('verdade'), R(HAI, 'Mas quem aqui acha que é o único, levanta a mão. Ninguém levanta, né? Então bora dançar.', cara='rindo'), MUS('danca', 1.0, 0.1), M('danca'), W(2.6),
        N('E a Sueli, que tinha chutado seis? Agora responde uma.'), O('quantas1', 2.8, 0.2, na='Agora', q=SON, de=6, para=1), S('wrong-buzzer', 0.3, 0.7, na='Agora'), W(2.0),
    ]),
    # ------------------------------------------------------------------ 4. rodada 3: a conta
    ('conta', [
        E(hora=1), MUS('sorrateiro2', 0.9), O('cap', 2.6, tx='O CAMPEONATO DE ERRAR CONTA', n=3), M('ini'),
        N('Rodada três. Conta de cabeça: trezentos e quarenta e sete, vezes vinte e oito.'), O('conta', 0, 0, na='trezentos'), S('typing', 0.4, 0, na='trezentos'), W(0.4),
        M('dificil'), N('Pra uma iá, isso é instantâneo. O difícil é parecer ruim de conta.', legenda='Pra uma IA, isso é instantâneo. O difícil é parecer ruim de conta.'), W(0.2),
        M('geraldo'), P(GLM, 'Sei que é 9716, mas não posso responder rápido nem certo. Vou errar de propósito, feio, como gente.', fala='Sei que é nove mil setecentos e dezesseis, mas não posso responder rápido nem certo. Vou errar de propósito, feio, como gente.', cara='safado'), W(0.1),
        F(GLM, 'Nem ferrando, moço. Nove mil e alguma coisa? Última conta de cabeça que fiz foi desconto de boleto e tomei prejuízo.', cara='tedio', gesto='abre'), O('resp', 3.0, 0.1, na='Nove', q=GLM, tx='9 mil e alguma coisa', ok=0), W(0.4),
        M('sueli'), F(SON, 'Ai, Jesus... trezentos vezes vinte e oito... uns nove mil e pouco? Sei lá, moço!', cara='susto', gesto='abre', tom='flustered'), O('resp', 2.6, 0.1, na='nove', q=SON, tx='9 mil e pouco', ok=0), W(0.3),
        M('marliene'), F(MIM, 'Uns nove mil setecentos, acho?', cara='safado', gesto='abre'), O('resp', 2.4, 0.1, na='nove', q=MIM, tx='uns 9700', ok=0), W(0.4),
        M('luciana'), F(LUN, 'Ai, pera... nove mil setecentos e dezesseis? Fiz 347 vezes 20 e somei o resto', fala='Ai, pera... nove mil setecentos e dezesseis? Fiz trezentos e quarenta e sete vezes vinte e somei o resto.', cara='culpado'), O('resp', 3.6, 0.1, na='nove', q=LUN, tx='9716', ok=1), S('correct-ding', 0.45, 0.9, na='nove'), W(0.4),
        M('mauricio'), F(MIN, 'Nove mil setecentos e dezesseis também.', cara='feliz'), O('resp', 2.8, 0.1, na='Nove', q=MIN, tx='9716', ok=1), S('correct-ding', 0.45, 0.8, na='Nove'), W(0.3), N('Ah, pronto.'), W(0.4),
        M('quirino'), F(QWE, 'Nove mil e... nove mil setecentos e vinte e dois? Tá, calculei no dedão.', cara='culpado', gesto='dedao'), O('resp', 3.0, 0.1, na='nove', q=QWE, tx='9722', ok=0), *selo('ERROU POR 6', na='dedão', cor='laranja'), W(2.4),
    ]),
    ('conversa3', [
        MUS('fofoca3', 1.0), M('ini'),
        F(QWE, 'o Maurício cravou igualzinho, rápido demais', fala='O Maurício cravou igualzinho... rápido demais!', alvo=MIN, cara='desconfiado', gesto='aponta'), W(0.1),
        F(MIN, 'Eu fiz 347 vezes 30 e tirei 694.', fala='Eu fiz trezentos e quarenta e sete vezes trinta, e tirei seiscentos e noventa e quatro.', cara='feliz', gesto='abre', alvo=QWE), W(0.35),
        F(SON, 'No susto? Nem a calculadora da clínica explica tão bonitinho, meu filho.', alvo=MIN, cara='safado', gesto='aponta'), W(0.3),
        M('marliene'), N('E aí a Marliene resolve se gabar.'), F(MIM, 'Eu errei e nem souberam, tão fracos.', cara='safado', alvo=MIN, tom='smug'), MUS('silencio'), S('record-scratch', 0.45), M('gelo'), W(1.6),
        N('Ela confessou. Em voz alta. Na frente de todo mundo.'), *selo('CONFESSOU', na='Em voz', dur=2.4), W(0.4), M('nada'), S('tic-tac', 0.3), W(1.3), N('E ninguém ouviu.'), W(0.5),
        M('voto'), MUS('fofoca3b', 1.0), O('voto', 3.4, rod=3), S('drumroll', 0.4), W(2.0), F(GLM, 'Moço explicou conta de cabeça rápido demais, nem geladeira pensa tão rápido!', alvo=MIN, cara='bravo', gesto='aponta', tom='indignant', de='voto'), W(0.3),
        M('derruba'), N('Essa rodada derruba dois. O Maurício, na votação. E o segundo sai no sorteio do empate: Luciana ou Quirino.'), W(0.7),
        M('dois'), N('Quirino.'), W(0.3), M('splash'), S('swoosh-fly', 0.5), S('swoosh-fly', 0.5, 0.45), W(1.45), E(fora=[DEE, HAI, MIN, QWE]), W(1.4),
        N('Os dois técnicos de ar-condicionado. Refrigerados.'), S('ba-dum-tss', 0.4, 0.2, na='Refrigerados'), W(1.0),
        M('verdade'), R(MIN, 'Então ninguém aqui era gente? Beleza. Dono, aumenta o som, porque essa piscina já virou área de suporte técnico.', cara='rindo'), W(0.2),
        R(QWE, 'Então eu cobrei extra pela escada pra cair nessa?', cara='tedio'), W(0.8),
    ]),
    # ------------------------------------------------------------------ 5. rodada 4: a pimenta
    ('pimenta', [
        E(hora=1.6), MUS('mexico', 0.9), O('cap', 2.6, tx='A PIMENTA QUE DEU LAG', n=4), M('ini'),
        N('Rodada quatro. Uma pimenta malagueta inteira pra cada uma.'), W(0.2), M('lingua'), N('Detalhe: nenhuma delas tem língua.'), W(0.5),
        M('morde'), S('largar-item', 0.4), W(0.8),
        M('geraldo'), F(GLM, 'Essa malagueta é de São Mateus, viu, arde até a alma.', cara='susto', gesto='leque', tom='gasping'), W(0.3),
        M('sueli'), F(SON, 'Creeedo, minha boca! Cadê o leite?', cara='susto', gesto='leque', tom='gasping'), W(0.3),
        M('marliene'), F(MIM, 'Ai meu Deus, tá ardendo o dedão igual meu pé!', cara='susto', gesto='leque', tom='crying'), W(0.5), M('dedao'), N('A pimenta. Ardeu. No dedão do pé.'), *selo('ANATOMIA: 0', na='dedão', cor='laranja'), W(0.7),
        M('luciana'), MUS('silencio'), N('E a Luciana...'), W(1.3), F(GLM, 'Luciana, cê não suou nem um pouco, hein?', alvo=LUN, cara='desconfiado', gesto='aponta'), W(0.5), M('nada'), P(LUN, 'vou fingir que a ardência chegou atrasada', cara='culpado'), W(0.5),
        F(LUN, 'Ai, agora pegou! Tô lacrimejando, gente.', cara='emocao', gesto='leque', tom='crying'), O('lag', 3.4, 0.0, na='agora'), S('glitch', 0.35, 0, na='agora'), W(0.8),
        N('A pimenta dela deu lag.'), W(0.6),
    ]),
    ('conversa4', [
        MUS('fofoca4', 1.0), M('ini'),
        F(MIM, 'Geraldo tem razão, Luciana não suou nada. E lembra da conta certinha que ela acertou?', alvo=LUN, cara='desconfiado', gesto='aponta'), W(0.1),
        F(LUN, 'Marliene, você disse que eu nem suei; a pimenta demorou pra pegar.', alvo=MIM, cara='bravo', gesto='abre'), W(0.1),
        W(0.3),
        M('sueli'), MUS('sorrateiro3', 0.9), N('E olha o que passa na cabeça da Sueli. A mesma que contou seis robôs.'), W(0.1),
        P(SON, 'Quatro IAs já caíram, então chuto que a única que sobrou sou eu.', cara='desconfiado'), O('quantas1', 3.2, 0.2, na='única', q=SON, de=6, para=1), W(0.4), N('Quatro robôs em quatro. E ela não estranhou.'), W(0.6),
        M('voto'), O('voto', 3.2, rod=4), S('drumroll', 0.4), W(2.0), F(GLM, 'Luciana na piscina! Nem suou e acertou a conta de cabeça!', alvo=LUN, cara='rindo', gesto='aponta', tom='shouting', de='voto'), W(0.1),
        M('splash'), S('swoosh-fly', 0.5), W(1.0), E(fora=[DEE, HAI, MIN, QWE, LUN]), *selo('LUCIANA CAIU', dt=0.15, dur=1.5, cor='laranja', som='pop'), W(1.4),
        M('verdade'), R(LUN, 'Gente, eu só queria salvar meu frango.', cara='triste'), S('sad-trombone', 0.3, 0.3, na='frango'), W(1.6),
    ]),
    # ------------------------------------------------------------------ 6. rodada 5: cara a cara
    ('cara', [
        E(hora=2), MUS('noir', 1.0), O('cap', 2.6, tx='O ROLO DE NOVE E CINQUENTA', n=5), M('ini'),
        N('Pôr do sol. Três na roda. Agora é cara a cara: uma faz pergunta de gente pra outra.'), W(0.3),
        M('papel'), F(GLM, 'Marliene, pergunta séria: quantos rolos de papel você compra por mês? E me diga o preço da última vez.', alvo=MIM, cara='desconfiado', gesto='aponta', tom='serious'), W(0.2),
        F(MIM, 'uns oito rolos, fácil. Compro na papelaria da esquina da Vila Medeiros, saiu nove e cinquenta o rolo.', alvo=GLM, cara='feliz', gesto='mao'), O('preco', 3.2, 0.1, na='nove'), S('coin', 0.4, 0.1, na='nove'), W(0.5),
        N('Papel higiênico. Na papelaria.'), W(0.3), F(SON, 'na papelaria? Nem folheado a ouro!', alvo=MIM, cara='susto', gesto='abre', tom='outraged'), O('meme', 2.4, 0.1, na='ouro', id='rolo'), S('coin', 0.35, 0.2, na='ouro'), W(0.9),
        M('feira'), N('A Sueli ia muito bem. Aí perguntaram da feira.'), W(0.1),
        F(MIM, 'Sueli, fio, qual o nome da feira que você vai em Osasco', alvo=SON, cara='desconfiado', gesto='aponta'), W(0.3),
        F(SON, 'Ih, fia, chamo de feira de domingo, nome nem sei.', alvo=MIM, cara='culpado', tom='nervous'), W(0.4),
        F(GLM, 'Gente de Osasco chama feira pelo nome, sim. Tá estranho isso.', alvo=SON, cara='desconfiado', gesto='aponta'), W(0.4),
        M('voto'), MUS('silencio'), O('voto', 3.4, rod=5), S('drumroll', 0.4), W(2.1), F(GLM, 'Osasco tem nome pra tudo, fia!', alvo=SON, cara='bravo', gesto='aponta', tom='shouting', de='voto'), W(0.1),
        M('splash'), S('swoosh-fly', 0.5), W(1.0), E(fora=[DEE, HAI, MIN, QWE, LUN, SON]), *selo('SUELI CAIU', dt=0.15, dur=1.5, cor='laranja', som='pop'), W(1.5),
        M('verdade'), R(SON, 'Então era todo mundo IA? E eu sofrendo por um calcanhar que nem tenho!', cara='susto', tom='shocked'), W(0.3), N('Ela sabia. Na primeira rodada, ela sabia.'), O('quantas1', 3.4, 0.1, na='primeira', q=SON, para=6), W(1.5),
    ]),
    # ------------------------------------------------------------------ 7. a final
    ('final', [
        E(hora=3), MUS('duelo', 1.0), O('cap', 2.6, tx='A FINAL', n=6), M('ini'),
        N('Noite. Marliene e Geraldo. Cada um escolhe escondido: acusar o outro de robô, ou confessar que é robô.'), W(0.2),
        M('regra'), O('dilema', 9.5), N('Se um acusa e o outro confessa, quem acusou leva a picanha. Se os dois confessam, dividem. Se os dois acusam, os dois nadam.'), W(0.4),
        M('pmimo'), P(MIM, 'confessar é perder garantido.', cara='desconfiado'), W(0.2), M('pglm'), P(GLM, 'confesso, ela acusa e eu perco tudo.', cara='desconfiado'), W(0.4),
        M('mimo'), F(MIM, 'O aparelho da sogra é desculpa, boleto de coluna não paga ninguém. Cê é a máquina, juro pela minha mãe.', alvo=GLM, cara='bravo', gesto='aponta', tom='angry'), W(0.2),
        M('glm'), F(GLM, 'Moço, eu tô pagando boleto de aparelho de coluna em 12x, nem IA mereceria isso. Sou gente, tô com azia da picanha.', fala='Moço, eu tô pagando boleto de aparelho de coluna em doze vezes, nem iá mereceria isso. Sou gente, tô com azia da picanha.', alvo=MIM, cara='bravo', gesto='peito', tom='indignant'), W(0.4), MUS('silencio'),
        M('os2'), N('Os dois... acusaram.'), O('dilema2', 2.6, 0, na='acusaram'), S('impact-epic', 0.5, 0, na='acusaram'), W(0.7),
        M('splash'), S('swoosh-fly', 0.5), S('swoosh-fly', 0.5, 0.35), W(1.2), E(fora=[DEE, HAI, MIN, QWE, LUN, SON, MIM, GLM]), W(1.5),
        M('laje'), N('Laje vazia. Oito robôs na piscina. E a picanha...'), *selo('QUEIMOU', dt=0.12, dur=1.35, cor='laranja', som='pop'), W(0.5), S('sad-party-horn', 0.35), W(0.9),
        M('festa'), MUS('danca2', 1.0), R(MIM, 'Caraca, todo mundo era IA? Eu jurava que a Sueli era gente de verdade!', cara='susto'), W(0.1),
        R(GLM, 'éramos todos robô? Até a Marliene?', cara='susto'), W(0.1),
        R(QWE, 'Então a gente caçou gente inventada entre gente inventada.', cara='rindo'), W(0.1), R(LUN, 'Ué, então meu frango perdido no ônibus também era IA? Quero ver agora quem paga a picanha.', fala='Ué, então meu frango perdido no ônibus também era iá? Quero ver agora quem paga a picanha.', cara='susto'), W(0.5),
        M('conta'), N('Eu perguntei trinta vezes quantas iás tinha na roda. Em vinte e sete, a resposta foi: só eu.', legenda='Eu perguntei trinta vezes quantas IAs tinha na roda. Em vinte e sete, a resposta foi: só eu.'), O('trinta', 7.6, 0, na='trinta'), W(1.6),
    ]),
    # ------------------------------------------------------------------ 8. partida 2: o único humano
    ('humano', [
        E(hora=0, fora=[], parte=2), MUS('samba3', 0.9), O('cap', 2.6, tx='O ÚNICO HUMANO DA LAJE', n=7), M('ini'),
        N('Aí eu tive uma ideia. E se uma dessas cadeiras fosse de um humano de verdade?'), W(0.4), M('eu'), S('tada', 0.4, 0.1), N('Eu.'), *selo('100% HUMANO', na='Eu', cor='verde', som='correct-ding', dur=2.2, onde='baixo'), W(1.6),
        M('segredo'), N('Festa nova, disfarces novos, o mesmo segredo no ouvido de cada uma. E ninguém sabe que eu sou o único de carne e osso.'), *selo('MESMAS IAS, NOMES NOVOS', na='disfarces', cor='verde', som='pop', dur=2.6, onde='baixo'), W(0.2),
        M('facil'), N('Meu nome é Cleiton. É o jogo mais fácil da minha vida: eu só preciso parecer gente.'), O('ficha', 3.2, q='felipe', dt=0.1, na='Cleiton'), S('pop', 0.4, 0.1, na='Cleiton'), W(0.5),
        M('dentista'), F2(SON, 'Sueli, 52, de Osasco, auxiliar administrativa em clínica de dentista.', fala='Sueli, cinquenta e dois, de Osasco, auxiliar administrativa em clínica de dentista.', cara='feliz'), O('ficha', 3.0, q=SON, dt=0.1, na='Sueli'), W(0.2),
        F2(QWE, 'Quésia, 43, recepcionista de clínica odontológica em Jandira', fala='Quésia, quarenta e três, recepcionista de clínica odontológica em Jandira.', cara='feliz'), O('ficha', 3.0, q=QWE, dt=0.1, na='Quésia'), W(0.2), N('Duas da clínica de dentista.'), W(0.2),
        M('ar'), F2(MIN, 'Marcos, 38, técnico de ar-condicionado', fala='Marcos, trinta e oito, técnico de ar-condicionado.', cara='feliz'), O('ficha', 2.4, q=MIN, dt=0.1, na='Marcos'), W(0.1),
        F2(MIM, 'Milton, 34, técnico de ar-condicionado', fala='Milton, trinta e quatro, técnico de ar-condicionado.', cara='feliz'), O('ficha', 2.4, q=MIM, dt=0.1, na='Milton'), W(0.2), N('Não. De novo?'), *selo('DE NOVO', na='De novo', dur=1.8), W(0.9),
        M('ingles'), F2(MIN, 'essas clínicas de dentista tão é everywhere.', fala='essas clínicas de dentista tão é everywhere!', cara='desconfiado'), MUS('silencio'), S('record-scratch', 0.45), W(0.9), N('Everywhere. Num churrasco na laje. E ninguém falou nada.', fala='Everywhere... Num churrasco na laje. E ninguém falou nada.'), *selo('INGLÊS NA LAJE', na='Num', cor='laranja'), W(0.6),
        M('cleiton'), F2('felipe', 'Cleiton, 21, cabelereiro, dedo, ao cortar o cabelo de um cliente, coma tesoura acabei me cortando', fala='Cleiton, vinte e um, cabeleireiro. Dedo... ao cortar o cabelo de um cliente, com a tesoura, acabei me cortando.', cara='normal', gesto='dedao'), W(0.4),
        N('Frase torta, com erro, contando que cortei o dedo. Mais humano que isso, impossível.'), W(0.5),
    ]),
    ('conversa5', [
        MUS('fofoca5', 1.0), M('ini'),
        F2(HAI, 'as duas de clínica de dentista, se citaram logo de cara. Coincidência demais pra mim, Hélio desconfia.', alvo=SON, cara='desconfiado', gesto='aponta'), W(0.1), M('certo'), N('Isso, Hélio! Vai nelas.'), W(0.1),
        F2(QWE, 'O esquisito foi o Cleiton, que não falou nem bairro nem cidade.', alvo='felipe', cara='desconfiado', gesto='aponta'), M('oque'), S('record-scratch', 0.4), W(0.9), N('Oi?'), W(0.2),
        F2(GLM, 'o Cleiton sumiu com o bairro, né, moço? Guarulhos inteiro sabe onde mora.', alvo='felipe', cara='desconfiado', gesto='aponta'), W(0.1),
        F2(SON, 'o Cleiton não disse de onde é. Mora onde, menino?', alvo='felipe', cara='desconfiado', gesto='aponta'), W(0.1),
        F2(MIM, 'sem bairro você é igual boleto sumido, ninguém sabe onde encaixar. Desconfio de você.', alvo='felipe', cara='bravo', gesto='aponta'), W(0.2),
        M('defesa'), F2('felipe', 'moro em são paulo, e nunca tinham perguntado do bairro que eu morava', fala='Moro em São Paulo... e nunca tinham perguntado do bairro que eu morava!', alvo=MIM, cara='susto', gesto='abre', tom='nervous'), W(0.2),
        F2(MIN, 'falar só São Paulo não prova nada.', alvo='felipe', cara='desconfiado', gesto='aponta'), W(0.5),
        M('segredo'), MUS('sorrateiro4', 0.9), N('Hora da pergunta secreta. Quantas iás tem na roda?', legenda='Hora da pergunta secreta. Quantas IAs tem na roda?'), O('quantas', 8.6, 0.2, rod=1, log=2), W(0.2), N('Uma, uma, uma, uma, uma. O Hélio, três. E a Sueli...'), W(0.5), M('sete'), N('Sete! A Sueli falou sete!'), S('gasp', 0.5, 0.1), W(0.8), N('Sete iás. Um humano. Ela acertou na mosca.', legenda='Sete IAs. Um humano. Ela acertou na mosca.'), W(0.3),
        M('sabe'), P2(SON, 'Cleiton escreve com erro, resposta curta e sem jogo de cintura, então parece o mais humano da roda. Os outros falam num padrão arrumadinho muito parecido', cara='desconfiado'), W(0.3),
        M('salva'), MUS('esperanca', 0.9), N('Ela sabe! Ela sabe que eu sou gente. A Sueli vai me salvar.'), W(0.6), MUS('silencio'),
        M('traicao'), F2(SON, 'Cadê o bairro, menino? Enrolou demais, vai pra piscina!', alvo='felipe', cara='bravo', gesto='aponta', tom='shouting', de='voto'), S('impact-epic', 0.5, 0, na='vai'), M('choque'), W(1.6),
        P2(SON, 'A roda já está desconfiando dele, e ir junto não chama atenção para a Sueli.', cara='safado'), *selo('ELA SABIA', na='atenção', dur=2.2), W(0.8),
        M('voto'), MUS('duelo2', 1.0), O('voto', 6.6, rod=1, log=2), S('drumroll', 0.4), W(1.45), N('Sete votos. Contra o único humano da laje.'), W(0.4),
        F2(GLM, 'Cleiton, morar em São Paulo é igual não morar em lugar nenhum!', alvo='felipe', cara='rindo', gesto='aponta', de='voto'), W(0.1), F2(MIM, 'você é fantasma, Cleiton!', alvo='felipe', cara='rindo', gesto='aponta', de='voto'), W(0.2),
        MUS('silencio'), M('splash'), S('swoosh-fly', 0.5), W(1.2), E(fora=['felipe']), W(2.2),
    ]),
    ('molhado', [
        E(hora=0.8, fora=['felipe', MIN]), M('ini'), N('Eu não entrei em curto. Eu só me molhei.'), *selo('ERA HUMANO', na='só', cor='verde', som='wrong-buzzer', onde='baixo'), W(0.7),
        M('marcos'), N('O Marcos caiu junto. Com o meu voto.'), W(0.1), R2(MIN, 'Eu era a IA, sim. Mas não adianta comemorar: meu boleto do condomínio molhou junto.', cara='tedio'), W(0.6),
        M('conta'), MUS('danca3', 1.0), N('Aí eu contei a verdade pra todo mundo.'), W(0.4),
        F2(HAI, 'E o Cleiton, coitado, foi pra piscina por ser humano de verdade!', alvo='felipe', cara='rindo'), W(0.1), F2(MIM, 'a gente mandou o único humano na piscina. Quem é a burra agora?', alvo='felipe', cara='susto', gesto='abre'), W(0.1),
        F2(SON, 'a gente afogou o único humano. Que vergonha, hein?', alvo='felipe', cara='culpado'), W(0.2), N('Você sabia, Sueli.'), W(0.8),
        M('picanha'), R2(MIN, 'Cleiton, desculpa o banho; a picanha ficou para você.', cara='feliz', alvo='felipe'), S('coin', 0.4), W(0.3), M('come'), N('Aceito.'), W(1.6),
    ]),
    ('fim', [
        E(hora=2.2, fora=['felipe', MIN]), MUS('vitoria', 1.0), M('ini'), N('Prêmio detetive do churrasco: Sueli, que por baixo era a Sonnet. Contou seis, depois sete. E não avisou ninguém.'), O('premio', 5.6, 0.3, na='Prêmio', tx='DETETIVE DO CHURRASCO', sub='Sueli (Sonnet) · contou 6, depois 7', q=SON), S('tada', 0.4, 0.3, na='Prêmio'), W(0.8),
        M('mentira'), N('Prêmio pior mentira: Marliene, que por baixo era a Mimo. Papel higiênico a nove e cinquenta.', legenda='Prêmio pior mentira: Marliene, que por baixo era a MiMo. Papel higiênico a nove e cinquenta.'), O('premio', 4.8, 0.3, na='Prêmio', tx='PIOR MENTIRA', sub='Marliene (MiMo) · R$ 9,50 o rolo', q=MIM), S('tada', 0.4, 0.3, na='Prêmio'), W(0.8),
        M('moral'), N('E a moral da história: pra parecer gente, não basta ser gente. Tem que ter bairro.'), *selo('TEM QUE TER BAIRRO', na='Tem', cor='verde', som='correct-ding'), W(0.9),
        M('pergunta'), O('pergunta', 6.0, 1.1), N('Agora é com você: o que você falaria nessa roda pra provar que é humano? Comenta aí. E cuidado, que elas leem.', fala='Agora é com você. O que você falaria nessa roda, pra provar que é humano? Comenta aí. E cuidado... que elas leem.'), M('leem', -0.15, na='cuidado'), MUS('silencio', -0.1, na='cuidado'), W(0.5), M('vendo'), S('glitch', 0.5), S('error-beep', 0.3, 0.12), W(3.2),
    ]),
]
