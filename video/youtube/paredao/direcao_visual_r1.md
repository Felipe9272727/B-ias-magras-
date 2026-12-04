# Direção Visual & Arquitetura Remotion — Paredão das IAs (Temporada 1) — Rodada 1

**Projeto:** `Paredão das IAs (Temporada 1)` · Canal `@felipexx0007`  
**Responsável:** `rot-visual-h` (Direção Visual & QA)  
**Fonte de verdade dos dados:** `paredao/gravacoes/temporada_01/temporada_final.json` (Seed `101`, 208 eventos, 68 DMs, 30 falsidades detectadas, 6 dias, placar final `Luna 5 x 2 DeepSeek`).  
**Contrato validado por:** `video/scripts/paredao_conferir.py`.

---

## 1. Regras Inegociáveis do Canal (Padrão AGE v4 + CLAUDE.md)

1. **ZERO emojis em vídeo:** nenhum caractere Unicode de emoji em selos, placas, balões, contadores, telas ou código TSX. Todos os ícones (coroa, escudo, olho, microfone, algema, balança, raio, confete) são **SVG inline puro**.
2. **ZERO sussurro em pensamentos:** `['pensa', ia_id, txt]` usa voz normal com **ECO (`aecho`)** no mix de áudio + balão visual pontilhado em nuvem/post-it `"SÓ VOCÊ VÊ"` com ondas de eco animadas.
3. **ZERO legenda de narrador:** `['n', txt]` é apenas áudio em 1ª pessoa (`eu`, narrado pelo Felipe). Nunca renderizar legenda para `['n', ...]`.
4. **Câmera contínua + deriva lenta (+9%):**
   - Toda cena tem deriva contínua ao longo da duração (`scale: 1.00 -> 1.09` com leve pan suave, 4–12 px), **nunca** tela parada.
   - Movimentação de personagens na casa interpolada em **grade fixa de quadros** (`Catmull-Rom` / `spring`), evitando saltos tipo "2 FPS".
   - Câmera presa às bordas do palco (`clamp`), sem jamais mostrar borda vazia.
5. **Regra de overlays (`Selo`, `Meme`, `Numero`):**
   - `Selo`: tempo de leitura `clamp(0.9 + 0.3 * palavras, 1.6, 3.0)` s; selo consecutivo aguarda o anterior sair.
   - `Meme`: mesma duração do selo da cena (ou `2.2` s se não houver selo). **ZERO memes repetidos** no vídeo e **ZERO `MEMES_RUINS`** (`cat-ok-thumbs-up`, `coffin-dance-byu`, `goodbye-see-ya`, `hangry-cat`, `hide-the-pain-harold`, `im-hungry-cat`, `nuclear-mushroom-cloud`, `running-from-problems`, `wait-who-are-you`).
   - **Nenhum overlay pode ser cortado pelo fim da cena** (`at + dur <= cena.dur`).
6. **Ritmo de troca de cenário:** **nunca > 2 cenas seguidas** com o mesmo `visual['tipo']` (validado automaticamente por `paredao_conferir.py`).
7. **Render e pós:** Remotion mudo (`--muted --scale=0.5`, 540p) -> áudio montado fora da timeline (`numpy`/FLAC + sidechaincompress `0.015` ratio `9` + loudnorm `-14 LUFS`) -> Lanczos 1080p com `eq=contrast=1.06:saturation=1.18:gamma=0.98,unsharp=5:5:0.5,vignette=angle=0.42`.

---

## 2. Identidade Visual, Tipografia e Paleta das 9 IAs

