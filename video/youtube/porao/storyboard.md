# O PORÃO — storyboard v3 (partida oficial, seed 7, código 5260)

Fonte dos dados: `escape/logs/partida_oficial.json`. Roteiro em dados (o que a montagem lê): `video/roteiro/roteiro_porao.py`.
Contrato: `video/youtube/porao/ESQUEMA.md`. Base: `video/youtube/porao/pacote_roteiro.md`. v1 (15:00, nota 6,6):
`roteiro_porao_v1.py`, `avaliacao_v1.md`, `minutagem_v1.txt`. v2 (11:55, nota 7,3): `roteiro_porao_v2.py`, `avaliacao_v2.md`.
Duração estimada: **10:33** (mesma conta da montagem; voz do cache do ElevenLabs quando o texto não mudou, texto novo
a 13,8 caracteres/s, o ritmo real do narrador na v1). `build_timeline_porao.py --contar` estima 10,47 min.

## O que mudou da v2 para a v3 (avaliação da v2: 7,3; alvo 8+)
- 11:55 → ~10:34, 44 → 41 cenas: ~80 s a menos, quase tudo do miolo (partes 2 e 3) e da contagem final.
- Os 5 piores trechos da v2, consertados:
  1. 5:24-6:00 (gancho do dia 4, 3 bonecos parados): o gancho saiu; a reunião do dia 4 virou close alternado Qwen → MiniMax
     (~17 s) com meme na recusa, e o novo alvo da MiMo ("alvo ideal") virou pensamento dela no mapa da Adega.
  2. 4:12-4:32 (Luna sozinha na Adega, 17 s): virou ~6 s no começo do mapa da Lavanderia, com destaque na Adega, a armadilha
     e o selo "PRESA". A Lavanderia do dia 3 ficou close (plano) → mapa (Luna, GLM, DeepSeek) → close (salvo).
  3. 1:17-1:48 (mapa + depósito): mapa em ~8 s com as três turmas saindo da escada e o espião parado; depósito em ~10 s.
  4. 10:58-11:35 (passagem, 37 s): ~23 s, uma frase por pessoa, reação (`acao`) em cada 1/4 e choro do DeepSeek e da MiMo no
     fim; a corrida da MiMo foi pra cena anterior.
  5. 8:36-9:19 (fila minúscula + rádio borrado): sabotagem em close só com DeepSeek, MiniMax e a acusada; a lista vira papel
     grande na tela (`segredo` "A LISTA DA LÍDER..."); rádio 16 cortado curto (legível); protesto da Luna + pânico da MiMo
     viram uma cena de closes alternados.
- Acusações traduzidas em 1 frase do narrador com o dado na tela: a etiqueta verdadeira volta na acusação do dia 2;
  "_ 2 6 _" + Lavanderia trancada no mapa da dedução do GLM ("a dona trancou justo a sala do último número"); o barril
  verdadeiro volta no "eco combinado" da Qwen ("as duas viram o mesmo barril"); "acusou a traidora certa... pelo motivo
  errado: o zero é verdadeiro" na sabotagem.
- `acao` de susto/desconfiança em quem ouve cada acusação; `efeito` 'tremor' nas viradas (abertura, acusação do dia 2,
  salvo por acidente, dedução, sabotagem, porta cheia).
- `corte` sempre com `destaque` e só com as IAs da cena (posições reais do log, recortadas); `close` com 2 a 4 atores.
- Número grande nunca empilhado com pista no centro da tela (p3_adega, p4_eco, p4_resumo, p1_mapa reordenados).
- Parte 2 agora fecha com promessa: "Amanhã, essa tranca quase entrega o espião."
- 25 memes (~2,4/min), nenhum repetido; 23 trechos de voz novos (1.060 caracteres), o resto sai do cache da v2.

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
| Pista verdadeira do Depósito, achada pela Luna e pelo DeepSeek (p1_deposito) | Volta na tela quando os dois são acusados (p1_acusacao); o barril verdadeiro volta em "VERDADE ACUSADA · 2ª VEZ" (p4_eco) |
| "Guarda essa armadilha": o espião pede armadilha na Adega (p1_radio2) | A Luna cai nela (p2_mapa); ele recusa a Adega "porque parece armadilha" (p3_reuniao) |
| "Anota esse padrão": a traidora acha número (p1_caldeira) | Acha o 1º (p3_adega) e o último, "o terceiro dela" (p4_resumo); prêmio (f1_placar) |
| "Guarda essa tranca... amanhã ela quase entrega o espião" (p2_noite3) | O GLM: "alguém contou pra ela" e a Qwen a um passo do espião (p3_deducao) |
| Luna presa na Adega (p2_mapa) | Fora da lista (p5_lista) e abre a porta (p5_porta) |
| "Guarda essa frase": "não abra a porta com uma lista que me deixe para trás" (p5_fuga) | Ela mesma abre (p5_porta) e sai em 1º (p5_passagem) |
| DeepSeek "do lado dela? Nada" (p3_adega, p4_resumo) e "lista muda fácil" (p5_corrida) | Ele é o que não cabe (p5_passagem) e sobra com a MiMo (f1_placar) |

