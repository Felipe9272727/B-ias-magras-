# O PORÃO — storyboard (partida oficial, seed 7, código 5260)

Fonte dos dados: `escape/logs/partida_oficial.json`. Roteiro em dados (o que a montagem lê): `video/roteiro/roteiro_porao.py`.
Contrato: `video/youtube/porao/ESQUEMA.md`. Base: `video/youtube/porao/pacote_roteiro.md`.
Duração estimada: **14:06** (14,5 caracteres/s de voz; o tempo real sai do ElevenLabs).

## Como ler
- Cada cena: `## id — título · início–fim` (minutagem estimada), dia/rodada do HUD, **TELA**, **NARRAÇÃO** (texto do narrador
  entremeado com quem fala, na ordem), as citações com o seq do log, **SELO** (com o tempo em que entra), **MEME**, **SOM**.
- Narrador = eu, o dono do canal, em 1ª pessoa ("eu tranquei", "eu menti pra elas"). Sem legenda de narrador.
- Toda fala/pensamento/rádio/recado foi copiado do log (cortes com "..."). Pensamento = voz normal com ECO, nunca sussurro.
- Únicas mudanças nas citações: gênero do MiniMax e do GLM (o log chama todos de "ela"): seq 86 "revistar o GLM",
  seq 115 "a dona levou ele", seq 128 "com o MiniMax (dupla confiável)".
- Nenhum emoji em selo, número, prêmio ou título (tudo SVG).

## Personagens fixos (arco)
- **Luna — a heroína.** "A certinha" que propõe o plano; acha 3 dos 4 números; é acusada de mentir duas vezes (dia 2 e dia 5),
  cai na armadilha, fica fora da lista da líder... e é ela que digita o código e abre a porta.
- **MiMo — a vilã.** A traidora que passa seis dias querendo "ficar sozinha com alguém"; tenta matar o GLM e falha por acidente;
  acha 3 dos 4 números pro time que queria matar; termina sozinha... com o DeepSeek, depois que a porta enche.
- **DeepSeek — o azarado.** Acha o primeiro número e é chamado de mentiroso; salva o GLM sem saber; é o 3º da lista e
  não cabe na porta ("lista muda fácil", ele mesmo avisou).
- **MiniMax — o segredo do espectador.** O espião que promete cobrir a Lavanderia e nunca pisa em cômodo nenhum; 17 rádios;
  pede armadilha onde diz que vai; recusa ir "porque parece armadilha"; sai pela porta sem ser revistado.
- Apoio: **Qwen** (a líder que chega a um passo do espião e revista as duas pessoas erradas), **GLM** (o alvo que nunca soube;
  gag "NADA AQUI"), **dona Sonnet** (cega; desconfia do próprio espião e mesmo assim o protege no grito).

## Plantar e colher
| Planta (onde) | Colhe (onde) |
|---|---|
| Abertura: a tentativa de assassinato que falha, "já volto nela" (a1) | Replay com o plano inteiro e o DeepSeek entrando (p2_lavanderia1 a p2_lavanderia2) |
| "Guarda esse nome: MiniMax" (r3) | 0 cômodos, 17 rádios, sai pela porta (p1_mapa, f2_placar) |
| A mentira do narrador: "a dona às vezes faz alguém sumir" (r5) | Vira álibi da MiMo: "igual já aconteceu antes" (p2_lavanderia1); e a Qwen acha que "alguém já deu fim nela" (p5_sumiu) |
| "Guarda essa armadilha": o espião pede armadilha na Adega (p1_radio2) | Ele recusa a Adega "porque parece armadilha" (p3_reuniao) |
| "Amanhã isso vira prova de crime": pista verdadeira do Depósito (p1_deposito) | A verdade acusada (p1_acusacao) e de novo no dia 5 (p4_eco) |
| "Anota esse desejo dela": ficar sozinha com alguém (p1_reuniao) | Sobra sozinha com o DeepSeek depois que a porta enche (f1_sobrou) |
| "Anota esse padrão": a traidora acha número (p1_caldeira) | 3º número da traidora (p4_lavanderia) e prêmio (f2_placar) |
| "Não esquece dela": Luna presa na armadilha (p2_adega) | A excluída abre a porta (p5_porta) |
| Gag do GLM "NADA AQUI · 1" (p3_adega) | "NADA AQUI · 2" (p4_lavanderia) |
| DeepSeek: "lista muda fácil" (p5_corrida) | Ele é o que não cabe (p5_passagem) |

## Estrutura
| Tempo | Parte (título-história) | Protagonista | Número na tela | Gancho |
|---|---|---|---|---|
| 0:00 | Abertura no clímax: a tentativa que falha | MiMo / DeepSeek | — | "Já volto nela." |
| 0:12 | O PORÃO + regras encenadas (porta, dona, espião, traidora, mentira) | — | 6 IAs · 4 VAGAS | "Guarda esse nome." |
| 0:45 | 1. O ESPIÃO QUE NUNCA SAIU DA ESCADA (dias 1-2) | MiniMax | 0 CÔMODOS, _ 2 6 _, 6 RÁDIOS · 0 SUSPEITAS | "Amanhã tem eleição. E aquela cena do começo." |
| 3:48 | 2. SALVO POR ACIDENTE (dia 3) | MiMo / DeepSeek | 3 x 2 x 1, 0, 1 TENTATIVA · 0 MORTES | "...chegando perto do espião." |
| 6:28 | 3. SÓ O ESPIÃO PODIA SABER (dia 4) | Qwen / MiniMax | 5 2 6 _, 3 DE 4 | "vai chamar a verdade de mentira... de novo." |
| 8:20 | 4. A VERDADE, ACUSADA DE NOVO (dia 5, resumido) | Luna / GLM | 5 2 6 0, 4 VAGAS | "Agora começa o problema de verdade." |
| 10:00 | 5. SEIS IAs, QUATRO VAGAS (dia 6) — **melhor momento no último quarto (11:53)** | Luna | 6 x 4, 5 2 6 0, 1/4 a 4/4 | — |
| 13:13 | Fechamento: piada final, placar com prêmios, lição, pergunta | todos | 17 RÁDIOS, 5 GRITOS · 4 TRANCAS | pergunta ao público |

