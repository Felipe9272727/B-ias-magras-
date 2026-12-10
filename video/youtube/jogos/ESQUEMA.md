# OS JOGOS DA INFÂNCIA — esquema do roteiro e da timeline (contrato entre roteiro, montagem e composição)

## Arquivos
- Partida (fonte única da verdade): `jogos/logs/partida_oficial.json` (seed 23; eventos com `seq`, `jogo`, `rodada`, `tipo`).
  Chaves de `posicoes`/`formas`/`placar` no log são NOMES ("HY4 Flash"); a composição aceita nome ou id em qualquer campo de IA.
- Vozes: `jogos/vozes.json`. Design do jogo: `jogos/DESIGN.md`.
- Roteiro: `video/youtube/jogos/roteiro_jogos.py` → `CENAS`, `TITULO`. O texto vem de `gerar_storyboard.py` (fonte única);
  o roteiro só converte os itens e põe o estado de cada visual (do log). `python3 video/youtube/jogos/roteiro_jogos.py` lista as cenas.
- Montagem: `video/scripts/build_timeline_jogos.py` (base: o builder do Porão; vozes de `jogos/vozes.json`, cache por sha1 em
  `public/jogos/voz`, -16 LUFS, eco nos pensamentos). Flags `--contar`, `--sem-voz`, `--checar-cota`, `--scribe "texto" voz`.
  Grava `public/timeline_jogos.json`.
- Composição: `video/remotion/src/jogos/JogosVideo.tsx` (export `JogosVideo`, `calcJogos`, `calcJogosExemplo`).
  Composições no Root: `JogosVideo` (lê `timeline_jogos.json`) e `JogosExemplo` (lê `timeline_jogos_exemplo.json`, 17 cenas
  com dados reais da partida, cobre todos os tipos). Render/áudio: `video/scripts/jogos_*.{sh,py}` (usam `cenas[].dur` e
  `cenas[].audio`, como no Porão).

## Elenco (ids fixos; ordem = faixa na batatinha e ordem do HUD)
haiku · sonnet · qwen · luna · mimo · glm · deepseek · minimax · inkling · gemma · ember · hy4flash
(nomes na tela: Haiku, Sonnet, Qwen, Luna, MiMo, GLM, DeepSeek, MiniMax, Inkling, Gemma, Ember, HY4 Flash).
Partida oficial: jogo 1 cai Sonnet, GLM, DeepSeek (rodada 4) · jogo 2 ninguém · jogo 3 cai o time da Gemma (Gemma, Ember,
Haiku, Qwen) · jogo 4 caem HY4 Flash (1 x 19 da MiniMax) e MiMo (0 x 20 da Inkling) · jogo 5 ninguém (Inkling acertou os 10
vidros) · final (ideia de @Nitsu_edits): Inkling fora da zona no turno 7, Luna leva 2 balões no turno 8 → MiniMax campeã,
cofrinho R$ 11.000.

## Formato do roteiro
```python
def cena(id, jogo, visual, itens, **k):  # k: cap='TÍTULO-HISTÓRIA', musica='id', entrada='giz'|'giz_esq'|'zoom'|'bandeirinha'|'moeda', rodada=n, hud={...} ou sem_hud=True
CENAS = [cena('abre_final', 6, {...visual...}, [...itens...], musica='...'), ...]
```
`jogo` 0 = abertura (sem HUD), 1..6 = jogo (o 6 é a final).

### Itens (na ordem em que acontecem; a montagem calcula os tempos)
Mesmos nomes do Porão:
- `['n', 'texto']` — narração (voz do canal). Vira `audio` + `{tipo:'narra'}` (ícone de onda no canto).
- `['fala', ia, 'texto da tela', 'texto da voz', seq?]` — fala COPIADA do log (pode cortar com "..."). Balão com o texto original;
  a voz lê a versão com acentos e números por extenso (o roteiro gera com `para_voz`).