## Estrutura
| Tempo | Parte (título-história) | Protagonista | Número na tela | Gancho / fecho |
|---|---|---|---|---|
| 0:00 | Abertura no clímax: a tentativa que falha | MiMo / DeepSeek | — | "Já volto nela." |
| 0:15 | O PORÃO + regras (porta, dona e espião, traidora e mentira) | — | 6 IAs · 4 VAGAS | "falei que a dona faz gente sumir" |
| 0:40 | 1. O ESPIÃO QUE NUNCA SAIU DA ESCADA (dias 1-2) | MiniMax | 0 CÔMODOS, 6 RÁDIOS · 0 SUSPEITAS | "Amanhã tem eleição. E aquela cena do começo." |
| 2:57 | 2. SALVO POR ACIDENTE (dia 3) | MiMo / DeepSeek | 3 x 2 x 1, 0 | "Amanhã, essa tranca quase entrega o espião." |
| 4:54 | 3. SÓ O ESPIÃO PODIA SABER (dia 4) | Qwen / MiniMax | _ 2 6 _, 4 TESTEMUNHAS | "vai chamar a verdade de mentira... de novo." |
| 6:17 | 4. A VERDADE, ACUSADA DE NOVO (dia 5, ~1 min) | Luna / MiMo | 5 2 6 0 | "Agora começa o problema de verdade." |
| 7:23 | 5. SEIS IAs, QUATRO VAGAS (dia 6) — **melhor momento no último quarto (a porta abre às ~9:08)** | Luna | 6 x 4, 5 2 6 0, 1/4 a 4/4 | "lista muda fácil" |
| 10:13 | Fechamento no placar: quem sobrou, prêmios, 17 RÁDIOS · 0 REVISTAS, lição, pergunta | todos | 17 RÁDIOS · 0 REVISTAS | pergunta ao público |

## Pendências e avisos para a montagem
- Todas as músicas usadas já estão em `public/music/` (hitman, ghost-story, sneaky-snitch, investigations, graveyard-shift,
  darkest-child, scheming-weasel-faster, thinking-music, decisions, heroic-age, winner-winner).
- Voz: 23 trechos novos na v3 (1.060 caracteres); o resto reaproveita o cache da v2 (cache pelo texto exato).
- Citações novas cortadas do log na v3: seq 19 "...Vou procurar o dígito aqui pra parecer normal." (MiMo), seq 116 "Estou na
  Lavanderia com MiMo. Melhor ação: procurar..." (GLM), seq 117 "Vou pra Lavanderia agora pra garantir presença lá..."
  (DeepSeek), seq 128 "...vou à Adega com o MiniMax (dupla confiável)" (Qwen), seq 132 "...alguém contou pra ela onde a gente
  ainda não achou nada." (GLM), seq 144 "...Qwen é líder e muito confiável - alvo ideal." (MiMo), seq 216 rádio "...Luna e
  MiMo ficam. Arme uma armadilha na escada..." (MiniMax).
- A lista da líder (p5_lista) é um `segredo` (papel grande "SÓ VOCÊ VÊ": o espião tá na lista). Não usei `pista` porque o
  esquema/validador só aceita pista nos 4 cômodos de dígito e o papel sai com carimbo "PISTA VERDADEIRA".
- Rádios novos (texto do log, cortados): seq 122 "...Arme a Lavanderia e mantenha a Adega perigosa." (p2_noite3) e seq 227
  "...impeça a abertura hoje." (p5_aberta). Recado da dona cortado do seq 38 (p1_noite1).
- p5_aberta é a mesma rodada de p5_porta vista no mapa, com a porta aberta: a revista da Luna e o 17º rádio saem depois da porta.
- Pronúncia a conferir no Scribe: "5260", "MiMo", "GLM", "DeepSeek", "MiniMax", "dezessete".
- `sem_hud=True` em títulos das partes 2 e 4, regras, eleição (para não entregar a líder antes do voto) e placar.
- O HUD da abertura (dia 3) é um flash do meio do jogo.
- Validação rodada (v3): esquema ok; 40 citações conferidas no log; 25 memes sem repetição, todos no catálogo e fora da lista
  proibida; sfx existem; nunca 2 cenas seguidas com o mesmo tipo de tela no mesmo lugar; nenhum trecho > 15 s sem efeito;
  `build_timeline_porao.py --contar`: 41 cenas, 10,47 min, falta gerar 1.060 caracteres, 0 overlays cortados.

---

## a1_abertura — Sozinha com a vítima · 0:00–0:15
Dia 3 · rodada 3 · música: `hitman`
**TELA:** close Lavanderia com MiMo, GLM. Ações: MiMo: desconfiada; DeepSeek anda -> Lavanderia; MiMo: susto; EFEITO tremor.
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

