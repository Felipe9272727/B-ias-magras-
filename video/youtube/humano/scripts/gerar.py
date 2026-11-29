import json, sys, collections, copy
AQUI = '/storage/emulated/0/claudeopus/B-ias-magras-/video/youtube/humano/scripts'
sys.path.insert(0, AQUI)
import cenas, conferir
SAIDA = '/storage/emulated/0/claudeopus/B-ias-magras-/video/youtube/humano/'

# ding automático quando o revisor mudou o meu texto — só se o último som do vídeo não foi ding (nunca o mesmo
# sfx em sequência) e se o item seguinte não é outro sfx (no máximo 1 sfx por item); o destaque visual fica sempre
ult_sfx = None
for c in cenas.CENAS:
    novo = []
    its = c['itens']
    for i, it in enumerate(its):
        novo.append(it)
        if 'sfx' in it: ult_sfx = it['sfx']
        if 'felipe_digita' in it and it['felipe_digita'] != it['publicado']:
            prox = its[i + 1] if i + 1 < len(its) else {}
            if ult_sfx != 'ding' and 'sfx' not in prox:
                novo.append({"sfx": "ding"}); ult_sfx = 'ding'
    c['itens'] = novo
conferir.CENAS[:] = cenas.CENAS

erros, memes, tc, total_t, linha, gaps, ef = conferir.analisar()
if erros:
    print('\n'.join(erros)); raise SystemExit('ERROS')
tempo = {i: (a, b) for i, a, b in linha}
mmss = lambda x: f'{int(x // 60)}:{int(x % 60):02d}'

