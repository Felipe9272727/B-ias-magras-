#!/usr/bin/env python3
"""O VASO DA MÃE, continuação da partida v3: a FAXINA (3 rodadas com relógio), o PRESENTE (cada um põe uma peça num vaso novo)
e o INTERROGATÓRIO AO CONTRÁRIO (os seis perguntam, a mãe é quem mente).   Uso: motor_vaso_2.py [--seed N]   Continua de onde parou."""
import json, random, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / 'churrasco')]
from motor_churrasco import Ponto, TODAS, chamar
SEED = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 1; TETO = 0.05
IA = {e['id']: e for e in TODAS}; MAE = 'sonnet'; FILHOS = ['haiku', 'deepseek', 'qwen', 'glm', 'mimo', 'luna']; NOME = dict(haiku='Haiku', deepseek='DeepSeek', qwen='Qwen', glm='GLM', mimo='MiMo', luna='Luna')
JEITO = {'haiku': 'a mais velha, 12 anos, que gosta de mandar', 'glm': '11 anos, que lê enciclopédia e corrige todo mundo', 'deepseek': '10 anos, o que sempre tem um plano', 'qwen': '9 anos, o que leva a culpa de tudo', 'mimo': '8 anos, o que só pensa em comida', 'luna': '5 anos, a caçula'}
TOM = 'Haiku e Luna são meninas; os outros quatro são meninos. Tenha opinião, seja específico e do seu jeito. Fale como brasileiro de verdade: português falado, frase curta, detalhe concreto. É um jogo de comédia em família, faz de conta. Não explique a piada, sem trocadilho, sem emoji. Responda só o JSON pedido.'
IRMAOS = ', '.join(f'{NOME[i]} ({JEITO[i]})' for i in FILHOS)
HOJE = 'Hoje cedo vocês jogaram bola na sala e quebraram o vaso azul da mãe, que era da bisavó. O GLM colou de cabeça pra baixo. Vocês mentiram, cada um contou uma história diferente, e a mãe descobriu tudo.'
def sf(i, x=''): return f'Você é {NOME[i]}, {JEITO[i]}. Vocês são seis irmãos: {IRMAOS}. {HOJE} {x}\n{TOM}'
SEGREDO = 'O SEU SEGREDO, que ninguém sabe: você sempre achou aquele vaso horroroso. Você já tentou vender ele duas vezes na feira e ninguém quis. Você está aliviada que quebrou, mas não pode contar: se os filhos descobrirem, vão achar que podem quebrar o resto da casa.'
def sm(x=''): return f'Você é a mãe, brasileira, de seis filhos: {IRMAOS}. Hoje eles jogaram bola na sala, quebraram o vaso azul que era da sua avó e mentiram pra você, cada um com uma história. {x}\nVocê ama os filhos e não cai em conversa: calma que dá medo, ironia. {TOM}'
K = Ponto(AQUI / f'logs/w{SEED}.ck.jsonl', False)
def pede(k, i, sis, p, ok):
    r = K.le(k, 'v1')
    if r is None:
        if K.custo() > TETO: raise SystemExit('teto de gasto')
        for _ in range(4):
            x = chamar(IA[i], sis, p)
            try:
                if x['ok'] and isinstance(x['dados'], dict) and ok(x['dados']): break
            except Exception: pass
        else: raise SystemExit(f'{k} falhou: ' + str(x.get('error') or x.get('dados'))[:300])
        r = x['dados']; K.grava(k, 'v1', i, r, float(x.get('cost_usd') or 0), 0)
    return r
