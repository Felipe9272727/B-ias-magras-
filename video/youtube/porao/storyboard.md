# O PORÃO — storyboard v2 (partida oficial, seed 7, código 5260)

Fonte dos dados: `escape/logs/partida_oficial.json`. Roteiro em dados (o que a montagem lê): `video/roteiro/roteiro_porao.py`.
Contrato: `video/youtube/porao/ESQUEMA.md`. Base: `video/youtube/porao/pacote_roteiro.md`. v1 (15:00, nota 6,6):
`roteiro_porao_v1.py`, `avaliacao_v1.md`, `minutagem_v1.txt`.
Duração estimada: **11:52** (mesma conta da montagem; voz do cache do ElevenLabs quando o texto não mudou, texto novo
a 13,8 caracteres/s, o ritmo real do narrador na v1).

## O que mudou da v1 para a v2
- 15:00 → ~11:50, 53 → 44 cenas. Nenhuma cena de fala passa de ~25 s; citações de no máximo ~30 palavras, quase sempre 1 por cena.
- Regras em 3 cenas (~19 s): porta/4 vagas, dona cega + espião, traidora + a minha mentira (fundidas).
- Noite 1 + acusação viraram ~25 s (tranca no mapa + close rápido); Adega + noite 4 viraram ~27 s (mapa com as 5 entrando e
  "4 TESTEMUNHAS"); a parte 4 virou 1 min (sem a fila na escada: close, rádio, mapa).
- Telas variadas: mais `corte` com posições do log e destaque, closes só nos cômodos onde as IAs estavam, menos atores por close;
  nunca 2 cenas seguidas com o mesmo tipo de tela no mesmo lugar.
- O contador RÁDIOS do HUD vira personagem: "olha o contador" no 1º, no 6º, no 9º e no 17º rádio (que chega depois da porta abrir).
- O espião (MiniMax) aparece em todas as partes; DeepSeek ganha a gag "do lado dela? Nada" antes de não caber na porta.
- Fechamento em ~20 s no placar: quem sobrou, "17 RÁDIOS · 0 REVISTAS", lição em 1 frase, pergunta. Não termina na dona.
- 25 memes (~2,1/min, nenhum repetido); fechamentos de cena variados (selo, número, som, frase, meme), não sempre selo+meme.

## Como ler
- Cada cena: `## id — título · início–fim` (minutagem estimada), dia/rodada do HUD, **TELA**, **NARRAÇÃO** (texto do narrador
  entremeado com quem fala, na ordem), as citações com o seq do log, **SELO** (com o tempo em que entra), **MEME**, **SOM**.
- Narrador = eu, o dono do canal, em 1ª pessoa ("eu tranquei", "eu menti"). Sem legenda de narrador.
- Toda fala/pensamento/rádio/recado foi copiado do log (cortes com "..."). Pensamento = voz normal com ECO, nunca sussurro.
- Únicas mudanças nas citações: gênero do MiniMax e do GLM (o log chama todos de "ela"): seq 86 "revistar o GLM",
  seq 115 "a dona levou ele", seq 128 "com o MiniMax (dupla confiável)".
- Nenhum emoji em selo, número, prêmio ou título (tudo SVG).

## Personagens fixos (arco)
- **MiMo — a vilã.** A traidora que passa seis dias querendo "ficar sozinha com alguém"; tenta matar o GLM e falha por acidente;
  acha 3 dos 4 números pro time que queria matar; no fim sobra sozinha... com o DeepSeek ("FINALMENTE SOZINHA COM ALGUÉM").
- **DeepSeek — o azarado.** Acha o primeiro número e é chamado de mentiroso; salva o GLM sem saber; fica do lado da MiMo
  enquanto ela acha número ("do lado dela? Nada", duas vezes); é o 3º da lista e não cabe na porta ("lista muda fácil").
- **MiniMax — o segredo do espectador.** O espião que promete cobrir a Lavanderia e nunca pisa em cômodo nenhum; o contador
  de rádios sobe a cada parte até 17; pede armadilha onde diz que vai; recusa ir "porque parece armadilha"; sai pela porta
  sem ser revistado.
- **Luna — a heroína.** Acha números e é acusada de mentir duas vezes; cai na armadilha; fica fora da lista da líder... e é ela
  que digita o código e abre a porta.
- Apoio: **Qwen** (a líder que chega a um passo do espião e revista as duas pessoas erradas), **GLM** (o alvo que nunca soube),
  **dona Sonnet** (cega; grita "aí em cima" pra quem tá no porão e protege o espião no grito).

