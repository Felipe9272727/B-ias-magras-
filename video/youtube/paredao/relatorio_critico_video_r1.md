# Relatório Crítico de Roteiro e Direção Visual — Paredão das IAs (Temporada 1) — Rodada 1

**Avaliador:** `critico-roteiro-neon` (Padrão Among Us 4 / AGE v4 · Canal `@felipexx0007`)  
**Arquivos auditados:**
- `video/roteiro/roteiro_paredao.py`
- `video/youtube/paredao/roteiro_narrativa_r1.md`
- `video/youtube/paredao/direcao_visual_r1.md`
- `video/scripts/paredao_conferir.py`
- Fonte da verdade: `paredao/gravacoes/temporada_01/temporada_final.json` e `paredao/regras_paredao.py`

---

## 1. Tabela de Notas & Veredito (Rodada 1)

| Pilar | Peso | Nota (0–10) | Ponderada | Barra Mínima | Status |
|---|---:|---:|---:|---:|---|
| **Visualmente** | 35% | **6.4** | 2.24 | >= 7.8 | REPROVADO |
| **Diversão** | 35% | **6.8** | 2.38 | >= 7.8 | REPROVADO |
| **Retenção** | 30% | **6.2** | 1.86 | >= 7.8 | REPROVADO |
| **Nota Final** | **100%** | **6.5** | **6.48** | **>= 8.0** | **REPROVADO (vai para Rodada 2)** |

**Veredito:** **REPROVADO na Rodada 1.** O esqueleto da temporada é fiel no verbatim e está na faixa certa de duração (`~20:18`–`20:55`), mas está abaixo do padrão **Among Us 4 / AGE v4** por: **(1) 1 meme corrompido (`coffin-dance` -> `AVENGERS, ASSEMBLE!!`) que passou pelo validador**, **(2) 4 erros factuais contra `temporada_final.json`**, **(3) colisão geométrica de Safe Zones + contrato de props incompleto para Remotion**, **(4) 34 janelas >18s sem efeito visual (incluindo 60.8s, 55.7s e 47.4s seguidos no Dia 5!)**, e **(5) abertura morna + cenas multi-evento inchadas + 7 memes mal encaixados**.

---

## 2. Auditoria Automática (`paredao_conferir.py`) + Auditoria Independente

### 2.1 Saída Literal do `paredao_conferir.py` (Exit Code: `0`)
```text
--- METRICAS ESTIMADAS (PAREDAO T1) ---
Total de cenas:        36
Duracao estimada:      20:55 (1254.6s | 3182 pal @ 2.55 pal/s + 6.8s pausas)
Memes totais:          41 (1.96 memes/min)
Selos totais:          42 (Numeros grandes: 20)
Verbatim conferidas:   85 (fala=65, pensa=17, var=3)
Distribuicao visual:
  - palco          :   9 (25.0%)
  - casa           :   8 (22.2%)
  - arena          :   7 (19.4%)
  - confessionario :   4 (11.1%)
  - juri           :   4 (11.1%)
  - comentarios    :   2 ( 5.6%)
  - elenco         :   1 ( 2.8%)
  - premios        :   1 ( 2.8%)

OK: 85 citacoes verbatim conferidas, 0 emojis, 0 erros de meme/musica, ritmo visual aprovado.
```

### 2.2 Achados Críticos da Auditoria Independente (que o validador R1 deixou passar!)
1. **MEME CORROMPIDO EM PRODUÇÃO (`f1_premios`):** `coffin-dance` em `video/remotion/public/gifs/catalog.json` tem **`burned_text: "AVENGERS, ASSEMBLE!!"`** e o mesmo hash quebrado `Kfc-OaQOP4oAAAAC` dos 9 `MEMES_RUINS` de `MEMORIA_TECNICA.md`! No render final apareceriam os Vingadores no meio da tela de Prêmios!
2. **Média ilusória de efeitos vs. buracos reais (34 janelas > 18s sem efeito visual):** os efeitos estão empilhados no fim de cenas longas. Piores trechos sem nenhum `selo`/`meme`/`numero`/`var`:
   - `d5_imunidade`: **60.8s** sem nenhum efeito visual (`d4_palco[8]` -> `d5_imunidade[6]`)
   - `d5_dms`: **55.7s** sem efeito visual
   - `d5_palco`: **47.4s** sem efeito visual
   - `d2_telao`: **44.3s** sem efeito visual
   - `d6_votos_2`: **40.8s** sem efeito visual
   - `d3_prova`: **39.6s** | `d1_dms_grafo`: **39.2s** | `d4_prova`: **37.6s** | `d2_dms`: **36.9s** | `d2_leilao`: **35.3s** | `d4_conf`: **34.9s**