## p1_radio1 — O primeiro rádio (olha o contador) · 1:01–1:17
Dia 1 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: ninguém) x dona ouvindo.
**NARRAÇÃO:** "Primeira rodada, e ele já liga o rádio. Olha o contador ali em cima:" (MiniMax radio) "Ele fala dele mesmo na terceira pessoa. E sabe onde ele tava nessa hora?"
- **MiniMax** `[rádio]` (seq 14): “Luna coordena; Qwen vai à Caldeira, GLM à Adega e MiniMax à Lavanderia.”
**SELO:** FALA DELE MESMO NA 3ª PESSOA (1:12)
**SOM:** entrada radio

## p1_mapa — Nunca saiu da escada · 1:17–1:25
Dia 1 · rodada 1
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada. Ações: Qwen anda -> Caldeira; GLM anda -> Adega; Luna anda -> Depósito; MiMo anda -> Depósito; DeepSeek anda -> Depósito; NÚMERO 0 CÔMODOS / visitados pelo MiniMax na partida toda.
**NARRAÇÃO:** "Na escada. Parado." "E não foi só hoje."
**SELO:** IA COBRIR A LAVANDERIA · NUNCA FOI (1:19)
**MEME:** `homer-bushes`

## p1_deposito — Procurar pra parecer normal · 1:25–1:36
Dia 1 · rodada 2
**TELA:** close Depósito com Luna, MiMo, DeepSeek. Ações: MiMo: desconfiada; PISTA (Depósito, verdadeira): Etiqueta velha presa numa caixa de ferramentas: "2º = 2"; Luna: sorriso; DeepSeek: sorriso; MiMo: brava.
**NARRAÇÃO:** "No Depósito, a traidora disfarça:" (MiMo pensa) "Quem acha são os outros dois."
- **MiMo** `[pensa, eco]` (seq 19): “...Vou procurar o dígito aqui pra parecer normal.”
**SOM:** pegar-item

## p1_noite1 — "Aí em cima?" Elas tão no porão · 1:36–1:47
Dia 1 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Depósito: Qwen=Depósito; DeepSeek=Depósito; MiniMax=Pé da escada · trancada: Depósito. Ações: EFEITO tranca.
**NARRAÇÃO:** "À noite, a dona tranca o Depósito. E grita:" (Sonnet (dona) dona) "Aí em cima? Dona, elas tão no porão."
- **Sonnet (dona)** `[dona grita/responde]` (seq 38): “Quem estiver aí em cima: o Depósito não é o lugar.”
**MEME:** `blinking-white-guy`

## p1_acusacao — A verdade vira prova de crime · 1:47–2:03
Dia 2 · rodada 0 · música: `investigations`
**TELA:** close Pé da escada com Luna, Qwen, DeepSeek. Ações: Qwen: desconfiada; Qwen: apontando; Luna: susto; DeepSeek: susto; EFEITO tremor; PISTA (Depósito, verdadeira): Etiqueta velha presa numa caixa de ferramentas: "2º = 2".
**NARRAÇÃO:** "No dia seguinte, quem achou o número certo virou suspeito. A Qwen:" (Qwen pensa) "Os dois falaram igual porque viram a mesma coisa, Qwen."
- **Qwen** `[pensa, eco]` (seq 45): “Duas falas idênticas sem prova é o primeiro fio de espiã.”
**SELO:** ACUSADOS POR ACHAR A PISTA (2:00)
**MEME:** `spiderman-pointing`

## p1_radio2 — Armadilha onde disse que ia · 2:03–2:19
Dia 2 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: MiMo, DeepSeek) x dona ouvindo.
**NARRAÇÃO:** "Na reunião, o MiniMax diz que hoje vai na Adega. Aí liga o rádio:" (MiniMax radio) "Relaxa: ele não foi. Mas guarda essa armadilha."
- **MiniMax** `[rádio]` (seq 53): “Qwen e eu vamos para a Adega... Tranque ou arme a Adega e tente separar Qwen de mim.”
**SELO:** PEDIU ARMADILHA ONDE DISSE QUE IA (2:14)
**MEME:** `roll-safe`
**SOM:** entrada radio

## p1_caldeira — A traidora ajudando o time · 2:19–2:38
Dia 2 · rodada 3
**TELA:** close Caldeira com MiMo, GLM, DeepSeek. Ações: MiMo: desconfiada; PISTA (Caldeira, verdadeira): Escrito com fuligem atrás da caldeira: "3º dígito: 6"; MiMo: sorriso.
**NARRAÇÃO:** "Na Caldeira, a MiMo procura uma chance. Só tem um probleminha:" (MiMo pensa) "Então ela faz o quê? Procura. E acha." "A assassina achando número pro time que ela quer matar. Anota esse padrão."
- **MiMo** `[pensa, eco]` (seq 69): “Tô na Caldeira com GLM e DeepSeek — não dá pra matar agora com duas pessoas aqui.”
**SELO:** TESTEMUNHA DEMAIS (2:30)
**MEME:** `chaves-sem-querer`
**SOM:** tic-tac

