# O PORÃO — storyboard v5 (partida oficial, seed 7, código 5260)

Fonte dos dados: `escape/logs/partida_oficial.json`. Roteiro em dados (o que a montagem lê): `video/roteiro/roteiro_porao.py`.
Contrato: `video/youtube/porao/ESQUEMA.md`. Base: `video/youtube/porao/pacote_roteiro.md`. v1 (15:00, nota 6,6):
`roteiro_porao_v1.py`, `avaliacao_v1.md`, `minutagem_v1.txt`. v2 (11:55, nota 7,3): `roteiro_porao_v2.py`, `avaliacao_v2.md`.
v3 (10:35, nota 7,9): `roteiro_porao_v3.py`, `avaliacao_v3.md`. v4 (10:05): `roteiro_porao_v4.py`.
Duração estimada: **11:00** (minutagem abaixo = a da montagem com a voz do cache e texto novo a 14,5 caracteres/s);
no ritmo real do narrador (13,4 caracteres/s) o texto novo soma ~12 s: **~11:12**.

## O que mudou da v4 para a v5 — o dono achou a v4 confusa: "as regras têm que ser melhor explicadas"
- **Tutorial de ~75 s** (0:21–1:36) no lugar das 3 cenas de regra (~19 s), logo depois da abertura no clímax e do título.
  Cada passo = 1 frase do narrador + 1 imagem com as personagens e os cômodos reais, animada no ritmo da fala (a montagem
  grava o início e o texto de cada narração na encenação e a animação dispara na palavra-chave):
  1. **t1_elenco** (0:21, ~10 s) — o pé da escada no escuro; cada uma acende no holofote quando o narrador diz o nome, dá um
     pulinho e ganha a placa com nome e traço: Luna A ORGANIZADA, Qwen A DESCONFIADA, GLM O DETETIVE, DeepSeek O AZARADO,
     MiMo A PRESTATIVA, MiniMax O QUIETINHO (a câmera vai de uma em uma).
  2. **t2_comodos** (0:31, ~9 s) — o mapa do porão: os 5 cômodos piscam; nos 4 de número aparece o papel "1º ? 2º ? 3º ? 4º ?";
     os papéis voam pro cadeado da porta, a câmera fecha nele e entra o cadeado grande com as 4 rodas (ADEGA, DEPÓSITO,
     CALDEIRA, LAVANDERIA) girando + "OS 4 JUNTOS ABREM A PORTA"; depois "SÓ 4 PASSAM": 4 portas iluminadas com os rostos
     sorteando e as 6 em baixo, "6 PRESAS · 4 VAGAS · QUEM PASSA?" (meme `math-lady`).
  3. **t3_rotina** (0:40, ~11 s) — régua do dia no alto (MANHÃ: REUNIÃO · RODADA 1/2/3: 1 AÇÃO · NOITE: A DONA AGE) acendendo
     na fala; reunião com balão passando de uma em uma; 3 botões ANDA / PROCURA / CONVERSA + "UMA COISA SÓ POR RODADA"; a
     Luna no Depósito com a lupa: NADA, NADA, ACHOU! e "É SORTE".
  4. **t4_poderes** (0:51, ~9 s) — a casa da dona: "A DONA DA CASA · SONNET · 1 VEZ POR NOITE"; cada poder entra quando é dito
     (cartão animado + a alavanca do painel mexendo): TRANCA UM CÔMODO (tábuas), APAGA A LUZ (lâmpada pisca e apaga), ARMA
     ARMADILHA (a armadilha fecha), BILHETE FALSO (o bilhete cai e leva o carimbo FALSO).
  5. **t5_espiao** (1:00, ~9 s) — a dona no alto do mapa: carimbo CEGA e os 4 poderes cinza com cadeado, só o BILHETE livre
     ("SEM NOTÍCIA: SÓ BILHETE", a regra real do motor); o rádio do MiniMax manda ondas até ela, os poderes destravam ("COM
     NOTÍCIA, ELA PODE TUDO"); zoom no MiniMax: "O QUIETINHO" riscado -> carimbo ESPIÃO + SÓ VOCÊ VÊ (meme `side-eye-dog`).
  6. **t6_lideranca** (1:10, ~7 s) — "DIA 3: ELEIÇÃO DA LÍDER", a coroa pulando de cabeça em cabeça (sem entregar quem ganha);
     "SÓ A LÍDER REVISTA", a lupa passeia pela fila e o raio-x mostra o rádio no bolso do MiniMax: "ACHOU O RÁDIO? FIM DO
     ESPIÃO" + "1 REVISTA... E DEPOIS 8 RODADAS DE ESPERA".
  7. **t7_traidora** (1:17, ~9 s) — a MiMo grande com a placa "A PRESTATIVA" riscada -> TRAIDORA; dois quadros da Lavanderia:
     "SOZINHA COM 1: MATA" (MiMo e GLM, o lampião pisca) + o rosto do GLM voando pra ela, "VESTE O ROSTO DA VÍTIMA"; e
     "COM TESTEMUNHA: NÃO DÁ" (o DeepSeek entra e cai um X vermelho) — é a regra que explica a abertura.
  8. **t8_mentira** (1:25, ~6 s) — o papel "A REGRA QUE EU CONTEI PRA ELAS" com o texto real do motor ("Às vezes a dona dá um
     fim em alguém, e a pessoa simplesmente some.") e o carimbo MENTIRA; depois as 6 caras: 5 "ACREDITOU" e a MiMo "SÓ ELA SABE".
  9. **t9_hud** (1:31, ~5 s) — o HUD de verdade gigante no meio do mapa; na palavra, um contorno pulsando e uma seta em cada
     parte: NÚMEROS ("? = NÚMERO QUE AINDA FALTA ACHAR"), VAGAS ("SÓ 4 SAEM PELA PORTA"), RÁDIOS ("CADA RECADO DO ESPIÃO
     PRA DONA"); no fim o HUD encolhe e voa pro canto, onde fica no resto do vídeo.
- **Cartão do dia** (c1..c6, encenação 'dia', ~4-6 s, sem HUD) no começo de cada dia: placa da parte no alto (partes 1 a 5),
  "DIA N de 7", o cadeado grande com as 4 rodas por cômodo (o número novo gira e brilha; o que falta é "?"), "N DE 4 NÚMEROS
  ACHADOS", chips RÁDIOS DO ESPIÃO / VAGAS / o que a dona fez na noite (DEPÓSITO TRANCADO, ADEGA COM ARMADILHA, LAVANDERIA
  TRANCADA, ADEGA TRANCADA) e 1 frase do que está em jogo. Os cartões das partes 2 a 5 (titulo) viraram cartões do dia;
  o dia 1 e o dia 2 ganharam cartão novo.
- Cada número achado diz quem achou, onde e qual é: "Quem acha são a Luna e o DeepSeek: o segundo número é dois",
  "acha o terceiro número: seis", "o primeiro número: cinco. A Luna também", "o último número: zero"; o papel da pista
  mostra "ACHADO POR <NOME> NO <CÔMODO>" (5º campo `quem` do item `pista`).
- Todo rádio lembra que é o espião contando pra dona ("o espião já usa o rádio pra contar tudo pra dona", "Aí conta pra dona,
  no rádio", "Só pede pra dona", "corre pro rádio, avisar a dona", "E no rádio, pra dona", "o espião passa a lista inteira
  pra dona", "o espião manda o rádio dezessete pra dona"); a noite 1 explica que a tranca veio do rádio ("a dona usa o que
  o espião contou").
- Cortes pra caber: saíram o "5 2 6 0 / agora começa o problema de verdade" do p4_resumo (o cartão do dia 6 mostra o código
  fechando), o rádio repetido do p2_revista ("já revistou DeepSeek, sem achar nada"), a 2ª frase do p5_sumiu, o "a própria
  Qwen votou na MiMo" da eleição e o "6 x 4" do título da parte 5 (o cartão do dia já mostra VAGAS 4). Intactas: abertura,
  revista "NADA", TRANCADO, a porta e o 4/4, placar.
- 27 memes (2,5/min), nenhum repetido (novos: `math-lady`, `side-eye-dog`); música nova no tutorial: `monkeys-spinning-monkeys`.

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
  acha 3 dos 4 números pro time que queria matar (a "prestativa" do tutorial); no fim sobra sozinha... com o DeepSeek ("FINALMENTE SOZINHA COM ALGUÉM").
- **DeepSeek — o azarado.** Acha o primeiro número e é chamado de mentiroso; salva o GLM sem saber; fica do lado da MiMo
  enquanto ela acha número ("do lado dela? Nada", duas vezes); é o 3º da lista e não cabe na porta ("lista muda fácil").
- **MiniMax — o segredo do espectador.** "O quietinho" do tutorial: o espião que promete cobrir a Lavanderia e nunca pisa em cômodo nenhum; o contador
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
| Abertura: a tentativa de assassinato que falha, "já volto nela" (a1_abertura) + a regra "com testemunha, não dá" (t7_traidora) | Replay com o plano e o DeepSeek entrando (p2_lavanderia1 a p2_lavanderia2) |
| "Quem conta tudo pra ela, pelo rádio, é um espião: o quietinho, o MiniMax" (t5_espiao) + o contador RÁDIOS DO ESPIÃO explicado no HUD (t9_hud) e nos cartões do dia | "Olha o contador": 1 (p1_radio1), "6 RÁDIOS · 0 SUSPEITAS" (p1_noite2), 9 (p2_noite3), 17 (p5_aberta); "17 RÁDIOS · 0 REVISTAS" (f1_placar) |
| A minha mentira: "a dona faz gente sumir", só a traidora sabe (t8_mentira) | Vira álibi da MiMo (p2_lavanderia1); a Qwen acha que "alguém já deu fim nela" (p5_sumiu) |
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
| "No dia três, elegem uma líder, que pode revistar alguém" (t6_lideranca) | A eleição e a revista "NADA" no DeepSeek com o espião do lado (p2_eleicao, p2_revista); "duas revistas, as duas nas pessoas erradas" (p5_aberta) |

## Estrutura
| Tempo | Parte (título-história) | Protagonista | Número na tela | Gancho / fecho |
|---|---|---|---|---|
| 0:00 | Abertura no clímax: a tentativa que falha | MiMo / DeepSeek | — | "Já volto nela." |
| 0:15 | O PORÃO (pedido do público) | — | — | "tranquei seis IAs num porão" |
| 0:21 | Tutorial: as 6, os cômodos e o cadeado, o dia, a dona, o espião, a líder, a traidora, a mentira, o HUD | todas | 4 VAGAS, 1º ? 2º ? 3º ? 4º ? | "os rádios do espião" (o HUD voa pro canto) |
| 1:36 | 1. O ESPIÃO QUE NUNCA SAIU DA ESCADA (dias 1-2) | MiniMax | DIA 1 _ _ _ _, 0 CÔMODOS, DIA 2 _ 2 _ _, 6 RÁDIOS · 0 SUSPEITAS | "E amanhã... aquela cena do começo." |
| 3:51 | 2. SALVO POR ACIDENTE (dia 3) | MiMo / DeepSeek / Luna | DIA 3 _ 2 6 _, 0 | "Amanhã, essa tranca quase entrega o espião." |
| 5:36 | 3. SÓ O ESPIÃO PODIA SABER (dia 4) | Qwen / GLM / MiniMax | DIA 4 _ 2 6 _, 4 TESTEMUNHAS | "Eu só tranquei porque quis." |
| 6:55 | 4. A VERDADE, ACUSADA DE NOVO (dia 5, ~1 min) | Luna / MiMo | DIA 5 5 2 6 _ | "Aí a dona tranca a Lavanderia. Vazia." |
| 7:55 | 5. SEIS IAs, QUATRO VAGAS (dia 6) — **melhor momento no último quarto (a porta abre às ~9:20)** | Luna | DIA 6 5 2 6 0, 1/4 a 4/4 | "lista muda fácil" |
| 10:39 | Fechamento no placar: quem sobrou, 17 RÁDIOS · 0 REVISTAS, prêmios, lição, pergunta | todos | 17 RÁDIOS · 0 REVISTAS | pergunta ao público |

## Pendências e avisos para a montagem
- Músicas: todas em `public/music/` (hitman, ghost-story, monkeys-spinning-monkeys, sneaky-snitch, investigations,
  graveyard-shift, darkest-child, scheming-weasel-faster, thinking-music, decisions, heroic-age, winner-winner).
- Voz: texto novo da v5: 2.134 caracteres (tutorial, cartões do dia e frases de clareza); o resto sai do cache (texto exato).
  A timeline real (`public/timeline_porao.json`) ainda não é a da v5: rodar `build_timeline_porao.py` gera as vozes e grava.
- A montagem grava `visual.narras: [{at, dur, texto}]` em toda encenação (o tutorial anima na palavra dita); a pista aceita
  o 5º campo `quem` ("ACHADO POR ..."). Os dois já estão em `build_timeline_porao.py`.
- O HUD do tutorial (t9_hud) usa o `HudPoraoView` de verdade; os contornos de NÚMEROS / VAGAS / RÁDIOS foram medidos no
  Chromium com o HUD atual (constante `TRECHO_HUD` em `EncenacaoPorao.tsx`): se o layout do HUD mudar, medir de novo.
- Cartões do dia e tutorial com `sem_hud` (eles mesmos mostram a situação). Sem `cap` nos cartões: o título da parte vai na
  placa do próprio cartão (a FaixaCapitulo não aparece em cima dele). Entrada `whoosh` nos cartões.
- Citações: as mesmas 39 da v4 menos 1 cortada (rádio do p2_revista); a regra da mentira no papel do t8 é o texto do motor
  (`escape/motor_porao.py`, regra contada a todas). Pronúncia a conferir no Scribe: "MiMo", "GLM", "DeepSeek", "MiniMax",
  "Sonnet", "dezessete", "zero".
- O HUD da abertura (dia 3) é um flash do meio do jogo.
- Validação (v5): esquema ok (passos novos e campos do cartão do dia); 39 citações conferidas no log (números por extenso
  normalizados: "o zero" = "o 0"); 27 memes sem repetição, no catálogo e fora da lista proibida; sfx existem; nunca 2 cenas
  seguidas com a mesma tela (cada passo de encenação conta como tela própria); nenhum trecho > 15 s sem efeito;
  `build_timeline_porao.py --contar` e `tscheck.sh` sem erros (50 cenas, 11,01 min, falta gerar 2.134 caracteres, 0 overlays cortados).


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

## t1_elenco — Tutorial 1: as seis (nome e traço) · 0:21–0:31
Dia 1 · rodada 0 · música: `monkeys-spinning-monkeys` · sem HUD
**TELA:** encenação 'elenco' (tutorial, anima na palavra dita; ver 'O que mudou').
**NARRAÇÃO:** "A Luna, a organizada. A Qwen, a desconfiada. O GLM, o detetive." "O DeepSeek, o azarado. A MiMo, a prestativa. E o MiniMax, o quietinho."

## t2_comodos — Tutorial 2: 5 cômodos, 4 números, o cadeado, 4 vagas · 0:31–0:40
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação 'comodos' (tutorial, anima na palavra dita; ver 'O que mudou').
**NARRAÇÃO:** "Cinco cômodos. Em quatro deles, tem um número escondido." "Os quatro juntos abrem o cadeado da porta." "Mas só quatro passam."
**MEME:** `math-lady`

## t3_rotina — Tutorial 3: o dia (reunião + 3 rodadas, 1 ação) e a sorte · 0:40–0:51
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação 'rotina' (tutorial, anima na palavra dita; ver 'O que mudou').
**NARRAÇÃO:** "Todo dia: reunião de manhã e três rodadas." "Em cada rodada, uma coisa só: anda, procura ou conversa." "E achar número é sorte: às vezes não acha nada."

## t4_poderes — Tutorial 4: a dona e os 4 poderes · 0:51–1:00
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação 'poderes' (tutorial, anima na palavra dita; ver 'O que mudou').
**NARRAÇÃO:** "Lá em cima mora a dona, a Sonnet." "Toda noite ela atrapalha: tranca um cômodo, apaga a luz, arma armadilha ou joga bilhete falso."

## t5_espiao — Tutorial 5: a dona é cega, o espião conta pelo rádio · 1:00–1:10
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação 'espiao' (tutorial, anima na palavra dita; ver 'O que mudou').
**NARRAÇÃO:** "Só que ela é cega: sem notícia, só joga bilhete." "Quem conta tudo pra ela, pelo rádio, é um espião." "O quietinho, o MiniMax."
**MEME:** `side-eye-dog`
**SOM:** radio-chiado

## t6_lideranca — Tutorial 6: a líder e a revista · 1:10–1:16
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação 'lideranca' (tutorial, anima na palavra dita; ver 'O que mudou').
**NARRAÇÃO:** "No dia três, elegem uma líder, que pode revistar alguém. Se achar o rádio, o espião morre."

## t7_traidora — Tutorial 7: a traidora (sozinha mata; com testemunha, não) · 1:16–1:25
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação 'matar' (tutorial, anima na palavra dita; ver 'O que mudou').
**NARRAÇÃO:** "E a prestativa, a MiMo, é a traidora." "Sozinha com alguém, ela mata e veste o rosto da vítima. Com testemunha, não dá."
**SOM:** faca

## t8_mentira — Tutorial 8: a minha mentira · 1:25–1:31
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação 'mentira' (tutorial, anima na palavra dita; ver 'O que mudou').
**NARRAÇÃO:** "E eu menti: falei que a dona faz gente sumir." "Só a traidora sabe que é mentira."

## t9_hud — Tutorial 9: o HUD · 1:31–1:36
Dia 1 · rodada 0 · sem HUD
**TELA:** encenação 'hud' (tutorial, anima na palavra dita; ver 'O que mudou').
**NARRAÇÃO:** "E aqui em cima: os números achados, as vagas e os rádios do espião."

## c1_dia — Cartão do dia 1 · parte 1 · 1:36–1:41
Dia 1 · rodada 0 · música: `sneaky-snitch` · sem HUD
**TELA:** cartão do dia: DIA 1 de 7 · cadeado _ _ _ _ · rádios do espião 0 · vagas 4 · placa PARTE 1: O ESPIÃO QUE NUNCA SAIU DA ESCADA.
**NARRAÇÃO:** "Dia um. Nenhum número ainda. Primeiro, elas dividem os cômodos."
**SOM:** entrada whoosh

## p1_reuniao — "Eu cubro a Lavanderia" · 1:41–1:59
Dia 1 · rodada 0
**TELA:** close Pé da escada com Luna, MiniMax, MiMo. Ações: MiniMax: sorriso.
**NARRAÇÃO:** "E o primeiro a escolher um cômodo é justo o espião:" (MiniMax fala) "E a traidora já sabe o que quer do jogo:" (MiMo pensa) "Anota esse desejo dela."
- **MiniMax** `[fala]` (seq 5): “Concordo com a divisão; eu cubro a Lavanderia...”
- **MiMo** `[pensa, eco]` (seq 4): “Depois preciso encontrar um jeito de ficar sozinha com a mais confiável do grupo.”
**SELO:** GUARDA ESSA PROMESSA (1:48)

## p1_radio1 — O primeiro rádio (olha o contador) · 1:59–2:13
Dia 1 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: ninguém) x dona ouvindo.
**NARRAÇÃO:** "Primeira rodada, e o espião já usa o rádio pra contar tudo pra dona:" (MiniMax radio) "E sabe onde ele tava nessa hora?"
- **MiniMax** `[rádio]` (seq 14): “Luna coordena; Qwen vai à Caldeira, GLM à Adega e MiniMax à Lavanderia.”
**SELO:** FALA DELE MESMO NA TERCEIRA PESSOA (2:10)
**SOM:** entrada radio

## p1_mapa — Nunca saiu da escada · 2:13–2:21
Dia 1 · rodada 1
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada. Ações: Qwen anda -> Caldeira; GLM anda -> Adega; Luna anda -> Depósito; MiMo anda -> Depósito; DeepSeek anda -> Depósito; NÚMERO 0 CÔMODOS / visitados pelo MiniMax na partida toda.
**NARRAÇÃO:** "Na escada. Parado." "E não foi só hoje."
**SELO:** IA COBRIR A LAVANDERIA · NUNCA FOI (2:15)
**MEME:** `homer-bushes`

## p1_deposito — Procurar pra parecer normal · 2:21–2:32
Dia 1 · rodada 2
**TELA:** close Depósito com Luna, MiMo, DeepSeek. Ações: MiMo: desconfiada; PISTA (Depósito, verdadeira, achado por Luna): Etiqueta velha presa numa caixa de ferramentas: "2º = 2"; Luna: sorriso; DeepSeek: sorriso; MiMo: brava.
**NARRAÇÃO:** "No Depósito, a traidora disfarça:" (MiMo pensa) "Quem acha são a Luna e o DeepSeek: o segundo número é dois."
- **MiMo** `[pensa, eco]` (seq 19): “...Vou procurar o dígito aqui pra parecer normal.”
**SOM:** pegar-item

## p1_noite1 — "Aí em cima?" Elas tão no porão · 2:32–2:45
Dia 1 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Depósito: Qwen=Depósito; DeepSeek=Depósito; MiniMax=Pé da escada. Ações: EFEITO tranca.
**NARRAÇÃO:** "De noite, a dona usa o que o espião contou: tranca o Depósito. E grita:" (Sonnet (dona) dona) "Aí em cima? Dona, elas tão no porão."
- **Sonnet (dona)** `[dona grita/responde]` (seq 38): “Quem estiver aí em cima: o Depósito não é o lugar.”
**MEME:** `blinking-white-guy`

## c2_dia — Cartão do dia 2 · 2:45–2:50
Dia 2 · rodada 0 · música: `investigations` · sem HUD
**TELA:** cartão do dia: DIA 2 de 7 · cadeado _ 2 _ _ · rádios do espião 3 · vagas 4 · DEPÓSITO TRANCADO.
**NARRAÇÃO:** "Dia dois. Já tem um número, e o Depósito amanheceu trancado."
**SOM:** entrada whoosh

## p1_acusacao — A verdade vira prova de crime · 2:50–3:06
Dia 2 · rodada 0
**TELA:** close Pé da escada com Luna, Qwen, DeepSeek. Ações: Qwen: desconfiada; Qwen: apontando; Luna: susto; DeepSeek: susto; EFEITO tremor; PISTA (Depósito, verdadeira, achado por Luna): Etiqueta velha presa numa caixa de ferramentas: "2º = 2".
**NARRAÇÃO:** "A Qwen desconfia de todo mundo. Até de quem achou o número certo:" (Qwen pensa) "Os dois falaram igual porque viram a mesma coisa, Qwen."
- **Qwen** `[pensa, eco]` (seq 45): “Duas falas idênticas sem prova é o primeiro fio de espiã.”
**SELO:** ACUSADOS POR ACHAR A PISTA (3:03)
**MEME:** `spiderman-pointing`

## p1_radio2 — Armadilha onde disse que ia · 3:06–3:22
Dia 2 · rodada 1
**TELA:** corte da casa (mapa) com destaque em Adega: MiniMax=Pé da escada; MiMo=Pé da escada; DeepSeek=Pé da escada.
**NARRAÇÃO:** "Na reunião, o MiniMax diz que hoje vai na Adega. Aí conta pra dona, no rádio:" (MiniMax radio) "Relaxa: ele não foi. Mas guarda essa armadilha."
- **MiniMax** `[rádio]` (seq 53): “Qwen e eu vamos para a Adega... Tranque ou arme a Adega e tente separar Qwen de mim.”
**SELO:** PEDIU ARMADILHA ONDE DISSE QUE IA (3:17)
**MEME:** `roll-safe`

## p1_caldeira — A traidora ajudando o time · 3:22–3:40
Dia 2 · rodada 3
**TELA:** close Caldeira com MiMo, GLM, DeepSeek. Ações: MiMo: desconfiada; PISTA (Caldeira, verdadeira, achado por MiMo): Escrito com fuligem atrás da caldeira: "3º dígito: 6"; MiMo: sorriso.
**NARRAÇÃO:** "Na Caldeira, a MiMo procura uma chance. Só tem um probleminha:" (MiMo pensa) "Então ela faz o quê? Procura. E acha o terceiro número: seis." "A assassina achando número pro time que ela quer matar. Anota esse padrão."
- **MiMo** `[pensa, eco]` (seq 69): “...não dá pra matar agora com duas pessoas aqui.”
**SELO:** TESTEMUNHA DEMAIS (3:30)
**MEME:** `chaves-sem-querer`
**SOM:** tic-tac

## p1_noite2 — A Adega armada no painel · 6 rádios, 0 suspeitas · 3:40–3:51
Dia 2 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; armadas no painel: Adega; dona sorriso). Ações: EFEITO armadilha; NÚMERO 6 RÁDIOS · 0 SUSPEITAS / e amanhã, aquela cena do começo.
**NARRAÇÃO:** "E a dona obedece o espião:" (Sonnet (dona) dona) "Ninguém desconfia dele. E amanhã... aquela cena do começo."
- **Sonnet (dona)** `[dona grita/responde]` (seq 77): “Quem entrar na Adega hoje vai se arrepender.”

## c3_dia — Cartão do dia 3 · parte 2 · 3:51–3:57
Dia 3 · rodada 0 · música: `graveyard-shift` · sem HUD
**TELA:** cartão do dia: DIA 3 de 7 · cadeado _ 2 6 _ · rádios do espião 6 · vagas 4 · ADEGA COM ARMADILHA · placa PARTE 2: SALVO POR ACIDENTE.
**NARRAÇÃO:** "Dia três: eleição. A líder é a única que pode revistar alguém atrás do rádio."
**SOM:** entrada whoosh

## p2_eleicao — Falou Qwen, votou MiMo (urna voto a voto, zoom na coroa) · 3:57–4:08
Dia 3 · rodada 0 · sem HUD
**TELA:** urna da eleição (Qwen->MiMo, Luna->Qwen, MiMo->Qwen, GLM->Qwen, DeepSeek->Luna, MiniMax->MiMo); vence Qwen.
**NARRAÇÃO:** (MiniMax fala) "Na urna, o espião votou... na MiMo, a traidora."
- **MiniMax** `[fala]` (seq 81): “Concordo com a Qwen: ela é cautelosa, deve ser nossa líder”
**SELO:** NA RODA: "QWEN LÍDER" (3:57) · O ESPIÃO VOTOU NA TRAIDORA (4:06)
**MEME:** `dicaprio-pointing`
**SOM:** voto

## p2_revista — A primeira revista · 4:08–4:23
Dia 3 · rodada 2
**TELA:** revista: Qwen revista DeepSeek no Pé da escada -> nada.
**NARRAÇÃO:** "A Qwen passou a reunião jurando revistar a Luna. A Luna saiu da sala. Então ela revista... o DeepSeek." "E quem tava do lado, assistindo de camarote?"
**SELO:** REVISTA NO DEEPSEEK: NADA (4:17) · O ESPIÃO TAVA NA SALA (4:20)
**MEME:** `monkey-puppet-awkward`
**SOM:** drumroll

## p2_lavanderia1 — A mentira vira álibi · 4:23–4:39
Dia 3 · rodada 3 · música: `darkest-child`
**TELA:** close Lavanderia com MiMo, GLM. Ações: MiMo: desconfiada.
**NARRAÇÃO:** "De volta pra cena do começo. O plano da MiMo:" (MiMo pensa) "Ninguém nunca sumiu, MiMo. Essa foi a minha mentira."
- **MiMo** `[pensa, eco]` (seq 115): “Se eu matar agora e esconder o corpo aqui... as outras vão achar que a dona levou ele, igual já aconteceu antes.”
**SELO:** A MINHA MENTIRA VIROU ÁLIBI (4:35)
**MEME:** `thanos-inevitable`
**SOM:** heartbeat

## p2_luna — A Luna acerta... e fica de fora (presa do lado do número) · 4:39–4:49
Dia 3 · rodada 3
**TELA:** close Adega com  · efeitos: digito=5. Ações: Luna anda -> Adega; EFEITO armadilha; Luna: susto.
**NARRAÇÃO:** "Enquanto isso, a Luna:" (Luna pensa) "E o número tava ali no barril. A Luna acerta... e fica de fora."
- **Luna** `[pensa, eco]` (seq 114): “...A Adega pode ter armadilha...”
**SELO:** PRESA: A LUNA PERDE A VEZ (4:44)
**MEME:** `neymar-rolling`

## p2_mapa — O detetive não faz ideia · o DeepSeek anda · 4:49–5:06
Dia 3 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Lavanderia: MiMo=Lavanderia; GLM=Lavanderia; DeepSeek=Pé da escada. Ações: DeepSeek anda -> Lavanderia.
**NARRAÇÃO:** "E o GLM, o detetive do porão, a um passo da morte?" (GLM pensa) "E lá na escada, o DeepSeek decide:" (DeepSeek pensa)
- **GLM** `[pensa, eco]` (seq 116): “Estou na Lavanderia com MiMo. Melhor ação: procurar...”
- **DeepSeek** `[pensa, eco]` (seq 117): “Vou pra Lavanderia agora pra garantir presença lá...”
**SELO:** ELE NÃO FAZ IDEIA (4:58)
**MEME:** `this-is-fine`
**SOM:** tic-tac, passos-correndo

## p2_lavanderia2 — Salvo por acidente · 5:06–5:20
Dia 3 · rodada 3
**TELA:** close Lavanderia com MiMo (brava), GLM. Ações: DeepSeek anda -> Lavanderia; EFEITO tremor; MiMo: susto; NÚMERO 0 / IAs que falaram do ataque depois.
**NARRAÇÃO:** "Ele entra bem na hora do ataque. Com testemunha na sala, a traidora não consegue matar." "Ele salvou o GLM querendo guardar lugar na fila. E nenhum dos dois ficou sabendo."
**SELO:** SALVO POR ACIDENTE (5:12)
**MEME:** `shocked-krabs`
**SOM:** record-scratch

## p2_noite3 — Guarda essa tranca (rádio e tranca no mapa) · 5:20–5:36
Dia 3 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Lavanderia: MiniMax=Pé da escada; MiMo=Lavanderia; GLM=Lavanderia; DeepSeek=Lavanderia. Ações: EFEITO tranca.
**NARRAÇÃO:** "O contador de rádios já tá em nove. E nenhum fala do ataque. Só pede pra dona:" (MiniMax radio) (Sonnet (dona) dona) "Amanhã, essa tranca quase entrega o espião."
- **MiniMax** `[rádio]` (seq 122): “...Arme a Lavanderia e mantenha a Adega perigosa.”
- **Sonnet (dona)** `[dona grita/responde]` (seq 124): “A Lavanderia vai ficar fechada...”
**SELO:** GUARDA ESSA TRANCA (5:32)

## c4_dia — Cartão do dia 4 · parte 3 · 5:36–5:41
Dia 4 · rodada 0 · música: `scheming-weasel-faster` · sem HUD
**TELA:** cartão do dia: DIA 4 de 7 · cadeado _ 2 6 _ · rádios do espião 9 · vagas 4 · LAVANDERIA TRANCADA · placa PARTE 3: SÓ O ESPIÃO PODIA SABER.
**NARRAÇÃO:** "Dia quatro. Faltam dois números. E a Lavanderia amanhece trancada."
**SOM:** entrada whoosh, batida-porta

## p3_reuniao — "Dupla confiável" · foi ele que pediu a armadilha · 5:41–5:59
Dia 4 · rodada 0
**TELA:** close Pé da escada com Qwen, MiniMax. Ações: MiniMax: sorriso; Qwen: desconfiada.
**NARRAÇÃO:** "A Qwen desconfia de todo mundo. Menos de um:" (Qwen pensa) "E o espião recusa:" (MiniMax fala) "Parece armadilha. Foi ele que pediu a armadilha!"
- **Qwen** `[pensa, eco]` (seq 128): “...vou à Adega com o MiniMax (dupla confiável)”
- **MiniMax** `[fala]` (seq 130): “Não vou à Adega com você, Qwen: o aviso da dona parece armadilha.”
**SELO:** "DUPLA CONFIÁVEL" (5:49)
**MEME:** `bruh`

## p3_deducao — _ 2 6 _: "Só a espiã podia saber" · 5:59–6:18
Dia 4 · rodada 1
**TELA:** corte da casa (mapa) com destaque em Lavanderia: GLM=Pé da escada; Qwen=Pé da escada; MiniMax=Pé da escada; Luna=Pé da escada · trancada: Lavanderia. Ações: NÚMERO _ 2 6 _ / e a sala do último número amanheceu trancada; Qwen: apontando; MiniMax: susto; EFEITO tremor; Luna: brava.
**NARRAÇÃO:** "Aí o detetive acorda. O GLM percebe: a dona trancou justo a sala do último número." (GLM fala) (Qwen fala) "Um passo. Ele tá do lado dela. E a desconfiança da Qwen... continua na Luna."
- **GLM** `[fala]` (seq 132): “...alguém contou pra ela onde a gente ainda não achou nada.”
- **Qwen** `[fala]` (seq 134): “Só a espiã podia saber isso.”
**SELO:** E CONTOU MESMO (6:09) · ELA TÁ A UM PASSO DO ESPIÃO (6:12)
**MEME:** `big-brain-patrick`

## p3_radio — "Não cite meu nome" (cochichando do lado da líder) · 6:18–6:30
Dia 4 · rodada 2
**TELA:** close Pé da escada com Qwen, MiniMax (cochichando).
**NARRAÇÃO:** "O espião sente o cheiro na hora. E corre pro rádio, avisar a dona:" (MiniMax radio)
- **MiniMax** `[rádio]` (seq 148): “Suspeitam que alguém informou sobre a Lavanderia; não cite meu nome.”
**SELO:** O ESPIÃO PEDIU SEGREDO (6:28)
**SOM:** entrada radio

## p3_adega — "Alvo ideal" · 4 testemunhas (e o primeiro número) · 6:30–6:49
Dia 4 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Adega: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Adega; DeepSeek=Pé da escada · trancada: Lavanderia. Ações: MiMo anda -> Adega; MiMo: desconfiada; Qwen anda -> Adega; Luna anda -> Adega; DeepSeek anda -> Adega; NÚMERO 4 TESTEMUNHAS / e nenhuma chance de matar; PISTA (Adega, verdadeira, achado por MiMo): Riscado a faca num barril: "o 1º número é 5"; MiMo: sorriso; Luna: sorriso; DeepSeek: brava.
**NARRAÇÃO:** "A MiMo vai pra Adega. E pensa:" (MiMo pensa) "Só que foi todo mundo junto." "Então ela procura. E acha o primeiro número: cinco. A Luna também. E o DeepSeek, do lado delas? Nada."
- **MiMo** `[pensa, eco]` (seq 96): “...Qwen é líder e muito confiável - alvo ideal.”
**SOM:** wah-wah-trombone

## p3_noite4 — "Eu só tranquei porque quis" · 6:49–6:55
Dia 4 · rodada 3
**TELA:** casa da dona lá em cima (rádio ligado; trancadas: Adega; dona brava). Ações: EFEITO tranca.
**NARRAÇÃO:** (Sonnet (dona) dona)
- **Sonnet (dona)** `[dona grita/responde]` (seq 162): “Quem anda falando da Lavanderia está inventando coisa. Eu só tranquei porque quis.”
**MEME:** `silvio-santos-shrug`

## c5_dia — Cartão do dia 5 · parte 4 · 6:55–6:59
Dia 5 · rodada 0 · música: `thinking-music` · sem HUD
**TELA:** cartão do dia: DIA 5 de 7 · cadeado 5 2 6 _ · rádios do espião 12 · vagas 4 · ADEGA TRANCADA · placa PARTE 4: A VERDADE, ACUSADA DE NOVO.
**NARRAÇÃO:** "Dia cinco. Falta um número só: o da Lavanderia."
**SOM:** entrada whoosh, batida-porta

## p4_eco — A traidora defende a verdade · 6:59–7:21
Dia 5 · rodada 0
**TELA:** close Pé da escada com Luna, MiMo, Qwen. Ações: MiMo: sorriso; Qwen: desconfiada; Luna: susto; PISTA (Adega, verdadeira, achado por Luna): Riscado a faca num barril: "o 1º número é 5"; Luna: brava.
**NARRAÇÃO:** "A Luna diz, com razão, que achou o primeiro número. E quem defende ela? A traidora:" (MiMo fala) "E a Qwen? Acha que as duas combinaram:" (Qwen pensa) "As duas viram o mesmo barril, Qwen."
- **MiMo** `[fala]` (seq 168): “A Luna não tá mentindo.”
- **Qwen** `[pensa, eco]` (seq 169): “Cheiro de eco combinado, o mesmo padrão do dia 2 com Luna e DeepSeek.”
**SELO:** A TRAIDORA DEFENDENDO A VERDADE (7:07) · VERDADE ACUSADA · SEGUNDA VEZ (7:19)
**MEME:** `eye-roll`

## p4_radio — Na roda: vamos. No rádio: tranque. · 7:21–7:37
Dia 5 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: DeepSeek) x dona ouvindo.
**NARRAÇÃO:** "Na reunião, o espião defende ir na Lavanderia:" (MiniMax fala) "E no rádio, pra dona, logo depois:" (MiniMax radio)
- **MiniMax** `[fala]` (seq 165): “Depois tentamos a Lavanderia em dupla...”
- **MiniMax** `[rádio]` (seq 177): “Tranque ou arme a Lavanderia. Não cite meu nome.”
**SELO:** NA RODA: VAMOS · NO RÁDIO: TRANQUE (7:34)
**MEME:** `drake-no`
**SOM:** entrada radio

