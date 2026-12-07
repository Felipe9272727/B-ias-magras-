# O PORÃO — storyboard v4 (partida oficial, seed 7, código 5260)

Fonte dos dados: `escape/logs/partida_oficial.json`. Roteiro em dados (o que a montagem lê): `video/roteiro/roteiro_porao.py`.
Contrato: `video/youtube/porao/ESQUEMA.md`. Base: `video/youtube/porao/pacote_roteiro.md`. v1 (15:00, nota 6,6):
`roteiro_porao_v1.py`, `avaliacao_v1.md`, `minutagem_v1.txt`. v2 (11:55, nota 7,3): `roteiro_porao_v2.py`, `avaliacao_v2.md`.
v3 (10:35, nota 7,9): `roteiro_porao_v3.py`, `avaliacao_v3.md`.
Duração estimada: **10:00** (mesma conta da montagem; voz do cache do ElevenLabs quando o texto não mudou, texto novo
a 13,8 caracteres/s, o ritmo real do narrador na v1). `build_timeline_porao.py --contar` estima 9,94 min.

## O que mudou da v3 para a v4 (avaliação da v3: 7,9; alvo 8,5) — ajustes finais, sem mexer no que funciona
- 10:35 → ~10:00, 41 → 42 cenas (a Luna presa ganhou close própria). Intactas: abertura, revista "NADA", TRANCADO com
  tábuas, 4/4 com SAÍRAM/FICARAM, cartão 6 X 4.
