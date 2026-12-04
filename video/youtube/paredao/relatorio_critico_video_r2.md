# Relatório Crítico de Roteiro e Direção Visual — Paredão das IAs (Temporada 1) — Rodada 2

**Avaliador:** `critico-roteiro-neon` (Padrão Among Us 4 / AGE v4 · Canal `@felipexx0007`)  
**Arquivos auditados:**
- `video/roteiro/roteiro_paredao.py` (R2)
- `video/youtube/paredao/roteiro_narrativa_r2.md`
- `video/youtube/paredao/direcao_visual_r2.md`
- `video/scripts/paredao_conferir.py` (R2)

---

## 1. Tabela de Notas & Veredito (Rodada 2)

| Pilar | Peso | Nota (0–10) | Ponderada | Barra Mínima | Status |
|---|---:|---:|---:|---:|---|
| **Visualmente** | 35% | **8.4** | 2.94 | >= 7.8 | APROVADO |
| **Diversão** | 35% | **8.2** | 2.87 | >= 7.8 | APROVADO |
| **Retenção** | 30% | **7.6** | 2.28 | >= 7.8 | **ABAIXO DA BARRA (-0.2)** |
| **Nota Final** | **100%** | **8.1** | **8.09** | **>= 8.0 (e todos >= 7.8)** | **REPROVADO POR PILAR (vai para Rodada 3 rápida)** |

**Veredito:** **QUASE LÁ — REPROVADO apenas pelo pilar `Retenção` (`7.6 < 7.8`)!** A evolução da R1 (`6.5`) para a R2 (`8.1`) foi gigantesca: **Visualmente** e **Diversão** já atingiram nível **Among Us 4 / AGE v4**, o validador `paredao_conferir.py` R2 está excelente (exit `0`, `0` erros, `0` avisos), o maior gap despencou de `60.8s` para `22.0s` e a abertura `a1_climax` ficou arrepiante. Falta **1 ajuste cirúrgico de cronologia e continuidade nos Dias 2, 3 e 4** (que ainda quebram causa e efeito sem necessidade!) + 3 polimentos rápidos para bater **>= 8.6** com folga na Rodada 3.

---

## 2. Auditoria Automática (`paredao_conferir.py` R2)

```text
--- METRICAS ESTIMADAS (PAREDAO T1 - R2) ---
Total de cenas:        43
Duracao estimada:      21:50 (1310.1s | 3325 pal faladas @ 2.55 pal/s + 6.2s pausas)
Abertura / Regras:     a1=9.8s (<=12s) | b2=14.9s (<=20s)
Memes totais:          45 (2.06 memes/min)
Selos totais:          79 (Numeros grandes: 27)
Maior gap sem efeito:  22.0s (d2_conf[7]:numero -> d2_dms_jardim[3]:selo) | >22s: 0 | >18s: 20
Verbatim conferidas:   90 (fala=69, pensa=17, var=4)
Distribuicao visual:
  - casa           :  13 (30.2%)
  - arena          :   8 (18.6%)
  - palco          :   7 (16.3%)
  - confessionario :   6 (14.0%)
  - juri           :   5 (11.6%)
  - comentarios    :   2 ( 4.7%)
  - elenco         :   1 ( 2.3%)
  - premios        :   1 ( 2.3%)

OK: 90 citacoes verbatim conferidas, 0 emojis, 0 erros de meme/musica/sfx, maior gap=22.0s, ritmo visual aprovado.
```

**Auditoria independente complementar (R2):**
- `coffin-dance` removido e bloqueado junto com detecção automática de `AVENGERS, ASSEMBLE` / `Kfc-OaQOP4oAAAAC`.
- `17/17` tuplas `falsidades` em `casa` (`grafo_vivo=True`) conferem exatamente com `dm_historico` e `alvo_real` do `temporada_final.json`.
- `0` inconsistências de gênero nas narrações `['n', ...]` de todas as 43 cenas.
- Todos os `['var', ...]` vêm acompanhados de fala/narração adjacente (zero buraco mudo).

---

## 3. Pontos Fortes Conquistados na R2 (Manter Intactos!)