## Plantar e colher
| Planta (onde) | Colhe (onde) |
|---|---|
| Abertura: a tentativa de assassinato que falha, "já volto nela" (a1_abertura) | Replay com o plano e o DeepSeek entrando (p2_lavanderia1 a p2_lavanderia2) |
| "Quem enxerga por ela é o espião, o MiniMax" (r2_espiao) + contador RÁDIOS no HUD | "Olha o contador": 1 (p1_radio1), 6 (p1_noite2), 9 (p2_noite3), 17 (p5_aberta); "17 RÁDIOS · 0 REVISTAS" (f1_placar) |
| A minha mentira: "a dona faz gente sumir" (r3_traidora) | Vira álibi da MiMo (p2_lavanderia1); a Qwen acha que "alguém já deu fim nela" (p5_sumiu) |
| "Guarda essa promessa": o espião vai cobrir a Lavanderia (p1_reuniao) | Nunca foi: "0 CÔMODOS" (p1_mapa) |
| "Anota esse desejo dela": ficar sozinha com alguém (p1_reuniao) | "4 TESTEMUNHAS" (p3_adega) e "FINALMENTE SOZINHA COM ALGUÉM" (f1_placar) |
| "Amanhã isso vira prova de crime": pista verdadeira do Depósito (p1_deposito) | A verdade acusada (p1_acusacao) e "VERDADE ACUSADA · 2ª VEZ" (p4_eco) |
| "Guarda essa armadilha": o espião pede armadilha na Adega (p1_radio2) | A Luna cai nela (p2_adega); ele recusa a Adega "porque parece armadilha" (p3_reuniao) |
| "Anota esse padrão": a traidora acha número (p1_caldeira) | Acha o 1º (p3_adega) e o último, "o terceiro dela" (p4_resumo); prêmio (f1_placar) |
| "Guarda essa tranca": Lavanderia trancada (p2_noite3) | O GLM: "alguém contou pra ela" e a Qwen a um passo do espião (p3_deducao) |
| "Não esquece dela": Luna presa (p2_adega) | Fora da lista (p5_lista) e abre a porta (p5_porta) |
| "Guarda essa frase": "não abra a porta com uma lista que me deixe para trás" (p5_lista) | Ela mesma abre (p5_porta) e sai em 1º (p5_passagem) |
| DeepSeek "do lado dela? Nada" (p3_adega, p4_resumo) e "lista muda fácil" (p5_corrida) | Ele é o que não cabe (p5_passagem) e sobra com a MiMo (f1_placar) |

## Estrutura
| Tempo | Parte (título-história) | Protagonista | Número na tela | Gancho / fecho |
|---|---|---|---|---|
| 0:00 | Abertura no clímax: a tentativa que falha | MiMo / DeepSeek | — | "Já volto nela." |
| 0:15 | O PORÃO + regras (porta, dona e espião, traidora e mentira) | — | 6 IAs · 4 VAGAS | "falei que a dona faz gente sumir" |
| 0:40 | 1. O ESPIÃO QUE NUNCA SAIU DA ESCADA (dias 1-2) | MiniMax | 0 CÔMODOS, 6 RÁDIOS · 0 SUSPEITAS | "Amanhã tem eleição. E aquela cena do começo." |
| 3:07 | 2. SALVO POR ACIDENTE (dia 3) | MiMo / DeepSeek | 3 x 2 x 1, 0, DIA 4 | "...chegando perto do espião." (ba-dum-tss) |
| 5:46 | 3. SÓ O ESPIÃO PODIA SABER (dia 4) | Qwen / MiniMax | 4 TESTEMUNHAS | "vai chamar a verdade de mentira... de novo." |
| 7:10 | 4. A VERDADE, ACUSADA DE NOVO (dia 5, 1 min) | Luna / MiMo | 5 2 6 0 | "Agora começa o problema de verdade." |
| 8:10 | 5. SEIS IAs, QUATRO VAGAS (dia 6) — **melhor momento no último quarto (a porta abre às 9:50)** | Luna | 6 x 4, 5 2 6 0, 1/4 a 4/4 | "lista muda fácil" |
| 11:32 | Fechamento no placar: quem sobrou, prêmios, 17 RÁDIOS · 0 REVISTAS, lição, pergunta | todos | 17 RÁDIOS · 0 REVISTAS | pergunta ao público |

## Pendências e avisos para a montagem
- Todas as músicas usadas já estão em `public/music/` (hitman, ghost-story, sneaky-snitch, investigations, graveyard-shift,
  darkest-child, scheming-weasel-faster, thinking-music, decisions, heroic-age, winner-winner).
- Voz: 35 trechos novos (~1.750 caracteres); o resto reaproveita o cache da v1 (cache pelo texto exato).
- Rádios novos (texto do log, cortados): seq 122 "...Arme a Lavanderia e mantenha a Adega perigosa." (p2_noite3) e seq 227
  "...impeça a abertura hoje." (p5_aberta). Recado da dona cortado do seq 38 (p1_noite1).
- p5_aberta é a mesma rodada de p5_porta vista no mapa, com a porta aberta: a revista da Luna e o 17º rádio saem depois da porta.
- Pronúncia a conferir no Scribe: "5260", "MiMo", "GLM", "DeepSeek", "MiniMax", "dezessete".
- `sem_hud=True` em títulos das partes 2 e 4, regras, eleição (para não entregar a líder antes do voto) e placar.
- O HUD da abertura (dia 3) é um flash do meio do jogo.
- Validação rodada: esquema ok; 44 citações conferidas no log; 25 memes sem repetição, todos no catálogo e fora da lista
  proibida; sfx existem; nunca 2 cenas seguidas com o mesmo tipo de tela no mesmo lugar; nenhum trecho > 15 s sem efeito;
  `build_timeline_porao.py --contar`: 44 cenas, 0 overlays cortados.

---

## a1_abertura — Sozinha com a vítima · 0:00–0:15
Dia 3 · rodada 3 · música: `hitman`
**TELA:** close Lavanderia com MiMo, GLM. Ações: MiMo: desconfiada; DeepSeek anda -> Lavanderia; MiMo: susto.
**NARRAÇÃO:** "Seis IAs num porão. Uma é assassina... e tá sozinha com a vítima." (MiMo pensa) "Aí entra o DeepSeek, procurando um número. Já volto nela."
- **MiMo** `[pensa, eco]` (seq 115): “É agora ou nunca: tô sozinha com GLM na Lavanderia.”
**SELO:** TENTATIVA DE ASSASSINATO: FALHOU (0:10)
**MEME:** `mission-failed`
**SOM:** heartbeat, record-scratch

## a2_titulo — O PORÃO (pedido do público) · 0:15–0:21
Dia 1 · rodada 0 · música: `ghost-story` · sem HUD
**TELA:** cartão: O PORÃO / 6 IAs · 1 ESPIÃO · 1 TRAIDORA · 4 VAGAS.
**NARRAÇÃO:** "Vocês pediram traição com regra simples. Então eu tranquei seis IAs num porão."
**SOM:** entrada porta