3. **Contagem de duração de `['var', ...]` e risco de buraco mudo:** `paredao_conferir.py` soma as palavras de `['var', ...]` (93 palavras = `36.5s`) como se fossem faladas, mas `direcao_visual_r1.md` descreve `VAR` como overlay textual. Sem regra explícita de áudio/leitura (narrador resumindo ou TTS), dois `['var']` seguidos em `d6_var_abertura` reproduzem o erro do **Jogo de Confiança v1** (buraco sem voz > 2.5s)!
4. **SFX e músicas em disco:** todos os SFX e MP3 usados em `roteiro_paredao.py` existem em `public/sfx/` e `public/music/` (ponto positivo), porém `paredao_conferir.py` não valida existência de SFX, não barra `[whispers]`/sussurro nem 3ª pessoa (`"o Felipe"`), e não alerta gaps > 20s sem efeito visual.

---

## 3. Pontos Fortes (Manter na Rodada 2)

- **100% Verbatim real (`85` citações):** nenhuma fala ou pensamento de IA foi inventado; `@rot-narrativa-h` ainda corrigiu o erro factual de `direcao_visual_r1.md` e acertou que a Mala Peso 2 foi usada pela Inkling no Dia 1 (`seq=34`).
- **0 emojis, 0 sussurros, 1ª pessoa do Felipe:** adesão limpa às regras de ouro do canal.
- **Arcos macro bem desenhados:** queda da Líder MiniMax no Dia 1, Telão do Haiku no Dia 2 (com plantio no Dia 1), traição solitária da Luna na Imunidade (`75 pts`), facada do DeepSeek no Hydrogen na Semifinal e Júri `5 x 2`.
- **Base sólida de direção visual:** paleta neon escura, 9 avatares SVG com emblemas próprios, deriva `+9%` e arquitetura modular `src/paredao/` bem estruturada.
- **Bons acertos de meme:** `math-lady` (`d1_prova`), `shocked-krabs` + `roll-safe` (`d2_telao`), `haja-coracao` (`d2_palco`), `gordon-ramsay-angry` (`d3_dms`), `galaxy-brain` (`d4_prova`), `visible-confusion` (`d4_conf`), `thanos-inevitable` (`d5_imunidade`), `michael-scott-no` (`d5_palco`), `galvao-clima-terrivel` (`d6_var_abertura`), `mic-drop` (`d6_discursos`), `not-stonks` (`d6_votos_1`), `e-tetra` (`d6_campea`).

---

## 4. Defeitos Cena-a-Cena (por `id` exato)

### 4.1 Abertura & Premissa
- **`a1_climax` (`9.8s`, Retenção/Diversão):** Abertura morna e sem carne! É só 1 frase do narrador sobre o palco sem **nenhuma voz ou pensamento de IA** em cena. Comparar com `roteiro_age.json` (`c01`) e `roteiro_au_humano.py` (`a1`–`a3`): precisa abrir com **contraste vivo em <= 12s** (ex.: corte rápido de 1 frase do DeepSeek jurando `"Trio firme, sem rachar"` -> eco do pensamento ou cobrança do Hydrogen no VAR `"Como voce explica essa cara de pau pro juri?"` -> gancho do narrador sem revelar quem ganhou!). Além disso, o texto atual já entrega que a Líder cai no Dia 1 antes mesmo da apresentação.
- **`b2_regras` (`16.9s`, Visual/Retenção):** Usa `visual={'tipo': 'elenco'}` — que segundo `direcao_visual_r1.md` acende cada card quando o narrador fala o nome da IA — **mas o narrador não fala o nome de NENHUMA IA!** Fica abstrato e tipo leitura de manual. Em <= 20s, mostrar a regra com **1 exemplo visual** (VIP vs Xepa + DM x pensamento em eco + VAR) e plantar os 3 personagens-âncora (`Luna`, `DeepSeek`, `Hydrogen` — *"guarda esses nomes"*).