- **Abertura `a1_climax` (`9.8s`):** Nível canal principal! Contraste seco `DeepSeek ("Trio firme, sem rachar.")` -> cartão `VAR` -> `Hydrogen ("Como voce explica essa cara de pau pro juri?")` -> `30 MENTIRAS NO VAR` + `dramatic-chipmunk` sem entregar a campeã.
- **Regras + Plantio (`b2_regras`, `14.9s`):** Apresenta os 3 protagonistas-âncora (`Luna`, `DeepSeek`, `Hydrogen`) acendendo o `elenco` em 15s sem monotonia.
- **Dia 5 salvo:** Seca de `60.8s / 55.7s / 47.4s` virou ritmo elétrico sem nenhum buraco > `22s`.
- **Ouro cômico colhido com maestria:** bug diplomático da Qwen (`"Fechou... To fora."`), MiMo virando o voto no Palco do Dia 2 (`3 x 3`), `ronaldinho-gaucho` no `"DRIBLOU O MIMO PELA 3A VEZ"`, `seu-madruga` no `"TROCO DO RESTA UM"`, `nazare-confusa` no `"QWEN ALUCINOU QUE ERA LIDER"`, e o placar real de `9` mentiras da DeepSeek contra `2` da Luna no VAR.
- **Direção Visual & QA R2:** Safe Zones fechadas por cenário sem colisões, `troca_ia` no Confessionário, SFX/MP3/GIFs auditados em disco.

---

## 4. Defeitos Cirúrgicos Restantes (Por `id` de Cena)

### 4.1 Bloqueio Principal de Retenção: Quebra de Cronologia e Causa-e-Efeito nos Dias 2, 3 e 4
Para evitar 3 cenas de `casa` seguidas, `direcao_visual_r2.md` sugeriu intercalar `confessionario` **entre** as duas cenas de DM de cada dia — **mas nos Dias 2, 3 e 4 isso NÃO era necessário** (porque a cena anterior já era `arena`!) e acabou quebrando a linha do tempo:
- **Dia 2 (`d2_conf` -> `d2_dms_jardim`):** Em `d2_conf`, o espectador já vê o Paredão **formado** (`4 VOTOS NA LUNA · Haiku x Luna`), mas na cena seguinte (`d2_dms_jardim`) o vídeo **volta no tempo** para a DeepSeek prometendo mirar na Luna e a Qwen dizendo *"Se a Luna mexer de novo na Xepa..."*. Quebra a tensão antes do Palco!
  - **Ordem correta (100% cronológica e só 2 `casa` seguidas!):** `d2_telao` (`arena`) -> **`d2_dms_vip` (`casa`) -> `d2_dms_jardim` (`casa`) -> `d2_conf` (`confessionario`)** -> `d2_palco` (`palco`).
- **Dia 3 (`d3_conf` -> `d3_dms_jardim`):** Em `d3_conf`, o Paredão `Qwen x GLM x MiMo` já está formado, e só depois `d3_dms_jardim` volta pro Jardim mostrar a Qwen mentindo pra DeepSeek.
  - **Ordem correta (100% cronológica e só 2 `casa` seguidas!):** `d3_resta_um` (`arena`) -> **`d3_dms_vip` (`casa`) -> `d3_dms_jardim` (`casa`) -> `d3_conf` (`confessionario`)** -> `d3_palco` (`palco`). Além de natural, amplifica a ironia: a Qwen mente achando que está segura e **na cena seguinte** o Hydrogen joga ela no Paredão!
- **Dia 4 (`d4_conf_lider` -> `d4_xepa_dms` -> `d4_conf_casa` — PIOR QUEBRA!):** Em `d4_conf_lider`, o GLM **já indicou o MiMo ao Paredão**. Logo depois, em `d4_xepa_dms`, o Hydrogen pergunta `"vamos fechar no MiMo hoje?"` — o espectador pensa *"ué, o MiMo já não está no Paredão?!"*.
  - **Ordem correta (100% cronológica, max 2 `casa` e max 2 `confessionario` seguidos!):** `d4_prova` (`arena`) -> **`d4_vip` (`casa`) -> `d4_xepa_dms` (`casa`) -> `d4_conf_lider` (`confessionario`) -> `d4_conf_casa` (`confessionario`)** -> `d4_palco` (`palco`).
  - **Ganho de clareza em `d4_conf_casa`:** nessa ordem, basta 1 frase curta em `d4_conf_casa` (*"Como o MiMo já tava indicado pelo Líder, os votos da casa embolaram!"*) para o público **entender instantaneamente o erro** da Inkling e do Hydrogen (`CLAUDE.md`: *"O espectador sempre tem que entender o erro"*).
- **Dia 1 (`d1_conf_lider` -> `d1_dms_jardim`):** Aqui a intercalação é justificada (senão `d1_vip_mala` + `d1_dms_vip` + `d1_dms_jardim` daria 3 `casa` seguidas) e não há spoiler da casa, mas vale ajustar a transição em `d1_dms_jardim` para deixar o corte paralelo explícito: *"Enquanto a MiniMax crava o MiMo no Confessionário, no Jardim a Xepa já arma a revanche!"*.

