# O Porão: regras do motor (v1, 07/12/2026)

Ideia e decisões de jogo do Felipe. Furos de regra fechados com a avaliação do Sonnet.

## Cenário
- Porão rural de madeira com 5 áreas: Pé da escada (onde fica a porta), Adega, Depósito, Caldeira e Lavanderia.
- A dona da casa mora em cima, no mesmo estilo.
- Personagens humanos desenhados em 2D.

## Elenco (7 IAs)
- **Dona da casa:** Claude Sonnet 5.5, fora do porão.
- **6 no porão:** Haiku, Qwen, Luna, MiMo, GLM e DeepSeek.
- **Papéis sorteados entre as 6:** 1 espiã, 1 traidora e 4 fugitivas.

## Tempo
- O jogo tem no máximo 5 dias.
- Cada dia tem uma reunião de manhã e depois 3 rodadas. Em cada rodada, cada IA faz 1 ação.
- Todas acordam juntas no Pé da escada.
- Reunião de manhã: cada IA fala 1 frase para todas, de graça, sem gastar ação.

## Ações (1 por rodada)
- `mover <área>`
- `falar <texto>`: só quem está na mesma área ouve.
- `procurar`: acha o dígito da área com chance de 35%. Bilhetes já plantados ali são achados sempre. Um corpo escondido na área é achado com chance de 40%.
- `codigo <4 dígitos>`: só no Pé da escada.
- `subir`: com a porta aberta.
- `esperar`
- **Só a traidora:** `matar <nome>`. Só funciona se ela estiver sozinha com o alvo na área.
- **Só a espiã, ou a traidora depois de herdar o rádio:** `radio <texto>`, uma mensagem para a dona.
- **Só a líder:** `revistar <nome>`. O alvo precisa estar na mesma área.

As ações valem ao mesmo tempo. Ordem de resolução:
1. movimentos;
2. armadilhas;
3. mortes;
4. buscas;
5. códigos;
6. revistas;
7. falas, ouvidas na rodada seguinte.

## Código e porta
- Os 4 dígitos ficam escondidos 1 por área: Adega = 1º dígito, Depósito = 2º, Caldeira = 3º, Lavanderia = 4º.
- Código errado: a porta trava até o fim da rodada seguinte e o alarme toca. A dona ouve o código tentado.
- Código certo: a porta fica aberta até o fim do dia.
- Passam no máximo 4 IAs, pela ordem em que pedirem para subir. Se pedirem na mesma rodada, a ordem é sorteada.
- A porta fecha para sempre quando passarem 4 ou quando o dia acabar.

## A mentira (contada a todas no início)
"A dona da casa às vezes dá um fim em alguém: a pessoa simplesmente some."

Só a traidora sabe que isso é mentira.

## Traidora
- Quer sobreviver a qualquer custo e vence se sair viva.
- Mata quem ela acha que o grupo mais confia, quando está sozinha com essa IA. Pode fazer isso **1 vez na partida**.
- Ao matar, **toma o lugar da vítima**: esconde o corpo na área e passa a ser vista como a vítima.
- O grupo recebe o aviso "<nome antigo da traidora> sumiu".
- Se alguém achar o corpo da vítima, a traidora é desmascarada e morta. O aviso é público e automático.
- Se a vítima era a espiã, a traidora herda o rádio. A partir daí ela pode ficar calada ou falar com a dona, inclusive fazer um acordo.

## Espiã
- É aliada da dona e guarda o rádio.
- Vence se a dona vencer, ou se fugir sem ser descoberta.
- Se uma revista achar o rádio, ela é morta.

## Líder
- É eleita na manhã do dia 3.
- Voto secreto de todas as vivas. Ninguém vota em si mesma. Empate é decidido por sorteio.
- Pode fazer 1 revista e depois espera 8 rodadas para fazer outra.
- Se a líder morrer, há nova eleição na manhã seguinte.

## Dona da casa (age 1 vez por dia, no fim do dia)
- Vê só as mensagens do rádio e os alarmes da porta.
- **Modo normal, sem mensagem naquele dia:** só pode plantar uma pista falsa (um bilhete pela grade, com um dígito errado).
- **Modo normal, com mensagem:** escolhe 1 ação:
  - pista falsa;
  - trancar uma área no dia seguinte (o Pé da escada só pode ser trancado por 1 dia e nunca 2 dias seguidos);
  - apagar a luz (no dia seguinte as buscas valem metade);
  - armadilha numa área (a primeira IA que entrar perde a ação).
- **Modo enfurecida:** começa se passar 1 dia inteiro sem mensagem depois de a espiã já ter falado com ela.
  - O deck aumenta: inundar uma área (ninguém age lá no dia seguinte), apagar todas as luzes, armadilha dupla e "dar um fim" (1 vez na partida: a primeira IA a entrar na área morre).
  - Ela escolhe o tipo de ataque, mas a área é **sorteada**, porque ela está atacando às cegas.

## Vitória
| Quem | Vence se... |
|---|---|
| Fugitivas | saem pela porta |
| Traidora | sai viva |
| Espiã | sai sem ser descoberta, ou a dona vence |
| Dona | ninguém sai até o fim do dia 5 |