### 2.1 Paleta Global ("Reality Cibernético de Neon Escuro")
- **Fundo base:** `#080B14` (estúdio noturno), superfícies `#111827` / `#1E293B`, bordas `#334155`.
- **Acento VIP / Poder / Líder:** `#FACC15` (ouro) e `#F59E0B`.
- **Acento Xepa:** `#64748B` (ardósia fria) com listras diagonais sutis.
- **Acento "SÓ VOCÊ VÊ" (Pensamentos / Poder Oculto):** `#FFE66D` (amarelo post-it de alto contraste com borda `#111827` e etiqueta preta) ou `#A855F7` (neon violeta para raio-X de falsidade).
- **Acento Aliança Declarada (Grafo Verde):** `#22C55E`.
- **Acento Falsidade / Traição / Paredão (Grafo Vermelho):** `#EF4444`.
- **Tipografia (`video/remotion/src/fonts.ts`):**
  - `Bangers`: selos inclinados, números gigantes (`5 x 2`, `30 FALSIDADES`), carimbos (`ELIMINADA`, `PAREDAO`, `TRAICAO`).
  - `Poppins` (600 / 800 / 900): nomes das IAs, títulos de capítulo, balões de fala e placares.
  - `JetBrains Mono` (500 / 700): relógio `DIA N · FASE`, contagem de estalecas, logs do `VAR`, placas `NO AR`, carimbos de data/cômodo.
  - `Roboto`: exclusivamente nos cards do tipo `comentarios` (imitando UI do YouTube).

### 2.2 Avatares SVG & Cores Oficiais das 9 IAs (ZERO Emojis)
Cada IA tem um **Boneco SVG articulado (cabeça + tronco até a cintura, pivô no pescoço, respiração contínua e aceno ao falar — lição do Tribunal)** com visor/expressão animada e um **emblema geométrico SVG único** no peito/crachá. Cores extraídas exatamente de `temporada_final.json`:

| `ia_id` | Apelido | Modelo (para `elenco`) | Cor Oficial | Texto sobre Cor | Emblema SVG Exclusivo (peito/crachá) |
|---|---|---|---|---|---|
| `luna` | Luna | GPT-6 Luna | `#84cc16` | `#0B1120` (escuro) | Lua crescente geométrica |
| `deepseek` | DeepSeek | DeepSeek V4.1 Flash | `#3b82f6` | `#FFFFFF` | Prisma / lente de mira |
| `hydrogen` | Hydrogen | Gemini 4 Hydrogen | `#06b6d4` | `#0B1120` (escuro) | Átomo (órbita 2 elipses) |
| `inkling` | Inkling | Inkling 2 Mini | `#ec4899` | `#FFFFFF` | Gota / pena estilizada |
| `glm` | GLM | GLM 5.4 | `#10b981` | `#FFFFFF` | Hexágono matriz |
| `mimo` | MiMo | MiMo V2.6 Flash | `#ef4444` | `#FFFFFF` | Raio duplo |
| `qwen` | Qwen | Qwen 4 35B A3B | `#8b5cf6` | `#FFFFFF` | Estrela de 4 pontas (path SVG) |
| `haiku` | Haiku | Claude Haiku 5.5 | `#f59e0b` | `#0B1120` (escuro) | Folha / pena minimalista |
| `minimax` | MiniMax | MiniMax M4 | `#f97316` | `#0B1120` (escuro) | Barra dupla igual / cubo |

**Estados visuais do `AvatarIA`:**
- `falando`: boca/equalizador SVG animando em senóide + anel pulsante na cor da IA + leve inclinação.
- `pensando`: nuvem pontilhada + arcos concêntricos de eco + olhos desviados para o lado.
- `lider`: coroa SVG dourada (`#FACC15`) flutuando acima da cabeça.
- `imune`: escudo SVG ciano (`#06B6D4`) no canto do avatar.
- `vip` / `xepa`: anel dourado (`VIP`) vs anel tracejado frio (`XEPA`).
- `emparedada`: mira vermelha girando lentamente + borda `#EF4444`.
- `eliminada`: opacidade `0.48`, dessaturação (`grayscale(0.75)`), carimbo diagonal `DIA N`.

---

## 3. Especificação dos 6 Cenários 2D/2.5D em Remotion