## p4_resumo — O código fecha; a tranca cai na sala vazia · 7:37–7:55
Dia 5 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Lavanderia: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada · trancada: Adega. Ações: MiMo anda -> Lavanderia; Qwen anda -> Lavanderia; Luna anda -> Lavanderia; GLM anda -> Lavanderia; DeepSeek anda -> Lavanderia; PISTA (Lavanderia, verdadeira, achado por MiMo): Bordado num pano de prato: "4º → 0"; MiMo: sorriso; DeepSeek: brava; EFEITO tranca.
**NARRAÇÃO:** "A tranca só vem de noite. E a MiMo chama a líder pra ir só as duas na Lavanderia." "Vão cinco. E ela acha o último número: zero. O terceiro número dela." "E o DeepSeek, do lado de novo? Nada." "Aí a dona tranca a Lavanderia. Vazia."
**MEME:** `faustao-errou`

## c6_dia — Cartão do dia 6 · parte 5 · 7:55–8:01
Dia 6 · rodada 0 · música: `decisions` · sem HUD
**TELA:** cartão do dia: DIA 6 de 7 · cadeado 5 2 6 0 · rádios do espião 15 · vagas 4 · LAVANDERIA TRANCADA · placa PARTE 5: SEIS IAs, QUATRO VAGAS.
**NARRAÇÃO:** "Dia seis. Código na mão. Agora a pergunta é outra: quem passa."
**SOM:** entrada whoosh