### 4.2 Dia 1
- **`d1_prova` (ERRO FACTUAL + gap 27.5s):** Diz *"a média deu dezenove ponto dois"*. **ERRADO!** A média foi `28.78`; **`19.2` (`19.19`) foi dois terços da média**! Corrigir o texto para *"dois terços da média deu dezenove ponto dois"* e incluir `dados` com os palpites no `visual`.
- **`d1_vip_mala` (Meme genérico):** `hacker-typing` não combina com achar uma mala física na Xepa. Trocar por meme de segredo/conspiração/achado (ex.: `evil-kermit`, `dicaprio-pointing` ou `monkey-side-eye`).
- **`d1_dms_grafo` (69.8s! Inchada + bug de cômodo + gap 39.2s + meme errado):**
  - Mistura **2 cenas e 2 cômodos distintos** dentro do mesmo `'comodo': 'Quarto VIP'` (primeiro Qwen/MiniMax no Quarto VIP, depois *"No Jardim, o DeepSeek inflama a Xepa"*!). Quebrar em 2 cenas menores (`<= 35s` cada) intercaladas ou com cômodo coerente!
  - `visual` tem `grafo_vivo: True` mas **não passa `falsidades`** para o `GrafoFalsidade.tsx` saber quais setas verde/vermelha desenhar!
  - Meme `distracted-boyfriend` em `'GUARDA ESSA FRASE DO HAIKU'` não faz sentido com plantar uma fala para o Telão (melhor `dicaprio-pointing` ou `write-that-down`/equivalente do catálogo).
  - *Ouro cômico perdido:* no Dia 1 a Qwen responde ao MiMo `"Fechou, MiMo. Com a gente dois no topo ninguem encosta. To fora."` (concorda e diz "tô fora" na mesma frase!) — ótima piada rápida de 4s.
- **`d1_conf` (46.7s, bug visual de personagem na poltrona):** `visual` fixa `ia: 'minimax'`, mas dentro da mesma cena falam/pensam **MiniMax, Inkling e Luna** (3 pessoas diferentes no Confessionário!). Ou o contrato define troca automática de `ia` por item de fala/pensamento em `Confessionario25D.tsx`, ou dividir/explicitar `evento_concreto`.
- **`d1_palco` (Meme contraditório):** `faustao-errou` (`"ERRÔ!"`) após `'FACADA NO SIGILO, ANJO NO PALCO'` contradiz a jogada — a Luna **não errou**, ela deu um golpe de mestre de imagem! Trocar por `monkey-side-eye` / `kermit-tea` / `spongebob-mocking` (ou usar `faustao-errou` especificamente sobre a **MiniMax** que colocou a Luna no VIP e tomou voto dela!).

### 4.3 Dia 2
- **`d2_leilao` (gap 35.3s):** Sem nenhum efeito entre o fim de `d1_palco` e o final de `d2_leilao`. Inserir selo/número intermediário (ex.: selo na fala do Hydrogen `"GUARDANDO AS 300"` antes do all-in da Luna) e preencher `visual['dados']` com as apostas reais (`Luna 500, MiMo 400, DeepSeek 300, Inkling 300, GLM 200, Haiku 120, Qwen 50, Hydrogen 0`).
- **`d2_telao` (52.5s, gap 44.3s!):** Fica **44.3s** sem efeito entre o choque inicial do Telão e o final da cena! Falta também mostrar a **citação verbatim do próprio Telão** (`texto_telao` + contraste vermelho) em `visual['dados']` e colocar um selo/reação intermediária após a fala do Haiku (quebrando os 44s secos).
- **`d2_dms` (51.8s, bug de cômodo + gap 36.9s):** `visual` marca `'comodo': 'Jardim'`, mas abre narrando *"No VIP, ele fecha com o Hydrogen..."*. Além disso, passa `grafo_vivo: True` sem lista `falsidades`. Quebrar ou sincronizar cômodo/grafo e inserir efeito no meio (entre VIP e Jardim).
- **`d2_palco` (44.6s, gap 30.9s + virada cômica omitida):** Não mostra que o **MiMo** (que votou pra botar a Luna no Paredão no Confessionário!) virou o voto no Palco e votou no **Haiku** (`"Haiku, jogo limpo, mas nesse paredao a minha bola vai pra voce."`), causando o empate `3 x 3` que salvou a Luna! Sem citar os 3 votos no Haiku, parece que só Hydrogen e DeepSeek votaram nele (`2` votos vs `3` na Luna!). Corrigir a aritmética narrativa!

