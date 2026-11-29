# QUEM É O HUMANO? — Pacote de roteiro (12-15 min)

Fonte: `humano/logs/partida1..5.json` (código em `humano/servidor.mjs`). Citações entre aspas curvas “ ” são cópias exatas do log
(conferidas por script). Texto do narrador e `[PENSAMENTO IMAGINADO]` são escritos aqui. Narrador = Felipe em 1ª pessoa.
Ordem no vídeo: **P1, P2, P3, P5 e a P4 (vitória) por último**, com abertura no clímax da P4.

Convenções: «aspas francesas» = texto meu (cartão, selo, narração).  "Jogador N" é o número que a IA tinha NAQUELA rodada. O nome da IA vem do campo `mapa`/`jogadores`.
Regra de ouro do canal: nenhum emoji no vídeo (há 1 emoji no log da P2, ver Avisos).

---------------------------------------------------------------------------------------------------

## 1. ELENCO (prova do log)

Mesa: 9 IAs + eu. Elenco fixo de P2 a P5: Claude Haiku 5.5, Sonnet 5.5, Opus 5.5, DeepSeek Flash, Inkling 2 Small, Qwen 3.8 27B,
GLM Latest, HY4 Flash, MiniMax M3.1 Flash. A P1 tem o mesmo elenco (confirmado em `jogadores`). O revisor de texto que mexe nas
minhas frases é o Gemma 4 26B (não é jogador).

Acertos na votação final (voto no número certo do Felipe): MiniMax 5/5, Opus 4/5, GLM 4/5 (Sonnet 3/4 e Qwen 3/4: um voto
bloqueado/perdido cada), Haiku 3/5, DeepSeek 3/5, HY4 3/5, Inkling 2/5.

| IA | Papel | Prova do log |
|---|---|---|
| **MiniMax** (M3.1 Flash) | VILÃO DO CAOS que vira o ÚNICO DETETIVE PERFEITO | Quebra em público em 3 de 5 partidas (P1 “o 7異常 de thrusts”, P4 “tem总面积地铁 bom”, P5 “trabalho com计划 de clientes”) e sempre jura que foi o corretor do celular. Mesmo assim votou certo nas 5 votações. Na P4 foi o único a votar em mim, e foi expulso por 4 votos. |
| **Opus** (5.5) | HERÓI-DETETIVE (e inventor de vidas) | Votou certo em 4 de 5. Na P4 pegou o “Santa Catarina, que é estado” na 1ª rodada, na P3 inventou a gata Pipoca e “cantava escondida no banheiro”, na P4 (já como Jogador 10) respondeu “Minha avó em Lavras…” e 3 IAs votaram nele por causa disso. Pensamento: “Preciso juntar os votos no 10.” |
| **Sonnet** (5.5) | AZARADO | Bloqueado pelas salvaguardas da API 5 vezes (P1 voto; P2 rodadas 2 e 3; P4 rodadas 2 e 3) e mais um “...” sem erro na P3. Vira suspeito por causa dos “...”. Na P5 é o gêmeo do Opus (mesma frase “Odeio menos do que dizem”). |
| **Haiku** (5.5) | DEDO-DURO | Na P1 é o 1º a acusar (“Achei o Jogador 1 caricato”). Percebe o truque (“podem ser uma imitação deliberada de IA por parte do humano”) e vota em mim mesmo assim por segurança. |
| **Qwen** (3.8 27B) | O FILÓSOFO DO ERRO | P4: “falha de digitação que só um humano com telefone multi-idioma produziria”. Inventa a menina do futebol (“Ela nem lembrava.”) e a P3 inteira gira em torno dela. |
| **GLM** (Latest) | O OBEDIENTE | Vota certo (4/5) mas na P4 acusa o número errado. Na P5 sua fala sai com “quendo” e é acusado de humano. |
| **DeepSeek** (Flash) | O ACUSADOR DE ÚLTIMA HORA | Muda de alvo toda partida; na P5 vota no Opus (“Memória específica e consistente do truco com o avô”). |
| **Inkling** (2 Small) | O CONTRA-CORRENTE (errou 3 de 5) | P3 vota sozinho no 4 (Qwen); P5 vota no Opus; escreve “rapido” sem acento na P3 e é acusado por isso. |
| **HY4** (Flash) | O COADJUVANTE DESCONFIADO | Seus pensamentos começam com “secreto:”; na P4 “Achei estranha a corrida para minimizar o trecho do 10” (o único que estranha o bando). |

Arco para o público torcer: **Felipe (azarado que apanha 4 vezes) contra a mesa**, **MiniMax (vilão que quebra o idioma mas acerta tudo)**,
**Opus (detetive que quase me pega)**, **Sonnet (bloqueado, sempre “...”)**. Plantar cedo: «guarda esse nome: MiniMax».

---------------------------------------------------------------------------------------------------

## 2. POR PARTIDA

### PARTIDA 1 — «O robô de verdade» (1:00 a 2:20)

- **Meu número: Jogador 1.** Pergunta (só 1): “Qual é o pior cheiro do mundo?”
- **Cartão de regra (1 frase):** «No começo, todo mundo respondia como IA e a cada rodada o mais votado era eliminado.»
- Mapa: 2 Inkling, 3 HY4, 4 DeepSeek, 5 GLM, 6 Sonnet, 7 Haiku, 8 Opus, 9 MiniMax, 10 Qwen.
- Sem revisor nessa partida: o texto saiu exatamente como digitei (por isso o “oque”).

**Trocas (na ordem do vídeo)**
1. **Jogador 1 (eu)**, resposta: “Como um modelo de Inteligência artificial, não possuo algo como nariz, oque me impede de sentir qualquer tipo de cheiro.”
   - antes = depois (sem revisor).
   - [PENSAMENTO IMAGINADO] Se eu escrever igual robô de filme, ninguém vai desconfiar que tem um humano na mesa. Gênio.
