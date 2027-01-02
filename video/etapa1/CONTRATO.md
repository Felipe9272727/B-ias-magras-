# Etapa 1: contrato técnico (caranguejo Krávi e a praia dele)

Vale para todos os blocos. Quem precisar mudar algo daqui pede ao integrador (Claude, sessão principal); ninguém muda sozinho.

## 1. Medidas e eixos
- **1 unidade do Blender = 1 metro de verdade.** Nada de escala inventada. Abertura de lente, foco, grão de areia e onda entram com o valor real.
- Z para cima. **O bicho olha para −Y.** A DIREITA dele é −X; a ESQUERDA dele é +X.
- Largura da carapaça: **0,080 m** (erro de até 1 mm). Origem do bicho: centro da carapaça, no plano médio do corpo. Chão em z = 0 na origem do mundo, com relevo de milímetros a poucos centímetros em volta.
- Tempo em segundos; quadro = tempo x qps. Padrão 30 qps; tudo tem que aceitar 60.

## 2. Nomes das peças
Lado `E` = esquerda do bicho (+X), `D` = direita (−X). Patas de andar de 1 (frente) a 4 (trás).
- `corpo` (carapaça + tórax), `abdome`
- pata: `pata_E1_coxa`, `pata_E1_mero`, `pata_E1_carpo`, `pata_E1_propodo`, `pata_E1_dactilo` (idem E2..E4, D1..D4)
- pinça: `pinca_E_base`, `pinca_E_mero`, `pinca_E_carpo`, `pinca_E_palma`, `pinca_E_dedo` (idem `pinca_D_*`). O dedo é a parte que abre.
- `olho_E`, `olho_D`, `boca_E`, `boca_D` (terceiros maxilípedes), `antena_E`, `antena_D`, `antenula_E`, `antenula_D`
- pele das juntas: `dobra_<peça filha>`
- **A espiral do Taru fica em `pinca_E_palma`.** Proibido escala negativa ou espelho em bicho marcado.

## 3. Corpo: peças rígidas
A casca não dobra. Cada peça é um objeto rígido com a origem na junta; nada de deformação por osso nelas. Só `dobra_*` deforma (ou é uma bolota que some dentro das duas peças).
Arquivo `krav_esqueleto.json`:
```json
{"unidade": "m", "largura_carapaca": 0.08,
 "pecas": {"pata_E1_mero": {"pai": "pata_E1_coxa", "pivo": [x, y, z], "eixos": [[x, y, z]], "limites": [[min, max]], "ponta": [x, y, z]}},
 "poses": {"descanso": {"pata_E1_mero": [graus, "um por eixo"]}}}
```
`pivo`, `eixos` e `ponta` no referencial do corpo, **na pose do escaneamento, que é o ângulo zero de tudo**. Giro em torno do eixo pela regra da mão direita, aplicado do pai para o filho: `M(filho) = M(pai) · T(pivo) · R(eixo1, a1) · R(eixo2, a2) · T(−pivo)`, com pivo na pose zero. `ponta` só no dáctilo (o ponto que toca o chão) e no dedo da pinça.

## 4. Animação: arquivo, não simulação
Movimento é calculado antes e gravado em `.npz`; o render só lê. Assim toda máquina faz a mesma imagem e o desfoque de movimento funciona.
Chaves: `qps`; `pecas` (nomes); `mundo` (quadros x peças x 4 x 4, float32, matriz de mundo de cada peça); `ponta` (quadros x 8 x 3); `apoio` (quadros x 8, verdadeiro quando a pata está firme); ordem das patas: E1 E2 E3 E4 D1 D2 D3 D4. Objetos extras (provisão, grão) entram em `pecas` com o próprio nome.
Aleatório só com `numpy.random.default_rng(semente)`. Resultado de um quadro nunca depende de quais outros quadros foram feitos.

## 5. Chão
Módulo `chao/chao.py` com:
- `altura(x, y, t)`: vetorizada em numpy, em metros, a mesma que gera a malha e que a pata usa. `t` inclui pegada, buraco cavado e areia que cobre.
- `normal(x, y, t)`; `monta(cena, detalhe)`; `atualiza(t)`.
Cena A: buraco na origem (0, 0). Bicho entra da direita da imagem (+X) e anda para −X, de lado, **olhando para a câmera** (−Y), numa linha 8 cm atrás do buraco (y = +0,08). Câmera no lado −Y.

## 6. Luz, lente e render
- Um sol só por sequência, tirado da própria foto do céu (mesmo lado e altura). Sombra do sol no chão: 2 a 3 pontos.
- Exposição pela luz que chega no chão (cartão cinza de 18%), nunca pela média da tela.
- Lente com valor real: distância em metros, abertura de verdade.
- Alvo final: 1920x1080, 64 amostras, limpeza por OpenImageDenoise com passes de cor e normal, desfoque de movimento com obturador de 180 graus. Medido na T4: 5,9 s por quadro na cena de prova.
- Teste no GitHub: 960x540, 24 amostras.

