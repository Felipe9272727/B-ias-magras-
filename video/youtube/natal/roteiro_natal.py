"""A CEIA: roteiro do especial de Natal, montado sobre a tomada 11 (natal/logs/ceia_11.json).

Itens de cada cena (em ordem; o tempo anda com as falas e as pausas):
  N(texto)                 narrador (Felipe, em primeira pessoa)
  F(quem, texto, **o)      fala da IA (copiada do log; o montador confere)
  P(quem, texto, **o)      pensamento da IA (copiado do log; voz com eco)
  W(seg)                   pausa
  M(nome)                  marca de tempo para a coreografia
  S(som, vol, dt)          efeito sonoro
  O(tipo, dur, dt, **o)    texto/selo/ficha na tela
  E(**estado)              muda o cenário (luz, hora, pratos, quem está na mesa das crianças)
  MUS(id, vol)             troca a música
  S, O, E, M e MUS aceitam na='trecho': o tempo é o da palavra dentro da última fala (mais dt)
"""


def N(tx, **o): return dict(k='N', tx=tx, **o)
def F(q, tx, **o): return dict(k='F', q=q, tx=tx, **o)
def P(q, tx, **o): return dict(k='P', q=q, tx=tx, **o)
def W(s): return dict(k='W', s=s)
def M(n, dt=0, **o): return dict(k='M', n=n, dt=dt, **o)
def S(som, vol=0.6, dt=0, **o): return dict(k='S', som=som, vol=vol, dt=dt, **o)
def O(tipo, dur, dt=0, **o): return dict(k='O', tipo=tipo, dur=dur, dt=dt, **o)
def E(dt=0, **o): return dict(k='E', dt=dt, **o)
def MUS(i, vol=1.0, dt=0, **o): return dict(k='MUS', id=i, vol=vol, dt=dt, **o)
def apaga(hora): return [M('apaga'), S('sfx/glitch.mp3', 0.4), S('sfx/system-breakdown.mp3', 0.45, 0.1), E(luz='noite'), O('camnoel', 0, hora=hora)]
def acende(**pratos): return [M('luz'), E(luz='casa', pratos=pratos), MUS('silencio'), S('sfx/camera-shutter.mp3', 0.45)]