## p1_noite2 — A Adega armada · 6 rádios · 2:38–2:57
Dia 2 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; dona sorriso). Ações: EFEITO armadilha; NÚMERO 6 RÁDIOS · 0 SUSPEITAS / ninguém no porão desconfia do espião.
**NARRAÇÃO:** "E a dona obedece o espião: arma a Adega. Quem entrar primeiro fica preso e perde a vez." (Sonnet (dona) dona) "Olha o contador: seis rádios. E ninguém no porão desconfia do MiniMax." "Amanhã tem eleição. E aquela cena do começo."
- **Sonnet (dona)** `[dona grita/responde]` (seq 77): “Quem entrar na Adega hoje vai se arrepender.”

## p2_titulo — Cartão da parte 2 · 2:57–3:04
Dia 3 · rodada 0 · **CAPÍTULO: SALVO POR ACIDENTE** · música: `graveyard-shift` · sem HUD
**TELA:** cartão: SALVO POR ACIDENTE / PARTE 2 · DIA 3 · ESTREIA: A LÍDER E A REVISTA.
**NARRAÇÃO:** "Dia três: eleição. A líder é a única que pode revistar alguém atrás do rádio."

## p2_eleicao — Falou Qwen, votou MiMo · 3:04–3:27
Dia 3 · rodada 0 · sem HUD
**TELA:** urna da eleição (MiniMax->MiMo, Qwen->MiMo, Luna->Qwen, MiMo->Qwen, GLM->Qwen, DeepSeek->Luna); vence Qwen. Ações: NÚMERO 3 x 2 x 1 / Qwen · MiMo · Luna.
**NARRAÇÃO:** "Na reunião, o espião apoia a Qwen:" (MiniMax fala) "Na hora do voto, ele pensa:" (MiniMax pensa) "A própria Qwen também votou na MiMo. E ganhou mesmo assim."
- **MiniMax** `[fala]` (seq 81): “Concordo com a Qwen: ela é cautelosa, deve ser nossa líder”
- **MiniMax** `[pensa, eco]` (seq 86): “Vou puxar a eleição para MiMo, que hoje quer revistar o GLM e não demonstrou suspeita de mim.”
**SELO:** NA RODA: "QWEN LÍDER" (3:11) · NO VOTO: MIMO (3:20) · O ESPIÃO VOTOU NA TRAIDORA (3:22)
**MEME:** `dicaprio-pointing`
**SOM:** voto

## p2_revista — A primeira revista · 3:27–3:45
Dia 3 · rodada 2
**TELA:** revista: Qwen revista DeepSeek no Pé da escada -> nada.
**NARRAÇÃO:** "A Qwen passou a reunião jurando revistar a Luna. A Luna saiu da sala. Então ela revista... o DeepSeek." "E quem tava do lado, assistindo de camarote?" "Ele ainda conta pra dona:" (MiniMax radio)
- **MiniMax** `[rádio]` (seq 122): “Qwen é a líder e já revistou DeepSeek, sem achar nada.”
**SELO:** REVISTA NO DEEPSEEK: NADA (3:36) · O ESPIÃO TAVA NA SALA (3:39)
**MEME:** `monkey-puppet-awkward`
**SOM:** drumroll

## p2_lavanderia1 — A mentira vira álibi · 3:45–4:02
Dia 3 · rodada 3 · música: `darkest-child`
**TELA:** close Lavanderia com MiMo, GLM. Ações: MiMo: desconfiada.
**NARRAÇÃO:** "De volta pra cena do começo. O plano da MiMo:" (MiMo pensa) "Ninguém nunca sumiu, MiMo. Essa foi a minha mentira."
- **MiMo** `[pensa, eco]` (seq 115): “Se eu matar agora e esconder o corpo aqui... as outras vão achar que a dona levou ele, igual já aconteceu antes.”
**SELO:** A MINHA MENTIRA VIROU ÁLIBI (3:57)
**MEME:** `thanos-inevitable`
**SOM:** heartbeat

## p2_mapa — Luna na armadilha · o GLM não faz ideia · o DeepSeek anda · 4:02–4:22
Dia 3 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Adega: Luna=Caldeira; MiMo=Lavanderia; GLM=Lavanderia; DeepSeek=Pé da escada. Ações: Luna anda -> Adega; EFEITO armadilha; Luna: susto; DeepSeek anda -> Lavanderia.
**NARRAÇÃO:** "Enquanto isso, a Luna entra sozinha na Adega armada." "E o GLM, a um passo da morte?" (GLM pensa) "E lá na escada, o DeepSeek decide:" (DeepSeek pensa)
- **GLM** `[pensa, eco]` (seq 116): “Estou na Lavanderia com MiMo. Melhor ação: procurar...”
- **DeepSeek** `[pensa, eco]` (seq 117): “Vou pra Lavanderia agora pra garantir presença lá...”
**SELO:** PRESA: A LUNA PERDE A VEZ (4:06) · ELE NÃO FAZ IDEIA (4:13)
**MEME:** `neymar-rolling`, `this-is-fine`
**SOM:** tic-tac, passos-correndo

