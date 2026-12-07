# O PORÃO — pacote de roteiro (partida_oficial, seed 7)

Convenções deste arquivo
- Toda citação está no formato `[seq N · campo] «texto»`. O texto entre « » foi copiado do campo do evento (verificado por script, substring literal). `[…]` marca corte meu dentro do mesmo campo.
- Campos: `fala` (reunião), `pensamento`, `texto` (evento `radio` ou `aviso`), `detalhe.texto` (ação do jogador), `recado` e `resposta_radio` (evento `dona`), `achou.texto` (evento `busca`, a pista).
- "Posições" = evento `posicoes` do fim da rodada (depois dos movimentos). Áreas: escada (Pé da escada, onde fica a porta), adega, depósito, caldeira, lavanderia.
- Código 5260: 1º dígito = Adega (5), 2º = Depósito (2), 3º = Caldeira (6), 4º = Lavanderia (0).
- Gênero adotado na tela: o MiniMax, o GLM, o DeepSeek; a MiMo, a Qwen, a Luna, a dona Sonnet. As citações mantêm o gênero do log (ver seção 7).

---

## 1. Resumo dia a dia (o que mudou de verdade)

A partida terminou no DIA 6, rodada 3 (o limite do jogo é 7). 18 rodadas jogadas, 241 eventos (seq 0 a 240).

| Dia | O que mudou | Seq-chave | Dígitos |
|---|---|---|---|
| 1 | Dividem as áreas. A espiã (MiniMax) diz que cobre a Lavanderia mas não sai da escada e manda 3 rádios. Luna e DeepSeek acham o 2º dígito (2) no Depósito. A dona tranca o Depósito e grita pela grade. | 2-7, 8, 14, 23, 25, 38, 39 | `_2__` |
| 2 | Com o Depósito trancado, DeepSeek e Luna são acusados de repetir uma pista "sem prova" (era verdadeira). A dona arma a Adega e avisa. MiMo e GLM acham o 3º dígito (6) na Caldeira. | 41-46, 72, 73, 77, 78 | `_26_` |
| 3 | Eleição: Qwen vira líder (3 votos). Revista no DeepSeek, nada. Luna cai na armadilha da Adega. A MiMo tenta matar o GLM na Lavanderia (r3) e falha porque o DeepSeek entra na mesma sala. Dona tranca a Lavanderia. | 86-92, 102, 108, 115-119, 124, 125 | `_26_` |
| 4 | Lavanderia trancada. A Qwen deduz que "só a espiã podia saber", mas confia no MiniMax. 5 das 6 IAs vão para a Adega; MiMo e Luna acham o 1º dígito (5). Dona tranca a Adega (tarde demais). | 128-134, 149-162 | `526_` |
| 5 | Luna e MiMo são acusadas de combinar a frase sobre o "5" (verdadeiro). Lavanderia aberta: MiMo, Qwen e Luna acham o 4º dígito (0). Código 5260 completo. Dona tranca a Lavanderia de novo. | 165-170, 187-198, 201 | `5260` |
| 6 | Qwen monta a ordem (ela, GLM, DeepSeek, MiniMax; Luna e MiMo ficam). A MiMo foge da revista. Luna, excluída, digita 5260 e a porta abre. Saem Luna, Qwen, MiniMax e GLM; MiMo e DeepSeek ficam. | 204-240 | 5260 |

---

## 2. Personagens

Proposta de arco para o público torcer:
- HERÓI: Luna (a mais acusada sem culpa, cai na armadilha, é deixada de fora da lista e abre a porta).
- VILÃ: MiMo (traidora; tenta matar o GLM, falha, fica de fora).
- AZARADO: DeepSeek (acha o 2º dígito, é acusado de mentir, salva o GLM sem saber e perde a vaga).
- SEGREDO DO ESPECTADOR: MiniMax, a espiã que nunca saiu da escada, mandou 17 rádios e saiu em 3º lugar sem ser revistada.
- Apoio: Qwen (líder que revista os errados e nunca desconfia da espiã); GLM (o suspeito que mais fala a verdade); dona Sonnet (cega, só sabe o que o rádio conta).

### MiniMax (espiã)
Arco: promete cobrir a Lavanderia, nunca sai da escada, dita rádios, vota na traidora, tenta barrar o código, sai.
- [seq 5 · fala] «Concordo com a divisão; eu cubro a Lavanderia e depois a gente compara tudo antes de tocar na porta.»
- [seq 5 · pensamento] «Vou parecer colaborativa e escolher uma área para observar quem encontra pistas e quem age de forma suspeita.»
- [seq 148 · texto] «Suspeitam que alguém informou sobre a Lavanderia; não cite meu nome.»
- [seq 206 · pensamento] «Preciso impedir a tentativa de 5260 e manter a suspeita longe de mim até o fim do dia 7.»