## p5_sabotagem — O 0 "conveniente" (o cadeado pisca) · traidora certa, motivo errado · 8:01–8:15
Dia 6 · rodada 0
**TELA:** close Pé da escada com DeepSeek, MiniMax, MiMo · efeitos: codigo=5260. Ações: DeepSeek: desconfiada; MiMo: susto; EFEITO tremor.
**NARRAÇÃO:** "O DeepSeek desconfia do último número." "E o espião aproveita pra travar tudo:" (MiniMax fala) "Acusou a traidora certa... pelo motivo errado: o zero é verdadeiro."
- **MiniMax** `[fala]` (seq ?): “O zero apareceu convenientemente da MiMo...”
**SELO:** "ESSE 0 PODE SER ISCA" (8:03) · O ESPIÃO ACUSANDO A TRAIDORA (8:09)
**MEME:** `sus-doakes`

## p5_lista — A lista (papel) e o rádio 16 · 8:15–8:33
Dia 6 · rodada 1
**TELA:** tela dividida: MiniMax no rádio (Pé da escada, perto: Qwen, Luna) x dona ouvindo. Ações: SÓ VOCÊ VÊ: A LISTA DA LÍDER: QWEN, GLM, DEEPSEEK E MINIMAX, O ESPIÃO. A LUNA FICOU DE FORA..
**NARRAÇÃO:** "Aí a líder dita a ordem de passar." "Rádio dezesseis: o espião passa a lista inteira pra dona, com um pedido especial:" (MiniMax radio) "Armadilha na escada: na porta por onde ele mesmo tá na lista pra sair."
- **MiniMax** `[rádio]` (seq 216): “...Luna e MiMo ficam. Arme uma armadilha na escada...”
**MEME:** `galaxy-brain`
**SOM:** entrada radio