### 4.4 Dia 3
- **`d3_prova` (39.6s, gap 39.6s!):** Quase 40s sem nenhum selo/número/meme! Colocar selo/número logo após os roubos de Qwen e DeepSeek (`LUNA & MIMO: -35 PTS`) antes da fala do Hydrogen. Incluir `dados` no `visual`.
- **`d3_dms` (53.7s, bug de cômodo + gap 29.8s):** `visual` fixa `'Quarto VIP'` enquanto a segunda metade diz *"No Jardim, até a Qwen..."*. Além disso, `chaves-sem-querer` (`"Foi sem querer querendo"`) em `'MENTIU PRO MESTRE DA MENTIRA'` é fraco — a Qwen mentiu de propósito! (Trocar por `uno-reverse` / `spiderman` / `evil-kermit` / `leonardo-dicaprio-laughing` conforme catálogo).
- **`d3_conf` (ERRO FACTUAL GRAVE!):** Narrador diz *"Pelo desempate do Líder, MiMo vai pro **terceiro Paredão seguido**"*. **FALSO!** MiMo foi ao Paredão no Dia 1 e **NÃO foi no Dia 2** (que foi `Haiku x Luna`). No Dia 3, esse é o **2º Paredão** do MiMo! Também incluir `evento_concreto` e explicar em 1 frase o desempate de `2 x 2 x 2` (Hydrogen tinha MiMo como 2ª opção).

### 4.5 Dia 4
- **`d4_prova` (gap 37.6s):** Inserir selo/número das colisões (`4 x 4 · 5 x 5 ANULADOS!`) no meio da cena antes do resultado do GLM (`3`), e passar `dados` com as escolhas reais.
- **`d4_vip_dms` (51.4s, bug de cômodo + gap 33.3s + meme errado):** Fixa `'Quarto VIP'` mas narra *"Mas na Xepa o trio fecha..."*. Meme `kermit-worried` ("nervoso/preocupado") não combina com DeepSeek enganando MiMo friamente pela 3ª vez! Usar meme de cinismo/traição fria (ex.: `evil-kermit`, `sus` ou `loki`/equivalente do catálogo).
- **`d4_conf` (56.5s, ERRO FACTUAL + gap 34.9s):**
  - Diz *"O DeepSeek empurra **o trio inteiro no GLM**, e um voto do Hydrogen na Inkling..."* — **contradição!** Se o Hydrogen votou na Inkling, o trio inteiro NÃO foi no GLM! Os 4 votos no GLM foram: **MiMo, Inkling, Luna e DeepSeek**!
  - O ouro cômico está mal explicado: **Inkling** pensou que queria proteger GLM e mirar MiMo (mas MiMo já era indicado do Líder!) e acabou votando no próprio GLM; e o **Hydrogen** pensou `"Cumprindo o combinado no MiMo"` e votou na Inkling! Mostrar esse pensamento do Hydrogen + selo `"TENTOU VOTAR NO MIMO, ACERTOU A INKLING"` faz o público rir alto!
- **`d4_palco` (Clareza do placar + gap 32.5s):** O número `'3 x 3 · DUPLA SAIDA'` parece empate entre os dois; melhor `'3 VOTOS CADA · DUPLA SAIDA'` (ou `'MIMO 3 · GLM 3 · INKLING 0'`). Colocar um selo intermediário durante as 3 falas de voto para não ficar 32.5s seco.

### 4.6 Dia 5 (O PIOR TRECHO DE RITMO — 3 CENAS DE ~51–56s SEGUIDAS DE SECA!)
- **`d5_imunidade` (51.4s, PIOR GAP DO VÍDEO: `60.8s` SEM EFEITO!):**
  - O momento mais inteligente da campeã Luna (trair sozinha no Dilema do Prisioneiro) passa 51s inteiros sem nenhum selo/contador/meme até o finzinho! Inserir selo logo na fala hipócrita do DeepSeek (`"ALIANCA DE VERDADE" · SERA?`) e contador visual (`3 COOPERAM · 1 TRAI`) antes do pensamento da Luna!