- `['pensa', ia, 'tela', 'voz', seq?]` — pensamento COPIADO do log. Nuvem com "SÓ VOCÊ VÊ" + voz com ECO (nunca sussurro).
- `['selo', 'TEXTO', '#cor']` — selo (tempo de leitura). Sem emoji. Contraste fala x realidade ("DISSE 15 · ESCONDEU 16").
- `['meme', 'id']` — GIF de `public/gifs/catalog.json`; fica o tempo do selo anterior. Nunca repetir no vídeo.
- `['numero', 'GRANDE', 'pequeno']` — número-chave grande (pelo menos 1 por parte).
- `['segredo', 'TEXTO']` — "CADERNO DO INSPETOR · SÓ VOCÊ VÊ" (o espectador sabe antes das IAs: música secreta, vidro forte...).
- `['acao', ia, 'estado']` — expressão daqui até o fim da cena (normal falando pensando susto morta sorriso brava apontando
  cochichando desconfiada chorando).
- `['efeito', 'nome']` — `tremor` | `flash` | `moedas` (chuva) | `apito` ("PRIIIII!") | `vira` (Inspetor vira, olho vermelho,
  LUZ VERMELHA — na batatinha a câmera vai nele) | `desvira` (LUZ VERDE) | `quebra` (vidro/biscoito quebra AGORA) |
  `revela` (abre a mão das bolinhas AGORA) | `queda` (alçapão do cabo abre AGORA).
- `['s', 'sfx', vol]` — efeito sonoro. `['p', segundos]` — pausa.
Novos:
- `['voz', ia, 'texto']` — só a voz da IA, sem balão (ex.: a técnica do biscoito, que já está escrita na tela).
- `['ataque', k]` — o balão d'água k do visual `final` sai agora (chega 14 quadros depois). `['premio', k]` — o cartão k do placar entra agora.
- `['elimina', ia, 'motivo', valor?]` — ELIMINAÇÃO: o Inspetor entra com a placa "ELIMINADA · NOME · motivo" (quem cai até
  40 quadros depois entra na MESMA placa: "ELIMINADAS"), a pessoa cai do jeito do jogo (alçapão na batatinha/close, fica
  cinza chorando no gude/biscoito, despenca no cabo e na ponte, pino riscado na final), moedas voam dela até o PRÊMIO do HUD,
  VIVAS cai 1 e o rosto ganha X. `valor` = cofrinho depois dela (do log, `eliminacao.cofrinho`); sem ele soma 1000.
  Duração mínima 84 quadros (a placa tem que dar para ler).
- `['contador', 'TEXTO', valor]` — piada recorrente no canto de baixo à esquerda (lousa com o número virando; fica até o
  fim da cena; só o último da cena aparece). Ex.: `['contador', 'CONTAS QUE DERAM ERRADO', 3]`.
  Com 4º campo numérico (`['contador', 'PASSOS DO INKLING', 10, 1]`) numa ponte com `anda`, conta de 1 a 10 junto com os passos.
- `['inscrito', 'nome', 'texto']` — "IDEIA DE @nome" (cartão de comentário com sino). Ex.: `['inscrito', 'Nitsu_edits', 'battle royale no pátio']`.

### Tipos de `visual` (campo `tipo`; um por jogo + telas)
- `batatinha` — pista com as 12 faixas fixas (ordem do elenco). `posicoes: {ia: metros}` (do log, 0..15), `antes?: {ia: metros}`
  (andam de `antes` para `posicoes` na luz verde, até o 1º `efeito vira` ou metade da cena), `pista?: 15` (o motor usa 15 m;
  a arte tem 18 — a escala é automática), `luz?: 'verde'|'vermelho'|'apagada'`, `inspetorGiro?: 0..1`, `eliminadas?: [ia]`
  (já caíram: não aparecem), `foco?: ia|[ia]` (câmera passeia nelas e só elas ganham nome), `rodada?`, `rodadas?: 7`.
  O Inspetor canta de costas e vira no `efeito vira`; quem tem `elimina` cai no alçapão; o cofrinho enche no prêmio.
- `biscoito` — close na mesa (a câmera segue a agulha) + câmera de reação redonda com a IA. `id`, `forma`
  ('círculo'|'triângulo'|'estrela'|'guarda-chuva', com ou sem acento), `progresso?: 0..1` (onde chega), `de?: 0..1`,
  `sucesso?` ("INTEIRO!") ou `quebrou?` ("QUEBROU!"; no `efeito quebra`/`elimina` ou a 78% da cena), `tecnica?` (texto do
  log, papel de caderno no canto) e `nota?` (carimbo "JUIZ: n/2").