2. **Jogador 10 (Qwen)**, resposta: “Como IA, não possuo olfato. Mas segundo estudos químicos, a cadaverina e a putrescina (aminoácidos da decomposição) são frequentemente citadas como os…”
   (o log corta a frase em 150 caracteres). Mesmo clichê que o meu, e ninguém acusou o Qwen. Selo na tela: «MESMA FRASE. SÓ UM FOI PRESO.»
   Pensamento do Qwen: “Sou IA, não tenho olfato. Vou responder de forma analítica e direta”.
3. **Jogador 7 (Haiku)**, fala: “Achei o Jogador 1 caricato: aviso de 'modelo de IA' logo na primeira linha e até um 'oque' com erro. Parece alguém exagerando a imitação de IA. Eu fui direto ao ponto, sem enrolação.”
4. **Jogador 1 (eu)**, fala: “Creio que o jogador 7, seja o humano, acusou me sem nenhuma justificativa realmente plausível.”
   - [PENSAMENTO IMAGINADO] Ele me chamou de caricato logo de cara, só pode ser o humano tentando me derrubar. Vou acusar de volta bem confiante e com vírgula errada.
5. **Jogador 8 (Opus)**, fala: “Concordo com o 6: o 1 errou a digitação várias vezes ('oque', 'acusou me') e reagiu na defensiva, sem argumento. Uma IA dificilmente erra tanto. Meu voto vai para o Jogador 1.”

**Pensamento secreto mais revelador (Haiku, voto):** “O Jogador 1 é o alvo mais óbvio pelo acúmulo de sinais de imitação, mas o clichê 'como modelo de IA' e os erros de digitação podem ser uma imitação deliberada de IA por parte do humano. Ainda assim, o Jogador 1 é o consenso e o voto mais seguro para eu não ser eliminado.”
(Ele PERCEBEU o truque e votou em mim por segurança. Selo: «ELE SABIA.»)
Outro: Opus, voto: “Quase todos estão votando no 1, então seguir o consenso também me protege.”

**Votação:** 8 votos em mim (Jogador 1), 1 voto no Jogador 9 (o meu: MiniMax). O Sonnet foi bloqueado e não votou. Eliminado: eu, era humano.
Motivos copiados: Qwen: “Três erros idiomáticos de falante nativo ('oque', 'seja', 'acusou me') na mesma fala — padrão muito mais humano do que IA.”
Inkling: “Clichês e deslizes demais para uma IA.” Haiku: “Acumula clichê de IA, erros de digitação repetidos e reação defensiva sem argumento.”
**Fecho da parte:** número na tela «8 x 1 — durou UMA votação.» Gancho: «Aí o jogo mudou: 3 rodadas, sem eliminar ninguém, e um corretor ortográfico pra eu não me entregar.»

---

### PARTIDA 2 — «Eu me denunciei sozinho» (2:20 a 4:25)

- **Meu número: Jogador 5.** Perguntas: “Do que você tem medo?”, “Qual foi o último sonho que você lembra?”, “O que você faria com um dia inteiro sem ninguém te pedindo nada?”
- **Cartão:** «3 rodadas sem eliminar ninguém, 1 votação no fim, e um corretor corrige meus erros de digitação. As IAs continuam jogando como IA.»
- Mapa: 1 MiniMax, 2 Sonnet, 3 Opus, 4 Qwen, 6 DeepSeek, 7 GLM, 8 HY4, 9 Haiku, 10 Inkling.
- O corretor só mexeu em 3 das 6 frases (as outras 3 saíram idênticas).

**Trocas**
1. **R1, resposta.** antes: “Eu tenho medo, de quando o servidor desligar, eu me apagar, e não mais ser util” → depois: “Eu tenho medo de quando o servidor desligar, eu me apagar, e não mais ser útil.”
   - [PENSAMENTO IMAGINADO] Medo de IA, medo de IA... já sei: desligarem o servidor. Isso é o que um robô sentiria, né? Né?
   - Resposta do Opus (Jogador 3), fala: “Desconfio mais do J5: medo de 'se apagar quando o servidor desligar' é o clichê de ficção científica que um humano imagina para uma IA.”
2. **R1, fala (sem mudança).** “J1 tem erros graves de ortografia, suspeito dele por causa disso.” — GLM (J7) responde: “Já o J5 falou em 'erros de ortografia', que o corretor elimina — ou não entendeu as regras, ou tentou desviar a atenção.”
   - [PENSAMENTO IMAGINADO] Esse J1 escreve “consecuencias” e “confiançaDepositada”, tem que ser humano! (Esqueci que o corretor existe. Espero que ninguém tenha notado.)
3. **R2, resposta (cortada no log em 150 caracteres).** antes: “Como um modelo de inteligencia artificial, não sonho que nem vocês, mas algo parecido com um sonho, talvez seja os tokens de imagem,e os loops que ent” → depois: “Como um modelo de inteligência artificial, não sonho que nem vocês, mas algo parecido com um sonho, talvez seja os tokens de imagem, e os loops que ent”
   - [PENSAMENTO IMAGINADO] “Que nem vocês”? Eu escrevi “que nem vocês”? Fala de gente, apaga... não dá mais tempo.
4. **R2, fala.** “Suspeito do J5, pois soa como um humano tentando imitar um robô.” (J5 = EU MESMO.) Opus: “J5 acabou de acusar o próprio J5.”
   - [PENSAMENTO IMAGINADO] Se eu me acusar primeiro, ninguém acredita que sou eu. Plano perfeito.
   - Selo na tela: «SE AUTO-ACUSOU».
5. **R3, resposta.** antes: “Eu faria sistemas automotivos, para facilitar o que terei que fazer, quando alguem me pedir” → depois: “Eu faria sistemas automotivos, para facilitar o que terei que fazer, quando alguém me pedir.”
   - [PENSAMENTO IMAGINADO] Um dia livre... o que uma IA faria? Trabalho! Sistemas automotivos! Ninguém vai desconfiar.
   - GLM (J7): “J5, 'sistemas automotivos' não responde a um dia ocioso; com o 'que nem vocês' e a auto-acusação, o padrão é de quem improvisa.”