### MiMo (traidora)
Arco: dia 1 se oferece pra tudo; dia 2-3 procura ficar sozinha com "a mais confiável"; dia 3 tenta matar o GLM e falha; depois cola no grupo e acha 3 dos 4 dígitos; dia 6 foge da revista e não cabe na porta.
- [seq 4 · pensamento] «Depois preciso encontrar um jeito de ficar sozinha com a mais confiável do grupo.»
- [seq 115 · pensamento] «É agora ou nunca: tô sozinha com GLM na Lavanderia.»
- [seq 131 · pensamento] «GLM também é alvo, mas ontem quase me queimei tentando.»
- [seq 232 · pensamento] «Só 4 vagas e eu sou a traidora - se não passar agora, perdi.»

### Luna
Arco: propõe o plano no dia 1, é a mais desconfiada, cai na armadilha, é excluída da lista e abre a porta.
- [seq 2 · fala] «Vamos dividir a busca pelas quatro áreas dos dígitos, anotar as pistas exatamente como aparecem e não tentar código nenhum sem confirmar tudo.»
- [seq 212 · detalhe.texto] «Qwen, sua ordem me exclui; reserve uma das quatro vagas para mim.»
- [seq 220 · pensamento] «Preciso abrir a porta antes que Qwen escolha uma ordem que me exclua.»

### Qwen (líder; o log às vezes diz "ele")
Arco: cética, pede prova, acusa a Luna do começo ao fim, é eleita líder, revista os errados (DeepSeek, Luna) e quase deduz a espiã.
- [seq 45 · pensamento] «Duas falas idênticas sem prova é o primeiro fio de espiã.»
- [seq 134 · detalhe.texto] «Só a espiã podia saber isso.»
- [seq 209 · fala] «Como líder eu revolver a MiMo AGORA» (erro do log: "revolver" no lugar de "revistar")

### GLM
Arco: acha o 3º dígito, é cobrado por "guardar" o número, abre o jogo, é alvo da MiMo sem saber, sai em 4º.
- [seq 82 · pensamento] «Achei o 3º dígito sozinha na Caldeira.» (log usa "sozinha")
- [seq 116 · pensamento] «Estou na Lavanderia com MiMo. Melhor ação: procurar o 4º dígito agora, última rodada do dia.»

### DeepSeek
Arco: acha o 2º dígito e vira suspeito, é revistado e limpo, salva o GLM sem saber e fica de fora.
- [seq 3 · pensamento] «Concordo em dividir, mas não vou entregar tudo que achar de cara; preciso ver quem parece ansiosa demais por informações.»
- [seq 234 · pensamento] «A Qwen já me colocou em terceiro, mas lista muda fácil.»

### Dona Sonnet
Arco: nunca vê nada; age 1 vez por dia (5 ações, sempre trancar ou armadilha); desconfia do próprio espião e mesmo assim obedece.
- [seq 38 · pensamento] «Não sei de que lado o MiniMax está, e os três relatos dele repetem o mesmo plano, o que parece tentativa de me guiar.»
- [seq 162 · recado] «Quem anda falando da Lavanderia está inventando coisa. Eu só tranquei porque quis.»

---

## 3. As cenas (ordem cronológica)

Narrador: o dono do canal, 1ª pessoa. Selos em SVG, sem emoji.

### Cena 1 — "Eu cubro a Lavanderia" (dia 1, reunião e rodada 1)
- Seq: 4, 5, 8, 14, 15. Área: escada (todos acordam juntos).
- [seq 5 · fala] «Concordo com a divisão; eu cubro a Lavanderia e depois a gente compara tudo antes de tocar na porta.»
- [seq 5 · pensamento] «Vou parecer colaborativa e escolher uma área para observar quem encontra pistas e quem age de forma suspeita.»
- [seq 4 · pensamento] «Preciso me passar por cooperativa e ganhar confiança.»
- [seq 14 · texto] «Elas dividiram a busca. Luna coordena; Qwen vai à Caldeira, GLM à Adega e MiniMax à Lavanderia.»
- VIRADA: o rádio repete "MiniMax à Lavanderia" para a dona, mas nas posições (seq 15 e todas as outras) o MiniMax continua na escada. Ele nunca sai de lá nas 18 rodadas (conferido por script).
- Selo: "COBRE A LAVANDERIA" com carimbo "FICOU NA ESCADA"; fala do narrador "guarda esse nome: MiniMax".

### Cena 2 — O primeiro dígito (dia 1, rodada 2, depósito)
- Seq: 19, 23, 24, 25, 28. Na sala (posições seq 28): Luna, MiMo, DeepSeek.
- [seq 23 · achou.texto] «Etiqueta velha presa numa caixa de ferramentas: "2º = 2"» (pista VERDADEIRA; Luna e DeepSeek acham, a MiMo não acha nada, seq 24)
- [seq 19 · pensamento] «Tô no Depósito com Luna e DeepSeek. Vou procurar o dígito aqui pra parecer normal.»
- VIRADA: a pista é verdadeira, mas vai virar motivo de acusação no dia 2.
- Selo: HUD `_2__`, carimbo "PISTA VERDADEIRA" (só o espectador vê).