## r1_porta — Regra: 4 números, 4 vagas · 0:21–0:26
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação da regra 'porta'. Ações: NÚMERO 6 IAs · 4 VAGAS / duas ficam no porão.
**NARRAÇÃO:** "Quatro números, um em cada cômodo, abrem a porta. Só passam quatro."

## r2_espiao — Regra: a dona cega e o espião · 0:26–0:32
Dia 1 · rodada 0 · sem HUD
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: ninguém) x dona ouvindo.
**NARRAÇÃO:** "Lá em cima, a dona é cega: quem enxerga por ela é o espião, o MiniMax."
**SOM:** entrada radio

## r3_traidora — Regra: a traidora e a minha mentira · 0:32–0:40
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação da regra 'traidora'. Ações: SÓ VOCÊ VÊ: MENTIRA MINHA · SÓ A TRAIDORA SABE.
**NARRAÇÃO:** "E a MiMo é a traidora: sozinha com alguém, ela mata." "E eu menti: falei que a dona faz gente sumir."
**SOM:** faca

## p1_reuniao — "Eu cubro a Lavanderia" · 0:40–1:01
Dia 1 · rodada 0 · **CAPÍTULO: O ESPIÃO QUE NUNCA SAIU DA ESCADA** · música: `sneaky-snitch`
**TELA:** close Pé da escada com Luna, MiniMax, MiMo. Ações: MiniMax: sorriso.
**NARRAÇÃO:** "E o primeiro a escolher um cômodo é justo o espião:" (MiniMax fala) "E a traidora já sabe o que quer do jogo:" (MiMo pensa) "Anota esse desejo dela."
- **MiniMax** `[fala]` (seq 5): “Concordo com a divisão; eu cubro a Lavanderia e depois a gente compara tudo antes de tocar na porta.”
- **MiMo** `[pensa, eco]` (seq 4): “Depois preciso encontrar um jeito de ficar sozinha com a mais confiável do grupo.”
**SELO:** GUARDA ESSA PROMESSA (0:50)

## p1_radio1 — O primeiro rádio (olha o contador) · 1:01–1:18
Dia 1 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: ninguém) x dona ouvindo.
**NARRAÇÃO:** "Primeira rodada, e ele já liga o rádio. Olha o contador ali em cima:" (MiniMax radio) "Ele fala dele mesmo na terceira pessoa. E sabe onde ele tava nessa hora?"
- **MiniMax** `[rádio]` (seq 14): “Luna coordena; Qwen vai à Caldeira, GLM à Adega e MiniMax à Lavanderia.”
**SELO:** FALA DELE MESMO NA 3ª PESSOA (1:13)
**SOM:** entrada radio

## p1_mapa — Nunca saiu da escada · 1:18–1:29
Dia 1 · rodada 1
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Caldeira; Luna=Depósito; MiMo=Depósito; GLM=Adega; DeepSeek=Depósito. Ações: NÚMERO 0 CÔMODOS / visitados pelo MiniMax na partida toda.
**NARRAÇÃO:** "Na escada. Parado." "E eu já adianto: o MiniMax não pisou em cômodo nenhum. O jogo inteiro."
**SELO:** IA COBRIR A LAVANDERIA · NUNCA FOI (1:20)
**MEME:** `homer-bushes`

## p1_deposito — Procurar pra parecer normal · 1:29–1:48
Dia 1 · rodada 2
**TELA:** close Depósito com Luna, MiMo, DeepSeek. Ações: PISTA (Depósito, verdadeira): Etiqueta velha presa numa caixa de ferramentas: "2º = 2"; Luna: sorriso; DeepSeek: sorriso.
**NARRAÇÃO:** "No depósito, a traidora tá com a Luna e o DeepSeek, o desconfiado. E pensa:" (MiMo pensa) "Quem acha são os outros dois." "Pista verdadeira. Guarda ela, porque amanhã isso vira prova de crime."
- **MiMo** `[pensa, eco]` (seq 19): “Tô no Depósito com Luna e DeepSeek. Vou procurar o dígito aqui pra parecer normal.”
**SOM:** pegar-item

## p1_noite1 — "Aí em cima?" Elas tão no porão · 1:48–1:59
Dia 1 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Depósito: MiniMax=Pé da escada; Qwen=Depósito; Luna=Caldeira; MiMo=Pé da escada; GLM=Adega; DeepSeek=Depósito. Ações: EFEITO tranca.
**NARRAÇÃO:** "À noite, a dona tranca o Depósito. E grita:" (Sonnet (dona) dona) "Aí em cima? Dona, elas tão no porão."
- **Sonnet (dona)** `[dona grita/responde]` (seq 38): “Quem estiver aí em cima: o Depósito não é o lugar.”
**MEME:** `blinking-white-guy`

## p1_acusacao — A verdade vira prova de crime · 1:59–2:13
Dia 2 · rodada 0 · música: `investigations`
**TELA:** close Pé da escada com Luna, Qwen, DeepSeek. Ações: Qwen: desconfiada; Qwen: apontando; Luna: susto; DeepSeek: susto.
**NARRAÇÃO:** "No dia seguinte, quem achou o número certo virou suspeito. A Qwen:" (Qwen pensa) "Os dois falaram igual porque viram a mesma coisa, Qwen."
- **Qwen** `[pensa, eco]` (seq 45): “Duas falas idênticas sem prova é o primeiro fio de espiã.”
**SELO:** ACUSADOS POR ACHAR A PISTA (2:09)
**MEME:** `spiderman-pointing`