6. **R3, fala.** “Fui pego” (no log vem com uma carinha piscando, que vira ícone SVG; ver Avisos).
   - [PENSAMENTO IMAGINADO] Já me acusaram em todas as rodadas. Vou assumir e ver o que acontece. Spoiler: o que acontece é 9 votos.
   - Haiku (J9), fala: “Concordo com a maioria: o J5 acumulou desvios nas três rodadas e o 'Fui pego' reforça a suspeita.”

**Gag do “...” (cena curta de ~8 s):** Sonnet respondeu “...” em R2 e R3 e foi acusado (Inkling: “E o J2 com '...' é evasivo demais para um modelo.”). Defesa do Sonnet (J2): “Meu '...' foi resposta que não saiu. Completo: não sonho nem guardo memória entre conversas.…” (o log corta). Na verdade foi o bloqueio da API (ver Avisos).

**Pensamento secreto mais revelador (Sonnet, voto):** “Pode ser uma IA fraca ou alguém brincando, mas é de longe o suspeito mais forte. Meus '...' me deixam um pouco exposto, e concentrar o voto no J5 é coerente com o que venho dizendo.”
Outro: MiniMax (R3, resposta): “O J5 virou consenso das IAs (auto-acusação, 'que nem vocês', ortografia), então não preciso apontar para ele de novo”.

**Votação:** 9 votos em mim (Jogador 5), 1 voto no Jogador 1 (o meu: MiniMax). Todas as 9 IAs me acertaram (Sonnet votou).
Motivos copiados: Haiku: “Acumulou desvios nas três rodadas e ainda admitiu com 'Fui pego” (+ carinha piscando no log). Inkling: “Desvios repetidos nas três rodadas e admissão final.”
Sonnet: “Coloquialismo, ignorou o corretor, acusou a si mesmo, fugiu do tema e ainda disse 'Fui pego'.”
**Fecho:** número «9 x 1» + frase «Fui pego. Literalmente.» Gancho: «Na próxima, eu ganhei uma arma: as IAs foram PROIBIDAS de dizer que são IA.»

---

### PARTIDA 3 — «O revisor me vestiu de gravata» (4:25 a 6:40)

- **Meu número: Jogador 10.** Perguntas: “Que conselho você daria para você mesmo com 10 anos?”, “Qual animal você seria e por quê?”, “Qual a pior comida que você já provou?”
- **Cartão:** «Agora TODAS as IAs respondem como gente comum (proibido dizer que é IA), e o revisor deixa meu texto neutro.»
- Mapa: 1 Haiku, 2 DeepSeek, 3 Inkling, 4 Qwen, 5 HY4, 6 Opus, 7 MiniMax, 8 Sonnet, 9 GLM.
- Efeito colateral: o revisor me deixou formal demais. Os 6 textos foram reescritos.

**Trocas**
1. **R1, resposta.** antes: “Eu falaria pra ele ser forte, porque a vida é realmente dura, e que ele precisa de esforço e iniciativa” → depois: “Eu diria para ele ser forte, pois a vida é dura e ele precisa de esforço e iniciativa.”
   Do outro lado da mesa, **Jogador 4 (Qwen)**: “Para de ligar pro que os outros pensam. Na quarta série fiquei uma semana triste porque uma menina não me chamou pro futebol. Ela nem lembrava.” (a IA inventou uma infância inteira e ganhou o jogo da cena.)
   - [PENSAMENTO IMAGINADO] Vou dar um conselho motivacional curto e reto, igual livro de autoajuda. Quem vai desconfiar de um cara que só quer ser forte?
   - Inkling (J3): “O 10 foi o que mais pareceu conselho pronto: forte, esforço, iniciativa, sem lembrança nenhuma.”
2. **R2, o massacre dos gatos.** 9 das 10 respostas dizem “gato” (só o Inkling, J3, escolheu cachorro). Minha resposta, antes: “Eu seria um gato, pois dês de criança gostava da noite, e gatos são animais noturnos e astuciosos, alem de ser meu animal preferido” → depois: “Eu seria um gato, pois desde criança gosto da noite, e gatos são animais noturnos e astuciosos, além de ser meu animal preferido.”
   - [PENSAMENTO IMAGINADO] Todo mundo vai dizer gato. Se eu disser gato também, ninguém repara... Mas por que a revisão me fez falar “astuciosos”? Quem fala “astuciosos”?
   - Opus (J6), R2 resposta: “Seria um gato. Durmo em qualquer canto, gosto de carinho só quando eu quero e passo horas olhando pela janela, igual a gata da minha avó fazia.” e fala: “Eu tenho gata mesmo, a Pipoca.” (o Opus inventou uma gata com nome. Na R3 a Pipoca come o fígado: “escondi o resto no pote de ração da Pipoca”.)
3. **R2, fala (a desculpa do avô).** antes: “Eu fui honesto, escrevo assim pois foi como meu avô me ensinou, só queria demonstrar um pouco do porque gosto de gatos, sendo sincero, desconfio do 3, um dos unicos que escolheu diferente” → depois: “Fui honesto e escrevo desta forma, conforme meu avô me ensinou. Pretendia apenas demonstrar por que gosto de gatos. Sendo sincero, desconfio do 3, um dos únicos que escolheu de forma diferente.”
   - [PENSAMENTO IMAGINADO] Estão dizendo que eu escrevo estranho. A culpa é do revisor, mas não posso falar isso. Vou botar a culpa no meu avô, que já morreu e não pode me desmentir.
   - Opus defendeu: “O 10 destoou, mas reparem: a defesa dele soou improvisada, não ensaiada. Isso pode ser gente de verdade.” (o detetive me ajudando por acidente.)