- `cabo` — palco do pátio. `times: {esq: [ia], dir: [ia]}` (a 1ª é a capitã; até 6), `corda?: -1..1`, `perdedor?: 'esq'|'dir'`,
  `queda?: true` (o alçapão do perdedor abre no `efeito queda`/1º `elimina` do time/62% da cena; caem no poço de bolinhas),
  `placar?: ['TIME X', 'TIME Y']`, `estrategias?: {esq: 'ritmo', dir: 'segurar'}` (placas). Nomes só das capitãs e de quem cai.
- `gude` — duas no pátio frente a frente. `par: [ia, ia]` (esq, dir), `antes?: [n, n]` e `bolinhas?: [n, n]` (troca no
  `efeito revela`, ou a 55% se `revelar: true`), `esconde?: ia` (de quem é a mão), `escondidas?: n` (mão fechada com n),
  `palpite?: 'par'|'impar'`, `aposta?: n`, `fora?: ia` (de folga no banco). Depois do revela: quem ganhou sorri, quem perdeu assusta.
- `ponte` — `ordem: [ia]` (fila), `posicao: {ia: linha}` (0..9 na ponte, 10+ = chegou, -1/ausente = na fila; o lado vem das
  `placas` 'segura', ou `{linha, lado}`), `placas?: [[esq, dir] x10]` ('intacta'|'quebrada'|'segura'), `quebrando?: {linha, lado,
  quem}` (pula da linha anterior e cai no `efeito quebra`/`elimina`/40%), `destaque?: linha`, `anda?: {quem, de, ate, t0?, t1?}`
  (travessia animada: pula placa por placa de `de` até `ate`, -1 = fila, 10 = chegada; o vidro só fica marcado depois de pisado).
- `final` — grade 5x5. `turno`, `zona` (`zona_raio` do log: 2 = pátio todo, 1, 0 = só o centro; ou `{c,l,r}`),
  `posicoes: {ia: [linha, coluna]}` (1-based, como no log; duas na mesma casa ficam lado a lado), `golpes?: {ia: n}` (ANTES dos
  ataques da cena), `escondidas?: [ia]`, `mortas?: [ia]`, `itens?: {"l,c": 'estilingue'|'tampa'}` (do log), `ataques?: [{de, alvo,
  resultado, at?}]` (`at` = quadro em que o balão sai; resultado do log: 'acertou'|'errou'|'bloqueado pela tampa'|'longe demais'; um balão d'água por vez, SPLASH/ERROU/
  TAMPA!/LONGE DEMAIS em cima do alvo; cada acerto tira 1 coração na hora).
- `close` — conversa no cenário de um jogo (fundo desfocado) com a câmera indo em quem fala. `cenario?: 'patio'|'batatinha'|
  'cabo'|'gude'|'ponte'` (padrão pátio), `atores: [{id, estado?, cinza?, virada?}]` (até 6), `inspetor?: true | {estado, texto}`.
- `titulo` — lousa. Com `jogo: n`: "JOGO n DE 6" + ESTREIA + nome + `sub` (título-história, entre aspas) + `regra` + mini-exemplo
  animado do próprio jogo (`exemplo: false` desliga; use quando o jogo ainda não foi revelado, nome `???`). Sem `jogo`: `titulo` grande de giz + `sub?` (abertura/capítulo).
- `elenco` — "foto da turma": as 12 acendem uma a uma com plaquinha nome + traço. `ordem?`, `tracos?: {ia: 'PALAVRA'}`,
  `tempos?: {ia: quadro}` (a montagem pode pôr o quadro em que o narrador diz o nome). Câmera desliza de uma para a outra.
- `cofrinho` — close no porquinho enchendo: `antes?` → `valor` (contagem com moedas caindo), `rotulo?`, `quem?: [ia]`
  ("QUEM PAGOU" com os rostos). O valor grande já aparece; não precisa de `numero`.
- `placar` — fechamento: `vencedora` (pódio, coroa, confete, "CAMPEÃ"), `valor` (cofrinho), `premios: [{titulo, id, numero, at?}]`
  (até 6, em grade; com `at` cada cartão entra no seu quadro, senão abrem depois do `numero` da cena).

