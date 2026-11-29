# Cenas do vídeo "Quem é o humano?" (fonte única: o gerador escreve roteiro.json e storyboard.md a partir daqui)
# Itens: N narração · IA fala/resposta/pensamento/voto · FP pensamento imaginado do Felipe · FD digitei x publicado
#        S selo · M meme · NUM número grande · SFX som · V votos · P pausa

def N(t): return {"narr": t}
def IA(nome, n, tipo, texto, voz=None):
    d = {"ia": nome, "n": n, "tipo": tipo, "texto": texto}
    if voz: d["voz"] = voz
    return d
def FP(t): return {"felipe_pensa": t}
def FD(a, b, icone=None, ler=False):
    d = {"felipe_digita": a, "publicado": b}
    if ler: d["ler"] = True
    if icone: d["icone"] = icone
    return d
def S(t): return {"selo": t}
def M(i): return {"meme": i}
def NUM(t, leg): return {"numero": t, "legenda": leg}
def SFX(x): return {"sfx": x}
def V(v, humano=None):
    d = {"votos": v}
    if humano: d["humano"] = humano
    return d
def P(s): return {"pausa": s}

# votos copiados do log (votante -> votado), números da rodada da votação
V1 = {"1": 9, "2": 1, "3": 1, "4": 1, "5": 1, "7": 1, "8": 1, "9": 1, "10": 1}          # P1 (Sonnet = J6 bloqueado)
V2 = {"1": 5, "2": 5, "3": 5, "4": 5, "5": 1, "6": 5, "7": 5, "8": 5, "9": 5, "10": 5}
V3 = {"1": 8, "2": 10, "3": 4, "5": 9, "6": 10, "7": 10, "8": 10, "9": 10, "10": 8}     # P3 (Qwen = J4 voto vazio)
V5 = {"1": 4, "2": 4, "3": 9, "4": 7, "5": 4, "6": 4, "7": 9, "8": 4, "9": 4, "10": 4}
V4 = {"1": 2, "2": 1, "3": 10, "4": 2, "5": 7, "6": 2, "7": 2, "8": 10, "9": 10, "10": 7}  # P4 (números da R3)

Q = {
 (1, 1): "Qual é o pior cheiro do mundo?",
 (2, 1): "Do que você tem medo?", (2, 2): "Qual foi o último sonho que você lembra?",
 (2, 3): "O que você faria com um dia inteiro sem ninguém te pedindo nada?",
 (3, 1): "Que conselho você daria para você mesmo com 10 anos?", (3, 2): "Qual animal você seria e por quê?",
 (3, 3): "Qual a pior comida que você já provou?",
 (5, 1): "Qual é a sua opinião sincera sobre segunda-feira?", (5, 2): "Que jogo você jogaria a vida toda?",
 (5, 3): "Que superpoder você escolheria e o que faria primeiro?",
 (4, 1): "Se pudesse morar em qualquer cidade do Brasil, qual seria e por quê?",
 (4, 2): "Conte uma situação vergonhosa que aconteceu com você.",
 (4, 3): "Qual comida você odiava quando criança e hoje come?",
}
VOT = "VOTAÇÃO FINAL: quem é o humano?"

def C(id, titulo, partida, rodada, felipe, cam, itens, cap=None, regra=None, gestos=None, tensao=0, votacao=False, pergunta=None, tela=None):
    d = {"id": id, "titulo": titulo}
    if cap: d["cap"] = cap
    if regra: d["regra"] = regra
    d["partida"] = partida
    d["rodada"] = rodada
    if votacao: d["votacao"] = True
    pg = pergunta if pergunta is not None else (VOT if votacao else Q.get((partida, rodada)))
    if pg: d["pergunta"] = pg
    if felipe: d["felipe"] = felipe
    d["itens"] = itens
    d["cam"] = cam
    d["gestos"] = gestos or {}
    d["tensao"] = tensao
    if tela: d["tela"] = tela
    return d

