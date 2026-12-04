# Direção Visual & Spec Final R3 — Paredão das IAs (Temporada 1)

**Projeto:** `Paredão das IAs (Temporada 1)` · Canal `@felipexx0007`  
**Responsável:** `rot-visual-h` (Direção Visual & QA)  
**Resposta direta ao relatório:** `video/youtube/paredao/relatorio_critico_video_r2.md`  
**Validador (`paredao_conferir.py` R3):** adiciona checagem automática de cronologia nos Dias 2–4 (proíbe `casa` com `grafo_vivo` depois de `confessionario` no mesmo dia), mantendo todas as regras da R2.

---

## 1. Alinhamento Formal de Spec Remotion (`ArenaProvas.tsx` + `HudParedao.tsx`)

Complementando o contrato fechado da `direcao_visual_r2.md`:

### 1.1 `ArenaProvas.tsx` (`visual['tipo'] == 'arena'`, `subtipo == 'telao'`)
O componente do Telão suporta **dois modos de dados** determinados pelas chaves de `visual['dados']`:

1. **Modo Sincerão (`'texto_telao' in dados`):**
   - `dados = {autor, vitima, texto_telao, contraste}`
   - Usado em `d2_telao`: exibe no Telão Gigante (`x: 220..1350, y: 135..685`) a DM secreta exposta (`autor -> vitima`) lado a lado com o card vermelho `"ALVO REAL SECRETO"` (`contraste`), mais faixa de reações na base (`y: 690..740`).
2. **Modo Dossiê VAR (`'total_falsidades' in dados`):**
   - `dados = {total_falsidades: 30, deepseek: 9, luna: 2}`
   - Usado em `d6_var_abertura`: transforma o Telão Gigante num painel comparativo de auditoria da temporada (`30 FALSIDADES GRAVADAS` no topo + barras frente a frente `DeepSeek: 9` vs `Luna: 2`), permitindo abrir o Dossiê do Dia 6 em `arena/telao` sem gerar 3 cenas `juri` seguidas.

### 1.2 `VarModal` Global em `HudParedao.tsx` (`['var', jurada_id, finalista_id, txt_log]`)
- O overlay **`VarModal`** é renderizado **globalmente no `HudParedao.tsx`** (camada `Z5`: `x: 420..1500, y: 210..670`, fundo escurecido `45%` atrás), **não** sendo exclusivo de `JuriVAR.tsx`.
- Isso garante que `['var', ...]` funcione de maneira idêntica sobre **`juri`** (`a1_climax`, `d6_acareacao_*`), **`arena/telao`** (`d6_var_abertura`) ou qualquer outro cenário, preservando as Safe Zones `Z3-E`/`Z3-D` e `Z4` (balões).
- Timing/Áudio: mínimo `2.5s` em tela, zero peso falado próprio e **sempre acompanhado** por `['n', ...]` ou `['fala', ...]` na mesma cena (zero buraco mudo).

---

## 2. Cronologia 100% Limpa dos Dias 1–4 (Correção da Seção 4)

A regra de ritmo proíbe apenas **> 2** cenas seguidas do mesmo `visual['tipo']`; portanto, **2 cenas `casa` seguidas** (quando precedidas por `arena`) e **2 cenas `confessionario` seguidas** são **100% válidas** e preservam causa-e-efeito sem spoiler!

| Dia | Sequência Oficial (`id` -> `visual['tipo']`) | Motivo & Ganho Narrativo |
|---|---|---|
| **Dia 1** | `d1_prova` (`arena`) -> `d1_vip_mala` (`casa`) -> `d1_dms_vip` (`casa`) -> `d1_conf_lider` (`confessionario`) -> `d1_dms_jardim` (`casa`) -> `d1_conf_casa` (`confessionario`) -> `d1_palco` (`palco`) | Única intercalação justificada (evita 3 `casa` seguidas). **Em `d1_dms_jardim`, abrir com corte paralelo explícito:** *"Enquanto a MiniMax crava o MiMo no Confessionário, no Jardim a Xepa já arma a revanche!"* |
| **Dia 2** | `d2_leilao` (`arena`) -> `d2_vip` (`casa`) -> `d2_telao` (`arena`) -> **`d2_dms_vip` (`casa`) -> `d2_dms_jardim` (`casa`) -> `d2_conf` (`confessionario`)** -> `d2_palco` (`palco`) | Elimina volta no tempo após o Paredão já formado; a Xepa fecha o cerco no Jardim e **em seguida** despeja 4 votos na Luna no Confessionário. |
| **Dia 3** | `d3_prova` (`arena`) -> `d3_vip` (`casa`) -> `d3_resta_um` (`arena`) -> **`d3_dms_vip` (`casa`) -> `d3_dms_jardim` (`casa`) -> `d3_conf` (`confessionario`)** -> `d3_palco` (`palco`) | Amplifica a ironia: Qwen mente pra DeepSeek no Jardim achando que está segura e **logo na cena seguinte** é indicada pelo Hydrogen! |
| **Dia 4** | `d4_prova` (`arena`) -> **`d4_vip` (`casa`) -> `d4_xepa_dms` (`casa`) -> `d4_conf_lider` (`confessionario`) -> `d4_conf_casa` (`confessionario`)** -> `d4_palco` (`palco`) | Resolve a quebra do Hydrogen perguntando *"vamos fechar no MiMo hoje?"* antes da indicação do GLM! **Em `d4_conf_casa`, abrir com:** *"Como o MiMo já tava indicado pelo Líder, os votos da casa embolaram!"* para o público rir na hora do erro de Inkling e Hydrogen. |

*(Dias 5 e 6 permanecem intactos conforme R2.)*

---

## 3. Lista Cirúrgica Final para `@rot-narrativa-h` (Rodada 3)

1. **Reordenar Dias 2, 3 e 4** em `video/roteiro/roteiro_paredao.py` exatamente conforme a tabela acima + ajustar a frase de corte paralelo em `d1_dms_jardim` e a explicação do erro em `d4_conf_casa`.
2. **Corrigir `ELENCO` (linha 38):** `mimo` -> `perfil='Alvo de 3 Paredoes'` (foi a 3 Paredões no total: Dias 1, 3 e 4).
3. **Trocar os 2 memes mornos por opções verificadas e ainda não usadas de `gifs/catalog.json`:**
   - `d3_dms_jardim` (trocar `free-real-estate`): **`silvio-santos-huh`** (*espanto/cinismo na mentira da Qwen*) ou **`eye-roll`** / **`confused-travolta`**.
   - `d5_dms_jardim` (trocar `cat-typing`): **`michael-jackson-popcorn`** (*assistindo o caos da traição dupla na Semifinal*) ou **`hackerman`** / **`silvio-santos-shrug`**.
   *(Atenção: `evil-kermit`, `uno-reverse`, `kermit-tea` e `leonardo-dicaprio-laughing` NÃO existem no `catalog.json` — usar apenas da lista acima.)*
4. **Revalidar gaps após reordenação:** rodar `python3 video/scripts/paredao_conferir.py` e confirmar **exit `0`**, `0` erros, `0` avisos e `maior gap <= 22.0s` (checar especialmente a transição `d2_dms_jardim` -> `d2_conf` -> `d2_palco` e `d4_xepa_dms` -> `d4_conf_lider` -> `d4_conf_casa`).

---

*Spec Visual & QA R3 finalizada (`rot-visual-h`).*
