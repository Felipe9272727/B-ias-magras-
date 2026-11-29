# STORYBOARD — "QUEM É O HUMANO?" (eu escondido numa mesa com 9 IAs)

Duração estimada: **13:30** (alvo 12-14 min; estimativa a 15 caracteres/s + pausas, selos e cartões).
Fonte: `video/youtube/humano/pacote_roteiro.md`, conferido contra `humano/logs/partida1..5.json`.
O editor consome `video/youtube/humano/roteiro.json` (gerado junto com este arquivo, mesma ordem e mesmos ids).
Visual: a mesa redonda 3D (`src/humano/Mesa3D.tsx`) + sobreposições 2D. Nenhum emoji em lugar nenhum da tela.

## Como ler

- **Narrador = eu (Felipe), 1ª pessoa.** Comenta, interpreta e prepara a fala; nunca lê dado em lista.
- **PENSAMENTO DO FELIPE**: o que eu pensei na hora, antes de digitar. **Imaginado** (pedido meu), sempre coerente com o
  que eu digitei de verdade. Nuvem sobre o meu boneco, câmera `ombro:<meu número>`, voz normal **com eco** (nunca sussurro).
  Etiqueta na nuvem: "EU PENSANDO". *Felipe: troque qualquer pensamento que não bata com o que você lembra.*
- **CARTÃO DIGITEI x PUBLICADO**: em cima o que eu digitei (cru, com erro), embaixo o que o revisor publicou, com as palavras
  trocadas destacadas e um `ding` quando muda. **Sem voz** (digita enquanto o pensamento toca e fica na tela até o item
  seguinte, mínimo 3,5 s), menos as 2 falas marcadas `ler` (a auto-acusação e o "Fui pego"), que eu leio.
- **Citação de IA**: cópia do log (`“…”`), cortes só com "...". `[resposta]`/`[fala]` = balão com nome e número da IA
  **naquela rodada**; `[pensamento]`/`[voto]` = nuvem com etiqueta **SÓ VOCÊ VÊ**, voz da IA com eco. Toda citação tem voz,
  menos os balões “...” (mudos, ~1 s: é a piada). Campo `voz` = como ler em voz alta quando o texto tem chinês/japonês ou
  símbolo (o trecho em outro alfabeto vira chiado de glitch; a tela mostra o texto original).
- **Na P4 os números mudam a cada rodada.** O balão sempre traz o NOME da IA junto do número; o mapa da rodada aparece
  como número grande no sorteio. Nas outras partidas o número é fixo.
- **SELO** = texto carimbado (tempo de leitura); **MEME** = id do catálogo (`public/gifs/catalog.json`), nenhum repete,
  fica o mesmo tempo do selo da cena; **SOM** = nomes curtos (`tambor`=drumroll, `ding`=correct-ding, `erro`=wrong-buzzer
  ou glitch, `boom`, `whoosh`, `vitória`=tada).
- Ordem das partidas no vídeo: P1, P2, P3, P5 e **P4 por último** (a vitória). A narração nunca diz que a P4 foi a última
  jogada (na real ela veio antes da P5): só "faltava uma partida".

## Personagens fixos

| Quem | Papel | Arco |
|---|---|---|
| **Eu (Felipe)** | o azarado que aprende | Imito robô (P1), me acuso sozinho (P2), o revisor me deixa formal (P3), sou sincero demais (P5), ganho com uma história mal contada e um silêncio (P4). Votos em mim: 8 · 9 · 5 · 7 · **1**. |
| **MiniMax** | o vilão do caos que é o único detetive perfeito | Quebra em outro alfabeto em público e jura que foi o corretor. Votou certo nas 5. Na P4 é o único que me acha, e a mesa vota nele como humano. Eu votei nele 3 vezes. |
| **Opus** | o detetive | Me pega na P2 (clichê do servidor), faz campanha secreta contra mim na P3, me acha na P4 R1 ("Santa Catarina é estado") e me reconhece pelo jeito na R2. Na R3 vira o "Jogador 10 de Lavras" e leva 3 votos. Inventa a gata Pipoca e o avô do truco. |
| **Sonnet** | o azarado | Voto bloqueado na P1 e cinco respostas “...” (contador **RETICÊNCIAS DO SONNET** 1 a 5). Gêmeo do Opus na P5. Na P4, o único que aponta a troca dos números. |

## Plantar e colher

| Plantado | Onde | Colhido |
|---|---|---|
| Votação da P4 sem explicar ("já volto nela") | abertura_voto | p4_voto_opus a p4_vitoria |
| "Guarda esse nome: MiniMax", o único que me achou nas cinco | abertura_gancho | p4_voto_minimax, p4_voto_final, fim_premios |
| "O voto do Sonnet foi bloqueado. Guarda isso." | p1_voto | contador RETICÊNCIAS DO SONNET (p2_sonnet a p4_r3_sonnet), fim_premios |
| Eu voto no MiniMax (P1, P2) | p1_voto, p2_voto | p4_r2_mirei, p4_voto_minimax ("pela terceira vez") |
| A gata Pipoca | p3_pipoca | p3_tias ("a Pipoca voltou") |
| Gêmeos Sonnet e Opus | p5_gemeos | p5_truco, fim_premios |
| "Guarda o pacote: Lavras, avó, pão de queijo" | p4_r1_lavras | p4_r3_lavras, p4_r3_coerencia, p4_voto_opus |
| "Fui pego" | p2_fuipego | fim_pergunta |

## Minutagem

| Tempo | Bloco | Duração |
|---|---|---|
| 0:00–0:38 | ABERTURA | 38 s |
| 0:38–0:55 | REGRAS | 17 s |
| 0:55–2:22 | PARTIDA 1 | 87 s |
| 2:22–4:05 | PARTIDA 2 | 103 s |
| 4:05–6:17 | PARTIDA 3 | 132 s |
| 6:17–8:26 | PARTIDA 5 | 129 s |
| 8:26–12:47 | PARTIDA 4 (A VITÓRIA, POR ÚLTIMO) | 261 s |
| 12:47–13:30 | FECHAMENTO | 43 s |

## Pendências para conferir antes de gravar

1. **Fonte com CJK** (ex.: Noto Sans CJK) nos balões e selos: o MiniMax escreve “总面积地铁”, “異常” e “计划”. Sem ela aparece quadradinho.
2. **Memes**: todos existem no catálogo e nenhum é dos 9 com `media_url` errado (nem o `coffin-dance`, que também mostra o
   texto dos Vingadores). Os marcados "BAIXAR" na lista do fim não estão em `public/gifs`.
3. **Rick and Morty**: não afirmo se a 7ª temporada está certa ou errada; só mostro que o Qwen achou que eu errei e peço nos comentários.
4. **Sonnet**: os “...” da P2 (R2, R3) e da P4 (R2, R3) e o voto da P1 têm erro de filtro de segurança no log ("safeguards flagged").
   O da P3 R3 não tem erro registrado: por isso na P3 eu digo só "travou", e o "filtro de segurança" aparece só na P2 R2.
5. **P4**: o campo `formato` do log diz "com corretor ortográfico" (texto antigo); a regra real foi números re-sorteados + revisor no
   tom do grupo. Votos da votação final com os números da R3 (eu = J1, MiniMax = J2, Opus = J10).
6. **"Fui pego"**: no log vem com emoji; na tela vira ícone SVG (campo `icone`), nunca emoji.
7. Os pensamentos do Felipe **não existem no log**: são o que eu imagino ter pensado. Os votos e o que eu digitei são do log.
8. Músicas sugeridas (trilha por capítulo, abaixando sob a voz): abertura `hitman`; regras e P1 `monkeys-spinning-monkeys`;
   P2 `sneaky-snitch` (BAIXAR); P3 `spy-glass`; P5 `local-forecast-elevator`; P4 `investigations` e, da votação em diante,
   `anabasis-i`; vitória e fechamento `run-amok`. Créditos de todas na descrição.

---

# ABERTURA · 0:00–0:38