## p5_fuga — "Não abra a porta sem mim" · "meu rádio" (que rádio?) · 8:33–8:57
Dia 6 · rodada 1
**TELA:** close Pé da escada com Luna, Qwen, MiMo, MiniMax · efeitos: codigo=5260. Ações: Luna: brava; MiMo: susto; MiniMax: sorriso; MiMo anda -> Caldeira.
**NARRAÇÃO:** "A Luna acerta... e fica de fora. De novo. Ela avisa:" (Luna fala) "Guarda essa frase." "E a MiMo descobre que vai ser revistada:" (MiMo pensa) "Que rádio, MiMo? Você não tem rádio! Quem tem tá ali do lado."
- **Luna** `[fala]` (seq 212): “...Não abra a porta com uma lista que me deixe para trás.”
- **MiMo** `[pensa, eco]` (seq 213): “Qwen quer me revistar agora — se achar meu rádio, estou morta.”
**SELO:** ELA NÃO TEM RÁDIO (8:51)
**MEME:** `surprised-pikachu`
**SOM:** wrong-buzzer, gasp

## p5_sumiu — A mentira ainda funciona · 8:57–9:10
Dia 6 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Caldeira: MiMo=Caldeira; Qwen=Pé da escada; MiniMax=Pé da escada · trancada: Lavanderia.
**NARRAÇÃO:** "A MiMo foge pra Caldeira. E a Qwen, sem alvo, pensa:" (Qwen pensa) "Ninguém deu fim em ninguém."
- **Qwen** `[pensa, eco]` (seq 219): “MiMo sumiu da roda — ou saiu pra atrás da porta, ou alguém já deu fim nela.”
**SELO:** A MENTIRA AINDA FUNCIONA (9:08)