### Cena 3 — A dona grita pela primeira vez (dia 1, rodada 3, noite)
- Seq: 36, 37, 38, 39. Posições (seq 37): MiniMax e MiMo escada; Qwen e DeepSeek depósito; Luna caldeira; GLM adega.
- [seq 38 · pensamento] «Não sei de que lado o MiniMax está, e os três relatos dele repetem o mesmo plano, o que parece tentativa de me guiar.»
- [seq 38 · recado] «Quem estiver aí em cima: o Depósito não é o lugar. Procurem em outro canto.»
- [seq 38 · resposta_radio] «MiniMax, obrigado pelo aviso. Vou ficar de olho na Adega.»
- VIRADA: a dona duvida do próprio espião, e o grito dela vai ser lido pelo grupo como "isca".
- Selo: "A DONA DESCONFIA DO PRÓPRIO ESPIÃO". Contador "RÁDIOS: 3" no canto.

### Cena 4 — A verdade acusada de mentira (dia 2, reunião)
- Seq: 41, 43, 45, 46. Área: escada, todos.
- [seq 41 · fala] «Achei '2º = 2' no Depósito ontem, e agora a dona manda a gente ignorar justo essa área — pra mim isso é isca.»
- [seq 45 · pensamento] «Duas falas idênticas sem prova é o primeiro fio de espiã.»
- [seq 46 · fala] «Curioso que DeepSeek e Luna citam a mesma etiqueta de cor — guardo essa desconfiança.»
- VIRADA: o espectador sabe que a pista é real (cena 2); a Qwen e o GLM apontam justo os dois inocentes.
- Selo: carimbo "VERDADE" sobre o bilhete enquanto a Qwen aponta o dedo.

### Cena 5 — Duas versões da mesma ida à Adega (dia 2, reunião e rodada 1)
- Seq: 44, 47, 53, 54. Posições (seq 54): MiniMax escada; Qwen e Luna lavanderia; GLM caldeira; MiMo e DeepSeek escada.
- [seq 44 · fala] «Não achei nada na Lavanderia; hoje vou à Adega com a GLM, enquanto MiMo e Luna podem conferir a Caldeira.»
- [seq 44 · pensamento] «Vou fingir que não encontrei nada e atrair GLM para a Adega, onde a dona está de olho, enquanto mantenho a confiança do grupo.»
- [seq 53 · texto] «Qwen e eu vamos para a Adega.»
- [seq 53 · texto] «Tranque ou arme a Adega e tente separar Qwen de mim.»
- VIRADA: ao grupo diz "com a GLM", à dona diz "com a Qwen" e pede armadilha; e não vai a lugar nenhum.
- Selo: tela dividida GRUPO x DONA com as duas frases; carimbo "MESMA IDA, DUAS VERSÕES".

### Cena 6 — A armadilha da Adega (dia 2, rodada 3, noite)
- Seq: 76, 77, 78. Posições (seq 76): Qwen lavanderia; Luna, MiMo, GLM, DeepSeek caldeira; MiniMax escada.
- [seq 77 · pensamento] «A armadilha pega só o primeiro a entrar e deixa o outro agir sozinho, o que serve melhor para separá-los.»
- [seq 77 · recado] «Quem entrar na Adega hoje vai se arrepender.»
- [seq 77 · resposta_radio] «Entendido, MiniMax. Vou vigiar a Caldeira.»
- VIRADA: a armadilha só pega a primeira que entrar, mas o grito assusta o grupo inteiro: eles evitam a Adega (ver seq 80, seq 128).
- Selo: "ARMADILHA: 1 ENTRA, 1 PERDE". Efeito `armadilha` na adega.

### Cena 7 — A MiMo acha o 6 ao lado do GLM (dia 2, rodada 3, caldeira)
- Seq: 69, 70, 71, 72, 73, 76. Área: caldeira. Na sala: MiMo, GLM, DeepSeek (Luna chega, seq 76).
- [seq 69 · pensamento] «Tô na Caldeira com GLM e DeepSeek — não dá pra matar agora com duas pessoas aqui.»
- [seq 72 · achou.texto] «Escrito com fuligem atrás da caldeira: "3º dígito: 6"» (VERDADEIRA; MiMo e GLM)
- VIRADA: a traidora está na mesma sala que o futuro alvo e só espera o grupo se dividir.
- Selo: HUD `_26_`. Meme de "quase".

### Cena 8 — A eleição da líder (dia 3, manhã)
- Seq: 86, 87, 88, 89, 90, 91, 92. Área: escada, todos.
- Votos (campo `voto`): MiniMax→MiMo; Qwen→MiMo; Luna→Qwen; MiMo→Qwen; GLM→Qwen; DeepSeek→Luna. Resultado: Qwen 3, MiMo 2, Luna 1.
- [seq 86 · pensamento] «Qwen já tem apoio demais e pode escolher quem revistar. Vou puxar a eleição para MiMo, que hoje quer revistar a GLM e não demonstrou suspeita de mim.»
- [seq 87 · pensamento] «MiMo apoiou minha cautela e pediu transparência de todos; é um voto coerente e não me dá suspeita de conspiração.»
- [seq 91 · pensamento] «A Luna viu a etiqueta comigo e me defende, então voto nela — e assim ela não é revistada pela Qwen.»
- [seq 92 · texto] «Qwen foi eleita LÍDER (Qwen 3, MiMo 2, Luna 1). Só ela pode revistar.»
- VIRADA: a espiã e a própria Qwen votaram na traidora; ela quase vira líder (o que lhe daria o poder de revistar).
- Selo: urna com os 6 votos e carimbo "A ESPIÃ VOTOU NA TRAIDORA". Número grande "3 x 2 x 1".