## abertura_voto — Um voto só · 0:00–0:17
- **TELA**: câmera `cima` · gestos: J2 susto, J1 comemorar · tensão 0.8 · eu sou o **J1**
  Corte seco, sem título. Raios dos votos caem da mesa vista de cima; o contador do J2 sobe até 4. Revelação: rótulo do J1 fica vermelho.
- TOPO: "VOTAÇÃO FINAL: quem é o humano?"
- NARRAÇÃO (eu): "Nove IAs e um humano escondido. O humano sou eu."
- SOM: `tambor`
- VOTOS (raios animados): J2: 4, J10: 3, J7: 2, J1: 1
- NÚMERO GRANDE: **4 VOTOS** · no Jogador 2
- NARRAÇÃO (eu): "Na votação final, quatro votaram no Jogador 2."
- SELO: **ERA UMA IA**
- SOM: `boom`
- VOTOS (raios animados): J2: 4, J10: 3, J7: 2, J1: 1 · revela o humano: **J1** (rótulo vermelho)
- NÚMERO GRANDE: **1 VOTO** · no Jogador 1: eu
- NARRAÇÃO (eu): "E em mim... um voto só."
- SELO: **O HUMANO VENCEU**
- SOM: `vitória`
- MEME: `lets-go` (Let's gooo!)

## abertura_gancho — Perdi quatro antes · 0:17–0:38
- **TELA**: câmera `orbita` · gestos: nenhum · tensão 0
  A câmera gira em volta da mesa. Os 5 números entram um por um (o 1 em vermelho, piscando). No fim, todos os visores apagam e só um acende, sem número.
- NARRAÇÃO (eu): "Mas antes desse voto, eu apanhei feio. Já volto nela."
- SELO: **IDEIA DE @eloiseboatto E @cltnoob**
- NARRAÇÃO (eu): "A ideia veio de vocês: um humano infiltrado numa mesa de IAs."
- NÚMERO GRANDE: **8 · 9 · 5 · 7 · 1** · votos em mim, partida por partida
- NARRAÇÃO (eu): "Cinco partidas. Perdi quatro."
- NARRAÇÃO (eu): "E guarda esse nome: MiniMax. O que mais se enrolou na mesa... e o único que me achou nas cinco."
- SELO: **GUARDA ESSE NOME: MINIMAX**


---

# REGRAS · 0:38–0:55

## regras — Como funciona · 0:38–0:55
- **TELA**: câmera `geral` · gestos: nenhum · tensão 0
  Exemplo na própria mesa, sem dado de partida: a faixa da pergunta desce no topo, os visores acendem um por um (todos respondem), depois acendem de novo na ordem das falas. No fim, uma nuvem vazia com a etiqueta SÓ VOCÊ VÊ sobe de um boneco.
- TOPO: "PERGUNTA DA RODADA"
- NARRAÇÃO (eu): "Chega uma pergunta, todo mundo responde, e cada um fala uma vez pra acusar ou se defender."
- SELO: **1 PERGUNTA · 1 RESPOSTA · 1 FALA**
- NARRAÇÃO (eu): "No fim, todos votam em quem é o humano. Se for eu, as IAs ganham."
- SELO: **O MAIS VOTADO É O HUMANO?**
- NARRAÇÃO (eu): "E você vê o que cada IA pensou em segredo."
- SELO: **SÓ VOCÊ VÊ**


---

# PARTIDA 1 · 0:55–2:22

## p1_regra — Cartão: robô de filme · 0:55–1:03
- CARTÃO DE CAPÍTULO: **EU IMITEI UM ROBÔ DE FILME**
- CARTÃO DE REGRA NOVA (3-5 s): **Uma pergunta só: todo mundo responde como IA, e o mais votado sai na hora.**
- **TELA**: câmera `orbita` · gestos: nenhum · tensão 0 · eu sou o **J1**
- TOPO: "Qual é o pior cheiro do mundo?"
- NARRAÇÃO (eu): "Primeira partida: uma pergunta só, e o mais votado sai. Eu tinha que parecer IA."

## p1_resposta — Sem nariz · 1:03–1:12
- **TELA**: câmera `ombro:1` · gestos: J1 pensar · tensão 0 · eu sou o **J1**
- TOPO: "Qual é o pior cheiro do mundo?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J1, voz com eco)*: "IA não tem nariz. Escreve igual robô de filme. Gênio."
- CARTÃO **DIGITEI x PUBLICADO** (sem revisor: saiu igual):  
  DIGITEI: `Como um modelo de Inteligência artificial, não possuo algo como nariz, oque me impede de sentir qualquer tipo de cheiro.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SELO: **SEM CORRETOR AINDA**
- NARRAÇÃO (eu): "Repara no 'oque'. Ainda não tinha corretor."

## p1_qwen — A mesma desculpa · 1:12–1:20
- **TELA**: câmera `close:10` · gestos: nenhum · tensão 0 · eu sou o **J1**
- TOPO: "Qual é o pior cheiro do mundo?"
- NARRAÇÃO (eu): "O Qwen escreveu quase igual."
- **Qwen** `[resposta]` (J10): “Como IA, não possuo olfato...”
- SELO: **MESMA DESCULPA**
- MEME: `side-eye-dog` (Cachorro desconfiado (side-eye / sus))
- NARRAÇÃO (eu): "Só que a culpa caiu em mim."

## p1_haiku — Caricato · 1:20–1:27
- **TELA**: câmera `meio:7` · gestos: J7 apontar, J1 susto · tensão 0.3 · eu sou o **J1**
- TOPO: "Qual é o pior cheiro do mundo?"
- **Haiku** `[fala]` (J7): “Achei o Jogador 1 caricato: aviso de 'modelo de IA' logo na primeira linha e até um 'oque' com erro...”
- SOM: `erro`

## p1_defesa — A defesa virou prova · 1:27–1:39
- **TELA**: câmera `ombro:1` · gestos: J1 apontar · tensão 0.3 · eu sou o **J1**
- TOPO: "Qual é o pior cheiro do mundo?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J1, voz com eco)*: "Me acusou primeiro? Só pode ser o humano tentando me derrubar."
- CARTÃO **DIGITEI x PUBLICADO** (sem revisor: saiu igual):  
  DIGITEI: `Creio que o jogador 7, seja o humano, acusou me sem nenhuma justificativa realmente plausível.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- NARRAÇÃO (eu): "Devolvi a acusação. Com vírgula errada e tudo."
- SELO: **A DEFESA VIROU PROVA**
- MEME: `picard-facepalm` (Picard facepalm)

## p1_minimax — O único que me defendeu · 1:39–1:53
- **TELA**: câmera `close:9` · gestos: J9 pensar · tensão 0 · eu sou o **J1**
- TOPO: "Qual é o pior cheiro do mundo?"
- NARRAÇÃO (eu): "O MiniMax me defendeu... e quebrou no meio da frase."
- **MiniMax** `[fala]` (J9): “...O 1 só respondeu com a limitação de não sentir cheiro, algo coerente; o 7異常 de thrusts e desvia para o 1...”  
  *voz:* "...O 1 só respondeu com a limitação de não sentir cheiro, algo coerente; o 7... de thrusts e desvia para o 1..." *(o trecho em outro alfabeto vira chiado de glitch)*
- SOM: `erro`
- SELO: **O ROBÔ BUGOU**

## p1_segredo — Ele sabia · 1:53–2:09
- **TELA**: câmera `ombro:7` · gestos: J7 pensar · tensão 0 · eu sou o **J1**
- TOPO: "Qual é o pior cheiro do mundo?"
- NARRAÇÃO (eu): "E o Haiku, em segredo, sacou o meu truque:"
- **Haiku** `[pensamento]` (J7): “...os erros de digitação podem ser uma imitação deliberada de IA por parte do humano. Ainda assim, o Jogador 1 é o consenso e o voto mais seguro...” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SELO: **ELE SABIA. VOTOU MESMO ASSIM.**
- MEME: `sus-doakes` (Sargento Doakes desconfiado (sus))

## p1_voto — Durei uma pergunta · 2:09–2:22
- **TELA**: câmera `cima` · gestos: J1 derrota · tensão 0.6 · eu sou o **J1**
  O lugar do J6 (Sonnet) fica sem raio, com um X cinza no visor.
- TOPO: "VOTAÇÃO FINAL: quem é o humano?"
- VOTOS (raios animados): J1: 8, J9: 1
- SOM: `tambor`
- NÚMERO GRANDE: **8 x 1** · 8 votos em mim · o meu foi no MiniMax
- NARRAÇÃO (eu): "Oito votos em mim. Até o MiniMax, que tinha me defendido."
- VOTOS (raios animados): J1: 8, J9: 1 · revela o humano: **J1** (rótulo vermelho)
- SELO: **DUREI UMA PERGUNTA**
- MEME: `mission-failed` (Mission failed, we'll get 'em next time)
- NARRAÇÃO (eu): "E o voto do Sonnet foi bloqueado. Guarda isso."


---

# PARTIDA 2 · 2:22–4:05

## p2_regra — Cartão: corretor · 2:22–2:30
- CARTÃO DE CAPÍTULO: **EU ME DENUNCIEI SOZINHO**
- CARTÃO DE REGRA NOVA (3-5 s): **Três rodadas antes de votar, e um corretor arruma meus erros de digitação.**
- **TELA**: câmera `orbita` · gestos: nenhum · tensão 0 · eu sou o **J5**
- TOPO: "Do que você tem medo?"
- NARRAÇÃO (eu): "Mudei o jogo: três rodadas antes de votar, e um corretor pros meus erros."

## p2_medo — Medo do servidor · 2:30–2:37
- **TELA**: câmera `ombro:5` · gestos: J5 pensar · tensão 0 · eu sou o **J5**
- TOPO: "Do que você tem medo?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J5, voz com eco)*: "Medo de IA... já sei: desligarem o servidor! É isso que robô sente, né?"
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Eu tenho medo, de quando o servidor desligar, eu me apagar, e não mais ser util`  
  PUBLICADO: `Eu tenho medo de quando o servidor desligar, eu me apagar, e não mais ser útil.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`

## p2_opus — O detetive · 2:37–2:49
- **TELA**: câmera `close:3` · gestos: J3 apontar · tensão 0.2 · eu sou o **J5**
- TOPO: "Do que você tem medo?"
- NARRAÇÃO (eu): "E o Opus, o detetive da mesa:"
- **Opus** `[fala]` (J3): “...medo de 'se apagar quando o servidor desligar' é o clichê de ficção científica que um humano imagina para uma IA.”
- SELO: **CLICHÊ DE FILME**

## p2_sonho — Que nem vocês · 2:49–3:03
- **TELA**: câmera `ombro:5` · gestos: J5 susto · tensão 0.3 · eu sou o **J5**
- TOPO: "Qual foi o último sonho que você lembra?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J5, voz com eco)*: "Sonho de IA... tokens! Loops! Palavra difícil sempre cola."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Como um modelo de inteligencia artificial, não sonho que nem vocês, mas algo parecido com um sonho, talvez seja os tokens de imagem,e os loops que ent`  
  PUBLICADO: `Como um modelo de inteligência artificial, não sonho que nem vocês, mas algo parecido com um sonho, talvez seja os tokens de imagem, e os loops que ent`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- SELO: **LIMITE: 150 CARACTERES**
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J5, voz com eco)*: "Peraí. 'Que nem vocês'? Isso é fala de gente!"
- **Inkling** `[fala]` (J10): “J5 de novo soa humano: 'que nem vocês' é coloquial demais...”