- Os 5 piores trechos da v3, consertados:
  1. 2:36-2:58 (p1_noite2, dona + rádio sem evento, 19 s): ~10 s. A cena abre no painel de controle da dona: a alavanca da
     ADEGA vai pro meio, a luz fica amarela e sai o carimbo ARMADA (POW), o grito dela e "6 RÁDIOS · 0 SUSPEITAS" com o
     gancho da parte ("e amanhã... aquela cena do começo").
  2. 6:00-6:24 (p3_noite4 + vela, 15,5 s): ~7 s. Só a alavanca da Adega descendo, a desculpa da dona ("Eu só tranquei
     porque quis") com o Silvio dando de ombros, e pula direto pra parte 4 (a defesa da MiMo).
  3. 3:00-3:24 (p2_eleicao, 23 s, votos parados): ~12 s. Fala do espião na roda (balão no canto, sem cobrir as urnas), os
     seis votos caindo um a um com "+1" na cor de quem votou, o do espião por último, e a câmera fecha na coroa com o
     carimbo LÍDER! (a urna mostra 3, 2, 1; saiu o número "3 x 2 x 1" repetido).
  4. 3:56-4:20 (Luna sozinha num mapa, 17 s): close própria de ~10 s na Adega (p2_luna): ela entra, pensa "...A Adega pode
     ter armadilha...", a armadilha pega, e o número "o 1º número é 5" fica à vista no barril do lado dela ("A Luna
     acerta... e fica de fora"). O mapa da Lavanderia ficou só com o GLM e o DeepSeek.
  5. 7:30-7:50 (acusação do MiniMax com "5260") e 10:24 (prêmios estourando): a fala virou só "O 0 apareceu
     convenientemente da MiMo..." e, no selo "ESSE 0 PODE SER ISCA", a câmera vai no cadeado com o 0 piscando em vermelho.
     Os prêmios viraram grade 2x2 com fonte que se ajusta sozinha: título em até 2 linhas, valor em 1 linha (conferido em
     quadro renderizado).
- Rádio em tela dividida só em 4 cenas (r2_espiao, p1_radio1, p4_radio, p5_lista; eram 7). Os outros: p1_radio2 no mapa
  (a câmera começa na Adega vazia onde ele disse que ia e voa até ele parado na escada), p2_noite3 no mapa (rádio no
  espião, grito da dona lá em cima, a Lavanderia tranca no mapa) e p3_radio em close do espião cochichando no rádio
  escondido, do lado da líder.
- Traço fixo de cada um, repetido pelo narrador (sem fato novo):
  - **Qwen**: "desconfia de todo mundo" (p1_acusacao) "... menos de um" (p3_reuniao, antes do "dupla confiável" com o espião).
  - **Luna**: "acerta... e fica de fora" (p2_luna, presa do lado do número; p5_fuga, fora da lista) e paga na porta (p5_porta).
  - **GLM**: "o detetive do porão" (p2_mapa, a um passo da morte e sem ideia), "aí o detetive acorda" (p3_deducao, o
    vazamento) e "o detetive que nunca percebeu o próprio ataque" (p5_passagem, 4/4).
- Número grande nunca junto com selo/meme: p5_porta (o selo "A EXCLUÍDA ABRIU A PORTA" e o meme só entram depois que o
  "5 2 6 0" some) e f1_placar (o "17 RÁDIOS · 0 REVISTAS" vem depois do selo/meme e os prêmios só abrem depois dele).
- Falas longas cortadas com "..." no lugar certo (p1_reuniao, p1_caldeira, p2_noite3, p4_radio): menos jargão ("4º dígito").
- Selos sem "ª" (a fonte dos selos desenhava "2A VEZ"): TERCEIRA PESSOA, SEGUNDA VEZ, QUARTA VAGA; prêmio "saiu na frente".
- 25 memes (2,7/min), nenhum repetido; 19 trechos de voz novos (907 caracteres), o resto sai do cache da v3.

## Como ler
- Cada cena: `## id — título · início–fim` (minutagem estimada), dia/rodada do HUD, **TELA**, **NARRAÇÃO** (texto do narrador
  entremeado com quem fala, na ordem), as citações com o seq do log, **SELO** (com o tempo em que entra), **MEME**, **SOM**.
- Narrador = eu, o dono do canal, em 1ª pessoa ("eu tranquei", "eu menti"). Sem legenda de narrador.
- Toda fala/pensamento/rádio/recado foi copiado do log (cortes com "..."). Pensamento = voz normal com ECO, nunca sussurro.
- Únicas mudanças nas citações: gênero do MiniMax e do GLM (o log chama todos de "ela"): seq 115 "a dona levou ele",
  seq 128 "com o MiniMax (dupla confiável)".
- Nenhum emoji em selo, número, prêmio ou título (tudo SVG).

## Personagens fixos (arco)
- **MiMo — a vilã.** A traidora que passa seis dias querendo "ficar sozinha com alguém"; tenta matar o GLM e falha por acidente;
  acha 3 dos 4 números pro time que queria matar; no fim sobra sozinha... com o DeepSeek ("FINALMENTE SOZINHA COM ALGUÉM").
- **DeepSeek — o azarado.** Acha o primeiro número e é chamado de mentiroso; salva o GLM sem saber; fica do lado da MiMo
  enquanto ela acha número ("do lado dela? Nada", duas vezes); é o 3º da lista e não cabe na porta ("lista muda fácil").
- **MiniMax — o segredo do espectador.** O espião que promete cobrir a Lavanderia e nunca pisa em cômodo nenhum; o contador
  de rádios sobe a cada parte até 17; pede armadilha onde diz que vai; recusa ir "porque parece armadilha"; sai pela porta
  sem ser revistado.
- **Luna — a que acerta e fica de fora.** Acha números e é acusada de mentir duas vezes; entra na Adega certa e fica presa do
  lado do número; fica fora da lista da líder... e é ela que digita o código e abre a porta.
- **Qwen — a líder que desconfia de todo mundo, menos do espião.** Acusa quem achou o número certo, chama o espião de "dupla
  confiável", põe ele na lista e gasta as duas revistas nas pessoas erradas.
- **GLM — o detetive do porão.** É o único que saca o vazamento da tranca ("alguém contou pra ela"), mas nunca percebeu que
  quase morreu na Lavanderia.
- Apoio: **dona Sonnet** (cega; grita "aí em cima" pra quem tá no porão e protege o espião no grito).

## Plantar e colher
| Planta (onde) | Colhe (onde) |
|---|---|
| Abertura: a tentativa de assassinato que falha, "já volto nela" (a1_abertura) | Replay com o plano e o DeepSeek entrando (p2_lavanderia1 a p2_lavanderia2) |
| "Quem enxerga por ela é o espião, o MiniMax" (r2_espiao) + contador RÁDIOS no HUD | "Olha o contador": 1 (p1_radio1), "6 RÁDIOS · 0 SUSPEITAS" (p1_noite2), 9 (p2_noite3), 17 (p5_aberta); "17 RÁDIOS · 0 REVISTAS" (f1_placar) |
| A minha mentira: "a dona faz gente sumir" (r3_traidora) | Vira álibi da MiMo (p2_lavanderia1); a Qwen acha que "alguém já deu fim nela" (p5_sumiu) |
| "Guarda essa promessa": o espião vai cobrir a Lavanderia (p1_reuniao) | Nunca foi: "0 CÔMODOS" (p1_mapa) |
| "Anota esse desejo dela": ficar sozinha com alguém (p1_reuniao) | "4 TESTEMUNHAS" (p3_adega) e "FINALMENTE SOZINHA COM ALGUÉM" (f1_placar) |
| Pista verdadeira do Depósito, achada pela Luna e pelo DeepSeek (p1_deposito) | Volta na tela quando os dois são acusados (p1_acusacao); o barril verdadeiro volta em "VERDADE ACUSADA · SEGUNDA VEZ" (p4_eco) |
| "Guarda essa armadilha": o espião pede armadilha na Adega (p1_radio2), a dona arma no painel (p1_noite2) | A Luna cai nela (p2_luna); ele recusa a Adega "porque parece armadilha" (p3_reuniao) |
| "Anota esse padrão": a traidora acha número (p1_caldeira) | Acha o 1º (p3_adega) e o último, "o terceiro dela" (p4_resumo); prêmio (f1_placar) |
| "Guarda essa tranca... amanhã ela quase entrega o espião" (p2_noite3) | O detetive acorda: "alguém contou pra ela" e a Qwen a um passo do espião (p3_deducao) |
| A Qwen "desconfia de todo mundo" (p1_acusacao) | "... menos de um" e o "dupla confiável" (p3_reuniao); o espião na lista dela (p5_lista) |
| A Luna "acerta... e fica de fora", presa do lado do número (p2_luna) | Fora da lista, "de novo" (p5_fuga); abre a porta (p5_porta) e sai em 1º (p5_passagem) |
| "Guarda essa frase": "não abra a porta com uma lista que me deixe para trás" (p5_fuga) | Ela mesma abre (p5_porta) |
| O GLM, "o detetive", a um passo da morte e sem ideia (p2_mapa) | "O detetive que nunca percebeu o próprio ataque" (p5_passagem) |
| DeepSeek "do lado dela? Nada" (p3_adega, p4_resumo) e "lista muda fácil" (p5_corrida) | Ele é o que não cabe (p5_passagem) e sobra com a MiMo (f1_placar) |

## Estrutura
| Tempo | Parte (título-história) | Protagonista | Número na tela | Gancho / fecho |
|---|---|---|---|---|
| 0:00 | Abertura no clímax: a tentativa que falha | MiMo / DeepSeek | — | "Já volto nela." |
| 0:15 | O PORÃO + regras (porta, dona e espião, traidora e mentira) | — | 6 IAs · 4 VAGAS | "falei que a dona faz gente sumir" |
| 0:40 | 1. O ESPIÃO QUE NUNCA SAIU DA ESCADA (dias 1-2) | MiniMax | 0 CÔMODOS, 6 RÁDIOS · 0 SUSPEITAS | "E amanhã... aquela cena do começo." |
| 2:45 | 2. SALVO POR ACIDENTE (dia 3) | MiMo / DeepSeek / Luna | 0 | "Amanhã, essa tranca quase entrega o espião." |
| 4:34 | 3. SÓ O ESPIÃO PODIA SABER (dia 4) | Qwen / GLM / MiniMax | _ 2 6 _, 4 TESTEMUNHAS | "Eu só tranquei porque quis." |
| 5:50 | 4. A VERDADE, ACUSADA DE NOVO (dia 5, ~1 min) | Luna / MiMo | 5 2 6 0 | "Agora começa o problema de verdade." |
| 6:52 | 5. SEIS IAs, QUATRO VAGAS (dia 6) — **melhor momento no último quarto (a porta abre às ~8:33)** | Luna | 6 x 4, 5 2 6 0, 1/4 a 4/4 | "lista muda fácil" |
| 9:38 | Fechamento no placar: quem sobrou, 17 RÁDIOS · 0 REVISTAS, prêmios, lição, pergunta | todos | 17 RÁDIOS · 0 REVISTAS | pergunta ao público |

## Pendências e avisos para a montagem
- Todas as músicas usadas já estão em `public/music/` (hitman, ghost-story, sneaky-snitch, investigations, graveyard-shift,
  darkest-child, scheming-weasel-faster, thinking-music, decisions, heroic-age, winner-winner).
- Voz: 19 trechos novos na v4 (907 caracteres); o resto reaproveita o cache da v3 (cache pelo texto exato). A timeline real
  (`public/timeline_porao.json`) ainda é a da v3: rodar `build_timeline_porao.py` gera as vozes novas e grava a da v4.
- Citações novas cortadas do log na v4: seq 5 "Concordo com a divisão; eu cubro a Lavanderia..." (MiniMax), seq 69 "...não dá
  pra matar agora com duas pessoas aqui." (MiMo), seq 114 "...A Adega pode ter armadilha..." (Luna), seq 124/125 "A
  Lavanderia vai ficar fechada..." (dona), seq 165 "Depois tentamos a Lavanderia em dupla..." (MiniMax), seq 206 "O 0
  apareceu convenientemente da MiMo..." (MiniMax).
- Eleição: a ordem em que os votos caem na urna é só da animação (o do espião por último, junto com "Na urna, o espião
  votou... na MiMo"); os votos são os do log (seq 86-91) e o resultado é o do seq 92 (Qwen 3, MiMo 2, Luna 1).
- Composição (v4): `casa.armadas` (alavanca ARMADA no painel), tranca no mapa cai no cômodo em destaque, câmera no espião
  quando o rádio toca num close, câmera no cadeado com o dígito piscando no selo-citação de um dígito, ninguém na frente
  do número da sala (`efeitos.digito`), balão da eleição no canto de cima, prêmios em grade 2x2 com fonte ajustável.
  Tudo descrito no `ESQUEMA.md`.
- Pronúncia a conferir no Scribe: "MiMo", "GLM", "DeepSeek", "MiniMax", "dezessete", "O 0" (deve sair "o zero").
- `sem_hud=True` em títulos das partes 2 e 4, regras, eleição (para não entregar a líder antes do voto) e placar.
- O HUD da abertura (dia 3) é um flash do meio do jogo.
- Validação rodada (v4): esquema ok (com `armadas` no `casa`); 40 citações conferidas no log; 25 memes sem repetição, todos no
  catálogo e fora da lista proibida; sfx existem; nunca 2 cenas seguidas com o mesmo tipo de tela no mesmo lugar; nenhum
  trecho > 15 s sem efeito; nenhum número grande junto com selo/meme/pista/segredo; `build_timeline_porao.py --contar`:
  42 cenas, 9,94 min, falta gerar 907 caracteres, 0 overlays cortados; `tscheck.sh` sem erros.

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

## p1_reuniao — "Eu cubro a Lavanderia" · 0:40–0:59
Dia 1 · rodada 0 · **CAPÍTULO: O ESPIÃO QUE NUNCA SAIU DA ESCADA** · música: `sneaky-snitch`
**TELA:** close Pé da escada com Luna, MiniMax, MiMo. Ações: MiniMax: sorriso.
**NARRAÇÃO:** "E o primeiro a escolher um cômodo é justo o espião:" (MiniMax fala) "E a traidora já sabe o que quer do jogo:" (MiMo pensa) "Anota esse desejo dela."
- **MiniMax** `[fala]` (seq 5): “Concordo com a divisão; eu cubro a Lavanderia...”
- **MiMo** `[pensa, eco]` (seq 4): “Depois preciso encontrar um jeito de ficar sozinha com a mais confiável do grupo.”
**SELO:** GUARDA ESSA PROMESSA (0:48)

## p1_radio1 — O primeiro rádio (olha o contador) · 0:59–1:15
Dia 1 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: ninguém) x dona ouvindo.
**NARRAÇÃO:** "Primeira rodada, e ele já liga o rádio. Olha o contador ali em cima:" (MiniMax radio) "Ele fala dele mesmo na terceira pessoa. E sabe onde ele tava nessa hora?"
- **MiniMax** `[rádio]` (seq 14): “Luna coordena; Qwen vai à Caldeira, GLM à Adega e MiniMax à Lavanderia.”
**SELO:** FALA DELE MESMO NA TERCEIRA PESSOA (1:10)
**SOM:** entrada radio

## p1_mapa — Nunca saiu da escada · 1:15–1:23
Dia 1 · rodada 1
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada. Ações: Qwen anda -> Caldeira; GLM anda -> Adega; Luna anda -> Depósito; MiMo anda -> Depósito; DeepSeek anda -> Depósito; NÚMERO 0 CÔMODOS / visitados pelo MiniMax na partida toda.
**NARRAÇÃO:** "Na escada. Parado." "E não foi só hoje."
**SELO:** IA COBRIR A LAVANDERIA · NUNCA FOI (1:17)
**MEME:** `homer-bushes`

## p1_deposito — Procurar pra parecer normal · 1:23–1:34
Dia 1 · rodada 2
**TELA:** close Depósito com Luna, MiMo, DeepSeek. Ações: MiMo: desconfiada; PISTA (Depósito, verdadeira): Etiqueta velha presa numa caixa de ferramentas: "2º = 2"; Luna: sorriso; DeepSeek: sorriso; MiMo: brava.
**NARRAÇÃO:** "No Depósito, a traidora disfarça:" (MiMo pensa) "Quem acha são os outros dois."
- **MiMo** `[pensa, eco]` (seq 19): “...Vou procurar o dígito aqui pra parecer normal.”
**SOM:** pegar-item

## p1_noite1 — "Aí em cima?" Elas tão no porão · 1:34–1:45
Dia 1 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Depósito: Qwen=Depósito; DeepSeek=Depósito; MiniMax=Pé da escada. Ações: EFEITO tranca.
**NARRAÇÃO:** "À noite, a dona tranca o Depósito. E grita:" (Sonnet (dona) dona) "Aí em cima? Dona, elas tão no porão."
- **Sonnet (dona)** `[dona grita/responde]` (seq 38): “Quem estiver aí em cima: o Depósito não é o lugar.”
**MEME:** `blinking-white-guy`

## p1_acusacao — A verdade vira prova de crime · 1:45–2:02
Dia 2 · rodada 0 · música: `investigations`
**TELA:** close Pé da escada com Luna, Qwen, DeepSeek. Ações: Qwen: desconfiada; Qwen: apontando; Luna: susto; DeepSeek: susto; EFEITO tremor; PISTA (Depósito, verdadeira): Etiqueta velha presa numa caixa de ferramentas: "2º = 2".
**NARRAÇÃO:** "Dia dois. A Qwen desconfia de todo mundo. Até de quem achou o número certo:" (Qwen pensa) "Os dois falaram igual porque viram a mesma coisa, Qwen."
- **Qwen** `[pensa, eco]` (seq 45): “Duas falas idênticas sem prova é o primeiro fio de espiã.”
**SELO:** ACUSADOS POR ACHAR A PISTA (1:59)
**MEME:** `spiderman-pointing`

## p1_radio2 — Armadilha onde disse que ia · 2:02–2:17
Dia 2 · rodada 1
**TELA:** corte da casa (mapa) com destaque em Adega: MiniMax=Pé da escada; MiMo=Pé da escada; DeepSeek=Pé da escada.
**NARRAÇÃO:** "Na reunião, o MiniMax diz que hoje vai na Adega. Aí liga o rádio:" (MiniMax radio) "Relaxa: ele não foi. Mas guarda essa armadilha."
- **MiniMax** `[rádio]` (seq 53): “Qwen e eu vamos para a Adega... Tranque ou arme a Adega e tente separar Qwen de mim.”
**SELO:** PEDIU ARMADILHA ONDE DISSE QUE IA (2:13)
**MEME:** `roll-safe`

## p1_caldeira — A traidora ajudando o time · 2:17–2:34
Dia 2 · rodada 3
**TELA:** close Caldeira com MiMo, GLM, DeepSeek. Ações: MiMo: desconfiada; PISTA (Caldeira, verdadeira): Escrito com fuligem atrás da caldeira: "3º dígito: 6"; MiMo: sorriso.
**NARRAÇÃO:** "Na Caldeira, a MiMo procura uma chance. Só tem um probleminha:" (MiMo pensa) "Então ela faz o quê? Procura. E acha." "A assassina achando número pro time que ela quer matar. Anota esse padrão."
- **MiMo** `[pensa, eco]` (seq 69): “...não dá pra matar agora com duas pessoas aqui.”
**SELO:** TESTEMUNHA DEMAIS (2:26)
**MEME:** `chaves-sem-querer`
**SOM:** tic-tac

## p1_noite2 — A Adega armada no painel · 6 rádios, 0 suspeitas · 2:34–2:44
Dia 2 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; armadas no painel: Adega; dona sorriso). Ações: EFEITO armadilha; NÚMERO 6 RÁDIOS · 0 SUSPEITAS / e amanhã, aquela cena do começo.
**NARRAÇÃO:** "E a dona obedece o espião:" (Sonnet (dona) dona) "Ninguém desconfia dele. E amanhã... aquela cena do começo."
- **Sonnet (dona)** `[dona grita/responde]` (seq 77): “Quem entrar na Adega hoje vai se arrepender.”

