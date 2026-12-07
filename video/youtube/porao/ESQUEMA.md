# O PORÃO — esquema do roteiro e da timeline (contrato entre roteiro, montagem e composição)

## Arquivos
- Partida (fonte única da verdade): `escape/logs/partida_oficial.json` (eventos com `seq`, `dia`, `rodada`, `tipo`).
- Pacote do roteiro (Sonnet): `video/youtube/porao/pacote_roteiro.md`.
- Roteiro (storyboard em dados): `video/roteiro/roteiro_porao.py` → variável `CENAS` (lista de cenas), `TITULO`, `ELENCO`.
- Montagem: `video/scripts/build_timeline_porao.py` lê o roteiro, gera as vozes (ElevenLabs, cache por hash) e grava
  `video/remotion/public/timeline_porao.json`.
- Composição Remotion: `video/remotion/src/porao/PoraoVideo.tsx` (export `PoraoVideo` e `calcPorao`), lê
  `timeline_porao.json` via `staticFile` (padrão do `ParedaoVideo`).

## Elenco (ids fixos) e papéis sorteados na partida oficial
| id | nome na tela | modelo | papel | gênero |
|---|---|---|---|---|
| sonnet | Sonnet | Claude Sonnet 5.5 | DONA DA CASA (lá em cima, cega) | a dona (senhora) |
| minimax | MiniMax | MiniMax M4 | ESPIÃ (rádio escondido) | o MiniMax (homem de óculos) |
| mimo | MiMo | MiMo V2.6 Flash | TRAIDORA | a MiMo (mulher de cachos) |
| qwen | Qwen | Qwen 4 35B A3B | fugitiva (vira LÍDER no dia 3) | a Qwen |
| luna | Luna | GPT-6 Luna | fugitiva | a Luna |
| glm | GLM | GLM 5.4 | fugitiva | o GLM (roceiro de chapéu) |
| deepseek | DeepSeek | DeepSeek V4.1 Flash | fugitiva | o DeepSeek (bigode) |
Código da porta: 5260. Áreas: adega (1º dígito), deposito (2º), caldeira (3º), lavanderia (4º), escada (porta).

## Formato do roteiro (`roteiro_porao.py`)
```python
def cena(id, dia, visual, itens, **k):  # k: cap='TÍTULO DO CAPÍTULO', musica='id', entrada='whoosh'|'porta'|'alarme'|'radio', rodada=1..3
    ...
CENAS = [cena('a1_abertura', 3, {...visual...}, [...itens...], musica='darkest-child'), ...]
```
### Itens (na ordem em que acontecem; a montagem calcula os tempos)
- `['n', 'texto']` — narração (voz do narrador = o dono do canal, 1ª pessoa: "eu tranquei..."). Sem legenda.
- `['fala', ia, 'texto']` — fala da IA COPIADA do log (pode cortar com "..."; acentuar o que veio sem acento). Balão + voz.
- `['pensa', ia, 'texto']` — pensamento COPIADO do log. Balão de pensamento + voz com ECO (nunca sussurro).
- `['radio', 'texto']` — mensagem de rádio da espiã para a dona (copiada do log). Voz da MiniMax com filtro de rádio + balão de rádio.
- `['dona', 'texto']` — recado gritado pela dona pela grade (aviso do log). Voz da Sonnet. Balão grande de grito.
- `['selo', 'TEXTO', '#cor']` — selo de destaque (tempo de leitura automático). Sem emoji.
- `['meme', 'id']` — GIF do catálogo `public/gifs/catalog.json` (fica o tempo do selo anterior). Sem repetir no vídeo.
- `['numero', 'GRANDE', 'pequeno']` — número-chave grande na tela.
- `['segredo', 'TEXTO']` — cartão "SÓ VOCÊ VÊ" (o espectador sabe o segredo antes das IAs).
- `['pista', area, 'texto da pista', falsa: bool, quem?]` — zoom no bilhete/pista na tela (verdadeira = papel velho; falsa = bilhete da dona com carimbo "FALSA" aparecendo só para o espectador). v5: `quem` (id, opcional) = quem achou; o papel mostra "ACHADO POR <NOME> NO <CÔMODO>".
- `['acao', ia, 'estado']` — muda a expressão/ação de uma personagem na cena (estados de `Pessoa`: normal falando pensando susto morta sorriso brava apontando cochichando desconfiada chorando) a partir deste ponto.
- `['anda', ia, 'area']` — a personagem sai andando desta cena (ou entra) — anima a caminhada.
- `['efeito', 'nome']` — efeito da dona acontecendo AGORA na cena: 'tranca' | 'apaga' | 'armadilha' | 'bilhete' | 'alarme' | 'porta_abre' | 'tremor'.
- `['s', 'sfx', vol]` — efeito sonoro (pastas sfx, sfx_au2, sfx_au4).
- `['p', segundos]` — pausa.