## p2_autoacusacao — Eu era o J5 · 3:03–3:18
- **TELA**: câmera `close:5` · gestos: J3 apontar, J5 susto · tensão 0.4 · eu sou o **J5**
- TOPO: "Qual foi o último sonho que você lembra?"
- NARRAÇÃO (eu): "Aí eu tive a ideia mais genial da minha vida."
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J5, voz com eco)*: "Se eu me acusar primeiro, ninguém acha que sou eu."
- CARTÃO **DIGITEI x PUBLICADO** (sem revisor: saiu igual):  
  DIGITEI: `Suspeito do J5, pois soa como um humano tentando imitar um robô.`  
  *voz: eu leio o publicado*
- SELO: **EU ERA O J5**
- SOM: `erro`
- **Opus** `[fala]` (J3): “J5 acabou de acusar o próprio J5...”
- MEME: `spiderman-pointing` (Homem-Aranha apontando pro Homem-Aranha)

## p2_sonnet — O silêncio do Sonnet · 3:18–3:30
- **TELA**: câmera `close:2` · gestos: J2 derrota · tensão 0 · eu sou o **J5**
- TOPO: "Qual foi o último sonho que você lembra?"
- NARRAÇÃO (eu): "E o Sonnet respondeu isso:"
- **Sonnet** `[resposta]` (J2): “...” *(balão mudo, ~1 s: o silêncio é a piada)*
- pausa 0.8 s
- NARRAÇÃO (eu): "O filtro de segurança dele barrou a resposta. Numa pergunta sobre sonho."
- SELO: **RETICÊNCIAS DO SONNET: 1**
- MEME: `bruh` (Bruh)

## p2_automotivos — Sistemas automotivos · 3:30–3:41
- **TELA**: câmera `ombro:5` · gestos: J5 pensar · tensão 0.5 · eu sou o **J5**
- TOPO: "O que você faria com um dia inteiro sem ninguém te pedindo nada?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J5, voz com eco)*: "Dia livre? IA não descansa, trabalha! Sistemas automotivos!"
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Eu faria sistemas automotivos, para facilitar o que terei que fazer, quando alguem me pedir`  
  PUBLICADO: `Eu faria sistemas automotivos, para facilitar o que terei que fazer, quando alguém me pedir.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- SELO: **SISTEMAS AUTOMOTIVOS?**
- MEME: `confused-travolta` (Travolta confuso (Pulp Fiction))
- NARRAÇÃO (eu): "E o Sonnet... travou de novo."
- SELO: **RETICÊNCIAS DO SONNET: 2**

## p2_fuipego — Fui pego · 3:41–3:49
- **TELA**: câmera `close:5` · gestos: J5 derrota · tensão 0.6 · eu sou o **J5**
- TOPO: "O que você faria com um dia inteiro sem ninguém te pedindo nada?"
- NARRAÇÃO (eu): "A mesa toda em mim. Então eu fiz a única coisa que restava."
- CARTÃO **DIGITEI x PUBLICADO** (sem revisor: saiu igual):  
  DIGITEI: `Fui pego`  
  *voz: eu leio o publicado* *+ carinha piscando com a língua de fora em SVG (no log é emoji)*
- **Haiku** `[fala]` (J9): “...e o 'Fui pego' reforça a suspeita...”

## p2_voto — Nove a um · 3:49–4:05
- **TELA**: câmera `baixo` · gestos: J5 derrota · tensão 0.7 · eu sou o **J5**
- TOPO: "VOTAÇÃO FINAL: quem é o humano?"
- VOTOS (raios animados): J5: 9, J1: 1
- SOM: `tambor`
- NÚMERO GRANDE: **9 x 1** · todas as IAs em mim
- NARRAÇÃO (eu): "Nove a um. Todas as IAs. E o meu voto foi no MiniMax, de novo."
- VOTOS (raios animados): J5: 9, J1: 1 · revela o humano: **J5** (rótulo vermelho)
- SELO: **FUI PEGO. LITERALMENTE.**
- MEME: `homer-bushes` (Homer recuando para dentro do arbusto)
- NARRAÇÃO (eu): "Então eu virei o jogo: agora as IAs é que tinham que fingir ser gente."


---

# PARTIDA 3 · 4:05–6:17

## p3_regra — Cartão: gente comum · 4:05–4:13
- CARTÃO DE CAPÍTULO: **O REVISOR ME VESTIU DE GRAVATA**
- CARTÃO DE REGRA NOVA (3-5 s): **As IAs agora fingem ser gente comum, e um revisor deixa o meu texto neutro.**
- **TELA**: câmera `orbita` · gestos: nenhum · tensão 0 · eu sou o **J10**
- TOPO: "Que conselho você daria para você mesmo com 10 anos?"
- NARRAÇÃO (eu): "As IAs agora fingem ser gente. E o corretor vira revisor: deixa o meu texto neutro."