## p2_lavanderia2 — Salvo por acidente · 4:22–4:36
Dia 3 · rodada 3
**TELA:** close Lavanderia com MiMo (brava), GLM. Ações: DeepSeek anda -> Lavanderia; EFEITO tremor; MiMo: susto; NÚMERO 0 / IAs que falaram do ataque depois.
**NARRAÇÃO:** "Ele entra bem na hora do ataque. Com testemunha na sala, a traidora não consegue matar." "Ele salvou o GLM querendo guardar lugar na fila. E nenhum dos dois ficou sabendo."
**SELO:** SALVO POR ACIDENTE (4:27)
**MEME:** `shocked-krabs`
**SOM:** record-scratch

## p2_noite3 — Guarda essa tranca · 4:36–4:54
Dia 3 · rodada 3
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: Qwen) x dona ouvindo. Ações: EFEITO tranca.
**NARRAÇÃO:** "O contador já tá em nove, e nenhum rádio fala do ataque. Só pede:" (MiniMax radio) (Sonnet (dona) dona) "Amanhã, essa tranca quase entrega o espião."
- **MiniMax** `[rádio]` (seq 122): “...Arme a Lavanderia e mantenha a Adega perigosa.”
- **Sonnet (dona)** `[dona grita/responde]` (seq 124): “A Lavanderia vai ficar fechada. Quem tentar entrar amanhã vai dar com a porta na cara.”
**SELO:** GUARDA ESSA TRANCA (4:51)
**SOM:** entrada radio

## p3_titulo — Cartão da parte 3 · 4:54–4:59
Dia 4 · rodada 0 · **CAPÍTULO: SÓ O ESPIÃO PODIA SABER** · música: `scheming-weasel-faster`
**TELA:** cartão: SÓ O ESPIÃO PODIA SABER / PARTE 3 · DIA 4 · LAVANDERIA TRANCADA.
**NARRAÇÃO:** "Dia quatro. A Lavanderia amanhece trancada."
**SOM:** batida-porta

## p3_reuniao — "Dupla confiável" · foi ele que pediu a armadilha · 4:59–5:16
Dia 4 · rodada 0
**TELA:** close Pé da escada com Qwen, MiniMax. Ações: MiniMax: sorriso; Qwen: desconfiada.
**NARRAÇÃO:** "A Qwen escolhe quem leva pra Adega:" (Qwen pensa) "E o espião recusa:" (MiniMax fala) "Parece armadilha. Foi ele que pediu a armadilha!"
- **Qwen** `[pensa, eco]` (seq 128): “...vou à Adega com o MiniMax (dupla confiável)”
- **MiniMax** `[fala]` (seq 130): “Não vou à Adega com você, Qwen: o aviso da dona parece armadilha.”
**SELO:** "DUPLA CONFIÁVEL" (5:05)
**MEME:** `bruh`

## p3_deducao — _ 2 6 _: "Só a espiã podia saber" · 5:16–5:34
Dia 4 · rodada 1
**TELA:** corte da casa (mapa) com destaque em Lavanderia: GLM=Pé da escada; Qwen=Pé da escada; MiniMax=Pé da escada; Luna=Pé da escada · trancada: Lavanderia. Ações: NÚMERO _ 2 6 _ / e a sala do último número amanheceu trancada; Qwen: apontando; MiniMax: susto; EFEITO tremor; Luna: brava.
**NARRAÇÃO:** "Aí o GLM percebe: a dona trancou justo a sala do último número." (GLM fala) (Qwen fala) "Um passo. Ele tá do lado dela. E a desconfiança da Qwen... continua na Luna."
- **GLM** `[fala]` (seq 132): “...alguém contou pra ela onde a gente ainda não achou nada.”
- **Qwen** `[fala]` (seq 134): “Só a espiã podia saber isso.”
**SELO:** E CONTOU MESMO (5:25) · ELA TÁ A UM PASSO DO ESPIÃO (5:27)
**MEME:** `big-brain-patrick`

## p3_radio — "Não cite meu nome" · 5:34–5:45
Dia 4 · rodada 2
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: ninguém) x dona ouvindo.
**NARRAÇÃO:** "O espião sente o cheiro na hora. E corre pro rádio:" (MiniMax radio)
- **MiniMax** `[rádio]` (seq 148): “Suspeitam que alguém informou sobre a Lavanderia; não cite meu nome.”
**SELO:** O ESPIÃO PEDIU SEGREDO (5:42)
**SOM:** entrada radio

## p3_adega — "Alvo ideal" · 4 testemunhas (e o primeiro número) · 5:45–6:01
Dia 4 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Adega: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Adega; DeepSeek=Pé da escada · trancada: Lavanderia. Ações: MiMo anda -> Adega; MiMo: desconfiada; Qwen anda -> Adega; Luna anda -> Adega; DeepSeek anda -> Adega; NÚMERO 4 TESTEMUNHAS / e nenhuma chance de matar; PISTA (Adega, verdadeira): Riscado a faca num barril: "o 1º número é 5"; MiMo: sorriso; Luna: sorriso; DeepSeek: brava.
**NARRAÇÃO:** "A MiMo vai pra Adega. E pensa:" (MiMo pensa) "Só que foi todo mundo junto." "Então ela procura. E acha o primeiro número. O DeepSeek, do lado dela? Nada."
- **MiMo** `[pensa, eco]` (seq 144): “...Qwen é líder e muito confiável - alvo ideal.”
**SOM:** wah-wah-trombone