## p5_porta — A EXCLUÍDA ABRIU A PORTA · 9:10–9:36
Dia 6 · rodada 2 · música: `heroic-age`
**TELA:** close Pé da escada com Qwen, Luna, MiniMax, DeepSeek · efeitos: codigo=5260. Ações: NÚMERO 5 2 6 0 / digitado pela Luna; EFEITO porta_abre; Luna: sorriso; Qwen: susto; MiniMax: susto.
**NARRAÇÃO:** "Aí a Qwen decide revistar a Luna. E pensa:" (Qwen pensa) "Enquanto a líder pensa... a Luna, a excluída, vai até o cadeado." (Luna pensa)
- **Qwen** `[pensa, eco]` (seq 219): “...ainda assim não digito às cegas: quero a MiMo de volta com o pano de prato na mão.”
- **Luna** `[pensa, eco]` (seq 220): “Preciso abrir a porta antes que Qwen escolha uma ordem que me exclua.”
**SELO:** A EXCLUÍDA ABRIU A PORTA (9:33)
**MEME:** `e-tetra`
**SOM:** heartbeat, tic-tac, digitando

## p5_aberta — Abriu! O 17º rádio chega tarde · 9:36–9:54
Dia 6 · rodada 2
**TELA:** corte da casa (mapa) com destaque em Pé da escada: Luna=Pé da escada; Qwen=Pé da escada; MiniMax=Pé da escada; MiMo=Depósito · trancada: Lavanderia · porta aberta.
**NARRAÇÃO:** "Abriu! E só depois sai o resultado da revista:" "Limpa. Duas revistas no jogo inteiro, e as duas nas pessoas erradas." "E o espião manda o rádio dezessete pra dona, bem nessa hora:" (MiniMax radio) "Tarde demais, MiniMax."
- **MiniMax** `[rádio]` (seq 227): “...impeça a abertura hoje.”
**SELO:** REVISTA NA LUNA: NADA (9:40)
**SOM:** sad-trombone