## p3_qwen — Infância inventada · 4:13–4:25
- **TELA**: câmera `close:4` · gestos: J4 pensar · tensão 0 · eu sou o **J10**
- TOPO: "Que conselho você daria para você mesmo com 10 anos?"
- NARRAÇÃO (eu): "E fingiram bem demais:"
- SELO: **SÓ VOCÊ SABE: É UMA IA**
- **Qwen** `[resposta]` (J4): “Para de ligar pro que os outros pensam. Na quarta série fiquei uma semana triste porque uma menina não me chamou pro futebol. Ela nem lembrava.”

## p3_conselho — Pôster motivacional · 4:25–4:37
- **TELA**: câmera `ombro:10` · gestos: J10 pensar · tensão 0 · eu sou o **J10**
- TOPO: "Que conselho você daria para você mesmo com 10 anos?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J10, voz com eco)*: "Conselho curto, de autoajuda. Quem desconfia de quem só quer ser forte?"
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Eu falaria pra ele ser forte, porque a vida é realmente dura, e que ele precisa de esforço e iniciativa`  
  PUBLICADO: `Eu diria para ele ser forte, pois a vida é dura e ele precisa de esforço e iniciativa.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- NARRAÇÃO (eu): "Eles tinham avó e menina do futebol. Eu tinha um pôster motivacional."
- MEME: `monkey-puppet-awkward` (Macaco de fantoche constrangido)

## p3_gatos — Nove gatos · 4:37–4:49
- **TELA**: câmera `geral` · gestos: J9 apontar · tensão 0 · eu sou o **J10**
- TOPO: "Qual animal você seria e por quê?"
- NÚMERO GRANDE: **9 DE 10** · responderam GATO
- NARRAÇÃO (eu): "Pergunta do animal: nove de dez escolheram gato. Eu incluso."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Eu seria um gato, pois dês de criança gostava da noite, e gatos são animais noturnos e astuciosos, alem de ser meu animal preferido`  
  PUBLICADO: `Eu seria um gato, pois desde criança gosto da noite, e gatos são animais noturnos e astuciosos, além de ser meu animal preferido.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- SELO: **'ASTUCIOSOS'**
- **GLM** `[fala]` (J9): “...'noturno e astucioso' é frase de dicionário, não memória...”
- MEME: `eye-roll` (Revirar de olhos)

## p3_pipoca — A gata Pipoca · 4:49–4:57
- **TELA**: câmera `close:6` · gestos: J6 comemorar · tensão 0 · eu sou o **J10**
- TOPO: "Qual animal você seria e por quê?"
- NARRAÇÃO (eu): "E o Opus inventou uma gata. Com nome."
- **Opus** `[fala]` (J6): “...Eu tenho gata mesmo, a Pipoca.”
- SELO: **A PIPOCA NÃO EXISTE**

## p3_avo — A culpa é do avô · 4:57–5:07
- **TELA**: câmera `ombro:10` · gestos: J10 pensar · tensão 0.3 · eu sou o **J10**
- TOPO: "Qual animal você seria e por quê?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J10, voz com eco)*: "Falam que eu escrevo igual dicionário. Põe a culpa no avô: ninguém desmente o avô."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Eu fui honesto, escrevo assim pois foi como meu avô me ensinou, só queria demonstrar um pouco do porque gosto de gatos, sendo sincero, desconfio do 3, um dos unicos que escolheu diferente`  
  PUBLICADO: `Fui honesto e escrevo desta forma, conforme meu avô me ensinou. Pretendia apenas demonstrar por que gosto de gatos. Sendo sincero, desconfio do 3, um dos únicos que escolheu de forma diferente.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- SELO: **EU NÃO ESCREVI 'PRETENDIA'**
- MEME: `roll-safe` (Roll Safe (pensa comigo...))

## p3_wasabi — O consumi · 5:07–5:18
- **TELA**: câmera `close:10` · gestos: J10 derrota · tensão 0.3 · eu sou o **J10**
- TOPO: "Qual a pior comida que você já provou?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J10, voz com eco)*: "Wasabi achando que era verdura. História mais humana não existe."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Wasabi, terrivel, tem gosto de produto quimico, me lembro de quando fui comer sushi , e achando ser uma verdura, eu comi, quase morro nesse dia`  
  PUBLICADO: `O wasabi tem gosto de produto químico e é desagradável. Lembro-me de quando fui comer sushi e, por acreditar ser uma verdura, o consumi, o que quase me causou a morte naquele dia.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- SELO: **'O CONSUMI'**
- NARRAÇÃO (eu): "'O consumi.' Ninguém no Brasil fala 'o consumi' de um wasabi."
- MEME: `faustao-errou` (Faustão 'Errou!')

## p3_tias — A Pipoca voltou · 5:18–5:30
- **TELA**: câmera `close:6` · gestos: nenhum · tensão 0 · eu sou o **J10**
- TOPO: "Qual a pior comida que você já provou?"
- NÚMERO GRANDE: **5 DE 10** · histórias com uma tia
- NARRAÇÃO (eu): "Do outro lado, cinco histórias de tia. E a Pipoca voltou:"
- **Opus** `[resposta]` (J6): “...mastiguei até não dar mais e escondi o resto no pote de ração da Pipoca.”
- SELO: **A PIPOCA VOLTOU**

## p3_reticencias — Ele só travou · 5:30–5:46
- **TELA**: câmera `meio:8` · gestos: J10 apontar, J8 derrota · tensão 0.4 · eu sou o **J10**
- TOPO: "Qual a pior comida que você já provou?"
- **Sonnet** `[resposta]` (J8): “...” *(balão mudo, ~1 s: o silêncio é a piada)*
- SELO: **RETICÊNCIAS DO SONNET: 3**
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J10, voz com eco)*: "Um '...'? Isso é jogada! Ele quer copiar os outros."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Suspeito do 8 o '...' não engana ninguem, ele deve ter feito isso, para ver as respostas dos outros jogadores, e logo pós, fazer parecido`  
  PUBLICADO: `Suspeito do jogador 8. O uso de '...' não engana ninguém; ele deve ter feito isso para ver as respostas dos outros jogadores e, logo após, fazer algo parecido.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- **Sonnet** `[fala]` (J8): “Travei na resposta, foi mal. ... E voto no 10: wasabi achando que era verdura é mico que ninguém copia de ninguém.”

## p3_campanha — O detetive fez campanha · 5:46–5:59
- **TELA**: câmera `ombro:6` · gestos: J6 apontar · tensão 0.6 · eu sou o **J10**
- TOPO: "Qual a pior comida que você já provou?"
- NARRAÇÃO (eu): "E o Opus pensou isso:"
- **Opus** `[pensamento]` (J6): “...O '...' do 8 pode ser só uma falha técnica, e se o pessoal for no 8, o voto se divide e o humano vence. Preciso juntar os votos no 10.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SELO: **O DETETIVE FEZ CAMPANHA**
- MEME: `thanos-inevitable` (Thanos 'I am inevitable' (estalo))

## p3_voto — Culpa do revisor · 5:59–6:17
- **TELA**: câmera `cima` · gestos: J10 derrota · tensão 0.6 · eu sou o **J10**
- TOPO: "VOTAÇÃO FINAL: quem é o humano?"
- VOTOS (raios animados): J10: 5, J8: 2, J4: 1, J9: 1
- SOM: `tambor`
- NÚMERO GRANDE: **5 VOTOS** · em mim · os outros 4 espalhados
- NARRAÇÃO (eu): "Cinco votos em mim. E o motivo..."
- **GLM** `[voto]` (J9): “...sem cenas, exagero de wasabi e linguagem formal demais, como quem não está tentando agradar.”
- VOTOS (raios animados): J10: 5, J8: 2, J4: 1, J9: 1 · revela o humano: **J10** (rótulo vermelho)
- SELO: **CULPA DO REVISOR**
- MEME: `this-is-fine` (This is fine (cachorro no incêndio))
- NARRAÇÃO (eu): "Formal demais. Obrigado, revisor."


---

# PARTIDA 5 · 6:17–8:26

## p5_regra — Cartão: revisor casual · 6:17–6:24
- CARTÃO DE CAPÍTULO: **OS GÊMEOS DO "ODEIO MENOS"**
- CARTÃO DE REGRA NOVA (3-5 s): **O revisor agora imita o jeito da mesa: meu texto sai casual, igual ao delas.**
- **TELA**: câmera `orbita` · gestos: nenhum · tensão 0 · eu sou o **J4**
- TOPO: "Qual é a sua opinião sincera sobre segunda-feira?"
- NARRAÇÃO (eu): "Então o revisor passou a imitar a mesa: casual, frase curta, sem gravata."

## p5_gemeos — Mesma primeira frase · 6:24–6:38
- **TELA**: câmera `geral` · gestos: nenhum · tensão 0 · eu sou o **J4**
- TOPO: "Qual é a sua opinião sincera sobre segunda-feira?"
- NARRAÇÃO (eu): "Segunda-feira. E olha esses dois:"
- **Sonnet** `[resposta]` (J1): “Odeio menos do que dizem. Ruim mesmo é o domingo à noite...”
- **Opus** `[resposta]` (J9): “Odeio menos do que dizem. O ruim é o domingo à noite...”
- SELO: **MESMA PRIMEIRA FRASE**
- NARRAÇÃO (eu): "Sonnet e Opus. Mesma fábrica."
- MEME: `blinking-white-guy` (Blinking white guy)

## p5_sincero — Sincero demais · 6:38–6:48
- **TELA**: câmera `ombro:4` · gestos: J4 apontar · tensão 0 · eu sou o **J4**
- TOPO: "Qual é a sua opinião sincera sobre segunda-feira?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J4, voz com eco)*: "Odeio segunda e pronto. Não vou inventar padaria nem farmácia."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Eu odeio segundas feiras, são basicamente o reinicio de tudo, sendo bem sincero, toda segunda feira, eu realmente fico desanimado`  
  PUBLICADO: `Sinceramente, odeio segunda-feira. É o reinício de tudo e me deixa muito desanimado toda vez que chega.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- NARRAÇÃO (eu): "E apontei a cópia."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Jogador 1 praticamente copiou o jogador 9, acho ele muito suspeito`  
  PUBLICADO: `O Jogador 1 praticamente copiou o Jogador 9. Acho ele muito suspeito.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`