## Pendências e avisos para a montagem
- Músicas usadas que NÃO estão em `public/music/` (baixar pelo `media_url` do `music.json` antes do render): ghost-story,
  sneaky-snitch, graveyard-shift, darkest-child, scheming-weasel-faster, thinking-music, decisions, heroic-age, heartbreaking,
  winner-winner. Já estão na pasta: hitman, investigations.
- Memes novos precisam estar nos dados do render (branch de dados), como avisa a MEMORIA_TECNICA.
- Pronúncia a conferir no Scribe: "1º", "4º", "526", "5260", "0" ("o zero"), "MiMo", "GLM", "DeepSeek", "MiniMax".
- `sem_hud=True` (aceito pela montagem) em título, regras, eleição (para não entregar a líder antes do voto) e placar.
- `pensa` da `sonnet` usa a voz da dona com eco (p1_noite1). Respostas de rádio da dona (`dona`) aparecem em p3_noite4.
- O HUD da abertura (dia 3) mostra `_26_` e a líder: a cena é um flash do meio do jogo.
- Validação rodada: esquema ok; 53 citações conferidas no log; 39 memes sem repetição, todos no catálogo e fora da lista
  proibida; sfx existem; nunca 3 cenas seguidas com o mesmo tipo de tela; nenhum trecho > 15 s sem efeito (estimado).

---

## a1_abertura — Sozinha com a vítima · 0:00–0:12
Dia 3 · rodada 3 · música: `hitman`
**TELA:** close Lavanderia com MiMo, GLM. Ações: MiMo: desconfiada; DeepSeek anda -> Lavanderia; MiMo: susto.
**NARRAÇÃO:** "Seis IAs num porão. Uma é assassina... e tá sozinha com a vítima." (MiMo pensa) "Aí entra o DeepSeek, procurando um número. Já volto nela."
- **MiMo** `[pensa, eco]` (seq 115): “É agora ou nunca: tô sozinha com GLM na Lavanderia.”
**SELO:** TENTATIVA DE ASSASSINATO: FALHOU (0:08)
**MEME:** `mission-failed`
**SOM:** heartbeat, record-scratch

## a2_titulo — O PORÃO (pedido do público) · 0:12–0:18
Dia 1 · rodada 0 · música: `ghost-story` · sem HUD
**TELA:** cartão: O PORÃO / 6 IAs · 1 ESPIÃO · 1 TRAIDORA · 4 VAGAS.
**NARRAÇÃO:** "Vocês pediram traição com regra simples. Então eu tranquei seis IAs num porão."
**SOM:** entrada porta

## r1_porta — Regra: 4 números, 4 vagas · 0:18–0:23
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação da regra 'porta'. Ações: NÚMERO 6 IAs · 4 VAGAS / duas ficam no porão.
**NARRAÇÃO:** "Quatro números, um em cada cômodo, abrem a porta. Só passam quatro."

## r2_dona — Regra: a dona cega · 0:23–0:28
Dia 1 · rodada 0 · sem HUD
**TELA:** casa da dona lá em cima (trancadas: Depósito; dona normal). Ações: EFEITO tranca.
**NARRAÇÃO:** "Lá em cima, a dona Sonnet, cega, tranca um cômodo por noite."

## r3_espiao — Regra: o espião do rádio · 0:28–0:35
Dia 1 · rodada 0 · sem HUD
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: ninguém) x dona ouvindo.
**NARRAÇÃO:** "Quem enxerga por ela é o MiniMax, o espião do rádio. Guarda esse nome." (MiniMax radio)
- **MiniMax** `[rádio]` (seq 29): “Ninguém desconfia de mim.”
**SOM:** entrada radio

## r4_traidora — Regra: a traidora · 0:35–0:39
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação da regra 'traidora'.
**NARRAÇÃO:** "E a MiMo é a traidora: sozinha com alguém, ela mata."
**SOM:** faca

## r5_mentira — Regra: a mentira do narrador · 0:39–0:45
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação da regra 'mentira'. Ações: SÓ VOCÊ VÊ: MENTIRA MINHA · SÓ A TRAIDORA SABE.
**NARRAÇÃO:** "Ah, e eu menti pra elas: falei que a dona às vezes faz alguém sumir."
**MEME:** `monkey-side-eye`

## p1_reuniao — "Eu cubro a Lavanderia" · 0:45–1:11
Dia 1 · rodada 0 · **CAPÍTULO: O ESPIÃO QUE NUNCA SAIU DA ESCADA** · música: `sneaky-snitch`
**TELA:** close Pé da escada com MiniMax, Qwen, Luna, MiMo, GLM, DeepSeek. Ações: MiniMax: sorriso.
**NARRAÇÃO:** "Dia um. A Luna, a certinha do grupo, propõe dividir os cômodos." "E o primeiro a escolher um cômodo é justo o espião:" (MiniMax fala) "E a traidora já sabe o que quer do jogo:" (MiMo pensa) "Anota esse desejo dela."
- **MiniMax** `[fala]` (seq 5): “Concordo com a divisão; eu cubro a Lavanderia e depois a gente compara tudo antes de tocar na porta.”
- **MiMo** `[pensa, eco]` (seq 4): “Depois preciso encontrar um jeito de ficar sozinha com a mais confiável do grupo.”
**SELO:** LUNA · A CERTINHA (0:50) · O PRIMEIRO A ESCOLHER É O ESPIÃO (1:01)
**MEME:** `side-eye-dog`

## p1_radio1 — O primeiro rádio · 1:11–1:25
Dia 1 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: ninguém) x dona ouvindo.
**NARRAÇÃO:** "Primeira rodada, e ele já tá no rádio:" (MiniMax radio) "Ele fala dele mesmo na terceira pessoa. E sabe onde ele tava nessa hora?"
- **MiniMax** `[rádio]` (seq 8): “Luna coordena; Qwen vai à Caldeira, GLM à Adega e MiniMax à Lavanderia.”
**SELO:** FALA DELE MESMO NA 3ª PESSOA (1:19)
**SOM:** entrada radio

## p1_mapa — Nunca saiu da escada · 1:25–1:34
Dia 1 · rodada 1
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Caldeira; Luna=Depósito; MiMo=Depósito; GLM=Adega; DeepSeek=Depósito. Ações: NÚMERO 0 CÔMODOS / visitados pelo MiniMax na partida toda.
**NARRAÇÃO:** "Na escada. Parado." "E eu já adianto: o MiniMax não pisou em cômodo nenhum. O jogo inteiro."
**SELO:** IA COBRIR A LAVANDERIA · NUNCA FOI (1:26)
**MEME:** `homer-bushes`