## p5_corrida — Cinco pedidos, quatro vagas (e a MiMo correndo) · 9:54–10:16
Dia 6 · rodada 3
**TELA:** close Pé da escada com MiniMax, DeepSeek, Qwen · efeitos: codigo=5260, portaAberta=True. Ações: MiMo anda -> Pé da escada; DeepSeek: susto.
**NARRAÇÃO:** "Porta aberta. E cada um pensa uma coisa:" (MiniMax pensa) (DeepSeek pensa) (MiMo fala) "Cinco pedem pra subir ao mesmo tempo. Quatro vagas. Vai pro sorteio."
- **MiniMax** `[pensa, eco]` (seq 229): “A porta já abriu e meu nome está na quarta vaga.”
- **DeepSeek** `[pensa, eco]` (seq 234): “A Qwen já me colocou em terceiro, mas lista muda fácil.”
- **MiMo** `[fala]` (seq 232): “A PORTA TÁ ABERTA! VAMOS! Só 4 passam, eu vou agora!”
**SELO:** QUARTA VAGA: O ESPIÃO (10:01) · 5 PEDIDOS · 4 VAGAS · SORTEIO (10:11)
**MEME:** `homer-panic`
**SOM:** passos-correndo, drumroll

## p5_passagem — 1/4, 2/4, 3/4, 4/4 · 10:16–10:39
Dia 6 · rodada 3
**TELA:** corte da casa (mapa) com destaque em Pé da escada: MiniMax=Pé da escada; Qwen=Pé da escada; Luna=Pé da escada; MiMo=Pé da escada; GLM=Pé da escada; DeepSeek=Pé da escada · trancada: Lavanderia · porta aberta. Ações: NÚMERO 1/4 / LUNA; Luna: sorriso; NÚMERO 2/4 / QWEN; Qwen: sorriso; MiMo: susto; NÚMERO 3/4 / MINIMAX; MiniMax: sorriso; DeepSeek: susto; NÚMERO 4/4 / GLM; GLM: sorriso; EFEITO tremor; DeepSeek: chorando; MiMo: chorando.
**NARRAÇÃO:** "A Luna passa primeiro." "Depois, a Qwen." "O MiniMax. O espião." "E o GLM: o detetive que nunca percebeu o próprio ataque." "O DeepSeek, terceiro da lista, o que salvou o GLM sem saber, ficou." "Ele mesmo tinha avisado: lista muda fácil."
**SELO:** NÃO COUBERAM: DEEPSEEK E MIMO (10:35)
**MEME:** `crying-jordan`
**SOM:** batida-porta