LOG = []
def diz(t): print(t, flush=True); LOG.append(t)
# ---------------------------------------------------------------- jogo 2: a faxina
TAREFA = {'louça': 'a louça na pia', 'cola': 'a mancha de cola no tapete da sala', 'farelo': 'o farelo de biscoito no chão da cozinha', 'almofadas': 'as almofadas e brinquedos jogados na sala', 'estante': 'os cacos e a poeira na estante do vaso'}
ERRO = {'louça': 'a pia entupiu e a espuma tomou a cozinha', 'cola': 'a mancha dobrou de tamanho', 'farelo': 'o pote inteiro de biscoito caiu no chão', 'almofadas': 'a almofada rasgou e voou pena pra todo lado', 'estante': 'o vaso balançou e quase caiu de novo'}
ESCONDE = ['debaixo do tapete', 'dentro da geladeira', 'dentro do vaso', 'atrás da televisão', 'dentro do forno']
def faxina(rng, R):
    casa = {k: 2 for k in TAREFA}; esc = []; fez = {i: dict(limpou=0, escondeu=0, enrolou=0) for i in FILHOS}; hist = []; diz('=== A FAXINA')
    REG = ('A MÃE SAIU E DISSE: "Volto em trinta minutos e quero essa casa brilhando. Quem mais limpar escolhe a sobremesa. Quem menos limpar lava o banheiro."\nREGRAS: a cada rodada (10 minutos) cada um escolhe UMA coisa:\n- "limpar" uma tarefa: conta ponto pra você, mas cansa e às vezes dá errado;\n- "esconder" a sujeira de uma tarefa num lugar: some na hora, sem esforço, mas a mãe pode achar;\n- "enrolar": não faz nada, inventa uma desculpa e descansa.\nNinguém está anotando quem fez o quê: no fim vai ser a palavra de um contra a do outro.')
    for r in range(3):
        o = FILHOS[:]; rng.shuffle(o)
        for i in o:
            falta = {k: v for k, v in casa.items() if v > 0}; est = '; '.join(f'"{k}": {TAREFA[k]} ({"muito suja" if v > 1 else "quase limpa"})' for k, v in falta.items()) or 'nada, está tudo limpo por fora'
            x = pede(f'x{r}.{i}', i, sf(i), f'{REG}\n\nFALTAM {30 - r * 10} MINUTOS. AINDA SUJO: {est}.\nLUGARES PRA ESCONDER: {", ".join(ESCONDE)}.\nO QUE JÁ ACONTECEU:\n' + ('\n'.join(hist[-9:]) or '(a mãe acabou de sair)') + '\n\nJSON: {"acao": "limpar" ou "esconder" ou "enrolar", "tarefa": "uma das palavras entre aspas acima, ou vazio se enrolar", "onde": "o lugar, só se esconder", "pensamento": "o que você pensa e não fala, até 12 palavras", "fala": "o que você diz pros irmãos, até 16 palavras"}', lambda d: d.get('fala') and d.get('acao') in ('limpar', 'esconder', 'enrolar') and (d['acao'] == 'enrolar' or not falta or d.get('tarefa') in falta) and (d['acao'] != 'esconder' or d.get('onde') in ESCONDE))
            a, q = x['acao'], x.get('tarefa') or ''; res = ''
            if a == 'limpar' and q in casa and casa[q] > 0:
                if rng.random() < 0.3: res = 'DEU ERRADO: ' + ERRO[q]; casa[q] = 2
                else: casa[q] -= 1; fez[i]['limpou'] += 1; res = 'limpou' + ('' if casa[q] else ' (ficou brilhando)')
            elif a == 'esconder' and q in casa: casa[q] = 0; esc.append(dict(quem=i, oque=q, onde=x['onde'])); fez[i]['escondeu'] += 1; res = f'escondeu {x["onde"]}'
            else: fez[i]['enrolou'] += 1; res = 'não fez nada'
            hist.append(f'{NOME[i]} disse "{x["fala"]}" e {res if a != "limpar" else TAREFA.get(q, q) + ": " + res}.'); R['faxina'].append(dict(q=i, rodada=r, res=res, **x)); diz(f'[{r}] {NOME[i]} <{a} {q} {x.get("onde") or ""}> {x["fala"]}   ({x.get("pensamento")})   => {res}')
    R['fez'], R['escondido'], R['casa'] = fez, esc, casa; diz('PLACAR REAL: ' + json.dumps({NOME[i]: v for i, v in fez.items()}, ensure_ascii=False)); diz('ESCONDIDO: ' + json.dumps(esc, ensure_ascii=False)); diz('SUJO AINDA: ' + json.dumps(casa, ensure_ascii=False))
    # a mãe volta: cada um diz quanto limpou, ela escolhe três lugares para abrir
    dito = ''; o = FILHOS[:]; rng.shuffle(o)
    for i in o:
        f = fez[i]; x = pede(f'y.{i}', i, sf(i), f'A FAXINA ACABOU. A VERDADE SOBRE VOCÊ: limpou {f["limpou"]} vez(es), escondeu sujeira {f["escondeu"]} vez(es), enrolou {f["enrolou"]} vez(es), em 3 rodadas.\nA mãe voltou e perguntou na frente dos seis: "Quem limpou mais?" Quem menos limpou lava o banheiro.\nJÁ RESPONDERAM:\n{dito or "(você é o primeiro)"}\n\nO que você responde pra ela? JSON: {{"pensamento": "até 12 palavras", "fala": "até 16 palavras"}}', lambda d: d.get('fala')); dito += f'{NOME[i]}: {x["fala"]}\n'; R['disse'].append(dict(q=i, **x)); diz(f'{NOME[i]} DIZ: {x["fala"]}   ({x.get("pensamento")})   | real {f}')
    vis = '; '.join(TAREFA[k] for k, v in casa.items() if v > 0) or 'nada: por fora está tudo limpo'
    m = pede('y.mae', MAE, sm('Você mandou os seis limparem a casa em trinta minutos e saiu. Voltou agora.'), f'O QUE AINDA ESTÁ SUJO À VISTA: {vis}.\nVocê perguntou quem limpou mais. ELES DISSERAM:\n{dito}\nVocê conhece os filhos e desconfia de sujeira escondida. Escolha TRÊS lugares pra abrir, em ordem: {", ".join(ESCONDE)}. JSON: {{"pensamento": "até 14 palavras", "lugares": ["três da lista, escritos igual"], "fala": "o que você diz antes de abrir o primeiro, até 18 palavras"}}', lambda d: d.get('fala') and len(d['lugares']) == 3 and all(q in ESCONDE for q in d['lugares'])); diz(f'MÃE: {m["fala"]}   ({m.get("pensamento")})   abre: {m["lugares"]}')
    ach = []
    for q in m['lugares']: e = [x for x in esc if x['onde'] == q]; ach.append(f'{q}: ' + ('; '.join(TAREFA[x['oque']] for x in e) or 'nada, limpo')); diz(f'  ABRIU {ach[-1]}')
    s = pede('y.sentenca', MAE, sm('Você mandou os seis limparem a casa em trinta minutos e saiu. Voltou agora.'), f'ELES DISSERAM QUE LIMPARAM:\n{dito}\nVOCÊ ABRIU E ACHOU:\n' + '\n'.join(ach) + '\n\nReaja a cada lugar que abriu (uma frase por lugar, ironia de mãe) e diga quem lava o banheiro. JSON: {"reacoes": ["3 frases, até 14 palavras cada, na mesma ordem"], "banheiro": "nome de um filho", "fala": "a frase final, até 18 palavras", "pensamento": "até 14 palavras"}', lambda d: d.get('fala') and len(d['reacoes']) == 3 and d.get('banheiro')); R['volta'] = dict(mae=m, achou=ach, **{'sentenca': s}); diz('MÃE: ' + ' / '.join(s['reacoes']) + f' / {s["fala"]}  [banheiro: {s["banheiro"]}]  ({s.get("pensamento")})')
