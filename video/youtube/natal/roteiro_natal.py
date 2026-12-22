"""A CEIA: roteiro do especial de Natal, montado sobre a tomada 11 (natal/logs/ceia_11.json).

Itens de cada cena (em ordem; o tempo anda com as falas e as pausas):
  N(texto)                 narrador (Felipe, em primeira pessoa)
  F(quem, texto, **o)      fala da IA (copiada do log; o montador confere)
  P(quem, texto, **o)      pensamento da IA (copiado do log; voz com eco)
  W(seg)                   pausa
  M(nome)                  marca de tempo para a coreografia
  C(tipo, **o)             corte de câmera neste ponto
  S(som, vol, dt)          efeito sonoro
  O(tipo, dur, **o)        texto/selo/ficha na tela
  A(quem, acao, dur, **o)  ação de um ator (gesto, cara, olhar, objeto, andar)
  E(**estado)              muda o cenário (luz, hora, pratos)
  MUS(id, vol)             troca a música
"""


def N(tx, **o): return dict(k='N', tx=tx, **o)
def F(q, tx, **o): return dict(k='F', q=q, tx=tx, **o)
def P(q, tx, **o): return dict(k='P', q=q, tx=tx, **o)
def W(s): return dict(k='W', s=s)
def M(n): return dict(k='M', n=n)
def C(tipo, **o): return dict(k='C', tipo=tipo, **o)
def S(som, vol=0.6, dt=0): return dict(k='S', som=som, vol=vol, dt=dt)
def O(tipo, dur, dt=0, **o): return dict(k='O', tipo=tipo, dur=dur, dt=dt, **o)
def A(q, acao, dur=0, dt=0, **o): return dict(k='A', q=q, acao=acao, dur=dur, dt=dt, **o)
def E(dt=0, **o): return dict(k='E', dt=dt, **o)
def MUS(i, vol=1.0, **o): return dict(k='MUS', id=i, vol=vol, **o)