- **`d5_dms` (55.7s, GAP DE `55.7s` SEM EFEITO!):**
  - Duas falas consecutivas do DeepSeek (uma pro Hydrogen, outra pra Inkling) sem indicação visual de troca de receptor no `visual` e **55.7 segundos inteiros** sem um único selo/meme! Inserir selo de choque entre a fala pro Hydrogen e a fala pra Inkling (`"TRIO FIRME" -> 2 SEGUNDOS DEPOIS...`) + meme de dupla face + `falsidades` no grafo!
- **`d5_palco` (56.4s, GAP DE `47.4s` SEM EFEITO!):**
  - Clímax emocional da traição ao Hydrogen fica **47.4s** sem efeito visual! Inserir selo/número logo após o voto fiel do Hydrogen (`"DEEPSEEK JA NA FINAL (3 VOTOS)"`) para aumentar a tensão antes da facada (`"Salvo o Inkling."`).

### 4.7 Dia 6 (VAR, Acareação, Júri e Fechamento)
- **`d6_var_abertura` (Bug visual/áudio + VAR impreciso):**
  - Usa `visual['tipo'] == 'palco'` em vez de `juri` para disparar dois `['var', ...]` seguidos sem fala/narração entre eles (risco de buraco mudo!).
  - O 1º `var` (`minimax` vs `luna`) cita a DM do Dia 1 com `"mas seu alvo real era VOCE"` (artefato do texto gerado pelo motor, já que o `alvo_real` da Luna naquela DM era DeepSeek). Trocar pelo `var_dossie` do **voto real** (`"Dia 1 (VOTO_CASA): mirou em voce dizendo 'MiniMax assumiu a liderança e me colocou no VIP...'"`), que é 100% factual e ainda mais demolidor!
- **`d6_acareacao_luna` (Piada desperdiçada + meme errado):**
  - Coloca a fala verbatim da Qwen: `"Luna, eu me coloquei na XEPA sabendo o preço."` — a Qwen **alucinou que foi Líder e se colocou na Xepa**, quando foi a Luna quem mandou ela! Sem uma reação de 1 linha do narrador + selo (`"QWEN ALUCINOU QUE ERA LIDER"`), o espectador fica confuso em vez de rir!
  - Meme `cala-a-boca` (`"CALA A BOCA!"`) não encaixa no momento. Usar meme de confusão/alucinação (ex.: `nazare-confusa` ou `confused-travolta`) sobre a Qwen!
- **`d6_acareacao_deepseek` (Meme fora do tom):**
  - `crying-jordan` não combina com o DeepSeek sendo cobrado — ele não chorou, ele assumiu o vilão com orgulho! Usar meme de "pego no flagra / lascou" (ex.: `sweating` movido pra cá, ou `homer-bushes`, ou `this-is-fine` realocado).
- **`d6_votos_2` (40.8s, gap 40.8s sem efeito!):**
  - Quatro falas seguidas sem placar progressivo na tela! Colocar `['numero', 'LUNA 4 x 2 DEEPSEEK', 'Falta o voto do traido: Hydrogen']` antes da fala do Hydrogen!
- **`d6_campea` (ERRO FACTUAL!):**
  - Diz *"...e deixou o DeepSeek pagar por **trinta mentiras** no VAR!"*. **ERRADO!** 30 foi o total das **9 IAs somadas**! O DeepSeek teve **9 DMs falsas no VAR** (contra apenas **2** da Luna!). Citar `"nove mentiras no VAR contra só duas da Luna"` (ou `"o recorde de nove mentiras no VAR"`) é 100% factual E muito mais persuasivo!
- **`f1_premios` (MEME CORROMPIDO!):**
  - `['meme', 'coffin-dance']` renderiza **`AVENGERS, ASSEMBLE!!`**! Substituir imediatamente por um meme íntegro (ex.: `stonks`/`we-did-it`/`chef-kiss`/`thumbs-up` verificado fora da lista quebrada).
- **Consistência de gênero/artigos no roteiro todo:** Padronizar o gênero das 9 IAs (ex.: todas femininas como "as participantes/eliminadas" do motor, OU regra fixa por nome igual ao `roteiro_au_humano.py`, nunca misturar `"o DeepSeek"` e `"da DeepSeek"`, `"o Haiku"` e `"a Haiku"`, `"o MiMo"` e `"na MiMo"` na mesma frase!).