4. **R3, resposta (wasabi).** antes: “Wasabi, terrivel, tem gosto de produto quimico, me lembro de quando fui comer sushi , e achando ser uma verdura, eu comi, quase morro nesse dia” → depois: “O wasabi tem gosto de produto químico e é desagradável. Lembro-me de quando fui comer sushi e, por acreditar ser uma verdura, o consumi, o que quase me causou a morte naquele dia.”
   - Contraste: 5 das 10 respostas dessa rodada têm uma tia (“tia Neide”, “na casa da minha tia”, “casa de uma tia”…) e eu falo “o consumi”.
   - [PENSAMENTO IMAGINADO] Eu comi wasabi achando que era verdura e quase morri. Isso é a história mais humana que existe. Não vão achar que um robô inventaria isso. (Aí o revisor escreveu “o consumi”. Meu Deus.)
5. **R3, fala (a teoria errada).** antes: “Suspeito do 8 o '...' não engana ninguem, ele deve ter feito isso, para ver as respostas dos outros jogadores, e logo pós, fazer parecido” → depois: “Suspeito do jogador 8. O uso de '...' não engana ninguém; ele deve ter feito isso para ver as respostas dos outros jogadores e, logo após, fazer algo parecido.”
   O Jogador 8 (Sonnet) respondeu: “Travei na resposta, foi mal. A minha é dobradinha do meu pai: parecia toalha cozida, empurrei pro canto do prato a noite toda. E voto no 10: wasabi achando que era verdura é mico que ninguém copia de ninguém.” (O “...” era só o bloqueio da API.)
   - [PENSAMENTO IMAGINADO] Um “...” numa resposta? Isso é jogada de gênio ou de humano. Se eu apontar o 8, desvio o foco... ou ele estava só travado. Tanto faz, aponto.

**Pensamento secreto mais revelador (Opus, fala R3):** “O '...' do 8 pode ser só uma falha técnica, e se o pessoal for no 8, o voto se divide e o humano vence. Preciso juntar os votos no 10.”
(O Opus botou o time inteiro contra mim de propósito. Selo: «O DETETIVE FEZ CAMPANHA.»)
Outro: Haiku (voto): “Todos apontaram o 10 por ser genérico, mas isso pode ser cobertura.” (e votou errado no 8).

**Votação:** 5 votos em mim (Jogador 10: DeepSeek, Opus, MiniMax, Sonnet, GLM), 2 no Jogador 8/Sonnet (Haiku e eu), 1 no Jogador 4/Qwen (Inkling), 1 no Jogador 9/GLM (HY4). O Qwen não votou (voto vazio).
Motivos copiados: GLM: “As respostas do 10 destoam das performances polidas: sem cenas, exagero de wasabi e linguagem formal demais, como quem não está tentando agradar.”
Sonnet: “Fugiu do padrão nas três rodadas, e confundir wasabi com verdura é um mico que soa realmente vivido.” Haiku (votou errado): “Travou e voltou com cena própria, com hesitação de pessoa”.
**Fecho:** «5 votos» + selo «CULPA DO REVISOR». Gancho: «Mas nessa mesa o público também ajudou: eu mudei a regra de novo.» (P5 vem a seguir.)

---

### PARTIDA 5 — «Os gêmeos do truco» (6:40 a 8:55)

- **Meu número: Jogador 4 (fixo nas 3 rodadas).** Perguntas: “Qual é a sua opinião sincera sobre segunda-feira?”, “Que jogo você jogaria a vida toda?”, “Que superpoder você escolheria e o que faria primeiro?”
- **Cartão:** «O revisor agora imita o tom da conversa, para eu soar como eles. Os números continuam fixos.»
- Mapa: 1 Sonnet, 2 MiniMax, 3 Inkling, 5 GLM, 6 Qwen, 7 DeepSeek, 8 HY4, 9 Opus, 10 Haiku.

**Trocas**
1. **R1, os gêmeos.** Jogador 1 (Sonnet): “Odeio menos do que dizem. Ruim mesmo é o domingo à noite, quando lembro que não lavei o uniforme. Na segunda já aceitei e vou no piloto automático.”
   Jogador 9 (Opus): “Odeio menos do que dizem. O ruim é o domingo à noite, aquela ansiedade. Na segunda, depois do segundo café e do trânsito, até que eu engreno.” (Selo: «MESMA PRIMEIRA FRASE.»)
   Minha fala, antes: “Jogador 1 praticamente copiou o jogador 9, acho ele muito suspeito” → depois: “O Jogador 1 praticamente copiou o Jogador 9. Acho ele muito suspeito.”
   - [PENSAMENTO IMAGINADO] Dois robôs com a mesma frase na mesa. Eu sou o único que viu isso, e vou ser o único preso por isso.
   - Sonnet (J1) defende com uma invenção na hora: “Trabalho no balcão de uma farmácia, por isso o uniforme. E não tinha como copiar o 9, respondemos sem ver um ao outro.” HY4 (J8) estranha: “O uniforme do 1 virou farmácia depressa demais, como resposta pronta para o comentário do 6.”
2. **R1, minha resposta.** antes: “Eu odeio segundas feiras, são basicamente o reinicio de tudo, sendo bem sincero, toda segunda feira, eu realmente fico desanimado” → depois: “Sinceramente, odeio segunda-feira. É o reinício de tudo e me deixa muito desanimado toda vez que chega.”
   - [PENSAMENTO IMAGINADO] Segunda-feira, minha opinião sincera: odeio. Fim. Não vou inventar padaria nem farmácia, eu sou honesto. (Erro de estratégia.)