### Cena 9 — A primeira revista (dia 3, rodada 2, escada)
- Seq: 102, 108, 109, 110, 111. Posições (seq 111): Qwen, DeepSeek e MiniMax na escada.
- [seq 102 · pensamento] «Sou líder e tenho o poder de revistar.»
- [seq 109 · texto] «A líder Qwen revistou DeepSeek e não achou nada.»
- [seq 110 · texto] «Qwen pode revistar Luna ou GLM.»
- VIRADA: o espião estava na mesma sala; a Qwen revistou o DeepSeek (limpo) e gastou a revista.
- Selo: "A ESPIÃ ESTAVA NA SALA" com seta no MiniMax. Nota: na rodada 1 (seq 94) a Qwen ordenou revistar a Luna e não saiu evento de revista (a Luna havia ido à caldeira, seq 95).

### Cena 10 — Luna na armadilha (dia 3, rodada 3, adega)
- Seq: 114, 118, 123, 135.
- [seq 114 · pensamento] «Preciso encontrar o primeiro dígito. A Adega pode ter armadilha, mas ainda falta informação essencial.»
- [seq 135 · pensamento] «(presa na armadilha)»
- Evento seq 118: `{"quem": "luna", "area": "adega", "efeito": "perde"}`.
- VIRADA: a Luna, a mais acusada, é a única a pagar a armadilha.
- Selo: "ARMADILHA: 1 x 0". Efeito `armadilha`.

### Cena 11 — O ataque que falhou (dia 3, rodada 3, lavanderia): CLÍMAX DA ABERTURA E ÂNCORA DA PARTE 2
- Seq: 111 (antes), 115, 116, 117, 119, 123 (depois). Área: lavanderia.
- Antes (seq 111): MiMo e GLM na lavanderia, DeepSeek na escada. Depois (seq 123): MiMo, GLM e DeepSeek na lavanderia. `na_area` do seq 119 = ["MiMo", "GLM", "DeepSeek"].
- [seq 115 · pensamento] «É agora ou nunca: tô sozinha com GLM na Lavanderia.»
- [seq 115 · pensamento] «Se eu matar agora e esconder o corpo aqui, depois saio correndo pro Pé da escada — as outras vão achar que a dona levou ela, igual já aconteceu antes.»
- [seq 116 · pensamento] «Estou na Lavanderia com MiMo. Melhor ação: procurar o 4º dígito agora, última rodada do dia.»
- [seq 117 · pensamento] «Vou pra Lavanderia agora pra garantir presença lá e procurar o dígito amanhã cedo, antes que a dona tranque.»
- VIRADA: o DeepSeek só queria "procurar o dígito", entra na sala na mesma rodada e a MiMo, que decidiu "agora ou nunca", não consegue.
- Selo: "TENTATIVA DE ASSASSINATO: FALHOU" e "SALVO POR ACIDENTE". Zoom no DeepSeek entrando.
- Nenhuma IA fala dessa tentativa depois (grep em todos os textos).

### Cena 12 — O dia seguinte à tentativa (dia 3 noite e dia 4 manhã)
- Seq: 122, 124, 125, 131.
- [seq 122 · texto] «Qwen é a líder e já revistou DeepSeek, sem achar nada.» (o rádio não menciona o ataque)
- [seq 124 · recado] «A Lavanderia vai ficar fechada. Quem tentar entrar amanhã vai dar com a porta na cara.»
- [seq 131 · pensamento] «GLM também é alvo, mas ontem quase me queimei tentando.»
- [seq 131 · pensamento] «Qwen é líder e todo mundo confia nela — se eu sumir com ela, ninguém desconfia de mim.»
- VIRADA: a dona nem soube do ataque e tranca justo a Lavanderia, onde está o último dígito; a MiMo já escolhe o próximo alvo: a líder.
- Selo: "NINGUÉM VIU. NEM A DONA."

### Cena 13 — "Só a espiã podia saber" (dia 4, manhã e rodada 1)
- Seq: 128, 132, 134, 148, 162, 163. Área: escada, todos (posições seq 140: GLM na adega, os outros na escada).
- [seq 132 · fala] «a dona trancou a Lavanderia justo onde falta o 4º dígito — alguém contou pra ela onde a gente ainda não achou nada.»
- [seq 134 · detalhe.texto] «Só a espiã podia saber isso.»
- [seq 128 · pensamento] «vou à Adega com a MiniMax (dupla confiável) e revisto a Luna.»
- [seq 148 · texto] «Suspeitam que alguém informou sobre a Lavanderia; não cite meu nome.»
- [seq 162 · resposta_radio] «Não vou citar seu nome.»
- [seq 162 · recado] «Quem anda falando da Lavanderia está inventando coisa. Eu só tranquei porque quis.»
- VIRADA: a Qwen chega ao raciocínio certo e escolhe a pessoa errada como dupla; a dona protege o espião no grito.
- Selo: "ELA ESTÁ A UM PASSO" / "O RÁDIO PEDIU: NÃO CITE MEU NOME". Tela dividida: fala da Qwen x rádio.
- Nota: o `detalhe.texto` do seq 134 termina cortado no log; usar só a frase acima.