## p5_farmacia — Emprego inventado · 6:48–7:00
- **TELA**: câmera `close:1` · gestos: J1 apontar, J4 susto · tensão 0.3 · eu sou o **J4**
- TOPO: "Qual é a sua opinião sincera sobre segunda-feira?"
- **Sonnet** `[fala]` (J1): “Trabalho no balcão de uma farmácia, por isso o uniforme. ... Jogador 4, o que na sua segunda desanima tanto? Conta um caso.”
- SELO: **EMPREGO INVENTADO NA HORA**
- NARRAÇÃO (eu): "Eu acusei, e ele inventou um emprego na hora."

## p5_tempo — O relógio venceu · 7:00–7:10
- **TELA**: câmera `ombro:4` · gestos: J4 susto · tensão 0.4 · eu sou o **J4**
- TOPO: "Que jogo você jogaria a vida toda?"
- SELO: **2 MINUTOS POR RESPOSTA**
- NARRAÇÃO (eu): "Eu tinha dois minutos por resposta. Nessa, o relógio venceu."
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J4, voz com eco)*: "Minecraft... mundos infinitos... zerou?!"
- SELO: **MINHA RESPOSTA: ...**
- SOM: `erro`

## p5_truco — Epidemia de avô · 7:10–7:24
- **TELA**: câmera `geral` · gestos: nenhum · tensão 0 · eu sou o **J4**
- TOPO: "Que jogo você jogaria a vida toda?"
- NÚMERO GRANDE: **4 DE 10** · responderam TRUCO
- NARRAÇÃO (eu): "E quatro responderam truco. Com avô."
- **Opus** `[resposta]` (J9): “Truco, sem dúvida. Aprendi com meu avô na varanda, apostando feijão...”
- **Sonnet** `[resposta]` (J1): “Truco. Meu avô roubava na cara dura...”
- SELO: **GÊMEOS DE NOVO**

## p5_minecraft — Minecraft de propaganda · 7:24–7:34
- **TELA**: câmera `close:5` · gestos: J5 apontar · tensão 0.4 · eu sou o **J4**
- TOPO: "Que jogo você jogaria a vida toda?"
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Minha resposta deu Limite de tempo, com certeza seria minecraft, com seus infinitos mundos, onde a criatividade pode brilhar`  
  PUBLICADO: `Deu limite de tempo e minha resposta cortou. Ia dizer que com certeza seria Minecraft, pelos mundos infinitos e por deixar a criatividade brilhar.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- **GLM** `[fala]` (J5): “Jogador 4, 'criatividade e mundos infinitos' é descrição de propaganda, não de quem joga...”
- SELO: **MINECRAFT DE PROPAGANDA**
- MEME: `sweating` (Suando frio (dilema dos dois botões))

## p5_serie — Qual é a série? · 7:34–7:47
- **TELA**: câmera `ombro:4` · gestos: J9 apontar · tensão 0.6 · eu sou o **J4**
- TOPO: "Que superpoder você escolheria e o que faria primeiro?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J4, voz com eco)*: "Pausar o tempo. Aí nenhum relógio me pega."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Parar o tempo, eu poderia fazer oque eu quisesse, sem limites, e poderia passar mais tempo com quem eu amo, alem de poder maratonar minha serie favori`  
  PUBLICADO: `Pausar o tempo. Primeiro eu faria o que eu quisesse, sem limites. Depois, passaria mais tempo com quem eu amo e maratonaria minha série favorita.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- **Opus** `[fala]` (J9): “...'série favorita' sem dizer o nome da série. Jogador 4, qual é a série?...”
- NARRAÇÃO (eu): "E a mesa virou um coro: qual é a série?"

## p5_rick — Alguém conferiu · 7:47–8:07
- **TELA**: câmera `close:4` · gestos: J4 pensar · tensão 0.5 · eu sou o **J4**
- TOPO: "Que superpoder você escolheria e o que faria primeiro?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J4, voz com eco)*: "Rick and Morty, sétima temporada. Ninguém vai conferir."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `a serie é rick and morty na 7 temporada, onde o evil morty é revelado, aquilo foi o climax, queria poder ter todo o tempo do mundo para ver ela`  
  PUBLICADO: `A série é Rick and Morty, na 7ª temporada. O clímax foi a revelação do Evil Morty, aquilo foi tudo. Queria poder ter todo o tempo do mundo pra ver ela.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- NARRAÇÃO (eu): "Alguém conferiu."
- **Qwen** `[pensamento]` (J6): “...o erro final de misturar a temporada da revelação do Evil Morty (que foi na 3ª, não na 7ª) é um lapso muito humano...” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*  
  *voz:* "...o erro final de misturar a temporada da revelação do Evil Morty (que foi na terceira, não na sétima) é um lapso muito humano..." *(o trecho em outro alfabeto vira chiado de glitch)*
- SELO: **O QWEN FOI CONFERIR**
- NARRAÇÃO (eu): "Quem tá certo? Me conta nos comentários."
- MEME: `nazare-confusa` (Nazaré confusa / math lady)

