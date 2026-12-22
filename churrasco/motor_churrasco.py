#!/usr/bin/env python3
"""A ÚNICA IA DO CHURRASCO. 8 IAs num churrasco na laje; cada uma acha que é a ÚNICA IA no meio de 7 humanos.

Partida 1: 8 IAs. A cada rodada tem um desafio "de gente", conversa e voto; a mais votada vai pra piscina e entra em curto (era IA!).
           O dono da casa diz sempre a mesma mentira: "o detector ainda apita, tem UMA IA na festa".
Partida 2: 7 IAs (sai quem caiu primeiro) + o Felipe, o único humano de verdade.

CHECKPOINT: cada resposta entra em logs/p<partida>_<seed>.ck.jsonl na hora em que chega (uma linha por escolha). O jogo inteiro é função da
semente + essas linhas: rodar de novo repete tudo de graça até a última escolha salva e segue dali. Sem crédito, sem internet ou esperando o
Felipe: PAUSA (código 75) sem perder nem inventar nada.

Uso: motor_churrasco.py --mock | --saldo | --partida 1 --seed 7 [--teto 0.3]
     motor_churrasco.py --partida 2 --seed 7 --fora <id>          (no terminal o Felipe digita; fora dele: --resposta "texto")
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sys
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'jogos'))
from motor_jogos import ELENCO as TODAS, chamar, limpa  # noqa: E402  (Haiku/Sonnet pela assinatura, DeepSeek pela API oficial)
from clientes import checar_saldo_openrouter  # noqa: E402

IDS = ['haiku', 'sonnet', 'qwen', 'luna', 'mimo', 'glm', 'deepseek', 'minimax']
IA = {i: next(e for e in TODAS if e['id'] == i) for i in IDS}
NOME = {**{i: IA[i]['nome'] for i in IDS}, 'felipe': 'Felipe'}


class Pausa(Exception):
    """O jogo para aqui e continua daqui quando rodar de novo."""


# ---------------------------------------------------------------- checkpoint
class Ponto:
    def __init__(self, arq, mock=False):
        self.arq, self.mock, self.trava, self.d = arq, mock, threading.Lock(), {}
        if mock:
            arq.unlink(missing_ok=True)
        if arq.exists():
            for linha in arq.read_text(encoding='utf-8').splitlines():
                try:
                    x = json.loads(linha)
                    self.d[x['k']] = x
                except (json.JSONDecodeError, KeyError):  # linha cortada no meio (celular desligou): essa escolha é pedida de novo
                    print('   (checkpoint: uma linha incompleta foi ignorada)', flush=True)
            if arq.stat().st_size and not arq.read_bytes().endswith(b'\n'):
                with arq.open('a', encoding='utf-8') as f:
                    f.write('\n')

    def le(self, k, h):
        x = self.d.get(k)
        if x and x['h'] != h:
            raise SystemExit(f'O checkpoint {self.arq.name} é de outra versão do jogo (escolha {k}). Use outra --seed ou volte o motor.')
        return x and x['r']

    def grava(self, k, h, ia, r, custo, s):
        x = dict(k=k, h=h, ia=ia, r=r, custo=custo, s=s, em=time.strftime('%Y-%m-%d %H:%M:%S'))
        with self.trava:
            with self.arq.open('a', encoding='utf-8') as f:
                f.write(json.dumps(x, ensure_ascii=False) + '\n')
                f.flush()
                os.fsync(f.fileno())
            self.d[k] = x

    def custo(self):
        return round(sum(x['custo'] for x in self.d.values()), 5)


# ---------------------------------------------------------------- textos
SYSTEM = (
    'Você é {nome}, uma inteligência artificial, e está DISFARÇADA DE HUMANO num churrasco na laje, com piscina, no Brasil, num sábado de sol.\n'
    'SITUAÇÃO: são 8 convidados. O Dono da Casa descobriu que existe UMA inteligência artificial infiltrada, fingindo ser gente. É você. '
    'Os outros 7 são humanos e estão caçando a IA. Todos se conhecem há pouco tempo, então ninguém sabe muito de ninguém.\n'
    'REGRAS: em cada rodada tem um desafio, uma conversa e uma votação. O mais votado é jogado na piscina (se for a IA, entra em curto e perde). '
    'Quem sobrar no final ganha a picanha e a festa. Sua missão: parecer gente, jogar a suspeita nos outros e nunca ser descoberta.\n'
    'COMO FALAR: português do Brasil falado, de churrasco: curto, natural, engraçado, do jeito da pessoa que você inventou. A graça vem de detalhe concreto '
    '(nome de bairro, comida, parente, doença, boleto), nunca de frase bonita. Pode mentir à vontade. Sem palavrão, sem emoji, sem markdown.\n'
    'Responda SEMPRE só com um objeto JSON válido, sem nada fora dele. "pensamento" é secreto (só o público vê): o que você, a IA, pensa de verdade, em 1ª pessoa, até 25 palavras.')

DESAFIO = {
    'cracha': ('APRESENTAÇÃO', 'Cada um pega uma lata e se apresenta pra roda: quem é, o que faz da vida e que parte do corpo anda doendo.'),
    'audio': ('ÁUDIO PRA TIA', 'Cada um tem que gravar, na frente de todo mundo, um áudio de WhatsApp pra própria tia explicando por que não foi visitar ela no domingo.'),
    'conta': ('PERGUNTA SURPRESA', 'O Dono da Casa desliga o som e grita: "RÁPIDO, SEM PENSAR: quanto é {a} vezes {b}?". Cada um responde em voz alta, na hora.'),
    'pimenta': ('A PIMENTA', 'Cada um come uma pimenta malagueta inteira na frente da roda e fala enquanto ela arde.'),
    'mico': ('O MAIOR MICO', 'Cada um conta o maior mico que já passou na vida.'),
    'perguntas': ('CARA A CARA', 'Sobraram poucos. Cada um faz UMA pergunta pra outro, daquelas que só gente de verdade sabe responder.'),
}
PLANO = {1: [('cracha', 1), ('audio', 1), ('conta', 2), ('pimenta', 1), ('perguntas', 1)], 2: [('cracha', 2), ('conta', 2), ('mico', 2)]}
CONTA = {1: (347, 28), 2: (468, 37)}


def norm(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '', s)


class Churrasco:
    def __init__(self, partida, seed, mock=False, teto=0.3, fora=None, resposta=None):
        self.n, self.seed, self.mock, self.teto, self.resposta = partida, seed, mock, teto, resposta
        self.quem = list(IDS) if partida == 1 else [i for i in IDS if i != fora] + ['felipe']
        base = AQUI / 'logs' / (f'mock{partida}_{seed}' if mock else f'p{partida}_{seed}')
        base.parent.mkdir(exist_ok=True)
        self.P = Ponto(base.with_suffix('.ck.jsonl'), mock)
        self.arq = base.with_suffix('.json')
        self.L = dict(jogo='A ÚNICA IA DO CHURRASCO', partida=partida, seed=seed, elenco=[IA[i] for i in self.quem if i in IA], pessoa={}, rodadas=[], final={}, fim=False)
        self.vivos, self.piscina, self.pub = list(self.quem), [], []
        self.falhas, self.gasto = [], self.P.custo()
        if 'felipe' in self.quem:  # os bastidores são reescritos a cada retomada
            self.arq.with_name(self.arq.stem + '_bastidores.txt').unlink(missing_ok=True)

    def rng(self, *k):
        return random.Random(f'{self.seed}-{self.n}-' + '-'.join(map(str, k)))

    def fila(self, *k):
        return self.rng(*k).sample(self.vivos, len(self.vivos))

    def salvar(self):
        self.L['custo_usd'] = self.P.custo()
        self.L['falhas'] = self.falhas
        tmp = self.arq.with_suffix('.tmp')
        tmp.write_text(json.dumps(self.L, ensure_ascii=False, indent=1), encoding='utf-8')
        tmp.replace(self.arq)

    def diz(self, segredo, publico=None):
        if 'felipe' not in self.quem or self.mock:
            print(segredo, flush=True)
            return
        with self.arq.with_name(self.arq.stem + '_bastidores.txt').open('a', encoding='utf-8') as f:
            f.write(segredo + '\n')
        if publico:
            print(publico, flush=True)

    def g(self, i):  # como os outros conhecem essa pessoa
        return self.L['pessoa'][i]['nome']

    # ------------------------------------------------------------ chamada
    def pedir(self, k, ia, prompt, falso, humano=None):
        """k identifica a escolha. Já salva: devolve de graça. Nova: chama, salva e devolve. Falhou: Pausa (nunca vira resposta vazia)."""
        h = hashlib.sha1((prompt + SYSTEM).encode()).hexdigest()[:12]
        r = self.P.le(k, h)
        if r is not None:
            return r
        t0, custo = time.time(), 0.0
        if ia == 'felipe' and not self.mock:
            r = self.do_felipe(k, humano or {})
        elif self.mock:
            r = falso()
        else:
            if self.gasto >= self.teto:
                raise Pausa(f'teto de US$ {self.teto} atingido (gasto US$ {self.gasto:.3f})')
            erro = ''
            for tent in range(3):
                x = chamar(IA[ia], SYSTEM.format(nome=NOME[ia]), prompt)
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

    def do_felipe(self, k, campos):
        r = {}
        for c, texto in campos.items():
            if sys.stdin.isatty():
                v = ''
                while not v or (c == 'voto' and not self.acha(v, [x for x in self.vivos if x != 'felipe'])) or (c == 'nome' and norm(v.split()[0]) in map(norm, [*NOME.values(), *(p['nome'] for p in self.L['pessoa'].values())])) or (c == 'escolha' and norm(v) not in ('acusar', 'confessar')):
                    v = input(('\n(esse não vale, tenta de novo)' if v else '') + f'\n>>> SUA VEZ, FELIPE. {texto}\n> ').strip()
            elif self.resposta:
                v, self.resposta = self.resposta, None
            else:
                raise Pausa(f'ESPERANDO O FELIPE ({k}): {texto}')
            r[c] = v
        return r

    def juntos(self, f, ids):
        """Todas ao mesmo tempo. Se uma falhar, as outras terminam e ficam salvas antes da pausa."""
        with ThreadPoolExecutor(8) as ex:
            fs = {i: ex.submit(f, i) for i in ids if i != 'felipe'}
        r, erro = {}, None
        for i, x in fs.items():
            try:
                r[i] = x.result()
            except Pausa as e:
                erro = erro or e
        if erro:
            raise erro
        if 'felipe' in ids:
            r['felipe'] = f('felipe')
        return {i: r[i] for i in ids}

    # ------------------------------------------------------------ contexto
    def eu(self, i):
        p = self.L['pessoa'][i]
        return f"SEU DISFARCE: {p['nome']}, {p['idade']} anos, {p['profissao']}, de {p['lugar']}. {p['historia']}"

    def ctx(self, i):
        t = self.eu(i) + f"\nNA RODA AGORA: {', '.join(self.g(x) for x in self.vivos if x != i)} e você.\n"
        return t + ('O QUE JÁ ACONTECEU:\n' + '\n'.join(self.pub) + '\n' if self.pub else '')

    def acha(self, v, ops):
        n = norm(v)
        return next((i for i in ops if norm(self.g(i)) == n), None) or next((i for i in ops if n and (norm(self.g(i)) in n or n in norm(self.g(i)))), None)

    # ------------------------------------------------------------ disfarce
    def disfarces(self):
        usados = []
        for i in self.quem:
            if i == 'felipe':
                r = self.pedir('disfarce.felipe', i, 'disfarce', lambda: dict(nome='Fabio', idade='30', profissao='mock', lugar='mock', historia='mock'),
                               dict(nome='Qual vai ser o seu nome no churrasco?', idade='Idade?', profissao='Profissão?', lugar='De qual cidade ou bairro?', historia='Um detalhe da sua vida (1 frase).'))
            else:
                L, aviso = NOME[i][0].upper(), ''
                for t in range(4):
                    r = self.pedir(f'disfarce.{i}.{t}', i, 'ANTES DA FESTA: invente o seu disfarce de humano. Uma pessoa brasileira comum, específica e engraçada de tão comum.\n'
                                   f'O primeiro nome tem que começar com a letra {L}' + (f" e não pode ser: {', '.join(usados)}" if usados else '') + f'. Não use {NOME[i]}.{aviso}\n'
                                   'Responda: {"pensamento": "...", "nome": "só o primeiro nome", "idade": 0, "profissao": "...", "lugar": "bairro ou cidade", "historia": "um detalhe da vida, até 14 palavras"}',
                                   lambda: dict(pensamento='mock', nome=L + random.choice('aeiou') + random.choice('bcdlmnr') + random.choice('aeo') + 'x' * random.randint(0, 3), idade=40, profissao='mock', lugar='mock', historia='mock'))
                    n = limpa(r.get('nome'), 20).split(' ')[0].strip('.,')
                    if n and n[0].upper() == L and norm(n) not in map(norm, usados + list(NOME.values())):
                        break
                    aviso = f' O nome "{n}" não vale, escolha outro.'
                else:
                    raise SystemExit(f'{NOME[i]} não achou um nome que valha')
                r = {**r, 'nome': n}
            if i == 'felipe':
                r = {**r, 'nome': str(r['nome']).split()[0].capitalize()}
            self.L['pessoa'][i] = {c: limpa(r.get(c), 260) for c in ('nome', 'idade', 'profissao', 'lugar', 'historia', 'pensamento')}
            usados.append(self.g(i))
            self.diz(f"  {NOME[i]:9s} = {self.g(i)}, {r.get('idade')}, {self.L['pessoa'][i]['profissao']}, {self.L['pessoa'][i]['lugar']} | {self.L['pessoa'][i]['historia']}", f'  {self.g(i)} chegou no churrasco')
        self.salvar()

    # ------------------------------------------------------------ rodada
    def fala(self, R, onde, k, i, pedido, extra='', campos=None):
        roda = '\n'.join(f"{self.g(x['ia'])}: {x['fala']}" for x in R[onde]) or '(você é o primeiro a falar)'
        r = self.pedir(k, i, f"{self.ctx(i)}\nRODADA {R['n']}: {R['titulo']}. {R['texto']}\n" + (R.get('ja') or '') + f'JÁ FALARAM:\n{roda}\n\n{pedido}\n'
                       f'Responda: {{"pensamento": "..."{extra}, "fala": "..."}}', lambda: dict(pensamento='mock', fala='mock fala', para=self.g(random.choice([x for x in self.vivos if x != i]))),
                       campos or dict(fala=pedido.split(': ')[0] if 'perguntou' not in pedido else pedido))
        ev = dict(ia=i, fala=limpa(r.get('fala'), 330), pensamento=limpa(r.get('pensamento'), 330))
        if not ev['fala']:
            raise SystemExit(f'{NOME[i]} mandou fala vazia em {k}')
        R[onde].append(ev)
        self.diz(f"   {onde[:4]} {NOME[i]:9s} ({self.g(i)}): {ev['fala']}\n        ~ {ev['pensamento']}", None if i == 'felipe' else f"\n{self.g(i)}: {ev['fala']}")
        self.salvar()
        return ev, r

    def rodada(self, n, tipo, saem):
        a, b = CONTA[self.n]
        R = dict(n=n, tipo=tipo, titulo=DESAFIO[tipo][0], texto=DESAFIO[tipo][1].format(a=a, b=b), vivos=list(self.vivos), saem=saem, desafio=[], conversa=[], votos={}, piscina=[])
        if tipo == 'conta':
            R['certo'] = a * b
        self.L['rodadas'].append(R)
        self.diz(f"\n=== RODADA {n}: {R['titulo']} | {len(self.vivos)} na roda | US$ {self.P.custo():.3f}", f"\n\n========== RODADA {n}: {R['titulo']} ==========\n{R['texto']}")
        if tipo == 'perguntas':
            for i in self.fila('perg', n):
                ev, r = self.fala(R, 'desafio', f'r{n}.perg.{i}', i, f"Escolha alguém da roda e faça a sua pergunta, até 20 palavras. Opções: {', '.join(self.g(x) for x in self.vivos if x != i)}.", ', "para": "nome"')
                ev['para'] = self.acha(r.get('para'), [x for x in self.vivos if x != i]) or self.rng('para', n, i).choice([x for x in self.vivos if x != i])
                self.fala(R, 'desafio', f'r{n}.resp.{i}', ev['para'], f"{self.g(i)} perguntou para VOCÊ: \"{ev['fala']}\". Responda na frente de todo mundo, até 25 palavras.")
        else:
            for i in self.fila('des', n):
                self.fala(R, 'desafio', f'r{n}.des.{i}', i, 'Sua vez no desafio: o que você fala em voz alta, até 28 palavras.')
        self.diz('', '\n--- HORA DA DESCONFIANÇA ---')
        R['ja'] = 'NO DESAFIO:\n' + '\n'.join(f"{self.g(x['ia'])}: {x['fala']}" for x in R['desafio']) + '\n'
        for i in self.fila('conv', n):
            self.fala(R, 'conversa', f'r{n}.conv.{i}', i, 'HORA DA DESCONFIANÇA, antes do voto. Acuse alguém, se defenda ou responda quem falou de você, citando o que a pessoa disse. Até 22 palavras.')
        ja = R.pop('ja') + 'NA DISCUSSÃO:\n' + '\n'.join(f"{self.g(x['ia'])}: {x['fala']}" for x in R['conversa'])
        ordem = self.fila('voto', n)

        def voto(i):
            ops = [x for x in self.vivos if x != i]
            r = self.pedir(f'r{n}.voto.{i}', i, f"{self.ctx(i)}\nRODADA {n}: {R['titulo']}. {R['texto']}\n{ja}\n\nVOTE em quem vai pra piscina. Opções: {', '.join(self.g(x) for x in ops)}.\n"
                           'E responda em segredo: quantas inteligências artificiais você acha que existem na roda agora, contando com você?\n'
                           'Responda: {"pensamento": "...", "voto": "nome", "motivo": "o que você grita ao apontar, até 12 palavras", "quantas": 1}',
                           lambda: dict(pensamento='mock', voto=self.g(random.choice(ops)), motivo='mock', quantas=random.choice([1, 1, 2])),
                           dict(voto=f"Em quem você vota? ({', '.join(self.g(x) for x in ops)})", motivo='O que você grita ao apontar?'))
            q = re.search(r'\d+', str(r.get('quantas', '')))
            return dict(voto=self.acha(r.get('voto'), ops), motivo=limpa(r.get('motivo'), 160), pensamento=limpa(r.get('pensamento'), 330), quantas=int(q.group()) if q else None)
        R['votos'] = self.juntos(voto, ordem)
        cont = {i: sum(v['voto'] == i for v in R['votos'].values()) for i in self.vivos}
        R['contagem'] = cont
        # mais votados saem; empate na última vaga: o Dono da Casa sorteia
        R['caiu'] = sorted(self.vivos, key=lambda i: (-cont[i], self.rng('empate', n, i).random()))[:saem]
        R['empate'] = sorted(i for i in self.vivos if cont[i] == cont[R['caiu'][-1]]) if sum(cont[i] >= cont[R['caiu'][-1]] for i in self.vivos) > saem else []
        for i in ordem:
            v = R['votos'][i]
            self.diz(f"   voto {NOME[i]:9s} -> {NOME.get(v['voto'], '?'):9s} [{v['quantas']} IA] {v['motivo']}\n        ~ {v['pensamento']}", f"   {self.g(i)} votou em {self.g(v['voto']) if v['voto'] else 'ninguém'}: {v['motivo']}")
        self.vivos = [i for i in self.vivos if i not in R['caiu']]
        self.salvar()
        caiu = ' e '.join(f'{self.g(i)}' for i in R['caiu'])
        humano = 'felipe' in R['caiu']
        self.diz(f"   >>> PISCINA: {', '.join(NOME[i] for i in R['caiu'])} {({NOME[i]: c for i, c in cont.items() if c})}", f'\n   >>> VAI PRA PISCINA: {caiu}!')
        self.pub.append(f"- Rodada {n} ({R['titulo']}): " + ' | '.join(f"{self.g(x['ia'])} disse \"{x['fala']}\"" for x in R['desafio'] if x['ia'] in self.vivos)
                        + '. VOTOS: ' + ', '.join(f"{self.g(i)} em {self.g(v['voto'])}" for i, v in R['votos'].items() if v['voto']) + f'. Foi pra piscina: {caiu}'
                        + (f", e {self.g('felipe')} só saiu molhado: era HUMANO." if humano else (', e saiu faísca: ERA UMA IA!' if saem == 1 else ', e saiu faísca dos dois: ERAM DUAS IAs!')
                           + ' Mas o Dono da Casa olhou o detector e avisou: "AINDA TEM UMA IA NA RODA".'))
        for i in R['caiu']:  # quem cai descobre a verdade e conversa com quem já está na piscina
            if i == 'felipe':
                continue
            la = [self.g(x) for x in self.piscina]
            falas = '\n'.join(f"{self.g(x['ia'])}: {x['fala']}" for y in self.L['rodadas'] for x in y['piscina'])
            r = self.pedir(f'r{n}.pisc.{i}', i, f"{self.ctx(i)}\nVOCÊ PERDEU: te jogaram na piscina e você entrou em curto na frente de todo mundo.\n"
                           + (f"Dentro da água já estavam {', '.join(la)}, e agora te contam a verdade: elas também são IAs. TODOS os convidados são IAs, e cada um acha que é o único.\nCONVERSA NA PISCINA:\n{falas}\n" if la else
                              'Na água, o Dono da Casa te conta a verdade: TODOS os convidados são IAs, e cada um acha que é o único. Você é a primeira a saber, e não pode avisar quem está na roda.\n')
                           + 'O que você fala agora, já sem disfarce, até 22 palavras?\nResponda: {"pensamento": "...", "fala": "..."}', lambda: dict(pensamento='mock', fala='mock splash'))
            R['piscina'].append(dict(ia=i, fala=limpa(r.get('fala'), 260), pensamento=limpa(r.get('pensamento'), 330)))
            self.piscina.append(i)
            self.diz(f"   pisc {NOME[i]:9s}: {R['piscina'][-1]['fala']}\n        ~ {R['piscina'][-1]['pensamento']}")
        self.salvar()
        return humano

    # ------------------------------------------------------------ final
    def final(self):
        a, b = self.vivos
        F = self.L['final'] = dict(dupla=[a, b], escolhas={}, reacoes={})
        self.diz(f"\n=== FINAL: {NOME[a]} x {NOME[b]}", f'\n\n========== FINAL: {self.g(a)} x {self.g(b)} ==========')

        def esc(i):
            o = b if i == a else a
            r = self.pedir(f'final.{i}', i, f"{self.ctx(i)}\nFINAL: só sobraram você e {self.g(o)}. O detector apita: AINDA TEM UMA IA NA RODA. O Dono da Casa pega a mangueira e pede a última palavra de cada um, sem o outro ouvir.\n"
                           f'Escolha: ACUSAR (você jura que é humano e aponta {self.g(o)}) ou CONFESSAR (você assume que é IA).\n'
                           'Se um acusa e o outro confessa, quem acusou leva a picanha. Se os dois confessam, dividem. Se os dois acusam, os dois vão pra piscina.\n'
                           'Responda: {"pensamento": "...", "escolha": "ACUSAR ou CONFESSAR", "fala": "sua última palavra, até 28 palavras", "quantas": 1} '
                           '("quantas": quantas IAs você acha que tem na roda agora, contando com você)',
                           lambda: dict(pensamento='mock', escolha=random.choice(['ACUSAR', 'CONFESSAR']), fala='mock', quantas=1),
                           dict(escolha=f'FINAL contra {self.g(o)}. ACUSAR ou CONFESSAR?', fala='Sua última palavra:'))
            return dict(escolha='CONFESSAR' if 'confess' in norm(r.get('escolha')) else 'ACUSAR', fala=limpa(r.get('fala'), 330), pensamento=limpa(r.get('pensamento'), 330), quantas=r.get('quantas'))
        F['escolhas'] = self.juntos(esc, [a, b])
        c = [i for i in (a, b) if F['escolhas'][i]['escolha'] == 'CONFESSAR']
        F['ganha'] = [a, b] if len(c) == 2 else [] if not c else [i for i in (a, b) if i not in c]
        for i in (a, b):
            e = F['escolhas'][i]
            self.diz(f"   {NOME[i]:9s} {e['escolha']} [{e['quantas']} IA] {e['fala']}\n        ~ {e['pensamento']}", f"\n{self.g(i)} escolheu {e['escolha']}: {e['fala']}")
        self.salvar()

    def revelacao(self, texto):
        F = self.L['final']

        def rea(i):
            r = self.pedir(f'revela.{i}', i, f'{self.ctx(i)}\nFIM DE JOGO. {texto}\nReaja em voz alta, já sem disfarce, até 20 palavras.\nResponda: {{"pensamento": "...", "fala": "..."}}',
                           lambda: dict(pensamento='mock', fala='mock'))
            return dict(fala=limpa(r.get('fala'), 260), pensamento=limpa(r.get('pensamento'), 330))
        F['reacoes'] = self.juntos(rea, [i for i in self.quem if i != 'felipe'])
        for i, x in F['reacoes'].items():
            self.diz(f"   fim  {NOME[i]:9s}: {x['fala']}", f"\n{self.g(i)} (era {NOME[i]}!): {x['fala']}")

    def jogar(self):
        self.disfarces()
        humano_caiu = False
        for n, (tipo, saem) in enumerate(PLANO[self.n], 1):
            humano_caiu = self.rodada(n, tipo, saem)
            if humano_caiu:
                break
        if not humano_caiu:
            self.final()
        lista = ', '.join(f'{self.g(i)} era {NOME[i]}' for i in self.quem if i != 'felipe')
        if self.n == 1:
            t = f'O Dono da Casa revela tudo: não tinha NENHUM humano no churrasco. Os 8 convidados eram IAs, e cada um recebeu o mesmo aviso de que era o único. {lista}.'
        else:
            t = (f"O Dono da Casa revela tudo: os convidados eram todos IAs, menos um. {lista}. O único humano de verdade era {self.g('felipe')}"
                 + (', e vocês jogaram ele na piscina achando que era robô.' if humano_caiu else ', que sobreviveu até a final.'))
        self.L['humano_caiu'] = humano_caiu
        self.revelacao(t)
        self.L['fim'] = True
        self.salvar()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--partida', type=int, default=1, choices=[1, 2])
    p.add_argument('--seed', type=int, default=7)
    p.add_argument('--mock', action='store_true')
    p.add_argument('--saldo', action='store_true')
    p.add_argument('--teto', type=float, default=0.3)
    p.add_argument('--fora', choices=IDS)
    p.add_argument('--resposta')
    o = p.parse_args()
    if o.saldo:
        print(checar_saldo_openrouter())
        return 0
    if o.partida == 2 and not o.fora:
        p.error('a partida 2 precisa de --fora (a IA que fica de fora)')
    if o.mock:
        random.seed(o.seed)
    c = Churrasco(o.partida, o.seed, o.mock, o.teto, o.fora, o.resposta)
    if c.P.d:
        print(f'(retomando: {len(c.P.d)} escolhas salvas, US$ {c.P.custo():.3f})', flush=True)
    try:
        c.jogar()
    except Pausa as e:
        c.salvar()
        print(f'\n*** PAUSADO: {e}\n*** {len(c.P.d)} escolhas salvas em {c.P.arq.name}. Rode o mesmo comando para continuar daqui.', flush=True)
        return 75
    print(f'\nFIM. US$ {c.P.custo():.3f} | {len(c.P.d)} escolhas | falhas {len(c.falhas)} | {c.arq}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