### Tipos de `visual` (campo `tipo`)
- `close` — close de um cômodo (tela cheia). Campos: `sala` (adega|deposito|caldeira|lavanderia|escada),
  `atores`: lista de `{id, estado?, mascara?: id_da_vitima, nome?: 'nome exibido'}` (até 6),
  `efeitos`: `{apagada?, inundada?, trancada?, armadilha?, bilhete?, digito?: '5', portaAberta?, codigo?: '5260', passaram?: n, alarme?}`,
  `corpo?: id` (corpo escondido no esconderijo, só os pés). A câmera vai sozinha em quem fala/pensa.
- `casa` — sala da dona lá em cima. Campos: `radioAtivo?`, `enfurecida?`, `trancadas?: [areas]`, `apagadas?: [areas]`,
  `armadas?: [areas]` (v4: alavanca até o meio, luz amarela e carimbo ARMADA no painel; anima no `efeito` 'armadilha' da cena;
  a de `trancadas` desce no `efeito` 'tranca'), `jogandoBilhete?`, `estado?` (da Sonnet).
- `radio` — tela dividida: à esquerda a espiã escondida falando no rádio (close do cômodo dela), à direita a dona ouvindo.
  Campos: `sala` (onde a espiã está), `atores` (quem mais está na sala, de costas/distraídos).
- `corte` — a casa inteira em corte (mapa). Campos: `posicoes: {id: area}`, `destaque?: area`, `trancadas?`, `apagadas?`, `inundadas?`, `portaAberta?`, `mascaras?: {traidora: vitima}`, `mortos?: [id]`.
  v4: `efeito` 'tranca' no mapa tranca o cômodo em `destaque` a partir do efeito; `radio` leva a câmera ao espião.
- Rádio fora da tela dividida (v4): o item `radio` funciona em qualquer visual (balão de rádio + voz). No `close`, se o espião
  estiver na sala, a câmera fecha nele e ele fica `cochichando` enquanto o rádio fala.
- `close` do pé da escada com `efeitos.codigo`: um `selo` que começa com aspas e cita um dígito do código (ex.: `"ESSE 0 PODE
  SER ISCA"`) leva a câmera ao cadeado e faz esse dígito piscar. Com `efeitos.digito`, ninguém fica parado na frente do número.
- `eleicao` (v4): os votos caem um a um com "+1" e a câmera fecha na coroa no fim; uma `fala` na eleição sai no canto de
  cima à esquerda (sem cobrir as urnas). `placar`: os prêmios só abrem depois do `numero` da cena, em grade 2x2.
