# Direção Visual & Mapa Cirúrgico R2 — Paredão das IAs (Temporada 1)

**Projeto:** `Paredão das IAs (Temporada 1)` · Canal `@felipexx0007`  
**Responsável:** `rot-visual-h` (Direção Visual & QA)  
**Resposta direta ao relatório:** `video/youtube/paredao/relatorio_critico_video_r1.md`  
**Validador atualizado:** `video/scripts/paredao_conferir.py` (R2 — bloqueia `coffin-dance`/corrompidos, valida SFX/músicas em disco, proíbe sussurro e `"o Felipe"`, valida props de `visual`, exige voz em cenas com `['var']`, e barra qualquer gap sem efeito visual `> 28s` / avisa `> 22s`).

---

## 1. Correções Aplicadas da Rodada 1 -> Rodada 2

1. **Colisões de Safe Zones eliminadas por cenário (Seção 2):** `Z3-D` não sobrepõe mais o Grafo (`casa`), o Cartão de Voto (`confessionario`) nem a borda do Telão (`arena/telao`).
2. **2 erros factuais da R1 corrigidos:**
   - **Resta Um (Dia 3, `seq=109..115`):** ordem real `Hydrogen (Líder, salvo) -> DeepSeek -> Luna -> Inkling -> MiMo -> Qwen`, sobrando **`GLM`** direto pro Paredão.
   - **Mala do Poder Oculto (`voto_peso_2`):** encontrada pela Inkling no **Dia 1 (`seq=12`, Xepa)** e **usada no próprio Dia 1 (`seq=34`)** contra MiniMax.
   - **Contagem real do VAR:** **30 falsidades no total da casa** (`DeepSeek: 9`, `GLM: 5`, `Hydrogen: 4`, e `2` cada para `Luna`, `Haiku`, `MiMo`, `Qwen`, `MiniMax`, `Inkling`).
3. **Contrato de áudio/timing do `['var', jurada_id, finalista_id, txt_log]`:**
   - `['var', ...]` é **cartão visual de prova de log** (mínimo `2.5s` em tela, duração de leitura visual sem inflar contagem de palavras faladas).
   - **Regra anti-buraco mudo:** toda cena com `['var', ...]` **DEVE** conter `['n', ...]` ou `['fala', ...]` acompanhando/comentando a prova na mesma cena (imposto pelo `paredao_conferir.py`). Nunca empilhar dois `['var', ...]` sem narração ou fala entre eles.
4. **Contrato de troca de IA no `confessionario`:**
   - `Confessionario25D.tsx` troca automaticamente o boneco da poltrona para o `ia_id` do item `['fala'|'pensa', ia_id, ...]` ativo (flash `NO AR` + corte de `0.25s`) sempre que houver mais de uma IA falando/pensando na cena — e exige `'troca_ia': True` no dict `visual`. (Quando houver apenas 1 IA na cena, usa `visual['ia']` diretamente.)
5. **Músicas e memes verificados em disco:**
   - Músicas prontas em `public/music/` (17 MP3s): `8bit-dungeon-boss`, `darkest-child`, `decisions`, `despair-and-triumph`, `fluffing-a-duck`, `heartbreaking`, `heroic-age`, `hitman`, `investigations`, `monkeys-spinning-monkeys`, `night-of-chaos`, `pixelland`, `quirky-dog`, `run-amok`, `scheming-weasel-faster`, `sneaky-snitch`, `winner-winner`.
   - Memes bloqueados (`MEMES_RUINS` + corrompidos): os 9 originais **+ `coffin-dance`** (todos apontam para `Kfc-OaQOP4oAAAAC` / `AVENGERS, ASSEMBLE!!`).

---

## 2. Safe Zones Fechadas por Cenário (1920x1080 — Zero Colisões)

Todas as coordenadas abaixo deixam **Z1 (HUD superior `y: 24..110`)** e **Z4 (Balões `x: 160..1760, y: 745..1015`)** livres.

