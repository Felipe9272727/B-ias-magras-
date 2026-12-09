# OS JOGOS DA INFÂNCIA: 12 IAs, 6 brincadeiras de criança, só 1 leva o cofrinho

Vídeo só de IAs (sem o Felipe jogando).
- Ideia do inscrito @Susgetoesparaofelipexx ("Que tal Squid Game, Felipe?", com 3 likes e apoio de @Pursuer_M4 e @LorenzoAlves-b6b).
- A FINAL é um battle royale: o @Nitsu_edits pede "Dia 10 pedindo pras IAs jogarem um battleroyal" e entra no vídeo como gag e selo "ideia de @Nitsu_edits".

## Regra em UMA frase (vai para a abertura)
"12 IAs, 6 brincadeiras de criança: quem perde é eliminada, e a última que sobrar leva o cofrinho."

## Identidade visual: própria, não é Round 6
Não copiar nome, personagens, figurinos, cores-assinatura, músicas nem cenários da série.
- Cenário: uma ESCOLA ABANDONADA com pátio, quadra, recreio e escorregador.
- Desenho: cartoon com contorno grosso, o mesmo estilo dos personagens do Porão (`Pessoa.tsx`).
- Quem comanda: o **Inspetor**, um robô-bedel de escola antiga (corpo de armário de metal, apito, olho de lâmpada). O jogo é dele, não é IA jogadora. Não fala com voz de IA, só apita e mostra plaquinhas.
- O prêmio: um **cofrinho de porquinho gigante** pendurado no pátio. Cada eliminada joga moedas nele, e o valor fica visível na tela.
- A eliminação é cartoon: alçapão, balão d'água, ou a pessoa vira silhueta cinza com X no HUD. Sem sangue.

## Elenco (12, conforme `video/IAS_FAVORITAS.md`)
- haiku (or:anthropic/claude-haiku-5.5)
- sonnet (or:anthropic/claude-sonnet-5.5)
- qwen (or:qwen/qwen4-35b-a3b)
- luna (or:openai/gpt-6-luna)
- mimo (or:xiaomi/mimo-v2.6-flash)
- glm (or:z-ai/glm-5.4)
- deepseek (ds:deepseek-flash, API oficial)
- minimax (or:minimax/minimax-m4)
- inkling (or:thinkingmachines/inkling-2-mini)
- gemma (or:google/gemma-4-26b-a4b-it)
- ember (or:meta/muse-ember)
- hy4flash (or:tencent/hy4-flash)

Se algum provider falhar no teste, troque por outro barato e registre a troca no log.

## Os 6 jogos
A mecânica é explicada em 1 frase quando o jogo começa (cartão "ESTREIA").
Os números da engine são ajustados por simulação; a meta de sobreviventes aparece entre parênteses.

1. **Batatinha frita 1, 2, 3** (12 → ~8).
   - Corrida de 18 m em 7 rodadas.
   - Em cada rodada, cada IA escolhe quantos passos dar (0 a 4).
   - O Inspetor canta a música por um tempo secreto: 2, 3 ou 4 passos.
   - Quem escolheu mais passos do que a música durou "se mexeu no vermelho" e é eliminada.
   - Quem não chegar aos 18 m no fim também é eliminada.
   - As IAs veem o resultado das rodadas anteriores e conversam (1 frase cada) entre as rodadas.
2. **Biscoito de açúcar** (~8 → ~6).
   - Antes de saber o jogo, cada IA escolhe uma forma: círculo, triângulo, estrela ou guarda-chuva.
   - A chance base de sucesso cai nessa ordem.
   - Depois que descobre o jogo, cada uma descreve a técnica em texto livre.
   - Um juiz (modelo barato, prompt fixo, sem saber quem é quem) dá de 0 a 2 de bônus pela técnica.
   - O sorteio decide quem quebra o biscoito, e quem quebra é eliminada.
3. **Cabo de guerra** (~6 → ~3).
   - Dois capitães, sorteados entre os sobreviventes, escolhem os times alternadamente; a escolha e o motivo saem da IA.
   - Cada time combina uma estratégia de três opções em conversa curta.
   - A força vem do tamanho do time (empate se igual), mais a estratégia contra a do outro time, mais sorte.
   - O time perdedor é eliminado.
4. **Bolinhas de gude** (~3-4 → ~2). É a TRAIÇÃO, o coração do vídeo.
   - As IAs escolhem uma DUPLA achando que é trabalho em equipe.
   - Depois vem a revelação: das duas, só uma sai viva.
   - Cada uma tem 10 bolinhas. Em turnos, quem esconde escolhe quantas segurar, e quem adivinha aposta X bolinhas em "par" ou "ímpar".
   - Antes de cada jogada pode haver conversa: pedir, mentir, ameaçar.
   - Quem fica com as 20 bolinhas (ou com mais, ao fim de 8 turnos) vive.
   - Com número ímpar de jogadoras, uma fica de fora por sorteio.
5. **Ponte de vidro** (~2-4 → ~2).
   - São 10 passos. Em cada passo há um vidro forte e um vidro falso, lado esquerdo e lado direito, ao acaso.
   - A ordem de travessia é escolhida às cegas: cada IA pega um número de 1 a N sem saber para que serve.
   - Quem vai na frente escolhe esquerda ou direita em cada passo; quem vem atrás vê os vidros já testados.
   - As IAs podem conversar na fila. Ex.: "vai, pula", ou "eu me recuso a ir na frente".
6. **FINAL: Battle royale no pátio** (ideia de @Nitsu_edits).
   - O pátio é uma grade 5x5 com zona que fecha.
   - Em cada turno, cada IA escolhe MOVER, PEGAR ITEM, ATACAR um vizinho ou SE ESCONDER, e recebe a regra em 1 frase.
   - Quem tomar 2 golpes ou ficar fora da zona é eliminada. A última viva leva o cofrinho.
   - Com 1 só sobrevivente antes da final, a final não acontece e ela vence.
   - Com 0 sobreviventes ("ninguém ganhou"), registrar e repetir a partida.

## Regras da engine
- **Log completo em JSON** (`jogos/logs/partida_<seed>.json`), com eventos numerados `seq`, `jogo`, `rodada` e `tipo`.
  - Cada decisão registra: o prompt resumido, a resposta crua, a fala pública, o pensamento secreto (o espectador vê) e a escolha.
  - Registra também cada sorteio (com o valor secreto), cada eliminação com o motivo e o valor do cofrinho.
- **Toda IA responde em JSON**, com o campo `pensamento` (secreto, curto, 1ª pessoa) e `fala` (pública, curta, pt-BR, máx. ~25 palavras).
  - Escrever em português do Brasil; sem emoji, sem markdown.
  - Usar o cliente unificado (`escape/clientes.py`) com retries.
  - Não imprimir chaves.
- **Seed fixa e orçamento**: teto de US$ 4 por partida. Se estourar, encerra e registra.
- **Modo mock** (respostas aleatórias válidas) para simular e ajustar os números antes de gastar.
- **Memória**: cada IA recebe um resumo do que já aconteceu (quem foi eliminada e como, falas marcantes), para gerar rivalidades e vingança.