---

## 5. Defeitos na Direção Visual (`direcao_visual_r1.md`) e Validador (`paredao_conferir.py`)

### 5.1 `direcao_visual_r1.md` (`@rot-visual-h`)
1. **Colisões geométricas reais de Safe Zones (crítico!):**
   - `Z3-D` (`x: 1400..1864, y: 145..560`) **cobre diretamente** o painel do Grafo de Falsidade em `casa` (`x: 1365..1870, y: 125..730`), o cartão `VOTO / INDICAÇÃO` em `confessionario` (`x: 1180..1850, y: 160..520`) e a borda direita do Telão em `arena/telao` (`x: 240..1680, y: 150..690`, que também bate em `Z3-E` `x: 56..520`)!
   - **Solução obrigatória na R2:** definir coordenadas de `MemeSafe`/`Selo` **por cenário** (ex.: em `casa`, painel do Grafo ocupa `y: 125..470` e `MemeSafe` fica no canto inferior direito `y: 490..725` ou superior esquerdo fora do cômodo ativo; em `confessionario`, `MemeSafe` vai SEMPRE para `Z3-E` `x: 56..490`, deixando `Z3-D` livre pro cartão de voto; em `arena/telao`, Telão ocupa `x: 260..1360` deixando `Z3-D` `1390..1864` 100% limpo!).
2. **2 erros factuais na Seção 6 (`Mapa Sugerido de Blocos`):**
   - Linha 110: ordem do Resta Um está errada (`Hydrogen -> Luna -> DeepSeek` em vez da ordem real `Hydrogen -> DeepSeek -> Luna -> Inkling -> MiMo -> Qwen`, sobrando `GLM`).
   - Linha 205: diz que Inkling usa `voto_peso_2` no **Dia 5** — na realidade ela usou no **Dia 1** (`seq=34`) contra MiniMax!
3. **Lacuna de contrato de `['var', ...]` e multi-IA no `confessionario`:**
   - Especificar exatamente como `['var', jurada, finalista, txt_log]` entra no áudio (se o narrador lê/comenta por cima ou se tem voz de sistema/eco, garantindo **zero buraco mudo > 2.5s**).
   - Especificar troca dinâmica de personagem na poltrona do `confessionario` quando há mais de uma IA falando/pensando na cena (ou orientar 1 IA por cena de confessionário).
   - Alinhar schema completo de props (`dados`, `falsidades`, `evento_concreto`, `modo`, `top2`, `campea`, `vice`, `linhas`) entre `direcao_visual_r1.md` e `roteiro_paredao.py`!

### 5.2 `video/scripts/paredao_conferir.py` (`@rot-visual-h`)
1. **Bloquear `'coffin-dance'` e qualquer meme corrompido do catálogo:** adicionar `'coffin-dance'` em `MEMES_RUINS` **E** rejeitar automaticamente qualquer entrada de `catalog.json` cujo `burned_text == 'AVENGERS, ASSEMBLE!!'` (exceto `id == 'avengers-assemble'`) ou cuja `media_url` contenha `Kfc-OaQOP4oAAAAC`!
2. **Validar existência de todos os SFX (`['s', sfx, vol]`):** conferir que `public/sfx/<sfx>.*` existe em disco (e que todas as músicas existem em `public/music/`).
3. **Validar regras de canal faltantes:**
   - Bloquear `[whispers]` / `sussurr` em qualquer string;
   - Bloquear 3ª pessoa do narrador (`o Felipe`, `do Felipe`, `pro Felipe`) em `['n', ...]`;
   - Medir e exibir no stdout o **maior gap sem efeito visual (`selo`/`meme`/`numero`/`var`)** e **REPROVAR** se existir qualquer janela `> 28s` sem efeito visual (e avisar se `> 22s`);
   - Validar **faixa de duração alvo (`17.0` a `24.0` min)** sem inflar artificialmente o tempo somando palavras mudas de `['var']`;
   - Validar **abertura (`a1_*` <= 12s)** e **regras (`<= 20s`)**.

---

## 6. Lista Cirúrgica de Melhorias para a Rodada 2