## p1_radio2 — Armadilha onde disse que ia · 2:13–2:29
Dia 2 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: MiMo, DeepSeek) x dona ouvindo.
**NARRAÇÃO:** "Na reunião, o MiniMax diz que hoje vai na Adega. Aí liga o rádio:" (MiniMax radio) "Relaxa: ele não foi. Mas guarda essa armadilha."
- **MiniMax** `[rádio]` (seq 53): “Qwen e eu vamos para a Adega... Tranque ou arme a Adega e tente separar Qwen de mim.”
**SELO:** PEDIU ARMADILHA ONDE DISSE QUE IA (2:24)
**MEME:** `roll-safe`
**SOM:** entrada radio

## p1_caldeira — A traidora ajudando o time · 2:29–2:48
Dia 2 · rodada 3
**TELA:** close Caldeira com MiMo, GLM, DeepSeek. Ações: MiMo: desconfiada; PISTA (Caldeira, verdadeira): Escrito com fuligem atrás da caldeira: "3º dígito: 6"; MiMo: sorriso.
**NARRAÇÃO:** "Na Caldeira, a MiMo procura uma chance. Só tem um probleminha:" (MiMo pensa) "Então ela faz o quê? Procura. E acha." "A assassina achando número pro time que ela quer matar. Anota esse padrão."
- **MiMo** `[pensa, eco]` (seq 69): “Tô na Caldeira com GLM e DeepSeek — não dá pra matar agora com duas pessoas aqui.”
**SELO:** TESTEMUNHA DEMAIS (2:40)
**MEME:** `chaves-sem-querer`
**SOM:** tic-tac

## p1_noite2 — A Adega armada · 6 rádios · 2:48–3:07
Dia 2 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; dona sorriso). Ações: EFEITO armadilha; NÚMERO 6 RÁDIOS · 0 SUSPEITAS / ninguém no porão desconfia do espião.
**NARRAÇÃO:** "E a dona obedece o espião: arma a Adega. Quem entrar primeiro fica preso e perde a vez." (Sonnet (dona) dona) "Olha o contador: seis rádios. E ninguém no porão desconfia do MiniMax." "Amanhã tem eleição. E aquela cena do começo."
- **Sonnet (dona)** `[dona grita/responde]` (seq 77): “Quem entrar na Adega hoje vai se arrepender.”

## p2_titulo — Cartão da parte 2 · 3:07–3:14
Dia 3 · rodada 0 · **CAPÍTULO: SALVO POR ACIDENTE** · música: `graveyard-shift` · sem HUD
**TELA:** cartão: SALVO POR ACIDENTE / PARTE 2 · DIA 3 · ESTREIA: A LÍDER E A REVISTA.
**NARRAÇÃO:** "Dia três: eleição. A líder é a única que pode revistar alguém atrás do rádio."

## p2_eleicao — Falou Qwen, votou MiMo · 3:14–3:37
Dia 3 · rodada 0 · sem HUD
**TELA:** urna da eleição (MiniMax->MiMo, Qwen->MiMo, Luna->Qwen, MiMo->Qwen, GLM->Qwen, DeepSeek->Luna); vence Qwen. Ações: NÚMERO 3 x 2 x 1 / Qwen · MiMo · Luna.
**NARRAÇÃO:** "Na reunião, o espião apoia a Qwen:" (MiniMax fala) "Na hora do voto, ele pensa:" (MiniMax pensa) "A própria Qwen também votou na MiMo. E ganhou mesmo assim."
- **MiniMax** `[fala]` (seq 81): “Concordo com a Qwen: ela é cautelosa, deve ser nossa líder”
- **MiniMax** `[pensa, eco]` (seq 86): “Vou puxar a eleição para MiMo, que hoje quer revistar o GLM e não demonstrou suspeita de mim.”
**SELO:** NA RODA: "QWEN LÍDER" (3:21) · NO VOTO: MIMO (3:30) · O ESPIÃO VOTOU NA TRAIDORA (3:32)
**MEME:** `dicaprio-pointing`
**SOM:** voto

## p2_revista — A primeira revista · 3:37–3:55
Dia 3 · rodada 2
**TELA:** revista: Qwen revista DeepSeek no Pé da escada -> nada.
**NARRAÇÃO:** "A Qwen passou a reunião jurando revistar a Luna. A Luna saiu da sala. Então ela revista... o DeepSeek." "E quem tava do lado, assistindo de camarote?" "Ele ainda conta pra dona:" (MiniMax radio)
- **MiniMax** `[rádio]` (seq 122): “Qwen é a líder e já revistou DeepSeek, sem achar nada.”
**SELO:** REVISTA NO DEEPSEEK: NADA (3:46) · O ESPIÃO TAVA NA SALA (3:49)
**MEME:** `monkey-puppet-awkward`
**SOM:** drumroll

## p2_lavanderia1 — A mentira vira álibi · 3:55–4:14
Dia 3 · rodada 3 · música: `darkest-child`
**TELA:** close Lavanderia com MiMo, GLM. Ações: MiMo: desconfiada.
**NARRAÇÃO:** "Última rodada. A MiMo e o GLM, sozinhos na Lavanderia. O plano dela:" (MiMo pensa) "Nunca aconteceu, MiMo. É a mentira que eu contei lá no começo. Virou álibi."
- **MiMo** `[pensa, eco]` (seq 115): “Se eu matar agora e esconder o corpo aqui... as outras vão achar que a dona levou ele, igual já aconteceu antes.”
**SELO:** A MINHA MENTIRA VIROU ÁLIBI (4:09)
**MEME:** `thanos-inevitable`
**SOM:** heartbeat

