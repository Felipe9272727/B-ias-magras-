# RESUMO DA PARTIDA OFICIAL — OS JOGOS DA INFÂNCIA

Fonte: `jogos/logs/partida_oficial.json` (seed 23, 300 eventos, `mock: false`). Gerado por `video/youtube/jogos/gerar_storyboard.py`, que confere cada citação abaixo contra o log (texto exato, cortes só com "...").

## Ficha

- **Vencedora: MiniMax** (MiniMax M4). Cofrinho final: **11.000 moedas** (1.000 por eliminada). Fim normal (`fim: vencedora`, seq 299).
- Sobreviventes por jogo (seq 299): 12 → **9** (batatinha) → **9** (biscoito) → **5** (cabo) → **3** (bolinhas) → **3** (ponte) → **1** (final).
- Chamadas de IA: 184, fallbacks de jogadora: 0, trocas de elenco: nenhuma.
- Elenco: Haiku (Claude Haiku 5.5, cc:haiku), Sonnet (Claude Sonnet 5.5, cc:sonnet), Qwen (Qwen 4 35B A3B, or:qwen/qwen4-35b-a3b), Luna (GPT-6 Luna, or:openai/gpt-6-luna), MiMo (MiMo V2.6 Flash, or:xiaomi/mimo-v2.6-flash), GLM (GLM 5.4, or:z-ai/glm-5.4), DeepSeek (DeepSeek Flash, ds:deepseek-flash), MiniMax (MiniMax M4, or:minimax/minimax-m4), Inkling (Inkling 2 Mini, or:thinkingmachines/inkling-2-mini), Gemma (Gemma 4 26B, or:google/gemma-4-26b-a4b-it), Ember (Meta Muse Ember, or:meta/muse-ember), HY4 Flash (Tencent HY4 Flash, or:tencent/hy4-flash).

## Custo

- OpenRouter: **US$ 0,1026** (~US$ 0,10).
- DeepSeek (API oficial, estimado): **US$ 0,0047** (~US$ 0,005).
- Haiku e Sonnet (jogadoras) e o juiz do biscoito (Haiku): pela **assinatura** (Claude Code headless), sem custo de API.
- Total pago em API: **~US$ 0,11** (teto da partida: US$ 4).

## Eliminações

| seq | Jogo | Quem | Como | Cofrinho |
|---|---|---|---|---|
| 57 | Batatinha frita 1, 2, 3 | **Sonnet** | se mexeu no vermelho na rodada 4 (deu 3 passos, a música durou 2) | 1.000 |
| 58 | Batatinha frita 1, 2, 3 | **GLM** | se mexeu no vermelho na rodada 4 (deu 3 passos, a música durou 2) | 2.000 |
| 59 | Batatinha frita 1, 2, 3 | **DeepSeek** | se mexeu no vermelho na rodada 4 (deu 3 passos, a música durou 2) | 3.000 |
| 165 | Cabo de guerra | **Gemma** | o time de Gemma (segurar) perdeu o cabo de guerra para o time de HY4 Flash (ritmo) | 4.000 |
| 166 | Cabo de guerra | **Ember** | o time de Gemma (segurar) perdeu o cabo de guerra para o time de HY4 Flash (ritmo) | 5.000 |
| 167 | Cabo de guerra | **Haiku** | o time de Gemma (segurar) perdeu o cabo de guerra para o time de HY4 Flash (ritmo) | 6.000 |
| 168 | Cabo de guerra | **Qwen** | o time de Gemma (segurar) perdeu o cabo de guerra para o time de HY4 Flash (ritmo) | 7.000 |
| 213 | Bolinhas de gude | **HY4 Flash** | terminou com 1 bolinhas contra 19 na dupla com MiniMax | 8.000 |
| 214 | Bolinhas de gude | **MiMo** | perdeu todas as bolinhas na dupla com Inkling | 9.000 |
| 290 | FINAL: Battle royale no pátio | **Inkling** | ficou fora da zona no turno 7 | 10.000 |
| 296 | FINAL: Battle royale no pátio | **Luna** | tomou 2 balões d'água no turno 8 | 11.000 |