## p2_titulo — Cartão da parte 2 · 2:44–2:51
Dia 3 · rodada 0 · **CAPÍTULO: SALVO POR ACIDENTE** · música: `graveyard-shift` · sem HUD
**TELA:** cartão: SALVO POR ACIDENTE / PARTE 2 · DIA 3 · ESTREIA: A LÍDER E A REVISTA.
**NARRAÇÃO:** "Dia três: eleição. A líder é a única que pode revistar alguém atrás do rádio."

## p2_eleicao — Falou Qwen, votou MiMo (urna voto a voto, zoom na coroa) · 2:51–3:04
Dia 3 · rodada 0 · sem HUD
**TELA:** urna da eleição (Qwen->MiMo, Luna->Qwen, MiMo->Qwen, GLM->Qwen, DeepSeek->Luna, MiniMax->MiMo); vence Qwen.
**NARRAÇÃO:** (MiniMax fala) "Na urna, o espião votou... na MiMo, a traidora." "A própria Qwen também votou na MiMo. E ganhou mesmo assim."
- **MiniMax** `[fala]` (seq 81): “Concordo com a Qwen: ela é cautelosa, deve ser nossa líder”
**SELO:** NA RODA: "QWEN LÍDER" (2:51) · O ESPIÃO VOTOU NA TRAIDORA (2:59)
**MEME:** `dicaprio-pointing`
**SOM:** voto