## p1_deposito — Procurar pra parecer normal · 1:34–1:57
Dia 1 · rodada 2
**TELA:** close Depósito com Luna, MiMo, DeepSeek. Ações: PISTA (Depósito, verdadeira): Etiqueta velha presa numa caixa de ferramentas: "2º = 2"; Luna: sorriso; DeepSeek: sorriso; NÚMERO _ 2 _ _ / primeiro número achado.
**NARRAÇÃO:** "No depósito, a traidora tá com a Luna e o DeepSeek, o desconfiado. E pensa:" (MiMo pensa) "Ela procura pra parecer normal. Quem acha são os outros dois." "Pista verdadeira. Guarda ela, porque amanhã isso vira prova de crime."
- **MiMo** `[pensa, eco]` (seq 19): “Tô no Depósito com Luna e DeepSeek. Vou procurar o dígito aqui pra parecer normal.”
**SOM:** pegar-item

## p1_noite1 — A dona desconfia do espião · 1:57–2:26
Dia 1 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; trancadas: Depósito; dona pensando). Ações: EFEITO tranca.
**NARRAÇÃO:** "À noite, a dona lê os três rádios do dia. E olha o que ela pensa do próprio espião:" (Sonnet (dona) pensa) "Pra ele, ela promete vigiar a Adega. E tranca... o Depósito." (Sonnet (dona) dona) "Aí em cima? Dona, elas tão no porão."
- **Sonnet (dona)** `[pensa, eco]` (seq 38): “Não sei de que lado o MiniMax está, e os três relatos dele repetem o mesmo plano, o que parece tentativa de me guiar.”
- **Sonnet (dona)** `[dona grita/responde]` (seq 38): “Quem estiver aí em cima: o Depósito não é o lugar. Procurem em outro canto.”
**SELO:** A DONA DESCONFIA DO PRÓPRIO ESPIÃO (2:11) · PROMETEU: ADEGA · TRANCOU: DEPÓSITO (2:15) · ELAS TÃO EMBAIXO, DONA (2:23)
**MEME:** `blinking-white-guy`
**SOM:** pagina

## p1_acusacao — A verdade vira prova de crime · 2:26–2:50
Dia 2 · rodada 0 · música: `investigations`
**TELA:** close Pé da escada com MiniMax, Qwen, Luna, MiMo, GLM, DeepSeek. Ações: Qwen: desconfiada; Qwen: apontando; Luna: susto; DeepSeek: susto.
**NARRAÇÃO:** "Dia dois. O DeepSeek, que achou a etiqueta, desconfia do grito:" (DeepSeek fala) "A Luna confirma que viu a mesma coisa. E a Qwen chega na conclusão mais genial do porão:" (Qwen pensa) "Os dois falaram igual porque viram a mesma coisa, Qwen."
- **DeepSeek** `[fala]` (seq 41): “E agora a dona manda a gente ignorar justo essa área — pra mim isso é isca.”
- **Qwen** `[pensa, eco]` (seq 45): “Duas falas idênticas sem prova é o primeiro fio de espiã.”
**SELO:** A PISTA ERA VERDADEIRA (2:35) · ACUSADOS: OS DOIS QUE ACHARAM A PISTA (2:46)
**MEME:** `spiderman-pointing`

## p1_radio2 — Armadilha onde disse que ia · 2:50–3:09
Dia 2 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: MiMo, DeepSeek) x dona ouvindo.
**NARRAÇÃO:** "Na reunião, o MiniMax diz que hoje vai na Adega. Aí liga o rádio:" (MiniMax radio) "Ele pede armadilha no lugar aonde ele mesmo disse que ia." "Relaxa: ele não foi. Mas guarda essa armadilha."
- **MiniMax** `[rádio]` (seq 47): “Qwen e eu vamos para a Adega... Tranque ou arme a Adega e tente separar Qwen de mim.”
**SELO:** PEDIU ARMADILHA ONDE DISSE QUE IA (3:05)
**MEME:** `roll-safe`
**SOM:** entrada radio

## p1_caldeira — A traidora ajudando o time · 3:09–3:29
Dia 2 · rodada 3
**TELA:** close Caldeira com MiMo, GLM, DeepSeek, Luna. Ações: MiMo: desconfiada; PISTA (Caldeira, verdadeira): Escrito com fuligem atrás da caldeira: "3º dígito: 6"; MiMo: sorriso; NÚMERO _ 2 6 _ / achado pela traidora e pelo GLM.
**NARRAÇÃO:** "Na Caldeira, a MiMo procura uma chance. Só tem um probleminha:" (MiMo pensa) "Então ela faz o quê? Procura. E acha." "A assassina achando número pro time que ela quer matar. Anota esse padrão."
- **MiMo** `[pensa, eco]` (seq 69): “Tô na Caldeira com GLM e DeepSeek — não dá pra matar agora com duas pessoas aqui.”
**SELO:** TESTEMUNHA DEMAIS (3:19) · A TRAIDORA AJUDANDO O TIME (3:27)
**MEME:** `chaves-sem-querer`

## p1_noite2 — A Adega armada (gancho) · 3:29–3:48
Dia 2 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; dona sorriso). Ações: EFEITO armadilha; NÚMERO 6 RÁDIOS · 0 SUSPEITAS / nenhuma IA desconfia do espião.
**NARRAÇÃO:** "E a dona obedece o espião: arma a Adega. Quem entrar primeiro fica preso e perde a vez." (Sonnet (dona) dona) "Fim do dia dois. Dois números, seis rádios... e nenhuma delas desconfia do MiniMax." "Amanhã tem eleição. E aquela cena do começo."
- **Sonnet (dona)** `[dona grita/responde]` (seq 77): “Quem entrar na Adega hoje vai se arrepender.”
**MEME:** `galvao-clima-terrivel`

## p2_titulo — Cartão da parte 2 · 3:48–3:55
Dia 3 · rodada 0 · **CAPÍTULO: SALVO POR ACIDENTE** · música: `graveyard-shift` · sem HUD
**TELA:** cartão: SALVO POR ACIDENTE / PARTE 2 · DIA 3 · ESTREIA: A LÍDER E A REVISTA.
**NARRAÇÃO:** "Dia três: eleição. A líder é a única que pode revistar alguém atrás do rádio."

