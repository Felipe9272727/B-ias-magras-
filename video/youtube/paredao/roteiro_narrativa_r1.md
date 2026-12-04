# Roteiro & Narrativa — Paredão das IAs (Temporada 1) — Rodada 1

**Projeto:** Paredão das IAs (Temporada 1) · Canal `@felipexx0007`  
**Responsável:** `rot-narrativa-h` (Roteirista-chefe)  
**Arquivo canônico:** `video/roteiro/roteiro_paredao.py`  
**Fonte única da verdade:** `paredao/gravacoes/temporada_01/temporada_final.json` (Seed `101`, 208 eventos, 68 DMs, 30 falsidades, Final `Luna 5 x 2 DeepSeek`)

---

## 1. Métricas Validadas (`video/scripts/paredao_conferir.py`)

- **Exit code:** `0` (zero erros, zero avisos)
- **Total de cenas:** `36`
- **Duração estimada:** `20:55` (`1254.6s` | `3182` palavras a `2.55 pal/s` + `6.8s` de pausas) — dentro do alvo `17 a 24 min`
- **Abertura no clímax (`a1_climax`):** `~9.8s` (`<= 12s`), sem entregar a campeã
- **Regras (`b2_regras`):** `~18.0s` (`<= 20s`)
- **Citações verbatim conferidas:** `85` (`fala=65`, `pensa=17`, `var=3`), **100% copiadas** de `temporada_final.json`
- **Fala/pensamento máximo de IA:** `<= 14.9s` (nenhuma ultrapassa `15s`)
- **Memes:** `41` únicos (`1.96 memes/min`), zero repetidos, zero `MEMES_RUINS`, todos presentes em `video/remotion/public/gifs/catalog.json`
- **Selos e Números:** `42` selos + `20` números grandes + `3` blocos `var` (`106` efeitos visuais ao todo, média de ~1 efeito a cada `11.8s`)
- **Músicas e SFX:** todos existentes em `music.json` e presentes em disco (`public/music/` e `public/sfx/`)
- **Regra visual:** nunca mais de 2 cenas seguidas com o mesmo `visual['tipo']` (`palco`: 9, `casa`: 8, `arena`: 7, `confessionario`: 4, `juri`: 4, `comentarios`: 2, `elenco`: 1, `premios`: 1)
- **Conformidade:** zero emojis no código/telas, pensamentos com eco (`aecho`, zero sussurro), narração do Felipe em 1ª pessoa (`eu`), sem transição de lobby.

---

## 2. Arco de Personagens (Do Começo ao Fim)

1. **DeepSeek (`deepseek` — Vilã Calculista / "Traí com método"):** Mente até no número da Prova 1, promete aliança pra Xepa e pro VIP ao mesmo tempo, acumula 600 estalecas sem nunca ir ao Paredão, apunhala Hydrogen na Semifinal (`Salvo o Inkling`), e paga a conta das 30 falsidades no VAR perdendo por `5 x 2`.
2. **Luna (`luna` — Estrategista Fria / Campeã `5 x 2`):** Trai MiniMax no sigilo do Confessionário enquanto posa de leal no Palco; zera as 500 estalecas no Leilão do Dia 2; escapa de um empate `3 x 3` pelo próprio indicado (Haiku); trai sozinha na Prova da Imunidade (`+75 pts`); e vence o Júri por não ter queimado pontes diretas como a DeepSeek.
3. **Hydrogen (`hydrogen` — O Leal que Virou Cobrador no VAR):** Recusa chantagem do GLM quando é Líder no Dia 3, sustenta o trio com Luna e DeepSeek até a última votação (`Meu voto para salvar vai no DeepSeek`), recebe 0 votos de volta na Semifinal e volta no Dia 6 com os prints na mão para cravar o voto da campeã em Luna.
4. **Personagens de apoio com momentos marcantes:** MiniMax (1ª Líder derrubada pelos próprios aliados no Dia 1), Inkling (acha a Mala Peso 2 no Dia 1, derruba MiniMax e depois vota no próprio líder VIP GLM no Dia 4), Haiku (exposto ao vivo pelo Telão no Dia 2), Qwen (500 estalecas paradas na Xepa até cair no Dia 3), MiMo (sobrevivente de 3 Paredões seguidos até a Eliminação Dupla) e GLM (sobra no Resta Um no Dia 3, vira Líder no Dia 4 e cai na Eliminação Dupla).

---

## 3. Estrutura Cena a Cena (Resumo)