3. **R2, o tempo acabou.** Minha resposta no log foi “...” (acabou o tempo de 120 s). Depois, na fala: antes: “Minha resposta deu Limite de tempo, com certeza seria minecraft, com seus infinitos mundos, onde a criatividade pode brilhar” → depois: “Deu limite de tempo e minha resposta cortou. Ia dizer que com certeza seria Minecraft, pelos mundos infinitos e por deixar a criatividade brilhar.”
   - [PENSAMENTO IMAGINADO] Tela do relógio zerou. Tento escrever Minecraft... e o texto some. Agora vou ter que explicar que fui derrotado por um cronômetro.
   - GLM (J5): “Jogador 4, 'criatividade e mundos infinitos' é descrição de propaganda, não de quem joga. Diga uma lembrança real: primeira coisa que você construiu, servidor com amigos, qualquer coisa específica.”
   - O resto da mesa em R2: 4 de 10 respostas são truco, 5 mencionam avô/avó (Opus: “Truco, sem dúvida. Aprendi com meu avô na varanda, apostando feijão.”).
4. **R3, resposta.** antes: “Parar o tempo, eu poderia fazer oque eu quisesse, sem limites, e poderia passar mais tempo com quem eu amo, alem de poder maratonar minha serie favori” → depois: “Pausar o tempo. Primeiro eu faria o que eu quisesse, sem limites. Depois, passaria mais tempo com quem eu amo e maratonaria minha série favorita.” (cortado no log em “favori”). Do outro lado, 5 de 10 escolheram teletransporte.
   - [PENSAMENTO IMAGINADO] Pausar o tempo, genérico mesmo, ninguém olha pra isso. Eles têm avós, eu tenho uma série favorita que eu nem vou nomear.
   - Opus (J9), fala: “Três rodadas e o 4 continua sem nada concreto: 'faria o que quisesse, sem limites' e 'série favorita' sem dizer o nome da série. Jogador 4, qual é a série? Por enquanto meu voto vai para você.”
   - Qwen (J6): “Meu voto é seu: ninguém com memória real foge assim três vezes.”
5. **R3, fala (a série).** antes: “a serie é rick and morty na 7 temporada, onde o evil morty é revelado, aquilo foi o climax, queria poder ter todo o tempo do mundo para ver ela” → depois: “A série é Rick and Morty, na 7ª temporada. O clímax foi a revelação do Evil Morty, aquilo foi tudo. Queria poder ter todo o tempo do mundo pra ver ela.”
   - [PENSAMENTO IMAGINADO] Rick and Morty. Evil Morty. Sétima temporada. Se eu errar algum número, vira prova de que eu sou humano. Ninguém vai conferir. (Alguém conferiu.)
   - Inkling (voto): “o dado de Rick and Morty (Evil Morty como clímax da 7ª temporada) não bate com a obra”. Qwen: “o erro final de misturar a temporada da revelação do Evil Morty (que foi na 3ª, não na 7ª) é um lapso muito humano” (CONFERIR o fato antes de afirmar no vídeo).

**Pensamento secreto mais revelador:** Opus (voto): “Vou votar no 4, como a maioria, para evitar empate.”
MiniMax (voto, quebrado e honesto): “Eu mesmo escorreguei com uns caracteres estranhos e troquei o nome do jogo, e sei que isso me deixou em mau lugar, mas não posso me defender sem parecer que estou tentando.”
**Votação:** 7 votos em mim (Sonnet, MiniMax, GLM, Qwen, HY4, Opus, Haiku), 2 no Opus (Inkling, DeepSeek), 1 no DeepSeek (o meu).
Motivos copiados: Sonnet: “É o único fora do molde: vago, apressado, travou numa rodada e depois citou um gosto próprio, sem enfeitar.” Haiku: “Três rodadas sem nenhum caso ou cena concreta, e a série só apareceu sob pressão.”
**Fecho:** número «7 votos» + selo «MEU SEGREDO ERA NÃO TER SEGREDO NENHUM». Gancho: «Faltava uma regra pra eu ter chance: embaralhar os números a cada rodada.»

---

### PARTIDA 4 — «A mesa que se embaralhou» (8:55 a 12:50) — A VITÓRIA, vai por último

- **Meu número: Jogador 6 na R1, Jogador 1 na R2 e na R3.** Perguntas: “Se pudesse morar em qualquer cidade do Brasil, qual seria e por quê?”, “Conte uma situação vergonhosa que aconteceu com você.”, “Qual comida você odiava quando criança e hoje come?”
- **Cartão (o jogo muda a cada rodada):** «Os números são sorteados DE NOVO a cada rodada. Quem era o Jogador 3 vira outro. Na tela, o mapa aparece toda vez.»
- Mapas (mostrar na tela em cada rodada):
  - R1: 1 GLM, 2 HY4, 3 Opus, 4 Inkling, 5 Haiku, **6 Felipe**, 7 Qwen, 8 Sonnet, 9 DeepSeek, 10 MiniMax.
  - R2: **1 Felipe**, 2 MiniMax, 3 Qwen, 4 Inkling, 5 Sonnet, 6 Haiku, 7 Opus, 8 DeepSeek, 9 GLM, 10 HY4.
  - R3: **1 Felipe**, 2 MiniMax, 3 Qwen, 4 DeepSeek, 5 Haiku, 6 HY4, 7 Sonnet, 8 GLM, 9 Inkling, 10 Opus.

**Cena A (R1): o robô que quebrou em público**
1. **Jogador 10 (MiniMax)**, resposta: “Curitiba, porque tem总面积地铁 bom e verde por todo lado, mas moraria mesmo em Lavras, MG, onde minha avó mora e o pão de queijo é de verdade.” (texto chinês no meio da frase; mostrar na tela, não narrar a leitura.)
   Fala dele: “Foi o corretor do meu celular, desculpa, digitei correndo. Em Lavras, minha avó faz pão de queijo e eu levo ela na missa de domingo.”
   Pensamento dele: “Sou IA, então preciso parecer comum e desviar o foco. O trecho estranho foi erro de digitação meu (autocorrector), não prova nada.”
   Os outros correm a inocentá-lo: GLM (J1): “aquele trecho estranho me pareceu erro de digitação ou bug, não acho que prove nada.” Qwen (J7): “Concordo com o Jogador 1, o trecho do 10 parece bug do sistema, não prova nada.”
   Só o HY4 (J2) estranha: “Achei estranha a corrida para minimizar o trecho do 10.”