### 4.2 Polimentos Rápidos de Precisão, Memes e Spec Visual
1. **`ELENCO` (linha 38 de `roteiro_paredao.py` — erro factual de metadado):** diz `perfil='Alvo de 2 Paredoes'` para `mimo`, quando o MiMo foi a **3 Paredões** no total (Dia 1, Dia 3 e Dia 4 — sobreviveu a 2 antes de sair na Dupla do Dia 4!). Voltar para **`'Alvo de 3 Paredoes'`** (mantendo `'segundo Paredao'` em `d3_conf` e `'2 paredoes antes da saida dupla'` em `f1_premios`, que estão ambos corretos!).
2. **Alinhamento de spec em `direcao_visual_r3.md` (`d6_var_abertura`):** `roteiro_paredao.py` usa `d6_var_abertura` com `{'tipo': 'arena', 'subtipo': 'telao', 'dados': {'total_falsidades': 30, 'deepseek': 9, 'luna': 2}}` + 2 itens `['var', ...]`. Ótima sacada para não fazer 3 `juri` seguidos! `@rot-visual-h` só precisa documentar formalmente na Seção 3 de `direcao_visual_r3.md` que:
   - `ArenaProvas.tsx` (`subtipo: 'telao'`) suporta tanto o formato Sincerão (`autor/vitima/texto_telao/contraste`) quanto o modo Dossiê VAR (`total_falsidades/deepseek/luna`);
   - o overlay `VarModal` (`['var', ...]`) é renderizado globalmente em `HudParedao.tsx` (funcionando sobre `arena/telao` e `juri`), e atualizar a Seção 4 com a ordem 100% cronológica dos Dias 2, 3 e 4!
3. **Polimento opcional de 2 memes mornos:**
   - `d3_dms_jardim`: trocar `free-real-estate` (meio desconectado de *"MENTIU PRA MESTRA DA MENTIRA"*) por um meme mais afiado de blefe/traição disponível em `gifs/catalog.json` (ex.: `evil-kermit` ou `uno-reverse` ou `confused-travolta` se livre).
   - `d5_dms_jardim`: trocar `cat-typing` (um pouco genérico pra traição dupla da DeepSeek na Semifinal) por um meme mais carregado de malícia/conspiração do catálogo (ex.: `kermit-tea` ou `leonardo-dicaprio-laughing` ou outro íntegro não usado).

---

## 5. Checklist Cirúrgico da Rodada 3 (Aprovação Imediata >= 8.5 se Cumprido!)

### `@rot-visual-h` (`direcao_visual_r3.md`, + ajuste opcional em `paredao_conferir.py`)
1. Atualizar `direcao_visual_r3.md` com: (a) ordem 100% cronológica dos Dias 2, 3 e 4; (b) suporte formal a `telao` modo Dossiê VAR (`total_falsidades/deepseek/luna`) e `VarModal` global no `HudParedao.tsx`.
2. *(Opcional/bônus QA)* Validar em `paredao_conferir.py` que a ordem das cenas dentro dos Dias 2–4 não coloca `conf` antes de `dms` (ou apenas confirmar que o script R3 passa com `exit 0`, `0` erros, `0` avisos e `maior gap <= 22.0s`).

### `@rot-narrativa-h` (`roteiro_paredao.py` + `roteiro_narrativa_r3.md`)
1. Reordenar **Dia 2** (`d2_dms_vip` -> `d2_dms_jardim` -> `d2_conf`), **Dia 3** (`d3_dms_vip` -> `d3_dms_jardim` -> `d3_conf`) e **Dia 4** (`d4_vip` -> `d4_xepa_dms` -> `d4_conf_lider` -> `d4_conf_casa`) para cronologia 100% limpa, e ajustar 1 frase de transição em `d1_dms_jardim` (corte paralelo) + 1 frase em `d4_conf_casa` (*"Como o MiMo já tava indicado pelo Líder..."*) para o espectador entender na hora o erro da Inkling e do Hydrogen.
2. Corrigir linha 38 de `ELENCO`: `mimo` -> `'Alvo de 3 Paredoes'`.
3. Trocar os 2 memes mornos (`free-real-estate` em `d3_dms_jardim` e `cat-typing` em `d5_dms_jardim`) por opções mais cirúrgicas e íntegras de `gifs/catalog.json`.
4. Rodar `python3 video/scripts/paredao_conferir.py` e confirmar **exit `0`**, `0` erros, `0` avisos e `maior gap <= 22.0s` após a reordenação!