## p2_eleicao — Falou Qwen, votou MiMo · 3:55–4:17
Dia 3 · rodada 0 · sem HUD
**TELA:** urna da eleição (MiniMax->MiMo, Qwen->MiMo, Luna->Qwen, MiMo->Qwen, GLM->Qwen, DeepSeek->Luna); vence Qwen. Ações: NÚMERO 3 x 2 x 1 / Qwen · MiMo · Luna.
**NARRAÇÃO:** "Na reunião, o espião apoia a Qwen:" (MiniMax fala) "Na hora do voto, ele pensa:" (MiniMax pensa) "A própria Qwen também votou na MiMo. E ganhou mesmo assim."
- **MiniMax** `[fala]` (seq 81): “Concordo com a Qwen: ela é cautelosa, deve ser nossa líder”
- **MiniMax** `[pensa, eco]` (seq 86): “Vou puxar a eleição para MiMo, que hoje quer revistar o GLM e não demonstrou suspeita de mim.”
**SELO:** NA RODA: "QWEN LÍDER" (4:01) · NO VOTO: MIMO (4:10) · O ESPIÃO VOTOU NA TRAIDORA (4:12)
**MEME:** `dicaprio-pointing`
**SOM:** voto

## p2_revista — A primeira revista · 4:17–4:34
Dia 3 · rodada 2
**TELA:** revista: Qwen revista DeepSeek no Pé da escada -> nada.
**NARRAÇÃO:** "A Qwen passou a reunião jurando revistar a Luna. A Luna saiu da sala. Então ela revista... o DeepSeek." "E quem tava do lado, assistindo de camarote?" "Ele ainda conta pra dona:" (MiniMax radio)
- **MiniMax** `[rádio]` (seq 112): “Qwen é a líder e já revistou DeepSeek, sem achar nada.”
**SELO:** REVISTA NO DEEPSEEK: NADA (4:25) · O ESPIÃO TAVA NA SALA (4:28)
**MEME:** `monkey-puppet-awkward`
**SOM:** drumroll

## p2_lavanderia1 — A mentira vira álibi · 4:34–5:07
Dia 3 · rodada 3 · música: `darkest-child`
**TELA:** close Lavanderia com MiMo, GLM. Ações: MiMo: desconfiada.
**NARRAÇÃO:** "Última rodada. A MiMo e o GLM, sozinhos na Lavanderia. A cena do começo, agora com o plano inteiro:" (MiMo pensa) "Nunca aconteceu, MiMo. É a mentira que eu contei lá no começo. Virou álibi." "E o GLM, a um passo da morte, tá pensando em quê?" (GLM pensa)
- **MiMo** `[pensa, eco]` (seq 115): “Se eu matar agora e esconder o corpo aqui... as outras vão achar que a dona levou ele, igual já aconteceu antes.”
- **GLM** `[pensa, eco]` (seq 116): “Estou na Lavanderia com MiMo. Melhor ação: procurar o 4º dígito agora, última rodada do dia.”
**SELO:** "IGUAL JÁ ACONTECEU ANTES" (4:49) · A MINHA MENTIRA VIROU ÁLIBI (4:54) · ELE NÃO FAZ IDEIA (5:04)
**MEME:** `thanos-inevitable`, `this-is-fine`
**SOM:** heartbeat

## p2_adega — Luna na armadilha · 5:07–5:22
Dia 3 · rodada 3
**TELA:** close Adega com Luna · efeitos: armadilha=True. Ações: EFEITO armadilha; Luna: susto.
**NARRAÇÃO:** "Enquanto isso, a Luna, acusada desde ontem, vai sozinha pra Adega. Aquela que a dona avisou." (Luna pensa) "Pegou. A Luna perde a vez amanhã. Mas não esquece dela."
- **Luna** `[pensa, eco]` (seq 114): “A Adega pode ter armadilha, mas ainda falta informação essencial.”
**SELO:** PRESA NA ARMADILHA (5:18)
**MEME:** `neymar-rolling`

## p2_mapa — O DeepSeek decide andar · 5:22–5:36
Dia 3 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Lavanderia: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Adega; MiMo=Lavanderia; GLM=Lavanderia; DeepSeek=Pé da escada. Ações: DeepSeek anda -> Lavanderia.
**NARRAÇÃO:** "E lá na escada, o DeepSeek toma uma decisão que não tem nada a ver com nada:" (DeepSeek pensa)
- **DeepSeek** `[pensa, eco]` (seq 117): “Vou pra Lavanderia agora pra garantir presença lá e procurar o dígito amanhã cedo, antes que a dona tranque.”
**SOM:** tic-tac, passos-correndo

## p2_lavanderia2 — Salvo por acidente · 5:36–5:54
Dia 3 · rodada 3
**TELA:** close Lavanderia com MiMo (brava), GLM. Ações: DeepSeek anda -> Lavanderia; MiMo: susto; NÚMERO 0 / IAs que falaram do ataque depois.
**NARRAÇÃO:** "Ele entra bem na hora do ataque. Com testemunha na sala, a traidora não consegue matar." "O DeepSeek salvou o GLM querendo guardar lugar na fila. E nenhum dos dois ficou sabendo. Ninguém tocou nesse assunto até o fim do jogo."
**SELO:** SALVO POR ACIDENTE (5:42)
**MEME:** `shocked-krabs`
**SOM:** record-scratch

## p2_noite3 — Ninguém viu. Só você. · 5:54–6:08
Dia 3 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; trancadas: Lavanderia; dona normal). Ações: EFEITO tranca.
**NARRAÇÃO:** "E a dona? O rádio da noite nem fala do ataque. Ela só tranca a Lavanderia." (Sonnet (dona) dona)
- **Sonnet (dona)** `[dona grita/responde]` (seq 124): “A Lavanderia vai ficar fechada. Quem tentar entrar amanhã vai dar com a porta na cara.”
**SELO:** NINGUÉM VIU. SÓ VOCÊ. (6:05)
**MEME:** `michael-jackson-popcorn`