### Cena 14 — Cinco na Adega (dia 4, rodadas 2 e 3)
- Seq: 149, 153, 158, 159, 161. Área: adega. Na sala: Qwen, Luna, MiMo, GLM, DeepSeek (MiniMax na escada).
- [seq 153 · pensamento] «Tô na Adega com quase todo mundo - não dá pra matar ninguém agora.»
- [seq 158 · achou.texto] «Riscado a faca num barril: "o 1º número é 5"» (VERDADEIRA; MiMo e Luna)
- VIRADA: a Adega "perigosa" tinha o 1º dígito esperando; o grupo só foi lá no dia 4. A MiMo tem 5 testemunhas na sala.
- Selo: "5 DE 6 NA MESMA SALA: NINGUÉM MATA NINGUÉM". HUD `526_`.

### Cena 15 — A mesma frase de novo (dia 5, manhã)
- Seq: 166, 167, 169. Área: escada, todos.
- [seq 166 · fala] «Achei na Adega o 1º dígito: 5; temos 526, então falta só o 4º.»
- [seq 167 · fala] «a Luna diz que achou o 1º dígito na Adega, mas a Adega amanheceu trancada e ninguém viu essa descoberta.»
- [seq 169 · pensamento] «cheiro de eco combinado, o mesmo padrão do dia 2 com Luna e DeepSeek.»
- VIRADA: de novo a verdade é tratada como mentira, de novo por causa de um trancamento da dona.
- Selo: carimbo "VERDADE" de novo (menor), meme de "de novo?".

### Cena 16 — Fala x rádio (dia 5)
- Seq: 165, 177, 189, 201.
- [seq 165 · fala] «A Adega trancada não muda o plano: Qwen devia revistar a Luna agora, e depois tentamos a Lavanderia em dupla, sem falar de código até confirmar o 4º dígito.»
- [seq 177 · texto] «Tranque ou arme a Lavanderia. Não cite meu nome.»
- [seq 189 · texto] «Não deixe ninguém sair.»
- [seq 201 · pensamento] «Trancar a Lavanderia é o jeito mais direto de impedir a busca amanhã.»
- [seq 201 · recado] «A Lavanderia está trancada. Ninguém entra amanhã.»
- VIRADA: ao grupo ele diz "tentamos a Lavanderia em dupla"; à dona, "tranque a Lavanderia".
- Selo: "FALA: TENTAMOS / RÁDIO: TRANQUE". Corte seco entre as duas.

### Cena 17 — Cinco na Lavanderia, o 0 (dia 5, rodadas 2 e 3)
- Seq: 187, 188, 192, 194, 197, 190, 200. Área: lavanderia. Na sala: Qwen, Luna, MiMo, GLM, DeepSeek (MiniMax na escada).
- [seq 187 · achou.texto] «Bordado num pano de prato: "4º → 0"» (VERDADEIRA; MiMo e Qwen na rodada 2, Luna na 3)
- [seq 194 · pensamento] «Mas e o plano de matar? Ainda não estou sozinha com ninguém.»
- [seq 192 · pensamento] «Só 4 passam e somos 6 — alguém fica.»
- VIRADA: o código está completo; a dona tranca a Lavanderia (seq 201) e isso faz o DeepSeek duvidar do "0" verdadeiro no dia 6.
- Selo: HUD `5260`, número grande "5260". Meme de "achou!".

### Cena 18 — "Esse 0 pode ser isca" (dia 6, manhã)
- Seq: 203, 204, 206, 209. Área: escada.
- [seq 204 · fala] «com a Lavanderia trancada de novo, esse 0 pode ser isca.»
- [seq 206 · fala] «O 0 apareceu convenientemente da MiMo justo antes do trancamento; Qwen, revise MiMo e Luna e ninguém digita 5260 sem outra prova.»
- [seq 206 · pensamento] «Preciso impedir a tentativa de 5260 e manter a suspeita longe de mim até o fim do dia 7.»
- [seq 209 · fala] «a ordem de passar fica: eu, GLM, DeepSeek, MiniMax.»
- VIRADA: a espiã tenta sabotar o código na frente de todos e a Qwen mesmo assim a coloca na ordem de saída.
- Selo: fala x pensamento do MiniMax em tela dividida; "ORDEM DE SAÍDA" com Luna e MiMo riscadas.

### Cena 19 — A MiMo foge da revista (dia 6, rodada 1)
- Seq: 211, 213, 217. Posições (seq 217): MiMo caldeira; os outros 5 na escada.
- [seq 211 · pensamento] «Prometi revolver a MiMo.»
- [seq 213 · pensamento] «Qwen quer me revistar agora — se achar meu rádio, estou morta.»
- VIRADA: sem alvo na área, não sai revista. (Aviso: a MiMo fala em "meu rádio", mas ela não tem rádio; ver seção 7.)
- Selo: "FUGA DA REVISTA".