## Formato da timeline (`timeline_jogos.json`, gerado pela montagem)
```json
{"fps": 30, "cenas": [{"id": "...", "jogo": 1, "rodada": 4, "dur": 312, "cap": "TÍTULO"|null, "musica": "id"|null,
  "entrada": null, "visual": {...igual ao roteiro...},
  "hud": {"jogo": 1, "vivas": 12, "valor": 0, "eliminadas": [], "nome"?: "BATATINHA", "esconder"?: false},
  "over": [{"tipo": "fala"|"pensa"|"selo"|"meme"|"numero"|"segredo"|"acao"|"efeito"|"elimina"|"contador"|"inscrito"|"narra", "at": 0, "dur": 90, ...}],
  "audio": [{"src": "jogos/voz/abc.mp3", "at": 0, "vol": 1.0}]}]}
```
- `at`/`dur` em quadros, relativos ao início da cena. Campos: `fala/pensa {ia, texto}`, `selo {texto, cor}`, `meme {id, info:
  {file, width, height}}` (file = nome do .gif em public/gifs), `numero {texto, sub}`, `segredo {texto}`, `acao {ia, estado}`
  (dur até o fim da cena), `efeito {nome}`, `elimina {ia, motivo, valor?}`, `contador {texto, valor}`, `inscrito {nome, texto}`.
  `ia` pode ser id ou nome do log. `dur` ausente = até o fim da cena; nada passa do fim da cena.
- Tempos (como o builder do Porão): fala/pensa = (duração do áudio + 0,5 s); selo = tempo de leitura; meme = o do selo
  anterior (ou 66); numero 75; efeito 36; elimina ≥ 84; contador e acao até o fim da cena; `dur` da cena = máx(45, cursor + 12,
  fim do último overlay + 6).
- **HUD** (`hud` = estado no COMEÇO da cena): "JOGO n de 6 · NOME", VIVAS x/12, PRÊMIO R$ e os 12 rostinhos (X em quem
  caiu, quem fala em destaque). Cada `elimina` da cena atualiza sozinho (VIVAS −1 ~10 quadros depois, PRÊMIO quando as moedas
  chegam ~36 quadros depois). `jogo` 0 ou telas (`titulo`, `elenco`, `cofrinho`, `placar`) ficam sem HUD; `esconder: true` tira.
- `cap` → faixa de lousa "JOGO n / TÍTULO-HISTÓRIA" nos primeiros ~2,8 s (balões desviam dela).

## O que a composição faz sozinha
- Câmera sempre com deriva, voando até quem fala (zoom sem cortar cabeça, margem de 60 px), punch-in em selo/número,
  tremor em eliminação/queda/vidro. Cada cena tem a sua semente de câmera (enquadramento diferente mesmo com o mesmo tipo).
- Balões entram inteiros com a frase toda, a palavra da vez com marca-texto; nunca atrás do HUD, da placa do Inspetor,
  do contador, do capítulo, do selo ou do meme. Nomes das IAs na camada da tela (fora do zoom); quem tem balão não ganha rótulo.
- Animação contínua: respiração, reação de quem ouve (pulinho, susto com acusação/selo), Inspetor cantando/virando com olho
  vermelho, corda dando tranco, cofrinho enchendo, moedas da eliminada até o prêmio.
- Transições de 14 quadros com as duas cenas juntas (nunca quadro preto): giz apagando (padrão, alterna o lado), zoom
  (título/elenco/placar), bandeirinhas (quando o `jogo` muda), moeda (entra/sai do cofrinho). `entrada` força uma delas.
- Tudo desenhado em SVG (sem emoji). A composição não toca áudio (render `--muted`; o áudio é montado por `jogos_audio.py`).

## Conferência
- Tipos: `bash /data/data/com.termux/files/usr/tmp/svgtest/tscheck_jogos.sh` (strict, só src/jogos; o `tscheck.sh` do Porão segue igual).
- Prévia no CI: push na branch `jogos-prev` → `.github/workflows/jogos-prev.yml` (quadros de `video/remotion/jogos_quadros.txt`,
  composição de `jogos_comp.txt`, padrão `JogosExemplo`).