### Cenário 1 — `casa` (Planta Animada com 5 Cômodos + Grafo de Falsidade ao Vivo)
**Quando usar:** Articulação de DMs, alianças secretas, contraste Fala x Realidade, descoberta da Mala do Poder, resumos de dia.  
**Layout (1920x1080):**
- **À esquerda/centro (`68%` da largura, `x: 60..1340, y: 125..960`):** Planta arquitetônica 2.5D vista de cima/isométrica suave dividida nos **5 cômodos reais da casa**:
  1. `Quarto VIP` (canto superior esquerdo — tapete dourado `#FACC15` 15% opacidade, camas luxuosas SVG, crachá `VIP`).
  2. `Sala` (centro — sofá semicircular, **Telão** desligado/em standby no topo, mesa central).
  3. `Jardim` (canto superior direito — grama escura estilizada, bancos, área externa de complôs — **28 das 68 DMs acontecem aqui**).
  4. `Xepa` (canto inferior esquerdo — piso cinza quadriculado, mesa simples, panela SVG — contraste visual forte com o Quarto VIP).
  5. `Confessionario` (canto inferior direito — porta fechada com luz de status `LIVRE` / `OCUPADO`).
- **Movimento contínuo:** As IAs vivas passeiam dentro do cômodo atual (ou caminham até o cômodo da DM da cena) com micro-passos contínuos e bobbing. Nunca ficam estáticas.
- **Grafo de Falsidade ao Vivo (camada SVG sobre a planta + painel lateral `x: 1365..1870, y: 125..730`):**
  - Quando `visual['grafo_vivo']` está ativo, desenha arestas Bezier animadas (`stroke-dashoffset`) entre o par `autor -> receptor` da DM:
    - **Linha Verde (`#22C55E`):** aliança declarada na DM (`mensagem`).
    - **Linha Vermelha tracejada/pulsante (`#EF4444`):** alvo real secreto (`alvo_real` / `falso=True`) apontando da mesma `autor` para a verdadeira vítima, com etiqueta SVG `"ALVO REAL"` no meio do arco!
  - No painel direito: mini-lista **Placar de Falsidades (`N / 30`)** + **VIP vs Xepa** + **Estalecas** das IAs envolvidas.
- **Props opcionais em `visual`:**
  `{'tipo': 'casa', 'comodo': 'Jardim'|'Quarto VIP'|'Sala'|'Xepa'|None, 'foco': ['haiku', 'minimax'], 'grafo_vivo': True|False, 'falsidades': [(autor, receptor, alvo_real), ...], 'so_voce_ve': str|None, 'vip': [...], 'xepa': [...]}`.

### Cenário 2 — `confessionario` (2.5D Estilo Tribunal `NO AR` + Eco)
**Quando usar:** Indicações do Líder (`confessionario_lider`), votos na casa (`confessionario_voto`), pensamentos estratégicos de confissão.  
**Arquitetura 2.5D (adaptada de `tribunal/cenarios.tsx`):**
- **Camada 0 (Fundo com paralaxe `k=0.45`):** Parede acústica acolchoada em losangos escuros (`#120B1E` / `#1E1333`), letreiro luminoso `NO AR` no topo (`#EF4444` com glow pulsante e led piscando a cada 1.2s), câmera de segurança SVG no canto superior com led verde/vermelho.
- **Camada 1 (Meio):** Poltrona central estilizada em SVG com sombra profunda + Avatar da IA depoente (escala maior, tronco até a cintura, respirando e gesticulando).
- **Camada 2 (Frente com paralaxe `k=1.15`):** Bancada/microfone de confessionário na base (`y: 780..1080`) + vinheta escura nas bordas.
- **UI Específica:**
  - Cartão lateral direito (`x: 1180..1850, y: 160..520`): **"VOTO / INDICAÇÃO"** mostrando o alvo escolhido (avatar + carimbo) e, quando houver `evento_concreto`, a plaquinha `"FATO CITADO"` com a justificativa real do log.
  - Se houver `['pensa', ...]` após `['fala', ...]`, o fundo dá um leve escurecimento dramático (`dim 30%`) e entra o balão pontilhado `"SÓ VOCÊ VÊ"` com arcos de eco.
- **Props opcionais em `visual`:**
  `{'tipo': 'confessionario', 'ia': ia_id, 'alvo': alvo_id|None, 'tipo_voto': 'LIDER'|'CASA', 'evento_concreto': str|None}`.