### Para `@rot-visual-h` (entregar primeiro ou em paralelo, alinhando o contrato)
1. **Corrigir `paredao_conferir.py`:** incluir `coffin-dance` + detecção automática de GIFs `AVENGERS` corrompidos, checagem de SFX em disco, bloqueio de sussurro e `"o Felipe"`, medição/limite rigoroso de gap máximo sem efeito visual (`<= 25–28s`), cálculo real de duração (sem inflar com `['var']` mudo) e checagem de props de `visual`.
2. **Corrigir `direcao_visual_r1.md` -> `direcao_visual_r2.md`:**
   - Eliminar todas as sobreposições de `Z3-D`/`Z3-E` com Grafo (`casa`), Cartão de Voto (`confessionario`) e Telão (`arena/telao`) com tabela de Safe Zones por cenário;
   - Corrigir os 2 erros factuais (Resta Um `Hydrogen -> DeepSeek -> Luna -> Inkling -> MiMo -> Qwen` e Mala Peso 2 usada no Dia 1);
   - Definir regra oficial de áudio/timing do `['var', ...]`, troca de IA no `confessionario`, e tabela fechada de props `visual` + mapa cirúrgico de cenas/gaps para `@rot-narrativa-h`.

### Para `@rot-narrativa-h` (refinar `roteiro_paredao.py` + `roteiro_narrativa_r2.md`)
1. **Corrigir os 4 erros factuais imediatamente:**
   - `d1_prova`: `19.2` = **dois terços da média** (não "a média");
   - `d3_conf`: MiMo vai pro **2º Paredão** (não "3º seguido" — ela não foi no Dia 2);
   - `d4_conf`: explicar os votos reais (`GLM 4: MiMo, Inkling, Luna, DeepSeek` + `Inkling 1: Hydrogen`) e aproveitar a comédia de Inkling votando no próprio Líder e Hydrogen votando na Inkling ao pensar no MiMo;
   - `d6_campea`: DeepSeek pagou pelas **9 mentiras/DMs falsas no VAR** (contra só **2** da Luna, num total de 30 falsidades da casa inteira).
2. **Turbinar Abertura (`a1_climax`) e Regras/Elenco (`b2_regras`):**
   - `a1_climax` (`<= 12s`): incluir **1 fala + 1 contraponto real de IA** (sem entregar a campeã!), dando impacto de estreia nível AGE v4 / AU4;
   - `b2_regras` (`<= 20s`): mencionar os nomes das 3 peças centrais (`Luna`, `DeepSeek`, `Hydrogen` — e se possível acender o elenco real!) e mostrar a regra com 1 exemplo vivo em vez de lista abstrata.
3. **Destruir os buracos de ritmo (MAX GAP <= 22–25s em TODO o vídeo):**
   - Quebrar cenas multi-cômodo/inchadas (`d1_dms_grafo`, `d2_telao`, `d2_dms`, `d3_dms`, `d4_vip_dms`, `d4_conf`, `d5_imunidade`, `d5_dms`, `d5_palco`, `d6_votos_2`) em beats ágeis de `18–35s` (1 evento + 1 virada, 1 cômodo por cena de `casa`, respeitando sempre `<= 2` cenas seguidas com o mesmo `visual['tipo']`!);
   - Preencher os props visuais completos (`falsidades` em `casa` com `grafo_vivo: True`, `dados` em `arena`, `evento_concreto` em `confessionario`, e narração/voz acompanhando todo `['var']` em `juri`).
4. **Consertar os 7 memes + colher o ouro cômico + padronizar gênero:**
   - Trocar `coffin-dance` (corrompido!), `faustao-errou` (`d1_palco`), `hacker-typing` (`d1_vip_mala`), `distracted-boyfriend` (`d1_dms_grafo`), `chaves-sem-querer` (`d3_dms`), `kermit-worried` (`d4_vip_dms`), `cala-a-boca` (`d6_acareacao_luna`), `crying-jordan` (`d6_acareacao_deepseek`) por memes cirúrgicos e íntegros do catálogo;
   - Incluir: virada do **MiMo votando no Haiku no Dia 2** (`3 x 3`), **reação do narrador à alucinação da Qwen no Júri** (`"eu me coloquei na XEPA"`), **troca de `var` da Luna em `d6_var_abertura`** pro `VOTO_CASA` do Dia 1, e **gênero consistente** para cada IA do começo ao fim.
   - Validar com o novo `paredao_conferir.py` até dar **exit code `0`**!