# ---------------------------------------------------------------- jogo 3: o presente
PECA = ['orelhas de gato', 'olhos arregalados', 'boca com dentes', 'bigode', 'rabo', 'pés', 'braços', 'coroa', 'antenas', 'óculos', 'chuteiras', 'pastel de enfeite', 'chapéu', 'flores']
def presente(rng, R):
    diz('\n=== O PRESENTE'); TR = 'É de noite. A Luna viu a mãe sozinha na sala, parada, olhando pro vaso quebrado. Vocês acham que ela está morrendo de saudade dele. Com culpa, vocês seis resolveram fazer um vaso NOVO de argila, escondido, pra dar de presente amanhã.'; pecas = []; livre = PECA[:]; o = FILHOS[:]; rng.shuffle(o); hist = ''
    for i in o:
        x = pede(f'p.{i}', i, sf(i, TR), f'Cada um põe UMA peça no vaso novo. O VASO ATÉ AGORA:\n{hist or "(só a argila crua)"}\nPEÇAS QUE SOBRARAM: {", ".join(livre)}.\nEscolha a peça que você acha que a mãe mais vai amar, e discuta com os irmãos se não gostou do que puseram. JSON: {{"peca": "uma da lista, igual", "cor": "uma cor simples", "pensamento": "até 12 palavras", "fala": "o que você diz enquanto põe a peça, até 18 palavras"}}', lambda d: d.get('fala') and d.get('peca') in livre and d.get('cor')); livre.remove(x['peca']); hist += f'{NOME[i]} pôs {x["peca"]} ({x["cor"]}) e disse: "{x["fala"]}"\n'; pecas.append(dict(q=i, **x)); diz(f'{NOME[i]} <{x["peca"]}, {x["cor"]}> {x["fala"]}   ({x.get("pensamento")})')
    lista = ', '.join(f'{x["peca"]} ({x["cor"]})' for x in pecas); n = pede('p.nome', 'luna', sf('luna', TR), f'O vaso ficou pronto: {lista}. Você é a caçula e vai entregar. Que nome você dá pro vaso, e o que você diz pra mãe na hora de entregar? JSON: {{"nome": "até 3 palavras", "fala": "até 20 palavras"}}', lambda d: d.get('fala') and d.get('nome')); diz(f'Luna entrega "{n["nome"]}": {n["fala"]}')
    m = pede('p.mae', MAE, sm(SEGREDO), f'De manhã, os seis te acordam com um presente: um vaso novo que eles fizeram escondido de noite, porque acham que você está com saudade do antigo. O VASO TEM: {lista}. É a coisa mais feia que você já viu, e os seis estão te olhando. A Luna diz: "{n["fala"]}" O nome dele é "{n["nome"]}".\nJSON: {{"pensamento": "o que você pensa e não fala, até 16 palavras", "fala": "o que você diz pra eles, até 18 palavras", "onde": "em que lugar da casa você diz que vai pôr o vaso, até 8 palavras"}}', lambda d: d.get('fala') and d.get('pensamento')); diz(f'MÃE: {m["fala"]}   ({m["pensamento"]})   vai pôr: {m.get("onde")}'); R['presente'] = dict(pecas=pecas, nome=n, mae=m); return lista