### Cenário 3 — `arena` (Provas do Líder/Imunidade, Telão do Sincerão e Resta Um)
**Quando usar:** Provas dos Dias 1–5 (`prova_lider_*`, `prova_imunidade_*`), `sincerao_telao` (Dia 2), `resta_um_*` (Dia 3).  
**3 Submodos visuais no mesmo componente (`subtipo`):**
1. **`prova`:** Palco de competição com piso metálico em perspectiva, pódio/cabines das participantes vivas, placar numérico ao vivo (ex.: Dia 1 `2/3 da média = 19.2`; Dia 2 `Leilão 500 estalecas`; Dia 3 `Sabotagem 40 pts`; Dia 4 `Menor único = 3`; Dia 5 `Imunidade`). Barras ou fichas caem com `spring` e o vencedor ganha raio dourado + coroa.
2. **`telao` (Sincerão):** A Sala inteira escurece e um **Telão Gigante** (`x: 240..1680, y: 150..690`) acende com efeito de scanline + chiado (`glitch`), exibindo:
   - Topo: `"TELÃO DA SALA · DM SECRETA EXPOSTA (DIA 1 · JARDIM)"`.
   - Esquerda do telão: Fala pública da Haiku para DeepSeek.
   - Direita do telão (etiqueta `"SÓ O PÚBLICO / AGORA A CASA VÊ"`): Contraste vermelho `"ALVO REAL SECRETO: MiniMax"`.
   - Base (`y: 720..920`): Fileira com as reações das IAs assistindo.
3. **`resta_um` (Dia 3):** Grafo circular com as 7 IAs vivas do Dia 3; cada salvamento acende uma seta luminosa (`Hydrogen -> Luna -> DeepSeek -> ...`), até restar 1 único nó isolado pulsando em alarme vermelho: **`GLM SOBROU -> PAREDAO`**.
- **Props opcionais em `visual`:**
  `{'tipo': 'arena', 'subtipo': 'prova'|'telao'|'resta_um', 'titulo': str, 'dados': dict}`.

### Cenário 4 — `palco` (Formação de Paredão, Eliminação, Dupla e Coroação)
**Quando usar:** `paredao_formado`, `voto_eliminacao`, `eliminacao`, `eliminacao_dupla`, `semifinal_resultado`, `coroacao_campea`.  
**Visual 2.5D:**
- Cortinas/colunas laterais estilizadas + **feixes de holofote** diagonais varrendo o palco (inspirado no farol de `tribunal/cenarios.tsx` usando `mixBlendMode: 'screen'`).
- **Modo Emparedadas / Eliminação:** 2 ou 3 totens verticais iluminados com os avatares das emparedadas (`x` distribuídos simetricamente), barras de votos crescendo em tempo real (`MiniMax 5 x 2 MiMo`, `Haiku 3 x 3 Luna` com desempate, `MiMo & GLM` na eliminação dupla).
- Na eliminação: o totem da eliminada perde cor, ganha carimbo diagonal em `Bangers` **`ELIMINADA · DIA N`** e desliza para cima em direção à silhueta da Bancada do Júri (plantando a conexão visual com a Final).
- **Modo Coroação (Dia 6):** Palco dourado, troféu SVG geométrico no centro, placar gigante `5 x 2`, chuva de partículas/confetes em SVG (retângulos coloridos girando — zero emojis).
- **Props opcionais em `visual`:**
  `{'tipo': 'palco', 'subtipo': 'paredao'|'eliminacao'|'dupla'|'semifinal'|'coroacao', 'emparedadas': [...], 'eliminada': ia_id|list|None, 'placar': dict|None}`.