- `encenacao` — regras encenadas (curtas, visuais). Campo `passo`: 'trancadas' (6 acordam no porão) | 'dona' (dona cega lá em cima) |
  'espia' (rádio escondido) | 'traidora' (mata e troca de rosto) | 'mentira' (a mentira do narrador: "a dona faz gente sumir") |
  'porta' (4 dígitos, só 4 passam) | 'lider' (líder revista a cada 8 rodadas) | 'acoes' (3 ações por dia).
  v5 — TUTORIAL com as personagens e os cômodos reais, cada passo animado na palavra dita pelo narrador (a montagem grava
  `narras`, ver a timeline; sem `narras`, os tempos caem em frações da cena):
  'elenco' (as 6 acendem no holofote quando o nome é dito, com placa nome + traço; opcionais `ordem: [ids]`, `tracos: {id: 'TRAÇO'}`;
  chaves: o nome de cada uma) | 'comodos' (mapa: 5 cômodos, 4 papéis "1º ?".."4º ?", o cadeado grande e "SÓ 4 PASSAM"; 3 frases:
  chaves 'cinco', 'em quatro', a 2ª frase = cadeado, a 3ª = vagas, 'passam') | 'rotina' (régua MANHÃ / RODADA 1-3 / NOITE;
  reunião; ANDA / PROCURA / CONVERSA; a Luna procurando: NADA, NADA, ACHOU; chaves 'reunião', 'três rodadas', 'anda',
  'procura', 'conversa', 3ª frase = sorte) | 'poderes' (casa da dona com 4 cartões de poder e o painel mexendo; chaves
  'dona', 'tranca', 'apaga', 'armadilha', 'bilhete') | 'espiao' (`ia` = espião; CEGA, poderes travados menos o bilhete, rádio
  destrava, "O QUIETINHO" riscado -> ESPIÃO; chaves 'cega', 'sem notícia', 'bilhete', 2ª frase = rádio, 'quietinho') |
  'lideranca' (`ia` = espião; coroa pulando, lupa com raio-x do rádio, FIM DO ESPIÃO, 8 rodadas; chaves 'líder', 'revist',
  'rádio') | 'matar' (`ia` = traidora, `alvo` = vítima do exemplo; TRAIDORA, "SOZINHA COM 1: MATA" + "VESTE O ROSTO DA VÍTIMA",
  "COM TESTEMUNHA: NÃO DÁ"; chaves 'traidora', 'sozinha', 'veste', 'testemunha') | 'hud' (o `HudPoraoView` gigante com
  contorno e seta em NÚMEROS / VAGAS / RÁDIOS e voando pro canto no fim; chaves 'números', 'vagas', 'rádios').
  'mentira' (v5) usa `texto` (a regra contada, no papel), MENTIRA no fim da 1ª frase e as 6 caras na 2ª ("SÓ ELA SABE" na `ia`).
  v5 — CARTÃO DO DIA, `passo: 'dia'` (usar com `sem_hud=True` e sem `cap`): campos `dia` (= dia da cena), `digitos: '_26_'`
  (achados até a manhã), `antes?: '_2__'` (o que era antes: o número novo gira e brilha), `radios?: n` (rádios do espião até a
  manhã), `vagas?: 4`, `parte?: 'PARTE 2'` + `titulo?: 'SALVO POR ACIDENTE'` (placa no alto), `avisos?: ['DEPÓSITO TRANCADO']`
  (o que a dona fez na noite).
- `eleicao` — votação para líder. Campos: `votos: {eleitor: votado}`, `vencedora`.
- `revista` — líder revistando alguém. Campos: `lider`, `alvo`, `achou: bool`, `sala`.
- `placar` — fechamento. Campos: `sairam: [ids]`, `ficaram: [ids]`, `vencedores: [ids]`, `premios: [{titulo, id, numero}]`.
- `titulo` — cartão de capítulo/abertura grande. Campos: `titulo`, `sub?`.

## Formato da timeline (`timeline_porao.json`, gerado pela montagem)
```json
{"fps": 30, "cenas": [{"id": "...", "dia": 3, "rodada": 2, "dur": 312, "cap": "TÍTULO"|null, "musica": "id"|null,
  "entrada": null, "visual": {...igual ao roteiro...},
  "over": [{"tipo": "fala"|"pensa"|"radio"|"dona"|"selo"|"meme"|"numero"|"segredo"|"pista"|"acao"|"anda"|"efeito", "at": 0, "dur": 90, ...campos do item...}],
  "audio": [{"src": "porao/voz/abc.mp3", "at": 0, "vol": 1.0}]}],
 "hud": {"codigo": "5260"}}
```
- `at`/`dur` em quadros, relativos ao início da cena. `fala/pensa`: `{ia, texto}`; `radio`: `{texto}`; `dona`: `{texto}`;
  `selo`: `{texto, cor}`; `meme`: `{id, info: {file, width, height}}`; `numero`: `{texto, sub}`; `segredo`: `{texto}`;
  `pista`: `{area, texto, falsa}`; `acao`: `{ia, estado}` (dur até o fim da cena); `anda`: `{ia, area}`; `efeito`: `{nome}`.