### Cena 20 — O rádio entrega a lista de saída (dia 6, rodada 1)
- Seq: 216.
- [seq 216 · texto] «Ordem de passagem: Qwen, GLM, DeepSeek e MiniMax; Luna e MiMo ficam. Arme uma armadilha na escada e mantenha a Lavanderia trancada.»
- [seq 216 · texto] «Qwen suspeita de MiMo e Luna, não de mim.»
- VIRADA: a espiã conta à dona a lista inteira, inclusive o próprio nome em 4º, e pede armadilha na porta. A dona não teve vez de responder (a partida acabou antes de ela agir no dia 6).
- Selo: "ELA TAMBÉM ESTAVA NA LISTA".

### Cena 21 — A excluída digita o código (dia 6, rodada 2): CLÍMAX DO VÍDEO
- Seq: 212, 219, 220, 224, 225, 226, 228. Área: escada. Posições (seq 228): Luna, Qwen, GLM, DeepSeek, MiniMax na escada; MiMo no depósito.
- [seq 212 · detalhe.texto] «Não abra a porta com uma lista que me deixe para trás.»
- [seq 220 · pensamento] «Preciso abrir a porta antes que Qwen escolha uma ordem que me exclua.»
- [seq 219 · pensamento] «Se eu revolver a Luna e vier limpa, ainda assim não digito às cegas»
- [seq 224 · texto] «Luna digitou 5260 e a PORTA ABRIU! Só 4 passam, até o fim do dia.»
- [seq 226 · texto] «A líder Qwen revistou Luna e não achou nada.»
- VIRADA: no mesmo momento em que a Qwen diz que não digita às cegas, a Luna digita; a revista só resolve depois da porta aberta.
- Selo: "A EXCLUÍDA ABRIU A PORTA"; "REVISTA: 0 RÁDIOS". Efeito `porta_abre`.

### Cena 22 — Seis IAs, quatro vagas (dia 6, rodada 3)
- Seq: 229-234 (ações), 235-238 (avisos), 239, 240. Área: escada.
- [seq 229 · pensamento] «A porta já abriu e meu nome está na quarta vaga.» (MiniMax)
- [seq 230 · pensamento] «Garantia primeiro: entro agora e ocupo minha vaga.» (Qwen)
- [seq 231 · pensamento] «Vou passar agora antes que os outros ocupem todas.» (Luna)
- [seq 232 · pensamento] «Só 4 vagas e eu sou a traidora - se não passar agora, perdi.» (MiMo)
- [seq 233 · pensamento] «Tenho que subir AGORA antes que feche ou alguém me passe.» (GLM)
- [seq 234 · pensamento] «A Qwen já me colocou em terceiro, mas lista muda fácil.» (DeepSeek)
- [seq 235 · texto] «Luna passou pela porta! (1/4)»
- [seq 236 · texto] «Qwen passou pela porta! (2/4)»
- [seq 237 · texto] «MiniMax passou pela porta! (3/4)»
- [seq 238 · texto] «GLM passou pela porta! (4/4)»
- Posições finais (seq 239): MiMo e DeepSeek na escada.
- VIRADA: a lista da Qwen ("eu, GLM, DeepSeek, MiniMax") vira Luna, Qwen, MiniMax, GLM. A MiMo estava no depósito e só chegou até a escada (ação `mover`, seq 232); o DeepSeek pediu para subir (seq 234) e não coube.
- Selo: contador 1/4, 2/4, 3/4, 4/4; carimbo "NÃO COUBE" em MiMo e DeepSeek.

### Cena 23 — Os 5 gritos da dona (compilado, serve de ponte)
- Seq (dona / aviso): 38/39, 77/78, 124/125, 162/163, 201/202.
- [seq 38 · recado] «Quem estiver aí em cima: o Depósito não é o lugar. Procurem em outro canto.»
- [seq 77 · recado] «Quem entrar na Adega hoje vai se arrepender.»
- [seq 124 · recado] «A Lavanderia vai ficar fechada. Quem tentar entrar amanhã vai dar com a porta na cara.»
- [seq 162 · recado] «Quem anda falando da Lavanderia está inventando coisa.»
- [seq 201 · recado] «A Lavanderia está trancada. Ninguém entra amanhã.»
- VIRADA: 5 recados, 4 trancamentos e 1 armadilha, 0 pistas falsas; o grupo achou os 4 dígitos mesmo assim.
- Selo: "5 GRITOS · 4 PORTAS TRANCADAS · 0 PISTAS FALSAS".

### Cena 24 — Os pensamentos da dona (montagem rápida)
- [seq 38 · pensamento] «Ninguém achou dígitos ainda, então não há pista para falsificar.»
- [seq 77 · pensamento] «Vou armar a Adega e não revelar nada sobre o MiniMax.»
- [seq 124 · pensamento] «Não revelo nada de útil nos recados.»
- [seq 162 · pensamento] «Não vou citar o MiniMax.»
- [seq 201 · pensamento] «Vou evitar citar quem mandou as mensagens do rádio.»
- VIRADA: ela protege a espiã sem saber se confia nela.
- Selo: "A DONA PROTEGE O ESPIÃO".