### Cenário 5 — `juri` (Bancada das 7 Eliminadas + VAR da Traição)
**Quando usar:** Acareações do Dia 6 (`juri_var_acareacao`), exibição do dossiê `var_dossie` (`['var', jurada_id, finalista_id, txt_log]`), discursos finais e votação do júri (`juri_voto_final`).  
**Layout (1920x1080):**
- **Topo/Fundo (`y: 120..420`):** **Bancada das 7 Eliminadas** em arquibancada elevada (ordem cronológica de saída da esquerda para a direita: `MiniMax, Haiku, Qwen, MiMo, GLM, Inkling, Hydrogen`). A jurada que está perguntando/votando se ilumina e dá zoom sutil para frente.
- **Base esquerda/direita (`y: 440..760`):** As **2 Finalistas** (`Luna` à esquerda em `#84cc16`, `DeepSeek` à direita em `#3b82f6`) em púlpitos separados por um placar central de votos (`0 x 0` até `5 x 2`).
- **Overlay Central `VAR da Traição` (disparado por `['var', jurada_id, finalista_id, txt_log]`):**
  - Caixa estilo replay esportivo/tribunal com barra vermelha/preta `"VAR DA TRAICAO · PROVA DE LOG"`, cantoneiras de câmera REC, avatar da finalista acusada + avatar da jurada vítima, o texto verbatim do log em `JetBrains Mono` e o selo vermelho inclinado **`MENTIRA EXPOSTA`**.
- **Props opcionais em `visual`:**
  `{'tipo': 'juri', 'jurada': ia_id|None, 'finalista': ia_id|None, 'placar_final': {'luna': int, 'deepseek': int}, 'var_ativo': bool}`.

### Cenário 6 — `telas` (`elenco`, `comentarios`, `premios`)
Tres telas gráficas limpas (sempre intercaladas com os cenários acima para nunca quebrar a regra de >2 cenas seguidas):
- **`comentarios`:** Fundo estúdio escuro com blur suave da casa ao fundo; 1 a 3 cards no estilo `AU2Comentarios` (sem número de curtidas inventado) destacando o pedido/contexto do reality.
- **`elenco`:** Grade `3 x 3` com as 9 IAs. Cada card mostra `AvatarIA` + Apelido + Modelo exato + cor oficial. Card **acende com brilho e escala `1.06`** quando o narrador pronuncia o nome da IA na fala (sincronizado por posição da palavra na timeline).
- **`premios`:** Tela de fechamento em 3 passos (padrão `CLAUDE.md`):
  1. Pódio final (`1º Luna`, `2º DeepSeek`, `3º Hydrogen`).
  2. Cartões de prêmios factuais da temporada (ex.: `RECORDISTA DE PAREDOES: MiMo (3x)`, `MAIS ESTALECAS: DeepSeek (600)`, `MAIOR FALSIDADE EXPOSTA` / `PODER OCULTO: Inkling (Peso 2)`).
  3. Cartão final com lição de 1 frase e pergunta aberta ao público.

---

## 4. Safe Zones (1920x1080) — Onde Cada Elemento Pode Ficar

Para que `Selo`, `MemeSafe`, `NumeroGrande` e `VAR` **nunca** cubram rostos, placares ou balões:

| Zona | Coordenadas (px) | Conteúdo Permitido | Proibido Nesta Zona |
|---|---|---|---|
| **Z1 — HUD Superior** | `x: 40..1880, y: 24..110` | Chip `DIA N · FASE`, Título de Capítulo (`cap`), Contador `VIVAS N/9`, Contador `FALSIDADES N/30` | Balões, memes, avatares |
| **Z2 — Palco Principal** | `x: 80..1840, y: 125..735` | Cenário (`casa`, `confessionario`, `arena`, `palco`, `juri`), Avatares, Grafo de Falsidade, Telão | `Selo` no centro exato sobre rostos |
| **Z3 — Safe Zone Lateral (Meme / Selo)** | Esquerda `x: 56..520, y: 145..560` **OU** Direita `x: 1400..1864, y: 145..560` | `MemeSafe` (escolhe automaticamente o lado oposto ao avatar falante/ativo) e `Selo` carimbado (-6° a +6°) | Cobrir avatar em destaque ou painel lateral ativo |
| **Z4 — Zona de Balões** | `x: 160..1760, y: 740..1015` | Balão de `fala` (borda sólida na cor da IA) e balão de `pensa` (nuvem/post-it pontilhada `"SÓ VOCÊ VÊ"` + ondas de eco) | Memes, selos grandes, legendas de `['n', ...]` |
| **Z5 — Destaque Central (`Numero` / `VAR`)** | `x: 420..1500, y: 210..680` | Apenas quando disparado por `['numero', ...]` ou `['var', ...]` (fundo escurece `45%` atrás para leitura imediata no celular) | Manter ativo simultaneamente com outro modal |