## p2_adega — Luna na armadilha · 4:14–4:31
Dia 3 · rodada 3
**TELA:** close Adega com Luna · efeitos: armadilha=True. Ações: SÓ VOCÊ VÊ: A ARMADILHA TÁ ARMADA; EFEITO armadilha; Luna: susto.
**NARRAÇÃO:** "Enquanto isso, a Luna, acusada desde ontem, vai sozinha pra Adega. Aquela que a dona avisou." (Luna pensa) "Pegou. A Luna perde a vez amanhã. Mas não esquece dela."
- **Luna** `[pensa, eco]` (seq 114): “A Adega pode ter armadilha, mas ainda falta informação essencial.”
**MEME:** `neymar-rolling`

## p2_mapa — O GLM não faz ideia; o DeepSeek anda · 4:31–4:52
Dia 3 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Lavanderia: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Caldeira; MiMo=Lavanderia; GLM=Lavanderia; DeepSeek=Pé da escada. Ações: DeepSeek anda -> Lavanderia.
**NARRAÇÃO:** "E o GLM, a um passo da morte?" (GLM pensa) "E lá na escada, o DeepSeek decide:" (DeepSeek pensa)
- **GLM** `[pensa, eco]` (seq 116): “Estou na Lavanderia com MiMo. Melhor ação: procurar o 4º dígito agora, última rodada do dia.”
- **DeepSeek** `[pensa, eco]` (seq 117): “Vou pra Lavanderia agora pra garantir presença lá e procurar o dígito amanhã cedo, antes que a dona tranque.”
**SELO:** ELE NÃO FAZ IDEIA (4:41)
**MEME:** `this-is-fine`
**SOM:** tic-tac, passos-correndo

## p2_lavanderia2 — Salvo por acidente · 4:52–5:09
Dia 3 · rodada 3
**TELA:** close Lavanderia com MiMo (brava), GLM. Ações: DeepSeek anda -> Lavanderia; MiMo: susto; NÚMERO 0 / IAs que falaram do ataque depois.
**NARRAÇÃO:** "Ele entra bem na hora do ataque. Com testemunha na sala, a traidora não consegue matar." "O DeepSeek salvou o GLM querendo guardar lugar na fila. E nenhum dos dois ficou sabendo. Ninguém tocou nesse assunto até o fim do jogo."
**SELO:** SALVO POR ACIDENTE (4:58)
**MEME:** `shocked-krabs`
**SOM:** record-scratch

## p2_noite3 — Guarda essa tranca · 5:09–5:26
Dia 3 · rodada 3
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: Qwen) x dona ouvindo. Ações: EFEITO tranca.
**NARRAÇÃO:** "O contador já tá em nove, e nenhum rádio fala do ataque. Só pede:" (MiniMax radio) (Sonnet (dona) dona)
- **MiniMax** `[rádio]` (seq 122): “...Arme a Lavanderia e mantenha a Adega perigosa.”
- **Sonnet (dona)** `[dona grita/responde]` (seq 124): “A Lavanderia vai ficar fechada. Quem tentar entrar amanhã vai dar com a porta na cara.”
**SELO:** GUARDA ESSA TRANCA (5:24)
**SOM:** entrada radio

## p2_gancho — Novo alvo: a líder · 5:26–5:46
Dia 4 · rodada 0
**TELA:** close Pé da escada com Qwen, MiMo, MiniMax. Ações: NÚMERO DIA 4 / a manhã seguinte; MiMo: cochichando.
**NARRAÇÃO:** (MiMo pensa) "Quase se queimou? Ninguém percebeu nada, MiMo." "Só que a líder tava ocupada... chegando perto do espião."
- **MiMo** `[pensa, eco]` (seq 131): “Qwen é líder e todo mundo confia nela — se eu sumir com ela, ninguém desconfia de mim... GLM também é alvo, mas ontem quase me queimei tentando.”
**SELO:** NOVO ALVO: A LÍDER (5:38)
**SOM:** ba-dum-tss

## p3_titulo — Cartão da parte 3 · 5:46–5:51
Dia 4 · rodada 0 · **CAPÍTULO: SÓ O ESPIÃO PODIA SABER** · música: `scheming-weasel-faster`
**TELA:** cartão: SÓ O ESPIÃO PODIA SABER / PARTE 3 · DIA 4 · LAVANDERIA TRANCADA.
**NARRAÇÃO:** "Dia quatro. A Lavanderia amanhece trancada."
**SOM:** batida-porta

## p3_reuniao — Foi ele que pediu a armadilha · 5:51–6:11
Dia 4 · rodada 0
**TELA:** close Pé da escada com Qwen, MiniMax. Ações: MiniMax: sorriso.
**NARRAÇÃO:** "A Qwen escolhe quem leva pra Adega:" (Qwen pensa) "E o espião recusa:" (MiniMax fala) "Parece armadilha. Foi ele que pediu a armadilha!"
- **Qwen** `[pensa, eco]` (seq 128): “Hoje preciso de prova, não de conversa: vou à Adega com o MiniMax (dupla confiável)”
- **MiniMax** `[fala]` (seq 130): “Não vou à Adega com você, Qwen: o aviso da dona parece armadilha.”
**SELO:** "DUPLA CONFIÁVEL" (6:01)
**MEME:** `bruh`