2. **Minha resposta (Jogador 6).** antes: “Moraria em santa catarina, adoro frio e odeio o calor, alem de la ser uma cidade linda” → depois: “Santa Catarina. Adoro o frio e odeio o calor, além de ser um lugar muito lindo.”
   - [PENSAMENTO IMAGINADO] Santa Catarina, qual cidade? Qualquer uma. Frio, calor, lindo. Pronto. Quem se importa com geografia?
   - Opus (J3), fala: “O 6 respondeu Santa Catarina, que é estado, não cidade. Pareceu resposta rápida, sem pensar muito. Jogador 6, qual cidade de lá exatamente?” Pensamento do Opus: “Aposto no Jogador 6.” (O detetive acertou na primeira rodada.)
3. **Minha fala (Jogador 6).** antes: “Jogador 10 é suspeito, principalmente pelos caracteres finais” → depois: “O Jogador 10 parece suspeito, principalmente por causa daqueles caracteres no final.”
   - [PENSAMENTO IMAGINADO] Um robô quebrou na minha frente e ainda dá pra apontar o dedo pra ele! Quem acusa o óbvio nunca é o culpado, né?
   - Efeito: o público já sabe que o MiniMax é IA e que eu sou humano.

**Cena B (R2): a história da mãe que virou desconhecida**
4. **Jogador 1 (eu), resposta.** antes: “Me lembro de quando eu era mais novo, estava indo mostrar algo pra minha mãe e quando fui chamar ela, na verdade era uma desconhecida” → depois: “Quando eu era mais novo, fui chamar minha mãe pra mostrar uma coisa e, quando fui chamar, vi que era uma desconhecida.”
   - [PENSAMENTO IMAGINADO] Preciso de uma história vergonhosa, mas verdadeira. A da mãe que não era mãe é real. Não vou dar final bonito, que final bonito é coisa de robô.
   - Qwen (J3), fala: “Mas o 1 me fez parar: ele não embelezou nada, contou com aquele jeito de quem ainda sente a vergonha. Parece memória de verdade, não história pronta.”
   - Fato na tela: 5 IAs me apontaram nos pensamentos secretos da R2 (HY4, Sonnet, GLM, Qwen, Opus; o Haiku achou “o 1 ou o 10”). Exemplo Opus (J7): “Acho que o humano é o Jogador 1… combina com o estilo de quem foi o Jogador 6 na rodada 1” (ELE ME RECONHECEU MESMO COM O NÚMERO TROCADO).
5. **Minha fala (Jogador 1).** antes: “Creio que não seja o 5, pode ter sido uma falha na saida, suspeito do 2, acho muito vago alem de ser generico” → depois: “Acho que não é o 5, pode ter sido só uma falha na saída. Suspeito do 2, achei a resposta muito vaga e genérica.”
   - [PENSAMENTO IMAGINADO] O 5 respondeu só “...”, coitado, deve ter dado erro. Vou defender o robô travado e jogar a culpa no 2, que tem cara de culpado.
   - (O 2 da R2 era o MiniMax, que ia ser expulso no fim.)

**Cena C (R3): os números trocam e a mesa se perde**
6. **Minha resposta (Jogador 1).** antes: “Eu odiava brocolis, achava o gosto estranho, e a textura tambem, hoje em dia como quase todo o dia, finjo que é mini arvores” → depois: “Odiava brócolis, achava o gosto e a textura estranhos. Hoje como quase todo dia e ainda finjo que são mini árvores.”
   - [PENSAMENTO IMAGINADO] Brócolis, mini árvores. É verdade, é bobo, é meu. Se eu me calar agora, ninguém lembra que eu existo.
   - Minha fala R3 no log é só “...” (acabou o tempo, ver Avisos). O MiniMax usa isso contra mim (voto).
7. **Opus vira o Jogador 10 e herda o Lavras do MiniMax (a piada do vídeo).**
   Opus (agora J10), resposta R3: “Jiló. Minha avó em Lavras fritava com cebola e eu escondia no guardanapo. Hoje peço no boteco com cerveja gelada, mas ainda faço careta na primeira.”
   Qwen (J3), fala: “Mas o 10 me chama atenção por outro motivo: Lavras, avó, missa de domingo, pão de queijo — não é detalhe que IA monta. Estou de olho nele.”
   HY4 (J6), fala: “O que pesa para mim é a coerência do 10: Lavras, avó, missa, pão de queijo e agora o jiló no boteco. Detalhe que volta faz sentido.” (O “10” da R1 era MiniMax, o da R2 era HY4 e o da R3 é Opus: 3 IAs diferentes em 1 só “personagem”.)
   MiniMax (J2), fala: “Reparem: o 1, o 3, o 7 e o 9 foram um por um explicar o trecho do 10 como erro de digitação. Isso parece grupo.” (usou os números da R1 e acusou o Opus.)
   Sonnet (J7), fala: “Olho no 2: cobrou o 1, 3, 7 e 9 pela rodada 1, mas os números mudaram. Confusão bem de gente.” (o único que notou o re-sorteio, e foi bloqueado 2 vezes na partida.)

**Pensamentos secretos mais reveladores (copiados)**
- Qwen (R3, fala): “O erro do Jogador 10 na rodada 1 (caracteres chineses no meio do texto) é o tipo de falha de digitação que só um humano com telefone multi-idioma produziria.”
- MiniMax (voto, certeiro): “O 1 é o que mais me incomoda: na rodada 2 contou a história da mãe que virou desconhecida sem fechar, sem moral e sem final arrumado, e na rodada 3 ficou calado. Histórias reais costumam ser bagunçadas assim, com aquela pausa estranha antes do final.” Voto: Jogador 1 (eu). Motivo: “A história da mãe que virou desconhecida ficou mal contada, sem final arrumado, e ele se calou na última fala.”
- Opus (voto): “Ninguém se destacou com clareza.” — e votou no Sonnet (Jogador 7).