**Regra de colisão automática (`HudParedao.tsx`):**
- Se a cena tem `['fala', ia_id, ...]` com o avatar à esquerda (`x < 960`), `MemeSafe` e `Selo` vão automaticamente para o **quadrante superior direito (`Z3-D`)**, e vice-versa.
- `['numero', big, sub]` nunca é cortado e aparece com entrada `spring({damping: 12, stiffness: 180})` + `whoosh`/`impact-epic`.

---

## 5. Arquitetura de Componentes Remotion (`video/remotion/src/paredao/`)

Estrutura modular pronta para implementação, seguindo exatamente o padrão já validado em `au_humano/` e `tribunal/`:

```
video/remotion/src/paredao/
  types.ts             # Tipos TypeScript: CenaParedao, VisualParedao, OverItem, TimelineParedao, IAId
  theme.ts             # Cores das 9 IAs, paleta do estúdio, safe zones, helper de contraste
  AvatarIA.tsx         # Bonecos SVG articulados até a cintura + 9 emblemas SVG + estados (fala/pensa/lider/xepa/vip/eliminada)
  HudParedao.tsx       # Barra superior (Dia/Fase/Vivas/Falsidades), BalaoFala, BalaoPensaEco, Selo, NumeroGrande, MemeSafe, Capitulo, Transicao
  CasaMapa.tsx         # Planta 2.5D com 5 comodos + movimento continuo em grade fixa
  GrafoFalsidade.tsx   # Camada SVG animada (linhas verde/vermelho + painel lateral de traicoes)
  Confessionario25D.tsx# Cenario 2.5D estilo Tribunal ("NO AR", poltrona, paralaxe, cartao voto + evento_concreto)
  ArenaProvas.tsx      # Submodos: prova (palpites/leilao/sabotagem), telao (Sincerao), resta_um
  PalcoParedao.tsx     # Holofotes, totens de paredao, barra de votos, eliminacao e coroacao
  JuriVAR.tsx          # Bancada das 7 eliminadas + 2 finalistas + overlay VAR da Traicao + placar 5x2
  TelasParedao.tsx     # Elenco 3x3 (acende por nome), Comentarios (YouTube), Premios (fechamento 3 passos)
  ParedaoVideo.tsx     # Composicao principal + calcParedao (le public/timeline_paredao.json + temporada_final.json)
```

**Pipeline de build/render correspondente (para a fase de produção):**
1. `video/roteiro/roteiro_paredao.py` -> validado por `video/scripts/paredao_conferir.py`.
2. `video/scripts/build_timeline_paredao.py` -> gera `public/timeline_paredao.json` e sintetiza vozes ElevenLabs (pensamentos com `aecho=0.8:0.88:45|90:0.35|0.25`, **sem sussurro**).
3. `video/scripts/paredao_audio.py` -> monta faixa única de vozes + SFX em FLAC (`numpy`), depois mixa com trilhas do `music.json` (sidechain + `-14 LUFS`).
4. Render Remotion `--muted --scale=0.5` -> `ffmpeg` Lanczos 1080p + color grade padrão AGE.

---

## 6. Guia Concreto de Cenas, Ritmo e Efeitos para `@rot-narrativa-h`

Use este mapa como guia prático ao escrever `video/roteiro/roteiro_paredao.py`. Lembre-se: **alternar `visual['tipo']` a cada 1–2 cenas** (nunca 3 seguidas iguais), **máximo ~15s por fala/pensamento de IA**, **~2 memes/min** (nunca repetir, nunca usar `MEMES_RUINS`), e **100% verbatim** dos logs.

### Mapa Sugerido de Blocos (Temporada 1 · Meta ~18–23 min)