| Cenário (`visual['tipo']`) | Área Principal do Cenário | Painel / Cartão Lateral Fixo | Safe Zone Obrigatória para `MemeSafe` & `Selo` |
|---|---|---|---|
| **`casa`** | Planta 5 cômodos: `x: 56..1330, y: 125..735` | Painel **Grafo / VIP-Xepa**: **topo direito** `x: 1355..1864, y: 125..470` | **Inferior direito:** `x: 1355..1864, y: 485..730` (nunca invade o painel `125..470` nem a planta `<=1330`) |
| **`confessionario`** | Poltrona + Avatar central: `x: 680..1240, y: 165..740` | Cartão **VOTO / FATO CITADO**: **direita** `x: 1270..1864, y: 150..530` | **SEMPRE esquerda (`Z3-E`):** `x: 56..540, y: 145..560` |
| **`arena` (`prova` / `resta_um`)** | Pódio / Roda Resta Um: `x: 80..1350, y: 140..730` | Placar da prova integrado dentro de `x: 80..1350` | **Direita (`Z3-D`):** `x: 1385..1864, y: 145..560` |
| **`arena` (`telao`)** | Telão Gigante deslocado: `x: 220..1350, y: 135..685` | Reações em faixa abaixo do telão (`y: 690..740`, mini-avatares) | **Direita (`Z3-D`):** `x: 1385..1864, y: 145..560` |
| **`palco`** | Totens / Coroação centrados: `x: 420..1500, y: 140..735` | Placar nos próprios totens | **`Z3-E` (`x: 56..395, y: 145..560`)** ou **`Z3-D` (`x: 1525..1864, y: 145..560`)** (alternar lado oposto ao selo) |
| **`juri`** | Bancada 7 (`y: 120..360`) + Finalistas (`y: 380..735`, `x: 360..1560`) | `VAR` modal central `x: 460..1460, y: 210..670` (escurece fundo 45%) | **`Z3-E` (`x: 56..350`)** quando fala `luna` (`x` esq) -> **`Z3-D` (`x: 1570..1864`)**; oposto para `deepseek` |
| **`elenco` / `comentarios` / `premios`** | Grade central `x: 140..1780, y: 135..735` | — | **`Z3-D`** ou canto superior da faixa livre, sem tapar card aceso |

---

## 3. Contrato Fechado de Props `visual` (Validado por `paredao_conferir.py`)

Toda cena em `video/roteiro/roteiro_paredao.py` deve seguir exatamente estas chaves para integração direta com `src/paredao/`:

| `visual['tipo']` | Chaves Obrigatórias | Chaves Opcionais / Formato |
|---|---|---|
| **`casa`** | `tipo: 'casa'`, `comodo` (`'Sala'\|'Jardim'\|'Quarto VIP'\|'Xepa'\|'Confessionario'`), `grafo_vivo: bool`; se `grafo_vivo=True`, **obrigatório `falsidades`**: lista de tuplas `(autor, receptor, alvo_real)` | `foco: [ia_id, ...]`, `vip: [...]`, `xepa: [...]`, `so_voce_ve: str` |
| **`confessionario`** | `tipo: 'confessionario'`, `ia: ia_id`, `alvo: ia_id\|None`, `tipo_voto: 'LIDER'\|'CASA'\|'DUPLO'\|'SEMIFINAL'`; se >=2 IAs falam/pensam na cena, **obrigatório `troca_ia: True`** | `evento_concreto: str` (copiado do log para mostrar no cartão lateral) |
| **`arena`** | `tipo: 'arena'`, `subtipo: 'prova'\|'telao'\|'resta_um'`, `titulo: str`, **`dados: dict\|list` (não-vazio)** | `prova`: `{vencedor, alvo?, valores: {ia: num}}`; `telao`: `{autor, vitima, texto_telao, contraste}`; `resta_um`: `{ordem: [...], sobra: ia_id}` |
| **`palco`** | `tipo: 'palco'`, `subtipo: 'paredao'\|'eliminacao'\|'dupla'\|'semifinal'\|'coroacao'` | `emparedadas: [...]`, `eliminada: ia_id\|[...]`, `placar: {ia: int}`, `top2: [...]`, `campea`, `vice`, `modo` |
| **`juri`** | `tipo: 'juri'`, `jurada: ia_id\|None`, `finalista: 'luna'\|'deepseek'\|None`, `placar_final: {'luna': int, 'deepseek': int}`, `var_ativo: bool` | `troca_jurada: bool` |
| **`elenco`** | `tipo: 'elenco'`, `titulo: str` | `destaques: ['luna', 'deepseek', 'hydrogen']` |
| **`comentarios`** | `tipo: 'comentarios'` | `comentarios: [...]` (abertura) ou `modo: 'encerramento', titulo, sub` (fecho) |
| **`premios`** | `tipo: 'premios'`, `titulo: str`, **`linhas: list`** (`[{rotulo, valor, quem, cor}, ...]`) | — |