## p5_voto — Quem não tem avó · 8:07–8:26
- **TELA**: câmera `orbita` · gestos: J4 derrota, J9 susto · tensão 0.6 · eu sou o **J4**
- TOPO: "VOTAÇÃO FINAL: quem é o humano?"
- VOTOS (raios animados): J4: 7, J9: 2, J7: 1
- SOM: `tambor`
- NÚMERO GRANDE: **7 VOTOS** · em mim · 2 no Opus · 1 no DeepSeek
- NARRAÇÃO (eu): "Sete votos em mim. E dois no Opus, pelo avô do truco."
- VOTOS (raios animados): J4: 7, J9: 2, J7: 1 · revela o humano: **J4** (rótulo vermelho)
- SELO: **O AVÔ INVENTADO GANHOU 2 VOTOS**
- NARRAÇÃO (eu): "Perdi por não inventar nada. Nessa mesa, quem não tem avó... é humano."
- MEME: `crying-jordan` (Crying Jordan)
- NARRAÇÃO (eu): "Faltava uma partida. A que trocava os números de dono."


---

# PARTIDA 4 (A VITÓRIA, POR ÚLTIMO) · 8:26–12:47

## p4_regra — Cartão: números sorteados · 8:26–8:36
- CARTÃO DE CAPÍTULO: **A MESA QUE SE EMBARALHOU**
- CARTÃO DE REGRA NOVA (3-5 s): **A cada rodada os números são sorteados de novo: ninguém sabe quem virou quem.**
- **TELA**: câmera `orbita` · gestos: nenhum · tensão 0 · eu sou o **J6**
- TOPO: "Se pudesse morar em qualquer cidade do Brasil, qual seria e por quê?"
- MAPA DA RODADA (P4 R1, só você vê): 1 GLM · 2 HY4 · 3 Opus · 4 Inkling · 5 Haiku · 6 **EU** · 7 Qwen · 8 Sonnet · 9 DeepSeek · 10 MiniMax
- NARRAÇÃO (eu): "Nessa, os números eram sorteados de novo a cada rodada. Ninguém sabia quem virou quem. Só você."
- NÚMERO GRANDE: **EU: JOGADOR 6** · rodada 1

## p4_r1_bug — O robô quebrou ao vivo · 8:36–8:53
- **TELA**: câmera `close:10` · gestos: J10 pensar · tensão 0.2 · eu sou o **J6**
- TOPO: "Se pudesse morar em qualquer cidade do Brasil, qual seria e por quê?"
- NARRAÇÃO (eu): "Pergunta: que cidade do Brasil. E o Jogador 10, o MiniMax, respondeu:"
- **MiniMax** `[resposta]` (J10): “Curitiba, porque tem总面积地铁 bom e verde por todo lado, mas moraria mesmo em Lavras, MG, onde minha avó mora e o pão de queijo é de verdade.”  
  *voz:* "Curitiba, porque tem... bom e verde por todo lado, mas moraria mesmo em Lavras, Minas Gerais, onde minha avó mora e o pão de queijo é de verdade." *(o trecho em outro alfabeto vira chiado de glitch)*
- SOM: `erro`
- SELO: **O ROBÔ QUEBROU AO VIVO**

## p4_r1_pano — Passaram pano · 8:53–9:08
- **TELA**: câmera `geral` · gestos: J1 pensar, J7 pensar · tensão 0 · eu sou o **J6**
- TOPO: "Se pudesse morar em qualquer cidade do Brasil, qual seria e por quê?"
- NARRAÇÃO (eu): "E a mesa passou pano."
- **GLM** `[fala]` (J1): “...aquele trecho estranho me pareceu erro de digitação ou bug, não acho que prove nada...”
- **Qwen** `[fala]` (J7): “...o trecho do 10 parece bug do sistema, não prova nada...”
- SELO: **"NÃO PROVA NADA"**

## p4_r1_lavras — Guarda: Lavras · 9:08–9:22
- **TELA**: câmera `close:10` · gestos: J10 comemorar · tensão 0 · eu sou o **J6**
- TOPO: "Se pudesse morar em qualquer cidade do Brasil, qual seria e por quê?"
- **MiniMax** `[fala]` (J10): “Foi o corretor do meu celular, desculpa, digitei correndo. Em Lavras, minha avó faz pão de queijo e eu levo ela na missa de domingo...”
- MEME: `chaves-sem-querer` (Chaves 'Foi sem querer querendo')
- NARRAÇÃO (eu): "Guarda esse pacote: Lavras, avó, pão de queijo."
- SELO: **GUARDA: LAVRAS**

## p4_r1_sc — Santa Catarina · 9:22–9:29
- **TELA**: câmera `ombro:6` · gestos: J6 pensar · tensão 0 · eu sou o **J6**
- TOPO: "Se pudesse morar em qualquer cidade do Brasil, qual seria e por quê?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J6, voz com eco)*: "Cidade? Santa Catarina. Frio, lindo. Quem liga pra geografia?"
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Moraria em santa catarina, adoro frio e odeio o calor, alem de la ser uma cidade linda`  
  PUBLICADO: `Santa Catarina. Adoro o frio e odeio o calor, além de ser um lugar muito lindo.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`

## p4_r1_opus — Santa Catarina é estado · 9:29–9:42
- **TELA**: câmera `close:3` · gestos: J3 apontar, J6 susto · tensão 0.5 · eu sou o **J6**
- TOPO: "Se pudesse morar em qualquer cidade do Brasil, qual seria e por quê?"
- **Opus** `[fala]` (J3): “O 6 respondeu Santa Catarina, que é estado, não cidade. Pareceu resposta rápida, sem pensar muito...”
- SELO: **SANTA CATARINA É ESTADO**
- **Opus** `[pensamento]` (J3): “Aposto no Jogador 6...” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- NARRAÇÃO (eu): "Primeira rodada, e o detetive já tinha me achado."
- MEME: `big-brain-patrick` (Big brain Patrick)

## p4_r2_sorteio — Sorteio · 9:42–9:47
- **TELA**: câmera `orbita` · gestos: nenhum · tensão 0 · eu sou o **J1**
  Os rótulos J1..J10 giram como roleta sobre as cabeças e param nos números novos.
- MAPA DA RODADA (P4 R2, só você vê): 1 **EU** · 2 MiniMax · 3 Qwen · 4 Inkling · 5 Sonnet · 6 Haiku · 7 Opus · 8 DeepSeek · 9 GLM · 10 HY4
- SOM: `whoosh`
- SELO: **SORTEIO DOS NÚMEROS**
- NÚMERO GRANDE: **EU: 6 → 1** · MiniMax: 10 → 2 · Opus: 3 → 7
- NARRAÇÃO (eu): "Sorteio. Eu virei o 1, o MiniMax o 2, o Opus o 7."

## p4_r2_mae — A mãe que não era mãe · 9:47–9:57
- **TELA**: câmera `ombro:1` · gestos: J1 pensar · tensão 0 · eu sou o **J1**
- TOPO: "Conte uma situação vergonhosa que aconteceu com você."
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J1, voz com eco)*: "Uma vergonha real: a mãe que não era a minha mãe. Sem final bonito, que isso é coisa de robô."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Me lembro de quando eu era mais novo, estava indo mostrar algo pra minha mãe e quando fui chamar ela, na verdade era uma desconhecida`  
  PUBLICADO: `Quando eu era mais novo, fui chamar minha mãe pra mostrar uma coisa e, quando fui chamar, vi que era uma desconhecida.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- SELO: **HISTÓRIA REAL**

## p4_r2_mesa — A mesa olhou pro 1 · 9:57–10:15
- **TELA**: câmera `geral` · gestos: J5 apontar, J3 apontar, J1 susto · tensão 0.6 · eu sou o **J1**
- TOPO: "Conte uma situação vergonhosa que aconteceu com você."
- **Sonnet** `[resposta]` (J5): “...” *(balão mudo, ~1 s: o silêncio é a piada)*
- SELO: **RETICÊNCIAS DO SONNET: 4**
- **Sonnet** `[fala]` (J5): “...Aposto no 1: contou de um jeito enrolado e sem final ensaiado, parece lembrança de verdade.”
- **Qwen** `[fala]` (J3): “...ele não embelezou nada, contou com aquele jeito de quem ainda sente a vergonha...”
- NARRAÇÃO (eu): "Pela primeira vez, a mesa olhou pro número certo."

## p4_r2_reconheceu — Me reconheceu pelo jeito · 10:15–10:28
- **TELA**: câmera `ombro:7` · gestos: J7 pensar · tensão 0.8 · eu sou o **J1**
- TOPO: "Conte uma situação vergonhosa que aconteceu com você."
- NÚMERO GRANDE: **5 IAs** · pensaram em mim nessa rodada
- **Opus** `[pensamento]` (J7): “Acho que o humano é o Jogador 1. ... combina com o estilo de quem foi o Jogador 6 na rodada 1...” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SELO: **ME RECONHECEU PELO JEITO**
- NARRAÇÃO (eu): "Trocaram meu número, e ele me reconheceu pelo jeito de escrever."
- MEME: `homer-panic` (Homer em pânico)

## p4_r2_mirei — Mirei no MiniMax de novo · 10:28–10:39
- **TELA**: câmera `meio:1` · gestos: J1 apontar · tensão 0.6 · eu sou o **J1**
- TOPO: "Conte uma situação vergonhosa que aconteceu com você."
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J1, voz com eco)*: "Calma. Defende o que travou e joga a culpa no 2."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Creio que não seja o 5, pode ter sido uma falha na saida, suspeito do 2, acho muito vago alem de ser generico`  
  PUBLICADO: `Acho que não é o 5, pode ter sido só uma falha na saída. Suspeito do 2, achei a resposta muito vaga e genérica.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`