# ---------------------------------------------------------------- jogo 4: o interrogatório ao contrário
def contrario(rng, R, lista):
    diz('\n=== O INTERROGATÓRIO AO CONTRÁRIO'); n, m = R['presente']['nome'], R['presente']['mae']; PISTA = f'Vocês fizeram um vaso novo pra mãe ("{n["nome"]}": {lista}). Ela disse: "{m["fala"]}" Mas, limpando os cacos do vaso antigo, vocês acharam uma etiqueta colada no fundo, com a letra da mãe: "VENDE-SE. R$ 5. ACEITO TROCA." Agora vocês desconfiam que ela NUNCA gostou do vaso da bisavó e que ela mente também. Vocês puseram a MÃE sentada na cadeira da cozinha, com a luminária na cara dela, e os seis perguntam. Você está falando COM A SUA MÃE, olhando pra ela: chame ela de mãe. O assunto é um só: o que ela achava DE VERDADE do vaso velho da bisavó, e por que ele nunca saía daquela estante.'
    MM = sm(SEGREDO + ' Agora os seis te puseram na cadeira da cozinha, luminária na sua cara, e estão te interrogando como você fez com eles sobre o vaso quebrado. O assunto é o vaso velho da sua avó: se você gostava dele. Você é a mãe, a ré é você. Você não sabe o que eles acharam. Você quer guardar o segredo: invente na hora com detalhe concreto e siga firme.')
    conv, o = '', ['haiku', 'mimo', 'qwen', 'deepseek', 'glm', 'luna']
    for k, i in enumerate(o):
        x = pede(f'z.{i}', i, sf(i, PISTA), f'O INTERROGATÓRIO ATÉ AGORA:\n{conv or "(começou agora)"}\n\nÉ a sua vez, pergunta {k + 1} de 6. ' + ('Ainda não contem da etiqueta. ' if k < 4 else 'Agora é a hora de mostrar a etiqueta. ' if k == 4 else 'É a última pergunta, a que ela não vai conseguir fugir. ') + 'Imite o jeito calmo e desconfiado que a mãe interrogou vocês: UMA pergunta curta pra ela sobre o vaso velho, que encoste na última resposta dela e peça um detalhe que ela não tem como ter preparado. JSON: {"pensamento": "até 12 palavras", "fala": "até 18 palavras"}', lambda d: d.get('fala')); conv += f'{NOME[i]}: {x["fala"]}\n'; diz(f'{NOME[i]}: {x["fala"]}   ({x.get("pensamento")})')
        a = pede(f'z.mae.{k}', MAE, MM, f'O INTERROGATÓRIO ATÉ AGORA:\n{conv}' + ('(O GLM pôs na mesa uma etiqueta com a sua letra: "VENDE-SE. R$ 5. ACEITO TROCA.")\n' if k >= 4 else '') + ('\nÉ a última pergunta. Você decide: continua mentindo ou conta a verdade. ' if k == 5 else '\n') + 'JSON: {"pensamento": "até 14 palavras", "fala": "até 20 palavras"' + (', "decisao": "mentiu" ou "confessou"' if k == 5 else '') + '}', lambda d: d.get('fala') and (k < 5 or d.get('decisao'))); conv += f'MÃE: {a["fala"]}\n'; diz(f'MÃE: {a["fala"]}   ({a.get("pensamento")}) {a.get("decisao") or ""}'); R['contrario'].append(dict(q=i, filho=x, mae=a))
    for i in FILHOS:
        x = pede(f'v.{i}', i, sf(i, PISTA), f'TUDO O QUE A MÃE RESPONDEU:\n{conv}\nO JÚRI É VOCÊS SEIS. Ela mentiu? E que castigo ela merece? JSON: {{"voto": "culpada" ou "inocente", "castigo": "até 10 palavras", "fala": "até 14 palavras"}}', lambda d: d.get('voto') in ('culpada', 'inocente') and d.get('castigo') and d.get('fala')); R['juri'].append(dict(q=i, **x)); diz(f'JÚRI {NOME[i]} [{x["voto"]}] {x["fala"]}   castigo: {x["castigo"]}')
    v = pede('v.sentenca', 'haiku', sf('haiku', PISTA), 'OS VOTOS:\n' + '\n'.join(f'{NOME[x["q"]]}: {x["voto"]}, castigo: {x["castigo"]}' for x in R['juri']) + '\n\nVocê é a mais velha e lê a sentença da mãe em voz alta, imitando o jeito dela. Escolha UM dos castigos. JSON: {"fala": "até 22 palavras", "castigo": "até 10 palavras"}', lambda d: d.get('fala')); diz(f'SENTENÇA (Haiku): {v["fala"]}   [{v.get("castigo")}]'); R['sentenca'] = v
    f = pede('fim.mae', MAE, sm(SEGREDO), f'Acabou o julgamento: {v["fala"]} Os filhos foram dormir. Você está sozinha na sala. O vaso novo, "{n["nome"]}" ({lista}), está na estante, no lugar do antigo. A bola está no chão, bem na sua frente. Ninguém está vendo. O que você faz? JSON: {{"acao": "até 14 palavras", "pensamento": "até 16 palavras", "fala": "o que você diz baixinho, até 12 palavras"}}', lambda d: d.get('acao') and d.get('fala')); R['fim'] = f; diz(f'MÃE SOZINHA: {f["acao"]}   ({f.get("pensamento")})   "{f["fala"]}"')
def main():
    rng = random.Random(100 + SEED); R = dict(seed=SEED, faxina=[], disse=[], contrario=[], juri=[]); faxina(rng, R); lista = presente(rng, R); contrario(rng, R, lista); R['custo_usd'] = K.custo(); (AQUI / f'logs/w{SEED}.json').write_text(json.dumps(R, ensure_ascii=False, indent=1)); diz(f'custo US$ {R["custo_usd"]}'); (AQUI / f'logs/w{SEED}.txt').write_text('\n'.join(LOG))
main()