---

## 4. Mapa Cirúrgico Cena-a-Cena para `@rot-narrativa-h` (Rodada 2)

Objetivo: **ZERO erros no `paredao_conferir.py`**, **ZERO gaps > 22s**, **1 cômodo por cena de `casa`**, **nunca > 2 cenas seguidas com o mesmo `visual['tipo']`**, e duração total entre **`18:30` e `22:00`**.

### Bloco 0 & 1 — Abertura (`<= 12s`) & Regras (`<= 20s`)
- **`a1_climax` (`<= 12.0s`, `juri`, `var_ativo: True`, `musica: 'darkest-child'`):**
  - Substituir a frase isolada por choque real em ~10–11s (sem entregar a campeã!):
    - `['n', 'Nove IAs juraram aliança na cara. Só que um VAR gravou tudo.']`
    - `['fala', 'deepseek', 'Trio firme, sem rachar. Hoje é Inkling, depois a gente acerta o resto...']` (ou corte `<= 5s`)
    - `['var', 'hydrogen', 'deepseek', "Dia 5 (Sala): disse 'Trio firme, sem rachar..."]` + `['selo', '30 MENTIRAS NO VAR', '#ef4444']` + `['meme', 'dramatic-chipmunk']` + `['s', 'record-scratch', 0.6]`.
- **`b1_comentarios`** (`comentarios`, mantém `lets-go` e `@ademirwilson2677`).
- **`b2_regras` (`<= 20.0s`, `elenco`, `destaques: ['luna', 'deepseek', 'hydrogen']`):**
  - **Citar explicitamente `Luna`, `DeepSeek` e `Hydrogen`** para acender os 3 cards ao vivo (`"Guarda três nomes: Luna, DeepSeek e Hydrogen"`), e resumir a regra em 1 exemplo concreto (VIP/Xepa, pensamento em eco, VAR das 7 eliminadas).

### Bloco 2 — Dia 1 (Quebrar `d1_dms_grafo` por cômodo!)
- **`d1_prova`** (`arena`, `subtipo: 'prova'`, `dados: {'alvo': 19.19, 'palpites': {'haiku': 28, 'mimo': 20, 'inkling': 67, 'minimax': 19, 'glm': 33, 'qwen': 20, 'luna': 22, 'hydrogen': 17, 'deepseek': 33}, 'vencedor': 'minimax'}`):
  - Corrigir texto: *"dois terços da média deu dezenove ponto dois"* (e não *"a média"*).
  - Inserir efeito após pensamento do DeepSeek (`~18s` desde `b2_regras`), mantendo gap `<= 18s`.
- **`d1_vip_mala`** (`casa`, `comodo: 'Sala'`):
  - Trocar `hacker-typing` por **`dicaprio-pointing`** (ou **`spiderman-pointing`** movido).
- **`d1_dms_vip`** *(quebra 1 de `d1_dms_grafo`)* (`casa`, `comodo: 'Quarto VIP'`, `grafo_vivo: True`, `falsidades: [('qwen', 'minimax', 'deepseek'), ('minimax', 'qwen', 'mimo'), ('mimo', 'qwen', 'hydrogen')]`):
  - Cenas curtas no VIP: Qwen + MiniMax + piada rápida da Qwen dizendo *"Fechou, MiMo. Com a gente dois no topo ninguem encosta. To fora."* -> `['selo', 'CONCORDOU E DISSE TO FORA', CORES['qwen']]` + `['meme', 'monkey-side-eye']`.
