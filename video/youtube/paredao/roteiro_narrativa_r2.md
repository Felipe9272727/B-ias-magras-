# Roteiro & Narrativa — Paredão das IAs (Temporada 1) — Rodada 2

**Projeto:** Paredão das IAs (Temporada 1) · Canal `@felipexx0007`  
**Responsável:** `rot-narrativa-h` (Roteirista-chefe)  
**Arquivo canônico:** `video/roteiro/roteiro_paredao.py`  
**Direção visual alinhada:** `video/youtube/paredao/direcao_visual_r2.md`  
**Validador:** `video/scripts/paredao_conferir.py` (R2)

---

## 1. Resposta Cirúrgica às Críticas da Rodada 1 (`relatorio_critico_video_r1.md`)

1. **Meme corrompido removido:** `coffin-dance` (que baixava `AVENGERS, ASSEMBLE!!` / `Kfc-OaQOP4oAAAAC`) foi substituído em `f1_premios` por `success-kid` (íntegro e validado em `gifs/catalog.json`).
2. **Todos os 4 erros factuais corrigidos contra `temporada_final.json`:**
   - `d1_prova`: corrigido para *"dois terços da média deu dezenove ponto dois"* (`19.19`, não "a média").
   - `d3_conf`: corrigido para **2º Paredão** do MiMo (`"ele vai pro seu segundo Paredão!"`, não "3º seguido", pois MiMo não foi ao Paredão no Dia 2).
   - `d4_conf_casa`: corrigida a aritmética exata (`GLM` levou 4 votos de `MiMo, Inkling, Luna, DeepSeek`; `Inkling` levou 1 voto solitário de `Hydrogen`), colhendo a comédia dos dois erros: Inkling votou na própria dupla/Líder e Hydrogen votou na Inkling pensando no MiMo (`PENSOU NO MIMO, VOTOU NA INKLING`).
   - `d6_campea` e `f1_premios`: corrigido para o **recorde de 9 mentiras/DMs falsas da DeepSeek no VAR** contra apenas **2 da Luna** (num total de `30` falsidades da casa inteira).
3. **Seca de ritmo destruída (34 gaps >18s -> maior gap `22.0s`, ZERO >22s, ZERO >28s):**
   - Cenas inchadas/multi-cômodo quebradas em **43 cenas** ágeis (`~20–35s`), com **estritamente 1 cômodo por cena de `casa`** e intercalação limpa (`d1_dms_vip` -> `d1_conf_lider` -> `d1_dms_jardim` -> `d1_conf_casa`; `d2_dms_vip` -> `d2_conf` -> `d2_dms_jardim`; `d3_dms_vip` -> `d3_conf` -> `d3_dms_jardim`; `d5_dms_sala` -> `d5_dms_jardim`; `d6_var_abertura` em `arena/telao` -> `juri` -> `juri` -> `palco`).
   - Dia 5 inteiro recheado com beats no meio das cenas (`ALIANCA DE VERDADE... SERA?`, `3 COOPERAM · 1 TRAI`, `TRIO FIRME... 2 SEGUNDOS DEPOIS`, `DEEPSEEK NA FINAL (3 VOTOS)`, `FACADA AO VIVO NO PALCO`).
4. **Abertura, Regras, Ouro Cômico & Memes:**
   - `a1_climax` (`9.8s` <= `12s`): abre no cenário `juri` com contraste vivo real (`DeepSeek: "Trio firme, sem rachar."` -> cartão `['var']` do Hydrogen -> `Hydrogen: "Como voce explica essa cara de pau pro juri?"` + `dramatic-chipmunk`) sem entregar a campeã.
   - `b2_regras` (`14.9s` <= `20s`): cita explicitamente **Luna, DeepSeek e Hydrogen** (`destaques` acesos no `elenco`) e resume a regra em exemplo concreto.
   - Ouro cômico colhido: bug diplomático da Qwen (`"Fechou, MiMo... To fora."` em `d1_dms_vip`), MiMo virando o voto no Palco pro Haiku (`3 x 3` em `d2_palco`), confusão Inkling/Hydrogen (`d4_conf_casa`), e reação à alucinação da Qwen no Júri (`"QWEN ALUCINOU QUE ERA LIDER"` em `d6_acareacao_luna`).
   - Os 8 memes fracos/desencaixados substituídos (`dicaprio-pointing`, `monkey-side-eye`, `spiderman-pointing`, `faustao-errou` na MiniMax, `free-real-estate`, `ronaldinho-gaucho`, `nazare-confusa`, `homer-bushes`, `success-kid`).
   - Padronização estrita de gênero em todas as narrações (`a Luna, a DeepSeek, a Inkling, a Qwen, a MiniMax`; `o Hydrogen, o GLM, o MiMo, o Haiku`) e narração acompanhando todos os blocos `['var']` (zero buraco mudo).