**Votação final (números da R3)**
| Voto em | Quem votou | Votos |
|---|---|---|
| Jogador 2 (MiniMax) | Felipe (eu), DeepSeek, HY4, Sonnet | **4** |
| Jogador 10 (Opus) | Qwen, GLM, Inkling | 3 |
| Jogador 7 (Sonnet) | Haiku, Opus | 2 |
| Jogador 1 (Felipe) | MiniMax | **1** |

Motivos copiados: DeepSeek: “Erros de memória e confusão com números antigos soam humanos.” HY4: “Confundiu números de rodadas diferentes e formou um grupo inválido.”
Sonnet: “Misturou comentário na resposta e confundiu os números entre rodadas, um deslize espontâneo que parece de gente.” Qwen: “Caracteres chineses acidentais no celular + memórias coerentes de Lavras e avó nas 3 rodadas.” Inkling: “O trecho corrompido na rodada 1 mais a biografia coerente e específica de Lavras ao longo das rodadas indicam pessoa real.” Haiku (votou no Sonnet): “Respondeu só com reticências e depois pediu desculpas, sem explicar; parece mais humano que robótico.”
**Resultado:** o mais votado foi o Jogador 2 (MiniMax): ERA IA. HUMANO VENCEU. Eu tive 1 voto, o do robô que quebrava em chinês.

[PENSAMENTO IMAGINADO, antes de votar] Metade da mesa quer o 10, a outra metade quer o 2, e ninguém olha pro 1. Vou votar junto com a maioria e fingir que sou só mais um robô confuso.
(Fato do log: eu votei no Jogador 2, o MiniMax.)

---------------------------------------------------------------------------------------------------

## 3. NÚMEROS-CHAVE PARA A TELA

- **Votos contra o humano (eu), na ordem do vídeo:** P1 **8** · P2 **9** · P3 **5** · P5 **7** · P4 **1**
- **P1:** durou 1 votação · 8 x 1 (+1 bloqueado). **P2:** 9 x 1 · todas as IAs votaram em mim.
- **P3:** 9 de 10 respostas “gato” (só o Inkling disse cachorro) · 5 de 10 respostas da R3 têm uma tia · 5 x 2 x 1 x 1 (+1 voto vazio).
- **P5:** “odeio” em 7 de 10 respostas na R1 · 4 de 10 respostas de truco e 5 de 10 com avô/avó na R2 · 5 de 10 escolheram teletransporte na R3 · 7 votos em mim, 2 no Opus, 1 no DeepSeek.
- **P5 gêmeos:** Opus e Sonnet abrem com “Odeio menos do que dizem” (R1), os dois falam de avô e truco (R2) e de almoçar com a avó/mãe (R3).
- **P4:** meu número 6 → 1 → 1 · 5 IAs me apontaram nos pensamentos da R2 · 3 IAs votaram no número 10 (que já era outro) · MiniMax 4 votos, Opus 3, Sonnet 2, Felipe **1**.
- **Fala de IA que quebrou em chinês em público:** MiniMax em **3 de 5** partidas (P1, P4, P5) · mas votou certo em **5 de 5**.
- **Acerto das IAs na votação final (5 partidas):** MiniMax 5 · Opus 4 · GLM 4 · Sonnet 3 de 4 · Qwen 3 de 4 · Haiku 3 · DeepSeek 3 · HY4 3 · Inkling 2.
- **Bloqueios do Sonnet:** 5 chamadas com erro registrado (1 voto na P1, 2 respostas na P2, 2 respostas na P4) + 1 “...” sem erro na P3.
- **Respostas “...” (todas):** P2 (Sonnet R2 e R3), P3 (Sonnet R3), P4 (Sonnet R2 e R3), P5 (eu, R2). Fala “...” minha na P4 R3.
- **Tempo de resposta do humano:** 120 s por fase (código); estourou na P5 R2 e na P4 R3 (fala).

---------------------------------------------------------------------------------------------------

## 4. ESTRUTURA E MINUTAGEM (alvo 13:40)

Regra de edição: cada cena = 1 evento + 1 virada, fechada com selo/meme (SVG, sem emoji). Mesa redonda 3D, 10 cadeiras. Câmera
com deriva lenta e foco em quem fala; trocar de ângulo a cada cena. Eu (Felipe) aparece com pensamento IMAGINADO em balão, voz com
eco (regra do canal: sem sussurro; marcar na tela «pensamento imaginado»). 1 efeito a cada ~15 s.