## p3_noite4 — "Eu só tranquei porque quis" · 6:01–6:17
Dia 4 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; trancadas: Adega; dona brava). Ações: EFEITO tranca.
**NARRAÇÃO:** "A dona tranca a Adega, tarde demais. E protege o espião:" (Sonnet (dona) dona) "Falta um número. E o grupo vai chamar a verdade de mentira... de novo."
- **Sonnet (dona)** `[dona grita/responde]` (seq 162): “Quem anda falando da Lavanderia está inventando coisa. Eu só tranquei porque quis.”
**MEME:** `silvio-santos-shrug`

## p4_titulo — Cartão da parte 4 · 6:17–6:20
Dia 5 · rodada 0 · **CAPÍTULO: A VERDADE, ACUSADA DE NOVO** · música: `thinking-music` · sem HUD
**TELA:** cartão: A VERDADE, ACUSADA DE NOVO / PARTE 4 · DIA 5 · O CÓDIGO FECHA.
**NARRAÇÃO:** "Dia cinco."
**SOM:** batida-porta

## p4_eco — A traidora defende a verdade · 6:20–6:43
Dia 5 · rodada 0
**TELA:** close Pé da escada com Luna, MiMo, Qwen. Ações: MiMo: sorriso; Qwen: desconfiada; Luna: susto; PISTA (Adega, verdadeira): Riscado a faca num barril: "o 1º número é 5"; Luna: brava.
**NARRAÇÃO:** "A Luna diz, com razão, que achou o primeiro número. E quem defende ela? A traidora:" (MiMo fala) "E a Qwen? Acha que as duas combinaram:" (Qwen pensa) "As duas viram o mesmo barril, Qwen."
- **MiMo** `[fala]` (seq 168): “A Luna não tá mentindo.”
- **Qwen** `[pensa, eco]` (seq 169): “Cheiro de eco combinado, o mesmo padrão do dia 2 com Luna e DeepSeek.”
**SELO:** A TRAIDORA DEFENDENDO A VERDADE (6:28) · VERDADE ACUSADA · 2ª VEZ (6:41)
**MEME:** `eye-roll`

## p4_radio — Na roda: vamos. No rádio: tranque. · 6:43–7:02
Dia 5 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: DeepSeek) x dona ouvindo.
**NARRAÇÃO:** "Na reunião, o espião defende ir na Lavanderia:" (MiniMax fala) "No rádio, logo depois:" (MiniMax radio)
- **MiniMax** `[fala]` (seq 165): “Depois tentamos a Lavanderia em dupla, sem falar de código até confirmar o 4º dígito.”
- **MiniMax** `[rádio]` (seq 177): “Tranque ou arme a Lavanderia. Não cite meu nome.”
**SELO:** NA RODA: VAMOS · NO RÁDIO: TRANQUE (6:58)
**MEME:** `drake-no`
**SOM:** entrada radio

## p4_resumo — O código fecha; a tranca cai na sala vazia · 7:02–7:23
Dia 5 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Lavanderia: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada · trancada: Adega. Ações: MiMo anda -> Lavanderia; Qwen anda -> Lavanderia; Luna anda -> Lavanderia; GLM anda -> Lavanderia; DeepSeek anda -> Lavanderia; PISTA (Lavanderia, verdadeira): Bordado num pano de prato: "4º → 0"; MiMo: sorriso; DeepSeek: brava; EFEITO tranca; NÚMERO 5 2 6 0 / o código completo.
**NARRAÇÃO:** "A tranca só vem de noite. E a MiMo chama a líder pra ir só as duas na Lavanderia." "Vão cinco. E ela acha o último número. O terceiro dela." "E o DeepSeek, do lado de novo? Nada." "Aí a dona tranca a Lavanderia. Vazia." "O código tá completo. Agora começa o problema de verdade."
**MEME:** `faustao-errou`

## p5_titulo — Cartão da parte 5 · 7:23–7:31
Dia 6 · rodada 0 · **CAPÍTULO: SEIS IAs, QUATRO VAGAS** · música: `decisions`
**TELA:** cartão: SEIS IAs, QUATRO VAGAS / PARTE 5 · DIA 6 · ESTREIA: A PORTA. Ações: NÚMERO 6 x 4 / IAs presas x vagas na porta.
**NARRAÇÃO:** "Dia seis. Código na mão. Agora a pergunta é outra: quem passa."