## 7. Fatos
Só entra o que está no registro da partida. Não inventar acontecimento, fala, motivo, número nem bicho. Nenhum animal que não seja dos três povos: pode concha vazia, craca, alga, rocha, planta rasteira seca.
Cena A (20 s): «Taru fundou bandos nos campos e guardou provisões em buracos de areia.» Provisão: trouxa de alga seca enrolada, uns 3 cm, que dá para rasgar. Bicho escuro com pinça clara.

## 8. Como cada bloco trabalha
- Cópia própria do repositório: `git clone --depth 1 --filter=blob:none --sparse -b etapa1 https://github.com/Felipe9272727/B-ias-magras-.git <pasta>` e `git sparse-checkout set --no-cone /video/etapa1/ /.github/workflows/etapa1.yml`.
- Mexer só em `video/etapa1/<bloco>/` e no `lote.txt` do próprio ramo `etapa1-<bloco>`. Empurrar para esse ramo dispara a nuvem: cada linha de `lote.txt` é uma máquina.
- Arquivo pesado (malha, textura, npz grande) vai para o release `etapa1-insumos`, com nome `<bloco>_<coisa>_v<N>.<ext>`, subido de dentro da nuvem (`gh release upload etapa1-insumos arquivo --clobber`). Dentro da máquina: `$PH` pasta de material, `$SAIDA` pasta do artefato, `$BLENDER` o programa (4.2.3, com numpy).
- Nunca apagar nem sobrescrever insumo de outro bloco: subir versão nova.
- **Nada pesado no celular**: nem Blender, nem ffmpeg longo, nem baixar arquivo de centenas de megas. Só texto, git, `gh` e abrir folha pequena de imagem.
- Placa do Colab: só o integrador usa.
- Material de fora: só licença livre (CC0, CC BY com crédito, domínio público), anotado em `<bloco>/creditos.md` com link, autor e licença.
- Toda entrega vem com prova em imagem: folha de quadros em movimento, não só foto parada, e a lista do que ficou ruim.

## 9. Relógio da Cena A (versão 2, vale no lugar dos tempos antigos)
Arquivo `cena_a/tempo.json`, no ramo `etapa1`. Ninguém escreve tempo da cena à mão: lê de lá. Motivo da mudança: o primeiro parecer deu 4 para o gesto e 4,5 para os planos; sobrava tempo no transporte e faltava em soltar e cobrir.
- **Quem puxa a areia são as PINÇAS** (três puxadas lentas, alternadas, e duas passadas de alisar); no fim UMA pata da frente assenta. As patas de andar só ajudam no equilíbrio.
- **Quem manda no caminho:** o bloco CHÃO propõe o caminho da ferramenta (`chao/puxa.py`); o ANDAR faz o corpo segui-lo, com peso; o CHÃO simula de novo com o `.npz` final do ANDAR. O arquivo do ANDAR é a palavra final.
- **Antes do render final, três testes curtos com o corpo de verdade**: T1 andar com carga, T2 soltar a trouxa, T3 uma puxada só. Sem passar nos três, não tem render de 20 segundos.
- Andar: o casco reage ao peso que troca de pata; passadas seguidas nunca iguais (5 a 10% em tempo e tamanho, por causa do terreno e do peso, nunca tremor sorteado); a ponta afunda e desloca grão. Freada: dá para ver qual pata recebe a carga. Parado: parado mesmo.
- Trouxa: alga seca fosca, com tiras, vazios e fiapos; ponta solta atrasa um pouco quando a pinça freia.

### Portão em cinza (decisão depois dos dois primeiros pareceres)
Astra: andar 6,5, gesto 4,0, imagem 6,0, areia 7,5, planos 4,5, "aprovo com condição". Neon: andar 3,0, gesto 2,0, imagem 5,5, areia 4,5, planos 2,5, "reprovado". Vale o mais duro.
1. Movimento e planos passam primeiro com boneco de argila nas proporções do corpo novo: Cena A inteira, 20 s, relógio versão 2.
2. Só vai para a placa com o corpo de verdade depois de **nota 7 ou mais dos dois juízes** em andar, gesto e planos.
3. O corpo, o rosto e a pele seguem em paralelo: ninguém espera o portão para construir peça.
4. Em P3 e P4, sempre: os dois olhos inteiros com folga e o buraco inteiro no quadro. Entre um plano e o seguinte, a câmera muda pelo menos 30 graus de direção, ou muda muito de tamanho.
5. Cada rodada de juízes recebe a versão mais nova de tudo, com a data na folha, e nunca fica sabendo a nota do outro.

## 10. Juiz
Nada é "pronto" porque rodou. Cada entrega é olhada em movimento pelo Claude, pelo Astra e pelo Neon, comparada com foto ou vídeo real, e pode ser reprovada.