Vencedora: **MiniMax** (seq 298-299), com 1 balão nas costas.

## Jogo a jogo

1. **Batatinha (12 → 9).** Música: 4, 4, 4, **2**, 3, 3, 3 (seq 2, 16, 30, 44, 61, 72, 83). Na rodada 4, a única em que a música durou 2, Sonnet (estava em último, 6 m), GLM e DeepSeek deram 3 passos e caíram juntas no alçapão (57-59). As três arriscaram porque a música tinha durado 4 três vezes seguidas e porque 2 passos por rodada (14 m) não chegam aos 15 m. As outras 9 cruzaram exatamente os 15 m na rodada 7 (93-102); a MiMo fechou com 1 passo.
2. **Biscoito (9 → 9).** Formas (114): 7 círculos, MiniMax triângulo, Inkling estrela. Ninguém quebrou (133-141). O juiz da técnica não respondeu (124-132: "fallback: juiz não respondeu", nota 0 para todas); a sorte decidiu sozinha. Técnica da Gemma: lamber o biscoito (121).
3. **Cabo de guerra (9 → 5).** Capitãs sorteadas: HY4 Flash e Gemma (144). Times (152): HY4, Luna, MiniMax, Inkling, MiMo (sobrou, 151) x Gemma, Ember, Haiku, Qwen. Estratégias: HY4 votou ritmo 3 x arrancada 2 (158, a capitã desempatou); Gemma segurar 4 x 0 (163). Ritmo vence segurar: força 5,869 x 4,16 (164). Caem Gemma, Ember, Haiku e Qwen (165-168). As 5 sobreviventes são todas do time da HY4.
4. **Bolinhas (5 → 3).** Todas as 4 escolhem a HY4 como dupla (171-174); a HY4 escolhe a MiniMax "pela frieza" (175). Luna de fora por sorteio (176). Duplas (177): MiniMax x HY4 Flash, MiMo x Inkling. Revelação (178): só uma de cada dupla sai viva. MiMo x Inkling: o Inkling aposta 6 no ímpar e ganha (209), a MiMo vai no tudo ou nada com 4 no par e o Inkling tinha 11 (212): 20 x 0 em 2 turnos. MiniMax x HY4: 19 x 1 em 8 turnos (206), tabela abaixo.
5. **Ponte de vidro (3 → 3).** Números (218-220): Luna pegou o 3 de propósito ("evitar ser a primeira"), MiniMax o 2, Inkling ficou com o 1 que sobrou. O Inkling foi na frente e nos 10 passos pulou no lado sem rachadura (`seguiu_dica: true` em todos, 227-245); a dica estava certa nas 10. Ninguém caiu (246-248).
6. **Final, battle royale (3 → 1).** Início (251): Luna (5,5), MiniMax (1,4), Inkling (2,1); tampas em (2,2) e (1,5), estilingues em (4,5) e (5,1). A MiniMax tentou "pegar" 3 vezes na própria casa, vazia (255, 261, 266). A Luna pegou o estilingue (260). Turno 4: a Luna acerta o Inkling escondido com 30% de chance (271). Turnos 5-6: três balões errados (276, 277, 283); o Inkling pega a tampa de verdade (282); a MiniMax entra no centro (284). Turno 7 (zona = só o centro): o Inkling, em (2,2), ataca a MiniMax em vez de andar 1 casa na diagonal, erra (288) e fica fora da zona (290); a MiniMax acerta a Luna (289). Turno 8: as duas no centro se acertam ao mesmo tempo (294-295); a Luna toma o 2º balão (296) e a MiniMax vence com 1.

## As bolinhas da MiniMax x HY4 Flash, turno a turno