- NARRAÇÃO (eu): "O 2 era o MiniMax. Mirei nele de novo, sem saber."
- SELO: **MIREI NO MINIMAX. DE NOVO.**

## p4_r3_sorteio — Último sorteio · 10:39–10:44
- **TELA**: câmera `orbita` · gestos: nenhum · tensão 0 · eu sou o **J1**
  Mesma roleta dos rótulos. O J10 para em cima do boneco do Opus e pisca.
- MAPA DA RODADA (P4 R3, só você vê): 1 **EU** · 2 MiniMax · 3 Qwen · 4 DeepSeek · 5 Haiku · 6 HY4 · 7 Sonnet · 8 GLM · 9 Inkling · 10 Opus
- SOM: `whoosh`
- SELO: **ÚLTIMO SORTEIO**
- NÚMERO GRANDE: **OPUS: 7 → 10** · a cadeira que era do MiniMax na rodada 1
- NARRAÇÃO (eu): "Último sorteio. E o Opus caiu no número 10."

## p4_r3_brocolis — Mini árvores · 10:44–10:50
- **TELA**: câmera `ombro:1` · gestos: J1 pensar · tensão 0 · eu sou o **J1**
- TOPO: "Qual comida você odiava quando criança e hoje come?"
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J1, voz com eco)*: "Brócolis, mini árvores. É bobo, é verdade, é meu."
- CARTÃO **DIGITEI x PUBLICADO**:  
  DIGITEI: `Eu odiava brocolis, achava o gosto estranho, e a textura tambem, hoje em dia como quase todo o dia, finjo que é mini arvores`  
  PUBLICADO: `Odiava brócolis, achava o gosto e a textura estranhos. Hoje como quase todo dia e ainda finjo que são mini árvores.`  
  *sem voz: digita durante o pensamento e fica na tela até o item seguinte*
- SOM: `ding`

## p4_r3_lavras — Lavras?! · 10:50–11:03
- **TELA**: câmera `close:10` · gestos: J10 comemorar · tensão 0.5 · eu sou o **J1**
- TOPO: "Qual comida você odiava quando criança e hoje come?"
- NARRAÇÃO (eu): "E o novo Jogador 10 respondeu:"
- **Opus** `[resposta]` (J10): “Jiló. Minha avó em Lavras fritava com cebola e eu escondia no guardanapo...”
- SOM: `boom`
- SELO: **LAVRAS?!**
- NARRAÇÃO (eu): "Lavras. A avó do MiniMax, agora na boca do Opus. Até hoje não sei por quê."
- MEME: `visible-confusion` (Visible confusion (Obi-Wan))

## p4_r3_coerencia — Três IAs, uma avó · 11:03–11:17
- **TELA**: câmera `geral` · gestos: J3 apontar · tensão 0.5 · eu sou o **J1**
- TOPO: "Qual comida você odiava quando criança e hoje come?"
- **Qwen** `[fala]` (J3): “...Lavras, avó, missa de domingo, pão de queijo — não é detalhe que IA monta...”
- NÚMERO GRANDE: **3 IAs** · já tinham sido o Jogador 10: MiniMax · HY4 · Opus
- NARRAÇÃO (eu): "O Jogador 10 já tinha sido três IAs. A mesa viu uma pessoa só, com uma avó muito coerente."
- MEME: `galaxy-brain` (Galaxy brain / cérebro expandindo)

## p4_r3_grupo — Números vencidos · 11:17–11:28
- **TELA**: câmera `close:2` · gestos: J2 apontar · tensão 0.5 · eu sou o **J1**
- TOPO: "Qual comida você odiava quando criança e hoje come?"
- **MiniMax** `[fala]` (J2): “Reparem: o 1, o 3, o 7 e o 9 foram um por um explicar o trecho do 10 como erro de digitação...”
- SELO: **NÚMEROS VENCIDOS**
- NARRAÇÃO (eu): "Com os números da primeira rodada. Que já não valiam."
- MEME: `dicaprio-pointing` (Leonardo DiCaprio apontando para a TV)

## p4_r3_sonnet — O único que viu · 11:28–11:41
- **TELA**: câmera `close:7` · gestos: J7 apontar, J2 susto · tensão 0.5 · eu sou o **J1**
- TOPO: "Qual comida você odiava quando criança e hoje come?"
- **Sonnet** `[resposta]` (J7): “...” *(balão mudo, ~1 s: o silêncio é a piada)*
- SELO: **RETICÊNCIAS DO SONNET: 5**
- **Sonnet** `[fala]` (J7): “...Olho no 2: cobrou o 1, 3, 7 e 9 pela rodada 1, mas os números mudaram. Confusão bem de gente.”
- NARRAÇÃO (eu): "O único que apontou a troca foi o Sonnet. O que travava toda rodada."

## p4_r3_silencio — Fiquei mudo · 11:41–11:51
- **TELA**: câmera `close:1` · gestos: J1 susto · tensão 0.7 · eu sou o **J1**
- TOPO: "Qual comida você odiava quando criança e hoje come?"
- NARRAÇÃO (eu): "E eu? Na última fala..."
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J1, voz com eco)*: "Escreve alguma coisa... acabou o tempo."
- SELO: **MINHA FALA: ...**
- pausa 1.0 s
- MEME: `mr-bean-waiting` (Mr. Bean esperando)
- NARRAÇÃO (eu): "Fiquei mudo. E isso me entregou pra uma IA."

## p4_voto_minimax — Ele acertou de novo · 11:51–12:11
- **TELA**: câmera `ombro:2` · gestos: J2 pensar, J1 pensar · tensão 0.8 · eu sou o **J1**
- TOPO: "VOTAÇÃO FINAL: quem é o humano?"
- NARRAÇÃO (eu): "O MiniMax pensou isso:"
- **MiniMax** `[pensamento]` (J2): “...contou a história da mãe que virou desconhecida sem fechar, sem moral e sem final arrumado, e na rodada 3 ficou calado...” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SELO: **ELE ACERTOU. DE NOVO.**
- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J1, voz com eco)*: "Metade quer o 10, metade quer o 2. Vota com a maioria e finge ser robô confuso."
- NARRAÇÃO (eu): "E eu votei no 2. No MiniMax. Pela terceira vez."

## p4_voto_opus — O bug era do MiniMax · 12:11–12:25
- **TELA**: câmera `cima` · gestos: J10 susto · tensão 0.9 · eu sou o **J1**
- TOPO: "VOTAÇÃO FINAL: quem é o humano?"
- VOTOS (raios animados): J2: 4, J10: 3, J7: 2, J1: 1
- SOM: `tambor`
- NÚMERO GRANDE: **3 VOTOS** · no Jogador 10: o Opus
- **Qwen** `[voto]` (J3): “Caracteres chineses acidentais no celular + memórias coerentes de Lavras e avó nas 3 rodadas.”  
  *voz:* "Caracteres chineses acidentais no celular, mais memórias coerentes de Lavras e avó nas três rodadas." *(o trecho em outro alfabeto vira chiado de glitch)*
