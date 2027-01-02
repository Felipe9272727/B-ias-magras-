# Cena pronta: o plano é montado uma vez no GitHub e a placa só abre

O que muda: a placa não monta mais a cena (150 a 400 s por processo na T4) nem espera a areia andar (3 a 9 s por quadro). Ela abre uma pasta e, a cada quadro, troca só os números que mudam. A imagem é a mesma: a prova está no fim.

## 1. Gerar a pasta de um plano (no GitHub, sem placa)

Em `video/etapa1/lote.txt`, uma linha por plano, e push num ramo `etapa1-*`:

```
P1 rapido/completa.sh P1
P2 rapido/completa.sh P2
P3 rapido/completa.sh P3
P4 rapido/completa.sh P4
D1 rapido/completa.sh D1
D2 rapido/completa.sh D2
a rapido/completa.sh a
b rapido/completa.sh b
```

**Só gere depois de travar quatro coisas: areia, movimento, cor e tamanho da imagem.** Amostras podem mudar depois. Para outro tamanho, ponha `res=1280x720` no fim de cada linha e peça o mesmo `res` na placa.

O bicho, o movimento e os blocos saem do `luz/blocos.txt` do commit. Para usar outro bicho: `corpo=<arquivo.blend>` no fim da linha.

O script desenha 4 quadros do jeito de hoje, grava a pasta do plano inteiro, tira os blocos da máquina, desenha os mesmos 4 quadros pela pasta e compara ponto a ponto. Só sobe no release `etapa1-insumos` se a diferença máxima for de até 3 em 255. No fim ele escreve a marca:

```
MARCA P1 3e9cb1b144
```

Copie a linha `<plano> <marca>` para `luz/prontos.txt`, tirando a antiga do mesmo plano (com linha velha a placa baixa a pasta antes de recusar), e faça o commit com `[skip ci]` na mensagem.

## 2. Abrir a pasta na placa

Acrescente `pronto=auto aperta_png=0` ao pedido do `render.py`. Ele acha a marca em `luz/prontos.txt`, baixa do release uma vez só (mesmo com vários processos) e abre:

```
"$BLENDER" -b --python-exit-code 7 -P video/etapa1/luz/render.py -- gpu=1 plano=P1 quadros=1-120 \
  cena=luz/cena_a.py mov=cenaA.npz res=1920x1080 amostras=64 formato=png saida=<pasta> pronto=auto aperta_png=0
```

D1 e D2 levam também `cameras=luz/cameras_demo.py`, e D2 leva `corpo=nenhum`, como hoje. `passo=2/3`, `sinal=`, a retomada do meio do plano e o apagar de quadro sem memória funcionam igual.

Para o `placa.py` e o `pacote.py`, uma linha basta. Em `tamanho(n)`:

```python
def tamanho(n): return (os.environ.get('TAMANHO') or f'res=1920x1080 amostras={os.environ.get("AMOSTRAS") or AMOSTRAS.get(n, 64)}') + (' pronto=auto aperta_png=0' if os.environ.get('PRONTO', '1') == '1' else '')
```

Assim o `sessao.sh` não muda, e `PRONTO=0` volta ao caminho de hoje.

Se a pasta não existir, não baixar ou estiver velha, `pronto=auto` escreve `AVISO` com o motivo e monta como sempre: a sessão não se perde. Procure por `AVISO cena pronta` no registro. `pronto=<pasta>`, com o caminho, para com erro em vez de montar.

`aperta_png=0` grava os mesmos pontos sem compressão: arquivo maior, gravação mais rápida.

## 3. O que invalida a pasta

Ela é recusada sozinha quando muda qualquer item:

| item | onde está | planos atingidos |
|---|---|---|
| movimento (`mov`) | `luz/blocos.txt` | P1 P2 P3 P4 D1 D2 |
| bicho (`corpo=` do pedido ou `taru`) | `luz/blocos.txt` e `luz/taru_vN.txt` | P1 P2 P3 P4 D1 |
| areia (`chao`) | `luz/blocos.txt` | P1 P2 P3 P4 D1 D2 |
| `andar`, `corpo`, `esqueleto` | `luz/blocos.txt` | P1 P2 P3 P4 D1 D2 |
| `praia` | `luz/blocos.txt` | todos |
| arquivos da LUZ que fazem a cena (`cena_a.py`, `cameras_*.py`, `luz.py`, `alivia.py`, `enxuga.py`, `viva.py`, `taru.py`...) e `cena_a/tempo.json` | conteúdo do arquivo, até um comentário | quem usa o arquivo |
| a parte do `render.py` que monta a cena (movimento, câmeras, começo do `principal`) | conteúdo do arquivo | todos |
| tamanho da imagem, quadros por segundo, desfoque | o pedido | todos: o sorteio dos grãos depende do tamanho |
| versão do Blender | a máquina | todos |

Não invalidam: amostras, limpeza, semente, placa, o laço de desenho e os ajustes do Cycles no `render.py`, `placa.py` e `pacote.py`.

D2 não tem bicho, mas usa a areia pisada do fim da cena: andar novo pede D2 nova. Os planos a e b só dependem da PRAIA, que trava o próprio andar.

A `ficha.json` de cada pasta guarda commit, blocos, movimento, bicho e a marca de cada arquivo.

## 4. Quanto tempo leva refazer quando o andar definitivo entrar

São 8 pastas. O andar da Cena A derruba 6 delas: P1, P2, P3, P4, D1 e D2. Faça as outras duas só se a PRAIA mudar.

| plano | quadros | tempo no GitHub | pasta |
|---|---|---|---|
| P1 | 120 | 20 min (medido) | 762 MB |
| P2 | 102 | 18 min (estimado) | 470 MB |
| P3 | 120 | 23 min (medido, sem os ensaios) | 492 MB |
| P4 | 244 | 25 min (estimado) | a medir |
| D1 | 150 | 22 min (estimado) | a medir |
| D2 | 308 | **falhou**: a máquina caiu aos 45 min, causa desconhecida | a medir |
| a | 180 | a medir | a medir |
| b | 120 | a medir | a medir |

As 6 que dependem do andar: cerca de 50 min com 3 máquinas, ou 30 min com 6. É estimativa, e pode passar disso por causa da D2, que já gastou 45 min sem terminar. Sem contar espera na fila.

## 5. Prova de imagem igual

Quadros em 1080 linhas, hoje contra a cena pronta, diferença de 0 a 255 em cada ponto:

| plano | bicho | quadros | máxima | pontos que mudam |
|---|---|---|---|---|
| P1, plano inteiro | taru_pronto_v2 | 1, 45, 60, 110 | 1 | até 0,005% |
| P2, plano inteiro | corpo_krav_v8 | 121, 171, 172 | 1 | até 0,001% |
| P3, plano inteiro | taru_pronto_v2 | 223, 260, 301, 342 | 0 | nenhum |
| P4, 5 quadros | corpo_krav_v8 | 343, 450, 451, 452, 586 | 1 | até 0,0005% |

Em P1 e P3, o segundo processo começou do meio da fita. Falta provar: D2, D1, a, b, P4 inteiro, qualquer plano com taru_pronto_v2_foto, dois processos ao mesmo tempo na mesma pasta (até aqui rodaram um depois do outro) e o ganho na placa.

As pastas P1 e P3 que estão no release são do bicho e do movimento antigos: servem de prova, não para o filme.

## 6. Ainda em teste, não ligar

`junta=5 fino=4,14,30 area=1` põe numa malha só os grãos perto das pegadas que estão parados. Tira outra espera grande, mas muda a imagem de leve e precisa de aprovação. Em P3, a diferença média ficou em 1,2 de 255, e a areia escureceu 0,24 de 255.
