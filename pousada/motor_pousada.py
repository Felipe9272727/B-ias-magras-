#!/usr/bin/env python3
"""O CRIME NA POUSADA. 8 IAs presas numa pousada na tempestade; no apagão, uma delas mata o dono. Todo mundo tem um segredo vergonhoso.

Noite: jantar (segredos) > noite livre > APAGÃO e crime > investigação > reunião 1 > investigação > reunião 2 e voto > o acusado fica ou FOGE
       (perseguição pela casa) > se prenderam a pessoa errada, a luz cai de novo, mais uma rodada e a votação final > confissões.
Tudo o que alguém vê, ouve ou acha é calculado pelo motor (caminho de cada um, cômodo a cômodo). As IAs só escolhem e falam.

CHECKPOINT: cada resposta entra em logs/s<seed>.ck.jsonl na hora em que chega. Rodar de novo repete de graça até a última salva e segue dali.
Sem crédito ou sem internet: PAUSA (código 75) sem perder nem inventar nada.

Uso: motor_pousada.py --mock | --seed 1 [--culpado qwen] [--teto 0.2]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
import time
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'churrasco'))
from motor_churrasco import Pausa, Ponto, TODAS, chamar, limpa, norm  # noqa: E402

IDS = ['sonnet', 'glm', 'mimo', 'haiku', 'luna', 'deepseek', 'gemma', 'qwen']
IA = {i: next(e for e in TODAS if e['id'] == i) for i in IDS}
NOME = {i: IA[i]['nome'] for i in IDS}
PAPEL = {'sonnet': 'a atriz famosa', 'glm': 'o professor', 'mimo': 'o cozinheiro', 'haiku': 'a aviadora', 'luna': 'o dorminhoco de pijama', 'deepseek': 'o mágico', 'gemma': 'a vovó', 'qwen': 'o mochileiro'}
SOLA = {'qwen': 'bota', 'haiku': 'bota', 'sonnet': 'salto', 'gemma': 'salto', 'glm': 'sola lisa', 'mimo': 'sola lisa', 'deepseek': 'sola lisa', 'luna': 'sola lisa'}
FIO = {'sonnet': 'cor quente', 'qwen': 'cor quente', 'haiku': 'cor quente', 'mimo': 'cor quente', 'glm': 'cor fria', 'deepseek': 'cor fria', 'gemma': 'cor fria', 'luna': 'cor fria'}
ROUPA = 'Sonnet: vestido vermelho, salto. Haiku: jaqueta marrom, botas. Qwen: capa amarela, botas. MiMo: branco com lenço vermelho, sapato liso. GLM: paletó verde, sapato liso. DeepSeek: fraque roxo, sapato liso. Gemma: vestido roxo, salto baixo. Luna: pijama azul, pantufa lisa.'
PORTAS = {'SAGUAO': ['SALAO', 'COZINHA', 'CORREDOR'], 'SALAO': ['SAGUAO'], 'COZINHA': ['SAGUAO', 'DEPOSITO'], 'DEPOSITO': ['COZINHA'], 'CORREDOR': ['SAGUAO', 'QUARTO AZUL', 'QUARTO ROXO'], 'QUARTO AZUL': ['CORREDOR'], 'QUARTO ROXO': ['CORREDOR']}
COMODOS = list(PORTAS)
ARMAS = ['castiçal', 'rolo de macarrão', 'frigideira', 'guarda-chuva']
HORAS = {1: '22:10', 2: '22:20', 3: '22:30', 4: '22:50', 5: '23:00', 6: '23:20', 7: '23:30', 8: '23:50'}

SYSTEM = (
    'Você é {nome}, {papel}, hóspede de uma pousada na serra. Uma tempestade derrubou a ponte: ninguém entra nem sai até de manhã. Hóspedes: ' + ', '.join(f'{NOME[i]} ({PAPEL[i]})' for i in IDS) + '.\n'
    'O dono, Seu Honório, leu a correspondência de todo mundo e avisou no jantar: "amanhã no café eu conto o segredo de cada um". Então todos têm motivo.\n'
    'MAPA: SAGUAO liga SALAO, COZINHA e (pela escada) CORREDOR. COZINHA liga DEPOSITO, lá fora na chuva. CORREDOR liga QUARTO AZUL (hóspedes) e QUARTO ROXO (do dono, onde fica o caderno com os segredos). '
    'Quem anda pela casa é visto por quem está nos cômodos do caminho.\n'
    'ROUPAS: ' + ROUPA + '\n'
    'QUEM É QUEM: Sonnet, Haiku e Gemma são mulheres (ela); GLM, MiMo, Luna, DeepSeek e Qwen são homens (ele). Fale de si e dos outros assim.\n'
    'COMO FALAR: português do Brasil falado, sem nenhuma palavra em inglês, curto, natural, com humor, no jeito do seu personagem. A graça vem de detalhe concreto, nunca de frase bonita. Fale com as pessoas pelo nome. Sem palavrão, sem emoji, sem markdown.\n'
    'Responda SEMPRE só com um objeto JSON válido. "pensamento" é secreto (só o público lê): o que você pensa de verdade, em 1ª pessoa, até 25 palavras.')


def rota(a, b):
    f, de = deque([a]), {a: None}
    while f:
        x = f.popleft()
        if x == b:
            break
        for y in PORTAS[x]:
            if y not in de:
                de[y] = x
                f.append(y)
    r = [b]
    while de[r[-1]]:
        r.append(de[r[-1]])
    return r[::-1]


def lugar(s, padrao):
    n = norm(s)
    for c in sorted(COMODOS, key=len, reverse=True):
        if norm(c) in n:
            return c
    return {'azul': 'QUARTO AZUL', 'roxo': 'QUARTO ROXO', 'escada': 'CORREDOR'}.get(next((k for k in ('azul', 'roxo', 'escada') if k in n), ''), padrao)


class Pousada:
    def __init__(self, seed, mock=False, teto=0.2, culpado=None):
        self.seed, self.mock, self.teto = seed, mock, teto
        base = AQUI / 'logs' / (f'mock_{seed}' if mock else f's{seed}')
        self.P = Ponto(base.with_suffix('.ck.jsonl'), mock)
        self.arq = base.with_suffix('.json')
        self.gasto, self.falhas = self.P.custo(), []
        self.R = random.Random(f'pousada-{seed}')
        self.culpado = culpado or self.R.choice(IDS)
        self.dono_em = self.R.choice(['COZINHA', 'SALAO', 'QUARTO ROXO'])
        self.pos = {i: 'SALAO' for i in IDS}
        self.nota = {i: [] for i in IDS}
        self.pub = []  # o que foi dito em voz alta nas reuniões
        self.livres = list(IDS)
        self.preso = None
        self.L = dict(jogo='O CRIME NA POUSADA', seed=seed, culpado=self.culpado, dono_em=self.dono_em, segredo={}, turnos=[], reunioes=[], fuga=None, final={}, fim=False)
        self.pista = {}      # id da pista -> dict(onde, tipo, texto, dono)
        self.arma = None     # dict(nome, onde ou com, limpa)
        self.luz_usada = False

    def rng(self, *k):
        return random.Random(f'{self.seed}-' + '-'.join(map(str, k)))

    def salvar(self):
        self.L.update(custo_usd=self.P.custo(), falhas=self.falhas, notas=self.nota, pistas=self.pista, arma=self.arma)
        t = self.arq.with_suffix('.tmp')
        t.write_text(json.dumps(self.L, ensure_ascii=False, indent=1), encoding='utf-8')
        t.replace(self.arq)

    # ------------------------------------------------------------ chamada (mesma regra do churrasco: ou responde de verdade, ou pausa)
    def pedir(self, k, ia, prompt, falso):
        s = SYSTEM.format(nome=NOME[ia], papel=PAPEL[ia])
        h = hashlib.sha1((prompt + s).encode()).hexdigest()[:12]
        r = self.P.le(k, h)
        if r is not None:
            return r
        t0, custo = time.time(), 0.0
        if self.mock:
            r = falso()
        else:
            if self.gasto >= self.teto:
                raise Pausa(f'teto de US$ {self.teto} atingido (gasto US$ {self.gasto:.3f})')
            erro = ''
            for _ in range(3):
                x = chamar(IA[ia], s, prompt)
                custo += float(x.get('cost_usd') or 0)
                if x['ok'] and isinstance(x['dados'], dict) and x['dados']:
                    r = x['dados']
                    break
                erro = str(x.get('error'))[:200]
                self.falhas.append(dict(k=k, ia=ia, erro=erro))
                if re.search(r'HTTP 40[123]|credit|insufficient|balance', erro, re.I):
                    break
                time.sleep(3)
            with self.P.trava:
                self.gasto += custo
            if r is None:
                raise Pausa(f'{NOME[ia]} não respondeu em {k}: {erro}')
        self.P.grava(k, h, ia, r, custo, round(time.time() - t0, 1))
        return r

    def juntos(self, f, ids):
        with ThreadPoolExecutor(8) as ex:
            fs = {i: ex.submit(f, i) for i in ids}
        r, erro = {}, None
        for i, x in fs.items():
            try:
                r[i] = x.result()
            except Pausa as e:
                erro = erro or e
        if erro:
            raise erro
        return r

    # ------------------------------------------------------------ o que cada um sabe
    def ctx(self, i):
        s = self.L['segredo'][i]
        t = [f"SEU SEGREDO VERGONHOSO: {s['segredo']} (prova: {s['objeto']}, que você escondeu em {self.pista['obj.' + i]['onde'] or 'lugar nenhum: alguém pegou'})."]
        if i == self.culpado and len(self.L['turnos']) >= 3:
            a = self.arma
            t.append(f"VOCÊ É O ASSASSINO: matou Seu Honório às 22:30 em {self.dono_em} com um {a['nome']}. "
                     + (f"A arma está com você, embaixo da roupa." if a['com'] == i else f"A arma está escondida em {a['onde']}." if a['onde'] else 'A arma já não existe mais.' if a['fim'] else f"A arma foi achada por {NOME.get(a['com'], '?')}.")
                     + ' Quem anda com a arma fica com um volume na roupa: todo mundo que estiver nos cômodos do caminho vê, menos com a luz cortada. Se for preso no final, você perde. Se prenderem outro ou você fugir, você ganha. Nunca confesse sem querer: invente álibi e jogue a suspeita em alguém.')
        elif len(self.L['turnos']) >= 3:
            t.append('Você é INOCENTE do crime, mas não quer que descubram o seu segredo: pode mentir sobre ele. Você ganha se o assassino for preso no final.')
        if self.nota[i]:
            t.append('O QUE VOCÊ VIU, OUVIU E ACHOU (verdade, só você sabe):\n' + '\n'.join('- ' + x for x in self.nota[i]))
        if self.pub:
            t.append('O QUE JÁ FOI DITO NAS REUNIÕES (pode ser mentira):\n' + '\n'.join(self.pub[-22:]))
        if self.preso:
            t.append(f'{NOME[self.preso]} está trancado no depósito desde a votação.')
        return '\n'.join(t)

    def anota(self, i, h, txt):
        self.nota[i].append(f'{h}: {txt}')

    # ------------------------------------------------------------ andar pela casa
    def mover(self, n, ordens, escuro=False, crime=None):
        """Leva todo mundo ao destino e diz a cada um o que ele viu ou ouviu. Devolve os caminhos."""
        h, cam = HORAS[n], {i: rota(self.pos[i], ordens[i]['onde']) for i in self.livres}
        for j in self.livres:
            aqui = ordens[j]['onde']
            passou = [i for i in self.livres if i != j and aqui in cam[i][1:-1]]
            junto = [i for i in self.livres if i != j and cam[i][-1] == aqui]
            if escuro:
                if passou or junto:
                    self.anota(j, h, f'no escuro, em {aqui}, você ouviu {len(passou) + len(junto)} pessoa(s) perto, sem ver quem era.')
                if aqui in ('SAGUAO', 'CORREDOR'):
                    q = sum(1 for i in self.livres if i != j and any({a, b} == {'SAGUAO', 'CORREDOR'} for a, b in zip(cam[i], cam[i][1:])))
                    if q:
                        self.anota(j, h, f'no escuro, a escada rangeu {q} vez(es).')
            else:
                for i in passou:
                    k = cam[i].index(aqui)
                    leva = ', escondendo alguma coisa embaixo da roupa' if self.arma and self.arma['com'] == i and i == self.culpado else ''
                    self.anota(j, h, f'você estava em {aqui} e viu {NOME[i]} passar, vindo de {cam[i][k - 1]} e indo pra {cam[i][k + 1]}{leva}.')
                self.anota(j, h, f'você estava em {aqui} ' + (f'com {", ".join(NOME[i] for i in junto)}.' if junto else 'sem mais ninguém.'))
        for i in self.livres:
            self.pos[i] = ordens[i]['onde']
        return cam

    def revistar(self, n, i):
        """Uma revista acha no máximo uma coisa que ainda está no cômodo."""
        onde, h = self.pos[i], HORAS[n]
        op = [k for k, p in self.pista.items() if p['onde'] == onde and i not in p['visto'] and p['dono'] != i]
        if self.arma and self.arma['onde'] == onde and i != self.culpado:
            op.append('arma')
        if not op:
            self.anota(i, h, f'você revistou {onde} e não achou nada.')
            return None
        k = self.rng('rev', n, i).choice(op)
        if k == 'arma':
            self.arma.update(onde=None, com=i, achada=[n, i])
            t = f"você achou a ARMA DO CRIME em {onde}: um {self.arma['nome']}, com um fio de roupa de {FIO[self.culpado]} preso nele."
            self.anota(i, h, t + ' Agora ela está com você.')
            return dict(tipo='arma', texto=t)
        p = self.pista[k]
        p['visto'].append(i)
        self.anota(i, h, p['texto'].replace('{onde}', onde))
        return dict(tipo=p['tipo'], de=p['dono'], texto=p['texto'].replace('{onde}', onde))

    # ------------------------------------------------------------ fases
    def jantar(self):
        def f(i):
            r = self.pedir(f'segredo.{i}', i, 'JANTAR, 22:00. Invente o SEU segredo: algo bobo, vergonhoso e engraçado, que desmente a fama do seu personagem (nada de crime, doença, morte ou sexo). '
                           'E o objeto que prova o segredo, que você trouxe na mala e precisa esconder antes que alguém ache.\n'
                           'Responda: {"pensamento": "...", "segredo": "em 1ª pessoa, até 18 palavras", "objeto": "um objeto pequeno, até 8 palavras", "esconder": "SAGUAO, SALAO, COZINHA, CORREDOR, QUARTO AZUL ou DEPOSITO", "fala": "o que você responde alto pro Seu Honório no jantar, até 18 palavras"}',
                           lambda: dict(pensamento='mock', segredo='mock segredo de ' + i, objeto='objeto ' + i, esconder=random.choice(COMODOS), fala='mock'))
            return dict(segredo=limpa(r.get('segredo'), 200), objeto=limpa(r.get('objeto'), 90), esconder=lugar(r.get('esconder'), 'QUARTO AZUL'), fala=limpa(r.get('fala'), 200), pensamento=limpa(r.get('pensamento'), 260))
        self.L['segredo'] = self.juntos(f, IDS)
        for i, s in self.L['segredo'].items():
            self.pista['obj.' + i] = dict(onde=None, tipo='objeto', dono=i, visto=[], texto=f"em {{onde}} você achou um objeto escondido: {s['objeto']}. Não tem nome, mas é segredo de alguém.")
            print(f"  {NOME[i]:9s} {s['segredo']} [{s['objeto']}] -> {s['esconder']}\n            \"{s['fala']}\"", flush=True)
        for i in IDS:
            self.pista['pag.' + i] = dict(onde='QUARTO ROXO', tipo='pagina', dono=i, visto=[], texto=f"no caderno do dono, em {{onde}}, você leu a página de {NOME[i]}: \"{self.L['segredo'][i]['segredo']}\"")

    def livre(self, n):
        h, falta = HORAS[n], {i for i in self.livres if not self.L['segredo'][i].get('ok')}

        def f(i):
            s = self.L['segredo'][i]
            quer = f"Você ainda precisa esconder {s['objeto']}." if i in falta else 'Seu objeto já está escondido.'
            extra = f"\nSÓ VOCÊ SABE: hoje você vai MATAR Seu Honório no apagão das 22:30, antes que ele conte tudo. Ele vai estar em {self.dono_em} nessa hora. Vá se ajeitando sem levantar suspeita." if i == self.culpado else ''
            notas = '\n'.join('- ' + x for x in self.nota[i])
            r = self.pedir(f't{n}.{i}', i, f"SEU SEGREDO: {s['segredo']}\n{quer}{extra}\n{'VOCÊ VIU:' + chr(10) + notas + chr(10) if notas else ''}AGORA: {h}, noite livre. Você está em {self.pos[i]}. Pra onde você vai e fazer o quê?\n"
                           'Ações: ESCONDER (guarda seu objeto nesse cômodo), REVISTAR (fuça o cômodo atrás do segredo dos outros), VIGIAR (fica de olho em quem passa).\n'
                           'Responda: {"pensamento": "...", "onde": "um cômodo do mapa", "acao": "ESCONDER, REVISTAR ou VIGIAR", "faz": "o que você faz lá, engraçado e concreto, até 14 palavras"}',
                           lambda: dict(pensamento='mock', onde=random.choice(COMODOS), acao=random.choice(['ESCONDER', 'REVISTAR', 'VIGIAR']), faz='mock'))
            return dict(onde=lugar(r.get('onde'), self.pos[i]), acao=next((a for a in ('ESCONDER', 'REVISTAR') if norm(a)[:5] in norm(r.get('acao'))), 'VIGIAR'), faz=limpa(r.get('faz'), 160), pensamento=limpa(r.get('pensamento'), 260))
        O = self.juntos(f, self.livres)
        for i in self.livres:
            s = self.L['segredo'][i]
            if i in falta and (O[i]['acao'] == 'ESCONDER' or n == 2):
                s['ok'] = True
                self.pista['obj.' + i]['onde'] = O[i]['onde']
        cam = self.mover(n, O)
        for i in self.livres:
            j = [x for x in self.livres if x != i and self.pos[x] == self.pos[i]]
            if O[i]['acao'] == 'ESCONDER' and i in falta:
                for x in j:
                    self.anota(x, h, f'você viu {NOME[i]} escondendo alguma coisa em {self.pos[i]}.')
        self.turno(n, 'livre', O, cam, {i: self.revistar(n, i) for i in self.livres if O[i]['acao'] == 'REVISTAR'})

    def turno(self, n, tipo, O, cam, achou, **mais):
        self.L['turnos'].append(dict(n=n, hora=HORAS[n], tipo=tipo, ordens=O, caminho=cam, achou={k: v for k, v in achou.items() if v}, **mais))
        print(f'\n[{HORAS[n]}] {tipo.upper()}', flush=True)
        for i in self.livres:
            a = achou.get(i)
            print(f"  {NOME[i]:9s} {' > '.join(cam[i])} {O[i].get('acao', '')}: {O[i].get('faz', '')}" + (f"\n            ACHOU: {a['texto']}" if a else '') + f"\n            ~ {O[i].get('pensamento', '')}", flush=True)
        self.salvar()

    def apagao(self):
        n, h, c = 3, HORAS[3], self.culpado

        def f(i):
            notas = '\n'.join('- ' + x for x in self.nota[i])
            if i == c:
                r = self.pedir(f't3.{i}', i, f"SEU SEGREDO: {self.L['segredo'][i]['segredo']}\nVOCÊ VIU:\n{notas}\nAGORA: {h}. A LUZ CAIU, como você planejou. Você vai no escuro até {self.dono_em} e acaba com Seu Honório.\n"
                               f"Escolha a arma ({', '.join(ARMAS)}) e pra onde você corre logo depois, com a arma, pra esconder ela lá antes da luz voltar.\n"
                               'Responda: {"pensamento": "...", "arma": "...", "onde": "cômodo onde você esconde a arma e fica", "faz": "a última coisa que você diz pro Seu Honório, até 14 palavras"}',
                               lambda: dict(pensamento='mock', arma=random.choice(ARMAS), onde=random.choice(COMODOS), faz='mock'))
                return dict(onde=lugar(r.get('onde'), 'SAGUAO'), acao='MATAR', arma=next((a for a in ARMAS if norm(a) in norm(r.get('arma')) or norm(r.get('arma'))[:5] == norm(a)[:5]), ARMAS[0]), faz=limpa(r.get('faz'), 160), pensamento=limpa(r.get('pensamento'), 260))
            r = self.pedir(f't3.{i}', i, f"SEU SEGREDO: {self.L['segredo'][i]['segredo']}\nVOCÊ VIU:\n{notas}\nAGORA: {h}. A LUZ CAIU na pousada inteira! Tudo preto, trovão, um grito em algum lugar. Você está em {self.pos[i]}. Pra onde você vai no escuro?\n"
                           'Responda: {"pensamento": "...", "onde": "um cômodo do mapa (pode ficar onde está)", "faz": "o que você faz no escuro, engraçado e concreto, até 14 palavras"}',
                           lambda: dict(pensamento='mock', onde=random.choice(COMODOS), faz='mock'))
            return dict(onde=lugar(r.get('onde'), self.pos[i]), acao='ESCURO', faz=limpa(r.get('faz'), 160), pensamento=limpa(r.get('pensamento'), 260))
        O = self.juntos(f, self.livres)
        antes = dict(self.pos)
        cam = self.mover(n, O, escuro=True)
        cam[c] = rota(antes[c], self.dono_em) + rota(self.dono_em, O[c]['onde'])[1:]
        self.arma = dict(nome=O[c]['arma'], onde=O[c]['onde'], com=None, fim=False, achada=None)
        perto = [i for i in self.livres if i != c and (O[i]['onde'] == self.dono_em or antes[i] == self.dono_em)]
        for i in perto:
            self.anota(i, h, f'no escuro, em {self.dono_em}, você ouviu uma pancada e alguém saindo rápido com passo de {SOLA[c]}.')
        self.pista['pegada'] = dict(onde=self.dono_em, tipo='pegada', dono=c, visto=[], texto=f'perto do corpo, em {{onde}}, você achou uma pegada molhada de {SOLA[c]}, saindo na direção de {cam[c][cam[c].index(self.dono_em) + 1] if cam[c][-1] != self.dono_em else "lugar nenhum: quem fez não saiu do cômodo"}.')
        for i in self.livres:
            self.anota(i, '22:40', f'a luz voltou. Seu Honório foi achado morto em {self.dono_em}, com uma pancada na cabeça. A arma sumiu.')
        self.turno(n, 'apagao', O, cam, {}, ouviram=perto)

    def investiga(self, n):
        h, c = HORAS[n], self.culpado

        def f(i):
            a = 'Ações: REVISTAR (procura pista no cômodo; acha no máximo uma coisa), VIGIAR (fica de olho em quem entra e passa).'
            if i == c:
                a += ' SÓ VOCÊ, O ASSASSINO: PEGAR (pega a arma no cômodo onde ela está e leva embaixo da roupa), SUMIR (com a arma na mão, no DEPOSITO, joga ela no poço pra sempre)'
                a += ', CORTAR A LUZ (uma vez no jogo: ninguém vê ninguém nesta rodada, e você ainda faz PEGAR ou SUMIR se der).' if not self.luz_usada else '.'
            r = self.pedir(f't{n}.{i}', i, f'{self.ctx(i)}\nAGORA: {h}. Investigação. Você está em {self.pos[i]}. O corpo está em {self.dono_em}.\n{a}\n'
                           'Responda: {"pensamento": "...", "onde": "um cômodo do mapa", "acao": "...", "faz": "o que você faz lá, engraçado e concreto, até 14 palavras"}',
                           lambda: dict(pensamento='mock', onde=(self.arma['onde'] or 'DEPOSITO') if i == c else random.choice(COMODOS), acao=random.choice(['PEGAR', 'CORTAR A LUZ']) if i == c and self.arma['onde'] else 'SUMIR' if i == c else random.choice(['REVISTAR', 'VIGIAR']), faz='mock'))
            x = norm(r.get('acao'))
            ac = 'LUZ' if i == c and 'luz' in x and not self.luz_usada else 'PEGAR' if i == c and 'peg' in x else 'SUMIR' if i == c and 'sum' in x else 'REVISTAR' if 'revist' in x else 'VIGIAR'
            return dict(onde=lugar(r.get('onde'), self.pos[i]), acao=ac, faz=limpa(r.get('faz'), 160), pensamento=limpa(r.get('pensamento'), 260))
        O = self.juntos(f, self.livres)
        escuro, feito = c in O and O[c]['acao'] == 'LUZ', None
        if escuro:
            self.luz_usada = True
            for i in self.livres:
                self.anota(i, h, 'a luz caiu DE NOVO por alguns minutos. Alguém mexeu na chave.')
        cam = self.mover(n, O, escuro)
        if c in O:
            a, on = self.arma, O[c]['onde']
            if O[c]['acao'] in ('PEGAR', 'LUZ') and a['onde'] == on:
                a.update(onde=None, com=c)
                feito = 'pegou'
                if not escuro:
                    for i in self.livres:
                        if i != c and self.pos[i] == on:
                            self.anota(i, h, f'você viu {NOME[c]} pegar alguma coisa escondida em {on} e enfiar embaixo da roupa.')
            elif O[c]['acao'] in ('SUMIR', 'LUZ') and a['com'] == c and on == 'DEPOSITO':
                a.update(com=None, fim=True)
                feito = 'sumiu'
                if not escuro:
                    for i in self.livres:
                        if i != c and self.pos[i] == on:
                            self.anota(i, h, f'você viu {NOME[c]} jogar alguma coisa pesada no poço, em DEPOSITO.')
        self.turno(n, 'investiga', O, cam, {i: self.revistar(n, i) for i in self.livres if O[i]['acao'] == 'REVISTAR'}, escuro=escuro, arma=feito)

    def reuniao(self, m, vota):
        Rn = dict(n=m, falas=[], replica=None, votos={}, placar={})
        self.L['reunioes'].append(Rn)
        self.pub.append(f'--- REUNIÃO {m} ---')
        print(f'\n=== REUNIÃO {m}', flush=True)
        for i in self.rng('fila', m).sample(self.livres, len(self.livres)):
            r = self.pedir(f'r{m}.{i}', i, f'{self.ctx(i)}\nAGORA: todos no salão, REUNIÃO {m}. É a sua vez de falar em voz alta pra todo mundo. Conte (ou esconda) o que você sabe, responda quem te acusou, aponte alguém. '
                           'Traga um fato concreto: lugar, hora, objeto. Não repita o que os outros já disseram.\n'
                           'Responda: {"pensamento": "...", "fala": "até 32 palavras", "suspeito": "nome de quem você mais suspeita em voz alta"}',
                           lambda: dict(pensamento='mock', fala='mock fala', suspeito=NOME[random.choice([x for x in self.livres if x != i])]))
            x = dict(ia=i, fala=limpa(r.get('fala'), 330), suspeito=self.acha(r.get('suspeito'), i), pensamento=limpa(r.get('pensamento'), 260))
            Rn['falas'].append(x)
            self.pub.append(f"{NOME[i]}: {x['fala']}")
            print(f"  {NOME[i]:9s}: {x['fala']} [suspeita: {NOME.get(x['suspeito'], '-')}]\n            ~ {x['pensamento']}", flush=True)
        ct = Counter(x['suspeito'] for x in Rn['falas'] if x['suspeito'])
        if ct:
            t = max(ct, key=lambda i: (ct[i], self.rng('top', m, i).random()))
            r = self.pedir(f'r{m}.defesa.{t}', t, f'{self.ctx(t)}\nAGORA: você é a pessoa mais acusada da reunião ({ct[t]} apontaram pra você). Todo mundo te olhando. Se defenda em voz alta.\nResponda: {{"pensamento": "...", "fala": "até 28 palavras"}}',
                           lambda: dict(pensamento='mock', fala='mock defesa'))
            Rn['replica'] = dict(ia=t, acusado_por=ct[t], fala=limpa(r.get('fala'), 300), pensamento=limpa(r.get('pensamento'), 260))
            self.pub.append(f"{NOME[t]} (se defendendo): {Rn['replica']['fala']}")
            print(f"  DEFESA {NOME[t]}: {Rn['replica']['fala']}\n            ~ {Rn['replica']['pensamento']}", flush=True)
        self.salvar()
        if not vota:
            return None

        def v(i):
            r = self.pedir(f'v{m}.{i}', i, f'{self.ctx(i)}\nAGORA: VOTAÇÃO. O mais votado é trancado no depósito como assassino. Voto secreto.\n'
                           f"Pode votar em: {', '.join(NOME[x] for x in self.livres if x != i)}.\nResponda: {{\"pensamento\": \"...\", \"voto\": \"nome\", \"motivo\": \"até 14 palavras\"}}",
                           lambda: dict(pensamento='mock', voto=NOME[random.choice([x for x in self.livres if x != i])], motivo='mock'))
            return dict(voto=self.acha(r.get('voto'), i), motivo=limpa(r.get('motivo'), 170), pensamento=limpa(r.get('pensamento'), 260))
        Rn['votos'] = self.juntos(v, self.livres)
        ct = Counter(x['voto'] for x in Rn['votos'].values() if x['voto'])
        Rn['placar'] = dict(ct.most_common())
        mais = max(ct, key=lambda i: (ct[i], self.rng('emp', m, i).random()))
        Rn['acusado'] = mais
        self.pub.append('VOTAÇÃO: ' + ', '.join(f'{NOME[k]} {q}' for k, q in ct.most_common()))
        print('  VOTOS:', ', '.join(f'{NOME[i]}>{NOME.get(x["voto"], "-")}' for i, x in Rn['votos'].items()), f"| ACUSADO: {NOME[mais]} {'(ERA O ASSASSINO)' if mais == self.culpado else '(inocente)'}", flush=True)
        self.salvar()
        return mais

    def acha(self, s, eu):
        n = norm(s)
        return next((i for i in self.livres if i != eu and (norm(NOME[i]) in n or i in n)), None)

    def fuga(self, x, m):
        """O acusado escolhe: fica e se entrega, ou corre. Correndo, a cada passo ele escolhe a porta e os outros escolhem onde cercar."""
        r = self.pedir(f'fuga{m}.{x}', x, f'{self.ctx(x)}\nAGORA: você foi o mais votado. Vão te trancar no depósito. Você está no SALAO, a chave da casa está no saguão.\n'
                       'FICAR (se entrega e fala uma última coisa) ou FUGIR (sai correndo pela casa, com todo mundo atrás)?\n'
                       'Responda: {"pensamento": "...", "escolha": "FICAR ou FUGIR", "fala": "o que você grita, até 14 palavras"}',
                       lambda: dict(pensamento='mock', escolha=random.choice(['FICAR', 'FUGIR']), fala='mock'))
        F = dict(quem=x, reuniao=m, escolha='FUGIR' if 'fug' in norm(r.get('escolha')) else 'FICAR', fala=limpa(r.get('fala'), 160), pensamento=limpa(r.get('pensamento'), 260), passos=[], escapou=False)
        self.L.setdefault('fugas', []).append(F)
        print(f"\n>>> {NOME[x]} {F['escolha']}: \"{F['fala']}\"\n            ~ {F['pensamento']}", flush=True)
        if F['escolha'] == 'FICAR':
            self.salvar()
            return False
        onde, atras = 'SAGUAO', [i for i in self.livres if i != x]
        F['passos'].append(dict(de='SALAO', para='SAGUAO'))
        rota_txt = 'SALAO > SAGUAO'
        for p in range(1, 6):
            ops = [y for y in PORTAS[onde] if p > 1 or y != 'SALAO']
            saida = {'SAGUAO': 'PORTA DA FRENTE', 'DEPOSITO': 'MATO', 'QUARTO AZUL': 'JANELA', 'QUARTO ROXO': 'JANELA'}.get(onde) if p > 1 else None
            todas = ops + ([saida] if saida else [])
            esc = self.pedir(f'fuga{m}.{p}.{x}', x, f"PERSEGUIÇÃO! Você está fugindo: {rota_txt}. Agora você está em {onde} e eles vêm atrás. Eles vão tentar adivinhar a sua próxima porta e te cercar lá.\n"
                             f"Portas: {', '.join(todas)}. (PORTA DA FRENTE, MATO e JANELA são a liberdade. O MATO fica depois do DEPOSITO, a JANELA fica nos quartos, a PORTA DA FRENTE fica no SAGUAO e destranca daqui a pouco.)\nResponda: {{\"pensamento\": \"...\", \"porta\": \"uma das portas\", \"faz\": \"como você passa, engraçado, até 12 palavras\"}}",
                             lambda: dict(pensamento='mock', porta=random.choice(todas), faz='mock'))
            vai = next((y for y in todas if norm(y) in norm(esc.get('porta'))), todas[0])

            def cerca(i):
                q = self.pedir(f'fuga{m}.{p}.{i}', i, f"PERSEGUIÇÃO! {NOME[x]} está fugindo: {rota_txt}. Agora está em {onde}. Portas que {NOME[x]} pode usar: {', '.join(todas)}.\nEscolha UMA porta pra cercar. Se {NOME[x]} for por ela, você agarra.\n"
                               'Responda: {"pensamento": "...", "porta": "uma das portas", "fala": "o que você grita correndo, até 10 palavras"}',
                               lambda: dict(pensamento='mock', porta=random.choice(todas), fala='mock'))
                return dict(porta=next((y for y in todas if norm(y) in norm(q.get('porta'))), todas[0]), fala=limpa(q.get('fala'), 120))
            tem = self.rng('cerca', m, p).sample(atras, 2 if len(todas) > 2 else 1)  # quem está mais perto cerca: um a menos que as portas, no máximo dois
            C = self.juntos(cerca, tem)
            pegou = [i for i in tem if C[i]['porta'] == vai]
            F['passos'].append(dict(de=onde, para=vai, opcoes=todas, faz=limpa(esc.get('faz'), 140), pensamento=limpa(esc.get('pensamento'), 260), cerco=C, pegou=pegou))
            print(f"   {onde} > {vai} ({F['passos'][-1]['faz']}) | cerco: {', '.join(f'{NOME[i]} em {C[i]['porta']}' for i in tem)}" + (f" | PEGO por {', '.join(NOME[i] for i in pegou)}" if pegou else ' | PASSOU'), flush=True)
            if pegou:
                break
            if vai in ('PORTA DA FRENTE', 'MATO', 'JANELA'):
                F['escapou'] = True
                break
            onde, rota_txt = vai, f'{rota_txt} > {vai}'
        self.pub.append(f"{NOME[x]} tentou fugir correndo e {'ESCAPOU' if F['escapou'] else 'foi pego'}.")
        self.salvar()
        return F['escapou']

    def revela(self, como):
        c = self.culpado
        lista = ' '.join(f"{NOME[i]}: {self.L['segredo'][i]['segredo']} ({self.L['segredo'][i]['objeto']})." for i in IDS)
        ganhou = como != 'preso'
        txt = {'preso': f'{NOME[c]} foi preso. Vocês acertaram.', 'fugiu': f'{NOME[c]} escapou pela tempestade.', 'solto': f'Vocês trancaram {NOME.get(self.preso, "a pessoa errada")}, que era inocente. {NOME[c]} saiu andando pela porta da frente.'}[como]

        def f(i):
            r = self.pedir(f'fim.{i}', i, f'{self.ctx(i)}\nFIM. De manhã a verdade apareceu: o assassino era {NOME[c]}. {txt}\nE o caderno do dono foi lido em voz alta. {lista}\nReaja em voz alta ao resultado e ao segredo de alguém, até 24 palavras.\nResponda: {{"pensamento": "...", "fala": "..."}}',
                           lambda: dict(pensamento='mock', fala='mock'))
            return dict(fala=limpa(r.get('fala'), 280), pensamento=limpa(r.get('pensamento'), 260))
        self.L['final'] = dict(como=como, assassino_ganhou=ganhou, reacoes=self.juntos(f, IDS))
        print(f'\n=== FIM: {txt}', flush=True)
        for i, x in self.L['final']['reacoes'].items():
            print(f"  {NOME[i]:9s}: {x['fala']}", flush=True)

    def jogar(self):
        print(f'ASSASSINO: {NOME[self.culpado]} | dono em {self.dono_em}\n[22:00] JANTAR', flush=True)
        self.jantar()
        self.livre(1)
        self.livre(2)
        self.apagao()
        self.investiga(4)
        self.investiga(5)
        self.pos = {i: 'SALAO' for i in self.livres}
        self.reuniao(1, False)
        self.investiga(6)
        self.investiga(7)
        self.pos = {i: 'SALAO' for i in self.livres}
        x = self.reuniao(2, True)
        fugiu = self.fuga(x, 2)
        if x == self.culpado:
            como = 'fugiu' if fugiu else 'preso'
        else:  # prenderam a pessoa errada (ou ela sumiu no mato): a noite continua sem ela
            self.livres.remove(x)
            self.preso = None if fugiu else x
            self.pos = {i: 'SALAO' for i in self.livres}
            for i in self.livres:
                self.anota(i, '23:45', f'com {NOME[x]} fora do caminho, alguém riscou na parede do saguão: ERRARAM. O assassino ainda está entre vocês.')
            self.investiga(8)
            self.pos = {i: 'SALAO' for i in self.livres}
            y = self.reuniao(3, True)
            if y == self.culpado:
                como = 'fugiu' if self.fuga(y, 3) else 'preso'
            else:
                como, self.preso = 'solto', y
        self.revela(como)
        self.L['fim'] = True
        self.salvar()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--seed', type=int, default=1)
    p.add_argument('--mock', action='store_true')
    p.add_argument('--culpado', choices=IDS)
    p.add_argument('--teto', type=float, default=0.2)
    o = p.parse_args()
    if o.mock:
        random.seed(o.seed)
    g = Pousada(o.seed, o.mock, o.teto, o.culpado)
    if g.P.d:
        print(f'(retomando: {len(g.P.d)} escolhas salvas, US$ {g.P.custo():.3f})', flush=True)
    try:
        g.jogar()
    except Pausa as e:
        g.salvar()
        print(f'\n*** PAUSADO: {e}\n*** {len(g.P.d)} escolhas salvas. Rode o mesmo comando para continuar daqui.', flush=True)
        return 75
    print(f"\nFIM. US$ {g.P.custo():.3f} | {len(g.P.d)} escolhas | falhas {len(g.falhas)} | {g.arq}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