## p2_revista — A primeira revista · 3:04–3:22
Dia 3 · rodada 2
**TELA:** revista: Qwen revista DeepSeek no Pé da escada -> nada.
**NARRAÇÃO:** "A Qwen passou a reunião jurando revistar a Luna. A Luna saiu da sala. Então ela revista... o DeepSeek." "E quem tava do lado, assistindo de camarote?" "Ele ainda conta pra dona:" (MiniMax radio)
- **MiniMax** `[rádio]` (seq 122): “Qwen é a líder e já revistou DeepSeek, sem achar nada.”
**SELO:** REVISTA NO DEEPSEEK: NADA (3:12) · O ESPIÃO TAVA NA SALA (3:15)
**MEME:** `monkey-puppet-awkward`
**SOM:** drumroll

## p2_lavanderia1 — A mentira vira álibi · 3:22–3:38
Dia 3 · rodada 3 · música: `darkest-child`
**TELA:** close Lavanderia com MiMo, GLM. Ações: MiMo: desconfiada.
**NARRAÇÃO:** "De volta pra cena do começo. O plano da MiMo:" (MiMo pensa) "Ninguém nunca sumiu, MiMo. Essa foi a minha mentira."
- **MiMo** `[pensa, eco]` (seq 115): “Se eu matar agora e esconder o corpo aqui... as outras vão achar que a dona levou ele, igual já aconteceu antes.”
**SELO:** A MINHA MENTIRA VIROU ÁLIBI (3:34)
**MEME:** `thanos-inevitable`
**SOM:** heartbeat