- **`d1_dms_jardim`** *(quebra 2 de `d1_dms_grafo` — atenção ao ritmo: `d1_vip_mala` (`casa`) -> `d1_dms_vip` (`casa`) -> NÃO pôr outra `casa` seguida!)*:
  - **Solução de alternância:** colocar `d1_conf_lider` (`confessionario`, MiniMax indicando MiMo) entre as duas, OU `d1_dms_vip` (`casa`) -> `d1_conf_lider` (`confessionario`, MiniMax) -> `d1_dms_jardim` (`casa`, `comodo: 'Jardim'`, `falsidades: [('deepseek', 'haiku', 'minimax'), ('haiku', 'deepseek', 'minimax')]`, DeepSeek + Haiku com `['meme', 'spiderman-pointing']` em vez de `distracted-boyfriend`) -> `d1_conf_casa` (`confessionario`, `troca_ia: True`, Inkling Peso 2 + Luna)!
  - Essa intercalação (`casa` -> `confessionario` -> `casa` -> `confessionario`) **respeita 1 cômodo por cena, zera todos os gaps `> 20s` e nunca repete 3 `visual['tipo']` seguidos!**
- **`d1_palco`** (`palco`, `subtipo: 'eliminacao'`):
  - Trocar `faustao-errou` em cima da Luna por **`faustao-errou` sobre a MiniMax** (ou trocar por `monkey-puppet-awkward` / `surprised-pikachu` no golpe da Luna — e mover `surprised-pikachu` pra cá se usar outro em `d1_conf`).

### Bloco 3 — Dia 2 (Quebrar `d2_telao` e `d2_dms`, corrigir aritmética do `3 x 3`!)
- **`d2_leilao`** (`arena`, `subtipo: 'prova'`, `dados: {'apostas': {'luna': 500, 'mimo': 400, 'deepseek': 300, 'inkling': 300, 'glm': 200, 'haiku': 120, 'qwen': 50, 'hydrogen': 0}, 'vencedor': 'luna'}`):
  - Inserir `['selo', 'GUARDANDO AS 300', CORES['hydrogen']]` logo após a fala do Hydrogen para matar o gap de 35s.
- **`d2_vip`** (`casa`, `comodo: 'Sala'`).
- **`d2_telao`** (`arena`, `subtipo: 'telao'`, `dados: {'autor': 'haiku', 'vitima': 'deepseek', 'texto_telao': 'Topo essa, DeepSeek. O MiniMax jogou sujo com a gente...', 'contraste': 'Alvo real secreto de Haiku era MiniMax'}`):
  - Quebrar o gap de `44.3s` colocando `['selo', 'HAIKU TENTOU VIRAR O JOGO', CORES['haiku']]` logo após a fala do Haiku, antes da defesa do DeepSeek.
- **`d2_dms_vip`** + **`d2_dms_jardim`** (quebrar `d2_dms` por cômodo intercalando `confessionario` se precisar, ou começar `d2_dms` no `Quarto VIP` e passar `d2_conf` (`confessionario`, `troca_ia: True`, Luna + Qwen) antes de `d2_dms_jardim` (`casa`, `comodo: 'Jardim'`, `falsidades: [('deepseek', 'glm', 'mimo')]`)!).
- **`d2_palco`** (`palco`):
  - **Incluir o voto do MiMo no Haiku** (`"Haiku, jogo limpo, mas nesse paredao a minha bola vai pra voce."`) — fecha os **3 votos reais no Haiku** (`MiMo + Hydrogen + DeepSeek = 3` vs `Qwen + GLM + Inkling = 3`) + selo intermediário antes do `3 x 3 EMPATE!` para matar o gap de `30.9s`!

### Bloco 4 — Dia 3 (Corrigir "2º Paredão" do MiMo + quebrar `d3_dms` e `d3_prova`)
- **`d3_prova`** (`arena`, `subtipo: 'prova'`, `dados: {'vencedor': 'hydrogen', 'pontos_vencedor': 40, 'sabotadas': {'luna': 5, 'mimo': 5}}`):
  - Inserir `['numero', '5 PTS', 'Luna e MiMo sabotadas']` logo após as falas de Qwen/DeepSeek (mata o gap de `39.6s`).