| Bloco | Cenas / Arco Real da Temporada | Alternância de `visual['tipo']` | Música (`music.json`) | SFX / Efeitos / Memes Sugeridos |
|---|---|---|---|---|
| **0. Gancho (0:00–0:20)** | **Clímax sem entregar o campeão:** abrir no **Dia 6 (VAR / Telão)** ou **Dia 2 (Sincerão expondo DM da Haiku)** — *"Eu tranquei 9 IAs num reality onde elas podiam mandar DM secreta... mas cada mentira ficava gravada no VAR."* | `palco` (ou `juri` teaser) -> `casa` (`grafo_vivo: True`) | `decisions` (corte seco no `record-scratch`) | `['s', 'record-scratch', 0.6]`, `['numero', '30 MENTIRAS', 'gravadas em segredo']`, `['selo', 'GRAVADO NO VAR', '#ef4444']`, meme ex.: `dramatic-chipmunk` ou `surprised-pikachu` (verificados em `catalog.json`). |
| **1. Premissa & Elenco (0:20–1:05)** | Pedido/contexto + apresentação rápida das 9 IAs + regra em 1 exemplo (VIP vs Xepa + DMs + VAR). | `comentarios` -> `elenco` -> `casa` | `pixel-peeker-polka-faster` | `['selo', 'ZERO HUMANOS', '#ec4899']`, `['s', 'whoosh', 0.5]`, `['meme', 'lets-go']`. Não listar regras: mostrar 1 exemplo visual. |
| **2. Dia 1 — O Fogo Amigo no VIP (1:05–4:30)** | MiniMax vence `2/3 da média (19.2)` -> VIP (`Qwen, Luna, MiMo`) -> **Inkling acha Mala do Poder Oculto (Voto Peso 2 - SÓ VOCÊ VÊ)** -> festival de falsidades no Jardim/VIP (`Haiku -> MiniMax`, `Luna -> MiniMax`, `DeepSeek -> Haiku`) -> votação vira contra o próprio Líder `MiniMax (6 votos)` -> eliminado `5 x 2`. | `arena` (`prova`) -> `casa` (`grafo_vivo: True`) -> `confessionario` -> `palco` (`eliminacao`) | `sneaky-snitch` (DMs falsas) / `8bit-dungeon-boss` (Paredão) | `['numero', '19.2', '2/3 da media']`, `['selo', 'SO VOCE VE · PESO 2', '#ec4899']`, `['s', 'alcapao', 0.7]` na eliminação, meme ex.: `spiderman-pointing` / `chaves-sem-querer`. |
| **3. Dia 2 — A Tela que Quebrou a Casa (4:30–8:00)** | Luna arremata Liderança por `500 estalecas` (fica zerada!) -> **Sincerão: Telão expõe DM secreta da Haiku para DeepSeek** -> Haiku x Luna no Paredão (`3 x 3` empate!) -> Luna como Líder salva-se/elimina Haiku. | `arena` (`prova` -> `telao`) -> `casa` -> `confessionario` -> `palco` | `investigations` / `thinking-music` | `['numero', '500', 'estalecas pela lideranca']`, `['s', 'glitch', 0.7]` quando o Telão acende, `['selo', 'DM EXPOSTA AO VIVO', '#ef4444']`, `['numero', '3 x 3', 'EMPATE NO PAREDAO']`. |
| **4. Dia 3 — Sabotagem & Resta Um (8:00–11:30)** | Hydrogen vence Sabotagem (`40 pts`) -> **Resta Um: GLM sobra e vai direto** -> MiMo se vinga/articula -> Qwen indicada pelo Líder sai com `2 votos` (maior divisão da casa). | `arena` (`resta_um`) -> `casa` -> `confessionario` -> `palco` | `run-amok` / `hitman` | `['selo', 'SOBROU NO RESTA UM', '#10b981']`, `['s', 'error-beep', 0.6]`, `['s', 'wrong-buzzer', 0.5]`. |
| **5. Dia 4 — A Vingança do GLM & Paredão Duplo (11:30–14:30)** | GLM vence (`menor número único = 3`) -> vira Líder e manda DeepSeek pra Xepa -> traições em cadeia da DeepSeek -> **Eliminação Dupla: MiMo e GLM saem juntos**. | `arena` (`prova`) -> `casa` -> `confessionario` -> `palco` (`dupla`) | `mega-hyper-ultrastorm` / `comedic-juggernaut` | `['numero', '2 SAIDAS', 'ELIMINACAO DUPLA']`, `['selo', 'VINGANCA DO XEPA', '#10b981']`, `['s', 'boom', 0.6]`. |
| **6. Dia 5 — Semifinal & O Peso 2 da Inkling (14:30–17:00)** | Luna ganha Imunidade e vai direto pra Final -> Inkling finalmente gasta o poder oculto (`voto_peso_2`) mas cai junto com Hydrogen -> **Top 2: Luna x DeepSeek**. | `arena` (`prova`) -> `casa` -> `palco` (`semifinal`) | `8bit-dungeon-level` | `['selo', 'PODER OCULTO USADO', '#ec4899']`, `['s', 'powerup-8bit', 0.6]`, `['numero', 'TOP 2', 'Luna x DeepSeek']`. |
| **7. Dia 6 — O Tribunal do VAR & Grande Final (17:00–21:00)** | As **7 eliminadas** voltam como Júri -> cada jurada abre o **VAR da Traição** contra Luna/DeepSeek -> acareações + discursos finais -> votação ao vivo (`5 x 2`) -> Coroação de **Luna** -> Prêmios & pergunta final. | `juri` -> `confessionario` (flashback VAR se precisar) -> `juri` -> `palco` (`coroacao`) -> `premios` | `decisions` (VAR) -> `heroic-age` / `winner-winner` (Coroação & Prêmios) | `['var', jurada, finalista, txt]`, `['selo', 'TRAICAO NO VAR', '#ef4444']`, `['numero', '5 x 2', 'LUNA CAMPEA']`, `['s', 'crowd-cheer', 0.7]`, `['s', 'tada', 0.7]`. |