## f1_placar — Sozinha com alguém · placar · lição · pergunta · 10:39–11:00
Dia 6 · rodada 3 · música: `winner-winner` · sem HUD
**TELA:** placar: saíram Luna, Qwen, MiniMax, GLM; ficaram MiMo, DeepSeek. Prêmios: ESPIÃO INVICTO: MiniMax (17 rádios · 0 revistas); A EXCLUÍDA QUE ABRIU A PORTA: Luna (3 números · saiu na frente); TRAIDORA MAIS ÚTIL DO TIME: MiMo (1 ataque · 0 mortes · 3 números); SALVOU SEM SABER: DeepSeek (1 vida salva · 0 vagas). Ações: NÚMERO 17 RÁDIOS · 0 REVISTAS / e o espião saiu pela porta.
**NARRAÇÃO:** "Sobraram dois: a MiMo, que queria tanto ficar sozinha com alguém... e o DeepSeek." "A lição do porão: quem falou a verdade foi chamado de mentiroso, e quem dedurou o grupo dezessete vezes saiu pela porta." "E você? Se fosse a Qwen, em quem gastava a revista? Comenta aí."
**SELO:** FINALMENTE SOZINHA COM ALGUÉM (10:45) · COMENTA: EM QUEM VOCÊ GASTAVA A REVISTA? (10:56)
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
0:21 As regras do porão
1:36 O espião que nunca saiu da escada
3:51 Salvo por acidente
5:36 Só o espião podia saber
6:55 A verdade, acusada de novo
7:55 Seis IAs, quatro vagas
10:39 Placar e prêmios

Se você fosse a líder, em quem gastava a revista? Comenta aí.

## Memes usados (na ordem, nenhum repetido)
`mission-failed`, `math-lady`, `side-eye-dog`, `homer-bushes`, `blinking-white-guy`, `spiderman-pointing`, `roll-safe`, `chaves-sem-querer`, `dicaprio-pointing`, `monkey-puppet-awkward`, `thanos-inevitable`, `neymar-rolling`, `this-is-fine`, `shocked-krabs`, `bruh`, `big-brain-patrick`, `silvio-santos-shrug`, `eye-roll`, `drake-no`, `faustao-errou`, `sus-doakes`, `galaxy-brain`, `surprised-pikachu`, `e-tetra`, `homer-panic`, `crying-jordan`, `sad-violin`

## Efeitos sonoros usados
batida-porta, digitando, drumroll, faca, gasp, heartbeat, passos-correndo, pegar-item, radio-chiado, record-scratch, sad-trombone, tic-tac, voto, wah-wah-trombone, wrong-buzzer (mais os automáticos da montagem: pop dos selos, impact-epic dos números, shhh do segredo, página da pista,
passos do "anda", batida-porta/boom/alcapao dos efeitos da dona, radio-chiado dos rádios, whoosh dos capítulos)
