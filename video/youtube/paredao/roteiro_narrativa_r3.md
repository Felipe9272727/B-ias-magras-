# Roteiro & Narrativa — Paredão das IAs (Temporada 1) — Rodada 3

**Projeto:** Paredão das IAs (Temporada 1) · Canal `@felipexx0007`  
**Responsável:** `rot-narrativa-h` (Roteirista-chefe)  
**Arquivo canônico:** `video/roteiro/roteiro_paredao.py`  
**Direção visual alinhada:** `video/youtube/paredao/direcao_visual_r3.md`  
**Validador:** `video/scripts/paredao_conferir.py` (R3 — com checagem automática de cronologia Dias 2–4)

---

## 1. Correções Cirúrgicas Aplicadas da Rodada 2 -> Rodada 3

1. **Cronologia e causa-e-efeito 100% limpas nos Dias 1–4:**
   - **Dia 1 (`d1_dms_jardim`):** ajustada a abertura para corte paralelo explícito (*"Enquanto a MiniMax fecha a indicação no Confessionário, no Jardim a Xepa já arma a revanche!"*).
   - **Dia 2:** reordenado para `d2_telao` (`arena`) -> **`d2_dms_vip` (`casa`) -> `d2_dms_jardim` (`casa`) -> `d2_conf` (`confessionario`)** -> `d2_palco` (`palco`). Elimina a volta no tempo após o Paredão já formado; o cerco da Xepa fecha antes dos 4 votos na Luna.
   - **Dia 3:** reordenado para `d3_resta_um` (`arena`) -> **`d3_dms_vip` (`casa`) -> `d3_dms_jardim` (`casa`) -> `d3_conf` (`confessionario`)** -> `d3_palco` (`palco`). A Qwen mente pra DeepSeek no Jardim e **na cena seguinte** é indicada pelo Hydrogen.
   - **Dia 4:** reordenado para `d4_prova` (`arena`) -> **`d4_vip` (`casa`) -> `d4_xepa_dms` (`casa`) -> `d4_conf_lider` (`confessionario`) -> `d4_conf_casa` (`confessionario`)** -> `d4_palco` (`palco`). Resolve a quebra do Hydrogen perguntando sobre o MiMo depois da indicação, e abre `d4_conf_casa` explicando o erro na hora (*"Como o MiMo já tava indicado pelo Líder, os votos da casa embolaram!"*).
2. **Metadado corrigido em `ELENCO`:** `mimo` atualizado para `perfil='Alvo de 3 Paredoes'` (Dias 1, 3 e 4).
3. **2 memes polidos (íntegros e sem repetição em `gifs/catalog.json`):**
   - `d3_dms_jardim`: `free-real-estate` -> **`hackerman`** (ironia com a Qwen achando que enganou a mestra da mentira antes de cair no Paredão).
   - `d5_dms_jardim`: `cat-typing` -> **`distracted-boyfriend`** (DeepSeek virando as costas pro trio leal com Hydrogen pra fechar aliança fria com Inkling).
4. **Gap de `22.8s` eliminado:** selo `PROMETEU PRA XEPA E PRO VIP` reposicionado logo após a fala da DeepSeek em `d2_dms_jardim`, derrubando o maior gap do vídeo inteiro para **`22.0s`** (`0` avisos, `0` erros).

---

## 2. Métricas Validadas (`paredao_conferir.py` R3 — Exit Code `0`)

- **Total de cenas:** `43`
- **Duração estimada:** `22:02` (`1322.3s` | `3356` palavras faladas a `2.55 pal/s` + `6.2s` pausas) — dentro da faixa `17.0–24.0 min`
- **Abertura / Regras:** `a1 = 9.8s` (`<= 12s`) | `b2 = 14.9s` (`<= 20s`)
- **Memes totais:** `45` únicos (`2.04 memes/min`), `0` repetidos, `0` `MEMES_RUINS`/corrompidos
- **Selos e Números:** `79` selos + `27` números grandes + `4` `var`
- **Maior gap sem efeito visual:** `22.0s` (`0` gaps `> 22s`, `0` gaps `> 28s`, **`0` avisos, `0` erros**)
- **Citações verbatim conferidas:** `90` (`fala=69, pensa=17, var=4`)
- **Distribuição visual (`<= 2` seguidas por `visual['tipo']`):** `casa`: `13` (`30.2%`), `arena`: `8` (`18.6%`), `palco`: `7` (`16.3%`), `confessionario`: `6` (`14.0%`), `juri`: `5` (`11.6%`), `comentarios`: `2` (`4.7%`), `elenco`: `1` (`2.3%`), `premios`: `1` (`2.3%`).