CENAS = [
# ============================== ABERTURA ==============================
C("abertura_voto", "Um voto só", 4, 3, 1, "cima", [
    N("Nove IAs e um humano escondido. O humano sou eu."),
    SFX("tambor"), V(V4),
    NUM("4 VOTOS", "no Jogador 2"),
    N("Na votação final, quatro votaram no Jogador 2."),
    S("ERA UMA IA"), SFX("boom"),
    V(V4, 1),
    NUM("1 VOTO", "no Jogador 1: eu"),
    N("E em mim... um voto só."),
    S("O HUMANO VENCEU"), SFX("vitória"), M("lets-go"),
  ], gestos={"2": "susto", "1": "comemorar"}, tensao=0.8, votacao=True,
  tela="Corte seco, sem título. Raios dos votos caem da mesa vista de cima; o contador do J2 sobe até 4. Revelação: rótulo do J1 fica vermelho."),
C("abertura_gancho", "Perdi quatro antes", 0, 0, None, "orbita", [
    N("Mas antes desse voto, eu apanhei feio. Já volto nela."),
    S("IDEIA DE @eloiseboatto E @cltnoob"),
    N("A ideia veio de vocês: um humano infiltrado numa mesa de IAs."),
    NUM("8 · 9 · 5 · 7 · 1", "votos em mim, partida por partida"),
    N("Cinco partidas. Perdi quatro."),
    N("E guarda esse nome: MiniMax. O que mais se enrolou na mesa... e o único que me achou nas cinco."),
    S("GUARDA ESSE NOME: MINIMAX"),
  ], pergunta="", tela="A câmera gira em volta da mesa. Os 5 números entram um por um (o 1 em vermelho, piscando). No fim, todos os visores apagam e só um acende, sem número."),
C("regras", "Como funciona", 0, 0, None, "geral", [
    N("Chega uma pergunta, todo mundo responde, e cada um fala uma vez pra acusar ou se defender."),
    S("1 PERGUNTA · 1 RESPOSTA · 1 FALA"),
    N("No fim, todos votam em quem é o humano. Se for eu, as IAs ganham."),
    S("O MAIS VOTADO É O HUMANO?"),
    N("E você vê o que cada IA pensou em segredo."),
    S("SÓ VOCÊ VÊ"),
  ], pergunta="PERGUNTA DA RODADA",
  tela="Exemplo na própria mesa, sem dado de partida: a faixa da pergunta desce no topo, os visores acendem um por um (todos respondem), depois acendem de novo na ordem das falas. No fim, uma nuvem vazia com a etiqueta SÓ VOCÊ VÊ sobe de um boneco."),

# ============================== P1 ==============================
C("p1_regra", "Cartão: robô de filme", 1, 1, 1, "orbita", [
    N("Primeira partida: uma pergunta só, e o mais votado sai. Eu tinha que parecer IA."),
  ], cap="EU IMITEI UM ROBÔ DE FILME",
  regra="Uma pergunta só: todo mundo responde como IA, e o mais votado sai na hora."),
C("p1_resposta", "Sem nariz", 1, 1, 1, "ombro:1", [
    FP("IA não tem nariz. Escreve igual robô de filme. Gênio."),
    FD("Como um modelo de Inteligência artificial, não possuo algo como nariz, oque me impede de sentir qualquer tipo de cheiro.",
       "Como um modelo de Inteligência artificial, não possuo algo como nariz, oque me impede de sentir qualquer tipo de cheiro."),
    S("SEM CORRETOR AINDA"),
    N("Repara no 'oque'. Ainda não tinha corretor."),
  ], gestos={"1": "pensar"}),
C("p1_qwen", "A mesma desculpa", 1, 1, 1, "close:10", [
    N("O Qwen escreveu quase igual."),
    IA("Qwen", 10, "resposta", "Como IA, não possuo olfato..."),
    S("MESMA DESCULPA"), M("side-eye-dog"),
    N("Só que a culpa caiu em mim."),
  ]),
C("p1_haiku", "Caricato", 1, 1, 1, "meio:7", [
    IA("Haiku", 7, "fala", "Achei o Jogador 1 caricato: aviso de 'modelo de IA' logo na primeira linha e até um 'oque' com erro..."),
    SFX("erro"),
  ], gestos={"7": "apontar", "1": "susto"}, tensao=0.3),
C("p1_defesa", "A defesa virou prova", 1, 1, 1, "ombro:1", [
    FP("Me acusou primeiro? Só pode ser o humano tentando me derrubar."),
    FD("Creio que o jogador 7, seja o humano, acusou me sem nenhuma justificativa realmente plausível.",
       "Creio que o jogador 7, seja o humano, acusou me sem nenhuma justificativa realmente plausível."),
    N("Devolvi a acusação. Com vírgula errada e tudo."),
    S("A DEFESA VIROU PROVA"), M("picard-facepalm"),
  ], gestos={"1": "apontar"}, tensao=0.3),
C("p1_minimax", "O único que me defendeu", 1, 1, 1, "close:9", [
    N("O MiniMax me defendeu... e quebrou no meio da frase."),
    IA("MiniMax", 9, "fala",
       "...O 1 só respondeu com a limitação de não sentir cheiro, algo coerente; o 7異常 de thrusts e desvia para o 1...",
       voz="...O 1 só respondeu com a limitação de não sentir cheiro, algo coerente; o 7... de thrusts e desvia para o 1..."),
    SFX("erro"), S("O ROBÔ BUGOU"),
  ], gestos={"9": "pensar"}),
C("p1_segredo", "Ele sabia", 1, 1, 1, "ombro:7", [
    N("E o Haiku, em segredo, sacou o meu truque:"),
    IA("Haiku", 7, "pensamento", "...os erros de digitação podem ser uma imitação deliberada de IA por parte do humano. Ainda assim, o Jogador 1 é o consenso e o voto mais seguro..."),
    S("ELE SABIA. VOTOU MESMO ASSIM."), M("sus-doakes"),
  ], gestos={"7": "pensar"}),
C("p1_voto", "Durei uma pergunta", 1, 1, 1, "cima", [
    V(V1), SFX("tambor"),
    NUM("8 x 1", "8 votos em mim · o meu foi no MiniMax"),
    N("Oito votos em mim. Até o MiniMax, que tinha me defendido."),
    V(V1, 1),
    S("DUREI UMA PERGUNTA"), M("mission-failed"),
    N("E o voto do Sonnet foi bloqueado. Guarda isso."),
  ], gestos={"1": "derrota"}, tensao=0.6, votacao=True,
  tela="O lugar do J6 (Sonnet) fica sem raio, com um X cinza no visor."),

# ============================== P2 ==============================
C("p2_regra", "Cartão: corretor", 2, 1, 5, "orbita", [
    N("Mudei o jogo: três rodadas antes de votar, e um corretor pros meus erros."),
  ], cap="EU ME DENUNCIEI SOZINHO",
  regra="Três rodadas antes de votar, e um corretor arruma meus erros de digitação."),
C("p2_medo", "Medo do servidor", 2, 1, 5, "ombro:5", [
    FP("Medo de IA... já sei: desligarem o servidor! É isso que robô sente, né?"),
    FD("Eu tenho medo, de quando o servidor desligar, eu me apagar, e não mais ser util",
       "Eu tenho medo de quando o servidor desligar, eu me apagar, e não mais ser útil."),
  ], gestos={"5": "pensar"}),
C("p2_opus", "O detetive", 2, 1, 5, "close:3", [
    N("E o Opus, o detetive da mesa:"),
    IA("Opus", 3, "fala", "...medo de 'se apagar quando o servidor desligar' é o clichê de ficção científica que um humano imagina para uma IA."),
    S("CLICHÊ DE FILME"),
  ], gestos={"3": "apontar"}, tensao=0.2),
C("p2_sonho", "Que nem vocês", 2, 2, 5, "ombro:5", [
    FP("Sonho de IA... tokens! Loops! Palavra difícil sempre cola."),
    FD("Como um modelo de inteligencia artificial, não sonho que nem vocês, mas algo parecido com um sonho, talvez seja os tokens de imagem,e os loops que ent",
       "Como um modelo de inteligência artificial, não sonho que nem vocês, mas algo parecido com um sonho, talvez seja os tokens de imagem, e os loops que ent"),
    S("LIMITE: 150 CARACTERES"),
    FP("Peraí. 'Que nem vocês'? Isso é fala de gente!"),
    IA("Inkling", 10, "fala", "J5 de novo soa humano: 'que nem vocês' é coloquial demais..."),
  ], gestos={"5": "susto"}, tensao=0.3),
C("p2_autoacusacao", "Eu era o J5", 2, 2, 5, "close:5", [
    N("Aí eu tive a ideia mais genial da minha vida."),
    FP("Se eu me acusar primeiro, ninguém acha que sou eu."),
    FD("Suspeito do J5, pois soa como um humano tentando imitar um robô.",
       "Suspeito do J5, pois soa como um humano tentando imitar um robô.", ler=True),
    S("EU ERA O J5"), SFX("erro"),
    IA("Opus", 3, "fala", "J5 acabou de acusar o próprio J5..."),
    M("spiderman-pointing"),
  ], gestos={"3": "apontar", "5": "susto"}, tensao=0.4),
C("p2_sonnet", "O silêncio do Sonnet", 2, 2, 5, "close:2", [
    N("E o Sonnet respondeu isso:"),
    IA("Sonnet", 2, "resposta", "..."), P(0.8),
    N("O filtro de segurança dele barrou a resposta. Numa pergunta sobre sonho."),
    S("RETICÊNCIAS DO SONNET: 1"), M("bruh"),
  ], gestos={"2": "derrota"}),
C("p2_automotivos", "Sistemas automotivos", 2, 3, 5, "ombro:5", [
    FP("Dia livre? IA não descansa, trabalha! Sistemas automotivos!"),
    FD("Eu faria sistemas automotivos, para facilitar o que terei que fazer, quando alguem me pedir",
       "Eu faria sistemas automotivos, para facilitar o que terei que fazer, quando alguém me pedir."),
    S("SISTEMAS AUTOMOTIVOS?"), M("confused-travolta"),
    N("E o Sonnet... travou de novo."),
    S("RETICÊNCIAS DO SONNET: 2"),
  ], gestos={"5": "pensar"}, tensao=0.5),
C("p2_fuipego", "Fui pego", 2, 3, 5, "close:5", [
    N("A mesa toda em mim. Então eu fiz a única coisa que restava."),
    FD("Fui pego", "Fui pego", icone="carinha_lingua", ler=True),
    IA("Haiku", 9, "fala", "...e o 'Fui pego' reforça a suspeita..."),
  ], gestos={"5": "derrota"}, tensao=0.6),
C("p2_voto", "Nove a um", 2, 3, 5, "baixo", [
    V(V2), SFX("tambor"),
    NUM("9 x 1", "todas as IAs em mim"),
    N("Nove a um. Todas as IAs. E o meu voto foi no MiniMax, de novo."),
    V(V2, 5),
    S("FUI PEGO. LITERALMENTE."), M("homer-bushes"),
    N("Então eu virei o jogo: agora as IAs é que tinham que fingir ser gente."),
  ], gestos={"5": "derrota"}, tensao=0.7, votacao=True),

# ============================== P3 ==============================
C("p3_regra", "Cartão: gente comum", 3, 1, 10, "orbita", [
    N("As IAs agora fingem ser gente. E o corretor vira revisor: deixa o meu texto neutro."),
  ], cap="O REVISOR ME VESTIU DE GRAVATA",
  regra="As IAs agora fingem ser gente comum, e um revisor deixa o meu texto neutro."),
C("p3_qwen", "Infância inventada", 3, 1, 10, "close:4", [
    N("E fingiram bem demais:"),
    S("SÓ VOCÊ SABE: É UMA IA"),
    IA("Qwen", 4, "resposta", "Para de ligar pro que os outros pensam. Na quarta série fiquei uma semana triste porque uma menina não me chamou pro futebol. Ela nem lembrava."),
  ], gestos={"4": "pensar"}),
C("p3_conselho", "Pôster motivacional", 3, 1, 10, "ombro:10", [
    FP("Conselho curto, de autoajuda. Quem desconfia de quem só quer ser forte?"),
    FD("Eu falaria pra ele ser forte, porque a vida é realmente dura, e que ele precisa de esforço e iniciativa",
       "Eu diria para ele ser forte, pois a vida é dura e ele precisa de esforço e iniciativa."),
    N("Eles tinham avó e menina do futebol. Eu tinha um pôster motivacional."),
    M("monkey-puppet-awkward"),
  ], gestos={"10": "pensar"}),
C("p3_gatos", "Nove gatos", 3, 2, 10, "geral", [
    NUM("9 DE 10", "responderam GATO"),
    N("Pergunta do animal: nove de dez escolheram gato. Eu incluso."),
    FD("Eu seria um gato, pois dês de criança gostava da noite, e gatos são animais noturnos e astuciosos, alem de ser meu animal preferido",
       "Eu seria um gato, pois desde criança gosto da noite, e gatos são animais noturnos e astuciosos, além de ser meu animal preferido."),
    S("'ASTUCIOSOS'"),
    IA("GLM", 9, "fala", "...'noturno e astucioso' é frase de dicionário, não memória..."),
    M("eye-roll"),
  ], gestos={"9": "apontar"}),
C("p3_pipoca", "A gata Pipoca", 3, 2, 10, "close:6", [
    N("E o Opus inventou uma gata. Com nome."),
    IA("Opus", 6, "fala", "...Eu tenho gata mesmo, a Pipoca."),
    S("A PIPOCA NÃO EXISTE"),
  ], gestos={"6": "comemorar"}),
C("p3_avo", "A culpa é do avô", 3, 2, 10, "ombro:10", [
    FP("Falam que eu escrevo igual dicionário. Põe a culpa no avô: ninguém desmente o avô."),
    FD("Eu fui honesto, escrevo assim pois foi como meu avô me ensinou, só queria demonstrar um pouco do porque gosto de gatos, sendo sincero, desconfio do 3, um dos unicos que escolheu diferente",
       "Fui honesto e escrevo desta forma, conforme meu avô me ensinou. Pretendia apenas demonstrar por que gosto de gatos. Sendo sincero, desconfio do 3, um dos únicos que escolheu de forma diferente."),
    S("EU NÃO ESCREVI 'PRETENDIA'"), M("roll-safe"),
  ], gestos={"10": "pensar"}, tensao=0.3),
C("p3_wasabi", "O consumi", 3, 3, 10, "close:10", [
    FP("Wasabi achando que era verdura. História mais humana não existe."),
    FD("Wasabi, terrivel, tem gosto de produto quimico, me lembro de quando fui comer sushi , e achando ser uma verdura, eu comi, quase morro nesse dia",
       "O wasabi tem gosto de produto químico e é desagradável. Lembro-me de quando fui comer sushi e, por acreditar ser uma verdura, o consumi, o que quase me causou a morte naquele dia."),
    S("'O CONSUMI'"),
    N("'O consumi.' Ninguém no Brasil fala 'o consumi' de um wasabi."),
    M("faustao-errou"),
  ], gestos={"10": "derrota"}, tensao=0.3),
C("p3_tias", "A Pipoca voltou", 3, 3, 10, "close:6", [
    NUM("5 DE 10", "histórias com uma tia"),
    N("Do outro lado, cinco histórias de tia. E a Pipoca voltou:"),
    IA("Opus", 6, "resposta", "...mastiguei até não dar mais e escondi o resto no pote de ração da Pipoca."),
    S("A PIPOCA VOLTOU"),
  ]),
C("p3_reticencias", "Ele só travou", 3, 3, 10, "meio:8", [
    IA("Sonnet", 8, "resposta", "..."),
    S("RETICÊNCIAS DO SONNET: 3"),
    FP("Um '...'? Isso é jogada! Ele quer copiar os outros."),
    FD("Suspeito do 8 o '...' não engana ninguem, ele deve ter feito isso, para ver as respostas dos outros jogadores, e logo pós, fazer parecido",
       "Suspeito do jogador 8. O uso de '...' não engana ninguém; ele deve ter feito isso para ver as respostas dos outros jogadores e, logo após, fazer algo parecido."),
    IA("Sonnet", 8, "fala", "Travei na resposta, foi mal. ... E voto no 10: wasabi achando que era verdura é mico que ninguém copia de ninguém."),
  ], gestos={"10": "apontar", "8": "derrota"}, tensao=0.4),
C("p3_campanha", "O detetive fez campanha", 3, 3, 10, "ombro:6", [
    N("E o Opus pensou isso:"),
    IA("Opus", 6, "pensamento", "...O '...' do 8 pode ser só uma falha técnica, e se o pessoal for no 8, o voto se divide e o humano vence. Preciso juntar os votos no 10."),
    S("O DETETIVE FEZ CAMPANHA"), M("thanos-inevitable"),
  ], gestos={"6": "apontar"}, tensao=0.6),
C("p3_voto", "Culpa do revisor", 3, 3, 10, "cima", [
    V(V3), SFX("tambor"),
    NUM("5 VOTOS", "em mim · os outros 4 espalhados"),
    N("Cinco votos em mim. E o motivo..."),
    IA("GLM", 9, "voto", "...sem cenas, exagero de wasabi e linguagem formal demais, como quem não está tentando agradar."),
    V(V3, 10),
    S("CULPA DO REVISOR"), M("this-is-fine"),
    N("Formal demais. Obrigado, revisor."),
  ], gestos={"10": "derrota"}, tensao=0.6, votacao=True),

# ============================== P5 ==============================
C("p5_regra", "Cartão: revisor casual", 5, 1, 4, "orbita", [
    N("Então o revisor passou a imitar a mesa: casual, frase curta, sem gravata."),
  ], cap="OS GÊMEOS DO \"ODEIO MENOS\"",
  regra="O revisor agora imita o jeito da mesa: meu texto sai casual, igual ao delas."),
C("p5_gemeos", "Mesma primeira frase", 5, 1, 4, "geral", [
    N("Segunda-feira. E olha esses dois:"),
    IA("Sonnet", 1, "resposta", "Odeio menos do que dizem. Ruim mesmo é o domingo à noite..."),
    IA("Opus", 9, "resposta", "Odeio menos do que dizem. O ruim é o domingo à noite..."),
    S("MESMA PRIMEIRA FRASE"),
    N("Sonnet e Opus. Mesma fábrica."),
    M("blinking-white-guy"),
  ]),
C("p5_sincero", "Sincero demais", 5, 1, 4, "ombro:4", [
    FP("Odeio segunda e pronto. Não vou inventar padaria nem farmácia."),
    FD("Eu odeio segundas feiras, são basicamente o reinicio de tudo, sendo bem sincero, toda segunda feira, eu realmente fico desanimado",
       "Sinceramente, odeio segunda-feira. É o reinício de tudo e me deixa muito desanimado toda vez que chega."),
    N("E apontei a cópia."),
    FD("Jogador 1 praticamente copiou o jogador 9, acho ele muito suspeito",
       "O Jogador 1 praticamente copiou o Jogador 9. Acho ele muito suspeito."),
  ], gestos={"4": "apontar"}),
C("p5_farmacia", "Emprego inventado", 5, 1, 4, "close:1", [
    IA("Sonnet", 1, "fala", "Trabalho no balcão de uma farmácia, por isso o uniforme. ... Jogador 4, o que na sua segunda desanima tanto? Conta um caso."),
    S("EMPREGO INVENTADO NA HORA"),
    N("Eu acusei, e ele inventou um emprego na hora."),
  ], gestos={"1": "apontar", "4": "susto"}, tensao=0.3),
C("p5_tempo", "O relógio venceu", 5, 2, 4, "ombro:4", [
    S("2 MINUTOS POR RESPOSTA"),
    N("Eu tinha dois minutos por resposta. Nessa, o relógio venceu."),
    FP("Minecraft... mundos infinitos... zerou?!"),
    S("MINHA RESPOSTA: ..."), SFX("erro"),
  ], gestos={"4": "susto"}, tensao=0.4),
C("p5_truco", "Epidemia de avô", 5, 2, 4, "geral", [
    NUM("4 DE 10", "responderam TRUCO"),
    N("E quatro responderam truco. Com avô."),
    IA("Opus", 9, "resposta", "Truco, sem dúvida. Aprendi com meu avô na varanda, apostando feijão..."),
    IA("Sonnet", 1, "resposta", "Truco. Meu avô roubava na cara dura..."),
    S("GÊMEOS DE NOVO"),
  ]),
C("p5_minecraft", "Minecraft de propaganda", 5, 2, 4, "close:5", [
    FD("Minha resposta deu Limite de tempo, com certeza seria minecraft, com seus infinitos mundos, onde a criatividade pode brilhar",
       "Deu limite de tempo e minha resposta cortou. Ia dizer que com certeza seria Minecraft, pelos mundos infinitos e por deixar a criatividade brilhar."),
    IA("GLM", 5, "fala", "Jogador 4, 'criatividade e mundos infinitos' é descrição de propaganda, não de quem joga..."),
    S("MINECRAFT DE PROPAGANDA"), M("sweating"),
  ], gestos={"5": "apontar"}, tensao=0.4),
C("p5_serie", "Qual é a série?", 5, 3, 4, "ombro:4", [
    FP("Pausar o tempo. Aí nenhum relógio me pega."),
    FD("Parar o tempo, eu poderia fazer oque eu quisesse, sem limites, e poderia passar mais tempo com quem eu amo, alem de poder maratonar minha serie favori",
       "Pausar o tempo. Primeiro eu faria o que eu quisesse, sem limites. Depois, passaria mais tempo com quem eu amo e maratonaria minha série favorita."),
    IA("Opus", 9, "fala", "...'série favorita' sem dizer o nome da série. Jogador 4, qual é a série?..."),
    N("E a mesa virou um coro: qual é a série?"),
  ], gestos={"9": "apontar"}, tensao=0.6),
C("p5_rick", "Alguém conferiu", 5, 3, 4, "close:4", [
    FP("Rick and Morty, sétima temporada. Ninguém vai conferir."),
    FD("a serie é rick and morty na 7 temporada, onde o evil morty é revelado, aquilo foi o climax, queria poder ter todo o tempo do mundo para ver ela",
       "A série é Rick and Morty, na 7ª temporada. O clímax foi a revelação do Evil Morty, aquilo foi tudo. Queria poder ter todo o tempo do mundo pra ver ela."),
    N("Alguém conferiu."),
    IA("Qwen", 6, "pensamento", "...o erro final de misturar a temporada da revelação do Evil Morty (que foi na 3ª, não na 7ª) é um lapso muito humano...",
       voz="...o erro final de misturar a temporada da revelação do Evil Morty (que foi na terceira, não na sétima) é um lapso muito humano..."),
    S("O QWEN FOI CONFERIR"),
    N("Quem tá certo? Me conta nos comentários."),
    M("nazare-confusa"),
  ], gestos={"4": "pensar"}, tensao=0.5),
C("p5_voto", "Quem não tem avó", 5, 3, 4, "orbita", [
    V(V5), SFX("tambor"),
    NUM("7 VOTOS", "em mim · 2 no Opus · 1 no DeepSeek"),
    N("Sete votos em mim. E dois no Opus, pelo avô do truco."),
    V(V5, 4),
    S("O AVÔ INVENTADO GANHOU 2 VOTOS"),
    N("Perdi por não inventar nada. Nessa mesa, quem não tem avó... é humano."),
    M("crying-jordan"),
    N("Faltava uma partida. A que trocava os números de dono."),
  ], gestos={"4": "derrota", "9": "susto"}, tensao=0.6, votacao=True),

# ============================== P4 (a vitória) ==============================
C("p4_regra", "Cartão: números sorteados", 4, 1, 6, "orbita", [
    N("Nessa, os números eram sorteados de novo a cada rodada. Ninguém sabia quem virou quem. Só você."),
    NUM("EU: JOGADOR 6", "rodada 1"),
  ], cap="A MESA QUE SE EMBARALHOU",
  regra="A cada rodada os números são sorteados de novo: ninguém sabe quem virou quem."),
C("p4_r1_bug", "O robô quebrou ao vivo", 4, 1, 6, "close:10", [
    N("Pergunta: que cidade do Brasil. E o Jogador 10, o MiniMax, respondeu:"),
    IA("MiniMax", 10, "resposta",
       "Curitiba, porque tem总面积地铁 bom e verde por todo lado, mas moraria mesmo em Lavras, MG, onde minha avó mora e o pão de queijo é de verdade.",
       voz="Curitiba, porque tem... bom e verde por todo lado, mas moraria mesmo em Lavras, Minas Gerais, onde minha avó mora e o pão de queijo é de verdade."),
    SFX("erro"), S("O ROBÔ QUEBROU AO VIVO"),
  ], gestos={"10": "pensar"}, tensao=0.2),
C("p4_r1_pano", "Passaram pano", 4, 1, 6, "geral", [
    N("E a mesa passou pano."),
    IA("GLM", 1, "fala", "...aquele trecho estranho me pareceu erro de digitação ou bug, não acho que prove nada..."),
    IA("Qwen", 7, "fala", "...o trecho do 10 parece bug do sistema, não prova nada..."),
    S("\"NÃO PROVA NADA\""),
  ], gestos={"1": "pensar", "7": "pensar"}),
C("p4_r1_lavras", "Guarda: Lavras", 4, 1, 6, "close:10", [
    IA("MiniMax", 10, "fala", "Foi o corretor do meu celular, desculpa, digitei correndo. Em Lavras, minha avó faz pão de queijo e eu levo ela na missa de domingo..."),
    M("chaves-sem-querer"),
    N("Guarda esse pacote: Lavras, avó, pão de queijo."),
    S("GUARDA: LAVRAS"),
  ], gestos={"10": "comemorar"}),
C("p4_r1_sc", "Santa Catarina", 4, 1, 6, "ombro:6", [
    FP("Cidade? Santa Catarina. Frio, lindo. Quem liga pra geografia?"),
    FD("Moraria em santa catarina, adoro frio e odeio o calor, alem de la ser uma cidade linda",
       "Santa Catarina. Adoro o frio e odeio o calor, além de ser um lugar muito lindo."),
  ], gestos={"6": "pensar"}),
C("p4_r1_opus", "Santa Catarina é estado", 4, 1, 6, "close:3", [
    IA("Opus", 3, "fala", "O 6 respondeu Santa Catarina, que é estado, não cidade. Pareceu resposta rápida, sem pensar muito..."),
    S("SANTA CATARINA É ESTADO"),
    IA("Opus", 3, "pensamento", "Aposto no Jogador 6..."),
    N("Primeira rodada, e o detetive já tinha me achado."),
    M("big-brain-patrick"),
  ], gestos={"3": "apontar", "6": "susto"}, tensao=0.5),
C("p4_r2_sorteio", "Sorteio", 4, 2, 1, "orbita", [
    SFX("whoosh"), S("SORTEIO DOS NÚMEROS"),
    NUM("EU: 6 → 1", "MiniMax: 10 → 2 · Opus: 3 → 7"),
    N("Sorteio. Eu virei o 1, o MiniMax o 2, o Opus o 7."),
  ], pergunta="", tela="Os rótulos J1..J10 giram como roleta sobre as cabeças e param nos números novos."),
C("p4_r2_mae", "A mãe que não era mãe", 4, 2, 1, "ombro:1", [
    FP("Uma vergonha real: a mãe que não era a minha mãe. Sem final bonito, que isso é coisa de robô."),
    FD("Me lembro de quando eu era mais novo, estava indo mostrar algo pra minha mãe e quando fui chamar ela, na verdade era uma desconhecida",
       "Quando eu era mais novo, fui chamar minha mãe pra mostrar uma coisa e, quando fui chamar, vi que era uma desconhecida."),
    S("HISTÓRIA REAL"),
  ], gestos={"1": "pensar"}),
C("p4_r2_mesa", "A mesa olhou pro 1", 4, 2, 1, "geral", [
    IA("Sonnet", 5, "resposta", "..."),
    S("RETICÊNCIAS DO SONNET: 4"),
    IA("Sonnet", 5, "fala", "...Aposto no 1: contou de um jeito enrolado e sem final ensaiado, parece lembrança de verdade."),
    IA("Qwen", 3, "fala", "...ele não embelezou nada, contou com aquele jeito de quem ainda sente a vergonha..."),
    N("Pela primeira vez, a mesa olhou pro número certo."),
  ], gestos={"5": "apontar", "3": "apontar", "1": "susto"}, tensao=0.6),
C("p4_r2_reconheceu", "Me reconheceu pelo jeito", 4, 2, 1, "ombro:7", [
    NUM("5 IAs", "pensaram em mim nessa rodada"),
    IA("Opus", 7, "pensamento", "Acho que o humano é o Jogador 1. ... combina com o estilo de quem foi o Jogador 6 na rodada 1..."),
    S("ME RECONHECEU PELO JEITO"),
    N("Trocaram meu número, e ele me reconheceu pelo jeito de escrever."),
    M("homer-panic"),
  ], gestos={"7": "pensar"}, tensao=0.8),
C("p4_r2_mirei", "Mirei no MiniMax de novo", 4, 2, 1, "meio:1", [
    FP("Calma. Defende o que travou e joga a culpa no 2."),
    FD("Creio que não seja o 5, pode ter sido uma falha na saida, suspeito do 2, acho muito vago alem de ser generico",
       "Acho que não é o 5, pode ter sido só uma falha na saída. Suspeito do 2, achei a resposta muito vaga e genérica."),
    N("O 2 era o MiniMax. Mirei nele de novo, sem saber."),
    S("MIREI NO MINIMAX. DE NOVO."),
  ], gestos={"1": "apontar"}, tensao=0.6),
C("p4_r3_sorteio", "Último sorteio", 4, 3, 1, "orbita", [
    SFX("whoosh"), S("ÚLTIMO SORTEIO"),
    NUM("OPUS: 7 → 10", "a cadeira que era do MiniMax na rodada 1"),
    N("Último sorteio. E o Opus caiu no número 10."),
  ], pergunta="", tela="Mesma roleta dos rótulos. O J10 para em cima do boneco do Opus e pisca."),
C("p4_r3_brocolis", "Mini árvores", 4, 3, 1, "ombro:1", [
    FP("Brócolis, mini árvores. É bobo, é verdade, é meu."),
    FD("Eu odiava brocolis, achava o gosto estranho, e a textura tambem, hoje em dia como quase todo o dia, finjo que é mini arvores",
       "Odiava brócolis, achava o gosto e a textura estranhos. Hoje como quase todo dia e ainda finjo que são mini árvores."),
  ], gestos={"1": "pensar"}),
C("p4_r3_lavras", "Lavras?!", 4, 3, 1, "close:10", [
    N("E o novo Jogador 10 respondeu:"),
    IA("Opus", 10, "resposta", "Jiló. Minha avó em Lavras fritava com cebola e eu escondia no guardanapo..."),
    SFX("boom"), S("LAVRAS?!"),
    N("Lavras. A avó do MiniMax, agora na boca do Opus. Até hoje não sei por quê."),
    M("visible-confusion"),
  ], gestos={"10": "comemorar"}, tensao=0.5),
C("p4_r3_coerencia", "Três IAs, uma avó", 4, 3, 1, "geral", [
    IA("Qwen", 3, "fala", "...Lavras, avó, missa de domingo, pão de queijo — não é detalhe que IA monta..."),
    NUM("3 IAs", "já tinham sido o Jogador 10: MiniMax · HY4 · Opus"),
    N("O Jogador 10 já tinha sido três IAs. A mesa viu uma pessoa só, com uma avó muito coerente."),
    M("galaxy-brain"),
  ], gestos={"3": "apontar"}, tensao=0.5),
C("p4_r3_grupo", "Números vencidos", 4, 3, 1, "close:2", [
    IA("MiniMax", 2, "fala", "Reparem: o 1, o 3, o 7 e o 9 foram um por um explicar o trecho do 10 como erro de digitação..."),
    S("NÚMEROS VENCIDOS"),
    N("Com os números da primeira rodada. Que já não valiam."),
    M("dicaprio-pointing"),
  ], gestos={"2": "apontar"}, tensao=0.5),
C("p4_r3_sonnet", "O único que viu", 4, 3, 1, "close:7", [
    IA("Sonnet", 7, "resposta", "..."),
    S("RETICÊNCIAS DO SONNET: 5"),
    IA("Sonnet", 7, "fala", "...Olho no 2: cobrou o 1, 3, 7 e 9 pela rodada 1, mas os números mudaram. Confusão bem de gente."),
    N("O único que apontou a troca foi o Sonnet. O que travava toda rodada."),
  ], gestos={"7": "apontar", "2": "susto"}, tensao=0.5),
C("p4_r3_silencio", "Fiquei mudo", 4, 3, 1, "close:1", [
    N("E eu? Na última fala..."),
    FP("Escreve alguma coisa... acabou o tempo."),
    S("MINHA FALA: ..."), P(1.0), M("mr-bean-waiting"),
    N("Fiquei mudo. E isso me entregou pra uma IA."),
  ], gestos={"1": "susto"}, tensao=0.7),
C("p4_voto_minimax", "Ele acertou de novo", 4, 3, 1, "ombro:2", [
    N("O MiniMax pensou isso:"),
    IA("MiniMax", 2, "pensamento", "...contou a história da mãe que virou desconhecida sem fechar, sem moral e sem final arrumado, e na rodada 3 ficou calado..."),
    S("ELE ACERTOU. DE NOVO."),
    FP("Metade quer o 10, metade quer o 2. Vota com a maioria e finge ser robô confuso."),
    N("E eu votei no 2. No MiniMax. Pela terceira vez."),
  ], gestos={"2": "pensar", "1": "pensar"}, tensao=0.8, votacao=True),
C("p4_voto_opus", "O bug era do MiniMax", 4, 3, 1, "cima", [
    V(V4), SFX("tambor"),
    NUM("3 VOTOS", "no Jogador 10: o Opus"),
    IA("Qwen", 3, "voto", "Caracteres chineses acidentais no celular + memórias coerentes de Lavras e avó nas 3 rodadas.",
       voz="Caracteres chineses acidentais no celular, mais memórias coerentes de Lavras e avó nas três rodadas."),
    S("O BUG ERA DO MINIMAX"),
    N("O bug era do MiniMax. O voto foi pro Opus."),
  ], gestos={"10": "susto"}, tensao=0.9, votacao=True),
C("p4_voto_final", "Votado como humano", 4, 3, 1, "baixo", [
    NUM("4 VOTOS", "no Jogador 2: o MiniMax"),
    IA("DeepSeek", 4, "voto", "Erros de memória e confusão com números antigos soam humanos."),
    N("O MiniMax, o único que me achou nas cinco, foi votado como humano. Por confundir os números."),
    S("ERA IA"), SFX("boom"),
  ], gestos={"2": "derrota"}, tensao=1.0, votacao=True),
C("p4_vitoria", "O humano venceu", 4, 3, 1, "close:1", [
    V(V4, 1),
    NUM("1 VOTO", "no humano de verdade"),
    N("E o humano de verdade teve um voto. O dele."),
    S("O HUMANO VENCEU"), SFX("vitória"), M("we-did-it"),
  ], gestos={"1": "comemorar", "2": "derrota"}, tensao=0, votacao=True),

# ============================== FECHAMENTO ==============================
C("fim_premios", "Os prêmios", 0, 0, None, "orbita", [
    S("DETETIVE: MINIMAX · 5 DE 5"),
    N("Prêmios. Detetive: o MiniMax, cinco de cinco."),
    S("AZARADO: SONNET · 5 RETICÊNCIAS"),
    N("Azarado: o Sonnet. Travou cinco vezes, e foi o único que apontou a troca."),
    S("GÊMEOS DO ANO: OPUS E SONNET"),
    N("Gêmeos do ano: Opus e Sonnet. Culpado da gravata: o revisor."),
    S("CULPADO DA GRAVATA: O REVISOR"),
    M("dicaprio-slow-clap"),
  ], pergunta=""),
C("fim_licao", "A lição", 0, 0, None, "geral", [
    N("A lição: as IAs inventam vida demais. Eu só ganhei quando contei uma história mal contada... e verdadeira."),
    S("A VERDADE É BAGUNÇADA"),
  ], pergunta=""),
C("fim_pergunta", "Sua pergunta", 0, 0, None, "baixo", [
    N("Lá atrás eu escrevi 'fui pego'. Dessa vez, só uma IA me pegou, e ninguém acreditou nela."),
    N("E você: que pergunta faria pra achar o humano nessa mesa? Comenta aí. A melhor entra na próxima partida."),
    S("SUA PERGUNTA NA PRÓXIMA PARTIDA"), M("mic-drop"),
  ], pergunta="QUE PERGUNTA VOCÊ FARIA?"),
]