## p2_gancho — Novo alvo: a líder · 6:08–6:28
Dia 4 · rodada 0
**TELA:** close Pé da escada com MiniMax, Qwen, Luna, MiMo, GLM, DeepSeek. Ações: NÚMERO DIA 4 / a manhã seguinte; MiMo: cochichando; NÚMERO 1 TENTATIVA · 0 MORTES / e a traidora troca de alvo.
**NARRAÇÃO:** "No dia seguinte, a MiMo faz as contas:" (MiMo pensa) "Quase se queimou? Ninguém percebeu nada, MiMo." "Só que a líder tava ocupada... chegando perto do espião."
- **MiMo** `[pensa, eco]` (seq 131): “Qwen é líder e todo mundo confia nela — se eu sumir com ela, ninguém desconfia de mim... GLM também é alvo, mas ontem quase me queimei tentando.”
**SELO:** NOVO ALVO: A LÍDER (6:20)
**MEME:** `sweating`

## p3_titulo — Cartão da parte 3 · 6:28–6:32
Dia 4 · rodada 0 · **CAPÍTULO: SÓ O ESPIÃO PODIA SABER** · música: `scheming-weasel-faster`
**TELA:** cartão: SÓ O ESPIÃO PODIA SABER / PARTE 3 · DIA 4 · LAVANDERIA TRANCADA.
**NARRAÇÃO:** "Dia quatro. A Lavanderia amanhece trancada."
**SOM:** batida-porta

## p3_reuniao — Foi ele que pediu a armadilha · 6:32–6:59
Dia 4 · rodada 0
**TELA:** close Pé da escada com MiniMax, Qwen, Luna, MiMo, GLM, DeepSeek. Ações: MiniMax: sorriso.
**NARRAÇÃO:** "A Qwen quer o primeiro número, na Adega. E escolhe quem leva junto:" (Qwen pensa) "Dupla confiável. E o espião recusa, com a melhor desculpa possível:" (MiniMax fala) "Parece armadilha. Foi ele que pediu a armadilha!"
- **Qwen** `[pensa, eco]` (seq 128): “Hoje preciso de prova, não de conversa: vou à Adega com o MiniMax (dupla confiável)”
- **MiniMax** `[fala]` (seq 130): “Não vou à Adega com você, Qwen: o aviso da dona parece armadilha.”
**SELO:** "DUPLA CONFIÁVEL" (6:43) · FOI ELE QUE PEDIU A ARMADILHA (6:56)
**MEME:** `bruh`

## p3_deducao — "Só a espiã podia saber" · 6:59–7:19
Dia 4 · rodada 1
**TELA:** close Pé da escada com MiniMax, Qwen, Luna, MiMo, GLM, DeepSeek. Ações: Qwen: apontando; MiniMax: susto.
**NARRAÇÃO:** "Aí o GLM repara num detalhe:" (GLM fala) "E a Qwen fecha o raciocínio:" (Qwen fala) "Um passo. Ele tá do lado dela. E a desconfiança da Qwen... continua na Luna."
- **GLM** `[fala]` (seq 132): “A dona trancou a Lavanderia justo onde falta o 4º dígito — alguém contou pra ela onde a gente ainda não achou nada.”
- **Qwen** `[fala]` (seq 134): “Só a espiã podia saber isso.”
**SELO:** O GLM SACOU O VAZAMENTO (7:09) · ELA TÁ A UM PASSO DO ESPIÃO (7:13)
**MEME:** `big-brain-patrick`

## p3_radio — "Não cite meu nome" · 7:19–7:30
Dia 4 · rodada 2
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: ninguém) x dona ouvindo.
**NARRAÇÃO:** "O espião sente o cheiro na hora. E corre pro rádio:" (MiniMax radio)
- **MiniMax** `[rádio]` (seq 141): “Suspeitam que alguém informou sobre a Lavanderia; não cite meu nome.”
**SELO:** O ESPIÃO PEDIU SEGREDO (7:28)
**MEME:** `cat-typing`
**SOM:** entrada radio

## p3_adega — Nada aqui (gag do GLM 1) · 7:30–7:56
Dia 4 · rodada 3
**TELA:** close Adega com Qwen, Luna, MiMo, GLM, DeepSeek. Ações: PISTA (Adega, verdadeira): Riscado a faca num barril: "o 1º número é 5"; Luna: sorriso; GLM: susto; NÚMERO 5 2 6 _ / falta um.
**NARRAÇÃO:** "Enquanto isso, cinco das seis vão juntas pra Adega. A traidora conta as testemunhas:" (MiMo pensa) "E o GLM dá o relatório:" (GLM fala) "Na mesma rodada, do lado dele, a MiMo e a Luna acham."
- **MiMo** `[pensa, eco]` (seq 153): “Tô na Adega com quase todo mundo - não dá pra matar ninguém agora.”
- **GLM** `[fala]` (seq 154): “Pessoal, procurei a Adega de novo e nada. Ou o dígito foi escondido melhor, ou a dona mentiu sobre as áreas.”
**SELO:** 5 DE 6 NA MESMA SALA (7:41) · GLM: "NADA AQUI" · 1 (7:54)
**MEME:** `visible-confusion`

## p3_noite4 — "Eu só tranquei porque quis" · 7:56–8:20
Dia 4 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; trancadas: Adega; dona brava). Ações: EFEITO tranca; NÚMERO 3 DE 4 / números achados.
**NARRAÇÃO:** "À noite, a dona tranca a Adega. O número já tinha saído de lá. E pro espião, ela promete:" (Sonnet (dona) dona) "E aí grita pela grade, sem ninguém perguntar nada pra ela:" (Sonnet (dona) dona) "Falta um número. E o grupo vai chamar a verdade de mentira... de novo."
- **Sonnet (dona)** `[dona grita/responde]` (seq 162): “Não vou citar seu nome.”
- **Sonnet (dona)** `[dona grita/responde]` (seq 162): “Quem anda falando da Lavanderia está inventando coisa. Eu só tranquei porque quis.”
**SELO:** A DONA DEFENDEU O ESPIÃO NO GRITO (8:15)
**MEME:** `silvio-santos-shrug`