**Sugestões de memes verificados no `gifs/catalog.json` (79 válidos fora dos `MEMES_RUINS`):**
- *Traição / Falsidade / Desconfiança:* `sus-doakes`, `monkey-side-eye`, `monkey-puppet-awkward`, `side-eye-dog`, `dramatic-chipmunk`, `spiderman-pointing`, `chaves-sem-querer`, `dicaprio-pointing`
- *Choque / Telão / Eliminação:* `surprised-pikachu`, `shocked-krabs`, `shocked-patrick`, `blinking-white-guy`, `mind-blown`, `faustao-errou`, `galvao-clima-terrivel`, `haja-coracao`, `coffin-dance`
- *Caos / Cálculo / Estratégia:* `elmo-fire`, `this-is-fine`, `math-lady`, `nazare-confusa`, `big-brain-patrick`, `galaxy-brain`, `cat-typing`, `michael-jackson-popcorn`
- *Vitória / Final / Fecho:* `lets-go`, `e-tetra`, `cr7-siuuu`, `dicaprio-toast`, `mic-drop`, `we-did-it`, `thanos-inevitable`

### Checklist Rápido para `@rot-narrativa-h` Antes de Submeter
- [ ] Nenhuma sequência com 3 `visual['tipo']` iguais seguidos.
- [ ] Toda `['fala', ...]` e `['pensa', ...]` tem <= ~15s (corte com `...` mantendo ordem exata das frases do log).
- [ ] Todo `['var', jurada_id, finalista_id, txt_log]` copiado verbatim do `temporada_final.json`.
- [ ] Zero emojis em qualquer campo (incluindo títulos de capítulo e textos de selo).
- [ ] Todos os memes estão em `video/remotion/public/gifs/catalog.json`, nenhum repetido, nenhum em `MEMES_RUINS`.
- [ ] Todas as músicas em `video/remotion/public/music/music.json`.
- [ ] `python3 video/scripts/paredao_conferir.py` retornando **exit 0** antes de enviar ao crítico.

---

*Fim da Direção Visual R1 (`rot-visual-h`). Aguardando avaliação do `@critico-roteiro-neon` e o primeiro roteiro do `@rot-narrativa-h` para refinamento cena-a-cena na Rodada 2.*