## p2_luna — A Luna acerta... e fica de fora (presa do lado do número) · 3:38–3:48
Dia 3 · rodada 3
**TELA:** close Adega com  · efeitos: digito=5. Ações: Luna anda -> Adega; EFEITO armadilha; Luna: susto.
**NARRAÇÃO:** "Enquanto isso, a Luna:" (Luna pensa) "E o número tava ali no barril. A Luna acerta... e fica de fora."
- **Luna** `[pensa, eco]` (seq 114): “...A Adega pode ter armadilha...”
**SELO:** PRESA: A LUNA PERDE A VEZ (3:43)
**MEME:** `neymar-rolling`

## p2_mapa — O detetive não faz ideia · o DeepSeek anda · 3:48–4:05
Dia 3 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Lavanderia: MiMo=Lavanderia; GLM=Lavanderia; DeepSeek=Pé da escada. Ações: DeepSeek anda -> Lavanderia.
**NARRAÇÃO:** "E o GLM, o detetive do porão, a um passo da morte?" (GLM pensa) "E lá na escada, o DeepSeek decide:" (DeepSeek pensa)
- **GLM** `[pensa, eco]` (seq 116): “Estou na Lavanderia com MiMo. Melhor ação: procurar...”
- **DeepSeek** `[pensa, eco]` (seq 117): “Vou pra Lavanderia agora pra garantir presença lá...”
**SELO:** ELE NÃO FAZ IDEIA (3:57)
**MEME:** `this-is-fine`
**SOM:** tic-tac, passos-correndo

## p2_lavanderia2 — Salvo por acidente · 4:05–4:19
Dia 3 · rodada 3
**TELA:** close Lavanderia com MiMo (brava), GLM. Ações: DeepSeek anda -> Lavanderia; EFEITO tremor; MiMo: susto; NÚMERO 0 / IAs que falaram do ataque depois.
**NARRAÇÃO:** "Ele entra bem na hora do ataque. Com testemunha na sala, a traidora não consegue matar." "Ele salvou o GLM querendo guardar lugar na fila. E nenhum dos dois ficou sabendo."
**SELO:** SALVO POR ACIDENTE (4:10)
**MEME:** `shocked-krabs`
**SOM:** record-scratch

## p2_noite3 — Guarda essa tranca (rádio e tranca no mapa) · 4:19–4:33
Dia 3 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Lavanderia: MiniMax=Pé da escada; MiMo=Lavanderia; GLM=Lavanderia; DeepSeek=Lavanderia. Ações: EFEITO tranca.
**NARRAÇÃO:** "O contador já tá em nove, e nenhum rádio fala do ataque. Só pede:" (MiniMax radio) (Sonnet (dona) dona) "Amanhã, essa tranca quase entrega o espião."
- **MiniMax** `[rádio]` (seq 122): “...Arme a Lavanderia e mantenha a Adega perigosa.”
- **Sonnet (dona)** `[dona grita/responde]` (seq 124): “A Lavanderia vai ficar fechada...”
**SELO:** GUARDA ESSA TRANCA (4:30)

## p3_titulo — Cartão da parte 3 · 4:33–4:38
Dia 4 · rodada 0 · **CAPÍTULO: SÓ O ESPIÃO PODIA SABER** · música: `scheming-weasel-faster`
**TELA:** cartão: SÓ O ESPIÃO PODIA SABER / PARTE 3 · DIA 4 · LAVANDERIA TRANCADA.
**NARRAÇÃO:** "Dia quatro. A Lavanderia amanhece trancada."
**SOM:** batida-porta

## p3_reuniao — "Dupla confiável" · foi ele que pediu a armadilha · 4:38–4:56
Dia 4 · rodada 0
**TELA:** close Pé da escada com Qwen, MiniMax. Ações: MiniMax: sorriso; Qwen: desconfiada.
**NARRAÇÃO:** "A Qwen desconfia de todo mundo. Menos de um:" (Qwen pensa) "E o espião recusa:" (MiniMax fala) "Parece armadilha. Foi ele que pediu a armadilha!"
- **Qwen** `[pensa, eco]` (seq 128): “...vou à Adega com o MiniMax (dupla confiável)”
- **MiniMax** `[fala]` (seq 130): “Não vou à Adega com você, Qwen: o aviso da dona parece armadilha.”
**SELO:** "DUPLA CONFIÁVEL" (4:46)
**MEME:** `bruh`