- Narração (`n`) só entra no `audio` (sem overlay); a composição pode usar um item `{tipo: 'narra', at, dur}` para animar.
- v5: em toda cena `encenacao`, a montagem grava `visual.narras: [{at, dur, texto}]` (quadros, relativos à cena) com cada
  narração da cena; a encenação dispara cada passo no quadro em que a palavra-chave é dita (posição proporcional no texto).
  `pista` ganha `quem` (id de quem achou, ou null).
- HUD sempre visível (canto): DIA x/7 · RODADA, os 4 dígitos já descobertos pelo grupo (ex.: `5 _ 6 0`), vagas na porta 4,
  quem ainda está vivo. A montagem grava em cada cena `hud: {dia, rodada, digitos: '5_60', vivos: [...], lider: 'qwen'|null}`.

## v5 — edição e visual (campos novos e o que a composição faz sozinha)
- **Pista com quem achou**: item `["pista", area, texto, falsa, quem]` (5º elemento opcional, id da IA) vira
  `over.pista.quem`. Com `quem`, o papel mostra "ACHADO POR <NOME> NA <CÔMODO>"; sem, só o cômodo ("PISTA · DEPÓSITO").
  Se alguém fala junto, o papel vai para o canto que não cobre quem fala (menor, sem escurecer a tela).
- **HUD** (`hud` de cada cena, campos de sempre + `vagas?` (padrão 4) e `radios?` (rádios do espião até ali)):
  faixa de cima "DIA x de 7 · NÚMEROS DA PORTA (cadeado + 4 plaquinhas, "?" no que falta) · VAGAS · RÁDIOS DO ESPIÃO";
  embaixo, os rostos com nome (morto riscado com X, líder com coroa). Dígito novo gira e brilha quando a `pista` daquela
  área aparece na cena; o número de rádios sobe no primeiro `radio` da cena; o HUD pula e brilha nesses momentos.
  Balões, rótulos e pistas desviam do HUD (`ZONAS_HUD` em tiposPorao.ts).
- **Nada cortado pela câmera**: título de capítulo (`cap`), selos, nomes e HUD ficam na camada da tela (fora do zoom).
  Os nomes das IAs são rótulos de tela sobre a cabeça (ou no peito, se o balão ocupar o espaço); quem tem balão
  aparece só no balão. A câmera escolhe o zoom/deslize sem cabeça cortada na borda e guarda 60 px de margem para quem fala.
- **Mapa (`corte`)**: bonecos com o dobro do tamanho, câmera perto do cômodo; cômodo ocupado fica aceso (lampião),
  só o vazio escurece; placas dos cômodos maiores. `destaque` continua valendo (nunca fica no escuro).
- **Pé da escada**: parede limpa; o contador "SAÍDAS x/4" só aparece com `portaAberta` ou `passaram > 0`.
- **Balões**: entram inteiros com a frase toda; a palavra da vez ganha marca-texto. Nome de quem fala no topo do balão.
- **Rádio**: caixa grande embaixo com "ESPIÃO (MiniMax) → DONA (Sonnet)" no topo; na tela dividida a mesma faixa
  fica embaixo enquanto não há texto.
- **Transições** (14 quadros, as duas cenas juntas, nunca tela preta; o início de cada cena não muda — o áudio segue igual):
  tábua varrendo (padrão, alterna o lado), zoom (entra/sai de título e placar), íris (só quando o `dia` muda),
  assoalho com grade (casa <-> porão), chiado (`entrada: 'radio'` ou entrada no rádio), `entrada: 'alarme'`,
  `entrada: 'porta'` (folhas de madeira), `entrada: 'whoosh'` (força a tábua).