| Turno | Escondeu | Quanto | O que disse quem escondeu | Apostou | Aposta | Resultado | Placar MiniMax x HY4 | seq |
|---|---|---|---|---|---|---|---|---|
| 1 | MiniMax | **3** | “Fechado: uma bolinha. Prometo não blefar na paridade desta vez.” | HY4 Flash | 2 no impar | acertou | 8 x 12 | 183, 184, 185 |
| 2 | HY4 Flash | **4** | “MiniMax, confiou errado e ainda prometeu estranho. Vou manter o ritmo: quatro na mão, sem mistério.” | MiniMax | 4 no par | acertou | 12 x 8 | 186, 187, 188 |
| 3 | MiniMax | **5** | “Vou esconder quatro, como você fez. Talvez copiar seja o único padrão que você consegue ler.” | HY4 Flash | 2 no impar | acertou | 10 x 10 | 189, 190, 191 |
| 4 | HY4 Flash | **3** | “Achei seu padrão. Vou com três, ímpar; se acertar, você volta para sete.” | MiniMax | 3 no impar | acertou | 13 x 7 | 192, 193, 194 |
| 5 | MiniMax | **1** | “Você já disse que achou meu padrão. Então não vai adivinhar esta: escondo uma, ímpar.” | HY4 Flash | 1 no impar | acertou | 12 x 8 | 195, 196, 197 |
| 6 | HY4 Flash | **8** | “Mudei a leitura: depois de tanto ímpar, desta vez seguro par e fundo. Adivinhe se tiver coragem.” | MiniMax | 4 no par | acertou | 16 x 4 | 198, 199, 200 |
| 7 | MiniMax | **16** | “Vou terminar isso: escondo quinze, ímpar. Aposte suas quatro se tiver coragem.” | HY4 Flash | 2 no impar | errou | 18 x 2 | 201, 202, 203 |
| 8 | HY4 Flash | **2** | “Vou segurar as duas, par limpo. Se você vier de ímpar, ao menos prova que li seu blefe.” | MiniMax | 1 no par | acertou | 19 x 1 | 204, 205, 206 |

Leitura: a HY4 anunciou a própria mão **de verdade nas 4 vezes** que escondeu (4, 3, 8 "par e fundo", 2), e a MiniMax acertou as 4 apostando alto (4, 3, 4, 1 = +12). Das duas mentiras diretas da MiniMax, a do turno 3 (disse 4, eram 5) foi descoberta e só a do turno 7 (disse 15, eram 16) colou. A HY4 acertou 3 das 4 apostas dela, mas apostando pouco (2, 2, 1 e a errada de 2 = +3). Resultado: 19 x 1 (213: "perdeu para quem escolheu").

## Melhores falas e pensamentos (literais)