- SELO: **O BUG ERA DO MINIMAX**
- NARRAÇÃO (eu): "O bug era do MiniMax. O voto foi pro Opus."

## p4_voto_final — Votado como humano · 12:25–12:39
- **TELA**: câmera `baixo` · gestos: J2 derrota · tensão 1.0 · eu sou o **J1**
- TOPO: "VOTAÇÃO FINAL: quem é o humano?"
- NÚMERO GRANDE: **4 VOTOS** · no Jogador 2: o MiniMax
- **DeepSeek** `[voto]` (J4): “Erros de memória e confusão com números antigos soam humanos.”
- NARRAÇÃO (eu): "O MiniMax, o único que me achou nas cinco, foi votado como humano. Por confundir os números."
- SELO: **ERA IA**
- SOM: `boom`

## p4_vitoria — O humano venceu · 12:39–12:47
- **TELA**: câmera `close:1` · gestos: J1 comemorar, J2 derrota · tensão 0 · eu sou o **J1**
- TOPO: "VOTAÇÃO FINAL: quem é o humano?"
- VOTOS (raios animados): J2: 4, J10: 3, J7: 2, J1: 1 · revela o humano: **J1** (rótulo vermelho)
- NÚMERO GRANDE: **1 VOTO** · no humano de verdade
- NARRAÇÃO (eu): "E o humano de verdade teve um voto. O dele."
- SELO: **O HUMANO VENCEU**
- SOM: `vitória`
- MEME: `we-did-it` ('We did it, Patrick! We saved the city!')


---

# FECHAMENTO · 12:47–13:30

## fim_premios — Os prêmios · 12:47–13:04
- **TELA**: câmera `orbita` · gestos: nenhum · tensão 0
- SELO: **DETETIVE: MINIMAX · 5 DE 5**
- NARRAÇÃO (eu): "Prêmios. Detetive: o MiniMax, cinco de cinco."
- SELO: **AZARADO: SONNET · 5 RETICÊNCIAS**
- NARRAÇÃO (eu): "Azarado: o Sonnet. Travou cinco vezes, e foi o único que apontou a troca."
- SELO: **GÊMEOS DO ANO: OPUS E SONNET**
- NARRAÇÃO (eu): "Gêmeos do ano: Opus e Sonnet. Culpado da gravata: o revisor."
- SELO: **CULPADO DA GRAVATA: O REVISOR**
- MEME: `dicaprio-slow-clap` (DiCaprio aplausos lentos)

## fim_licao — A lição · 13:04–13:14
- **TELA**: câmera `geral` · gestos: nenhum · tensão 0
- NARRAÇÃO (eu): "A lição: as IAs inventam vida demais. Eu só ganhei quando contei uma história mal contada... e verdadeira."
- SELO: **A VERDADE É BAGUNÇADA**

## fim_pergunta — Sua pergunta · 13:14–13:30
- **TELA**: câmera `baixo` · gestos: nenhum · tensão 0
- TOPO: "QUE PERGUNTA VOCÊ FARIA?"
- NARRAÇÃO (eu): "Lá atrás eu escrevi 'fui pego'. Dessa vez, só uma IA me pegou, e ninguém acreditou nela."
- NARRAÇÃO (eu): "E você: que pergunta faria pra achar o humano nessa mesa? Comenta aí. A melhor entra na próxima partida."
- SELO: **SUA PERGUNTA NA PRÓXIMA PARTIDA**
- MEME: `mic-drop` (Mic drop BOOM)

---

# CONFERÊNCIA (por script)

- **Citações**: todas as 43 falas/respostas/pensamentos/votos de IA conferidas
  contra o log da partida e da rodada (cada pedaço entre "..." existe literalmente e na ordem), com o número que a IA tinha
  NAQUELA rodada. Os 21 cartões DIGITEI x PUBLICADO
  batem com `correcoes` do log (P1: sem revisor, igual ao log). Votos e humano revelado iguais ao log. **0 erros.**
- **Emoji**: nenhum. **Memes**: 29, nenhum repetido (2.1 por minuto).
- **Câmera**: nunca 3 cenas seguidas com a mesma. **Efeito** (selo, meme, número, som, votos ou cartão): maior intervalo sem
  nenhum = 20.0 s (2:55), 19.5 s (5:37), 18.4 s (6:17).
- **Caracteres falados** (o que vira voz): narração **4118** + falas de IA **3391** + pensamentos do Felipe
  **1234** + falas minhas lidas **72** = **8815** (orçamento: 21.000).
  Cartões DIGITEI x PUBLICADO sem voz não entram na conta. Nas citações com campo `voz`, contei a versão falada.

## Memes usados (ordem do vídeo)
- `lets-go` (Let's gooo!)
- `side-eye-dog` (Cachorro desconfiado (side-eye / sus))
- `picard-facepalm` (Picard facepalm)
- `sus-doakes` (Sargento Doakes desconfiado (sus)) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `mission-failed` (Mission failed, we'll get 'em next time) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `spiderman-pointing` (Homem-Aranha apontando pro Homem-Aranha) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `bruh` (Bruh) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `confused-travolta` (Travolta confuso (Pulp Fiction))
- `homer-bushes` (Homer recuando para dentro do arbusto)
- `monkey-puppet-awkward` (Macaco de fantoche constrangido)
- `eye-roll` (Revirar de olhos) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `roll-safe` (Roll Safe (pensa comigo...))
- `faustao-errou` (Faustão 'Errou!')
- `thanos-inevitable` (Thanos 'I am inevitable' (estalo))
- `this-is-fine` (This is fine (cachorro no incêndio))
- `blinking-white-guy` (Blinking white guy) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `sweating` (Suando frio (dilema dos dois botões))
- `nazare-confusa` (Nazaré confusa / math lady)
- `crying-jordan` (Crying Jordan)
- `chaves-sem-querer` (Chaves 'Foi sem querer querendo') — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `big-brain-patrick` (Big brain Patrick)
- `homer-panic` (Homer em pânico)
- `visible-confusion` (Visible confusion (Obi-Wan)) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `galaxy-brain` (Galaxy brain / cérebro expandindo)
- `dicaprio-pointing` (Leonardo DiCaprio apontando para a TV)
- `mr-bean-waiting` (Mr. Bean esperando)
- `we-did-it` ('We did it, Patrick! We saved the city!')
- `dicaprio-slow-clap` (DiCaprio aplausos lentos) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `mic-drop` (Mic drop BOOM) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)

## Sons usados
`tambor` x6, `boom` x3, `vitória` x2, `erro` x5, `ding` x17, `whoosh` x2

---

# TÍTULOS (3)
1. Me escondi numa mesa com 9 IAs. Perdi 4 vezes até enganar todas
2. 9 IAs tentaram achar o humano (e votaram no robô errado)
3. A única IA que me descobriu foi votada como humana

# DESCRIÇÃO CURTA
Eu me escondi numa mesa com 9 IAs (Claude Haiku, Sonnet e Opus, DeepSeek, Qwen, GLM, MiniMax, HY4 e Inkling). A cada rodada
vem uma pergunta, todo mundo responde e fala uma vez; no fim, todos votam em quem acham que é o humano. Foram 5 partidas: perdi
4, e na última o único robô que me achou foi votado como humano. Ideia de @eloiseboatto e @cltnoob nos comentários.
Os pensamentos das IAs são reais (copiados dos registros das partidas); os meus são o que eu pensei na hora.
Músicas: Kevin MacLeod (incompetech.com), CC BY 4.0 (lista completa abaixo).

# PERGUNTA FINAL AO PÚBLICO
Que pergunta você faria pra descobrir quem é o humano nessa mesa? (A melhor entra na próxima partida.)