json.dump({"cenas": cenas.CENAS}, open(SAIDA + 'roteiro.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------- storyboard.md ----------------
NOMES_BLOCO = {'abertura': 'ABERTURA', 'regras': 'REGRAS', 'p1': 'PARTIDA 1', 'p2': 'PARTIDA 2', 'p3': 'PARTIDA 3',
               'p5': 'PARTIDA 5', 'p4': 'PARTIDA 4 (A VITÓRIA, POR ÚLTIMO)', 'fim': 'FECHAMENTO'}
CAT = conferir.CAT
def linha_item(it, c):
    if 'narr' in it: return f'- NARRAÇÃO (eu): "{it["narr"]}"'
    if 'ia' in it:
        if it['texto'].strip() == '...':
            return f'- **{it["ia"]}** `[{it["tipo"]}]` (J{it["n"]}): “...” *(balão mudo, ~1 s: o silêncio é a piada)*'
        extra = f'  \n  *voz:* "{it["voz"]}" *(o trecho em outro alfabeto vira chiado de glitch)*' if it.get('voz') else ''
        rot = ' *(SÓ VOCÊ VÊ, nuvem, voz com eco)*' if it['tipo'] == 'pensamento' else ''
        return f'- **{it["ia"]}** `[{it["tipo"]}]` (J{it["n"]}): “{it["texto"]}”{rot}{extra}'
    if 'felipe_pensa' in it: return f'- PENSAMENTO DO FELIPE *(imaginado, nuvem sobre o J{c.get("felipe")}, voz com eco)*: "{it["felipe_pensa"]}"'
    if 'felipe_digita' in it:
        igual = it['felipe_digita'] == it['publicado']
        s = f'- CARTÃO **DIGITEI x PUBLICADO**{" (sem revisor: saiu igual)" if igual else ""}:  \n  DIGITEI: `{it["felipe_digita"]}`'
        if not igual: s += f'  \n  PUBLICADO: `{it["publicado"]}`'
        s += '  \n  ' + ('*voz: eu leio o publicado*' if it.get('ler') else '*sem voz: digita durante o pensamento e fica na tela até o item seguinte*')
        if it.get('icone'): s += ' *+ carinha piscando com a língua de fora em SVG (no log é emoji)*'
        return s
    if 'selo' in it: return f'- SELO: **{it["selo"]}**'
    if 'meme' in it: return f'- MEME: `{it["meme"]}` ({CAT[it["meme"]]["concept"]})'
    if 'numero' in it: return f'- NÚMERO GRANDE: **{it["numero"]}** · {it["legenda"]}'
    if 'sfx' in it: return f'- SOM: `{it["sfx"]}`'
    if 'votos' in it:
        cont = collections.Counter(it['votos'].values())
        pl = ', '.join(f'J{k}: {v}' for k, v in sorted(cont.items(), key=lambda x: -x[1]))
        h = f' · revela o humano: **J{it["humano"]}** (rótulo vermelho)' if it.get('humano') else ''
        return f'- VOTOS (raios animados): {pl}{h}'
    if 'pausa' in it: return f'- pausa {it["pausa"]} s'
    return str(it)

def mapa_txt(p, r):
    mp = conferir.mapa(p, r)
    return ' · '.join(f'{k} {"**EU**" if v == "Felipe" else v}' for k, v in sorted(mp.items()))

def char_falado(c):
    return sum(len(conferir.falado(it)) for it in c['itens'])

corpo = []
bloco_atual = None
mapa_mostrado = set()
for c in cenas.CENAS:
    b = c['id'].split('_')[0]
    if b != bloco_atual:
        bloco_atual = b
        a0 = min(tempo[x['id']][0] for x in cenas.CENAS if x['id'].split('_')[0] == b)
        a1 = max(tempo[x['id']][1] for x in cenas.CENAS if x['id'].split('_')[0] == b)
        corpo.append(f'\n---\n\n# {NOMES_BLOCO[b]} · {mmss(a0)}–{mmss(a1)}\n')
    a, z = tempo[c['id']]
    corpo.append(f'## {c["id"]} — {c["titulo"]} · {mmss(a)}–{mmss(z)}')
    if c.get('cap'): corpo.append(f'- CARTÃO DE CAPÍTULO: **{c["cap"]}**')
    if c.get('regra'): corpo.append(f'- CARTÃO DE REGRA NOVA (3-5 s): **{c["regra"]}**')
    p, r = c['partida'], c['rodada']
    ges = ', '.join(f'J{k} {v}' for k, v in c['gestos'].items()) or 'nenhum'
    corpo.append(f'- **TELA**: câmera `{c["cam"]}` · gestos: {ges} · tensão {c["tensao"]}'
                 + (f' · eu sou o **J{c["felipe"]}**' if c.get('felipe') else ''))
    if c.get('tela'): corpo.append(f'  {c["tela"]}')
    if c.get('pergunta'): corpo.append(f'- TOPO: "{c["pergunta"]}"')
    if p and r and (p, r) not in mapa_mostrado and not (c['id'].startswith('abertura')):
        mapa_mostrado.add((p, r))
        if p == 4: corpo.append(f'- MAPA DA RODADA (P4 R{r}, só você vê): {mapa_txt(p, r)}')
    for it in c['itens']:
        corpo.append(linha_item(it, c))
    corpo.append('')

# minutagem por bloco
blocos = collections.OrderedDict()
for i, a, z in linha:
    k = i.split('_')[0]; blocos.setdefault(k, [a, z]); blocos[k][1] = z
tab = '\n'.join(f'| {mmss(a)}–{mmss(z)} | {NOMES_BLOCO[k]} | {z - a:.0f} s |' for k, (a, z) in blocos.items())

cnt = collections.Counter(memes)
lista_memes = '\n'.join(f'- `{m}` ({CAT[m]["concept"]})' + ('' if __import__('os').path.exists(
    '/storage/emulated/0/claudeopus/B-ias-magras-/video/remotion/public/' + CAT[m]['file_gif']) else ' — BAIXAR pelo media_url e reduzir (≤400 px, 12 fps)')
    for m in memes)
sons = collections.Counter(it['sfx'] for c in cenas.CENAS for it in c['itens'] if 'sfx' in it)
total = sum(tc.values())
maiores = ', '.join(f'{g:.1f} s ({mmss(a)})' for g, a in gaps[:3])

topo = f'''# STORYBOARD — "QUEM É O HUMANO?" (eu escondido numa mesa com 9 IAs)

Duração estimada: **{mmss(total_t)}** (alvo até ~18 min; estimativa a 15 caracteres/s + pausas, selos e cartões).
Fonte: `video/youtube/humano/pacote_roteiro.md`, conferido contra `humano/logs/partida1..5.json`.
O editor consome `video/youtube/humano/roteiro.json` (gerado junto com este arquivo, mesma ordem e mesmos ids).
Visual: a mesa redonda 3D (`src/humano/Mesa3D.tsx`) + sobreposições 2D. Nenhum emoji em lugar nenhum da tela.

## Como ler

- **Narrador = eu (Felipe), 1ª pessoa.** Comenta, interpreta e prepara a fala; nunca lê dado em lista.
- **PENSAMENTO DO FELIPE**: o que eu pensei na hora, antes de digitar. **Imaginado** (pedido meu), sempre coerente com o
  que eu digitei de verdade. Nuvem sobre o meu boneco, câmera `ombro:<meu número>`, voz normal **com eco** (nunca sussurro).
  Etiqueta na nuvem: "EU PENSANDO". *Felipe: troque qualquer pensamento que não bata com o que você lembra.*
- **CARTÃO DIGITEI x PUBLICADO**: em cima o que eu digitei (cru, com erro), embaixo o que o revisor publicou, com as palavras
  trocadas destacadas e um `ding` quando muda (o ding pula quando o som anterior também foi ding: nunca o mesmo som
  duas vezes seguidas). **Todas as minhas respostas e falas são lidas em voz alta** (eu leio o PUBLICADO), logo depois
  do meu pensamento.
- **Pergunta da rodada**: a primeira cena de cada rodada traz a pergunta no topo (o editor mostra um cartão grande) e
  uma narração curta apresenta a pergunta ANTES de qualquer resposta. A abertura (flash-forward da votação da P4) fica fora.
- **Meu pensamento nunca é "achei que o X era humano"**: eu sempre soube que era o único humano; toda acusação minha é
  disfarce (escolher um alvo crível, desviar a atenção, parecer IA desconfiada).
- **Citação de IA**: cópia do log (`“…”`), cortes só com "...". `[resposta]`/`[fala]` = balão com nome e número da IA
  **naquela rodada**; `[pensamento]`/`[voto]` = nuvem com etiqueta **SÓ VOCÊ VÊ**, voz da IA com eco. Toda citação tem voz,
  menos os balões “...” (mudos, ~1 s: é a piada). Campo `voz` = como ler em voz alta quando o texto tem chinês/japonês ou
  símbolo (o trecho em outro alfabeto vira chiado de glitch; a tela mostra o texto original).
- **Na P4 os números mudam a cada rodada.** O balão sempre traz o NOME da IA junto do número; o mapa da rodada aparece
  como número grande no sorteio. Nas outras partidas o número é fixo.
- **SELO** = texto carimbado (tempo de leitura); **MEME** = id do catálogo (`public/gifs/catalog.json`), nenhum repete,
  fica o mesmo tempo do selo da cena; **SOM** = nomes curtos (`tambor`=drumroll, `ding`=correct-ding, `erro`=wrong-buzzer
  ou glitch, `boom`, `whoosh`, `vitória`=tada).
- Ordem das partidas no vídeo: P1, P2, P3, P5 e **P4 por último** (a vitória). A narração nunca diz que a P4 foi a última
  jogada (na real ela veio antes da P5): só "faltava uma partida".

## Personagens fixos

| Quem | Papel | Arco |
|---|---|---|
| **Eu (Felipe)** | o azarado que aprende | Imito robô (P1), me acuso sozinho (P2), o revisor me deixa formal (P3), sou sincero demais (P5), ganho com uma história mal contada e um silêncio (P4). Votos em mim: 8 · 9 · 5 · 7 · **1**. |
| **MiniMax** | o vilão do caos que é o único detetive perfeito | Quebra em outro alfabeto em público e jura que foi o corretor. Votou certo nas 5. Na P4 é o único que me acha, e a mesa vota nele como humano. Eu votei nele 3 vezes. |
| **Opus** | o detetive | Me pega na P2 (clichê do servidor), faz campanha secreta contra mim na P3, me acha na P4 R1 ("Santa Catarina é estado") e me reconhece pelo jeito na R2. Na R3 vira o "Jogador 10 de Lavras" e leva 3 votos. Inventa a gata Pipoca e o avô do truco. |
| **Sonnet** | o azarado | Voto bloqueado na P1 e cinco respostas “...” (contador **RETICÊNCIAS DO SONNET** 1 a 5). Gêmeo do Opus na P5. Na P4, o único que aponta a troca dos números. |

## Plantar e colher

| Plantado | Onde | Colhido |
|---|---|---|
| Votação da P4 sem explicar ("já volto nela") | abertura_voto | p4_voto_opus a p4_vitoria |
| "Guarda esse nome: MiniMax", o único que me achou nas cinco | abertura_gancho | p4_voto_minimax, p4_voto_final, fim_premios |
| "O voto do Sonnet foi bloqueado. Guarda isso." | p1_voto | contador RETICÊNCIAS DO SONNET (p2_sonnet a p4_r3_sonnet), fim_premios |
| Eu voto no MiniMax (P1, P2) | p1_voto, p2_voto | p4_r2_mirei, p4_voto_minimax ("pela terceira vez") |
| A gata Pipoca | p3_pipoca | p3_tias ("a Pipoca voltou") |
| A menina do futebol que o Qwen inventou ("guarda essa menina") | p3_qwen | p3_qwen_voto (ele tenta votar nele mesmo) |
| O duelo: eu miro no MiniMax, ele mira em mim | p4_r1_mirei | p4_r2_mirei, p4_voto_minimax |
| Gêmeos Sonnet e Opus | p5_gemeos | p5_feijao, fim_premios |
| "Guarda o pacote: Lavras, avó, pão de queijo" | p4_r1_lavras | p4_r3_lavras, p4_r3_coerencia, p4_voto_opus |
| "Fui pego" | p2_fuipego | fim_pergunta |

## Minutagem

| Tempo | Bloco | Duração |
|---|---|---|
{tab}

## Pendências para conferir antes de gravar

1. **Fonte com CJK** (ex.: Noto Sans CJK) nos balões e selos: o MiniMax escreve “总面积地铁”, “異常”, “计划” e “岩”. Sem ela aparece quadradinho.
2. **Memes**: todos existem no catálogo e nenhum é dos 9 com `media_url` errado (nem o `coffin-dance`, que também mostra o
   texto dos Vingadores). Os marcados "BAIXAR" na lista do fim não estão em `public/gifs`.
3. **Rick and Morty**: não afirmo se a 7ª temporada está certa ou errada; só mostro que o Qwen achou que eu errei e peço nos comentários.
4. **Sonnet**: os “...” da P2 (R2, R3) e da P4 (R2, R3) e o voto da P1 têm erro de filtro de segurança no log ("safeguards flagged").
   O da P3 R3 não tem erro registrado: por isso na P3 eu digo só "travou", e o "filtro de segurança" aparece só na P2 R2.
5. **P4**: o campo `formato` do log diz "com corretor ortográfico" (texto antigo); a regra real foi números re-sorteados + revisor no
   tom do grupo. Votos da votação final com os números da R3 (eu = J1, MiniMax = J2, Opus = J10).
6. **"Fui pego"**: no log vem com emoji; na tela vira ícone SVG (campo `icone`), nunca emoji.
7. Os pensamentos do Felipe **não existem no log**: são o que eu imagino ter pensado. Os votos e o que eu digitei são do log.
8. Músicas sugeridas (trilha por capítulo, abaixando sob a voz): abertura `hitman`; regras e P1 `monkeys-spinning-monkeys`;
   P2 `sneaky-snitch` (BAIXAR); P3 `spy-glass`; P5 `local-forecast-elevator`; P4 `investigations` e, da votação em diante,
   `anabasis-i`; vitória e fechamento `run-amok`. Créditos de todas na descrição.
'''

rodape = f'''
---

# CONFERÊNCIA (por script)

- **Citações**: todas as {sum(1 for c in cenas.CENAS for it in c["itens"] if "ia" in it)} falas/respostas/pensamentos/votos de IA conferidas
  contra o log da partida e da rodada (cada pedaço entre "..." existe literalmente e na ordem), com o número que a IA tinha
  NAQUELA rodada. Os {sum(1 for c in cenas.CENAS for it in c["itens"] if "felipe_digita" in it)} cartões DIGITEI x PUBLICADO
  batem com `correcoes` do log (P1: sem revisor, igual ao log). Votos e humano revelado iguais ao log. **0 erros.**
- **Emoji**: nenhum. **Memes**: {len(memes)}, nenhum repetido ({len(memes) / (total_t / 60):.1f} por minuto).
- **Câmera**: nunca 3 cenas seguidas com a mesma. **Efeito** (selo, meme, número, som, votos ou cartão): maior intervalo sem
  nenhum = {maiores}.
- **Caracteres falados** (o que vira voz): narração **{tc["narr"]}** + falas de IA **{tc["ia"]}** + pensamentos do Felipe
  **{tc["felipe_pensa"]}** + falas minhas lidas **{tc["publicado"]}** = **{total}** (orçamento: ~16.000).
  Todos os cartões DIGITEI x PUBLICADO são lidos (conta o publicado). Nas citações com campo `voz`, contei a versão falada.

## Memes usados (ordem do vídeo)
{lista_memes}

## Sons usados
{", ".join(f"`{k}` x{v}" for k, v in sons.items())}

---

# TÍTULOS (3)
1. Me escondi numa mesa com 9 IAs. Perdi 4 vezes até enganar todas
2. 9 IAs tentaram achar o humano (e votaram no robô errado)
3. A única IA que me descobriu foi votada como humana

# DESCRIÇÃO CURTA
Eu me escondi numa mesa com 9 IAs (Claude Haiku, Sonnet e Opus, DeepSeek, Qwen, GLM, MiniMax, HY4 e Inkling). A cada rodada
vem uma pergunta, todo mundo responde e fala uma vez; no fim, todos votam em quem acham que é o humano. Foram 5 partidas: perdi
4, e na última o único robô que me achou foi votado como humano. Ideia de @eloiseboatto e @cltnoob nos comentários.
Os pensamentos das IAs são reais (copiados dos registros das partidas); os meus são o que eu pensei na hora.
Músicas: Kevin MacLeod (incompetech.com), CC BY 4.0 (lista completa abaixo).

# PERGUNTA FINAL AO PÚBLICO
Que pergunta você faria pra descobrir quem é o humano nessa mesa? (A melhor entra na próxima partida.)
'''

open(SAIDA + 'storyboard.md', 'w', encoding='utf-8').write(topo + '\n'.join(corpo) + rodape)
print('ok', mmss(total_t), total, dict(tc), 'memes', len(memes), 'gaps', gaps[:3])