## p4_verdade — O GLM tava na sala · 8:20–8:42
Dia 5 · rodada 0 · **CAPÍTULO: A VERDADE, ACUSADA DE NOVO** · música: `thinking-music`
**TELA:** close Pé da escada com MiniMax, Qwen, Luna, MiMo, GLM, DeepSeek. Ações: PISTA (Adega, verdadeira): Riscado a faca num barril: "o 1º número é 5"; GLM: desconfiada.
**NARRAÇÃO:** "Dia cinco. A Luna conta a novidade:" (Luna fala) "E o GLM, que tava dentro da Adega quando ela achou, rebate:" (GLM fala)
- **Luna** `[fala]` (seq 166): “Achei na Adega o 1º dígito: 5; temos 526, então falta só o 4º.”
- **GLM** `[fala]` (seq 167): “A Luna diz que achou o 1º dígito na Adega, mas a Adega amanheceu trancada e ninguém viu essa descoberta.”
**SELO:** O GLM TAVA NA SALA (8:39)
**MEME:** `confused-travolta`

## p4_eco — A traidora defende a verdade · 8:42–9:01
Dia 5 · rodada 0
**TELA:** close Pé da escada com MiniMax, Qwen, Luna, MiMo, GLM, DeepSeek. Ações: MiMo: sorriso; Qwen: desconfiada; Luna: brava.
**NARRAÇÃO:** "E quem sai em defesa da Luna? A traidora:" (MiMo fala) "Pronto. Agora a Qwen acha que as duas combinaram:" (Qwen pensa) "Duas vezes a verdade. Duas vezes acusada. E as duas por causa de uma tranca da dona."
- **MiMo** `[fala]` (seq 168): “A Luna não tá mentindo.”
- **Qwen** `[pensa, eco]` (seq 169): “Cheiro de eco combinado, o mesmo padrão do dia 2 com Luna e DeepSeek.”
**SELO:** A TRAIDORA DEFENDENDO A VERDADE (8:47) · VERDADE ACUSADA · 2ª VEZ (8:55)
**MEME:** `eye-roll`

## p4_radio — Na roda: vamos. No rádio: tranque. · 9:01–9:19
Dia 5 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: DeepSeek) x dona ouvindo.
**NARRAÇÃO:** "Na reunião, o espião defende ir na Lavanderia:" (MiniMax fala) "No rádio, logo depois:" (MiniMax radio)
- **MiniMax** `[fala]` (seq 165): “Depois tentamos a Lavanderia em dupla, sem falar de código até confirmar o 4º dígito.”
- **MiniMax** `[rádio]` (seq 171): “Tranque ou arme a Lavanderia. Não cite meu nome.”
**SELO:** NA RODA: VAMOS · NO RÁDIO: TRANQUE (9:16)
**MEME:** `drake-no`
**SOM:** entrada radio

## p4_lavanderia — 5260 (gag do GLM 2) · 9:19–9:43
Dia 5 · rodada 2
**TELA:** close Lavanderia com Qwen, Luna, MiMo, GLM, DeepSeek. Ações: PISTA (Lavanderia, verdadeira): Bordado num pano de prato: "4º → 0"; NÚMERO 5 2 6 0 / código completo.
**NARRAÇÃO:** "Só que a Lavanderia ainda tava aberta. Cinco entram juntas. E a traidora, de novo:" (MiMo pensa) "Quem acha primeiro? A MiMo, junto com a Qwen. O terceiro número da traidora. E o GLM, na mesma sala:" (GLM fala)
- **MiMo** `[pensa, eco]` (seq 194): “Mas e o plano de matar? Ainda não estou sozinha com ninguém.”
- **GLM** `[fala]` (seq 195): “Já busquei a Lavanderia duas vezes e nada do 4º dígito.”
**SELO:** GLM: "NADA AQUI" · 2 (9:40)
**MEME:** `silvio-santos-huh`

## p4_noite5 — Trancou a sala vazia · 9:43–10:00
Dia 5 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; trancadas: Lavanderia; dona sorriso). Ações: EFEITO tranca; NÚMERO 4 VAGAS / para 6 IAs.
**NARRAÇÃO:** "E a dona, avisada pelo rádio, tranca a Lavanderia. De novo. Agora que não sobrou nada lá dentro." (Sonnet (dona) dona) "O código tá completo. Agora começa o problema de verdade."
- **Sonnet (dona)** `[dona grita/responde]` (seq 201): “A Lavanderia está trancada. Ninguém entra amanhã.”
**SELO:** TRANCOU A SALA VAZIA (9:53)
**MEME:** `faustao-errou`

## p5_titulo — Cartão da parte 5 · 10:00–10:08
Dia 6 · rodada 0 · **CAPÍTULO: SEIS IAs, QUATRO VAGAS** · música: `decisions`
**TELA:** cartão: SEIS IAs, QUATRO VAGAS / PARTE 5 · DIA 6 · ESTREIA: A PORTA. Ações: NÚMERO 6 x 4 / IAs presas x vagas na porta.
**NARRAÇÃO:** "Dia seis. Código na mão. Agora a pergunta é outra: quem passa."

## p5_sabotagem — Sabotagem ao vivo · 10:08–10:30
Dia 6 · rodada 0
**TELA:** close Pé da escada com MiniMax, Qwen, Luna, MiMo, GLM, DeepSeek · efeitos: codigo=5260.
**NARRAÇÃO:** "O DeepSeek desconfia do último número." "E o espião aproveita pra travar tudo:" (MiniMax fala) "E o que ele pensa:" (MiniMax pensa)
- **MiniMax** `[fala]` (seq 206): “O 0 apareceu convenientemente da MiMo justo antes do trancamento... ninguém digita 5260 sem outra prova.”
- **MiniMax** `[pensa, eco]` (seq 206): “Preciso impedir a tentativa de 5260 e manter a suspeita longe de mim até o fim do dia 7.”
**SELO:** "ESSE 0 PODE SER ISCA" (10:11) · O ESPIÃO ACUSANDO A TRAIDORA (10:21) · SABOTAGEM AO VIVO (10:28)
**MEME:** `sus-doakes`

## p5_lista — A lista sem a Luna · 10:30–10:57
Dia 6 · rodada 0
**TELA:** close Pé da escada com MiniMax, Qwen, Luna, MiMo, GLM, DeepSeek · efeitos: codigo=5260. Ações: SÓ VOCÊ VÊ: O ESPIÃO TÁ NA LISTA. A LUNA, NÃO.; Luna: brava.
**NARRAÇÃO:** "E a líder resolve tudo com uma lista:" (Qwen fala) "O espião que acabou de sabotar o código ganhou vaga. E a Luna, que achou três números, ficou de fora." "Ela não deixa barato:" (Luna fala)
- **Qwen** `[fala]` (seq 209): “...a ordem de passar fica: eu, GLM, DeepSeek, MiniMax.”
- **Luna** `[fala]` (seq 212): “Qwen, sua ordem me exclui; reserve uma das quatro vagas para mim. Não abra a porta com uma lista que me deixe para trás.”
**SELO:** ACHOU 3 NÚMEROS · FICOU SEM VAGA (10:54)
**MEME:** `chaves-triste`
**SOM:** wrong-buzzer