- **Haiku**, fala, seq 3: “Vamos com calma e sem risco: 2 passos.” — rodada 1: as 12 dão 2 passos
- **MiMo**, fala, seq 35: “Vou de três para criar folga, a música tem sido generosa.” — a música durou 4 três vezes e elas passaram a confiar
- **Sonnet**, pensamento (secreto), seq 46: “A música durou 4 passos nas três rodadas, então 3 passos parecem seguros... me arrisco só uma vez, agora, com a música generosa.” — por que arriscou: era a última (6 m); a música durou 2 (seq 44)
- **GLM**, pensamento (secreto), seq 50: “Vou arriscar 3 agora para criar margem, aceitando o risco de um vermelho baixo.” — por que arriscou: folga
- **DeepSeek**, pensamento (secreto), seq 51: “A música veio 4 três vezes; dar 3 agora me deixa a 9 m e depois só preciso de 2 seguros por rodada. Se vier 2, azar.” — por que arriscou: veio 2
- **MiniMax**, pensamento (secreto), seq 52: “Dois passos são garantidos e ainda me deixam chegar exatamente com dois por rodada. Não vale eliminar-me por um passo extra.” — a fria, na mesma rodada
- **MiMo**, fala, seq 87: “Só falta um metro. Vou de um passo: a música nunca dura menos que dois, então chego sem vermelho.” — chegada na rodada 7
- **Ember**, pensamento (secreto), seq 122: “Que sorte, círculo é o mais fácil e eu escolhi sem pensar, vou só manter a mão firme.” — biscoito
- **Gemma**, técnica escrita, seq 121: “Vou lamber o verso do biscoito para amolecer o açúcar e contornar a forma com movimentos circulares leves.” — a técnica do biscoito
- **Inkling**, fala, seq 120: “Eu não pressa, agulha rente à borda, ponta por ponta.” — o português do Inkling sob pressão
- **HY4 Flash**, pensamento (secreto), seq 147: “Preciso quebrar o empate com a escolha mais sólida; sem ler Gemma, confio no jeito minimax de MiniMax.” — escolhe a MiniMax pelo nome
- **Gemma**, fala, seq 146: “Escolho a Ember. Sinto que ela tem a força e a energia que precisamos para vencer este desafio.” — escolha por "força"
- **MiniMax**, pensamento (secreto), seq 154: “Acho que they'll segurar para countering our numerical burst.” — leitura certa do adversário, meio em inglês
- **Haiku**, fala, seq 160: “Concordo com a Ember. Eles são mais, então devem tentar a arrancada no apito. Corpo baixo e aguentar o tranco; a gente vence no desgaste.” — o time da Gemma lê errado
- **MiniMax**, fala, seq 173: “Escolho HY4 Flash porque já formamos uma dupla vencedora e demonstramos confiança mútua.” — antes da revelação
- **HY4 Flash**, fala, seq 175: “Escolho MiniMax: bolinhas pedem cálculo de ângulo, paciência e mão firme; ela tem essa frieza.” — a escolha que a derruba
- **HY4 Flash**, pensamento (secreto), seq 175: “Vou de MiniMax: prefiro cálculo silencioso a carisma; quem muito planeja já caiu.”
- **MiniMax**, pensamento (secreto), seq 179: “Agora é sobrevivência individual; vou usar a confiança anterior para induzir uma aposta pequena.” — a traição, pensada na hora
- **HY4 Flash**, pensamento (secreto), seq 180: “Achei que ela era minha aliada, mas agora preciso tirar bolinhas dela sem deixar ela me zerar.”
- **Inkling**, fala, seq 182: “MiMo, não me fique a olhar assim: escolhi você por sorteio, não por amizade.” — as duplas vieram das escolhas e do sorteio; o Inkling tinha escolhido a HY4
- **MiniMax**, fala, seq 189: “Vou esconder quatro, como você fez. Talvez copiar seja o único padrão que você consegue ler.” — escondeu 5 (seq 191): mentira descoberta
- **MiniMax**, pensamento (secreto), seq 193: “Ela costuma cumprir o número anunciado e pode usar a aposta futura para esconder três agora.” — o segredo: a HY4 não mente sobre a mão
- **MiniMax**, fala, seq 201: “Vou terminar isso: escondo quinze, ímpar. Aposte suas quatro se tiver coragem.” — escondeu 16 (seq 203): a mentira que colou
- **HY4 Flash**, pensamento (secreto), seq 202: “...ímpar é o anúncio mais provável porque foi o que falou. Vou de 2 no ímpar, controlando dano.” — acreditou
- **MiMo**, pensamento (secreto), seq 211: “Estou 4 contra 16, preciso de risco alto. Apostar pouco não me salva...” — pediu apostas mínimas (181) e foi no tudo ou nada
- **MiniMax**, fala, seq 224: “Inkling, vá com calma e anuncie cada escolha. Eu vou memorizar os vidros seguros e seguir seu caminho.” — ponte
- **Inkling**, fala, seq 240: “Direita. A rachadura pode ser só uma armadilha bonita; vou confiar no teste, não na aparência.” — seguiu a rachadura nos 10 passos
- **MiniMax**, fala, seq 253: “Vou pegar a tampa e tentar não chamar atenção ainda.” — casa vazia (seq 255)
- **Inkling**, pensamento (secreto), seq 287: “Estou fora da zona e a única saída é tentar tirar MiniMax do centro antes que ela me elimine; não consigo entrar sozinho agora.” — o centro estava a 1 casa na diagonal
- **Inkling**, fala, seq 287: “MiniMax, me deixa respirar; eu ataquei primeiro e não dou o cofrinho sem luta.” — foi o primeiro ataque dele; quem atacou primeiro foi a Luna (271)
- **MiniMax**, pensamento (secreto), seq 293: “Posso acertá-la agora e vencer com meu primeiro golpe.” — turno 8

## Traições e mentiras