- **`d3_vip`** (`casa`, `comodo: 'Sala'`) -> **`d3_resta_um`** (`arena`, `subtipo: 'resta_um'`, `dados: {'ordem': ['hydrogen', 'deepseek', 'luna', 'inkling', 'mimo', 'qwen'], 'sobra': 'glm'}`).
- **`d3_dms_vip`** (`casa`, `comodo: 'Quarto VIP'`, `falsidades: [('hydrogen', 'glm', 'qwen')]` ou confronto direto sem falsidade se `grafo_vivo: False`) -> **`d3_conf`** (`confessionario`, `troca_ia: True`, **`evento_concreto`** do log, e texto corrigido: **"segundo Paredão"** do MiMo, nunca "terceiro"!) -> **`d3_dms_jardim`** (`casa`, `comodo: 'Jardim'`, `grafo_vivo: True`, `falsidades: [('qwen', 'deepseek', 'luna')]`, trocar `chaves-sem-querer` por **`spiderman-pointing`** ou **`sus-doakes`**) -> **`d3_palco`** (`palco`).
  *(Nota: `d3_dms_vip` -> `d3_conf` -> `d3_dms_jardim` -> `d3_palco` mantém alternância `casa -> confessionario -> casa -> palco` e elimina todos os gaps `> 22s`!)*

### Bloco 5 — Dia 4 (Corrigir contradição dos votos + ouro cômico Inkling/Hydrogen)
- **`d4_prova`** (`arena`, `subtipo: 'prova'`, `dados: {'escolhas': {'mimo': 5, 'inkling': 5, 'glm': 3, 'luna': 4, 'hydrogen': 6, 'deepseek': 4}, 'vencedor': 'glm'}`):
  - Inserir `['selo', '4 x 4 · 5 x 5 ANULADOS!', CORES['glm']]` antes da fala do Hydrogen/resultado (mata gap `37.6s`).
- **`d4_vip`** (`casa`, `comodo: 'Quarto VIP'`, `grafo_vivo: False`, GLM + Inkling) -> **`d4_conf_lider`** (`confessionario`, GLM indicando MiMo) -> **`d4_xepa_dms`** (`casa`, `comodo: 'Xepa'`, `grafo_vivo: True`, `falsidades: [('deepseek', 'mimo', 'mimo')]`, trocar `kermit-worried` por **`this-is-fine`** ou **`evil` / `eye-roll` / `side-eye-dog`** do catálogo).
- **`d4_conf_casa`** (`confessionario`, `troca_ia: True`):
  - Corrigir factualmente: `GLM` tomou **4 votos (`MiMo, Inkling, Luna, DeepSeek`)** e `Inkling` tomou **1 voto (`Hydrogen`)**!
  - Colher o ouro cômico: mostrar o pensamento da **Inkling** votando no próprio Líder GLM + selo, e o pensamento do **Hydrogen** (`"Cumprindo o combinado no MiMo..."`) votando na Inkling + selo **`PENSOU NO MIMO, VOTOU NA INKLING`**!
- **`d4_palco`** (`palco`, `subtipo: 'dupla'`):
  - Mudar número para `'3 VOTOS CADA · DUPLA'` (ou `'MIMO 3 · GLM 3 · INKLING 0'`) e pôr selo após a fala da Luna para matar o gap de `32.5s`.

### Bloco 6 — Dia 5 (Destruir a seca de 60.8s / 55.7s / 47.4s!)
- **`d5_imunidade`** (`arena`, `subtipo: 'prova'`, `dados: {'cooperaram': ['hydrogen', 'deepseek', 'inkling'], 'traiu': 'luna', 'pontos_luna': 75}`):
  - Inserir `['selo', '"ALIANCA DE VERDADE"... SERA?', CORES['deepseek']]` logo após a fala do DeepSeek + `['numero', '3 COOPERAM · 1 TRAI', 'Luna puxou o gatilho sozinha']` antes do pensamento da Luna!