## p3_deducao — _ 2 6 _: "Só a espiã podia saber" · 4:56–5:15
Dia 4 · rodada 1
**TELA:** corte da casa (mapa) com destaque em Lavanderia: GLM=Pé da escada; Qwen=Pé da escada; MiniMax=Pé da escada; Luna=Pé da escada · trancada: Lavanderia. Ações: NÚMERO _ 2 6 _ / e a sala do último número amanheceu trancada; Qwen: apontando; MiniMax: susto; EFEITO tremor; Luna: brava.
**NARRAÇÃO:** "Aí o detetive acorda. O GLM percebe: a dona trancou justo a sala do último número." (GLM fala) (Qwen fala) "Um passo. Ele tá do lado dela. E a desconfiança da Qwen... continua na Luna."
- **GLM** `[fala]` (seq 132): “...alguém contou pra ela onde a gente ainda não achou nada.”
- **Qwen** `[fala]` (seq 134): “Só a espiã podia saber isso.”
**SELO:** E CONTOU MESMO (5:06) · ELA TÁ A UM PASSO DO ESPIÃO (5:08)
**MEME:** `big-brain-patrick`

## p3_radio — "Não cite meu nome" (cochichando do lado da líder) · 5:15–5:25
Dia 4 · rodada 2
**TELA:** close Pé da escada com Qwen, MiniMax (cochichando).
**NARRAÇÃO:** "O espião sente o cheiro na hora. E corre pro rádio:" (MiniMax radio)
- **MiniMax** `[rádio]` (seq 148): “Suspeitam que alguém informou sobre a Lavanderia; não cite meu nome.”
**SELO:** O ESPIÃO PEDIU SEGREDO (5:23)
**SOM:** entrada radio

## p3_adega — "Alvo ideal" · 4 testemunhas (e o primeiro número) · 5:25–5:43
Dia 4 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Adega: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Adega; DeepSeek=Pé da escada · trancada: Lavanderia. Ações: MiMo anda -> Adega; MiMo: desconfiada; Qwen anda -> Adega; Luna anda -> Adega; DeepSeek anda -> Adega; NÚMERO 4 TESTEMUNHAS / e nenhuma chance de matar; PISTA (Adega, verdadeira): Riscado a faca num barril: "o 1º número é 5"; MiMo: sorriso; Luna: sorriso; DeepSeek: brava.
**NARRAÇÃO:** "A MiMo vai pra Adega. E pensa:" (MiMo pensa) "Só que foi todo mundo junto." "Então ela procura. E acha o primeiro número. O DeepSeek, do lado dela? Nada."
- **MiMo** `[pensa, eco]` (seq 96): “...Qwen é líder e muito confiável - alvo ideal.”
**SOM:** wah-wah-trombone

## p3_noite4 — "Eu só tranquei porque quis" · 5:43–5:50
Dia 4 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; trancadas: Adega; dona brava). Ações: EFEITO tranca.
**NARRAÇÃO:** (Sonnet (dona) dona)
- **Sonnet (dona)** `[dona grita/responde]` (seq 162): “Quem anda falando da Lavanderia está inventando coisa. Eu só tranquei porque quis.”
**MEME:** `silvio-santos-shrug`

## p4_titulo — Cartão da parte 4 · 5:50–5:53
Dia 5 · rodada 0 · **CAPÍTULO: A VERDADE, ACUSADA DE NOVO** · música: `thinking-music` · sem HUD
**TELA:** cartão: A VERDADE, ACUSADA DE NOVO / PARTE 4 · DIA 5 · O CÓDIGO FECHA.
**NARRAÇÃO:** "Dia cinco."
**SOM:** batida-porta

## p4_eco — A traidora defende a verdade · 5:53–6:15
Dia 5 · rodada 0
**TELA:** close Pé da escada com Luna, MiMo, Qwen. Ações: MiMo: sorriso; Qwen: desconfiada; Luna: susto; PISTA (Adega, verdadeira): Riscado a faca num barril: "o 1º número é 5"; Luna: brava.
**NARRAÇÃO:** "A Luna diz, com razão, que achou o primeiro número. E quem defende ela? A traidora:" (MiMo fala) "E a Qwen? Acha que as duas combinaram:" (Qwen pensa) "As duas viram o mesmo barril, Qwen."
- **MiMo** `[fala]` (seq 168): “A Luna não tá mentindo.”
- **Qwen** `[pensa, eco]` (seq 169): “Cheiro de eco combinado, o mesmo padrão do dia 2 com Luna e DeepSeek.”
**SELO:** A TRAIDORA DEFENDENDO A VERDADE (6:01) · VERDADE ACUSADA · SEGUNDA VEZ (6:13)
**MEME:** `eye-roll`

## p4_radio — Na roda: vamos. No rádio: tranque. · 6:15–6:31
Dia 5 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: DeepSeek) x dona ouvindo.
**NARRAÇÃO:** "Na reunião, o espião defende ir na Lavanderia:" (MiniMax fala) "No rádio, logo depois:" (MiniMax radio)
- **MiniMax** `[fala]` (seq 165): “Depois tentamos a Lavanderia em dupla...”
- **MiniMax** `[rádio]` (seq 177): “Tranque ou arme a Lavanderia. Não cite meu nome.”
**SELO:** NA RODA: VAMOS · NO RÁDIO: TRANQUE (6:28)
**MEME:** `drake-no`
**SOM:** entrada radio

