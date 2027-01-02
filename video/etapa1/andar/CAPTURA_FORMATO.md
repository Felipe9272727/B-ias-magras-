# O que `<trecho>_krav.npz` precisa ter para entrar na cena

Lido por `andar/captura.py`. 120 quadros por segundo, metros, Z para cima, chão liso em z = 0, bicho no tamanho do Krávi
(casco L = 0,080 m). Ele olha para -Y quando `gira` = 0; E = +X, D = -X. Pata nesta ordem: E1 E2 E3 E4 D1 D2 D3 D4. N = quadros.

## Obrigatório
| chave | forma | o que é |
|---|---|---|
| `qps` | 1 | 120 |
| `corpo` | N x 6 | centro do casco x, y, z (m) e rola, arfa, gira (graus). Giro = Rz(gira) . Ry(-rola) . Rx(-arfa). Em pé e parado: z perto de 0,0325, arfa perto de 22 (a frente erguida) |
| `ponta` | N x 8 x 3 | ponta de cada pata no MUNDO. Pata apoiada = o mesmo ponto em todos os quadros do apoio. z = altura sobre a areia; no apoio, 0 (quem afunda a pata na areia sou eu) |
| `apoio` | N x 8, bool | contato medido no vídeo, não deduzido da velocidade |
| `juntas` | N x 8 x 5 x 3 | anca, joelho, tornozelo, garra, ponta no referencial do CORPO (preso ao casco, com a inclinação dele). É daqui que sai a pose; o ângulo eu resolvo no esqueleto que estiver valendo |
| `pincas` | N x 2 x 5 x 3 | cotovelo, punho, base do dedo, ponta fixa, ponta móvel; lados E, D; referencial do corpo |
| `olhos` | N x 2 x 3 | direção da haste, da base para a ponta, unitária, referencial do corpo |
| `conf` | N x 13 | confiança de 0 a 1: as 8 patas, pinça E, pinça D, olho E, olho D, casco. Não se viu na imagem = 0, mesmo que o ajuste tenha completado |
| `estado` | N, inteiro | 0 parado, 1 arranca, 2 anda, 3 freia, 4 vira, 5 ajeita pata sem sair do lugar, 6 gesto de pinça |
| `info` | texto json | `trecho`, `fonte` (endereço, t0, t1, autor, licença), `frente` (lado que vai adiante: E ou D), `casco_px`, `passo` (quanto o passo encolheu em relação ao real, em L), `vel_L_s` |

`mundo`, `pecas` e `ang` podem vir, mas não dependo deles: quando o CORPO trocar o esqueleto, `juntas` continua valendo.

## Como entregar
1. Deslocamento de verdade: o bicho anda pelo mundo, não numa esteira. Sem espelhar (eu espelho se o lado da frente for o E).
2. Tempo do vídeo real, sem esticar. Eu aplico um fator só para a cena inteira: o Krávi é maior que o fantasma e carrega peso.
3. Nada alisado no ar: a pata recolhe num estalo. Se precisar alisar o casco, até 0,04 s.
4. Sobra de 0,3 s antes e depois do pedaço bom. Não fechar ciclo, não repetir, não completar pedaço que faltou no vídeo.
5. Cada trecho também em `<trecho>_real.npz`, as mesmas chaves nas proporções do animal filmado, em larguras de casco. Serve para refazer sem rastrear de novo.

## O que a Cena A usa, na ordem em que faz falta
1. Andar de lado seguido, de 3 a 6 s, médio (perto de 1,2 L/s). Dois trechos diferentes valem mais que um comprido.
2. Freada até parar, com pelo menos 1 s antes e 1 s parado depois.
3. Parado que ajeita uma ou duas patas sem sair do lugar, e troca o peso de lado.
4. Arrancada a partir de parado.
5. Pinça: desce, abre, recolhe; ou raspa a areia. Com as patas junto, que é o que mostra para onde vai o peso.

## Como os trechos se emendam
Emendo no instante em que as mesmas patas estão no chão, em lugares parecidos em relação ao casco (até 12 mm) e com o casco quase na
mesma velocidade. As patas apoiadas não saem do lugar na emenda; o resto passa de um trecho ao outro em 0,15 a 0,25 s.

## Quando só os tempos prestam
Enquanto a posição 3D não fecha, uso só `trechos/passos.csv` (sai, pisa) e `trechos/passos_casco.csv` (velocidade), cópias das tabelas da
captura 3D. Em `planos.py`, `FILME` diz o trecho, o segundo do vídeo que cai em cada hora da cena e o pedaço usado de cada pata. Trocar de
versão é copiar as duas tabelas por cima e conferir essas linhas.