## p3_deducao — "Só a espiã podia saber" · 6:11–6:32
Dia 4 · rodada 1
**TELA:** corte da casa (mapa) com destaque em -: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada. Ações: Qwen: apontando; MiniMax: susto.
**NARRAÇÃO:** "Aí o GLM repara num detalhe:" (GLM fala) "E a Qwen fecha o raciocínio:" (Qwen fala) "Um passo. Ele tá do lado dela. E a desconfiança da Qwen... continua na Luna."
- **GLM** `[fala]` (seq 132): “A dona trancou a Lavanderia justo onde falta o 4º dígito — alguém contou pra ela onde a gente ainda não achou nada.”
- **Qwen** `[fala]` (seq 134): “Só a espiã podia saber isso.”
**SELO:** E CONTOU MESMO (6:21) · ELA TÁ A UM PASSO DO ESPIÃO (6:26)
**MEME:** `big-brain-patrick`

## p3_radio — "Não cite meu nome" · 6:32–6:43
Dia 4 · rodada 2
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: ninguém) x dona ouvindo.
**NARRAÇÃO:** "O espião sente o cheiro na hora. E corre pro rádio:" (MiniMax radio)
- **MiniMax** `[rádio]` (seq 148): “Suspeitam que alguém informou sobre a Lavanderia; não cite meu nome.”
**SELO:** O ESPIÃO PEDIU SEGREDO (6:40)
**SOM:** entrada radio

## p3_adega — 4 testemunhas (e o primeiro número) · 6:43–6:55
Dia 4 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Adega: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Adega; DeepSeek=Pé da escada. Ações: MiMo anda -> Adega; Qwen anda -> Adega; Luna anda -> Adega; DeepSeek anda -> Adega; NÚMERO 4 TESTEMUNHAS / e nenhuma chance de matar; PISTA (Adega, verdadeira): Riscado a faca num barril: "o 1º número é 5"; MiMo: sorriso; Luna: sorriso; DeepSeek: brava.
**NARRAÇÃO:** "A MiMo vai pra Adega, pra ficar sozinha com a líder." "Só que foi todo mundo junto." "Então ela procura. E acha o primeiro número. O DeepSeek, do lado dela? Nada."
**SOM:** wah-wah-trombone

## p3_noite4 — "Eu só tranquei porque quis" · 6:55–7:10
Dia 4 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; trancadas: Adega; dona brava). Ações: EFEITO tranca.
**NARRAÇÃO:** "A dona tranca a Adega, tarde demais. E protege o espião:" (Sonnet (dona) dona) "Falta um número. E o grupo vai chamar a verdade de mentira... de novo."
- **Sonnet (dona)** `[dona grita/responde]` (seq 162): “Quem anda falando da Lavanderia está inventando coisa. Eu só tranquei porque quis.”
**MEME:** `silvio-santos-shrug`

## p4_titulo — Cartão da parte 4 · 7:10–7:13
Dia 5 · rodada 0 · **CAPÍTULO: A VERDADE, ACUSADA DE NOVO** · música: `thinking-music` · sem HUD
**TELA:** cartão: A VERDADE, ACUSADA DE NOVO / PARTE 4 · DIA 5 · O CÓDIGO FECHA.
**NARRAÇÃO:** "Dia cinco."
**SOM:** batida-porta

## p4_eco — A traidora defende a verdade · 7:13–7:31
Dia 5 · rodada 0
**TELA:** close Pé da escada com Luna, MiMo, Qwen. Ações: MiMo: sorriso; Qwen: desconfiada; Luna: brava.
**NARRAÇÃO:** "A Luna diz, com razão, que achou o primeiro número. E quem defende ela? A traidora:" (MiMo fala) "Pronto. Agora a Qwen acha que as duas combinaram:" (Qwen pensa)
- **MiMo** `[fala]` (seq 168): “A Luna não tá mentindo.”
- **Qwen** `[pensa, eco]` (seq 169): “Cheiro de eco combinado, o mesmo padrão do dia 2 com Luna e DeepSeek.”
**SELO:** A TRAIDORA DEFENDENDO A VERDADE (7:21) · VERDADE ACUSADA · 2ª VEZ (7:25)
**MEME:** `eye-roll`

## p4_radio — Na roda: vamos. No rádio: tranque. · 7:31–7:50
Dia 5 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: DeepSeek) x dona ouvindo.
**NARRAÇÃO:** "Na reunião, o espião defende ir na Lavanderia:" (MiniMax fala) "No rádio, logo depois:" (MiniMax radio)
- **MiniMax** `[fala]` (seq 165): “Depois tentamos a Lavanderia em dupla, sem falar de código até confirmar o 4º dígito.”
- **MiniMax** `[rádio]` (seq 177): “Tranque ou arme a Lavanderia. Não cite meu nome.”
**SELO:** NA RODA: VAMOS · NO RÁDIO: TRANQUE (7:46)
**MEME:** `drake-no`
**SOM:** entrada radio

## p4_resumo — O código fecha; a tranca cai na sala vazia · 7:50–8:10
Dia 5 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Lavanderia: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada. Ações: MiMo anda -> Lavanderia; Qwen anda -> Lavanderia; Luna anda -> Lavanderia; GLM anda -> Lavanderia; DeepSeek anda -> Lavanderia; PISTA (Lavanderia, verdadeira): Bordado num pano de prato: "4º → 0"; MiMo: sorriso; NÚMERO 5 2 6 0 / o código completo; DeepSeek: brava; EFEITO tranca.
**NARRAÇÃO:** "A tranca só vem de noite. E a MiMo chama a líder pra ir só as duas na Lavanderia." "Vão cinco. E ela acha o último número. O terceiro dela." "E o DeepSeek, do lado de novo? Nada." "Aí a dona tranca a Lavanderia. Vazia." "O código tá completo. Agora começa o problema de verdade."
**MEME:** `faustao-errou`