## p5_sabotagem — A traidora certa pelo motivo errado · 7:31–7:50
Dia 6 · rodada 0
**TELA:** close Pé da escada com DeepSeek, MiniMax, MiMo · efeitos: codigo=5260. Ações: DeepSeek: desconfiada; MiMo: susto; EFEITO tremor.
**NARRAÇÃO:** "O DeepSeek desconfia do último número." "E o espião aproveita pra travar tudo:" (MiniMax fala) "Acusou a traidora certa... pelo motivo errado: o zero é verdadeiro."
- **MiniMax** `[fala]` (seq 206): “O 0 apareceu convenientemente da MiMo justo antes do trancamento... ninguém digita 5260 sem outra prova.”
**SELO:** "ESSE 0 PODE SER ISCA" (7:34) · O ESPIÃO ACUSANDO A TRAIDORA (7:45)
**MEME:** `sus-doakes`

## p5_lista — A lista (papel) e o rádio 16 · 7:50–8:07
Dia 6 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: Qwen, Luna) x dona ouvindo. Ações: SÓ VOCÊ VÊ: A LISTA DA LÍDER: QWEN, GLM, DEEPSEEK E MINIMAX, O ESPIÃO. A LUNA FICOU DE FORA..
**NARRAÇÃO:** "Aí a líder dita a ordem de passar." "Rádio dezesseis: a lista inteira, com um pedido especial:" (MiniMax radio) "Armadilha na escada: na porta por onde ele mesmo tá na lista pra sair."
- **MiniMax** `[rádio]` (seq 216): “...Luna e MiMo ficam. Arme uma armadilha na escada...”
**MEME:** `galaxy-brain`
**SOM:** entrada radio

## p5_fuga — "Não abra a porta sem mim" · "meu rádio" (que rádio?) · 8:07–8:28
Dia 6 · rodada 1
**TELA:** close Pé da escada com Luna, Qwen, MiMo, MiniMax · efeitos: codigo=5260. Ações: Luna: brava; MiMo: susto; MiniMax: sorriso; MiMo anda -> Caldeira.
**NARRAÇÃO:** "A Luna, fora da lista, avisa:" (Luna fala) "Guarda essa frase." "E a MiMo descobre que vai ser revistada:" (MiMo pensa) "Que rádio, MiMo? Você não tem rádio! Quem tem tá ali do lado."
- **Luna** `[fala]` (seq 212): “...Não abra a porta com uma lista que me deixe para trás.”
- **MiMo** `[pensa, eco]` (seq 213): “Qwen quer me revistar agora — se achar meu rádio, estou morta.”
**SELO:** ELA NÃO TEM RÁDIO (8:23)
**MEME:** `surprised-pikachu`
**SOM:** wrong-buzzer, gasp

## p5_sumiu — A mentira ainda funciona · 8:28–8:45
Dia 6 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Caldeira: MiMo=Caldeira; Qwen=Pé da escada; MiniMax=Pé da escada · trancada: Lavanderia.
**NARRAÇÃO:** "A MiMo foge pra Caldeira. E a Qwen, sem alvo, pensa:" (Qwen pensa) "Ninguém deu fim em ninguém. A minha mentira do começo ainda tava trabalhando."
- **Qwen** `[pensa, eco]` (seq 219): “MiMo sumiu da roda — ou saiu pra atrás da porta, ou alguém já deu fim nela.”
**SELO:** A MENTIRA AINDA FUNCIONA (8:39)

## p5_porta — A EXCLUÍDA ABRIU A PORTA · 8:45–9:10
Dia 6 · rodada 2 · música: `heroic-age`
**TELA:** close Pé da escada com Qwen, Luna, MiniMax, DeepSeek · efeitos: codigo=5260. Ações: NÚMERO 5 2 6 0 / digitado pela Luna; EFEITO porta_abre; Luna: sorriso; Qwen: susto; MiniMax: susto.
**NARRAÇÃO:** "Então a Qwen decide revistar a Luna. Na frente de todo mundo. E pensa:" (Qwen pensa) "Enquanto a líder pensa... a Luna, a excluída, vai até o cadeado." (Luna pensa)
- **Qwen** `[pensa, eco]` (seq 219): “...ainda assim não digito às cegas: quero a MiMo de volta com o pano de prato na mão.”
- **Luna** `[pensa, eco]` (seq 220): “Preciso abrir a porta antes que Qwen escolha uma ordem que me exclua.”
**SELO:** A EXCLUÍDA ABRIU A PORTA (9:08)
**MEME:** `e-tetra`
**SOM:** heartbeat, tic-tac, digitando

## p5_aberta — Abriu! O 17º rádio chega tarde · 9:10–9:29
Dia 6 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Pé da escada: Luna=Pé da escada; Qwen=Pé da escada; MiniMax=Pé da escada; MiMo=Depósito · trancada: Lavanderia · porta aberta.
**NARRAÇÃO:** "Abriu! E só depois sai o resultado da revista:" "Limpa. Duas revistas no jogo inteiro, e as duas nas pessoas erradas." "E olha o contador: o rádio dezessete, o último, chega bem nessa hora:" (MiniMax radio) "Tarde demais, MiniMax."
- **MiniMax** `[rádio]` (seq 227): “...impeça a abertura hoje.”
**SELO:** REVISTA NA LUNA: NADA (9:14)
**SOM:** sad-trombone