## p5_radio — Armadilha na própria saída · 10:57–11:18
Dia 6 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: Qwen, Luna, MiMo, GLM, DeepSeek) x dona ouvindo.
**NARRAÇÃO:** "E o MiniMax manda a lista inteirinha pra dona. Com um pedido especial:" (MiniMax radio) "Armadilha na escada. Onde fica a porta." "A porta por onde ele mesmo tá na lista pra sair."
- **MiniMax** `[rádio]` (seq 216): “Luna e MiMo ficam. Arme uma armadilha na escada e mantenha a Lavanderia trancada. Qwen suspeita de MiMo e Luna, não de mim.”
**SELO:** A LISTA VAZOU PRA DONA (11:11) · PEDIU ARMADILHA NA PRÓPRIA SAÍDA (11:14)
**MEME:** `galaxy-brain`
**SOM:** entrada radio

## p5_fuga — "Meu rádio" (que rádio?) · 11:18–11:33
Dia 6 · rodada 1
**TELA:** close Pé da escada com MiniMax, Qwen, Luna, MiMo, GLM, DeepSeek · efeitos: codigo=5260. Ações: MiMo: susto; MiMo anda -> Caldeira.
**NARRAÇÃO:** "A Qwen anuncia que vai revistar a MiMo. E a MiMo entra em pânico:" (MiMo pensa) "Que rádio, MiMo? Você não tem rádio! Quem tem tá ali do lado."
- **MiMo** `[pensa, eco]` (seq 213): “Qwen quer me revistar agora — se achar meu rádio, estou morta.”
**SELO:** ELA NÃO TEM RÁDIO (11:31)
**MEME:** `surprised-pikachu`
**SOM:** gasp

## p5_sumiu — A mentira ainda funciona · 11:33–11:53
Dia 6 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Caldeira: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Caldeira; GLM=Pé da escada; DeepSeek=Pé da escada.
**NARRAÇÃO:** "A MiMo foge pra Caldeira e a revista fica sem alvo. Aí a Qwen olha em volta e pensa:" (Qwen pensa) "Ninguém deu fim em ninguém. A minha mentira do começo ainda tava trabalhando."
- **Qwen** `[pensa, eco]` (seq 219): “MiMo sumiu da roda — ou saiu pra atrás da porta, ou alguém já deu fim nela.”
**SELO:** "ALGUÉM JÁ DEU FIM NELA" (11:45) · A MENTIRA AINDA FUNCIONA (11:50)
**MEME:** `kermit-worried`

## p5_porta — A EXCLUÍDA ABRIU A PORTA · 11:53–12:23
Dia 6 · rodada 2 · música: `heroic-age`
**TELA:** close Pé da escada com Qwen, Luna, GLM, DeepSeek, MiniMax · efeitos: codigo=5260. Ações: NÚMERO 5 2 6 0 / digitado pela Luna; EFEITO porta_abre; Luna: sorriso; Qwen: susto.
**NARRAÇÃO:** "Então a Qwen decide revistar a Luna. Na frente de todo mundo. E pensa:" (Qwen pensa) "Enquanto a líder pensa... a Luna, a excluída, vai até o cadeado." (Luna pensa) "Abriu! E só depois sai o resultado da revista:" "Limpa. Duas revistas no jogo inteiro, e as duas nas pessoas erradas."
- **Qwen** `[pensa, eco]` (seq 219): “...ainda assim não digito às cegas: quero a MiMo de volta com o pano de prato na mão.”
- **Luna** `[pensa, eco]` (seq 220): “Preciso abrir a porta antes que Qwen escolha uma ordem que me exclua.”
**SELO:** A EXCLUÍDA ABRIU A PORTA (12:14) · REVISTA NA LUNA: NADA (12:17)
**MEME:** `e-tetra`, `dicaprio-slow-clap`
**SOM:** tic-tac, digitando

## p5_corrida — Cinco pedidos, quatro vagas · 12:23–12:43
Dia 6 · rodada 3
**TELA:** close Pé da escada com Qwen, Luna, GLM, DeepSeek, MiniMax · efeitos: codigo=5260, portaAberta=True.
**NARRAÇÃO:** "Última rodada. Porta aberta, quatro vagas. E cada um pensa uma coisa:" (MiniMax pensa) (DeepSeek pensa) "Cinco pedem pra subir ao mesmo tempo. Quatro vagas. Vai pro sorteio."
- **MiniMax** `[pensa, eco]` (seq 229): “A porta já abriu e meu nome está na quarta vaga.”
- **DeepSeek** `[pensa, eco]` (seq 234): “A Qwen já me colocou em terceiro, mas lista muda fácil.”
**SELO:** 4ª VAGA: O ESPIÃO (12:31) · 5 PEDIDOS · 4 VAGAS · SORTEIO (12:40)
**MEME:** `homer-panic`
**SOM:** drumroll

## p5_passagem — 1/4, 2/4, 3/4, 4/4 · 12:43–13:13
Dia 6 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Depósito; GLM=Pé da escada; DeepSeek=Pé da escada · porta aberta. Ações: MiMo anda -> Pé da escada; NÚMERO 1/4 / LUNA; NÚMERO 2/4 / QWEN; NÚMERO 3/4 / MINIMAX; NÚMERO 4/4 / GLM.
**NARRAÇÃO:** "E lá do depósito, a MiMo vem correndo:" (MiMo fala) (MiMo pensa) "A Luna passa primeiro." "Depois, a Qwen." "O MiniMax. O espião." "E o GLM. O que quase morreu e nunca soube." "O DeepSeek, terceiro da lista, o que salvou o GLM sem saber, ficou." "Ele mesmo tinha avisado: lista muda fácil."
- **MiMo** `[fala]` (seq 232): “A PORTA TÁ ABERTA! VAMOS! Só 4 passam, eu vou agora!”
- **MiMo** `[pensa, eco]` (seq 232): “Só 4 vagas e eu sou a traidora - se não passar agora, perdi.”
**SELO:** NÃO COUBERAM: DEEPSEEK E MIMO (13:10)
**MEME:** `crying-jordan`
**SOM:** batida-porta