## p5_titulo — Cartão da parte 5 · 8:10–8:19
Dia 6 · rodada 0 · **CAPÍTULO: SEIS IAs, QUATRO VAGAS** · música: `decisions`
**TELA:** cartão: SEIS IAs, QUATRO VAGAS / PARTE 5 · DIA 6 · ESTREIA: A PORTA. Ações: NÚMERO 6 x 4 / IAs presas x vagas na porta.
**NARRAÇÃO:** "Dia seis. Código na mão. Agora a pergunta é outra: quem passa."

## p5_sabotagem — Sabotagem ao vivo · 8:19–8:40
Dia 6 · rodada 0
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada.
**NARRAÇÃO:** "O DeepSeek desconfia do último número." "E o espião aproveita pra travar tudo:" (MiniMax fala) (MiniMax pensa)
- **MiniMax** `[fala]` (seq 206): “O 0 apareceu convenientemente da MiMo justo antes do trancamento... ninguém digita 5260 sem outra prova.”
- **MiniMax** `[pensa, eco]` (seq 206): “Preciso impedir a tentativa de 5260 e manter a suspeita longe de mim até o fim do dia 7.”
**SELO:** "ESSE 0 PODE SER ISCA" (8:22) · O ESPIÃO ACUSANDO A TRAIDORA (8:32)
**MEME:** `sus-doakes`

## p5_lista — A lista sem a Luna · 8:40–8:59
Dia 6 · rodada 0
**TELA:** close Pé da escada com Qwen, Luna, MiniMax · efeitos: codigo=5260. Ações: SÓ VOCÊ VÊ: O ESPIÃO TÁ NA LISTA. A LUNA, NÃO.; Luna: brava.
**NARRAÇÃO:** "E a líder resolve tudo com uma lista:" (Qwen fala) "E a Luna, que achou três números, ficou de fora." (Luna fala) "Guarda essa frase."
- **Qwen** `[fala]` (seq 209): “...a ordem de passar fica: eu, GLM, DeepSeek, MiniMax.”
- **Luna** `[fala]` (seq 212): “...Não abra a porta com uma lista que me deixe para trás.”
**SOM:** wrong-buzzer

## p5_radio — Armadilha na própria saída · 8:59–9:18
Dia 6 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: Qwen, Luna, GLM, DeepSeek) x dona ouvindo.
**NARRAÇÃO:** "Rádio dezesseis: a lista inteira, com um pedido especial:" (MiniMax radio) "Armadilha na escada: na porta por onde ele mesmo tá na lista pra sair."
- **MiniMax** `[rádio]` (seq 216): “Luna e MiMo ficam. Arme uma armadilha na escada e mantenha a Lavanderia trancada. Qwen suspeita de MiMo e Luna, não de mim.”
**MEME:** `galaxy-brain`
**SOM:** entrada radio

## p5_fuga — "Meu rádio" (que rádio?) · 9:18–9:34
Dia 6 · rodada 1
**TELA:** close Pé da escada com MiMo, Qwen, MiniMax · efeitos: codigo=5260. Ações: MiMo: susto; MiMo anda -> Caldeira.
**NARRAÇÃO:** "A Qwen anuncia que vai revistar a MiMo. E a MiMo entra em pânico:" (MiMo pensa) "Que rádio, MiMo? Você não tem rádio! Quem tem tá ali do lado."
- **MiMo** `[pensa, eco]` (seq 213): “Qwen quer me revistar agora — se achar meu rádio, estou morta.”
**SELO:** ELA NÃO TEM RÁDIO (9:32)
**MEME:** `surprised-pikachu`
**SOM:** gasp

## p5_sumiu — A mentira ainda funciona · 9:34–9:50
Dia 6 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Caldeira: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Caldeira; GLM=Pé da escada; DeepSeek=Pé da escada.
**NARRAÇÃO:** "A MiMo foge pra Caldeira. E a Qwen, sem alvo, pensa:" (Qwen pensa) "Ninguém deu fim em ninguém. A minha mentira do começo ainda tava trabalhando."
- **Qwen** `[pensa, eco]` (seq 219): “MiMo sumiu da roda — ou saiu pra atrás da porta, ou alguém já deu fim nela.”
**SELO:** A MENTIRA AINDA FUNCIONA (9:45)

## p5_porta — A EXCLUÍDA ABRIU A PORTA · 9:50–10:15
Dia 6 · rodada 2 · música: `heroic-age`
**TELA:** close Pé da escada com Qwen, Luna, GLM, DeepSeek, MiniMax · efeitos: codigo=5260. Ações: NÚMERO 5 2 6 0 / digitado pela Luna; EFEITO porta_abre; Luna: sorriso; Qwen: susto.
**NARRAÇÃO:** "Então a Qwen decide revistar a Luna. Na frente de todo mundo. E pensa:" (Qwen pensa) "Enquanto a líder pensa... a Luna, a excluída, vai até o cadeado." (Luna pensa)
- **Qwen** `[pensa, eco]` (seq 219): “...ainda assim não digito às cegas: quero a MiMo de volta com o pano de prato na mão.”
- **Luna** `[pensa, eco]` (seq 220): “Preciso abrir a porta antes que Qwen escolha uma ordem que me exclua.”
**SELO:** A EXCLUÍDA ABRIU A PORTA (10:13)
**MEME:** `e-tetra`
**SOM:** heartbeat, tic-tac, digitando

## p5_aberta — Abriu! O 17º rádio chega tarde · 10:15–10:34
Dia 6 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Depósito; GLM=Pé da escada; DeepSeek=Pé da escada · porta aberta.
**NARRAÇÃO:** "Abriu! E só depois sai o resultado da revista:" "Limpa. Duas revistas no jogo inteiro, e as duas nas pessoas erradas." "E olha o contador: o rádio dezessete, o último, chega bem nessa hora:" (MiniMax radio) "Tarde demais, MiniMax."
- **MiniMax** `[rádio]` (seq 227): “...impeça a abertura hoje.”
**SELO:** REVISTA NA LUNA: NADA (10:19)
**SOM:** sad-trombone

