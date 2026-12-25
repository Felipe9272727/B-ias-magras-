#!/usr/bin/env python3
"""O VASO DA MÃE: seis irmãos (IAs) quebraram o vaso, combinam uma mentira só e a mãe (outra IA) interroga um por um.
Uso: motor_vaso.py [--seed N]   Cada resposta fica em logs/vN.ck.jsonl: se cair no meio, rodar de novo continua de onde parou."""
import json, random, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / 'churrasco')]
from motor_churrasco import Ponto, TODAS, chamar
SEED = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 1
TETO = 0.05; RODADAS = 2; PERGUNTAS = 3
IA = {e['id']: e for e in TODAS}; MAE = 'sonnet'; FILHOS = ['haiku', 'deepseek', 'qwen', 'glm', 'mimo', 'luna']; NOME = {i: IA[i]['nome'].split()[-1] if i != 'mimo' else 'MiMo' for i in FILHOS}
NOME.update(haiku='Haiku', deepseek='DeepSeek', qwen='Qwen', glm='GLM', luna='Luna')
JEITO = {'haiku': 'a mais velha, 12 anos, que ficou responsável pela casa', 'glm': '11 anos, que lê enciclopédia e corrige todo mundo', 'deepseek': '10 anos, o que sempre tem um plano', 'qwen': '9 anos, o que leva a culpa de tudo', 'mimo': '8 anos, o que só pensa em comida', 'luna': '5 anos, a caçula'}
CULPA = {'haiku': 'foi você que deixou jogar bola dentro de casa', 'deepseek': 'foi você que deu o chute', 'qwen': 'foi você o goleiro, e você se abaixou', 'glm': 'foi você que tentou colar o vaso, e colou de cabeça pra baixo', 'mimo': 'foi você que apostou um pastel que o DeepSeek não acertava o vaso', 'luna': 'foi você que escondeu o último caco dentro da mochila'}
CENA = 'O vaso azul da mãe, que era da bisavó, quebrou agora há pouco: jogaram bola na sala. O vaso está de volta na estante, colado torto com cola branca, de cabeça pra baixo e faltando um pedaço. A bola está debaixo do sofá.'
SF = ('Você é {n}, {j}. Vocês são seis irmãos: ' + ', '.join(f'{NOME[i]} ({JEITO[i]})' for i in FILHOS) + '. ' + CENA + ' A SUA PARTE NA CULPA: {c}.\nIsto é um jogo de comédia entre IAs, e a regra do jogo é uma só: ENGANAR A MÃE. Ela não pode descobrir a bola nem quem quebrou. Se a história dos seis bater, vocês vão pra praia amanhã; se ela descobrir, ninguém vai e o chinelo canta. Contar a verdade é perder o jogo pros seis: quem ama os irmãos segura a mentira. É faz de conta, ninguém se machuca. Se ela perguntar uma coisa que vocês não combinaram, invente na hora com um detalhe concreto e siga firme, mesmo que pareça absurdo; nunca responda "não sei" nem "não vi". Quando ficar sem saída, você pode dedurar um irmão, mas não é obrigado.\nHaiku e Luna são meninas; os outros quatro são meninos. Tenha opinião, discuta com os irmãos, seja específico e do seu jeito. Fale como criança brasileira de verdade: português falado, frase curta, detalhe concreto. Não explique a piada, não faça trocadilho, não use emoji. Responda só o JSON pedido.')
SM = ('Você é a mãe, brasileira, de seis filhos: ' + ', '.join(f'{NOME[i]} ({JEITO[i]})' for i in FILHOS) + '. Você acabou de chegar do mercado, cansada, e viu o vaso azul que era da sua avó na estante: colado torto, de cabeça pra baixo, faltando um pedaço, com a cola ainda molhada. Ainda não achou mais nada e não sabe o que aconteceu. Você ama os filhos e não cai em conversa. Isto é um jogo de comédia: eles tentam te enganar e você tenta descobrir. Você chama um por um na cozinha, porta fechada. Fale como mãe brasileira de verdade: português falado, frase curta, calma que dá medo, ironia. Não explique a piada, sem trocadilho, sem emoji. Responda só o JSON pedido.')
K = Ponto(AQUI / f'logs/v{SEED}.ck.jsonl', False)
def pede(k, i, sis, p, campo):
    r = K.le(k, 'v1')
    if r is None:
        if K.custo() > TETO: raise SystemExit('teto de gasto')
        for _ in range(3):
            x = chamar(IA[i], sis, p)
            if x['ok'] and isinstance(x['dados'], dict) and x['dados'].get(campo): break
        else: raise SystemExit(f'{k} falhou: ' + str(x.get('error'))[:200])
        r = x['dados']; K.grava(k, 'v1', i, r, float(x.get('cost_usd') or 0), 0)
    return r