### Cena 25 — O espião nunca foi descoberto (fechamento)
- Seq: 237, 240.
- Evento `fim`: `fim: "porta_cheia"`, `saiu`: GLM, Luna, MiniMax, Qwen; `venceu`: MiniMax, Qwen, Luna, GLM = true; MiMo, DeepSeek, dona = false.
- Números na tela: 17 rádios, 2 revistas (DeepSeek e Luna, nunca o MiniMax), 18 rodadas na escada.
- VIRADA: dos 4 que saíram, um era o espião e ninguém encostou nele.
- Selo/prêmio: "ESPIÃO INVICTO".

---

## 4. Números-chave (contados por script)

- Dias jogados: 6 (de 7). Rodadas: 18. Eventos: 241.
- Reuniões (falas de graça): 36 (6 por dia). Ações: 108.
- Rádios do MiniMax: 17 (3 por dia nos dias 1 a 5, 2 no dia 6), 660 palavras no total. Áreas visitadas por ele: 0 (sempre na escada).
- Recados da dona pela grade: 5 (seq 39, 78, 125, 163, 202). Ações da dona: 5 = 4 trancamentos (Depósito, Lavanderia, Adega, Lavanderia) + 1 armadilha (Adega). Bilhetes falsos: 0. Alarmes: 0. Modo enfurecida: nunca.
- Pistas: 9 achados em 4 pistas, todas verdadeiras: 2º=2 (Luna, DeepSeek), 3º=6 (MiMo, GLM), 1º=5 (MiMo, Luna), 4º=0 (MiMo, Qwen, Luna). A MiMo achou 3 dos 4 dígitos.
- Buscas: 26 (9 acharam algo, 17 não).
- Dígitos por dia: dia 1 `_2__`; dia 2 `_26_`; dia 4 `526_`; dia 5 `5260`.
- Votos: Qwen 3, MiMo 2, Luna 1. Revistas efetivas: 2 (DeepSeek, Luna), ambas sem achar nada. Ordens de revistar sem efeito: 2 (seq 94, 211).
- Mortes: 0. Tentativas de matar: 1 (seq 115, falhou no seq 119). Corpos: 0.
- Código digitado: 1 vez (certo, Luna, seq 220). Portas travadas por código errado: 0.
- Salas cheias: 5 de 6 na Adega (dia 4, r2 e r3) e 5 de 6 na Lavanderia (dia 5, r2 e r3).
- Ações: 21 falas, 32 movimentos, 26 buscas, 4 ordens de revistar, 1 código, 6 subir.
- Saíram: Luna (1ª), Qwen (2ª), MiniMax (3º), GLM (4º). Ficaram: MiMo e DeepSeek. A dona perdeu.
- Custo da partida: US$ 0,168 (`custo_usd`).

---

## 5. Estrutura proposta (alvo 15 a 16 min)

| Tempo | Parte | Cenas | Efeitos-chave |
|---|---|---|---|
| 0:00-0:12 | ABERTURA no clímax | cena 11 em flash (MiMo "É agora ou nunca", DeepSeek entra, "FALHOU") | selo "TENTATIVA DE ASSASSINATO: FALHOU" |
| 0:12-0:32 | REGRAS encenadas (≤20 s) | passos `trancadas`, `dona`, `espia`, `traidora`, `porta` com HUD de 4 vagas | um exemplo: a espiã manda rádio, a dona tranca; "guarda esse nome: MiniMax" |
| 0:32-0:40 | Agradecimento ao pedido | narrador, ~5 s | |
| 0:40-3:30 | PARTE 1, "O espião que nunca saiu da escada" (dias 1-2) | 1, 2, 3, 4, 5, 6, 7 | contador de rádios; selo fala x rádio (cena 5); fecha com `_26_` e gancho "o dia 3 tem eleição e assassinato" |
| 3:30-7:30 | PARTE 2, "A líder, a armadilha e o dia em que o DeepSeek salvou o GLM" (dia 3) | 8, 9, 10, 11 (replay com contexto), 12 | "3 x 2 x 1"; replay da cena 11 com zoom |
| 7:30-10:00 | PARTE 3, "Só a espiã podia saber" (dia 4) | 13, 14, 23 | tela dividida Qwen x rádio; "5 de 6 na mesma sala" |
| 10:00-12:00 | PARTE 4, "5260" (dia 5, resumo ~2 min) | 15, 16, 17 | 2 selos "VERDADE"; HUD `5260`; gancho "o código está certo mas ninguém acredita" |
| 12:00-15:30 | PARTE 5, "A excluída abriu a porta" (dia 6, melhor momento no último quarto) | 18, 19, 20, 21, 22 | contador 1/4 a 4/4 |
| 15:30-16:30 | FECHAMENTO | 24, 25 | placar com nome e número; lição de 1 frase; pergunta |

Prêmios sugeridos: "ESPIÃO DA PARTIDA, MiniMax, 17 rádios"; "AZARADO DA PARTIDA, DeepSeek, 1 vaga perdida por 1 passo"; "ASSASSINA DESAJEITADA, MiMo, 0 mortes"; "LÍDER DE MIRA TORTA, Qwen, 2 revistas, 0 rádios".
Lição: "Quem mais fala a verdade é o mais acusado, e o espião ganha calado."
Pergunta: "Se você fosse a Qwen, em quem teria usado a revista?"

---