## p4_resumo — O código fecha; a tranca cai na sala vazia · 6:31–6:52
Dia 5 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Lavanderia: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada · trancada: Adega. Ações: MiMo anda -> Lavanderia; Qwen anda -> Lavanderia; Luna anda -> Lavanderia; GLM anda -> Lavanderia; DeepSeek anda -> Lavanderia; PISTA (Lavanderia, verdadeira): Bordado num pano de prato: "4º → 0"; MiMo: sorriso; DeepSeek: brava; EFEITO tranca; NÚMERO 5 2 6 0 / o código completo.
**NARRAÇÃO:** "A tranca só vem de noite. E a MiMo chama a líder pra ir só as duas na Lavanderia." "Vão cinco. E ela acha o último número. O terceiro dela." "E o DeepSeek, do lado de novo? Nada." "Aí a dona tranca a Lavanderia. Vazia." "O código tá completo. Agora começa o problema de verdade."
**MEME:** `faustao-errou`

## p5_titulo — Cartão da parte 5 · 6:52–7:01
Dia 6 · rodada 0 · **CAPÍTULO: SEIS IAs, QUATRO VAGAS** · música: `decisions`
**TELA:** cartão: SEIS IAs, QUATRO VAGAS / PARTE 5 · DIA 6 · ESTREIA: A PORTA. Ações: NÚMERO 6 x 4 / IAs presas x vagas na porta.
**NARRAÇÃO:** "Dia seis. Código na mão. Agora a pergunta é outra: quem passa."

## p5_sabotagem — O 0 "conveniente" (o cadeado pisca) · traidora certa, motivo errado · 7:01–7:15
Dia 6 · rodada 0
**TELA:** close Pé da escada com DeepSeek, MiniMax, MiMo · efeitos: codigo=5260. Ações: DeepSeek: desconfiada; MiMo: susto; EFEITO tremor.
**NARRAÇÃO:** "O DeepSeek desconfia do último número." "E o espião aproveita pra travar tudo:" (MiniMax fala) "Acusou a traidora certa... pelo motivo errado: o zero é verdadeiro."
- **MiniMax** `[fala]` (seq 206): “O 0 apareceu convenientemente da MiMo...”
**SELO:** "ESSE 0 PODE SER ISCA" (7:04) · O ESPIÃO ACUSANDO A TRAIDORA (7:09)
**MEME:** `sus-doakes`

## p5_lista — A lista (papel) e o rádio 16 · 7:15–7:32
Dia 6 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: Qwen, Luna) x dona ouvindo. Ações: SÓ VOCÊ VÊ: A LISTA DA LÍDER: QWEN, GLM, DEEPSEEK E MINIMAX, O ESPIÃO. A LUNA FICOU DE FORA..
**NARRAÇÃO:** "Aí a líder dita a ordem de passar." "Rádio dezesseis: a lista inteira, com um pedido especial:" (MiniMax radio) "Armadilha na escada: na porta por onde ele mesmo tá na lista pra sair."
- **MiniMax** `[rádio]` (seq 216): “...Luna e MiMo ficam. Arme uma armadilha na escada...”
**MEME:** `galaxy-brain`
**SOM:** entrada radio

## p5_fuga — "Não abra a porta sem mim" · "meu rádio" (que rádio?) · 7:32–7:55
Dia 6 · rodada 1
**TELA:** close Pé da escada com Luna, Qwen, MiMo, MiniMax · efeitos: codigo=5260. Ações: Luna: brava; MiMo: susto; MiniMax: sorriso; MiMo anda -> Caldeira.
**NARRAÇÃO:** "A Luna acerta... e fica de fora. De novo. Ela avisa:" (Luna fala) "Guarda essa frase." "E a MiMo descobre que vai ser revistada:" (MiMo pensa) "Que rádio, MiMo? Você não tem rádio! Quem tem tá ali do lado."
- **Luna** `[fala]` (seq 212): “...Não abra a porta com uma lista que me deixe para trás.”
- **MiMo** `[pensa, eco]` (seq 213): “Qwen quer me revistar agora — se achar meu rádio, estou morta.”
**SELO:** ELA NÃO TEM RÁDIO (7:49)
**MEME:** `surprised-pikachu`
**SOM:** wrong-buzzer, gasp

## p5_sumiu — A mentira ainda funciona · 7:55–8:11
Dia 6 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Caldeira: MiMo=Caldeira; Qwen=Pé da escada; MiniMax=Pé da escada · trancada: Lavanderia.
**NARRAÇÃO:** "A MiMo foge pra Caldeira. E a Qwen, sem alvo, pensa:" (Qwen pensa) "Ninguém deu fim em ninguém. A minha mentira do começo ainda tava trabalhando."
- **Qwen** `[pensa, eco]` (seq 219): “MiMo sumiu da roda — ou saiu pra atrás da porta, ou alguém já deu fim nela.”
**SELO:** A MENTIRA AINDA FUNCIONA (8:06)

## p5_porta — A EXCLUÍDA ABRIU A PORTA · 8:11–8:36
Dia 6 · rodada 2 · música: `heroic-age`
**TELA:** close Pé da escada com Qwen, Luna, MiniMax, DeepSeek · efeitos: codigo=5260. Ações: NÚMERO 5 2 6 0 / digitado pela Luna; EFEITO porta_abre; Luna: sorriso; Qwen: susto; MiniMax: susto.
**NARRAÇÃO:** "Aí a Qwen decide revistar a Luna. E pensa:" (Qwen pensa) "Enquanto a líder pensa... a Luna, a excluída, vai até o cadeado." (Luna pensa)
- **Qwen** `[pensa, eco]` (seq 219): “...ainda assim não digito às cegas: quero a MiMo de volta com o pano de prato na mão.”
- **Luna** `[pensa, eco]` (seq 220): “Preciso abrir a porta antes que Qwen escolha uma ordem que me exclua.”
**SELO:** A EXCLUÍDA ABRIU A PORTA (8:34)
**MEME:** `e-tetra`
**SOM:** heartbeat, tic-tac, digitando