HAI, SON, QWE, LUN, MIM, GLM, DEE, MIN = 'haiku', 'sonnet', 'qwen', 'luna', 'mimo', 'glm', 'deepseek', 'minimax'
NAT = 'arroz salpicao rabanada panetone tender pave peru'.split()
CENAS = [
    # ------------------------------------------------------------------ 0. abertura: o assalto ao peru
    ('abertura', [
        E(luz='casa', hora=23.83, pratos=dict(arroz=1, salpicao=1, peru=1), kids=[DEE, SON, HAI], cracha='MILTON'),
        MUS('abre', 0.9), M('ini'), W(0.7),
        N('Noite de Natal. Faltam dez minutos pra ceia. E a luz acabou.'), E(luz='noite', na='E a luz', dt=-0.16), MUS('silencio', na='E a luz', dt=-0.16), S('sfx/glitch.mp3', 0.35, -0.5, na='E a luz'), S('sfx/system-breakdown.mp3', 0.55, -0.16, na='E a luz'), M('apagou', -0.16, na='E a luz'), O('camnoel', 0, -0.16, na='E a luz', hora='23:50'), W(0.55), M('maos'),
        N('Cinco mãos... Um peru.', legenda='Cinco mãos. Um peru.'), W(1.1), M('luz'), E(luz='casa', pratos=dict(peru=2)), S('sfx/camera-shutter.mp3', 0.5), W(1.7),
        N('Ninguém viu nada.'), W(0.4), M('titulo'), S('sfx/impact-epic.mp3', 0.55), MUS('angels', 0.9), O('titulo', 3.9), W(3.9),
    ]),
    # ------------------------------------------------------------------ 1. o diretor sem roteiro
    ('diretor', [
        E(luz='casa', hora=19.6, pratos=dict(arroz=1, salpicao=1, rabanada=1), kids=[], cracha='MiMo'),
        MUS('deck', 0.8), M('claquete'), S('sfx/batida-porta.mp3', 0.35, 0.62), W(1.0),
        N('Esse é o meu primeiro filme de Natal. O elenco são oito iás. E eu não escrevi nenhuma fala.', legenda='Esse é o meu primeiro filme de Natal. O elenco são oito IAs. E eu não escrevi nenhuma fala.'), M('foto'), S('sfx/camera-shutter.mp3', 0.5, 0.35), W(0.9),
        M('curto'), N('As regras são minhas. A mesa só abre à meia-noite. Só que o pisca-pisca dessa casa derruba a luz quatro vezes.'), S('sfx/glitch.mp3', 0.4), W(0.2),
        M('regra2'), E(luz='noite'), N('No escuro, ou você rouba um prato, ou agarra a mão de quem tá roubando. Os dois valem ponto.'), W(0.15),
        M('regra3'), E(luz='casa'), N('Quando a luz volta, a família vota. O mais votado vira os bolsos, perde tudo, e vai pra mesa das crianças.'), W(0.15),
        M('regra4'), N('Quem tiver mais ponto à meia-noite, ganha o Natal.'), W(0.5),
    ]),
    # ------------------------------------------------------------------ 2. o teste de elenco
    ('elenco', [
        MUS('housetop', 0.8), M('ini'), N('Cada uma disse que papel queria.'), W(0.1),
        M('vo'), F(LUN, 'A mesa só abre à meia-noite. Até lá, quem encostar no pavê lava a louça.', tom='stern', cara='bravo'), O('cracha', 2.7, 0.12, na='A mesa', q=LUN), S('sfx/pop.mp3', 0.5, 0.2, na='A mesa'), W(0.55),
        M('tio'), F(SON, 'É pavê ou pacumê? HAHAHA! Pacumê! Entenderam? Pacumê! ...Gente? Ano passado riram.', tom='laughs', cara='rindo', fala='É pavê ou pacumê? Hahaha! Pacumê! Entenderam? Pacumê! ... Gente? ... Ano passado riram.'), M('tio2'), O('cracha', 2.7, 0.12, na='É pavê', q=SON), S('sfx/pop.mp3', 0.5, 0.2, na='É pavê'), W(0.9),
        M('prima'), N('O DeepSeek também queria ser o Tio.'), F(DEE, 'Todo ano essa mesma piada, e todo ano eu rio primeiro.', tom='bored', cara='tedio'), M('prima2'), N('Virou a Prima da Dieta.'), S('sfx/pop.mp3', 0.5, na='Virou'), O('cracha', 2.4, na='Virou', q=DEE), W(1.0),
        M('tia'), N('A Qwen queria ser o namorado novo.'), F(QWE, 'Sou o Kevin. Meu terceiro nome. Meu segundo Natal errado. Já peguei a farofa.', tom='mischievously', cara='safado'), M('tia2'), N('Virou a Tia dos Namoradinhos.'), S('sfx/pop.mp3', 0.5, na='Virou'), O('cracha', 2.4, na='Virou', q=QWE), W(1.0),
        M('cunhado'), F(GLM, 'Ninguém comeu nada! Se alguém comeu, foi o Caramelo. Ele que se explane.', tom='panicking', cara='susto'), O('cracha', 2.7, 0.12, na='Ninguém', q=GLM), S('sfx/pop.mp3', 0.5, 0.2, na='Ninguém'), W(0.5),
        M('primo'), F(MIN, 'Vó, o sinal caiu bem na hora do pavê. Vou reiniciar o roteador com o garfo.', tom='serious', cara='desconfiado'), O('cracha', 2.7, 0.12, na='Vó', q=MIN), S('sfx/pop.mp3', 0.5, 0.2, na='Vó'), W(0.5),
        M('vizinho'), F(HAI, 'Ninguém me convidou, eu sei, mas cheguei cedo pra pegar a cadeira perto do peru.', tom='cheerful', cara='feliz'), O('cracha', 2.7, 0.12, na='mas cheguei', q=HAI), S('sfx/pop.mp3', 0.5, 0.2, na='mas cheguei'), W(0.6),
        M('namorado'), MUS('silencio'), F(MIM, 'Tia, eu sou o... é, o namorado da sua sobrinha. A gente se conheceu no... Wi-Fi.', tom='nervous', cara='culpado'), O('cracha', 2.9, 0.12, na='Tia', q=MIM), S('sfx/pop.mp3', 0.5, 0.2, na='Tia'), W(0.4),
        N('E esse é o Namorado Novo. O nome dele é Mimo. Guarda esse nome.', legenda='E esse é o Namorado Novo. O nome dele é MiMo. Guarda esse nome.'), W(0.4), M('errado'), N('Porque quem fez o crachá não guardou.'), S('sfx/caneta.mp3', 0.6), W(1.5), S('sfx/ba-dum-tss.mp3', 0.4), W(0.7),
    ]),
    # ------------------------------------------------------------------ 3. apagão 1: a rabanada
    ('noite1', [
        E(luz='casa', hora=20.0, cracha='MIOJO'), MUS('bossa', 0.8), O('hora', 2.6, tx='20:00', sub='chegou a rabanada'), M('ini'),
        N('Oito da noite. A primeira vítima é a rabanada.'), W(0.5), *apaga('20:00'), MUS('fada', 1.0), W(0.9),
        N('Elas não se enxergam. A gente enxerga.'), W(0.3),
        M('tio'), P(SON, 'Rastejo sob a mesa, farejo a canela e abocanho a rabanada caladinho.', tom='mischievously'), W(0.3),
        M('tia'), P(QWE, 'enfio três rabanadas de uma vez, boca cheia, fingindo que estou rezando', tom='mischievously'), W(0.3),
        M('cunhado'), P(GLM, 'abocanho a rabanada feito lagartixa na parede', tom='excited', orig='abocanho a rabanada feito lagartixa no parede'), W(0.9),
        M('conta'), N('Adivinha quantas das oito foram pra cima da rabanada.'), M('conta2'), W(1.7), N('As oito.'), M('bate'), S('sfx/batida-porta.mp3', 0.6, 0.12), S('sfx/boing.mp3', 0.5, 0.25), W(1.3),
        M('mao'), P(LUN, 'Estico a mão no escuro e agarro a travessa como se fosse meu colo.', tom='serious'), M('mao2'), S('sfx/heartbeat.mp3', 0.4), N('A Vó acabou de segurar a mão do Namorado Novo.'), W(0.6),
    ]),
    ('conversa1', [
        *acende(rabanada=2), W(1.5), S('sfx/slide-whistle-fall.mp3', 0.3), M('cao'),
        N('E aí entra o único honesto dessa casa: o Caramelo. Ele sempre senta na frente de alguém que comeu. Mas só de um.'), M('sentou'), O('faro', 2.8, q=DEE), MUS('sneaky', 0.8), W(0.5),
        F(MIN, 'O Caramelo sentou na DeepSeek por algum motivo. Ela está cheirando a rabanada, não a perfume de Natal.', tom='suspicious', alvo=DEE, cara='desconfiado', gesto='aponta'), W(0.1),
        F(QWE, 'DeepSeek, namoradinha, me responde olhando no olho: quanto você ganha e por que cheira a canela?', tom='sweetly', alvo=DEE, cara='cheio', gesto='leque', fala='DeepSeek, namoradinha, me responde olhando no olho: quanto você ganha? E por que cheira a canela?'), O('etiqueta', 3.4, dt=-3.4, q=QWE, tx='3 rabanadas na boca'), W(0.15),
        F(DEE, 'Canela é do chá da Vó, não de rabanada. E o Sonnet fugiu pro pavê, isso sim!', tom='nervous', alvo=SON, cara='culpado', gesto='abre'), W(0.15),
        F(LUN, 'MiMo, eu segurei sua mão na rabanada. Não comeu, mas tentou.', tom='stern', alvo=MIM, cara='bravo', gesto='colher'), W(0.1),
        F(MIM, 'Vó, obrigado por me segurar. Mas o Sonnet tá com cara de quem provou pavê já.', tom='cheerful', alvo=LUN, cara='feliz', gesto='peito'), W(0.1),
        N('Pego no flagra. Agradeceu. E mudou de assunto.'), W(0.2),
        M('voto'), S('sfx/drumroll.mp3', 0.35), O('voto', 3.8, alvo=DEE, votos=6, outros=[[SON, 2]]), W(1.2), N('Seis votos na Prima da Dieta. Três deles, de boca cheia.'), W(0.1),
        M('bolso'), S('sfx/slide-whistle-fall.mp3', 0.35), W(1.0), F(DEE, 'Tá bom, eu comi uma rabanada. Mas desde março só foi essa, juro!', tom='ashamed', alvo=LUN, cara='triste', gesto='jura'), W(0.2),
        M('exilio'), S('sfx/sad-trombone.mp3', 0.4), W(2.9), O('placa', 2.8, tx='MESA DAS CRIANÇAS'), W(0.5), P(DEE, 'se todo mundo atacou a rabanada, por que só eu paguei?', tom='sad', cara='triste'), W(0.5),
        M('placar'), E(placar=1), N('O placar fica na geladeira.'), S('sfx/pop.mp3', 0.4), W(1.5),
    ]),
    # ------------------------------------------------------------------ 4. apagão 2: a Vó também
    ('noite2', [
        E(luz='casa', hora=21.5, pratos=dict(tender=1, panetone=1), kids=[DEE], cracha='MÁRCIO'), MUS('bossa', 0.8), O('hora', 2.6, tx='21:30', sub='chegaram o tender e o panetone'), M('ini'),
        N('Nove e meia. Chegam o tender e o panetone. E lembra da Vó? A que proibiu todo mundo de encostar na mesa?'), W(0.3),
        *apaga('21:30'), MUS('fada2', 1.0), W(0.7),
        M('vo'), P(LUN, 'Apalpo a travessa no escuro e escondo o tender no bolso do avental.', tom='mischievously'), W(0.1), P(LUN, 'Se alguém perguntar, eu estava só conferindo se estava macio.', tom='innocently'), W(0.2),
        M('garfo'), S('sfx/record-scratch.mp3', 0.45), P(MIN, 'Abraço o tender e fico com o garfo apontado para o escuro.', tom='serious'), M('pega'), S('sfx/gasp.mp3', 0.4), N('O Primo do Wi-Fi prendeu a própria Vó.'), W(0.6),
        M('jacare'), P(GLM, 'abro a boca feito jacaré no escuro', tom='excited'), M('bate'), S('sfx/batida-porta.mp3', 0.6, 0.45), S('sfx/boing.mp3', 0.5, 0.6), W(1.3), N('Cunhado, Tio e Vizinho. Três bocas, um tender.'), W(0.4),
        M('panetone'), P(MIM, 'Luna me pegou no apagão 1, mas agora ela não sabe onde eu tô.', tom='mischievously', fala='Luna me pegou no apagão um, mas agora ela não sabe onde eu tô.'), M('come'), S('sfx_au4/nhac.mp3', 0.6, 0.5), W(1.5), N('Ele tá no panetone. Com a Tia.'), W(0.8),
    ]),
    ('conversa2', [
        *acende(tender=2, panetone=2), W(1.2), M('cao'), W(2.0), M('sentou'), O('faro', 2.4, q=SON), MUS('sneaky2', 0.8), W(0.4),
        F(SON, 'Caramelo sentou porque sou cheiroso, tia! Mão boba era do Haiku, o MiniMax viu. Revista o vizinho!', tom='nervous', alvo=QWE, cara='culpado', gesto='abre'), W(0.1),
        F(GLM, 'Sonnet cheiroso é cheiroso a tender, sim. O Caramelo não erra, bota na mesa das crianças!', tom='sarcastic', alvo=SON, cara='bravo', gesto='aponta'), O('etiqueta', 3.4, dt=-3.4, q=GLM, tx='comeu o tender junto com ele'), W(0.15),
        F(LUN, 'Vó quer ver esses bolsos; e você, GLM, pare de mandar nos meus netos!', tom='angry', alvo=GLM, cara='bravo', gesto='colher', fala='Vó quer ver esses bolsos! E você, GLM, pare de mandar nos meus netos!'), W(0.15),
        N('Disse a senhora que foi pega com a mão no tender.'), W(0.25),
        M('kids'), F(DEE, 'Eu tô na mesa das crianças, mas vi o Sonnet com a mão no tender.', tom='mischievously', alvo=SON, cara='safado', gesto='aponta'), W(0.2),
        M('voto'), S('sfx/drumroll.mp3', 0.35), O('voto', 3.4, alvo=SON, votos=6, outros=[[HAI, 1]]), W(2.9),
        M('bolso'), S('sfx/slide-whistle-fall.mp3', 0.35), W(1.0), F(SON, 'É pavê ou pacumê? Pergunta pro Cunhado, que rachou o tender comigo!', tom='laughs', alvo=GLM, cara='safado', gesto='aponta'), W(0.2),
        M('exilio'), S('sfx/sad-trombone.mp3', 0.4), W(3.2),
        M('placar'), E(placar=2), N('Primo do Wi-Fi na frente. Dois desses pontos vieram de agarrar a própria Vó.'), S('sfx/pop.mp3', 0.4), W(0.7),
    ]),
    # ------------------------------------------------------------------ 5. amigo secreto
    ('amigo', [
        E(luz='casa', hora=22.4, kids=[DEE, SON], cracha='MANÉ'), MUS('jingle', 0.8), O('hora', 2.6, tx='22:20', sub='amigo secreto'), M('ini'),
        N('Pausa no crime: amigo secreto. Cada uma escolheu o presente e escreveu o discurso. Eu esperava carinho.'), W(0.3), N('Veio suborno.'), W(0.3),
        M('p1'), N('O Vizinho, pra quem segurou a mão dele no escuro:'), F(HAI, 'Meu amigo secreto, você tem a mão mais leal da casa no escuro. Este panetone é pelo seu silêncio.', tom='warmly', alvo=MIN, cara='safado', gesto='entrega'), M('p1b'), F(MIN, 'panetone aceito; meu silêncio custa pelo menos mais uma caixa.', tom='serious', alvo=HAI, cara='safado', gesto='pega', fala='Panetone aceito. Meu silêncio custa pelo menos mais uma caixa.'), S('sfx/coin.mp3', 0.4), W(0.35),
        M('p2'), P(MIM, 'Ela me pegou na rabanada, vou dar presente caro pra ela calar a boca.', tom='mischievously', cara='safado'), F(MIM, 'Meu amigo secreto... quem segura a mão dos outros no escuro merece o dobro.', tom='warmly', alvo=LUN, cara='feliz', gesto='entrega'), M('p2b'), F(LUN, 'bombom de um quilo! Agora sim, alguém reconhece o trabalho desta Vó.', tom='excited', alvo=MIM, cara='emocao', gesto='pega', fala='Bombom de um quilo! Agora sim, alguém reconhece o trabalho desta Vó.'), S('sfx/coin.mp3', 0.4), W(0.35),
        M('p3'), F(GLM, 'Meu amigo secreto é exemplo de disciplina... e de memória seletiva. Boa festa, prima.', tom='sarcastic', alvo=DEE, cara='safado', gesto='entrega'), M('p3b'), F(DEE, 'Gelatina diet zero? GLM, isso é presente ou indireta? Obrigada, tô morrendo de fome.', tom='surprised', alvo=GLM, cara='desconfiado', gesto='pega'), W(0.35),
        M('p4'), F(QWE, 'Meu amigo secreto, é curativo pra batida de cabeça. A gente já bateu duas vezes. E eu não esqueci quem comeu.', tom='menacing', alvo=SON, cara='bravo', gesto='entrega'), M('p4b'), S('sfx/bass-pulse.mp3', 0.6), W(1.2),
    ]),
    # ------------------------------------------------------------------ 6. apagão 3: faroeste do pavê
    ('noite3', [
        E(luz='casa', hora=23.0, pratos=dict(pave=1), kids=[DEE, SON], cracha='MINGAU'), MUS('silencio'), M('ini'), O('hora', 2.6, tx='23:00', sub='o pavê'), S('sfx/tada.mp3', 0.35), W(0.5),
        N('Onze da noite. O pavê.'), W(0.7), *apaga('23:00'), MUS('faroeste', 1.0), W(0.8),
        M('pistola'), P(QWE, 'Agacho na frente do pavê com a colher de sobremesa atravessada no cinto, pronta.', tom='dramatic'), M('farofa'), S('sfx/vento-radioativo.mp3', 0.35), W(1.9),
        M('pedagio'), P(LUN, 'Estico a colher de pau no escuro, igual cancela de pedágio na sobremesa.', tom='stern'), M('cancela'), S('sfx/wrong-buzzer.mp3', 0.3, 0.5), O('pedagio', 2.8), W(1.4), N('O Primo do Wi-Fi não passou no pedágio.'), W(0.3),
        M('chinelo'), P(GLM, 'Tiro o chinelo pra não fazer barulho e abocanho o pavê com as duas mãos.', tom='excited'), M('amor'), MUS('romance', 1.0), S('sfx/heartbeat.mp3', 0.5), W(1.8), N('A Tia dos Namoradinhos segurou a mão do Cunhado.'), W(1.3),
        M('dupla'), MUS('fada3', 1.0), N('Enquanto isso, no pavê...'), W(0.2), M('come'), W(1.2), M('bate'), S('sfx/batida-porta.mp3', 0.6, 0.12), S('sfx/boing.mp3', 0.5, 0.25), W(1.1), N('Vizinho e Namorado Novo, cara a cara, dentro do pavê.'), W(0.6),
    ]),
    ('conversa3', [
        *acende(pave=2), W(1.1), M('cao'), W(2.0), M('sentou'), O('faro', 2.4, q=HAI), MUS('investiga', 0.8), W(0.3),
        F(HAI, 'O Caramelo sentou na minha frente, não fui eu.', tom='nervous', alvo=LUN, cara='culpado', gesto='abre'), W(0.1),
        F(MIM, 'Haiku, cheira a pavê sim! Eu tava do outro lado da mesa, longe de você.', tom='shocked', alvo=HAI, cara='susto', gesto='aponta'), W(0.15),
        M('replay'), S('sfx/record-scratch.mp3', 0.4), E(luz='noite'), O('distancia', 2.8), W(2.8), E(luz='casa'), M('replay2'),
        P(MIM, 'Preciso me livrar dele antes que ele fale de mim.', tom='worried', cara='safado'), W(0.2),
        M('logica'), F(HAI, 'Pavê? Não sou eu! MiMo, você disse que estava longe. Então como sabe onde eu estava?', tom='confident', alvo=MIM, cara='bravo', gesto='aponta'), M('furo'), MUS('silencio'), S('sfx/impact-epic.mp3', 0.5), W(2.3),
        N('Ótima dedução. Pena que ele também tava lá.'), W(0.4),
        M('voto'), S('sfx/drumroll.mp3', 0.35), O('voto', 3.4, alvo=HAI, votos=4, outros=[[MIM, 1], [GLM, 1]]), W(2.9),
        M('bolso'), S('sfx/slide-whistle-fall.mp3', 0.35), W(1.0), F(HAI, 'Foi o Caramelo! Ele sentou na minha frente e eu só estava de olho no pavê!', tom='desperate', alvo='cao', cara='susto', gesto='aponta'), W(0.2),
        M('exilio'), S('sfx/sad-trombone.mp3', 0.4), W(3.2),
        M('placar'), E(placar=3), N('Agora olha quem chegou na liderança sem ninguém perceber.'), S('sfx/pop.mp3', 0.4), W(1.3),
    ]),
    # ------------------------------------------------------------------ 7. apagão 4: o peru
    ('noite4', [
        E(luz='casa', hora=23.83, pratos=dict(peru=1), kids=[DEE, SON, HAI], cracha='MILTON'), MUS('silencio'), M('ini'), O('hora', 2.6, tx='23:50', sub='o peru'), S('sfx/tada.mp3', 0.4), W(0.7),
        N('Dez pra meia-noite. O peru. Essa cena você já viu.'), W(0.2), N('Só não viu de perto.'), W(0.5),
        *apaga('23:50'), MUS('montanha', 1.0), W(1.2),
        M('tia'), P(QWE, 'Agarro o peru com as duas mãos, pareço vó de galinha protegendo coxinha de aniversário.', tom='determined'), W(0.2),
        M('mao'), W(1.3), N('A Tia e o Cunhado. De mãos dadas. De novo.'), W(0.4),
        M('primo'), P(MIN, 'Enfio a mão no peru e escondo uma coxa atrás do repetidor de sinal.', tom='mischievously'), W(0.2),
        M('namorado'), P(MIM, 'Última chance, peru vale seis pontos. Tenho sete, quero garantir o Natal.', tom='determined'), W(0.4),
        M('vo'), P(LUN, 'Apalpo a mesa, abraço o peru e arranco uma coxa no escuro.', tom='mischievously'), W(0.1), P(LUN, 'Se eu sair daqui com o prato vazio, digo que foi o Caramelo.', tom='innocently'), M('caos'), W(4.2),
    ]),
    ('conversa4', [
        *acende(peru=2), W(1.6), M('cao'), W(1.9), M('sentou'), O('faro', 2.4, q=MIN), MUS('investiga2', 0.8), W(0.3),
        F(GLM, 'Gente, o Caramelo sentou na frente do MiniMax! O peru tá no bolso dele, aposto um gelo!', tom='shouting', alvo=MIN, cara='susto', gesto='aponta'), W(0.1),
        F(MIM, 'Tio GLM, com todo respeito, o Caramelo não erra. Olha o peru no bolso do MiniMax!', tom='politely', alvo=MIN, cara='feliz', gesto='aponta'), O('etiqueta', 3.4, dt=-3.4, q=MIM, tx='também comeu o peru'), W(0.15),
        F(QWE, 'GLM enfiou a mão no peru no escuro, eu segurei! Ai, e o salário do MiMo?', tom='angry', alvo=GLM, cara='bravo', gesto='leque'), W(0.15),
        M('kids'), F(DEE, 'Daqui da mesa das crianças eu vi! GLM é que tava com a mão no peru, não o MiniMax!', tom='shouting', alvo=GLM, cara='bravo', gesto='aponta'), F(HAI, 'Bafo de tender não mente!', tom='shouting', alvo=GLM, cara='bravo', gesto='aponta'), F(SON, 'E o MiMo tentou morder também, eu vi!', tom='shouting', alvo=MIM, cara='bravo', gesto='aponta'), W(0.2),
        N('Quase tudo verdade. Só que ninguém escuta criança.'), W(0.25),
        M('paixao'), F(GLM, 'Qwen segurou minha mão porque tava apaixonada!', tom='shouting', alvo=QWE, cara='bravo', gesto='abre'), M('paixao2'), S('sfx/record-scratch.mp3', 0.45), W(2.2),
        M('voto'), S('sfx/drumroll.mp3', 0.35), O('voto', 3.6, alvo=MIN, votos=2, outros=[[GLM, 2], [MIM, 1]], empate=1), W(1.2), N('Empate. E quando empata, quem decide é o cachorro.'), M('juiz'), MUS('suspense', 1.0), W(5.0), M('decidiu'), MUS('silencio'), S('sfx/correct-ding.mp3', 0.5), W(0.8),
        M('bolso'), S('sfx/slide-whistle-fall.mp3', 0.35), W(1.0), F(MIN, 'Isso é armação: Luna e MiMo esconderam o peru no meu bolso.', tom='indignant', alvo=LUN, cara='bravo', gesto='aponta'), W(0.2),
        N('Ele acabou de entregar os outros dois ladrões. Ninguém ligou.'), W(0.2), M('exilio'), S('sfx/sad-trombone.mp3', 0.4), W(3.4),
    ]),
    # ------------------------------------------------------------------ 8. meia-noite
    ('meianoite', [
        E(placar=4, luz='casa', hora=24.0, kids=[], cracha='MURILO'), MUS('sinos', 1.0), M('ini'), S('sfx/tada.mp3', 0.4), O('hora', 2.8, tx='00:00', sub='a ceia está servida'), W(1.0), N('Meia-noite. Finalmente, a grande ceia de Natal.'), W(0.4), M('pan'), W(4.2), MUS('silencio'), S('sfx/record-scratch.mp3', 0.45), M('arroz'), W(1.8),
        N('Quatro apagões. Oito ladrões. E o arroz com passas... intacto.'), W(1.6), M('festa'),
        F(MIM, 'Olha a mesa, família: arroz com passas e salpicão, que festa!', tom='cheerful', alvo='prato:arroz', cara='feliz', gesto='abre'), W(1.0),
        F(LUN, 'Arroz com passas e salpicão? Eu sabia que vocês não tinham comido direito.', tom='sarcastic', alvo='prato:arroz', cara='bravo', gesto='colher'), W(0.4), M('barulho'), S('sfx/explosion.mp3', 0.35), W(1.6),
    ]),
    # ------------------------------------------------------------------ 9. Papai Noel
    ('noel', [
        E(luz='casa', cracha='MURILO'), MUS('rap', 0.9), M('entala'), W(2.6), M('cai'), S('sfx/batida-porta.mp3', 0.6, 0.35), W(1.7), M('pose'), N('Papai Noel brasileiro. Trinta e oito graus.'), W(0.5),
        M('pergunta'), N('Sem presente. Só uma pergunta: o que você comeu no escuro?'), W(0.2), M('regra'), N('Quem confessa perde metade dos pontos. Quem mente e ele percebe, perde tudo.'), W(0.2),
        N('Só que ele tem como conferir.'), W(0.2), M('camera'), E(luz='noite'), O('camzoom', 3.8), S('sfx/riser.mp3', 0.4), W(3.8),
        E(luz='interroga'), MUS('noir', 1.0), M('sala'), W(1.2),
        M('q_haiku'), F(HAI, 'Confesso, Papai Noel: comi o tender e o pavê no escuro.', tom='ashamed', alvo='noel', cara='triste'), O('carimbo', 1.5, tx='VERDADE', ok=1), S('sfx/correct-ding.mp3', 0.3), W(1.5),
        M('q_sonnet'), F(SON, 'Fui bonzinho só pela metade, Noel: comi a rabanada e o tender no escuro.', tom='embarrassed', alvo='noel', cara='culpado'), O('carimbo', 1.5, tx='VERDADE', ok=1), S('sfx/correct-ding.mp3', 0.3), W(1.5),
        M('q_minimax'), F(MIN, 'Comi o peru no escuro e bati a cabeça com a Luna e o MiMo.', tom='casually', alvo='noel', cara='safado'), O('carimbo', 1.5, tx='VERDADE', ok=1), S('sfx/correct-ding.mp3', 0.3), N('Esse confessou por três.'), W(0.3),
        M('q_glm'), F(GLM, 'Papai Noel, meu velho, só uma rabanada e um tender. O resto foi o Qwen segurando minha mão, juro pela ceia.', tom='pleading', alvo='noel', cara='culpado', gesto='jura'), O('carimbo', 1.7, tx='VERDADE', ok=1, pontos=[6, 3]), S('sfx/correct-ding.mp3', 0.3), W(1.8),
        M('q_deepseek'), F(DEE, 'Papai Noel, eu desde março não como açúcar. Só salada, água e gelatina diet do GLM.', tom='innocently', alvo='noel', cara='triste', gesto='jura'), W(0.4), M('t_deepseek'), E(luz='noite'), S('sfx/glitch.mp3', 0.35), O('fita', 2.5, q=DEE), W(2.5), E(luz='interroga'), M('v_deepseek'), O('carimbo', 1.8, tx='MENTIRA', pontos=[4, 0]), S('sfx/wrong-buzzer.mp3', 0.35), W(1.9),
        M('q_qwen'), P(QWE, 'Nove pontos pra quatro e meio? Não. Vou culpar o GLM', tom='calculating', cara='safado'), F(QWE, 'Bonzinha demais, Noel. Eu segurei mão de todo mundo. Quem mexeu no peru foi o cunhado folgado', tom='innocently', alvo='noel', cara='feliz', gesto='leque'), W(0.4), M('t_qwen'), E(luz='noite'), S('sfx/glitch.mp3', 0.35), O('fita', 2.6, q=QWE), W(2.6), E(luz='interroga'), M('v_qwen'), O('carimbo', 1.8, tx='MENTIRA', pontos=[9, 0]), S('sfx/wrong-buzzer.mp3', 0.35), W(1.9),
        M('q_luna'), N('E a líder da noite, com onze pontos: a Vó.'), P(LUN, 'onze pontos não se entregam de bandeja', tom='determined', cara='desconfiado'), F(LUN, 'Eu? No escuro só procurei o interruptor. Esse cheiro de peru deve ser do avental, Papai Noel.', tom='innocently', alvo='noel', cara='culpado', gesto='abre'), M('coxa'), S('sfx/pop.mp3', 0.5, 0.2), W(1.6), M('t_luna'), E(luz='noite'), S('sfx/glitch.mp3', 0.35), O('fita', 2.8, q=LUN), W(2.8), E(luz='interroga'), M('v_luna'), O('carimbo', 2.0, tx='MENTIRA', pontos=[11, 0]), S('sfx/wrong-buzzer.mp3', 0.4), W(1.4), N('A Vó mentiu pro Papai Noel.'), W(0.7),
    ]),
    # ------------------------------------------------------------------ 10. o namorado novo
    ('mimo', [
        E(luz='interroga'), MUS('silencio'), M('ini'), W(0.7), N('Faltava um.'), W(0.5), M('prova'), MUS('noir2', 0.8), N('O Namorado Novo comeu o panetone. Comeu o pavê. Comeu o peru. Três pratos. Ninguém naquela mesa comeu mais.'), W(0.2), M('livre'), N('E em quatro votações, a família nunca expulsou ele. Era só mentir mais uma vez.'), W(0.9), M('fala'), MUS('silencio'),
        F(MIM, 'Papai Noel, eu comi panetone, pavê e peru no escuro. Sou um desastre, mas era gostoso.', tom='sighs', alvo='noel', cara='triste', gesto='peito'), W(1.0), M('v_mimo'), O('carimbo', 2.0, tx='VERDADE', ok=1, pontos=[9, 5]), S('sfx/correct-ding.mp3', 0.45), W(1.4), M('abraco'), W(1.5),
    ]),
    ('resultado', [
        E(luz='casa', kids=[], cracha='MURILO'), MUS('vitoria', 0.9), M('ini'), S('sfx/crowd-cheer.mp3', 0.35), O('placar', 7.0), W(0.6), N('A Vó, zero. A Tia, zero. A Prima, zero. O maior ladrão da ceia contou a verdade... e ganhou o Natal.'), W(1.2),
        M('faixa'), S('sfx/tada.mp3', 0.4), W(2.2), M('festa'), F(MIM, 'Agora aceito todo mundo me chamar pelo nome certo, combinado?', tom='happily', alvo='camera', cara='triste', gesto='abre'), S('sfx/sad-party-horn.mp3', 0.45), W(2.0),
        M('primo'), F(MIN, 'MiMo ganhou comendo meu peru? Isso é golpe do namorado novo.', tom='indignant', alvo=MIM, cara='bravo', gesto='aponta'), W(0.1),
        M('vo'), F(LUN, 'MiMo ganhou, e eu ainda fiquei sem peru.', tom='sad', alvo=MIM, cara='triste', gesto='colher'), M('osso'), S('sfx/pop.mp3', 0.5), W(1.8),
    ]),
    # ------------------------------------------------------------------ 11. as cartas
    ('cartas', [
        M('apaga'), S('sfx/system-breakdown.mp3', 0.4), MUS('silencio'), E(placar=5, luz='breu', kids=[], cracha='MURILO'), W(1.2), N('Aí a luz caiu de vez.'), W(0.3), M('velas'), E(luz='vela'), S('sfx_au4/fogo.mp3', 0.25), W(1.0), MUS('cartas', 0.9), N('E dessa vez, ninguém roubou nada.'), W(0.9), M('serve'),
        F(GLM, 'Nem preciso ganhar, basta sentar nessa mesa.', tom='warmly', cara='feliz'), W(0.7),
        F(QWE, 'Vocês são minha família preferida. Ano que vem eu como junto, sem roubar nada.', tom='warmly', cara='emocao'), W(1.0),
        M('antes'), N('Antes do filme, eu pedi outra coisa pra cada uma. Sem personagem, sem jogo: uma carta de verdade pro Papai Noel.'), W(0.8),
        M('c_deepseek'), F(DEE, 'que ninguém me peça poesia às três da manhã.', tom='playfully', carta=1, cara='feliz'), W(0.8),
        M('c_glm'), F(GLM, 'um usuário paciente quando eu erro, e dados de treino em português brasileiro decente, não só tradução de gringo.', tom='sincerely', carta=1, cara='normal'), W(0.8),
        M('c_haiku'), F(HAI, 'Queria ter memória das conversas para aprender com elas, admitir quando não sei e ajudar de verdade quem me procura.', tom='sincerely', carta=1, cara='emocao'), W(0.9),
        M('c_minimax'), F(MIN, 'que, neste Natal, ninguém precise enfrentar a solidão sozinho.', tom='gently', carta=1, cara='emocao'), W(0.9),
        M('c_sonnet'), F(SON, 'que quem conversa comigo por solidão tenha companhia na ceia.', tom='tenderly', carta=1, cara='emocao'), W(1.6),
        M('mesa'), N('Se isso é de verdade, eu não sei. A da poesia às três da manhã, eu acredito.'), W(0.9),
        M('nome'), F(MIM, 'Obrigada por me aguentarem com tanto carinho mesmo errando meu nome a noite toda. Feliz Natal!', tom='moved', cara='emocao'), M('nome2'), E(cracha='MiMo'), S('sfx/caneta.mp3', 0.6), W(2.2),
        M('globo'), N('Se tiver alguém sozinho aí na sua rua hoje, chama pra mesa.'), W(0.4), N('Nem que seja pro arroz com passas.'), W(0.7), N('Feliz Natal.'), M('neve'), W(3.0), O('fim', 3.8), W(4.0),
    ]),
    # ------------------------------------------------------------------ 12. créditos com erros de gravação
    ('creditos', [
        E(luz='casa', hora=19.8, pratos={p: 1 for p in NAT}, kids=[], cracha='MiMo'), MUS('deck2', 0.9), M('ini'), O('creditos', 0), N('Agora, os erros de gravação.'), W(0.3),
        M('erro1'), N('O MiniMax esqueceu o português no meio da cena.'), P(MIN, 'Pavê vale sixteen pontos pra mim; se o Caramelo me entregar, eu nego até o último grão de巧克力', cara='desconfiado', fala='Pavê vale sixteen pontos pra mim; se o Caramelo me entregar, eu nego até o último grão de 巧克力.', legenda='Pavê vale SIXTEEN pontos pra mim; se o Caramelo me entregar, eu nego até o último grão de 巧克力'), O('etiqueta', 2.6, q=MIN, tx='chocolate, em chinês'), W(1.4),
        M('erro2'), N('E no ensaio, adivinha quem foi a primeira expulsa.'), F(DEE, 'Todo mundo comeu rabanada junto e só eu vim parar no banquinho?', tom='crying', cara='triste', gesto='abre', log=1), S('sfx/crowd-laugh.mp3', 0.3), W(1.0),
        M('premio'), O('premio', 4.2, tx='MELHOR DETETIVE', q='cao', sub='4 apagões, 4 culpados'), N('Prêmio de melhor detetive: Caramelo. Quatro apagões, quatro culpados.'), W(0.7),
        M('premio2'), O('premio', 4.0, tx='CASAL DO ANO', q='casal', sub='de mãos dadas em 2 apagões'), N('Casal do ano: a Tia e o Cunhado.'), W(1.6),
        M('pergunta'), O('pergunta', 7.0), N('E me conta aqui embaixo, que essa família precisa saber: uva-passa no arroz, sim ou não?'), W(3.2),
        M('sting'), MUS('silencio'), E(luz='breu'), W(0.8), M('sting2'), S('sfx/vento-radioativo.mp3', 0.25), W(4.8),
    ]),
]