5. **Props visuais completos:** preenchidos `falsidades` em toda `casa` com `grafo_vivo: True`, `dados` em toda `arena`, `troca_ia: True` + `evento_concreto` em `confessionario`, `placar_final`/`var_ativo` em `juri`, e `linhas` em `premios`.

---

## 2. Métricas Validadas (`paredao_conferir.py` R2 — Exit Code `0`)

- **Total de cenas:** `43`
- **Duração estimada:** `21:50` (`1310.1s` | `3325` palavras faladas a `2.55 pal/s` + `6.2s` pausas) — dentro de `17.0–24.0 min`
- **Abertura / Regras:** `a1 = 9.8s` (`<= 12s`) | `b2 = 14.9s` (`<= 20s`)
- **Memes totais:** `45` únicos (`2.06 memes/min`), `0` repetidos, `0` `MEMES_RUINS`/corrompidos
- **Selos e Números:** `79` selos + `27` números grandes + `4` `var`
- **Maior gap sem efeito visual:** `22.0s` (`0` gaps `> 22s`, `0` gaps `> 28s` — **0 erros, 0 avisos**)
- **Citações verbatim conferidas:** `90` (`fala=69, pensa=17, var=4`)
- **Distribuição visual:** `casa`: `13` (`30.2%`), `arena`: `8` (`18.6%`), `palco`: `7` (`16.3%`), `confessionario`: `6` (`14.0%`), `juri`: `5` (`11.6%`), `comentarios`: `2` (`4.7%`), `elenco`: `1` (`2.3%`), `premios`: `1` (`2.3%`) — nunca > 2 cenas seguidas com o mesmo `visual['tipo']`.

---

## 3. Mapa de Cenas da Rodada 2

| Bloco | Cenas | Sequência Visual (`tipo`) |
|---|---|---|
| **0–1. Clímax & Regras** | `a1_climax`, `b1_comentarios`, `b2_regras` | `juri` -> `comentarios` -> `elenco` |
| **2. Dia 1 (Líder cai)** | `d1_prova`, `d1_vip_mala`, `d1_dms_vip`, `d1_conf_lider`, `d1_dms_jardim`, `d1_conf_casa`, `d1_palco` | `arena` -> `casa` -> `casa` -> `confessionario` -> `casa` -> `confessionario` -> `palco` |
| **3. Dia 2 (Telão & 3x3)** | `d2_leilao`, `d2_vip`, `d2_telao`, `d2_dms_vip`, `d2_conf`, `d2_dms_jardim`, `d2_palco` | `arena` -> `casa` -> `arena` -> `casa` -> `confessionario` -> `casa` -> `palco` |
| **4. Dia 3 (Resta Um)** | `d3_prova`, `d3_vip`, `d3_resta_um`, `d3_dms_vip`, `d3_conf`, `d3_dms_jardim`, `d3_palco` | `arena` -> `casa` -> `arena` -> `casa` -> `confessionario` -> `casa` -> `palco` |
| **5. Dia 4 (Paredão Duplo)** | `d4_prova`, `d4_vip`, `d4_conf_lider`, `d4_xepa_dms`, `d4_conf_casa`, `d4_palco` | `arena` -> `casa` -> `confessionario` -> `casa` -> `confessionario` -> `palco` |
| **6. Dia 5 (Semifinal)** | `d5_imunidade`, `d5_dms_sala`, `d5_dms_jardim`, `d5_palco` | `arena` -> `casa` -> `casa` -> `palco` |
| **7. Dia 6 (VAR, Júri & Fecho)** | `d6_var_abertura`, `d6_acareacao_luna`, `d6_acareacao_deepseek`, `d6_discursos`, `d6_votos_1`, `d6_votos_2`, `d6_campea`, `f1_premios`, `f2_pergunta` | `arena` -> `juri` -> `juri` -> `palco` -> `juri` -> `juri` -> `palco` -> `premios` -> `comentarios` |