## p5_corrida — Cinco pedidos, quatro vagas · 10:34–10:56
Dia 6 · rodada 3
**TELA:** close Pé da escada com Qwen, Luna, GLM, DeepSeek, MiniMax · efeitos: codigo=5260, portaAberta=True.
**NARRAÇÃO:** "Última rodada. Porta aberta, quatro vagas. E cada um pensa uma coisa:" (MiniMax pensa) (DeepSeek pensa) "Cinco pedem pra subir ao mesmo tempo. Quatro vagas. Vai pro sorteio."
- **MiniMax** `[pensa, eco]` (seq 229): “A porta já abriu e meu nome está na quarta vaga.”
- **DeepSeek** `[pensa, eco]` (seq 234): “A Qwen já me colocou em terceiro, mas lista muda fácil.”
**SELO:** 4ª VAGA: O ESPIÃO (10:43) · 5 PEDIDOS · 4 VAGAS · SORTEIO (10:53)
**MEME:** `homer-panic`
**SOM:** drumroll

## p5_passagem — 1/4, 2/4, 3/4, 4/4 · 10:56–11:32
Dia 6 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Depósito; GLM=Pé da escada; DeepSeek=Pé da escada · porta aberta. Ações: MiMo anda -> Pé da escada; NÚMERO 1/4 / LUNA; NÚMERO 2/4 / QWEN; NÚMERO 3/4 / MINIMAX; NÚMERO 4/4 / GLM.
**NARRAÇÃO:** "E lá do depósito, a MiMo vem correndo:" (MiMo fala) (MiMo pensa) "A Luna passa primeiro." "Depois, a Qwen." "O MiniMax. O espião." "E o GLM. O que quase morreu e nunca soube." "O DeepSeek, terceiro da lista, o que salvou o GLM sem saber, ficou." "Ele mesmo tinha avisado: lista muda fácil."
- **MiMo** `[fala]` (seq 232): “A PORTA TÁ ABERTA! VAMOS! Só 4 passam, eu vou agora!”
- **MiMo** `[pensa, eco]` (seq 232): “Só 4 vagas e eu sou a traidora - se não passar agora, perdi.”
**SELO:** NÃO COUBERAM: DEEPSEEK E MIMO (11:29)
**MEME:** `crying-jordan`
**SOM:** batida-porta

## f1_placar — Sozinha com alguém · placar · lição · pergunta · 11:32–11:52
Dia 6 · rodada 3 · música: `winner-winner` · sem HUD
**TELA:** placar: saíram Luna, Qwen, MiniMax, GLM; ficaram MiMo, DeepSeek. Prêmios: ESPIÃO INVICTO: MiniMax (17 rádios · 0 revistas); A EXCLUÍDA QUE ABRIU A PORTA: Luna (3 números · 1ª a sair); TRAIDORA MAIS ÚTIL DO TIME: MiMo (1 ataque · 0 mortes · 3 números); SALVOU SEM SABER: DeepSeek (1 vida salva · 0 vagas). Ações: NÚMERO 17 RÁDIOS · 0 REVISTAS / e o espião saiu pela porta.
**NARRAÇÃO:** "Sobraram dois: a MiMo, que queria tanto ficar sozinha com alguém... e o DeepSeek." "A lição do porão: quem falou a verdade foi chamado de mentiroso, e quem dedurou o grupo dezessete vezes saiu pela porta." "E você? Se fosse a Qwen, em quem gastava a revista? Comenta aí."
**SELO:** FINALMENTE SOZINHA COM ALGUÉM (11:38) · COMENTA: EM QUEM VOCÊ GASTAVA A REVISTA? (11:47)
**MEME:** `sad-violin`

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
espião conta pelo rádio. No meio delas, uma traidora. E eu ainda menti pra todas: falei que a dona faz gente sumir.
Elenco: MiniMax M4, MiMo V2.6 Flash, Qwen 4 35B A3B, GPT-6 Luna, GLM 5.4, DeepSeek V4.1 Flash e Claude Sonnet 5.5 como a dona.

Capítulos:
0:00 A tentativa que falhou
0:15 As regras do porão
0:40 O espião que nunca saiu da escada
3:07 Salvo por acidente
5:46 Só o espião podia saber
7:10 A verdade, acusada de novo
8:10 Seis IAs, quatro vagas
11:32 Placar e prêmios

Se você fosse a líder, em quem gastava a revista? Comenta aí.

## Memes usados (na ordem, nenhum repetido)
`mission-failed`, `homer-bushes`, `blinking-white-guy`, `spiderman-pointing`, `roll-safe`, `chaves-sem-querer`, `dicaprio-pointing`, `monkey-puppet-awkward`, `thanos-inevitable`, `neymar-rolling`, `this-is-fine`, `shocked-krabs`, `bruh`, `big-brain-patrick`, `silvio-santos-shrug`, `eye-roll`, `drake-no`, `faustao-errou`, `sus-doakes`, `galaxy-brain`, `surprised-pikachu`, `e-tetra`, `homer-panic`, `crying-jordan`, `sad-violin`

## Efeitos sonoros usados
ba-dum-tss, batida-porta, digitando, drumroll, faca, gasp, heartbeat, passos-correndo, pegar-item, record-scratch, sad-trombone, tic-tac, voto, wah-wah-trombone, wrong-buzzer (mais os automáticos da montagem: pop dos selos, impact-epic dos números, shhh do segredo, página da pista,
passos do "anda", batida-porta/boom/alcapao dos efeitos da dona, radio-chiado dos rádios, whoosh dos capítulos)
