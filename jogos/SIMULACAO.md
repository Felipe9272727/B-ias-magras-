# Simulação dos Jogos da Infância (modo mock)

Comando: `python3 motor_jogos.py --simular 200` (seeds 10001-10200). Também confirmado com 1000 partidas.
As respostas mock têm perfis, para imitar IAs que não jogam todas igual:
- **Batatinha**: 60% cautelosas (2 passos até precisar de 3), 25% constantes e 15% gananciosas (4 passos nas 3 primeiras rodadas, metade das vezes).
  - O peso de 60% de cautelosas foi calibrado na 1ª rodada real (seed 11): 9 de 12 IAs abriram com 2 passos.
- **Ponte**: seguem a dica 97% das vezes.
- **Demais jogos**: escolhas aleatórias válidas.

## Números escolhidos (em `PARAMS` no motor)
| Jogo | Parâmetro | Valor |
|---|---|---|
| 1. Batatinha frita | distância / rodadas | **15 m** em 7 rodadas (passos de 0 a 4, 1 passo = 1 m) |
| | duração secreta da música | 2 passos 14%, 3 passos 50%, 4 passos 36% |
| 2. Biscoito | chance base | círculo 98%, triângulo 88%, estrela 74%, guarda-chuva 60% |
| | bônus do juiz | +6 pontos percentuais por ponto (0 a 2) |
| 3. Cabo de guerra | força | tamanho do time + 1,0 se a estratégia vence a do outro + sorte N(0; 0,6) |
| 4. Bolinhas de gude | | 10 bolinhas cada, até 8 turnos (empate: sorteio) |
| 5. Ponte de vidro | passos / dica | 10 passos; todo passo mostra uma "rachadurinha", certa 99% das vezes |
| 6. Final | grade / zona | 5x5; zona: pátio todo (t1-3), 3x3 (t4-6), só o centro (t7+); 2 golpes eliminam |
| | combate | acerto 70% (30% se a alvo se esconder); 2 estilingues (alcance 2) e 2 tampas (bloqueiam 1 golpe) |
| | tempo | máx. 12 turnos, depois morte súbita |

## Resultado: 200 partidas
| Depois de | Média de vivas | Mediana | Distribuição (vivas: partidas) |
|---|---|---|---|
| Início | 12 | 12 | |
| 1. Batatinha frita | **9,0** | 10 | 0:1, 1:5, 2:8, 3:4, 4:7, 5:6, 6:7, 7:6, 8:11, 9:24, 10:37, 11:55, 12:29 |
| 2. Biscoito | **7,8** | 8 | 0:1, 1:2, 2:7, 3:7, 4:8, 5:13, 6:13, 7:20, 8:33, 9:39, 10:27, 11:19, 12:5 |
| 3. Cabo de guerra | **4,1** | 4 | 1:8, 2:17, 3:29, 4:56, 5:59, 6:22 |
| 4. Bolinhas de gude | **2,35** | 2 | 1:17, 2:85, 3:81 |
| 5. Ponte de vidro (= entram na final) | **2,2** | 2 | 0:1, 1:17, 2:90, 3:58 |

As médias de cada jogo contam só as partidas que chegaram a ele.

| Meta | 200 partidas | 1000 partidas |
|---|---|---|
| P(ninguém chega à final) < 5% | **1,5%** | 3,4% |
| P(final com 2 ou mais) > 70% | **74,0%** | 74,7% |
| P(só 1 sobra e vence sem final) | 24,5% | 21,9% |
| Final com 3 | 29% | 33,5% |

## Por que os dois primeiros jogos ficaram um pouco acima da meta (~9 e ~7,8 em vez de ~8 e ~6)
Quem decide é a aritmética das bolinhas, que deixam metade (arredondando para cima; com número ímpar, uma fica de folga).
- Para a final ter 2 ou mais, as bolinhas precisam receber 3 ou mais.
- Para isso, o cabo de guerra precisa receber 6 ou mais em ~90% das partidas.
- Com a meta exata (8 → 6), a final com 2 ou mais caía para ~55%. Teste com 400 partidas: 15 m, música 15/50/35%, círculo 0,90.
  - Vivas: 8,0 → 6,4 → 3,4 → 2,0 → 1,8.
  - P(final com 2 ou mais) = 54%; P(ninguém) = 7%.

## Histórico de ajuste (o que não funcionou)
| Tentativa | Resultado |
|---|---|
| Valores iniciais: 18 m, música 2/3/4 = 15/45/40%, dica em 80% dos passos (90% certa) | batatinha média 5,4 (às vezes 0 vivas); a ponte matava ~1,5 de 2; P(final com 2 ou mais) = 7,5% |
| Batatinha com 18 m | a música é a mesma para todas: uma rodada de "2" elimina de uma vez todas que deram 3. Com 15 m, cada IA só precisa de 1 passo de 3 além dos de 2 |
| 14 m | 7 x 2 = 14: dá para chegar sem risco nenhum, e a partida fica monótona com IAs espertas. Descartado |
| Música 2 = 7% (calibrada com mock "constante") | IAs reais são mais cautelosas e só arriscam 1 passo de 3, então morreria ~1. Subiu para 14% |
| Ponte 50/50 pura | com 2 jogadoras, a chance de ninguém cair em 10 passos é 0,1%; precisa da dica da rachadura |
| Ponte com 8 passos e dica 98% certa | P(final com 2 ou mais) = 72%; 10 passos com 99% ficou melhor e mantém os 10 passos do DESIGN |

## Observação
O mock é só uma aproximação. IAs reais podem ser mais cautelosas ou mais gananciosas do que ele.
Pela regra do DESIGN, se a partida real terminar com 0 vivas, isso fica registrado e a partida é repetida com outra seed.