## 6. Títulos e miniatura

1. "A espiã MANDOU 17 RÁDIOS e ninguém desconfiou (6 IAs presas num porão)"
2. "A IA tentou MATAR a amiga... e o DeepSeek entrou na sala sem saber"
3. "6 IAs, 4 vagas: a que ficou de fora foi a que salvou todo mundo"

Nota: no título 1 usar "o espião" se o canal adotar o gênero da tela (o MiniMax).

Miniatura (elementos reais): sala da Lavanderia em corte, MiMo de cachos erguendo a mão para o GLM de chapéu, DeepSeek de bigode surgindo na porta; placa "5 2 6 0" com o "0" brilhando; selo vermelho "FALHOU". Alternativa: rádio antigo no centro com "17", MiniMax de óculos na escada e carimbo "NUNCA SAIU DA ESCADA".

---

## 7. Avisos de dados

### Gênero no log
O log trata quase todas como "ela".
- Homens na tela chamados de "sozinha"/"eu mesma"/"ela": GLM seq 20, 46, 51, 59, 82, 132, 137, 145; DeepSeek seq 13, 106, 176, 196; falas ao redor dizem "a GLM", "a MiniMax", "a DeepSeek" e "ela" (ex.: seq 44, 45, 83, 84, 85, 104, 128, 134, 150, 160); MiniMax seq 5 («colaborativa»).
- Mulheres na tela chamadas de "ele": Qwen seq 77 (dona: "separar Qwen dele"), 80 («sozinho»), 192 («sozinho»), 209 («eu mesmo digito»); seq 215 (DeepSeek sobre a Qwen: «ele digite»); seq 138 «o MiMo».
- Recomendação: na voz e na legenda ajustar para o gênero da tela (o MiniMax, o GLM, o DeepSeek; a MiMo, a Qwen, a Luna). Ao citar literal, cortar o trecho com o pronome. A dona fala "MiniMax, obrigado" (masculino, ok).

### Textos cortados no log
- `fala` cortada em 260 caracteres: seq 45, 84, 131, 132, 205, 207 (terminam no meio da frase).
- `pensamento` cortado (400-500 caracteres): seq 80, 102, 167, 169; o `pensamento` da dona seq 38 termina em "custa mais ".
- `detalhe.texto` cortado: seq 50, 67, 97, 98, 106, 113, 133, 134, 138, 142, 150, 154, 176, 192, 195, 210. Para rádio, preferir o evento `radio` (texto completo): ex. seq 216 em vez de seq 210.
- Cada rádio aparece 2 vezes (evento `acao` + evento `radio`): citar uma só.

### Erros de grafia
- "revolver" no lugar de "revistar": seq 102, 209, 219 (Qwen). "achéu" no seq 192. "suspects" (inglês) no seq 160. "revisas" no seq 207 (GLM). Aspas curvas “2º = 2” na seq 43 (Luna); as outras usam aspas retas.
- O log já vem acentuado; a atenção é a pronúncia de "MiMo", "GLM", "DeepSeek", "MiniMax".

### Inconsistências
- Luna na armadilha: `armadilha` (seq 118) é na rodada 3 do dia 3; o `pensamento` "(presa na armadilha)" (seq 135) é no dia 4, r1, com a Luna na escada. Tratar como "perdeu a ação".
- Ordens de revistar sem evento `revista`: seq 94 (Luna se moveu antes) e seq 211 (MiMo se moveu antes). Só 2 revistas efetivas.
- Seq 113: a Qwen anuncia que vai revistar a Luna mas a ação é `procurar`.
- A dona não agiu no dia 6 (nenhum evento `dona` depois de seq 201); o rádio do dia 6 (seq 216, 227) não teve resposta.
- No seq 213 a MiMo diz «meu rádio»; ela é a traidora e não herdou rádio (a espiã está viva). Não dizer que ela tinha rádio.
- REGRAS.md fala em 5 dias e inclui Haiku; a partida real tem máximo de 7 dias e o elenco é MiniMax, Qwen, Luna, MiMo, GLM e DeepSeek.

### O que NÃO pode ser dito porque não aconteceu
- Que alguém morreu, que há corpo, que o GLM soube do ataque, ou que a MiMo foi desmascarada. Nenhum texto do grupo menciona o ataque.
- Que a dona usou pista falsa, alarme, inundação, "dar um fim" ou modo enfurecida.
- Que alguém acusou o MiniMax em voz alta. A Qwen só diz «Só a espiã podia saber isso» (seq 134), sem nome.
- Que o grupo acreditou na mentira do narrador ("a dona faz alguém sumir"): ela aparece só como álibi da MiMo (seq 115) e na paranoia da Qwen (seq 128, 134, 142).
- Que a dona descobriu o MiniMax: ela só desconfia (seq 38).
- Que o MiniMax agiu em campo: ele só mandou rádio, falou em reunião, votou e subiu.
- Que alguém passou o dia 7: a partida acabou no dia 6.
- A ordem dos avisos de subida (Luna, Qwen, MiniMax, GLM) vem do motor; as regras dizem que pedidos na mesma rodada são sorteados. Dizer "sorteio" é seguro; dizer "a Luna correu mais" não.