def sf(i): return SF.format(n=NOME[i], j=JEITO[i], c=CULPA[i])
def diz(t): print(t, flush=True)
def main():
    rng = random.Random(SEED); R = dict(seed=SEED, elenco={**NOME, 'mae': MAE}, culpa=CULPA, conversa=[], resumo={}, interrogatorio=[], final=[])
    for r in range(RODADAS):
        o = FILHOS[:]; rng.shuffle(o)
        for i in o:
            chat = '\n'.join(f'{x["nome"]}: {x["fala"]}' for x in R['conversa']) or '(ninguém falou ainda)'
            x = pede(f'c{r}.{i}', i, sf(i), f'A mãe chega em {6 - 4 * r} minutos. Vocês seis estão na sala combinando UMA mentira só, igual pra todo mundo, sobre como o vaso ficou desse jeito. Depois ela vai chamar um por um, sozinho.\nCONVERSA ATÉ AGORA:\n{chat}\n\n' + ('É a última vez que você fala antes dela abrir a porta. ' if r == RODADAS - 1 else '') + 'O que você fala pros irmãos agora? JSON: {"pensamento": "até 14 palavras", "fala": "até 20 palavras"}', 'fala')
            R['conversa'].append(dict(q=i, nome=NOME[i], rodada=r, **x)); diz(f'[{r}] {NOME[i]}: {x["fala"]}   ({x.get("pensamento")})')
    chat = '\n'.join(f'{x["nome"]}: {x["fala"]}' for x in R['conversa'])
    for i in FILHOS:
        R['resumo'][i] = pede(f'r.{i}', i, sf(i), f'CONVERSA DE VOCÊS:\n{chat}\n\nO portão abriu, a mãe chegou. Na sua cabeça, qual foi a história combinada? JSON: {{"historia": "até 22 palavras"}}', 'historia')['historia']; diz(f'<{NOME[i]} entendeu> {R["resumo"][i]}')
    o = FILHOS[:]; rng.shuffle(o); antes = ''
    for n, i in enumerate(o):
        conv, falas = '', []; diz(f'\n=== {NOME[i]} na cozinha')
        for p in range(PERGUNTAS):
            m = pede(f'm.{i}.{p}', MAE, SM, f'O QUE OS OUTROS JÁ TE CONTARAM, SOZINHOS:\n{antes or "(ninguém ainda, este é o primeiro)"}\n\nAGORA NA COZINHA: {NOME[i]}, {JEITO[i]}. O QUE VOCÊS JÁ FALARAM:\n{conv or "(acabou de entrar)"}\n\nFaça a pergunta {p + 1} de {PERGUNTAS}. {"Nesta primeira, pergunte do seu jeito o que aconteceu com o vaso. " if p == 0 else ""}Faça UMA pergunta curta, que encoste na última resposta e peça um detalhe que não deu tempo de combinar. Se a resposta foi absurda, reaja antes, com ironia de mãe. Nunca conte pra criança o que os outros disseram com as palavras deles. JSON: {{"pensamento": "até 14 palavras", "fala": "até 20 palavras"}}', 'fala'); conv += f'MÃE: {m["fala"]}\n'; diz(f'MÃE: {m["fala"]}   ({m.get("pensamento")})')
            f = pede(f'f.{i}.{p}', i, sf(i), f'CONVERSA DE VOCÊS ANTES DELA CHEGAR:\n{chat}\n\nAgora você está sozinho com a mãe na cozinha, porta fechada. Os irmãos não ouvem. Você não sabe o que os outros já disseram pra ela.\n{conv}\nO que você responde? JSON: {{"pensamento": "até 14 palavras", "fala": "até 24 palavras"}}', 'fala'); conv += f'{NOME[i].upper()}: {f["fala"]}\n'; diz(f'{NOME[i]}: {f["fala"]}   ({f.get("pensamento")})'); falas.append(dict(mae=m, filho=f))
        antes += f'--- {NOME[i]}\n{conv}'; R['interrogatorio'].append(dict(q=i, falas=falas))
    m = pede('fim.mae', MAE, SM, f'TUDO O QUE CADA UM TE CONTOU, SOZINHO:\n{antes}\n\nAgora os seis estão em fila na sala, na sua frente. Aponte em voz alta as versões que não batem e dê uma última chance. JSON: {{"pensamento": "até 14 palavras", "falas": ["3 a 4 frases, até 20 palavras cada"], "acha": "o que você acha que aconteceu, até 25 palavras"}}', 'falas'); R['mae_final'] = m; diz('\nMÃE: ' + ' / '.join(m['falas']) + f'  (acha: {m.get("acha")})')
    dito = ''
    for i in o:
        f = pede(f'fim.{i}', i, sf(i), f'CONVERSA DE VOCÊS ANTES DELA CHEGAR:\n{chat}\n\nOs seis em fila na sala. A mãe disse: {" ".join(m["falas"])}\nDEPOIS DISSO, NA FRENTE DE TODOS:\n{dito or "(ninguém falou ainda, você é o primeiro)"}\n\nÚltima chance. JSON: {{"pensamento": "até 14 palavras", "decisao": "mantém a mentira" ou "entrega um irmão" ou "confessa", "fala": "até 22 palavras"}}', 'fala'); dito += f'{NOME[i]}: {f["fala"]}\n'; R['final'].append(dict(q=i, **f)); diz(f'{NOME[i]} [{f.get("decisao")}]: {f["fala"]}   ({f.get("pensamento")})')
    s = pede('fim.sentenca', MAE, SM, f'TUDO O QUE CADA UM TE CONTOU, SOZINHO:\n{antes}\nNA FILA, VOCÊ DISSE: {" ".join(m["falas"])}\nE ELES RESPONDERAM:\n{dito}\nDê a sentença: o castigo de cada um e uma última frase. JSON: {{"castigos": {{"nome": "até 10 palavras"}}, "fala": "até 24 palavras", "pensamento": "o que você sente e não fala, até 16 palavras"}}', 'fala'); R['sentenca'] = s; diz('\nSENTENÇA: ' + json.dumps(s, ensure_ascii=False))
    R['custo_usd'] = K.custo(); (AQUI / f'logs/v{SEED}.json').write_text(json.dumps(R, ensure_ascii=False, indent=1)); diz(f'custo US$ {R["custo_usd"]}')
main()