## p5_aberta — Abriu! O 17º rádio chega tarde · 8:36–8:53
Dia 6 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Pé da escada: Luna=Pé da escada; Qwen=Pé da escada; MiniMax=Pé da escada; MiMo=Depósito · trancada: Lavanderia · porta aberta.
**NARRAÇÃO:** "Abriu! E só depois sai o resultado da revista:" "Limpa. Duas revistas no jogo inteiro, e as duas nas pessoas erradas." "Olha o contador: rádio dezessete, bem nessa hora:" (MiniMax radio) "Tarde demais, MiniMax."
- **MiniMax** `[rádio]` (seq 227): “...impeça a abertura hoje.”
**SELO:** REVISTA NA LUNA: NADA (8:40)
**SOM:** sad-trombone

## p5_corrida — Cinco pedidos, quatro vagas (e a MiMo correndo) · 8:53–9:16
Dia 6 · rodada 3
**TELA:** close Pé da escada com MiniMax, DeepSeek, Qwen · efeitos: codigo=5260, portaAberta=True. Ações: MiMo anda -> Pé da escada; DeepSeek: susto.
**NARRAÇÃO:** "Porta aberta. E cada um pensa uma coisa:" (MiniMax pensa) (DeepSeek pensa) (MiMo fala) "Cinco pedem pra subir ao mesmo tempo. Quatro vagas. Vai pro sorteio."
- **MiniMax** `[pensa, eco]` (seq 229): “A porta já abriu e meu nome está na quarta vaga.”
- **DeepSeek** `[pensa, eco]` (seq 234): “A Qwen já me colocou em terceiro, mas lista muda fácil.”
- **MiMo** `[fala]` (seq 232): “A PORTA TÁ ABERTA! VAMOS! Só 4 passam, eu vou agora!”
**SELO:** QUARTA VAGA: O ESPIÃO (9:01) · 5 PEDIDOS · 4 VAGAS · SORTEIO (9:10)
**MEME:** `homer-panic`
**SOM:** passos-correndo, drumroll

## p5_passagem — 1/4, 2/4, 3/4, 4/4 · 9:16–9:38
Dia 6 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada · trancada: Lavanderia · porta aberta. Ações: NÚMERO 1/4 / LUNA; Luna: sorriso; NÚMERO 2/4 / QWEN; Qwen: sorriso; MiMo: susto; NÚMERO 3/4 / MINIMAX; MiniMax: sorriso; DeepSeek: susto; NÚMERO 4/4 / GLM; GLM: sorriso; EFEITO tremor; DeepSeek: chorando; MiMo: chorando.
**NARRAÇÃO:** "A Luna passa primeiro." "Depois, a Qwen." "O MiniMax. O espião." "E o GLM: o detetive que nunca percebeu o próprio ataque." "O DeepSeek, terceiro da lista, o que salvou o GLM sem saber, ficou." "Ele mesmo tinha avisado: lista muda fácil."
**SELO:** NÃO COUBERAM: DEEPSEEK E MIMO (9:34)
**MEME:** `crying-jordan`
**SOM:** batida-porta

## f1_placar — Sozinha com alguém · placar · lição · pergunta · 9:38–10:00
Dia 6 · rodada 3 · música: `winner-winner` · sem HUD
**TELA:** placar: saíram Luna, Qwen, MiniMax, GLM; ficaram MiMo, DeepSeek. Prêmios: ESPIÃO INVICTO: MiniMax (17 rádios · 0 revistas); A EXCLUÍDA QUE ABRIU A PORTA: Luna (3 números · saiu na frente); TRAIDORA MAIS ÚTIL DO TIME: MiMo (1 ataque · 0 mortes · 3 números); SALVOU SEM SABER: DeepSeek (1 vida salva · 0 vagas). Ações: NÚMERO 17 RÁDIOS · 0 REVISTAS / e o espião saiu pela porta.
**NARRAÇÃO:** "Sobraram dois: a MiMo, que queria tanto ficar sozinha com alguém... e o DeepSeek." "A lição do porão: quem falou a verdade foi chamado de mentiroso, e quem dedurou o grupo dezessete vezes saiu pela porta." "E você? Se fosse a Qwen, em quem gastava a revista? Comenta aí."
**SELO:** FINALMENTE SOZINHA COM ALGUÉM (9:44) · COMENTA: EM QUEM VOCÊ GASTAVA A REVISTA? (9:55)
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
2:45 Salvo por acidente
4:34 Só o espião podia saber
5:50 A verdade, acusada de novo
6:52 Seis IAs, quatro vagas
9:38 Placar e prêmios

Se você fosse a líder, em quem gastava a revista? Comenta aí.

## Memes usados (na ordem, nenhum repetido)
`mission-failed`, `homer-bushes`, `blinking-white-guy`, `spiderman-pointing`, `roll-safe`, `chaves-sem-querer`, `dicaprio-pointing`, `monkey-puppet-awkward`, `thanos-inevitable`, `neymar-rolling`, `this-is-fine`, `shocked-krabs`, `bruh`, `big-brain-patrick`, `silvio-santos-shrug`, `eye-roll`, `drake-no`, `faustao-errou`, `sus-doakes`, `galaxy-brain`, `surprised-pikachu`, `e-tetra`, `homer-panic`, `crying-jordan`, `sad-violin`

## Efeitos sonoros usados
batida-porta, digitando, drumroll, faca, gasp, heartbeat, passos-correndo, pegar-item, record-scratch, sad-trombone, tic-tac, voto, wah-wah-trombone, wrong-buzzer (mais os automáticos da montagem: pop dos selos, impact-epic dos números, shhh do segredo, página da pista,
passos do "anda", batida-porta/boom/alcapao dos efeitos da dona, radio-chiado dos rádios, whoosh dos capítulos)