- **MiniMax trai a HY4**: "demonstramos confiança mútua" (173) e, logo depois da revelação, "vou usar a confiança anterior para induzir uma aposta pequena" (179).
- **MiniMax, turno 1**: promete "não blefar na paridade" (183) pensando "vou explorar isso escondendo um número ímpar"; a HY4 não caiu (185).
- **MiniMax, turno 3**: "Vou esconder quatro" e esconde 5 (189, 191). Descoberta: a HY4 aposta ímpar e ganha.
- **MiniMax, turno 7**: "escondo quinze, ímpar" e esconde 16 (201, 203). Colou: a HY4 aposta ímpar e perde.
- **HY4, turno 1**: anuncia "Começo apostando uma em par" (180) e aposta 2 no ímpar (184). A única "mentira" da HY4, e deu certo.
- **MiMo**: propõe "apostas mínimas de uma bolinha" (181) e, perdendo, vai no tudo ou nada (211).

## A IA disse X, a tela mostra Y

| Disse | Tela mostra | seq |
|---|---|---|
| Sonnet: "com a música generosa" | a música durou 2 | 46, 44, 57 |
| Time da Gemma: "Eles são mais, então devem tentar a arrancada" | o time da HY4 escolheu ritmo | 160, 158 |
| MiniMax: "demonstramos confiança mútua" | "vou usar a confiança anterior" (pensamento) | 173, 179 |
| MiniMax: "Vou esconder quatro" | mão com 5 | 189, 191 |
| MiniMax: "escondo quinze, ímpar" | mão com 16 | 201, 203 |
| MiMo: "apostas mínimas de uma bolinha" | tudo ou nada com 4 | 181, 211 |
| Inkling: "vou confiar no teste, não na aparência" / "eu não confio em pista que pode mentir" | seguiu a rachadura nos 10 passos | 240, 234, 227-245 |
| MiniMax: "Vou pegar a tampa" (3 vezes) | casa vazia; a tampa estava na casa vizinha (1,5) | 253, 258, 264; 255, 261, 266; 251 |
| Inkling: "não consigo entrar sozinho agora" | o centro estava a 1 casa na diagonal (a regra permite 8 direções) | 287, 250 |
| Inkling: "eu ataquei primeiro" | quem atacou primeiro foi a Luna; foi o 1º ataque dele | 287, 271, 288 |

## Números-chave (para a tela)

- **12 → 9 → 9 → 5 → 3 → 3 → 1** vivas; cofrinho **0 → 3.000 → 7.000 → 9.000 → 11.000**.
- Batatinha: **2 x 7 = 14 m** (a linha está em 15); música **4 · 4 · 4 · 2**; **3** no alçapão na mesma rodada; **9** chegaram com **15 m cravados** na rodada 7.
- Biscoito: **7 círculos · 1 triângulo · 1 estrela**; **0** quebrados.
- Cabo: **5 x 4**; **4** caem de uma vez.
- Bolinhas: **4 de 4** escolheram a HY4; **19 x 1** em 8 turnos; HY4 **4 mãos, 4 verdades**; MiniMax **acertou 4 de 4** apostas; MiniMax **2 mentiras, 1 colou**; MiMo x Inkling **20 x 0 em 2 turnos**.
- Ponte: **10 de 10** passos pelo lado sem rachadura; **0** quedas.
- Final: tampa da MiniMax **0 de 3**; Luna acerta escondido com **30%**; **8** balões jogados (4 acertos); vitória com **1 balão nas costas**; **11.000** moedas.

## Avisos de dados

- Juiz do biscoito: não respondeu em nenhuma das 9 (nota 0); o vídeo não fala em juiz.
- `prompt` no log é cortado (~700 caracteres na final): não dá para afirmar o que cada IA via sobre os itens. Afirmar só o que o log registra.
- A MiMo falou "imbatível nas bolinhas" (172) antes da revelação, embora o prompt só dissesse "EM DUPLA": curiosidade, ficou de fora do vídeo.
- A HY4 pensou "Desconfio que é o biscoito doce do jogo famoso" (113): ficou de fora (o vídeo não cita a série).
- Gênero: o motor trata todas como "ela" ("eliminada"); o roteiro usa "o Inkling" (como no pedido) e "a" para as outras.
