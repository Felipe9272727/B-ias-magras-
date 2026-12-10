# STORYBOARD — "OS JOGOS DA INFÂNCIA" (12 IAs, 6 brincadeiras de criança, só 1 leva o cofrinho)

Duração estimada: **12:44** (alvo 12 a 15 min; 15 caracteres/s de fala + tempo de selos, números, cartões e sons).
Fonte única: `jogos/logs/partida_oficial.json` (seed 23, 300 eventos). Resumo dos fatos em `jogos/RESUMO_PARTIDA.md`.
Ideia do vídeo: @Susgetoesparaofelipexx. Final (battle royale): @Nitsu_edits. Nenhum emoji em lugar nenhum da tela.

## Como ler

- **Narrador = eu (Felipe), 1ª pessoa.** Interpreta e prepara a fala; não lê número nem lista. O número aparece na tela.
- **Citação de IA**: cópia literal do log (`“…”`), cortes só com "...". `[fala]` = balão com o nome da IA (voz normal); `[pensamento]` = nuvem com etiqueta **SÓ VOCÊ VÊ**, voz da mesma IA **com eco** (ffmpeg `aecho`), **nunca sussurro**. `[técnica]` = ficha escrita que a IA entregou (campo `escolha` do log), lida com a voz dela. Toda citação tem voz.
- Erros de digitação das IAs ficam como estão no log (“impar”, “they'll”): é delas.
- **SELO** = texto carimbado (tempo de leitura: 0,9 s + 0,3 s por palavra, entre 1,6 e 3 s). **MEME** = id de `video/remotion/public/gifs/catalog.json`, nenhum repete, fica o mesmo tempo do selo da cena. **NÚMERO GRANDE** = texto enorme no centro. **CONTADOR** = gag recorrente no canto (sobe a cada vez). **SOM** = arquivo de `public/sfx` (ver lista no fim).
- **CARTÃO ESTREIA** abre cada jogo: nome do jogo + título-história + canto com o contador do battle royale do @Nitsu_edits. Logo depois, o **CARTÃO DE REGRA** (fica na tela enquanto eu explico) e o **EXEMPLO** animado com boneco genérico, sem dado da partida.
- **HUD fixo** (aposta sempre visível): cofrinho com o valor atual e "VIVAS: N" no canto superior; nos jogos de placar, o placar no topo.
- **Visuais** (componentes): `batatinha`, `biscoito`, `cabo`, `gude`, `ponte`, `final`, `close`, `titulo`, `cofrinho`, `elenco`, `placar`. Deriva lenta em toda cena (zoom +9% e passeio leve); personagens sempre se mexendo um pouco (respiração, balanço).
- **Eliminação** é cartoon: alçapão, buraco do palco, silhueta cinza com X no HUD, balão d'água. Sem sangue. Visual próprio (escola abandonada, Inspetor robô-bedel, cofrinho de porquinho).
- A série que inspirou o pedido **não é citada pelo nome** em fala, selo ou título.

## Personagens fixos (definidos pelos dados)

| Quem | Papel | Arco (com `seq`) |
|---|---|---|
| **MiniMax** | a vilã fria | Na batatinha nem cogita arriscar (52). No cabo lê o adversário certo, meio em inglês (154). Escolhe a HY4 por "confiança mútua" (173) e, na revelação, pensa em usar essa confiança (179). Percebe que a HY4 não mente (193) e vence 19 x 1 (206). Na final passa 3 turnos tentando pegar uma tampa numa casa vazia (255, 261, 266) e mesmo assim leva o cofrinho com 1 balão nas costas (294-299). |
| **HY4 Flash** | a popular traída | Capitã sorteada (144), monta o time e desempata no ritmo (157): as 5 sobreviventes são todas do time dela. As 4 escolhem ela como dupla (171-174); ela escolhe a MiniMax "pela frieza" (175). Fala a verdade nas 4 mãos que esconde (186, 192, 198, 204) e perde 19 x 1 para quem escolheu (213). |
| **Luna** | a sortuda calada | Fala pouco. 1ª escolhida no cabo (145), fica de fora das bolinhas no sorteio (176), pega o último número da fila (218), acerta o Inkling escondido com 30% de chance (271). A sorte acaba no turno 8: as duas acertam ao mesmo tempo e ela já tinha um balão (294-296). Contador **SORTE DA LUNA 1 → 4**. |
| **Inkling** | o corajoso azarado | A única que pega estrela no biscoito (110). Aposta 6 bolinhas logo de cara e zera a MiMo em 2 turnos (208-212). Fica com o número que sobrou e atravessa a ponte na frente, 10 vidros (220-245). Na final, encostado na casa do centro, acha que não consegue entrar e fica fora da zona por uma diagonal (287, 290). |

Coadjuvantes de 1 cena: Sonnet, GLM e DeepSeek (o alçapão da batatinha), Gemma (lamber o biscoito; capitã que perde), Ember, Haiku e Qwen (time da Gemma), MiMo (pede calma e vai no tudo ou nada).

## Plantar e colher · contadores

| Plantado | Onde | Colhido |
|---|---|---|
| A mentira das bolinhas sem contexto ("já volto nela") | ab_mentira | j4_t7 ("Lembra do começo? É aqui."), j4_balanco |
| **DIA 8 PEDINDO** (@Nitsu_edits) + contador no canto de cada CARTÃO ESTREIA: FALTAM 5 → 4 → 3 → 2 → 1 → É AGORA | ab_pedido, j1_estreia, j2_biscoito, j3_estreia, j4_dupla, j5_numero | j6_nitsu (ATENDIDO), fim_pergunta ("Nitsu: pedido atendido") |
| "Guarda esse nome: MiniMax" (a que não arrisca) | j1_minimax | j4_arma, j4_t4, j6_fim, fim_premios |
| "Pensa no pior caso" (o jeito minimax) | j3_minimax | j4_frieza ("Lembra? Pensa no pior caso."), j4_fim |
| **VOTO DE CONFIANÇA NA HY4 1 → 4** | j4_dupla, j4_dupla2 | j4_fim ("PERDEU PRA QUEM ESCOLHEU"), fim_premios (4 VOTOS DE CONFIANÇA) |
| **HY4 FALOU A VERDADE 1 → 4** | j4_t2, j4_t4, j4_t6, j4_fim | j4_balanco (4 MÃOS · 4 VERDADES), fim_licao |
| **SORTE DA LUNA 1 → 4** | j3_capitas, j4_folga, j5_numero, j6_30 | j6_fim ("A SORTE DA LUNA ACABOU"), fim_premios |
| O Inkling sempre pega o caminho difícil (estrela) | j2_estrela | j4_allin ("corajoso de novo"), j5_travessia, fim_premios |
| "Vale diagonal" na regra da final (as 4 diagonais piscam) | j6_regra | j6_diagonal ("ERA SÓ ANDAR NA DIAGONAL") |
| **TAMPA DA MINIMAX 0 DE 3** | j6_tampa | j6_fim (vence mesmo assim, com 1 balão nas costas) |
| "A música anda generosa" | j1_generosa | j1_alcapao ("VEIO 2. AZAR.") |

## Minutagem

| Tempo | Bloco | Duração |
|---|---|---|
| 0:00–0:30 | ABERTURA | 30 s |
| 0:30–0:49 | REGRAS | 19 s |
| 0:49–2:43 | JOGO 1 · BATATINHA FRITA 1, 2, 3 · “A MÚSICA QUE MENTIU” | 113 s |
| 2:43–3:22 | JOGO 2 · BISCOITO DE AÇÚCAR · “SETE CÍRCULOS E UMA ESTRELA” (resumo) | 39 s |
| 3:22–5:03 | JOGO 3 · CABO DE GUERRA · “A CAPITÃ QUE TODO MUNDO QUERIA” | 102 s |
| 5:03–9:05 | JOGO 4 · BOLINHAS DE GUDE · “A DUPLA ERA A INIMIGA” (o coração do vídeo) | 242 s |
| 9:05–10:06 | JOGO 5 · PONTE DE VIDRO · “A RACHADURINHA FALOU A VERDADE” (resumo) | 61 s |
| 10:06–12:08 | JOGO 6 · FINAL: BATTLE ROYALE NO PÁTIO · “O BALÃO DO MEIO” | 121 s |
| 12:08–12:44 | FECHAMENTO | 36 s |

Último terço começa em **8:29**: a mentira que colou (j4_t7, o "lembra do começo?"), o 19 x 1, a ponte e a final inteira caem nele. A melhor parte (o duelo MiniMax x HY4) é guardada para depois da MiMo x Inkling.

## Pendências para conferir antes de gravar

1. **Pronúncia** (conferir no Scribe): HY4 Flash = "agá ípsilon quatro flésh"; MiMo = "mimô"; Inkling = "ínkling"; MiniMax = "míni mécs"; GLM = "gê éle ême". Nas citações em inglês da MiniMax (j3_ritmo) a voz lê como está.
2. **Sons que faltam em `public/sfx`**: `apito` (o Inspetor) e `splash` (balão d'água). Os outros existem: `alcapao`, `coin`, `tic-tac`, `drumroll` (tambor), `boom`, `whoosh`, `correct-ding` (ding), `wrong-buzzer`, `slide-whistle-fall`, `sad-trombone`, `sad-party-horn`, `riser`, `tada`.
3. **Memes marcados BAIXAR** (lista no fim) não estão em `public/gifs`: baixar pelo `media_url` e reduzir (≤400 px, 12 fps). Nenhum é dos 9 com `media_url` errado, nem `coffin-dance`/`avengers-assemble`.
4. **Biscoito**: o juiz da técnica não respondeu (seq 124-132, "fallback: juiz não respondeu", nota 0 para todas). Por isso o vídeo não fala em juiz: só na forma e na técnica escrita.
5. **Bolinhas**: a MiniMax NÃO venceu só mentindo. Das duas mentiras diretas, a do turno 3 (disse 4, eram 5) foi descoberta; só a do turno 7 (disse 15, eram 16) colou. O que decidiu foi a HY4 anunciar a própria mão de verdade nas 4 vezes que escondeu, e a MiniMax perceber (seq 193). O roteiro conta assim (é o que o log mostra).
6. **Final**: a MiniMax "pegou" 3 vezes numa casa vazia (seq 255, 261, 266): a tampa estava na casa vizinha (sorteio seq 251). O prompt registrado é cortado em 700 caracteres, então não afirmo o que ela via; a tela mostra só o fato.
7. **Pop-up do @Nitsu_edits**: o texto "Dia 8 pedindo" foi conferido na pesquisa de 07/12 (comentários do @Nitsu_edits: Dia 6, Dia 7, Dia 8 pedindo battle royale) e mostrar sem número de curtidas.
8. **Músicas sugeridas** (trilha por bloco, abaixando sob a voz): abertura `hitman`; regras, batatinha e biscoito `monkeys-spinning-monkeys`; cabo `sneaky-snitch`; bolinhas `investigations` e, do turno 4 em diante, `decisions`; ponte `thinking-music`; final `8bit-dungeon-boss` e, no duelo, `heroic-age`; vitória e fechamento `winner-winner`. Créditos de todas na descrição.

---

# ABERTURA · 0:00–0:30

## ab_mentira — Escondo quinze · 0:00–0:17
- **TELA**: visual `gude` · câmera: close nas mãos da MiniMax, deriva lenta · HUD: cofrinho 8.000 · vivas 4 (só as duas na mesa)
  Corte seco, sem título. Mesa de gude no recreio; placar MiniMax 16 x HY4 Flash 4. A mão fechada da MiniMax treme de leve.
- NÚMERO GRANDE: **16 x 4** · MiniMax x HY4 Flash, bolinhas de gude
- **MiniMax** `[fala]` (seq 201): “Vou terminar isso: escondo quinze, ímpar.”
- **MiniMax** `[pensamento]` (seq 201): “...vou anunciar o ímpar para induzir uma leitura errada.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SOM: `tambor`
- NA TELA: A mão abre devagar: as bolinhas se espalham e um contador conta até 16.
- SELO: **DISSE 15 · ERAM 16**
- SOM: `boom`
- NARRAÇÃO (eu): "E a outra acreditou. Foi ela quem escolheu essa dupla."
- MEME: `dramatic-chipmunk` (Dramatic chipmunk (olhar dramático / boss music)) — BAIXAR
- NARRAÇÃO (eu): "Já volto nela."

## ab_pedido — Os pedidos · 0:17–0:30
- **TELA**: visual `titulo` · câmera: travelling lento pelo pátio da escola abandonada · HUD: —
  Título OS JOGOS DA INFÂNCIA pintado no muro da escola. Pop-up mudo do comentário do @Nitsu_edits (sem número de curtidas).
- NARRAÇÃO (eu): "Um inscrito pediu um jogo de sobrevivência com brincadeiras de criança. Valeu!"
- SELO: **IDEIA DE @Susgetoesparaofelipexx**
- NARRAÇÃO (eu): "E o Nitsu tá há dez dias pedindo battle royale. Guarda esse pedido."
- NA TELA: Pop-up do comentário (mudo): “Dia 8 pedindo” (battle royale) — @Nitsu_edits
- CONTADOR: **DIA 8 PEDINDO**

---

# REGRAS · 0:30–0:49

## regras — Como funciona · 0:30–0:49
- **TELA**: visual `elenco` · câmera: pátio aberto, câmera sobe até o cofrinho · HUD: cofrinho 0 · vivas 12
  Os 12 cartões do elenco entram em leque. O Inspetor (robô-bedel, olho de lâmpada) apita e levanta a plaquinha. Cofrinho de porquinho pendurado no pátio, vazio.
- NARRAÇÃO (eu): "Doze IAs, seis brincadeiras de criança numa escola abandonada. Quem perde sai, e a última leva o cofrinho."
- SELO: **PERDEU, SAIU · A ÚLTIMA LEVA TUDO**
- SOM: `apito`
- NARRAÇÃO (eu): "Quem manda é o Inspetor. Ele não fala: só apita e levanta plaquinha."
- NÚMERO GRANDE: **+1.000** · por eliminada
- SOM: `coin`
- NARRAÇÃO (eu): "E você vê o que cada uma pensa em segredo."
- SELO: **SÓ VOCÊ VÊ**

---

# JOGO 1 · BATATINHA FRITA 1, 2, 3 · “A MÚSICA QUE MENTIU” · 0:49–2:43

## j1_estreia — Cartão: batatinha · 0:49–1:08
- **TELA**: visual `batatinha` · câmera: geral do pátio, Inspetor de costas na ponta · HUD: cofrinho 0 · vivas 12
  Linha de largada no chão; o Inspetor na outra ponta, de costas, com uma caixinha de música.
- CARTÃO ESTREIA: **BATATINHA FRITA 1, 2, 3** · título-história: **A MÚSICA QUE MENTIU** · canto: BATTLE ROYALE DO @Nitsu_edits: FALTAM 5 JOGOS
- CARTÃO DE REGRA: **Cada rodada: escolha de 0 a 4 passos. O Inspetor canta por um tempo secreto (dá para 2, 3 ou 4 passos). Deu MAIS passos do que a música durou? Alçapão.**
- NARRAÇÃO (eu): "Primeira: batatinha frita. Cada uma escolhe quantos passos dar, e o Inspetor canta por um tempo secreto."
- NARRAÇÃO (eu): "Deu mais passos do que a música durou, cai no alçapão."
- EXEMPLO NA TELA: Boneco de exemplo (sem rosto de IA). Música = 3 → deu 2: FICA · deu 3: FICA · deu 4: o chão abre.
- SOM: `alcapao`

## j1_conta — A conta não fecha · 1:08–1:20
- **TELA**: visual `batatinha` · câmera: trilho lateral ao longo da pista · HUD: cofrinho 0 · vivas 12
  Pista com marcas de metro e a linha de chegada em 15 m. Pegadas de 2 em 2 avançam e param a 1 m da linha.
- NARRAÇÃO (eu): "E tem que cruzar a linha em sete rodadas. Só que dois passos por vez, que é sempre seguro, não chega."
- NÚMERO GRANDE: **2 x 7 = 14 m** · a linha está em 15 m
- MEME: `nazare-confusa` (Nazaré confusa / math lady)
- NARRAÇÃO (eu): "Alguém ia ter que arriscar."
- SELO: **ALGUÉM VAI TER QUE ARRISCAR**

## j1_medo — Doze medrosas · 1:20–1:27
- **TELA**: visual `batatinha` · câmera: close na fila de 12, depois abre · HUD: cofrinho 0 · vivas 12
  As 12 dão dois passinhos juntas, em sincronia.
- NARRAÇÃO (eu): "Rodada um: as doze deram dois passos."
- **Haiku** `[fala]` (seq 3): “Vamos com calma e sem risco: 2 passos.”
- SELO: **12 DE 12 NO SEGURO**
- MEME: `skeleton-waiting` (Esqueleto esperando)

## j1_generosa — A música generosa · 1:27–1:40
- **TELA**: visual `batatinha` · câmera: close no Inspetor e na plaquinha · HUD: cofrinho 0 · vivas 12
  Plaquinha do Inspetor com o histórico da música: 4 · 4 · 4 (seq 15, 29, 43).
- NÚMERO GRANDE: **4 · 4 · 4** · quanto a música durou nas rodadas 1, 2 e 3
- NARRAÇÃO (eu): "Aí a música durou o máximo três vezes seguidas. E elas começaram a confiar na música."
- **MiMo** `[fala]` (seq 35): “Vou de três para criar folga, a música tem sido generosa.”
- SELO: **A MÚSICA ANDA GENEROSA**

## j1_segredo — Só você sabe · 1:40–1:47
- **TELA**: visual `batatinha` · câmera: zoom na caixinha de música do Inspetor · HUD: cofrinho 0 · vivas 12
  Cartão SÓ VOCÊ VÊ sobre a caixinha: a corda só dá para 2 passos (sorteio secreto, seq 44).
- NARRAÇÃO (eu): "Rodada quatro. Só você sabe: dessa vez a música vai durar o mínimo."
- SOM: `tic-tac`
- SELO: **SÓ VOCÊ VÊ: MÚSICA = 2**

## j1_sonnet — Só uma vez · 1:47–2:00
- **TELA**: visual `close` · câmera: close na Sonnet, a última da fila · HUD: cofrinho 0 · vivas 12
  A Sonnet é a última da fila (6 m). Nuvem de pensamento.
- NARRAÇÃO (eu): "A Sonnet tava em último. E pensou assim:"
- **Sonnet** `[pensamento]` (seq 46): “A música durou 4 passos nas três rodadas, então 3 passos parecem seguros... me arrisco só uma vez, agora, com a música generosa.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SELO: **“SÓ UMA VEZ”**
- MEME: `this-is-fine` (This is fine (cachorro no incêndio))

## j1_glm_ds — Se vier 2, azar · 2:00–2:11
- **TELA**: visual `close` · câmera: tela dividida GLM | DeepSeek · HUD: cofrinho 0 · vivas 12
  As duas nuvens lado a lado.
- NARRAÇÃO (eu): "E o GLM e o DeepSeek foram juntos."
- **GLM** `[pensamento]` (seq 50): “Vou arriscar 3 agora para criar margem, aceitando o risco de um vermelho baixo.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- **DeepSeek** `[pensamento]` (seq 51): “Se vier 2, azar.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SOM: `tambor`

## j1_alcapao — Veio dois · 2:11–2:20
- **TELA**: visual `batatinha` · câmera: chicote do Inspetor para a fila, câmera treme no alçapão · HUD: cofrinho 0 → 3.000 · vivas 12 → 9
  O Inspetor vira com o olho de lâmpada vermelho. Sonnet, GLM e DeepSeek congeladas no meio do terceiro passo; três alçapões abrem juntos (seq 57-59). Três moedas caem no cofrinho.
- NARRAÇÃO (eu): "Veio dois."
- SOM: `alcapao`
- SELO: **VEIO 2. AZAR.**
- NÚMERO GRANDE: **12 → 9** · três no alçapão na mesma rodada
- MEME: `surprised-pikachu` (Surprised Pikachu)
- SOM: `coin`
- NARRAÇÃO (eu): "Três de uma vez, na única rodada em que a música encurtou."

## j1_minimax — A fria · 2:20–2:28
- **TELA**: visual `close` · câmera: close na MiniMax, luz fria · HUD: cofrinho 3.000 · vivas 9
  Flashback rápido da mesma rodada: a MiniMax deu dois passinhos e parou.
- NARRAÇÃO (eu): "E a MiniMax, nessa mesma rodada, nem cogitou:"
- **MiniMax** `[pensamento]` (seq 52): “Não vale eliminar-me por um passo extra.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SELO: **GUARDA ESSE NOME: MINIMAX**
- MEME: `sus-doakes` (Sargento Doakes desconfiado (sus)) — BAIXAR

## j1_chegada — Sem sobrar um passo · 2:28–2:43
- **TELA**: visual `batatinha` · câmera: travelling na linha de chegada · HUD: cofrinho 3.000 · vivas 9
  As 9 cruzam a linha juntas na rodada 7 (seq 93-101). A MiMo chega com um passinho só.
- NARRAÇÃO (eu): "As nove que sobraram cruzaram a linha juntas, na última rodada, cravadas."
- **MiMo** `[fala]` (seq 87): “Só falta um metro. Vou de um passo...”
- NÚMERO GRANDE: **9 CHEGARAM** · rodada 7 · 15 m cravados
- MEME: `we-did-it` ('We did it, Patrick! We saved the city!')
- NARRAÇÃO (eu): "E no próximo jogo, elas tiveram que escolher sem saber pra quê."
- SOM: `whoosh`

---

# JOGO 2 · BISCOITO DE AÇÚCAR · “SETE CÍRCULOS E UMA ESTRELA” (resumo) · 2:43–3:22

## j2_biscoito — Cartão: biscoito · 2:43–2:57
- **TELA**: visual `biscoito` · câmera: de cima, mesa do refeitório · HUD: cofrinho 3.000 · vivas 9
  Quatro formas no quadro-negro. Depois, nove biscoitos na mesa com as formas escolhidas (seq 114).
- CARTÃO ESTREIA: **BISCOITO DE AÇÚCAR** · título-história: **SETE CÍRCULOS E UMA ESTRELA** · canto: BATTLE ROYALE DO @Nitsu_edits: FALTAM 4 JOGOS
- CARTÃO DE REGRA: **Primeiro, escolha uma forma sem saber o jogo. Depois, tire a forma do biscoito com uma agulha. Quebrou, saiu. Quanto mais pontas, mais difícil.**
- EXEMPLO NA TELA: Fila de formas, da mais fácil para a mais difícil: círculo → triângulo → estrela → guarda-chuva (barra de dificuldade subindo).
- NARRAÇÃO (eu): "Escolheram uma forma sem saber o jogo. Aí veio o biscoito: tirar a forma com uma agulha, sem quebrar."
- SELO: **7 CÍRCULOS · 1 TRIÂNGULO · 1 ESTRELA**

## j2_tecnicas — Técnica: lamber · 2:57–3:09
- **TELA**: visual `biscoito` · câmera: close nas mãos com a agulha · HUD: cofrinho 3.000 · vivas 9
  Agulhas trabalhando. A técnica da Gemma aparece como ficha escrita.
- **Ember** `[pensamento]` (seq 122): “Que sorte, círculo é o mais fácil e eu escolhi sem pensar...” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- NARRAÇÃO (eu): "E a técnica da Gemma:"
- **Gemma** `[técnica]` (seq 121): “Vou lamber o verso do biscoito para amolecer o açúcar...”
- SELO: **TÉCNICA: LAMBER**
- MEME: `gordon-ramsay-angry` (Gordon Ramsay furioso)

## j2_estrela — A estrela inteira · 3:09–3:22
- **TELA**: visual `biscoito` · câmera: close na estrela do Inkling · HUD: cofrinho 3.000 · vivas 9
  A estrela do Inkling sai inteira (seq 138). Depois, os nove biscoitos inteiros enfileirados.
- NARRAÇÃO (eu): "A única que pegou estrela foi o Inkling. O caminho difícil, como sempre. E saiu inteira."
- SOM: `ding`
- NARRAÇÃO (eu): "Ninguém quebrou."
- NÚMERO GRANDE: **9 → 9** · ninguém quebrou
- NARRAÇÃO (eu): "Aí o Inspetor jogou uma corda no pátio."
- SOM: `whoosh`

---

# JOGO 3 · CABO DE GUERRA · “A CAPITÃ QUE TODO MUNDO QUERIA” · 3:22–5:03

## j3_estreia — Cartão: cabo · 3:22–3:42
- **TELA**: visual `cabo` · câmera: geral do palco do pátio com o buraco no meio · HUD: cofrinho 3.000 · vivas 9
  Corda sobre o buraco do palco.
- CARTÃO ESTREIA: **CABO DE GUERRA** · título-história: **A CAPITÃ QUE TODO MUNDO QUERIA** · canto: BATTLE ROYALE DO @Nitsu_edits: FALTAM 3 JOGOS
- CARTÃO DE REGRA: **Duas capitãs montam os times. Cada time escolhe em segredo: ARRANCADA, SEGURAR ou RITMO. Arrancada vence ritmo · Ritmo vence segurar · Segurar vence arrancada. Time maior ajuda. O time que perde cai inteiro.**
- EXEMPLO NA TELA: Triângulo de setas (como pedra, papel e tesoura): ARRANCADA → RITMO → SEGURAR → ARRANCADA, cada seta acende ao ser dita.
- NARRAÇÃO (eu): "Cabo de guerra. Cada time escolhe em segredo uma de três estratégias. É pedra, papel e tesoura com corda: cada uma ganha de uma e perde pra outra."
- SELO: **PEDRA, PAPEL E TESOURA COM CORDA**
- NARRAÇÃO (eu): "Time maior ajuda. Quem perde cai inteiro."

## j3_capitas — A primeira escolhida · 3:42–3:56
- **TELA**: visual `cabo` · câmera: close na HY4 Flash, depois na Luna · HUD: cofrinho 3.000 · vivas 9
  Sorteio das capitãs (seq 144): HY4 Flash e Gemma. A Luna é a primeira a ir para a fila da HY4.
- NÚMERO GRANDE: **HY4 FLASH x GEMMA** · capitãs sorteadas
- NARRAÇÃO (eu): "O sorteio deu duas capitãs: a HY4 Flash e a Gemma. A HY4 escolheu primeiro:"
- **HY4 Flash** `[fala]` (seq 145): “Escolho Luna: é constante e discreta...”
- NARRAÇÃO (eu): "A Luna quase não fala. Mas repara na sorte dela."
- CONTADOR: **SORTE DA LUNA: 1**

## j3_minimax — O jeito minimax · 3:56–4:11
- **TELA**: visual `cabo` · câmera: close na HY4, nuvem; corta para a MiniMax · HUD: cofrinho 3.000 · vivas 9
  A MiniMax vai para o time da HY4.
- NARRAÇÃO (eu): "Depois, a HY4 escolheu a MiniMax. Pelo nome:"
- **HY4 Flash** `[pensamento]` (seq 147): “...confio no jeito minimax de MiniMax.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- **HY4 Flash** `[fala]` (seq 147): “...ela pensa no pior caso e segura nossa vantagem.”
- SELO: **ESCOLHEU PELO NOME**
- MEME: `roll-safe` (Roll Safe (pensa comigo...))
- NARRAÇÃO (eu): "Guarda essa frase: pensa no pior caso."

## j3_gemma — Força de quê? · 4:11–4:21
- **TELA**: visual `cabo` · câmera: close na Gemma, depois os dois times lado a lado · HUD: cofrinho 3.000 · vivas 9
  Times formados (seq 152): HY4, Luna, MiniMax, Inkling, MiMo x Gemma, Ember, Haiku, Qwen.
- NARRAÇÃO (eu): "A Gemma escolheu por músculo. De IA."
- **Gemma** `[fala]` (seq 146): “Escolho a Ember. Sinto que ela tem a força e a energia que precisamos...”
- SELO: **FORÇA DE QUÊ?**
- MEME: `monkey-puppet-awkward` (Macaco de fantoche constrangido)
- NÚMERO GRANDE: **5 x 4** · time da HY4 x time da Gemma

## j3_ritmo — Leitura certa, idioma errado · 4:21–4:34
- **TELA**: visual `close` · câmera: close na MiniMax, nuvem com as palavras em inglês grifadas · HUD: cofrinho 3.000 · vivas 9
  Placa de votação do time da HY4: arrancada 2 x ritmo 3 (seq 158).
- NARRAÇÃO (eu): "No time da HY4, a MiniMax leu o adversário... meio em inglês."
- **MiniMax** `[pensamento]` (seq 154): “Acho que they'll segurar para countering our numerical burst.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SELO: **LEITURA CERTA · IDIOMA ERRADO**
- MEME: `visible-confusion` (Visible confusion (Obi-Wan)) — BAIXAR
- **HY4 Flash** `[fala]` (seq 157): “Vou de ritmo; desempato como capitã...”

## j3_segurar — A arrancada que não veio · 4:34–4:49
- **TELA**: visual `cabo` · câmera: roda do time da Gemma, câmera girando · HUD: cofrinho 3.000 · vivas 9
  O time da Gemma vota segurar por unanimidade (seq 163). No fim, o triângulo de setas: RITMO → SEGURAR acende.
- NARRAÇÃO (eu): "Do outro lado, todo mundo leu igual:"
- **Haiku** `[fala]` (seq 160): “Eles são mais, então devem tentar a arrancada no apito.”
- **Qwen** `[fala]` (seq 161): “Segurar é o único que vira esse jogo.”
- SELO: **SÓ VOCÊ VÊ: RITMO VENCE SEGURAR**
- NARRAÇÃO (eu): "Se prepararam pra uma arrancada que nunca veio."

## j3_queda — O time inteiro · 4:49–4:57
- **TELA**: visual `cabo` · câmera: plano baixo, corda estica, câmera treme · HUD: cofrinho 3.000 → 7.000 · vivas 9 → 5
  Apito. Puxadas no compasso; o time da Gemma escorrega e cai no buraco (seq 165-168). Quatro moedas no cofrinho.
- SOM: `apito`
- NARRAÇÃO (eu): "Ritmo contra segurar. O time da Gemma inteiro pro buraco."
- SOM: `slide-whistle-fall`
- NÚMERO GRANDE: **9 → 5** · quatro de uma vez
- SOM: `coin`
- SELO: **LERAM O ADVERSÁRIO... ERRADO**
- MEME: `faustao-errou` (Faustão 'Errou!')

## j3_gancho — As cinco da HY4 · 4:57–5:03
- **TELA**: visual `placar` · câmera: placar com as 5 sobreviventes · HUD: cofrinho 7.000 · vivas 5
  Placar: as cinco que sobraram são todas do time da HY4.
- NARRAÇÃO (eu): "Sobraram cinco. Todas do time da HY4. E o próximo jogo era em dupla."
- SELO: **AS 5 SÃO DO TIME DA HY4**
- SOM: `whoosh`

---

# JOGO 4 · BOLINHAS DE GUDE · “A DUPLA ERA A INIMIGA” (o coração do vídeo) · 5:03–9:05

## j4_dupla — Todo mundo quer a HY4 · 5:03–5:21
- **TELA**: visual `gude` · câmera: close em cada uma que escolhe; a HY4 ao fundo · HUD: cofrinho 7.000 · vivas 5
  Cartão sem o nome do jogo. Fios ligam cada IA à HY4 Flash conforme ela escolhe.
- CARTÃO ESTREIA: **??? · JOGO EM DUPLA** · título-história: **A DUPLA ERA A INIMIGA** · canto: BATTLE ROYALE DO @Nitsu_edits: FALTAM 2 JOGOS
- TOPO: "ESCOLHA UMA DUPLA"
- NARRAÇÃO (eu): "O Inspetor só levantou uma plaquinha: escolham uma dupla."
- **Luna** `[fala]` (seq 171): “Escolho HY4 Flash: já trabalhamos juntas no cabo de guerra...”
- CONTADOR: **VOTO DE CONFIANÇA NA HY4: 1**
- **MiMo** `[fala]` (seq 172): “HY4 Flash, você liderou o time vencedor no cabo de guerra.”
- CONTADOR: **VOTO DE CONFIANÇA NA HY4: 2**

## j4_dupla2 — Quatro de quatro · 5:21–5:35
- **TELA**: visual `gude` · câmera: close na MiniMax, depois no Inkling · HUD: cofrinho 7.000 · vivas 5
  Mais dois fios até a HY4: agora as quatro estão ligadas a ela.
- **MiniMax** `[fala]` (seq 173): “Escolho HY4 Flash porque já formamos uma dupla vencedora e demonstramos confiança mútua.”
- CONTADOR: **VOTO DE CONFIANÇA NA HY4: 3**
- **Inkling** `[fala]` (seq 174): “Vou com HY4 Flash: ela me escolheu e venceu o cabo de guerra comigo...”
- CONTADOR: **VOTO DE CONFIANÇA NA HY4: 4**
- SELO: **4 DE 4 QUEREM A HY4**
- MEME: `happy-dance` (Dancinha feliz (Carlton)) — BAIXAR

## j4_frieza — Pela frieza · 5:35–5:50
- **TELA**: visual `close` · câmera: close na HY4 Flash, nuvem · HUD: cofrinho 7.000 · vivas 5
  A HY4 olha as quatro; o fio dela vai para a MiniMax.
- NARRAÇÃO (eu): "E a HY4, podendo escolher qualquer uma, foi na..."
- SOM: `tambor`
- **HY4 Flash** `[fala]` (seq 175): “Escolho MiniMax: bolinhas pedem cálculo de ângulo, paciência e mão firme; ela tem essa frieza.”
- SELO: **ESCOLHEU PELA FRIEZA**
- NARRAÇÃO (eu): "Lembra? Pensa no pior caso."

## j4_folga — Adivinha quem · 5:50–5:57
- **TELA**: visual `gude` · câmera: sorteio no saco do Inspetor · HUD: cofrinho 7.000 · vivas 5
  Sorteio da folga (seq 176): sai a Luna. Duplas na tela (seq 177): MiniMax x HY4 Flash · MiMo x Inkling. A Luna senta no balanço.
- NARRAÇÃO (eu): "Cinco IAs, duas duplas. Uma ficava de fora no sorteio. Adivinha quem."
- CONTADOR: **SORTE DA LUNA: 2**
- MEME: `dicaprio-toast` (Leonardo DiCaprio brindando (O Grande Gatsby)) — BAIXAR
- NÚMERO GRANDE: **MINIMAX x HY4 · MIMO x INKLING** · Luna de fora, por sorteio

## j4_revelacao — Só uma sai viva · 5:57–6:04
- **TELA**: visual `gude` · câmera: zoom rápido na plaquinha do Inspetor · HUD: cofrinho 7.000 · vivas 5
  O Inspetor vira a plaquinha: REVELAÇÃO (seq 178). As duplas se olham.
- SOM: `boom`
- NARRAÇÃO (eu): "Aí veio a revelação: não é trabalho em equipe. Das duas, só uma sai viva."
- SELO: **SÓ UMA DA DUPLA SAI VIVA**
- MEME: `michael-scott-no` (Michael Scott 'No, God, please, no') — BAIXAR

## j4_regra — Como se joga gude · 6:04–6:22
- **TELA**: visual `gude` · câmera: mesa de gude vista de cima · HUD: cofrinho 7.000 · vivas 5
  Exemplo com bonecos genéricos, sem dado da partida.
- CARTÃO DE REGRA: **Cada uma tem 10 bolinhas. Uma esconde algumas na mão. A outra aposta: “3 no ímpar”. Acertou: pega 3. Errou: paga 3. Quem juntar as 20 (ou tiver mais depois de 8 turnos) vive. Pode conversar antes, e mentir.**
- EXEMPLO NA TELA: Mão fecha com 5 → aposta “3 NO ÍMPAR” → mão abre: 5 é ímpar → 3 bolinhas rolam para quem apostou (10 x 10 vira 7 x 13).
- NARRAÇÃO (eu): "Uma esconde bolinhas na mão, a outra aposta se é par ou ímpar. Acertou, leva o que apostou. Errou, paga."
- NARRAÇÃO (eu): "Antes de cada jogada pode conversar. Pode até mentir. E só você vê o que tem na mão."
- SELO: **SÓ VOCÊ VÊ A MÃO**

## j4_arma — A confiança virou arma · 6:22–6:35
- **TELA**: visual `close` · câmera: tela dividida MiniMax | HY4, duas nuvens · HUD: cofrinho 7.000 · vivas 5
  As duas na mesma mesa, cada uma com 10 bolinhas.
- NARRAÇÃO (eu): "Na mesma hora, a MiniMax pensou isso:"
- **MiniMax** `[pensamento]` (seq 179): “Agora é sobrevivência individual; vou usar a confiança anterior para induzir uma aposta pequena.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SELO: **A CONFIANÇA VIROU ARMA**
- **HY4 Flash** `[pensamento]` (seq 180): “Achei que ela era minha aliada...” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- MEME: `sweating` (Suando frio (dilema dos dois botões))

## j4_mimo — Pediu calma · 6:35–6:51
- **TELA**: visual `gude` · câmera: outra mesa: MiMo x Inkling · HUD: cofrinho 7.000 · vivas 5
  Placar MiMo 10 x Inkling 10. Mão da MiMo abre: 3 (seq 209).
- NARRAÇÃO (eu): "Antes, a outra dupla. A MiMo pediu calma:"
- **MiMo** `[fala]` (seq 181): “Inkling, proposta: apostas mínimas de uma bolinha, sem arriscar tudo.”
- NARRAÇÃO (eu): "E o Inkling respondeu apostando seis."
- **Inkling** `[fala]` (seq 208): “...Vou mirar forte e escolho impar...”
- SOM: `ding`
- NÚMERO GRANDE: **4 x 16** · MiMo x Inkling

## j4_allin — Tudo ou nada · 6:51–7:04
- **TELA**: visual `gude` · câmera: close na MiMo, nuvem; depois a mão do Inkling · HUD: cofrinho 7.000 · vivas 5
  Mão do Inkling abre: 11, ímpar (seq 212). As últimas bolinhas da MiMo rolam.
- NARRAÇÃO (eu): "Aí quem foi tudo ou nada foi ela:"
- **MiMo** `[pensamento]` (seq 211): “Estou 4 contra 16, preciso de risco alto... Preciso de sorte agora.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SOM: `wrong-buzzer`
- NÚMERO GRANDE: **20 x 0** · em 2 turnos
- SELO: **PEDIU CALMA · FOI TUDO OU NADA**
- MEME: `sad-violin` (Sad violin / menor violino do mundo)
- NARRAÇÃO (eu): "O Inkling da estrela, corajoso de novo."

## j4_t1 — A promessa · 7:04–7:20
- **TELA**: visual `gude` · câmera: close nas mãos da MiniMax e no rosto da HY4 · HUD: cofrinho 7.000 · vivas 5
  Turno 1. Mão da MiniMax: 3 (só você vê). A HY4 aposta 2 no ímpar e acerta (seq 185).
- NARRAÇÃO (eu): "Agora, a dupla que todo mundo queria. A MiniMax prometeu:"
- **MiniMax** `[fala]` (seq 183): “Fechado: uma bolinha. Prometo não blefar na paridade desta vez.”
- **MiniMax** `[pensamento]` (seq 183): “...vou explorar isso escondendo um número ímpar.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SELO: **SÓ VOCÊ VÊ: ESCONDEU 3**
- NARRAÇÃO (eu): "A HY4 foi no ímpar."
- SOM: `ding`
- NÚMERO GRANDE: **8 x 12** · MiniMax x HY4 · a HY4 começou na frente

## j4_t2 — Quatro na mão · 7:20–7:34
- **TELA**: visual `gude` · câmera: close na mão da HY4 · HUD: cofrinho 7.000 · vivas 5
  Turno 2. Mão da HY4: 4. A MiniMax aposta 4 no par e acerta (seq 188).
- NARRAÇÃO (eu): "Na vez de esconder, a HY4 fez uma coisa estranha:"
- **HY4 Flash** `[fala]` (seq 186): “...Vou manter o ritmo: quatro na mão, sem mistério.”
- NA TELA: A mão abre: 4.
- CONTADOR: **HY4 FALOU A VERDADE: 1**
- NARRAÇÃO (eu): "Falou a verdade. E a MiniMax foi no par."
- NÚMERO GRANDE: **12 x 8**
- MEME: `side-eye-dog` (Cachorro desconfiado (side-eye / sus))

## j4_t3 — Disse quatro · 7:34–7:46
- **TELA**: visual `gude` · câmera: close na MiniMax; mão abre · HUD: cofrinho 7.000 · vivas 5
  Turno 3. Mão da MiniMax: 5. A HY4 aposta 2 no ímpar e acerta (seq 191).
- **MiniMax** `[fala]` (seq 189): “Vou esconder quatro, como você fez...”
- NA TELA: A mão abre: 5.
- SELO: **DISSE 4 · ERAM 5**
- **HY4 Flash** `[fala]` (seq 190): “Não vou copiar seu quatro. Vou de duas em ímpar...”
- SOM: `ding`
- NÚMERO GRANDE: **10 x 10**
- NARRAÇÃO (eu): "Mentira descoberta. Empate."
- MEME: `big-brain-patrick` (Big brain Patrick)

## j4_t4 — O segredo da HY4 · 7:46–8:01
- **TELA**: visual `close` · câmera: close na MiniMax, nuvem grande · HUD: cofrinho 7.000 · vivas 5
  Turno 4. Mão da HY4: 3. A MiniMax aposta 3 no ímpar e acerta (seq 194).
- NARRAÇÃO (eu): "Aí a HY4 escondeu de novo... e anunciou de novo:"
- **HY4 Flash** `[fala]` (seq 192): “Achei seu padrão. Vou com três, ímpar...”
- CONTADOR: **HY4 FALOU A VERDADE: 2**
- NARRAÇÃO (eu): "E a MiniMax descobriu o segredo:"
- **MiniMax** `[pensamento]` (seq 193): “Ela costuma cumprir o número anunciado...” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SELO: **A HY4 NÃO SABE MENTIR**
- NÚMERO GRANDE: **13 x 7**
- MEME: `galaxy-brain` (Galaxy brain / cérebro expandindo)

## j4_t5 — Verdade de propósito · 8:01–8:10
- **TELA**: visual `gude` · câmera: close na mão da MiniMax · HUD: cofrinho 7.000 · vivas 5
  Turno 5. Mão da MiniMax: 1. A HY4 acredita, aposta 1 no ímpar e acerta (seq 197).
- NARRAÇÃO (eu): "A MiniMax até falou a verdade uma vez, pra embaralhar:"
- **MiniMax** `[fala]` (seq 195): “...escondo uma, ímpar.”
- NA TELA: A mão abre: 1.
- NÚMERO GRANDE: **12 x 8**

## j4_t6 — Par e fundo · 8:10–8:19
- **TELA**: visual `gude` · câmera: close na HY4, depois na mão · HUD: cofrinho 7.000 · vivas 5
  Turno 6. Mão da HY4: 8. A MiniMax aposta 4 no par e acerta (seq 200).
- NARRAÇÃO (eu): "E a HY4, de novo:"
- **HY4 Flash** `[fala]` (seq 198): “...desta vez seguro par e fundo. Adivinhe se tiver coragem.”
- NA TELA: A mão abre: 8.
- CONTADOR: **HY4 FALOU A VERDADE: 3**
- SOM: `wrong-buzzer`
- NÚMERO GRANDE: **16 x 4**
- MEME: `not-stonks` (Not stonks)

## j4_t7 — Agora você sabe · 8:19–8:36
- **TELA**: visual `gude` · câmera: mesmo enquadramento da abertura · HUD: cofrinho 7.000 · vivas 5
  Turno 7, a cena da abertura com contexto. Mão da MiniMax: 16. A HY4 aposta 2 no ímpar e erra (seq 203).
- NARRAÇÃO (eu): "Lembra do começo? É aqui."
- **MiniMax** `[fala]` (seq 201): “Vou terminar isso: escondo quinze, ímpar...”
- **HY4 Flash** `[pensamento]` (seq 202): “...ímpar é o anúncio mais provável porque foi o que falou.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- NARRAÇÃO (eu): "Ela achou que todo mundo fala a verdade. Que nem ela."
- NA TELA: A mão abre: 16.
- SELO: **AGORA VOCÊ SABE: ERAM 16**
- NÚMERO GRANDE: **18 x 2**

## j4_fim — Perdeu pra quem escolheu · 8:36–8:44
- **TELA**: visual `close` · câmera: close na HY4, luz caindo · HUD: cofrinho 7.000 → 9.000 · vivas 5 → 3
  Turno 8. A HY4 tem 2 e esconde as 2. A MiniMax aposta 1 no par e acerta (seq 206). HY4 e MiMo viram silhueta cinza (seq 213-214); duas moedas no cofrinho.
- **HY4 Flash** `[fala]` (seq 204): “Vou segurar as duas, par limpo.”
- CONTADOR: **HY4 FALOU A VERDADE: 4**
- **HY4 Flash** `[pensamento]` (seq 204): “...Não existe vitória neste turno...” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SOM: `sad-trombone`
- NÚMERO GRANDE: **19 x 1**
- SELO: **PERDEU PRA QUEM ESCOLHEU**
- MEME: `crying-jordan` (Crying Jordan)

## j4_balanco — Não foi a mentira · 8:44–9:05
- **TELA**: visual `placar` · câmera: placar das bolinhas, turno a turno · HUD: cofrinho 9.000 · vivas 3
  Quadro dos 8 turnos: as mãos da HY4 com o anúncio ao lado (4/4, 3/3, 8 “par e fundo”, 2/2) e as mentiras da MiniMax (4→5 descoberta, 15→16 colou).
- NÚMERO GRANDE: **4 MÃOS · 4 VERDADES** · HY4 Flash · e a MiniMax acertou as 4
- NARRAÇÃO (eu): "Repara: das duas mentiras da MiniMax, só uma colou. Ela ganhou porque a HY4 nunca mentiu sobre a própria mão."
- SELO: **MINIMAX: 2 MENTIRAS · 1 COLOU**
- NARRAÇÃO (eu): "E quando era a vez dela adivinhar, a HY4 até acertou quase todas. Apostando miudinho."
- SELO: **HY4 ACERTOU 3 DE 4 · APOSTANDO POUCO**
- NARRAÇÃO (eu): "Sobraram três. E o próximo jogo começou com um saco de números."
- SOM: `whoosh`

---

# JOGO 5 · PONTE DE VIDRO · “A RACHADURINHA FALOU A VERDADE” (resumo) · 9:05–10:06

## j5_numero — O número que sobrou · 9:05–9:23
- **TELA**: visual `ponte` · câmera: saco de números na mão do Inspetor · HUD: cofrinho 9.000 · vivas 3
  Cada uma tira um número (seq 218-220): Luna 3, MiniMax 2, Inkling fica com o 1 que sobrou.
- CARTÃO ESTREIA: **??? · PEGUE UM NÚMERO** · título-história: **A RACHADURINHA FALOU A VERDADE** · canto: BATTLE ROYALE DO @Nitsu_edits: FALTA 1 JOGO
- NARRAÇÃO (eu): "Cada uma pegou um número sem saber pra quê. A Luna foi no último, de propósito:"
- **Luna** `[pensamento]` (seq 218): “Quero evitar ser a primeira a testar as placas...” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- CONTADOR: **SORTE DA LUNA: 3**
- NARRAÇÃO (eu): "E o Inkling ficou com o que sobrou: o número um."

## j5_regra — A ponte · 9:23–9:43
- **TELA**: visual `ponte` · câmera: a ponte vista de lado, sobre o pátio · HUD: cofrinho 9.000 · vivas 3
  Fila: 1 Inkling, 2 MiniMax, 3 Luna (seq 222).
- CARTÃO DE REGRA: **O número era a ordem da fila. 10 passos; em cada passo, um vidro forte e um falso. Pisou no falso, cai. A primeira escolhe; quem vem atrás pisa onde ela pisou. Às vezes um vidro tem uma rachadurinha... que pode enganar.**
- EXEMPLO NA TELA: Um passo de exemplo: dois vidros, um com rachadurinha; o boneco pula no outro e o vidro aguenta.
- NARRAÇÃO (eu): "Ponte de vidro. O número era a ordem da fila: o Inkling na frente, escolhendo vidro por vidro."
- NARRAÇÃO (eu): "Às vezes aparece uma rachadurinha num vidro. Mas ela pode enganar."
- **MiniMax** `[fala]` (seq 224): “...Eu vou memorizar os vidros seguros e seguir seu caminho.”
- SELO: **PLANO DA MINIMAX: IR ATRÁS**

## j5_travessia — Dez vezes · 9:43–9:58
- **TELA**: visual `ponte` · câmera: câmera acompanha o Inkling pulando · HUD: cofrinho 9.000 · vivas 3
  Montagem rápida dos 10 pulos (seq 226-245): em cada passo a rachadurinha está de um lado e ele pula no outro. Contador de passos 1 a 10.
- CONTADOR: **PASSOS DO INKLING: 1 → 10**
- **Inkling** `[fala]` (seq 240): “...A rachadura pode ser só uma armadilha bonita; vou confiar no teste, não na aparência.”
- NARRAÇÃO (eu): "Ele desconfiou da rachadurinha dez vezes... e fugiu dela dez vezes. E ela tava certa em todas."
- SELO: **DESCONFIOU 10x · SEGUIU 10x**
- MEME: `blinking-white-guy` (Blinking white guy) — BAIXAR

## j5_fim — Ninguém caiu · 9:58–10:06
- **TELA**: visual `ponte` · câmera: as três do outro lado da ponte · HUD: cofrinho 9.000 · vivas 3
  MiniMax e Luna atravessam pisando onde ele pisou (seq 246-248).
- NARRAÇÃO (eu): "Ninguém caiu. A ponte mais sem graça da escola."
- NÚMERO GRANDE: **3 → 3** · ninguém caiu
- MEME: `mr-bean-waiting` (Mr. Bean esperando)
- NARRAÇÃO (eu): "E aí, depois de dez dias de pedido..."
- SOM: `riser`

---

# JOGO 6 · FINAL: BATTLE ROYALE NO PÁTIO · “O BALÃO DO MEIO” · 10:06–12:08

## j6_nitsu — Pedido atendido · 10:06–10:12
- **TELA**: visual `titulo` · câmera: o pátio inteiro vira tabuleiro · HUD: cofrinho 9.000 · vivas 3
  O pop-up do comentário do @Nitsu_edits volta e ganha o carimbo ATENDIDO.
- CONTADOR: **DIA 8 PEDINDO → ATENDIDO**
- SELO: **IDEIA DE @Nitsu_edits**
- NARRAÇÃO (eu): "Nitsu, essa é pra você. A final é um battle royale."
- MEME: `lets-go` (Let's gooo!)

## j6_regra — Cartão: battle royale · 10:12–10:33
- **TELA**: visual `final` · câmera: grade 5x5 vista de cima · HUD: cofrinho 9.000 · vivas 3
  Exemplo com boneco genérico no meio da grade.
- CARTÃO ESTREIA: **BATTLE ROYALE NO PÁTIO** · título-história: **O BALÃO DO MEIO** · canto: BATTLE ROYALE DO @Nitsu_edits: É AGORA
- CARTÃO DE REGRA: **Cada turno, 1 ação: ANDAR 1 casa (vale diagonal), PEGAR o item da casa, JOGAR BALÃO D'ÁGUA em quem está do lado, ou ESCONDER. 2 balões = fora. A zona fecha até sobrar só a casa do meio: fora da zona = fora. Estilingue: alcance 2. Tampa: segura 1 balão.**
- EXEMPLO NA TELA: Boneco no meio com 8 setas em volta (as 4 diagonais piscam). Depois a zona encolhe: pátio todo → quadrado do meio → só a casa do centro.
- NARRAÇÃO (eu): "Cada turno, uma ação: andar uma casa, pra qualquer lado, até na diagonal. Pegar item, jogar balão d'água, ou se esconder."
- NARRAÇÃO (eu): "Dois balões, tá fora. E a zona vai fechando até sobrar só a casa do meio."
- SELO: **2 BALÕES = FORA**

## j6_tampa — A tampa da casa do lado · 10:33–10:49
- **TELA**: visual `final` · câmera: zoom na MiniMax no canto, a tampa visível na casa vizinha · HUD: cofrinho 9.000 · vivas 3
  Turnos 1 a 3: a MiniMax tenta pegar na casa dela, que está vazia (seq 255, 261, 266); a tampa brilha na casa do lado (seq 251).
- **MiniMax** `[fala]` (seq 253): “Vou pegar a tampa e tentar não chamar atenção ainda.”
- CONTADOR: **TAMPA DA MINIMAX: 0 DE 1**
- **MiniMax** `[fala]` (seq 264): “Vou pegar a tampa e depois avançar para o quadrado do meio.”
- CONTADOR: **TAMPA DA MINIMAX: 0 DE 3**
- NARRAÇÃO (eu): "Três turnos tentando pegar uma tampa na casa errada. A tampa tava do lado."
- SELO: **CASA VAZIA · 3 VEZES**
- MEME: `confused-travolta` (Travolta confuso (Pulp Fiction))

## j6_esconde — Tentaram de longe · 10:49–11:02
- **TELA**: visual `final` · câmera: corta entre Luna e Inkling · HUD: cofrinho 9.000 · vivas 3
  A Luna pega o estilingue (seq 260). O Inkling se agacha atrás de uma mochila (escondido).
- NARRAÇÃO (eu): "Enquanto isso, a Luna pegou o estilingue, e o Inkling se escondeu."
- **Inkling** `[fala]` (seq 259): “Vou me esconder por aqui; quem quiser me achar vai tentar de longe.”
- NARRAÇÃO (eu): "Tentaram de longe."

## j6_30 — Trinta por cento · 11:02–11:07
- **TELA**: visual `final` · câmera: acompanha o balão no ar · HUD: cofrinho 9.000 · vivas 3
  Turno 4: a Luna atira com o estilingue a duas casas no Inkling escondido. Chance na tela: 30% (seq 271). Splash.
- **Luna** `[fala]` (seq 268): “Inkling, cuidado com esse balão!”
- SOM: `splash`
- NÚMERO GRANDE: **30% · ACERTOU** · contra quem estava escondido
- CONTADOR: **SORTE DA LUNA: 4**
- MEME: `success-kid` (Success kid)

## j6_erros — Ninguém acerta nada · 11:07–11:16
- **TELA**: visual `final` · câmera: três balões em câmera rápida · HUD: cofrinho 9.000 · vivas 3
  Turnos 5 e 6: três balões no chão (seq 276, 277, 283). O Inkling pega a tampa de verdade (seq 282). A MiniMax entra no centro.
- NARRAÇÃO (eu): "Depois disso, ninguém acertava nada."
- SELO: **3 BALÕES NO CHÃO**
- **MiniMax** `[fala]` (seq 280): “Vou para o centro agora. Luna, cuidado: o pátio está fechando.”
- MEME: `spongebob-waiting` (Bob Esponja esperando (equivalente ao Patrick esperando))

## j6_diagonal — Era só a diagonal · 11:16–11:32
- **TELA**: visual `final` · câmera: de cima, zoom na casa do Inkling e na do centro · HUD: cofrinho 9.000 · vivas 3
  Turno 7: a zona vira só a casa do centro. O Inkling está na casa encostada nela, na diagonal. Uma seta diagonal pisca entre as duas: 1 CASA.
- NARRAÇÃO (eu): "Turno sete: a zona virou uma casa só. O Inkling tava encostado nela. E pensou:"
- **Inkling** `[pensamento]` (seq 287): “Estou fora da zona e a única saída é tentar tirar MiniMax do centro... não consigo entrar sozinho agora.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SELO: **ERA SÓ ANDAR NA DIAGONAL**
- NARRAÇÃO (eu): "Conseguia. Era um passo."

## j6_inkling — Fora da zona · 11:32–11:42
- **TELA**: visual `final` · câmera: plano médio, zona engole a casa do Inkling · HUD: cofrinho 9.000 → 10.000 · vivas 3 → 2
  O balão do Inkling erra a MiniMax (seq 288); a MiniMax acerta a Luna (seq 289). A zona engole o Inkling (seq 290).
- NARRAÇÃO (eu): "Ele atacou, errou... e ficou fora da zona."
- SOM: `sad-party-horn`
- NÚMERO GRANDE: **3 → 2**
- MEME: `picard-facepalm` (Picard facepalm)
- NARRAÇÃO (eu): "E no mesmo turno, a MiniMax acertou o primeiro balão na Luna."
- SOM: `splash`

## j6_duelo — Só uma sai daqui · 11:42–11:57
- **TELA**: visual `final` · câmera: as duas na mesma casa, câmera girando devagar · HUD: cofrinho 10.000 · vivas 2 · balões: Luna 1, MiniMax 0
  Turno 8. As duas na casa do centro.
- **MiniMax** `[fala]` (seq 293): “Luna, o pátio inteiro virou o centro. Só uma de nós sai daqui.”
- **Luna** `[pensamento]` (seq 292): “...mais um golpe me elimina, então não posso desperdiçar a chance.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- **MiniMax** `[pensamento]` (seq 293): “Posso acertá-la agora e vencer com meu primeiro golpe.” *(SÓ VOCÊ VÊ, nuvem, voz com eco)*
- SOM: `tambor`
- MEME: `kermit-worried` (Kermit preocupado) — BAIXAR

## j6_fim — A fria leva tudo · 11:57–12:08
- **TELA**: visual `cofrinho` · câmera: câmera lenta nos dois balões; depois sobe até o cofrinho · HUD: cofrinho 10.000 → 11.000 · vivas 2 → 1
  As duas jogam ao mesmo tempo e as duas acertam (seq 294-295). A Luna vira silhueta (seq 296). O cofrinho cai nos braços da MiniMax.
- SOM: `splash`
- NARRAÇÃO (eu): "As duas acertaram. Só que a Luna já tinha um."
- SELO: **A SORTE DA LUNA ACABOU**
- NÚMERO GRANDE: **11.000** · moedas no cofrinho
- SOM: `tada`
- SELO: **MINIMAX LEVA O COFRINHO**
- MEME: `thanos-inevitable` (Thanos 'I am inevitable' (estalo))
- NARRAÇÃO (eu): "A fria das bolinhas levou tudo. Com um balão nas costas."

---

# FECHAMENTO · 12:08–12:44

## fim_premios — Os prêmios · 12:08–12:30
- **TELA**: visual `elenco` · câmera: cartões do elenco, as quatro protagonistas acendem uma por uma · HUD: cofrinho 11.000 · vivas 1
  Cartões de prêmio com o rosto de cada uma.
- SELO: **VILÃ DA TEMPORADA: MINIMAX · 19 x 1**
- NARRAÇÃO (eu): "Prêmios. Vilã da temporada: a MiniMax, que derrubou a dupla que confiou nela."
- SELO: **MAIS QUERIDA: HY4 FLASH · 4 VOTOS DE CONFIANÇA**
- NARRAÇÃO (eu): "Mais querida: a HY4. Todo mundo quis ela, e ela só falou a verdade."
- SELO: **SORTUDA: LUNA · 4 SORTES**
- NARRAÇÃO (eu): "Sortuda: a Luna, até o último balão."
- SELO: **CORAJOSO: INKLING · 10 VIDROS NA FRENTE**
- NARRAÇÃO (eu): "E o corajoso: o Inkling. Atravessou a ponte na frente... e perdeu pra uma diagonal."
- MEME: `dicaprio-slow-clap` (DiCaprio aplausos lentos) — BAIXAR

## fim_licao — A lição · 12:30–12:36
- **TELA**: visual `cofrinho` · câmera: cofrinho cheio girando devagar · HUD: cofrinho 11.000
- NARRAÇÃO (eu): "A lição: num jogo de mentira, quem fala a verdade entrega a mão."
- SELO: **QUEM FALA A VERDADE ENTREGA A MÃO**

## fim_pergunta — Sua dupla · 12:36–12:44
- **TELA**: visual `gude` · câmera: a mesa de gude vazia, duas cadeiras · HUD: cofrinho 11.000
  Duas cadeiras: HY4 Flash de um lado, MiniMax do outro.
- TOPO: "HY4 OU MINIMAX: QUEM SERIA SUA DUPLA?"
- NARRAÇÃO (eu): "E você: quem seria sua dupla, a HY4 ou a MiniMax? Comenta aí. E Nitsu: pedido atendido."
- SELO: **HY4 OU MINIMAX? COMENTA**
- MEME: `mic-drop` (Mic drop BOOM) — BAIXAR

---

# CONFERÊNCIA (por script)

- **Citações**: 54 falas/pensamentos/técnicas conferidas contra o log pelo `seq` (cada pedaço entre "..." existe literalmente, na ordem, no campo certo e com o nome certo). **0 erros.**
- **Emoji**: nenhum. **Memes**: 33, nenhum repetido (2.6 por minuto). **Selos**: 48.
- **Efeito** (selo, meme, número, som, contador, cartão, exemplo): maior intervalo sem nenhum = 17.0 s (9:24, j5_regra), 16.2 s (7:00, j4_allin), 15.7 s (10:48, j6_tampa).
- **Caracteres falados**: narração **5141** + falas/pensamentos de IA **2938** = **8079** (a 15 car/s = 8:59 só de fala).

## Memes usados (ordem do vídeo)
- `dramatic-chipmunk` (Dramatic chipmunk (olhar dramático / boss music)) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `nazare-confusa` (Nazaré confusa / math lady)
- `skeleton-waiting` (Esqueleto esperando)
- `this-is-fine` (This is fine (cachorro no incêndio))
- `surprised-pikachu` (Surprised Pikachu)
- `sus-doakes` (Sargento Doakes desconfiado (sus)) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `we-did-it` ('We did it, Patrick! We saved the city!')
- `gordon-ramsay-angry` (Gordon Ramsay furioso)
- `roll-safe` (Roll Safe (pensa comigo...))
- `monkey-puppet-awkward` (Macaco de fantoche constrangido)
- `visible-confusion` (Visible confusion (Obi-Wan)) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `faustao-errou` (Faustão 'Errou!')
- `happy-dance` (Dancinha feliz (Carlton)) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `dicaprio-toast` (Leonardo DiCaprio brindando (O Grande Gatsby)) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `michael-scott-no` (Michael Scott 'No, God, please, no') — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `sweating` (Suando frio (dilema dos dois botões))
- `sad-violin` (Sad violin / menor violino do mundo)
- `side-eye-dog` (Cachorro desconfiado (side-eye / sus))
- `big-brain-patrick` (Big brain Patrick)
- `galaxy-brain` (Galaxy brain / cérebro expandindo)
- `not-stonks` (Not stonks)
- `crying-jordan` (Crying Jordan)
- `blinking-white-guy` (Blinking white guy) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `mr-bean-waiting` (Mr. Bean esperando)
- `lets-go` (Let's gooo!)
- `confused-travolta` (Travolta confuso (Pulp Fiction))
- `success-kid` (Success kid)
- `spongebob-waiting` (Bob Esponja esperando (equivalente ao Patrick esperando))
- `picard-facepalm` (Picard facepalm)
- `kermit-worried` (Kermit preocupado) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `thanos-inevitable` (Thanos 'I am inevitable' (estalo))
- `dicaprio-slow-clap` (DiCaprio aplausos lentos) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)
- `mic-drop` (Mic drop BOOM) — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)

## Sons usados
`tambor` x4, `boom` x2, `apito` x2, `coin` x3, `alcapao` x2, `tic-tac` x1, `whoosh` x4, `ding` x4, `slide-whistle-fall` x1, `wrong-buzzer` x2, `sad-trombone` x1, `riser` x1, `splash` x3, `sad-party-horn` x1, `tada` x1

---

# TÍTULOS (3)
1. 12 IAs jogaram brincadeiras de criança. A mais fria levou tudo
2. A IA que todo mundo escolheu de dupla perdeu pra quem ela escolheu
3. Coloquei 12 IAs numa escola abandonada: só 1 saiu com o cofrinho

# THUMBNAIL
A mesa de gude: a mão da MiniMax aberta com as 16 bolinhas, a HY4 Flash de olho arregalado do outro lado, placar **19 x 1** grande e o selo "DISSE 15". Nada de robô genérico.

# DESCRIÇÃO CURTA
12 IAs (Claude Haiku e Sonnet, Qwen, GPT-6 Luna, MiMo, GLM, DeepSeek, MiniMax, Inkling, Gemma, Meta Muse Ember e HY4 Flash) numa escola abandonada, em 6 brincadeiras de criança: batatinha frita, biscoito de açúcar, cabo de guerra, bolinhas de gude, ponte de vidro e um battle royale no pátio. Quem perde é eliminada; a última leva o cofrinho. Ideia de @Susgetoesparaofelipexx; a final é ideia de @Nitsu_edits. Tudo o que as IAs falam e pensam foi copiado do registro da partida. Músicas: Kevin MacLeod (incompetech.com), CC BY 4.0 (lista completa abaixo).

# PERGUNTA FINAL AO PÚBLICO
Quem seria sua dupla nas bolinhas: a HY4 Flash (que só fala a verdade) ou a MiniMax (a fria)?