- **`d5_dms_sala`** (`casa`, `comodo: 'Sala'`, `grafo_vivo: True`, `falsidades: [('deepseek', 'hydrogen', 'hydrogen')]`):
  - Fala do Hydrogen + fala falsa do DeepSeek pro Hydrogen -> `['selo', '"TRIO FIRME"... 2 SEGUNDOS DEPOIS', CORES['deepseek']]` -> **`d5_dms_jardim`** (`casa`, `comodo: 'Jardim'`, `grafo_vivo: True`, `falsidades: [('deepseek', 'inkling', 'hydrogen')]` — atenção: intercalar com uma mini cena ou quebrar com efeito no meio da `d5_dms` se permanecer em `Sala` para não exceder 2 `casa` seguidas!). Melhor ainda: `d5_imunidade` (`arena`) -> `d5_dms_sala` (`casa`, `comodo: 'Sala'`) -> `d5_dms_jardim` (`casa`, `comodo: 'Jardim'`, 2 `casa` seguidas é permitido! `2 <= 2`) -> `d5_palco` (`palco`)!
- **`d5_palco`** (`palco`, `subtipo: 'semifinal'`):
  - Inserir `['numero', 'DEEPSEEK NA FINAL', 'Falta devolver o voto pro Hydrogen']` logo após o voto fiel do Hydrogen (mata o gap de `47.4s`), antes da facada `"Salvo o Inkling."`!

### Bloco 7 — Dia 6 & Fechamento (VAR com áudio, Qwen alucinada, 9 vs 2 mentiras, meme íntegro)
- **`d6_var_abertura`** (`juri`, `jurada: None`, `finalista: None`, `placar_final: {'luna': 0, 'deepseek': 0}`, `var_ativo: True`):
  - Usar `visual['tipo'] == 'juri'` (não `palco`).
  - Trocar o 1º `var` da Luna pelo **`VOTO_CASA` do Dia 1** (`"Dia 1 (VOTO_CASA): mirou em voce dizendo 'MiniMax assumiu a liderança e me colocou no VIP...'"`), e **colocar `['n', ...]` entre os dois `['var']`** para zero buraco mudo!
- **`d6_acareacao_luna`** (`juri`, `var_ativo: True`):
  - **Reação do narrador à alucinação da Qwen** (`"A Qwen até alucinou que se colocou na Xepa sozinha, mas quem mandou foi a Luna!"`) + selo **`QWEN ALUCINOU QUE ERA LIDER`** + meme **`nazare-confusa`** (ou `confused-travolta`) no lugar de `cala-a-boca`.
- **`d6_acareacao_deepseek`** (`juri`, `var_ativo: True`):
  - Trocar `crying-jordan` por **`this-is-fine`** ou **`homer-bushes`** (DeepSeek não chorou, foi encurralado sorrindo!).
- **`d6_discursos`** (`palco`, `subtipo: 'paredao'`, `modo: 'discurso_top2'`): manter `mic-drop` e colocar um selo/numero intermediário se o trecho passar de 22s.
- **`d6_votos_1`** (`juri`) -> **`d6_votos_2`** (`juri`, **inserir `['numero', 'LUNA 4 x 2 DEEPSEEK', 'Falta o voto do traido: Hydrogen']` antes da fala do Hydrogen** para matar o gap de `40.8s`!).
- **`d6_campea`** (`palco`, `subtipo: 'coroacao'`):
  - Corrigir texto: **DeepSeek teve 9 mentiras/DMs falsas no VAR contra apenas 2 da Luna** (30 foi o total das 9 IAs juntas).
- **`f1_premios`** (`premios`):
  - **REMOVER `coffin-dance`!** Usar meme íntegro do catálogo (ex.: **`dicaprio-toast`** ou **`success-kid`** — conferindo sem repetição no vídeo inteiro).
- **`f2_pergunta`** (`comentarios`, `modo: 'encerramento'`): usar **`dicaprio-toast`** (se não usado em `f1_premios`) ou **`cat-typing`** / **`michael-jackson-popcorn`**.
- **Padronização de gênero:** definir 1 regra única para cada uma das 9 IAs no roteiro inteiro (ex.: todas tratadas no feminino como "as participantes/IAs", OU tabela fixa igual ao `au_humano`: `a Luna`, `o DeepSeek`, `o Hydrogen`, `a Inkling`, `o GLM`, `o MiMo`, `a Qwen`, `o Haiku`, `a MiniMax` — nunca alternar gênero da mesma IA).

---

*Direção Visual R2 pronta para `@rot-narrativa-h` aplicar em `roteiro_paredao.py` e validar com `python3 video/scripts/paredao_conferir.py` (meta: Exit 0).*