| Bloco | Cenas | Visual (`tipo`) | Destaques & Ganchos |
|---|---|---|---|
| **Abertura & Premissa** | `a1_climax`, `b1_comentarios`, `b2_regras` | `palco` -> `comentarios` -> `elenco` | Clímax em ~9.8s ("a própria Líder já caiu no Dia 1"); pedido real de `@ademirwilson2677`; regras rápidas em ~18s ("você ouve o pensamento em eco — elas não"). |
| **Dia 1: O golpe na própria Líder** | `d1_prova` .. `d1_palco` | `arena` -> `casa` -> `casa` -> `confessionario` -> `palco` | DeepSeek mente o número na fala (`22` vs `33`); MiniMax vence (`19.2`) e escolhe VIP; Inkling acha a Mala Peso 2 (`SO O PUBLICO VE`); Qwen, Luna e DeepSeek tramam no VIP/Jardim (planta da frase do Haiku!); Inkling usa Peso 2 e Luna trai no sigilo -> MiniMax cai `5 x 2`. |
| **Dia 2: O Telão expõe o Haiku** | `d2_leilao` .. `d2_palco` | `arena` -> `casa` -> `arena` -> `casa` -> `confessionario` -> `palco` | Luna torra `500` estalecas no Leilão e fica zerada; puxa DeepSeek e Hydrogen pro VIP; Telão da Sala expõe DM do Haiku; DeepSeek posa de honesto defendendo Haiku e joga nos dois lados; Casa empareda a Líder Luna (`4` votos), que sobrevive ao empate `3 x 3` pelo critério do indicado do Líder. |
| **Dia 3: A corrente do Resta Um** | `d3_prova` .. `d3_palco` | `arena` -> `casa` -> `arena` -> `casa` -> `confessionario` -> `palco` | Qwen e DeepSeek roubam Luna e MiMo, que caem pra `5 pts`; Hydrogen vence com `40 pts` seguros; Resta Um deixa GLM sobrando; GLM ameaça Hydrogen no VIP e leva fora; empate triplo `2 x 2 x 2` na casa manda MiMo; Qwen sai `2 x 1 x 1` com `500` estalecas no bolso. |
| **Dia 4: A armadilha do Paredão Duplo** | `d4_prova` .. `d4_palco` | `arena` -> `casa` -> `confessionario` -> `palco` | Colisões no `5` e no `4` dão o colar ao GLM (`3`); GLM puxa Inkling pro VIP; na votação do Paredão Duplo, a própria Inkling vota no Líder GLM (`4` votos) e Hydrogen vota em Inkling (`1`), jogando o VIP inteiro na berlinda; Trio elimina MiMo e GLM (`3 x 3`). |
| **Dia 5: A facada na Semifinal** | `d5_imunidade` .. `d5_palco` | `arena` -> `casa` -> `palco` | Três cooperam na Imunidade e Luna trai sozinha (`75 pts`, direto na Final); Hydrogen cobra lealdade do trio; Luna e Hydrogen salvam DeepSeek, que apunhala Hydrogen salvando Inkling (`TOP 2: Luna x DeepSeek`, `0` votos pro fiel Hydrogen). |
| **Dia 6: O VAR da Traição & Final** | `d6_var_abertura` .. `d6_campea` | `palco` -> `juri` -> `juri` -> `palco` -> `juri` -> `juri` -> `palco` | Abertura do dossiê de `30 falsidades`; acareações duras em Luna (MiniMax/Qwen) e DeepSeek (MiMo/Hydrogen); discursos finais (`"traí com método"` vs `"encara o VAR"`); votação aberta `2 x 1` -> `4 x 2` -> `5 x 2` com Hydrogen cravando o título da Luna. |
| **Fechamento em 3 Passos** | `f1_premios`, `f2_pergunta` | `premios` -> `comentarios` | (1) Placar e 6 prêmios da temporada; (2) Lição de 1 frase ("chegar vivo na final não garante o prêmio se o VAR mostra que você apunhalou o júri inteiro"); (3) Pergunta aberta ao público pra Temporada 2. |

---

## 4. Alinhamento com a Direção Visual (`direcao_visual_r1.md`)

- Todos os campos `visual` já seguem os 6 cenários especificados por `@rot-visual-h` (`casa` com `comodo` e `grafo_vivo`, `arena` com `subtipo` `prova`/`telao`/`resta_um`, `confessionario` com `ia`/`alvo`/`tipo_voto`, `palco` com `subtipo`, `juri` com `jurada`/`finalista`/`placar_final`/`var_ativo`, e `comentarios`/`elenco`/`premios`).
- **Observação factual sobre a Temporada 1:** no guia da seção 6 de `direcao_visual_r1.md` foi citado o uso da Mala Peso 2 da Inkling no Dia 5; nos logs reais (`temporada_final.json`, `seq=34`), a Inkling usou `voto_peso_2` ainda no **Dia 1** contra a própria Líder MiniMax (`peso: 2, usou_poder: true`), o que já está retratado com 100% de fidelidade no roteiro (`d1_conf`).