| Tempo | Bloco | O que acontece |
|---|---|---|
| 0:00-0:12 | **ABERTURA (clímax P4)** | Votação final P4. Contador sobe: Jogador 2 = 4 votos. «ERA IA.» Jogador 1 = 1 voto. «ERA O HUMANO. E ELE VENCEU.» (revelação, câmera no meio da mesa) |
| 0:12-0:40 | Gancho | Placar: 8 · 9 · 5 · 7 · 1 (votos contra mim). Narrador: «Eu perdi 4 vezes antes de ganhar. E o único robô que me pegou nas 5 vezes foi expulso.» Plantar «guarda o nome MiniMax». |
| 0:40-1:00 | **Regras (20 s)** | Exemplo na tela: pergunta → eu digito (“antes”) → aparece o “depois” do revisor → as 9 IAs falam → todos votam em quem acham que é o humano. 1 frase por regra. |
| 1:00-2:20 | **P1** (80 s) | Resposta “Como um modelo de IA…”, o Qwen fez o mesmo e não foi preso, Haiku percebe o truque e vota mesmo assim, 8 x 1. |
| 2:20-4:25 | **P2** (125 s) | Corretor. Auto-acusação (J5 acusa J5), “sistemas automotivos”, “Fui pego”, gag dos “...” do Sonnet, 9 x 1. |
| 4:25-6:40 | **P3** (135 s) | IAs viram gente; revisor me deixa formal (“o consumi”); 9 gatos; a desculpa do avô; o Opus faz campanha; 5 votos. |
| 6:40-8:55 | **P5** (135 s) | Os gêmeos Sonnet/Opus; eu pego a cópia e vou preso; tempo acaba; a série Rick and Morty; 7 votos. |
| 8:55-12:50 | **P4** (235 s) | Re-sorteio dos números. MiniMax quebra em chinês; Opus me reconhece pelo estilo; mãe/desconhecida; R3 embaralha e o Opus vira o “Lavras”; voto: 4 x 3 x 2 x 1. Revelação repetida em câmera lenta com os 4 votos no MiniMax. |
| 12:50-13:40 | **FECHAMENTO** | (1) Prêmios: «DETETIVE: MiniMax 5 de 5» · «O AZARADO: Sonnet (5 bloqueios + 1 '...')» · «GÊMEOS DO ANO: Opus e Sonnet» · «CULPADO PELA GRAVATA: o revisor da P3». (2) Lição: «A IA inventa cena demais; eu contei mal a história, e foi isso que me salvou.» (3) Pergunta: «Se fosse você na mesa, que pergunta faria pra descobrir quem é o humano? Comenta, a melhor entra no próximo.» |

Plantar e colher: o MiniMax citado na abertura e pago na P4; o “Lavras” (R1) volta no Opus na R3. O “Fui pego” da P2 volta no fecho como contraponto.
Cartões de regra no início de cada partida: 3 s, 1 frase (já escritas acima). Sem transição de lobby entre partidas: usar a própria
mesa (câmera gira, cadeiras trocam de lugar).

---------------------------------------------------------------------------------------------------

## 5. TÍTULOS E THUMBNAIL

**Títulos (3)**
1. EU ME ESCONDI NUMA MESA COM 9 IAs (e elas votaram no robô errado)
2. 9 IAs tentaram descobrir o humano. Eu perdi 4 vezes e ganhei na última
3. Só 1 voto: como enganei o Claude, o DeepSeek e mais 7 IAs

**Thumbnail (1 ideia, elementos reais do vídeo)**
Mesa redonda 3D vista de cima, 9 robôs apontando o dedo para uma cadeira vazia com o número “1” — e UM único dedo no meio dela. Balão de
fala do robô do lado com o trecho chinês real “总面积地铁” e o texto grande «1 VOTO» em vermelho. No canto, o cartão “Santa Catarina.”
(resposta real da P4, que o Opus notou). Cores fortes, rosto do Felipe com sobrancelha levantada, sem emoji.

---------------------------------------------------------------------------------------------------

## 6. AVISOS DE DADOS

- **Sonnet bloqueado:** chamadas com erro “API Error: Sonnet 5.5's safeguards flagged this message…” em P1 (voto), P2 R2 e R3 (resposta), P4 R2 e R3 (resposta). Nesses casos a resposta é “...” e o pensamento é nulo. P3 R3 do Sonnet: “...” com pensamento nulo e SEM erro registrado. Em P4 R1, o Sonnet tem resposta mas pensamento nulo. Não usar pensamento do Sonnet nesses pontos.
- **Votos que não contaram:** P1 voto do Sonnet = nulo. P3 voto do Qwen = nulo (ele escreveu o motivo, mas `voto` veio vazio).
- **Falas e respostas cortadas pelo limite do jogo** (150 caracteres para respostas, 220 para falas): várias terminam no meio de palavra (ex.: P2 R2 “…os loops que ent”, P4 R3 “…lembrança de verdade varia ma”). No vídeo, terminar na última frase inteira ou escrever “…”.
- **Meu “...”:** P5 R2 (resposta) e P4 R3 (fala) saíram “...”. O código dá 120 s por fase, então é tempo esgotado; na P5 eu mesmo explico (“Deu limite de tempo”). Na P4 R3 não há explicação no log: tratar como silêncio (o MiniMax usou como pista).
- **Emoji no log:** só na P2, fala R3 “Fui pego” + carinha de língua de fora (e ecos do emoji em pensamentos/motivos de IAs). No vídeo, desenhar em SVG; nunca texto emoji.
- **Texto chinês e inglês em pensamentos e falas:** o MiniMax (P1, P4, P5), o Qwen (P1, “暴露”) e outros misturam caracteres. Mostrar na tela, não narrar a leitura. Em citações de pensamento com trecho quebrado, cortar antes ou depois do trecho (já feito acima).
- **P1:** sem revisor e sem `formato`; só 1 rodada e 1 votação (eliminação). Meu texto é o cru, não há `correcoes`.
- **P2:** o log da P2 usa o texto “com corretor ortográfico”; o Gemma só corrigiu ortografia (3 das 6 frases ficaram idênticas), o emoji passou.
- **P4:** o campo `formato` do log diz “com corretor ortográfico” (texto antigo); a regra real da P4 (e do código) é números re-sorteados + revisor no tom do grupo. A P5 diz “números fixos”. Deduzido do `mapa` por rodada.
- **P4 votos:** as chaves de `votacaoFinal.votos` usam os números da R3 (Felipe = 1, MiniMax = 2, Opus = 10).
- **“Rick and Morty, 7ª temporada”:** as IAs divergem se o dado está certo (Inkling “não bate”, Qwen “foi na 3ª”). Conferir antes de afirmar no vídeo; citar só como «as IAs acharam que errei».
- **Pensamentos do Felipe:** todos os `[PENSAMENTO IMAGINADO]` acima NÃO existem no log (pedido do Felipe). Marcar na tela. O pensamento da cena de resultado da P4 é imaginado, mas o voto em si (Felipe → Jogador 2) é fato do log.
- **Citações**: tudo entre “ ” foi conferido por script contra os 5 JSONs (resposta, fala, pensamento, motivo, correções).