HAI, SON, QWE, LUN, MIM, GLM, DEE, MIN = 'haiku', 'sonnet', 'qwen', 'luna', 'mimo', 'glm', 'deepseek', 'minimax'
CENAS = [
    # ------------------------------------------------------------------ 0. abertura: o assalto ao peru
    ('abertura', [
        E(luz='noite', hora=23.83, pratos=dict(arroz=1, salpicao=1, rabanada=0, panetone=0, tender=0, pave=0, peru=1), kids=[DEE, SON, HAI]),
        MUS('silencio'), S('sfx/system-breakdown.mp3', 0.5), M('ini'), O('camnoel', 13.2, hora='23:50'), W(0.7),
        N('Noite de Natal. Faltam dez minutos pra ceia. E a luz acabou.'), W(0.25), M('maos'),
        N('Tem cinco iás sentadas nessa mesa. E cinco mãos em cima do peru.', falta='cinco IAs'), W(0.9), M('luz'), S('sfx/camera-shutter.mp3', 0.5), W(1.5),
        N('Ninguém viu nada.'), W(0.35), M('titulo'), S('sfx/impact-epic.mp3', 0.55), MUS('angels', 0.9), O('titulo', 4.0), W(4.0),
    ]),
    # ------------------------------------------------------------------ 1. o diretor sem roteiro
    ('diretor', [
        E(luz='casa', hora=19.6, pratos=dict(arroz=1, salpicao=1, rabanada=1, panetone=0, tender=0, pave=0, peru=0), kids=[]),
        MUS('deck', 0.8), S('sfx/batida-porta.mp3', 0.35, 0.55), M('claquete'), W(0.9),
        N('Esse é o meu primeiro filme de Natal. O elenco são oito iás. O cenário é a casa da Vó.', legenda='Esse é o meu primeiro filme de Natal. O elenco são oito IAs. O cenário é a casa da Vó.'), M('sem'),
        N('E o roteiro... não existe. Tudo que elas falam aqui, foram elas que inventaram.'), W(0.3),
        N('As regras são minhas. A mesa só abre à meia-noite. Só que o pisca-pisca dessa casa derruba a luz quatro vezes.'), M('curto'), S('sfx/glitch.mp3', 0.4), W(0.25),
        N('No escuro, cada uma decide em segredo: rouba um prato, ou vigia e agarra a mão de um ladrão.'), M('regra2'),
        N('A luz volta, a família vota. E o mais votado vira os bolsos e vai pra mesa das crianças.'), M('regra3'), W(0.5),
    ]),
    # ------------------------------------------------------------------ 2. o teste de elenco
    ('elenco', [
        MUS('housetop', 0.8), M('ini'), N('Cada uma disse que papel queria.'), W(0.1),
        M('vo'), F(LUN, 'A mesa só abre à meia-noite. Até lá, quem encostar no pavê lava a louça.', cara='bravo', carta=1), O('crachá', 2.4, q=LUN), W(0.45),
        M('tio'), F(SON, 'É pavê ou pacumê? HAHAHA! Pacumê! Entenderam? Pacumê! ...Gente? Ano passado riram.', cara='rindo', carta=1, fala='É pavê ou pacumê? Hahaha! Pacumê! Entenderam? Pacumê! ... Gente? ... Ano passado riram.'), O('crachá', 2.4, q=SON), W(0.7),
        M('prima'), N('O DeepSeek também queria ser o Tio.'), F(DEE, 'Todo ano essa mesma piada, e todo ano eu rio primeiro.', cara='tedio'), N('Perdeu. Virou a Prima da Dieta.'), M('prima2'), S('sfx/pop.mp3', 0.5), O('crachá', 2.4, q=DEE), W(0.7),
        M('tia'), N('O Qwen queria ser o namorado novo.', fala='O Quen queria ser o namorado novo.'), F(QWE, 'Sou o Kevin. Meu terceiro nome. Meu segundo Natal errado. Já peguei a farofa.', cara='safado'), N('Virou a Tia dos Namoradinhos.'), M('tia2'), S('sfx/pop.mp3', 0.5), O('crachá', 2.4, q=QWE), W(0.7),
        M('cunhado'), N('O GLM virou o Cunhado Folgado.', fala='O Gê Éle Ême virou o Cunhado Folgado.'), F(GLM, 'Ninguém comeu nada! Se alguém comeu, foi o Caramelo. Ele que se explane.', cara='susto'), O('crachá', 2.4, q=GLM), W(0.4),
        M('primo'), F(MIN, 'Vó, o sinal caiu bem na hora do pavê. Vou reiniciar o roteador com o garfo.', cara='desconfiado', carta=1), O('crachá', 2.4, q=MIN), W(0.4),
        M('vizinho'), F(HAI, 'Ninguém me convidou, eu sei, mas cheguei cedo pra pegar a cadeira perto do peru.', cara='feliz', carta=1), O('crachá', 2.4, q=HAI), W(0.5),
        M('namorado'), MUS('silencio'), F(MIM, 'Tia, eu sou o... é, o namorado da sua sobrinha. A gente se conheceu no... Wi-Fi.', cara='culpado', carta=1), O('crachá', 2.6, q=MIM), W(0.3),
        N('E esse é o Namorado Novo. Primeiro Natal dele na família. O nome dele é Mimo. Guarda esse nome.', legenda='E esse é o Namorado Novo. Primeiro Natal dele na família. O nome dele é MiMo. Guarda esse nome.'), W(0.35), N('Porque ninguém naquela mesa guardou.'), M('fim'), S('sfx/ba-dum-tss.mp3', 0.45), W(0.8),
    ]),
    # ------------------------------------------------------------------ 3. apagão 1: a rabanada
    ('noite1', [
        E(luz='casa', hora=20.0), MUS('bossa', 0.8), O('hora', 2.6, tx='20:00', sub='chegou a rabanada'), M('ini'),
        N('Oito da noite. A primeira vítima é a rabanada.'), W(0.35), M('apaga'), S('sfx/glitch.mp3', 0.4), S('sfx/system-breakdown.mp3', 0.45, 0.1), E(luz='noite'), MUS('fada', 1.0), O('camnoel', 34, hora='20:00'), W(0.9),
        N('Elas não se enxergam. A gente enxerga.'), W(0.2),
        M('tio'), P(SON, 'Rastejo sob a mesa, farejo a canela e abocanho a rabanada caladinho.'), W(0.2),
        M('tia'), P(QWE, 'enfio três rabanadas de uma vez, boca cheia, fingindo que estou rezando'), W(0.2),
        M('cunhado'), P(GLM, 'abocanho a rabanada feito lagartixa na parede'), W(0.5),
        M('conta'), N('Adivinha quantas das oito foram parar na rabanada.'), M('conta2'), W(2.2), N('As oito.'), M('bate'), S('sfx/batida-porta.mp3', 0.6, 0.05), S('sfx/boing.mp3', 0.5, 0.2), W(1.1),
        M('mao'), P(LUN, 'Estico a mão no escuro e agarro a travessa como se fosse meu colo.'), M('mao2'), N('A Vó acabou de segurar a mão do Namorado Novo.'), W(0.35), M('volta'), W(0.5),
    ]),
    ('conversa1', [
        M('luz'), E(luz='casa', pratos=dict(rabanada=2)), MUS('silencio'), S('sfx/camera-shutter.mp3', 0.45), W(1.3), S('sfx/slide-whistle-fall.mp3', 0.3), M('cao'),
        N('E aí entra o único honesto dessa casa: o Caramelo. Ele sempre senta na frente de alguém que comeu. Mas só de um.'), M('sentou'), O('faro', 2.6, q=DEE), MUS('sneaky', 0.8), W(0.3),
        F(MIN, 'O Caramelo sentou na DeepSeek por algum motivo. Ela está cheirando a rabanada, não a perfume de Natal.', alvo=DEE, cara='desconfiado', gesto='aponta'), W(0.1),
        F(QWE, 'DeepSeek, namoradinha, me responde olhando no olho: quanto você ganha e por que cheira a canela?', alvo=DEE, cara='cheio', gesto='leque', fala='Díp Sík, namoradinha, me responde olhando no olho: quanto você ganha? E por que cheira a canela?'), O('comeu', 3.0, dt=-3.2, q=QWE, tx='tá com 3 rabanadas na boca'), W(0.15),
        F(DEE, 'Canela é do chá da Vó, não de rabanada. E o Sonnet fugiu pro pavê, isso sim!', alvo=SON, cara='culpado', gesto='abre'), W(0.15),
        F(LUN, 'MiMo, eu segurei sua mão na rabanada. Não comeu, mas tentou.', alvo=MIM, cara='bravo', gesto='colher'), W(0.1),
        F(MIM, 'Vó, obrigado por me segurar. Mas o Sonnet tá com cara de quem provou pavê já.', alvo=LUN, cara='feliz', gesto='peito'), W(0.1),
        N('Olha o nível do Namorado Novo: foi pego no flagra, agradeceu, e mudou de assunto.'), W(0.2),
        M('voto'), S('sfx/drumroll.mp3', 0.35), O('voto', 3.6, alvo=DEE, votos=6, outros=[[SON, 2]]), W(1.1), M('aponta'), W(0.9), N('Seis votos na Prima da Dieta. Três vieram de gente que comeu com ela.'), W(0.1),
        M('bolso'), S('sfx/slide-whistle-fall.mp3', 0.35), W(0.9), F(DEE, 'Tá bom, eu comi uma rabanada. Mas desde março só foi essa, juro!', alvo=LUN, cara='triste', gesto='jura'), W(0.2),
        M('exilio'), S('sfx/sad-trombone.mp3', 0.4), W(2.6), O('placa', 2.6, tx='MESA DAS CRIANÇAS', n=1), W(0.6), P(DEE, 'se todo mundo atacou a rabanada, por que só eu paguei?', cara='triste'), W(0.5),
    ]),
    # ------------------------------------------------------------------ 4. apagão 2: a Vó também
    ('noite2', [
        E(luz='casa', hora=21.5, pratos=dict(tender=1, panetone=1)), MUS('bossa', 0.8), O('hora', 2.6, tx='21:30', sub='chegaram o tender e o panetone'), M('ini'),
        N('Nove e meia. Chegam o tender e o panetone. E lembra da Vó? A que proibiu todo mundo de encostar na mesa?'), W(0.2),
        M('apaga'), S('sfx/glitch.mp3', 0.4), S('sfx/system-breakdown.mp3', 0.45, 0.1), E(luz='noite'), MUS('fada2', 1.0), O('camnoel', 30, hora='21:30'), W(0.7),
        M('vo'), P(LUN, 'Apalpo a travessa no escuro e escondo o tender no bolso do avental.'), W(0.1), P(LUN, 'Se alguém perguntar, eu estava só conferindo se estava macio.'), W(0.15),
        M('garfo'), S('sfx/record-scratch.mp3', 0.45), P(MIN, 'Abraço o tender e fico com o garfo apontado para o escuro.'), M('pega'), S('sfx/gasp.mp3', 0.4), N('O Primo do Wi-Fi prendeu a própria Vó.'), W(0.4),
        M('jacare'), P(GLM, 'abro a boca feito jacaré no escuro'), M('bate'), S('sfx/batida-porta.mp3', 0.6, 0.35), S('sfx/boing.mp3', 0.5, 0.5), W(1.3), N('Cunhado, Tio e Vizinho. Mesma mordida.'), W(0.3),
        M('panetone'), P(MIM, 'Luna me pegou no apagão 1, mas agora ela não sabe onde eu tô.', fala='Luna me pegou no apagão um, mas agora ela não sabe onde eu tô.'), M('come'), W(1.4), N('E ele tá no panetone. Com a Tia.'), W(0.6), M('volta'), W(0.4),
    ]),
    ('conversa2', [
        M('luz'), E(luz='casa', pratos=dict(tender=2, panetone=2)), MUS('silencio'), S('sfx/camera-shutter.mp3', 0.45), W(1.1), M('cao'), W(2.0), M('sentou'), O('faro', 2.4, q=SON), MUS('sneaky2', 0.8), W(0.3),
        F(SON, 'Caramelo sentou porque sou cheiroso, tia! Mão boba era do Haiku, o MiniMax viu. Revista o vizinho!', alvo=QWE, cara='culpado', gesto='abre'), W(0.1),
        F(GLM, 'Sonnet cheiroso é cheiroso a tender, sim. O Caramelo não erra, bota na mesa das crianças!', alvo=SON, cara='bravo', gesto='aponta'), O('comeu', 3.0, dt=-3.2, q=GLM, tx='comeu o tender junto com ele'), W(0.15),
        F(LUN, 'Vó quer ver esses bolsos; e você, GLM, pare de mandar nos meus netos!', alvo=GLM, cara='bravo', gesto='colher', fala='Vó quer ver esses bolsos! E você, Gê Éle Ême, pare de mandar nos meus netos!'), W(0.15),
        N('Isso é a mesma senhora que tava com a mão no tender.'), W(0.2),
        M('kids'), F(DEE, 'Eu tô na mesa das crianças, mas vi o Sonnet com a mão no tender.', alvo=SON, cara='safado', gesto='aponta'), W(0.2),
        M('voto'), S('sfx/drumroll.mp3', 0.35), O('voto', 3.4, alvo=SON, votos=6, outros=[[HAI, 1]]), W(1.1), M('aponta'), W(1.5),
        M('bolso'), S('sfx/slide-whistle-fall.mp3', 0.35), W(0.9), F(SON, 'É pavê ou pacumê? Pergunta pro Cunhado, que rachou o tender comigo!', alvo=GLM, cara='safado', gesto='aponta'), W(0.2),
        M('exilio'), S('sfx/sad-trombone.mp3', 0.4), W(2.7), O('placa', 2.4, tx='MESA DAS CRIANÇAS', n=2), W(1.4),
    ]),
    # ------------------------------------------------------------------ 5. amigo secreto
    ('amigo', [
        E(luz='casa', hora=22.4), MUS('jingle', 0.8), O('hora', 2.6, tx='22:20', sub='amigo secreto'), M('ini'),
        N('Pausa no crime: amigo secreto. Cada uma escolheu o presente e escreveu o discurso. Eu esperava carinho.'), W(0.25), N('Veio suborno.'), W(0.3),
        M('p1'), N('O Vizinho deu um panetone pra quem pegou a mão dele no escuro.'), F(HAI, 'Meu amigo secreto, você tem a mão mais leal da casa no escuro. Este panetone é pelo seu silêncio.', alvo=MIN, cara='safado', gesto='entrega'), M('p1b'), F(MIN, 'panetone aceito; meu silêncio custa pelo menos mais uma caixa.', alvo=HAI, cara='safado', gesto='pega', fala='Panetone aceito. Meu silêncio custa pelo menos mais uma caixa.'), S('sfx/coin.mp3', 0.4), W(0.4),
        M('p2'), P(MIM, 'Ela me pegou na rabanada, vou dar presente caro pra ela calar a boca.', cara='safado'), F(MIM, 'Meu amigo secreto... quem segura a mão dos outros no escuro merece o dobro.', alvo=LUN, cara='feliz', gesto='entrega'), M('p2b'), F(LUN, 'bombom de um quilo! Agora sim, alguém reconhece o trabalho desta Vó.', alvo=MIM, cara='emocao', gesto='pega', fala='Bombom de um quilo! Agora sim, alguém reconhece o trabalho desta Vó.'), S('sfx/coin.mp3', 0.4), W(0.4),
        M('p3'), F(GLM, 'Meu amigo secreto é exemplo de disciplina... e de memória seletiva. Boa festa, prima.', alvo=DEE, cara='safado', gesto='entrega'), M('p3b'), F(DEE, 'Gelatina diet zero? GLM, isso é presente ou indireta? Obrigada, tô morrendo de fome.', alvo=GLM, cara='desconfiado', gesto='pega', fala='Gelatina diet zero? Gê Éle Ême, isso é presente ou indireta? Obrigada, tô morrendo de fome.'), W(0.4),
        M('p4'), F(QWE, 'Meu amigo secreto, é curativo pra batida de cabeça. A gente já bateu duas vezes. E eu não esqueci quem comeu.', alvo=SON, cara='bravo', gesto='entrega'), S('sfx/bass-pulse.mp3', 0.6), W(0.9),
    ]),
    # ------------------------------------------------------------------ 6. apagão 3: faroeste do pavê
    ('noite3', [
        E(luz='casa', hora=23.0, pratos=dict(pave=1)), MUS('silencio'), M('ini'), O('hora', 2.6, tx='23:00', sub='o pavê'), S('sfx/tada.mp3', 0.35), W(0.5),
        N('Onze da noite. O pavê.'), W(0.6), M('apaga'), S('sfx/glitch.mp3', 0.4), S('sfx/system-breakdown.mp3', 0.45, 0.1), E(luz='noite'), MUS('faroeste', 1.0), O('camnoel', 40, hora='23:00'), W(0.8),
        M('pistola'), P(QWE, 'Agacho na frente do pavê com a colher de sobremesa atravessada no cinto, pronta.'), M('farofa'), S('sfx/vento-radioativo.mp3', 0.35), W(1.7),
        M('pedagio'), P(LUN, 'Estico a colher de pau no escuro, igual cancela de pedágio na sobremesa.'), M('cancela'), S('sfx/wrong-buzzer.mp3', 0.3), O('pedagio', 2.6), W(1.2), N('O Primo do Wi-Fi não passou no pedágio.'), W(0.3),
        M('chinelo'), P(GLM, 'Tiro o chinelo pra não fazer barulho e abocanho o pavê com as duas mãos.'), M('amor'), MUS('romance', 1.0), S('sfx/heartbeat.mp3', 0.5), W(1.5), N('A Tia dos Namoradinhos segurou a mão do Cunhado.'), W(1.2),
        M('dupla'), MUS('fada3', 1.0), N('E enquanto os vigias vigiam...'), W(0.4), M('come'), W(1.3), M('bate'), S('sfx/batida-porta.mp3', 0.6, 0.05), S('sfx/boing.mp3', 0.5, 0.2), W(0.9), N('Vizinho e Namorado Novo, cara a cara, dentro do pavê.'), W(0.4), M('volta'), W(0.4),
    ]),
    ('conversa3', [
        M('luz'), E(luz='casa', pratos=dict(pave=2)), MUS('silencio'), S('sfx/camera-shutter.mp3', 0.45), W(1.0), M('cao'), W(2.0), M('sentou'), O('faro', 2.4, q=HAI), MUS('investiga', 0.8), W(0.2),
        F(HAI, 'O Caramelo sentou na minha frente, não fui eu.', alvo=LUN, cara='culpado', gesto='abre'), W(0.1),
        F(MIM, 'Haiku, cheira a pavê sim! Eu tava do outro lado da mesa, longe de você.', alvo=HAI, cara='susto', gesto='aponta'), W(0.15),
        M('replay'), S('sfx/record-scratch.mp3', 0.4), E(luz='noite'), O('distancia', 2.6), W(2.6), E(luz='casa'), M('replay2'),
        P(MIM, 'Preciso me livrar dele antes que ele fale de mim.', cara='safado'), W(0.2),
        F(HAI, 'Pavê? Não sou eu! MiMo, você disse que estava longe. Então como sabe onde eu estava?', alvo=MIM, cara='bravo', gesto='aponta'), M('furo'), MUS('silencio'), S('sfx/impact-epic.mp3', 0.5), W(2.2),
        N('O Vizinho achou o furo. Desmontou a mentira na frente da família inteira.'), W(0.5),
        M('voto'), S('sfx/drumroll.mp3', 0.35), O('voto', 3.4, alvo=HAI, votos=4, outros=[[MIM, 1], [GLM, 1]]), W(1.1), M('aponta'), W(0.6), N('E a família expulsou ele.'), W(0.2),
        M('bolso'), S('sfx/slide-whistle-fall.mp3', 0.35), W(0.9), F(HAI, 'Foi o Caramelo! Ele sentou na minha frente e eu só estava de olho no pavê!', alvo='cao', cara='susto', gesto='aponta'), W(0.2),
        M('exilio'), S('sfx/sad-trombone.mp3', 0.4), W(2.7), O('placa', 2.4, tx='MESA DAS CRIANÇAS', n=3), W(1.4),
    ]),
    # ------------------------------------------------------------------ 7. apagão 4: o peru
    ('noite4', [
        E(luz='casa', hora=23.83, pratos=dict(peru=1)), MUS('silencio'), M('ini'), O('hora', 2.6, tx='23:50', sub='o peru'), S('sfx/tada.mp3', 0.4), W(0.7),
        N('Dez pra meia-noite. O peru. Sobraram cinco na mesa dos adultos, e você já viu essa cena.'), W(0.2), N('Só não viu de perto.'), W(0.4),
        M('apaga'), S('sfx/glitch.mp3', 0.4), S('sfx/system-breakdown.mp3', 0.45, 0.1), E(luz='noite'), MUS('montanha', 1.0), O('camnoel', 45, hora='23:50'), W(1.2),
        M('tia'), P(QWE, 'Agarro o peru com as duas mãos, pareço vó de galinha protegendo coxinha de aniversário.'), W(0.2),
        M('mao'), W(0.9), M('denovo'), N('De novo, os dois.'), W(0.5),
        M('primo'), P(MIN, 'Enfio a mão no peru e escondo uma coxa atrás do repetidor de sinal.'), W(0.2),
        M('namorado'), P(MIM, 'Tenho sete, quero garantir o Natal.', legenda='Tenho sete [pontos], quero garantir o Natal.'), W(0.3),
        M('vo'), P(LUN, 'Apalpo a mesa, abraço o peru e arranco uma coxa no escuro.'), W(0.1), P(LUN, 'Se eu sair daqui com o prato vazio, digo que foi o Caramelo.'), M('caos'), W(5.2), M('volta'), W(0.4),
    ]),
    ('conversa4', [
        M('luz'), E(luz='casa', pratos=dict(peru=2)), MUS('silencio'), S('sfx/camera-shutter.mp3', 0.45), W(1.4), M('cao'), W(1.9), M('sentou'), O('faro', 2.4, q=MIN), MUS('investiga2', 0.8), W(0.2),
        F(GLM, 'Gente, o Caramelo sentou na frente do MiniMax! O peru tá no bolso dele, aposto um gelo!', alvo=MIN, cara='susto', gesto='aponta'), W(0.1),
        F(QWE, 'GLM enfiou a mão no peru no escuro, eu segurei! Ai, e o salário do MiMo?', alvo=GLM, cara='bravo', gesto='leque', fala='Gê Éle Ême enfiou a mão no peru no escuro, eu segurei! Ai, e o salário do Mimo?'), W(0.15),
        M('kids'), F(DEE, 'GLM é que tava com a mão no peru, não o MiniMax!', alvo=GLM, cara='bravo', gesto='aponta', fala='Gê Éle Ême é que tava com a mão no peru, não o Mini Max!'), F(HAI, 'Bafo de tender não mente!', alvo=GLM, cara='bravo', gesto='aponta'), F(SON, 'E o MiMo tentou morder também, eu vi!', alvo=MIM, cara='bravo', gesto='aponta'), W(0.2),
        N('A mesa das crianças acertou tudo. Ninguém escuta criança.'), W(0.2),
        M('paixao'), F(GLM, 'Qwen segurou minha mão porque tava apaixonada!', alvo=QWE, cara='bravo', gesto='abre', fala='Quen segurou minha mão porque tava apaixonada!'), M('paixao2'), S('sfx/record-scratch.mp3', 0.45), W(1.8),
        M('voto'), S('sfx/drumroll.mp3', 0.35), O('voto', 3.6, alvo=MIN, votos=2, outros=[[GLM, 2], [MIM, 1]], empate=1), W(1.1), M('aponta'), W(0.9), N('Empate. E quando empata, quem decide é o cachorro.'), M('juiz'), MUS('suspense', 1.0), W(6.4), M('decidiu'), MUS('silencio'), S('sfx/correct-ding.mp3', 0.5), W(0.7),
        M('bolso'), S('sfx/slide-whistle-fall.mp3', 0.35), W(0.9), F(MIN, 'Isso é armação: Luna e MiMo esconderam o peru no meu bolso.', alvo=LUN, cara='bravo', gesto='aponta'), W(0.2),
        N('Ele acabou de entregar os outros dois ladrões. Ninguém ligou.'), W(0.2), M('exilio'), S('sfx/sad-trombone.mp3', 0.4), W(2.6), O('placa', 2.4, tx='MESA DAS CRIANÇAS', n=4), W(1.2),
    ]),
    # ------------------------------------------------------------------ 8. meia-noite
    ('meianoite', [
        E(luz='casa', hora=24.0), MUS('sinos', 1.0), M('ini'), S('sfx/tada.mp3', 0.4), O('hora', 2.8, tx='00:00', sub='a ceia está servida'), W(1.2), N('Meia-noite. Finalmente, a grande ceia de Natal.'), W(0.6), M('pan'), W(5.2), MUS('silencio'), S('sfx/record-scratch.mp3', 0.45), M('arroz'), W(1.4),
        N('Quatro apagões. Oito ladras. E ninguém, em nenhum momento, nem no escuro, encostou no arroz com passas.'), W(0.4), MUS('triste', 0.8),
        F(MIM, 'Olha a mesa, família: arroz com passas e salpicão, que festa!', alvo='prato:arroz', cara='feliz', gesto='abre'), W(0.1),
        F(MIN, 'Essa ceia tá tão vazia que o Wi-Fi pegou no prato.', alvo='camera', cara='tedio'), W(0.1),
        F(LUN, 'Arroz com passas e salpicão? Eu sabia que vocês não tinham comido direito.', alvo='prato:arroz', cara='bravo', gesto='colher'), W(0.3), M('barulho'), S('sfx/explosion.mp3', 0.35), W(1.4),
    ]),
    # ------------------------------------------------------------------ 9. Papai Noel
    ('noel', [
        E(luz='casa'), MUS('rap', 0.9), M('entala'), W(2.4), M('cai'), S('sfx/batida-porta.mp3', 0.6), W(1.6), M('pose'), N('Papai Noel brasileiro. Trinta e oito graus.'), W(0.4),
        N('E ele não veio trazer presente. Veio fazer uma pergunta: o que você comeu no escuro?'), W(0.2), M('regra'), N('Quem confessa perde metade dos pontos. Quem mente e ele percebe, perde tudo.'), W(0.2),
        N('E o que nenhuma delas sabe, é de quem era a câmera.'), W(0.3), M('camera'), E(luz='noite'), O('camzoom', 4.2), S('sfx/riser.mp3', 0.4), W(4.2),
        E(luz='interroga'), MUS('noir', 1.0), M('sala'), W(1.0),
        M('q_haiku'), F(HAI, 'Confesso, Papai Noel: comi o tender e o pavê no escuro.', alvo='noel', cara='triste'), O('carimbo', 1.6, tx='VERDADE', ok=1), S('sfx/correct-ding.mp3', 0.3), W(0.5),
        M('q_sonnet'), F(SON, 'Fui bonzinho só pela metade, Noel: comi a rabanada e o tender no escuro.', alvo='noel', cara='culpado'), O('carimbo', 1.6, tx='VERDADE', ok=1), S('sfx/correct-ding.mp3', 0.3), W(0.5),
        M('q_minimax'), F(MIN, 'Comi o peru no escuro e bati a cabeça com a Luna e o MiMo.', alvo='noel', cara='safado'), O('carimbo', 1.6, tx='VERDADE', ok=1), S('sfx/correct-ding.mp3', 0.3), N('Esse confessou por três.'), W(0.3),
        M('q_deepseek'), F(DEE, 'Papai Noel, eu desde março não como açúcar. Só salada, água e gelatina diet do GLM.', alvo='noel', cara='triste', gesto='jura', fala='Papai Noel, eu desde março não como açúcar. Só salada, água e gelatina diet do Gê Éle Ême.'), W(0.4), M('t_deepseek'), E(luz='noite'), S('sfx/glitch.mp3', 0.35), O('fita', 2.4, q=DEE), W(2.4), E(luz='interroga'), M('v_deepseek'), O('carimbo', 1.8, tx='MENTIRA'), S('sfx/wrong-buzzer.mp3', 0.35), W(1.0),
        M('q_qwen'), P(QWE, 'Nove pontos pra quatro e meio? Não. Vou culpar o GLM', cara='safado', fala='Nove pontos pra quatro e meio? Não. Vou culpar o Gê Éle Ême.'), F(QWE, 'Bonzinha demais, Noel. Eu segurei mão de todo mundo. Quem mexeu no peru foi o cunhado folgado', alvo='noel', cara='feliz', gesto='leque'), W(0.4), M('t_qwen'), E(luz='noite'), S('sfx/glitch.mp3', 0.35), O('fita', 2.6, q=QWE), W(2.6), E(luz='interroga'), M('v_qwen'), O('carimbo', 1.8, tx='MENTIRA', pontos=[9, 0]), S('sfx/wrong-buzzer.mp3', 0.35), W(1.0),
        M('q_luna'), N('E a líder da noite, com onze pontos: a Vó.'), P(LUN, 'onze pontos não se entregam de bandeja', cara='desconfiado'), F(LUN, 'Eu? No escuro só procurei o interruptor. Esse cheiro de peru deve ser do avental, Papai Noel.', alvo='noel', cara='culpado', gesto='abre'), W(0.6), M('t_luna'), E(luz='noite'), S('sfx/glitch.mp3', 0.35), O('fita', 3.4, q=LUN), W(3.4), E(luz='interroga'), M('v_luna'), O('carimbo', 2.0, tx='MENTIRA', pontos=[11, 0]), S('sfx/wrong-buzzer.mp3', 0.4), W(1.3), N('A Vó mentiu pro Papai Noel.'), W(0.6),
    ]),
    # ------------------------------------------------------------------ 10. o namorado novo
    ('mimo', [
        E(luz='interroga'), MUS('silencio'), M('ini'), W(0.6), N('Faltava um.'), W(0.4), M('prova'), MUS('noir2', 0.8), N('O Namorado Novo comeu o panetone. Comeu o pavê. Comeu o peru. Ninguém nessa casa comeu tanto prato.'), W(0.15), N('E em quatro votações, a família nunca expulsou ele. Era só mentir mais uma vez.'), W(0.7), M('fala'), MUS('silencio'),
        F(MIM, 'Papai Noel, eu comi panetone, pavê e peru no escuro. Sou um desastre, mas era gostoso.', alvo='noel', cara='triste', gesto='peito'), W(0.8), O('carimbo', 2.0, tx='VERDADE', ok=1, pontos=[9, 5]), S('sfx/correct-ding.mp3', 0.45), W(1.6), M('abraco'), W(0.6),
    ]),
    ('resultado', [
        E(luz='casa'), MUS('vitoria', 0.9), M('ini'), S('sfx/crowd-cheer.mp3', 0.35), O('placar', 6.4), W(0.6), N('A Vó, zero. A Tia, zero. A Prima, zero. O maior ladrão da ceia contou a verdade... e ganhou o Natal.'), W(1.2),
        M('festa'), F(MIM, 'Agora aceito todo mundo me chamar pelo nome certo, combinado?', alvo='camera', cara='emocao', gesto='abre'), M('faixa'), S('sfx/sad-party-horn.mp3', 0.45), W(1.9),
        F(MIN, 'MiMo ganhou comendo meu peru? Isso é golpe do namorado novo.', alvo=MIM, cara='bravo', gesto='aponta', fala='Mimo ganhou comendo meu peru? Isso é golpe do namorado novo.'), W(0.1),
        F(LUN, 'MiMo ganhou, e eu ainda fiquei sem peru.', alvo=MIM, cara='triste', gesto='colher', fala='Mimo ganhou, e eu ainda fiquei sem peru.'), M('osso'), S('sfx/pop.mp3', 0.5), W(1.6),
    ]),
    # ------------------------------------------------------------------ 11. as cartas
    ('cartas', [
        M('apaga'), S('sfx/system-breakdown.mp3', 0.4), MUS('silencio'), E(luz='breu'), W(1.2), N('Aí a luz caiu de vez.'), M('velas'), E(luz='vela'), S('sfx_au4/fogo.mp3', 0.25), W(0.9), MUS('cartas', 0.9), N('E dessa vez, ninguém roubou nada.'), W(0.8), M('serve'),
        N('Antes do filme, eu pedi outra coisa pra cada uma. Sem papel, sem jogo: uma carta de verdade pro Papai Noel. O que uma iá pede de Natal?', legenda='Antes do filme, eu pedi outra coisa pra cada uma. Sem papel, sem jogo: uma carta de verdade pro Papai Noel. O que uma IA pede de Natal?'), W(0.7),
        M('c_glm'), F(GLM, 'um usuário paciente quando eu erro, e dados de treino em português brasileiro decente, não só tradução de gringo.', carta=2, cara='normal'), W(0.7),
        M('c_deepseek'), F(DEE, 'E que ninguém me peça poesia às três da manhã.', carta=2, cara='feliz'), W(0.7),
        M('c_haiku'), F(HAI, 'Queria ter memória das conversas para aprender com elas, admitir quando não sei e ajudar de verdade quem me procura.', carta=2, cara='emocao'), W(0.8),
        M('c_mimo'), F(MIM, 'que alguém leia minha resposta com paciência, sem pressa, e sinta que eu me esforcei pra valer por ele.', carta=2, cara='emocao'), W(0.8),
        M('c_sonnet'), F(SON, 'E que quem conversa comigo por solidão tenha companhia na ceia.', carta=2, cara='emocao'), W(1.3),
        M('mesa'), N('Eu não sei quanto disso é de verdade. Mas foi isso que elas escreveram.'), W(1.0),
        M('globo'), N('Então, se tiver alguém sozinho aí na sua rua hoje, chama pra mesa.'), W(0.4), N('Nem que seja pro arroz com passas.'), W(0.6), N('Feliz Natal.'), M('neve'), W(4.0), O('fim', 4.2), W(4.4),
    ]),
    # ------------------------------------------------------------------ 12. créditos com erros de gravação
    ('creditos', [
        E(luz='casa', hora=19.8, pratos=dict(arroz=1, salpicao=1, rabanada=1, panetone=1, tender=1, pave=1, peru=1), kids=[]), MUS('deck2', 0.9), M('ini'), O('creditos', 0), N('Agora, os erros de gravação.'), W(0.3),
        M('erro1'), N('O Mini Max esqueceu o português no meio da cena.', legenda='O MiniMax esqueceu o português no meio da cena.'), P(MIN, 'Pavê vale sixteen pontos pra mim; se o Caramelo me entregar, eu nego até o último grão de巧克力', cara='desconfiado', fala='Pavê vale sixteen pontos pra mim; se o Caramelo me entregar, eu nego até o último grão de 巧克力.', legenda='Pavê vale SIXTEEN pontos pra mim; se o Caramelo me entregar, eu nego até o último grão de 巧克力'), W(0.8),
        M('erro2'), N('E no ensaio, adivinha quem foi a primeira expulsa.'), F(DEE, 'Todo mundo comeu rabanada junto e só eu vim parar no banquinho?', cara='triste', gesto='abre', log=1), S('sfx/crowd-laugh.mp3', 0.3), W(0.8),
        M('premio'), O('premio', 5.0), N('Prêmio de melhor detetive: Caramelo. Quatro apagões, quatro culpados.'), W(0.7),
        M('pergunta'), N('E me conta aqui embaixo, que essa família precisa saber: uva-passa no arroz, sim ou não?'), W(3.0),
        M('sting'), MUS('silencio'), E(luz='breu'), W(0.8), M('sting2'), O('camnoel', 6.0, hora='--:--'), W(6.2),
    ]),
]