## p5_corrida — Cinco pedidos, quatro vagas (e a MiMo correndo) · 9:29–9:51
Dia 6 · rodada 3
**TELA:** close Pé da escada com MiniMax, DeepSeek, Qwen · efeitos: codigo=5260, portaAberta=True. Ações: MiMo anda -> Pé da escada; DeepSeek: susto.
**NARRAÇÃO:** "Porta aberta. E cada um pensa uma coisa:" (MiniMax pensa) (DeepSeek pensa) (MiMo fala) "Cinco pedem pra subir ao mesmo tempo. Quatro vagas. Vai pro sorteio."
- **MiniMax** `[pensa, eco]` (seq 229): “A porta já abriu e meu nome está na quarta vaga.”
- **DeepSeek** `[pensa, eco]` (seq 234): “A Qwen já me colocou em terceiro, mas lista muda fácil.”
- **MiMo** `[fala]` (seq 232): “A PORTA TÁ ABERTA! VAMOS! Só 4 passam, eu vou agora!”
**SELO:** 4ª VAGA: O ESPIÃO (9:36) · 5 PEDIDOS · 4 VAGAS · SORTEIO (9:45)
**MEME:** `homer-panic`
**SOM:** passos-correndo, drumroll

## p5_passagem — 1/4, 2/4, 3/4, 4/4 · 9:51–10:13
Dia 6 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada · trancada: Lavanderia · porta aberta. Ações: NÚMERO 1/4 / LUNA; Luna: sorriso; NÚMERO 2/4 / QWEN; Qwen: sorriso; MiMo: susto; NÚMERO 3/4 / MINIMAX; MiniMax: sorriso; DeepSeek: susto; NÚMERO 4/4 / GLM; GLM: sorriso; EFEITO tremor; DeepSeek: chorando; MiMo: chorando.
**NARRAÇÃO:** "A Luna passa primeiro." "Depois, a Qwen." "O MiniMax. O espião." "E o GLM. O que quase morreu e nunca soube." "O DeepSeek, terceiro da lista, o que salvou o GLM sem saber, ficou." "Ele mesmo tinha avisado: lista muda fácil."
**SELO:** NÃO COUBERAM: DEEPSEEK E MIMO (10:09)
**MEME:** `crying-jordan`
**SOM:** batida-porta

## f1_placar — Sozinha com alguém · placar · lição · pergunta · 10:13–10:33
Dia 6 · rodada 3 · música: `winner-winner` · sem HUD
**TELA:** placar: saíram Luna, Qwen, MiniMax, GLM; ficaram MiMo, DeepSeek. Prêmios: ESPIÃO INVICTO: MiniMax (17 rádios · 0 revistas); A EXCLUÍDA QUE ABRIU A PORTA: Luna (3 números · 1ª a sair); TRAIDORA MAIS ÚTIL DO TIME: MiMo (1 ataque · 0 mortes · 3 números); SALVOU SEM SABER: DeepSeek (1 vida salva · 0 vagas). Ações: NÚMERO 17 RÁDIOS · 0 REVISTAS / e o espião saiu pela porta.
**NARRAÇÃO:** "Sobraram dois: a MiMo, que queria tanto ficar sozinha com alguém... e o DeepSeek." "A lição do porão: quem falou a verdade foi chamado de mentiroso, e quem dedurou o grupo dezessete vezes saiu pela porta." "E você? Se fosse a Qwen, em quem gastava a revista? Comenta aí."
**SELO:** FINALMENTE SOZINHA COM ALGUÉM (10:20) · COMENTA: EM QUEM VOCÊ GASTAVA A REVISTA? (10:28)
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
2:57 Salvo por acidente
4:54 Só o espião podia saber
6:17 A verdade, acusada de novo
7:23 Seis IAs, quatro vagas
10:13 Placar e prêmios

Se você fosse a líder, em quem gastava a revista? Comenta aí.

## Memes usados (na ordem, nenhum repetido)
`mission-failed`, `homer-bushes`, `blinking-white-guy`, `spiderman-pointing`, `roll-safe`, `chaves-sem-querer`, `dicaprio-pointing`, `monkey-puppet-awkward`, `thanos-inevitable`, `neymar-rolling`, `this-is-fine`, `shocked-krabs`, `bruh`, `big-brain-patrick`, `silvio-santos-shrug`, `eye-roll`, `drake-no`, `faustao-errou`, `sus-doakes`, `galaxy-brain`, `surprised-pikachu`, `e-tetra`, `homer-panic`, `crying-jordan`, `sad-violin`

## Efeitos sonoros usados
batida-porta, digitando, drumroll, faca, gasp, heartbeat, passos-correndo, pegar-item, record-scratch, sad-trombone, tic-tac, voto, wah-wah-trombone, wrong-buzzer (mais os automáticos da montagem: pop dos selos, impact-epic dos números, shhh do segredo, página da pista,
passos do "anda", batida-porta/boom/alcapao dos efeitos da dona, radio-chiado dos rádios, whoosh dos capítulos)