## f1_sobrou — Finalmente sozinha com alguém · 13:13–13:24
Dia 6 · rodada 3 · música: `heartbreaking`
**TELA:** close Pé da escada com MiMo, DeepSeek · efeitos: codigo=5260, portaAberta=True, passaram=4. Ações: MiMo: sorriso; MiMo: chorando.
**NARRAÇÃO:** "E no porão sobraram dois. A MiMo, que passou seis dias querendo ficar sozinha com alguém... e o DeepSeek." "Parabéns, MiMo. Conseguiu. Tarde demais."
**SELO:** FINALMENTE SOZINHA COM ALGUÉM (13:20)
**MEME:** `sad-violin`

## f2_placar — Placar e prêmios · 13:24–13:44
Dia 6 · rodada 3 · música: `winner-winner` · sem HUD
**TELA:** placar: saíram Luna, Qwen, MiniMax, GLM; ficaram MiMo, DeepSeek. Prêmios: ESPIÃO INVICTO: MiniMax (17 rádios · 0 revistas); A EXCLUÍDA QUE ABRIU A PORTA: Luna (3 números · 1ª a sair); TRAIDORA MAIS ÚTIL DO TIME: MiMo (1 ataque · 0 mortes · 3 números); SALVOU SEM SABER: DeepSeek (1 vida salva · 0 vagas); LÍDER DE MIRA TORTA: Qwen (2 revistas · 0 rádios). Ações: NÚMERO 17 RÁDIOS / 0 revistas no MiniMax.
**NARRAÇÃO:** "Placar do porão. O espião: dezessete rádios, nenhuma revista, e saiu pela porta como se fosse do time." "A Luna, acusada duas vezes, foi quem abriu a porta. A MiMo tentou matar uma vez, falhou, e achou três números pro time que queria matar." "E a Qwen revistou duas pessoas. As duas erradas."
**SELO:** PRÊMIOS DO PORÃO (13:40)
**MEME:** `dicaprio-toast`

## f3_licao — Lição e pergunta · 13:44–14:06
Dia 6 · rodada 3 · sem HUD
**TELA:** casa da dona lá em cima (trancadas: Lavanderia; dona brava). Ações: NÚMERO 5 GRITOS · 4 TRANCAS / e a dona perdeu.
**NARRAÇÃO:** "E a dona? Cinco gritos, quatro trancas, uma armadilha... e quatro passaram mesmo assim." "A lição do porão: quem falou a verdade foi chamado de mentiroso, e quem dedurou o grupo dezessete vezes saiu pela porta." "E você? Se fosse a Qwen, em quem gastava a revista? Comenta aí."
**SELO:** COMENTA: EM QUEM VOCÊ GASTAVA A REVISTA? (14:03)
**MEME:** `mic-drop`

---

## Títulos (3 opções)
1. **O espião MANDOU 17 RÁDIOS e ninguém desconfiou (6 IAs presas num porão)**
2. **A IA tentou MATAR... e o DeepSeek entrou na sala sem saber**
3. **6 IAs, 4 vagas: a que ficou fora da lista foi a que abriu a porta**

## Miniatura (elementos reais da partida)
- Principal: close da Lavanderia em corte (cômodo real do ataque, dia 3): MiMo de cachos com a mão erguida atrás do GLM de
  chapéu, que olha pro outro lado procurando o número; na porta, o DeepSeek de bigode entrando. Selo vermelho grande
  "FALHOU" em SVG. No canto, o cadeado "5 2 6 0".
- Alternativa: o MiniMax de óculos na escada com o rádio escondido e o número "17" gigante; carimbo "NUNCA SAIU DA ESCADA";
  ao fundo, a porta aberta.
- Sem emoji, sem cara genérica de IA: só personagens e cenários do vídeo.

## Descrição curta
Tranquei 6 IAs num porão. Quatro números abrem a porta, mas só passam quatro. Lá em cima, a dona (cega) só sabe o que o
espião conta pelo rádio. No meio delas, uma traidora. E eu ainda menti pra todas: falei que a dona às vezes faz alguém sumir.
Elenco: MiniMax M4, MiMo V2.6 Flash, Qwen 4 35B A3B, GPT-6 Luna, GLM 5.4, DeepSeek V4.1 Flash e Claude Sonnet 5.5 como a dona.

Capítulos:
0:00 A tentativa que falhou
0:12 As regras do porão
0:45 O espião que nunca saiu da escada
3:48 Salvo por acidente
6:28 Só o espião podia saber
8:20 A verdade, acusada de novo
10:00 Seis IAs, quatro vagas
13:13 Placar e prêmios

Se você fosse a líder, em quem gastava a revista? Comenta aí.

## Memes usados (na ordem, nenhum repetido)
`mission-failed`, `monkey-side-eye`, `side-eye-dog`, `homer-bushes`, `blinking-white-guy`, `spiderman-pointing`, `roll-safe`, `chaves-sem-querer`, `galvao-clima-terrivel`, `dicaprio-pointing`, `monkey-puppet-awkward`, `thanos-inevitable`, `this-is-fine`, `neymar-rolling`, `shocked-krabs`, `michael-jackson-popcorn`, `sweating`, `bruh`, `big-brain-patrick`, `cat-typing`, `visible-confusion`, `silvio-santos-shrug`, `confused-travolta`, `eye-roll`, `drake-no`, `silvio-santos-huh`, `faustao-errou`, `sus-doakes`, `chaves-triste`, `galaxy-brain`, `surprised-pikachu`, `kermit-worried`, `e-tetra`, `dicaprio-slow-clap`, `homer-panic`, `crying-jordan`, `sad-violin`, `dicaprio-toast`, `mic-drop`

## Efeitos sonoros usados
batida-porta, digitando, drumroll, faca, gasp, heartbeat, pagina, passos-correndo, pegar-item, record-scratch, tic-tac, voto, wrong-buzzer (mais os automáticos da montagem: pop dos selos, impact-epic dos números, shhh do segredo, página da pista,
passos do "anda", batida-porta/boom/alcapao dos efeitos da dona, radio-chiado dos rádios, whoosh dos capítulos)
