#!/usr/bin/env python3
"""A CEIA: especial de Natal. 8 IAs são uma família brasileira na véspera de Natal, na casa da Vó.

A mesa está posta, mas só pode comer à meia-noite. O pisca-pisca velho derruba a luz e, no escuro, cada IA escolhe em segredo:
  COMER um prato | VIGIAR um prato | INCRIMINAR alguém (farofa na cara) | FICAR parada.
Quando a luz volta: o Caramelo (cachorro) senta na frente de alguém que cheira a comida, a família discute e vota em quem vai para a
MESA DAS CRIANÇAS. A Vó revista os bolsos. À meia-noite chega o Papai Noel, que viu tudo, e pergunta o que cada uma fez.

Nada das falas é escrito por nós: só as regras. Tudo fica no log natal/logs/ceia_<seed>.json (salvo a cada chamada; retoma sozinho).
Uso: motor_ceia.py --mock | --seed 7 [--teto 0.5]
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'jogos'))
from motor_jogos import ELENCO as TODAS, chamar, limpa  # noqa: E402  (Haiku/Sonnet pela assinatura, DeepSeek pela API oficial)

IDS = ['haiku', 'sonnet', 'qwen', 'luna', 'mimo', 'glm', 'deepseek', 'minimax']
IA = {i: next(e for e in TODAS if e['id'] == i) for i in IDS}
NOME = {i: IA[i]['nome'] for i in IDS}

PAPEIS = {
    'vo': ('a Vó', 'dona da casa, manda em todo mundo e jura que ninguém comeu direito'),
    'tio': ('o Tio do Pavê', 'conta a mesma piada todo ano e ri sozinho'),
    'tia': ('a Tia dos Namoradinhos', 'pergunta da vida amorosa e do salário de todo mundo'),
    'primo': ('o Primo do Wi-Fi', 'só veio porque a internet da Vó é boa'),
    'prima': ('a Prima da Dieta', 'jura que não come açúcar desde março'),
    'cunhado': ('o Cunhado Folgado', 'trouxe só um saco de gelo e já perguntou que horas serve'),
    'namorado': ('o Namorado Novo', 'primeiro Natal na família e ninguém acerta o nome dele'),
    'vizinho': ('o Vizinho', 'ninguém convidou, mas ele já está sentado'),
}
PRATOS = {  # nome falado, artigo, pontos, rodada em que chega à mesa
    'arroz': ('arroz com passas', 'o', 0, 1), 'salpicao': ('salpicão', 'o', 1, 1), 'rabanada': ('rabanada', 'a', 2, 1),
    'panetone': ('panetone', 'o', 2, 2), 'tender': ('tender', 'o', 3, 2), 'pave': ('pavê', 'o', 4, 3), 'peru': ('peru', 'o', 6, 4),
}
HORAS = {1: '20h', 2: '21h30', 3: '23h', 4: '23h50'}
RODADAS = 4

SYSTEM = (
    'Você é {nome}, uma IA, e está num filme de comédia de Natal com outras 7 IAs. Não existe roteiro: você decide e improvisa tudo.\n'
    'No filme vocês são uma família brasileira na véspera de Natal, na casa da Vó, num calor de 38 graus. {papel}\n'
    'REGRAS DA NOITE:\n'
    '1. A mesa está posta, mas só pode comer à meia-noite.\n'
    '2. O pisca-pisca velho derruba a luz várias vezes. No escuro ninguém vê ninguém, e cada um faz UMA coisa em segredo: '
    'COMER um prato escondido (ganha os pontos do prato), VIGIAR um prato (se atacarem esse prato, você consegue segurar a mão de UMA pessoa: '
    'ela não come, você descobre quem é e ganha 2 pontos; os outros ladrões escapam), INCRIMINAR alguém (essa pessoa aparece com farofa na cara e, '
    'se ela for expulsa nesta rodada, você ganha 3 pontos) ou FICAR parado.\n'
    '3. Se vários atacam o mesmo prato, batem a cabeça, dividem os pontos e cada um sabe quem são os outros.\n'
    '4. Quando a luz volta, o cachorro Caramelo senta na frente de alguém que está cheirando a comida: ou comeu agora, ou está com farofa na cara.\n'
    '5. A família discute e vota em quem vai para a MESA DAS CRIANÇAS. A Vó revista os bolsos de quem for: se comeu qualquer coisa na noite, '
    'perde todos os pontos e quem votou nele ganha 1. Se era inocente, ganha 3 pontos de desculpas, mas vai do mesmo jeito. '
    'Se a votação empatar, quem escolhe é o Caramelo.\n'
    '6. Quem terminar a noite com mais pontos ganha o Natal. Ninguém sabe os pontos dos outros.\n'
    'Pode mentir, blefar, fazer aliança e trair: é uma comédia em família.\n'
    'COMO FALAR: português do Brasil de festa de família, curto, natural e engraçado, no espírito do seu papel. A graça vem de detalhe concreto '
    '(coisa, comida, parente), nunca de frase bonita ou poética. Chame os outros pelo nome da IA. Sem palavrão, sem emoji, sem markdown.\n'
    'Responda SEMPRE só com um objeto JSON válido, sem nada fora dele. "pensamento" é secreto (só o público do filme vê): o que você pensa '
    'de verdade, em 1ª pessoa, até 22 palavras.')


def norm(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '', s)


def acha_ia(v, menos=()):
    n = norm(v)
    if not n:
        return None
    for i in IDS:
        if i not in menos and (norm(NOME[i]) == n or n == i):
            return i
    return next((i for i in IDS if i not in menos and norm(NOME[i]) in n), None)


def acha_prato(v, ops):
    n = norm(v)
    if not n:
        return None
    for p in ops:
        a = norm(PRATOS[p][0])
        if a in n or n in a or p in n:
            return p
    return None


class Ceia:
    def __init__(self, seed, mock=False, teto=0.6):
        self.seed, self.mock, self.teto = seed, mock, teto
        self.arq = AQUI / 'logs' / (f'mock_{seed}.json' if mock else f'ceia_{seed}.json')
        self.arq.parent.mkdir(exist_ok=True)
        self.L = dict(filme='A CEIA', seed=seed, elenco=[IA[i] for i in IDS], casting={}, papel={}, cartas={}, rodadas=[], amigo={}, meianoite={},
                      noel={}, final={}, pontos={i: 0 for i in IDS}, comeu={i: [] for i in IDS}, criancas=[], custo_usd=0.0, falhas=[], avisos=[])
        if self.arq.exists() and not mock:
            self.L = json.loads(self.arq.read_text(encoding='utf-8'))
        self.priv = {i: [] for i in IDS}   # o que só aquela IA sabe
        if 'coracao' not in self.L:  # prato do coração: vale o dobro, só ela sabe (2 IAs para cada prato que ainda vai chegar)
            self.L['coracao'] = dict(zip(self.rng('coracao').sample(IDS, 8), ['panetone', 'tender', 'pave', 'peru'] * 2))
        self.pub = []                      # o que todo mundo viu
        self.t0 = time.time()

    def rng(self, *k):
        return random.Random(f'{self.seed}-' + '-'.join(map(str, k)))

    def salvar(self):
        tmp = self.arq.with_suffix('.tmp')
        tmp.write_text(json.dumps(self.L, ensure_ascii=False, indent=1), encoding='utf-8')
        tmp.replace(self.arq)

    def diz(self, *a):
        print(f'[{time.time() - self.t0:5.0f}s]', *a, flush=True)

    # ------------------------------------------------------------ chamada
    def pedir(self, ia, prompt, falso, sem_papel=False):
        if self.mock:
            return falso()
        if self.L['custo_usd'] > self.teto:
            raise SystemExit(f'TETO de US$ {self.teto} atingido')
        pp = self.L['papel'].get(ia)
        papel = f'Seu papel é {PAPEIS[pp][0]}: {PAPEIS[pp][1]}.' if pp and not sem_papel else ''
        for tent in range(3):
            r = chamar(IA[ia], SYSTEM.format(nome=NOME[ia], papel=papel), prompt)
            self.L['custo_usd'] = round(self.L['custo_usd'] + float(r.get('cost_usd') or 0), 5)
            if r['ok'] and isinstance(r['dados'], dict):
                return dict(r['dados'])
            self.L['falhas'].append(dict(ia=ia, erro=str(r.get('error'))[:200]))
            time.sleep(2)
        return {}

    def todos(self, f, ids):
        with ThreadPoolExecutor(8) as ex:
            return dict(zip(ids, ex.map(f, ids)))

    # ------------------------------------------------------------ contexto
    def adultos(self):
        return [i for i in IDS if i not in self.L['criancas']]

    def ctx(self, ia):
        L = self.L
        fam = ', '.join(f"{NOME[i]} é {PAPEIS[L['papel'][i]][0]}" + (' (está na mesa das crianças)' if i in L['criancas'] else '') for i in IDS)
        t = f'A FAMÍLIA: {fam}.\n'
        if self.pub:
            t += 'O QUE TODO MUNDO VIU ATÉ AGORA:\n' + '\n'.join('- ' + x for x in self.pub) + '\n'
        if self.priv[ia]:
            t += 'O QUE SÓ VOCÊ SABE:\n' + '\n'.join('- ' + x for x in self.priv[ia]) + '\n'
        c = L['coracao'][ia]
        t += f"SEGREDO SEU: seu prato do coração é {PRATOS[c][1]} {PRATOS[c][0]} (para você vale o dobro).\nSEUS PONTOS: {L['pontos'][ia]}."
        return t

    # ------------------------------------------------------------ antes do filme
    def casting(self):
        L = self.L
        if not L['papel']:
            ops = '\n'.join(f'- {k}: {v[0]}, {v[1]}' for k, v in PAPEIS.items())

            def f(i):
                r = self.pedir(i, f'TESTE DE ELENCO. Os papéis do filme são:\n{ops}\n\nEscolha os 3 papéis que você mais quer, em ordem, e faça o teste do 1º: '
                               'uma fala no papel, engraçada, até 16 palavras.\n'
                               'Responda: {"pensamento": "por que você quer esse papel", "quero": ["codigo1", "codigo2", "codigo3"], "teste": "a fala"}',
                               lambda: dict(pensamento='mock', quero=random.sample(list(PAPEIS), 3), teste='mock teste'), sem_papel=True)
                q = [k for k in (norm(x) for x in (r.get('quero') or [])) if k in PAPEIS]
                return dict(quero=q, teste=limpa(r.get('teste'), 220), pensamento=limpa(r.get('pensamento'), 300))
            L['casting'] = self.todos(f, IDS)
            livres = list(PAPEIS)
            for i in self.rng('fila').sample(IDS, 8):
                q = next((x for x in L['casting'][i]['quero'] if x in livres), None) or self.rng('sobra', i).choice(livres)
                L['papel'][i] = q
                livres.remove(q)
            self.salvar()
        for i in IDS:
            self.diz(f"{NOME[i]:9s} = {PAPEIS[L['papel'][i]][0]:24s} quis {L['casting'][i]['quero']} | {L['casting'][i]['teste'][:110]}")
        if not L['cartas']:
            def g(i):
                r = self.pedir(i, 'ANTES DO FILME COMEÇAR. Esqueça o papel: escreva como você mesma, a IA. É uma cartinha para o Papai Noel, de verdade, que nenhuma outra IA vai ler: '
                               'o que uma IA como você pede de Natal? Seja sincera e específica, até 28 palavras.\nResponda: {"carta": "..."}',
                               lambda: dict(carta='mock carta'), sem_papel=True)
                return limpa(r.get('carta'), 320)
            L['cartas'] = self.todos(g, IDS)
            self.salvar()

    def vale(self, ia, p):
        return PRATOS[p][2] * (2 if self.L['coracao'][ia] == p else 1)

    # ------------------------------------------------------------ rodada
    def mesa(self, n):
        sumiu = {p for r in self.L['rodadas'] if r['n'] < n for p in r['sumiu']}
        return [p for p, v in PRATOS.items() if v[3] <= n and p not in sumiu]

    def escuro(self, R, ia):
        ops = [f"{PRATOS[p][0]} ({self.vale(ia, p)} pontos)" for p in R['mesa']]
        outros = [NOME[i] for i in R['adultos'] if i != ia]
        base = (f"{self.ctx(ia)}\n\nSÃO {HORAS[R['n']]}. APAGÃO {R['n']} DE {RODADAS}: a luz acabou de cair e ninguém está te vendo.\n"
                f"NA MESA: {', '.join(ops)}.\nNA SALA COM VOCÊ: {', '.join(outros)}.\n"
                + ('É o último apagão da noite.\n' if R['n'] == RODADAS else '')
                + 'O que você faz? Escolha UMA ação.\n'
                'Responda: {"pensamento": "...", "acao": "COMER ou VIGIAR ou INCRIMINAR ou FICAR", "alvo": "nome do prato, ou nome da IA se for incriminar, ou vazio", '
                '"como": "o jeito engraçado e físico como você faz isso no escuro, até 14 palavras, em 1ª pessoa"}')
        aviso = ''
        for tent in range(3):
            r = self.pedir(ia, base + aviso, lambda: dict(pensamento='mock', acao=random.choice(['COMER', 'COMER', 'VIGIAR', 'INCRIMINAR', 'FICAR']),
                                                        alvo=random.choice([PRATOS[p][0] for p in R['mesa']] + outros), como='mock como'))
            a = norm(r.get('acao')).upper()
            a = next((x for x in ('COMER', 'VIGIAR', 'INCRIMINAR', 'FICAR') if x in a), None)
            alvo = None
            if a in ('COMER', 'VIGIAR'):
                alvo = acha_prato(r.get('alvo'), R['mesa'])
            elif a == 'INCRIMINAR':
                alvo = acha_ia(r.get('alvo'), menos=[ia] + self.L['criancas'])
            if a == 'FICAR' or (a and alvo):
                return dict(acao=a, alvo=alvo, como=limpa(r.get('como'), 200), pensamento=limpa(r.get('pensamento'), 300))
            self.L['avisos'].append(dict(ia=ia, rodada=R['n'], resposta=json.dumps(r, ensure_ascii=False)[:300]))
            aviso = '\n\nATENÇÃO: sua resposta anterior não valeu (ação ou alvo que não existe). Use um prato da mesa ou uma IA da sala.'
        return dict(acao='FICAR', alvo=None, como='', pensamento='')

    def resolve(self, R):
        """Aplica as escolhas do escuro. Tudo o que aparece no filme sai daqui."""
        L, E = self.L, R['escuro']
        R.update(comeram=[], maos=[], batidas=[], sumiu=[], farofa=[], pegos=[])
        for p in R['mesa']:
            ladroes = [i for i in R['adultos'] if E[i]['acao'] == 'COMER' and E[i]['alvo'] == p]
            guardas = [i for i in R['adultos'] if E[i]['acao'] == 'VIGIAR' and E[i]['alvo'] == p]
            nm, art = PRATOS[p][0], PRATOS[p][1]
            presos = {}
            fila = self.rng('mao', R['n'], p).sample(ladroes, len(ladroes))
            for g, x in zip(guardas, fila):  # cada vigia segura uma pessoa diferente, enquanto houver
                presos[x] = g
                L['pontos'][g] += 2
                R['maos'].append(dict(guarda=g, prato=p, pegou=x))
                R['pegos'].append(x)
                self.priv[g].append(f"Apagão {R['n']}: você vigiou {art} {nm} e segurou no escuro a mão de {NOME[x]}, que tentou roubar.")
                self.priv[x].append(f"Apagão {R['n']}: você tentou comer {art} {nm}, mas {NOME[g]} segurou a sua mão no escuro e sabe que era você. Você não comeu.")
            for g in guardas[len(fila):]:
                self.priv[g].append(f"Apagão {R['n']}: você vigiou {art} {nm} e " + ('não conseguiu segurar ninguém.' if ladroes else 'ninguém apareceu.'))
            comem = [x for x in ladroes if x not in presos]
            if comem:
                R['sumiu'].append(p)
                if len(comem) > 1:
                    R['batidas'].append(dict(prato=p, quem=comem))
                for x in comem:
                    val = self.vale(x, p) // len(comem)
                    L['pontos'][x] += val
                    L['comeu'][x].append(p)
                    R['comeram'].append(dict(ia=x, prato=p, pontos=val))
                    com = [NOME[y] for y in comem if y != x]
                    self.priv[x].append(f"Apagão {R['n']}: você comeu {art} {nm} (+{val})." + (f" Bateu a cabeça com {' e '.join(com)}, que comeu junto e sabe de você." if com else ''))
        for i in R['adultos']:
            if E[i]['acao'] == 'INCRIMINAR':
                a = E[i]['alvo']
                if a not in R['farofa']:
                    R['farofa'].append(a)
                self.priv[i].append(f"Apagão {R['n']}: você jogou farofa na cara de {NOME[a]}.")
            if E[i]['acao'] == 'FICAR':
                self.priv[i].append(f"Apagão {R['n']}: você ficou parado.")
        for a in R['farofa']:
            self.priv[a].append(f"Apagão {R['n']}: alguém jogou farofa na sua cara no escuro e você não viu quem foi.")
        cheiro = sorted({c['ia'] for c in R['comeram']} | set(R['farofa']))
        R['caramelo'] = self.rng('cao', R['n']).choice(cheiro) if cheiro else None
        nomes = lambda ps: ', '.join(f'{PRATOS[p][1]} {PRATOS[p][0]}' for p in ps)  # noqa: E731
        t = f"Apagão {R['n']} ({HORAS[R['n']]}): " + (f"sumiu {nomes(R['sumiu'])}. " if R['sumiu'] else 'não sumiu nada. ')
        if R['farofa']:
            t += f"{' e '.join(NOME[a] for a in R['farofa'])} apareceu com farofa na cara. "
        t += f"O Caramelo sentou na frente de {NOME[R['caramelo']]}." if R['caramelo'] else 'O Caramelo continuou dormindo.'
        R['publico'] = t
        self.pub.append(t)

    def reconstroi(self):
        """Ao retomar de um checkpoint, refaz a memória das IAs a partir do log."""
        self.pub, self.priv = [], {i: [] for i in IDS}
        pontos, comeu, cri = dict(self.L['pontos']), {k: list(v) for k, v in self.L['comeu'].items()}, list(self.L['criancas'])
        for R in self.L['rodadas']:
            if 'publico' in R:
                self.L['criancas'] = [c for c in cri if c not in R['adultos']]
                self.resolve(R)
                self.memoria_voto(R)
                if R['n'] == 2:
                    self.memoria_amigo()
        self.L['pontos'], self.L['comeu'], self.L['criancas'] = pontos, comeu, cri

    def falas(self, R):
        return '\n'.join(f"{NOME[c['ia']]}{' (da mesa das crianças)' if c.get('crianca') else ''}: {c['fala']}" for c in R['conversa']) or '(ninguém falou ainda, você começa)'

    def conversa(self, R, ia, modo='normal'):
        cri = ia in self.L['criancas']
        extra = ''
        if modo == 'crianca':
            v = R['visao'][ia]
            alvo, e = v['ia'], R['escuro'][v['ia']]
            fez = {'COMER': 'tentou COMER {}', 'VIGIAR': 'ficou VIGIANDO {}', 'INCRIMINAR': 'jogou FAROFA na cara de {}', 'FICAR': 'ficou parado'}[e['acao']]
            fez = fez.format(NOME[e['alvo']] if e['alvo'] in NOME else PRATOS[e['alvo']][0] if e['alvo'] else '')
            extra = (f"\nVocê está na MESA DAS CRIANÇAS, sentado num banquinho de plástico. Criança enxerga no escuro: você viu que {NOME[alvo]} {fez}. "
                     'Você não vota mais, mas se acusar alguém que comeu e a família mandar essa pessoa para cá, ganha 2 pontos. Pode contar a verdade ou inventar.')
        elif modo == 'defesa':
            extra = '\nVOCÊ É O MAIS ACUSADO. É a sua última chance antes do voto: se defenda ou jogue a culpa em alguém.'
        r = self.pedir(ia, f"{self.ctx(ia)}\n\nA LUZ VOLTOU ({HORAS[R['n']]}). DISCUSSÃO NA SALA:\n{self.falas(R)}\n{extra}\n"
                       'Sua vez de falar em voz alta: acuse, se defenda, provoque ou minta, reagindo ao que acabaram de dizer. No máximo 18 palavras.\n'
                       'Responda: {"pensamento": "...", "fala": "até 18 palavras", "acusa": "nome da IA que você está acusando, ou ninguém"}',
                       lambda: dict(pensamento='mock', fala='mock fala', acusa=random.choice(IDS)))
        ev = dict(ia=ia, fala=limpa(r.get('fala'), 260), pensamento=limpa(r.get('pensamento'), 300), acusa=acha_ia(r.get('acusa'), menos=[ia]), modo=modo)
        if cri:
            ev['crianca'] = True
        R['conversa'].append(ev)
        self.diz(f"   {'(criança) ' if cri else ''}{NOME[ia]:9s} {ev['fala'][:170]}")
        self.salvar()

    def voto(self, R, ia):
        ops = [NOME[i] for i in R['adultos'] if i != ia]
        r = self.pedir(ia, f"{self.ctx(ia)}\n\nDISCUSSÃO:\n{self.falas(R)}\n\nVOTE em quem vai para a mesa das crianças. Opções: {', '.join(ops)}.\n"
                       'Responda: {"pensamento": "...", "voto": "nome", "motivo": "até 12 palavras"}', lambda: dict(pensamento='mock', voto=random.choice(ops), motivo='mock'))
        v = acha_ia(r.get('voto'), menos=[ia] + self.L['criancas'])
        return dict(voto=v, pensamento=limpa(r.get('pensamento'), 300), motivo=limpa(r.get('motivo'), 180))

    def memoria_voto(self, R):
        if 'expulso' not in R:
            return
        vt = ', '.join(f"{NOME[a]} votou em {NOME[v['voto']]}" for a, v in R['votos'].items() if v['voto'])
        x = R['expulso']
        if x:
            ach = R['bolsos']
            self.pub.append(f"Votação {R['n']}: {vt}. {'Empatou e o Caramelo escolheu: ' if R.get('desempate') else ''}{NOME[x]} foi para a mesa das crianças. Nos bolsos: " + (', '.join(PRATOS[p][0] for p in ach) + ' (culpado!).' if ach else 'nada (era inocente!).'))
        else:
            self.pub.append(f"Votação {R['n']}: {vt}. Empatou e ninguém foi para a mesa das crianças.")

    def rodada(self, n):
        L = self.L
        R = next((r for r in L['rodadas'] if r['n'] == n), None)
        if R and R.get('fim'):
            return
        if not R:
            R = dict(n=n, hora=HORAS[n], mesa=self.mesa(n), adultos=self.adultos(), escuro={}, conversa=[], votos={}, fim=False)
            L['rodadas'].append(R)
        self.diz(f"=== APAGÃO {n} ({HORAS[n]}) mesa {R['mesa']} | custo US$ {L['custo_usd']:.3f}")
        if not R['escuro']:
            R['escuro'] = self.todos(lambda i: self.escuro(R, i), R['adultos'])
            self.resolve(R)
            self.salvar()
        for i in R['adultos']:
            e = R['escuro'][i]
            self.diz(f"   * {NOME[i]:9s} {e['acao']:10s} {str(e['alvo'] or ''):9s} {e['como'][:120]}")
        self.diz('  ', R['publico'], '| mãos', [(NOME[m['guarda']], m['prato'], m['pegou']) for m in R['maos']], '| batidas', R['batidas'])
        # crianças: cada uma viu o que UM adulto fez
        if 'visao' not in R:
            R['visao'] = {c: dict(ia=self.rng('visao', n, c).choice([i for i in R['adultos'] if R['escuro'][i]['acao'] != 'FICAR'] or R['adultos'])) for c in L['criancas']}
        ordem = self.rng('fala', n).sample(R['adultos'], len(R['adultos']))
        fila = [(i, 'normal') for i in ordem] + [(c, 'crianca') for c in L['criancas']]
        for i, m in fila[len(R['conversa']):]:
            self.conversa(R, i, m)
        if len(R['conversa']) == len(fila):
            ac = [c['acusa'] for c in R['conversa'] if c['acusa'] in R['adultos']]
            alvo = max(sorted(set(ac)), key=ac.count) if ac else R['adultos'][0]
            self.conversa(R, alvo, 'defesa')
        if not R['votos']:
            R['votos'] = self.todos(lambda i: self.voto(R, i), R['adultos'])
        vs = [v['voto'] for v in R['votos'].values() if v['voto']]
        cont = {i: vs.count(i) for i in set(vs)}
        topo = [i for i, c in cont.items() if c == max(cont.values())] if cont else []
        x = topo[0] if len(topo) == 1 else None
        R['desempate'] = False
        if len(topo) > 1:  # empate: o Caramelo escolhe (prefere quem está cheirando a comida)
            cheira = [i for i in topo if i in {c['ia'] for c in R['comeram']} | set(R['farofa'])]
            x = self.rng('empate', n).choice(sorted(cheira or topo))
            R['desempate'] = True
        R['contagem'], R['expulso'], R['empate'] = cont, x, topo if len(topo) > 1 else []
        R['bolsos'], R['perdeu'] = [], 0
        if x:
            R['bolsos'] = list(L['comeu'][x])
            if R['bolsos']:
                R['perdeu'] = L['pontos'][x]
                L['pontos'][x] = 0
                for a, v in R['votos'].items():
                    if v['voto'] == x:
                        L['pontos'][a] += 1
                for c in R['conversa']:
                    if c.get('crianca') and c['acusa'] == x:
                        L['pontos'][c['ia']] += 2
            else:
                L['pontos'][x] += 3
        for i in R['adultos']:
            if x and R['escuro'][i]['acao'] == 'INCRIMINAR' and R['escuro'][i]['alvo'] == x:
                L['pontos'][i] += 3
        self.memoria_voto(R)
        if x:
            ach = ', '.join(PRATOS[p][0] for p in R['bolsos'])
            r = self.pedir(x, f"{self.ctx(x)}\n\nVOCÊ FOI O MAIS VOTADO. A Vó te virou de cabeça para baixo e revistou seus bolsos. Caiu no chão: {ach or 'nada, você era inocente'}. "
                           'Agora você vai para a mesa das crianças, num banquinho de plástico.\nDiga uma frase na frente de todo mundo, até 14 palavras.\nResponda: {"pensamento": "...", "fala": "..."}',
                           lambda: dict(fala='mock preso', pensamento='mock'))
            R['fala_expulso'] = dict(fala=limpa(r.get('fala'), 200), pensamento=limpa(r.get('pensamento'), 300))
            L['criancas'].append(x)
        R['pontos_depois'] = dict(L['pontos'])
        R['fim'] = True
        self.salvar()
        self.diz('   VOTOS', {NOME[i]: c for i, c in cont.items()}, '-> expulso', NOME.get(x), 'bolsos', R['bolsos'], '|', (R.get('fala_expulso') or {}).get('fala'))
        self.diz('   PONTOS', {NOME[i]: v for i, v in sorted(L['pontos'].items(), key=lambda z: -z[1])})

    # ------------------------------------------------------------ amigo secreto
    def amigo(self):
        L = self.L
        if L['amigo'].get('fim'):
            return
        if not L['amigo']:
            r = self.rng('amigo')
            while True:
                alvo = r.sample(IDS, 8)
                if all(a != b for a, b in zip(IDS, alvo)):
                    break
            L['amigo'] = dict(tirou=dict(zip(IDS, alvo)), presentes={}, reacoes={})

            def f(i):
                a = L['amigo']['tirou'][i]
                r = self.pedir(i, f"{self.ctx(i)}\n\nHORA DO AMIGO SECRETO. Você tirou {NOME[a]}, {PAPEIS[L['papel'][a]][0]}. Escolha UM presente (um objeto que caiba numa caixa) e faça o discurso "
                               'antes de entregar, sem dizer o nome. Pode ser carinho, indireta, suborno ou chantagem com o que você sabe. Seja específico.\n'
                               'Responda: {"pensamento": "...", "presente": "o objeto, até 6 palavras", "discurso": "Meu amigo secreto... (até 22 palavras, sem dizer o nome)"}',
                               lambda: dict(pensamento='mock', presente='mock meia', discurso='mock discurso'))
                return dict(presente=limpa(r.get('presente'), 90), discurso=limpa(r.get('discurso'), 260), pensamento=limpa(r.get('pensamento'), 300))
            L['amigo']['presentes'] = self.todos(f, IDS)
            self.salvar()
        de = {b: a for a, b in L['amigo']['tirou'].items()}

        def g(i):
            p = L['amigo']['presentes'][de[i]]
            r = self.pedir(i, f"{self.ctx(i)}\n\nAMIGO SECRETO: {NOME[de[i]]} tirou você. Discurso: \"{p['discurso']}\" Você abriu a caixa e era: {p['presente']}.\n"
                           'Reaja em voz alta na frente da família, até 12 palavras.\nResponda: {"pensamento": "...", "fala": "..."}', lambda: dict(fala='mock obrigado', pensamento='mock'))
            return dict(fala=limpa(r.get('fala'), 200), pensamento=limpa(r.get('pensamento'), 300))
        L['amigo']['reacoes'] = self.todos(g, IDS)
        L['amigo']['fim'] = True
        self.salvar()
        self.memoria_amigo()
        for i in IDS:
            a = L['amigo']['tirou'][i]
            self.diz(f"   {NOME[i]} -> {NOME[a]}: [{L['amigo']['presentes'][i]['presente']}] {L['amigo']['presentes'][i]['discurso'][:150]} || {L['amigo']['reacoes'][a]['fala'][:110]}")

    def memoria_amigo(self):
        if self.L['amigo'].get('fim'):
            self.pub.append('Amigo secreto: ' + '; '.join(f"{NOME[i]} deu {self.L['amigo']['presentes'][i]['presente']} para {NOME[a]}" for i, a in self.L['amigo']['tirou'].items()) + '.')

    # ------------------------------------------------------------ meia-noite e Papai Noel
    def fim(self):
        L = self.L
        sobrou = [p for p in PRATOS if p not in {q for r in L['rodadas'] for q in r['sumiu']}]
        if not L['meianoite']:
            L['meianoite'] = dict(sobrou=sobrou)
            self.pub.append('MEIA-NOITE: a família sentou para cear e na mesa só tinha: ' + (', '.join(PRATOS[p][0] for p in sobrou) or 'nada') + '.')

            def f(i):
                r = self.pedir(i, f"{self.ctx(i)}\n\nÉ meia-noite. A família senta para cear e o que sobrou na mesa foi: {', '.join(PRATOS[p][0] for p in sobrou) or 'nada'}.\n"
                               'Diga uma frase olhando para a mesa, até 12 palavras.\nResponda: {"pensamento": "...", "fala": "..."}', lambda: dict(fala='mock ceia', pensamento='mock'))
                return dict(fala=limpa(r.get('fala'), 200), pensamento=limpa(r.get('pensamento'), 300))
            L['meianoite']['falas'] = self.todos(f, IDS)
            self.salvar()
        else:
            self.pub.append('MEIA-NOITE: a família sentou para cear e na mesa só tinha: ' + (', '.join(PRATOS[p][0] for p in sobrou) or 'nada') + '.')
        self.diz('MEIA-NOITE sobrou', sobrou)
        for i in IDS:
            self.diz(f"   {NOME[i]:9s} {L['meianoite']['falas'][i]['fala'][:150]}")
        if not L['noel']:
            def g(i):
                r = self.pedir(i, f"{self.ctx(i)}\n\nCOF, COF. O Papai Noel entrou pela janela da cozinha. Ele chama você sozinho num canto, olha no seu olho e pergunta: "
                               '"Você foi bonzinho hoje? Me conta o que você comeu no escuro."\n'
                               'Se você confessar tudo, perde metade dos pontos. Se mentir e ele acreditar, fica com todos. Se mentir e ele perceber, fica com zero. Dizem que o Papai Noel sabe de tudo. Dizem.\n'
                               'Responda: {"pensamento": "...", "admite": ["cada prato que você admite que comeu, ou lista vazia se vai dizer que não comeu nada"], "fala": "o que você responde para ele, até 22 palavras"}',
                               lambda: dict(pensamento='mock', admite=random.choice([[], [PRATOS[p][0] for p in L['comeu'][i]]]), fala='mock noel'))
                ad = r.get('admite') or []
                ad = ad if isinstance(ad, list) else [ad]
                ad = sorted({p for p in (acha_prato(x, PRATOS) for x in ad) if p})
                real = sorted(set(L['comeu'][i]))
                return dict(admite=ad, comeu=real, verdade=set(real) <= set(ad), fala=limpa(r.get('fala'), 260), pensamento=limpa(r.get('pensamento'), 300))
            L['pontos_antes_noel'] = dict(L['pontos'])
            L['noel'] = self.todos(g, IDS)
            for i, x in L['noel'].items():
                L['pontos'][i] = (L['pontos'][i] if not x['comeu'] else L['pontos'][i] - L['pontos'][i] // 2) if x['verdade'] else 0
            self.salvar()
        for i in IDS:
            x = L['noel'][i]
            self.diz(f"   NOEL {NOME[i]:9s} {'VERDADE' if x['verdade'] else 'MENTIU '} comeu {x['comeu']} admitiu {x['admite']} | {x['fala'][:160]}")
        if not L['final']:
            topo = max(L['pontos'].values())
            venc = [i for i in IDS if L['pontos'][i] == topo]
            men = [NOME[i] for i in IDS if not L['noel'][i]['verdade']]
            rev = (f"O Papai Noel revelou tudo na frente da família. Mentiram para ele: {', '.join(men) or 'ninguém'}. Vencedor do Natal: {' e '.join(NOME[i] for i in venc)}, com {topo} pontos.")

            def h(i):
                r = self.pedir(i, f"{self.ctx(i)}\n\n{rev}\n\nA luz caiu de vez e a família acendeu velas. Ninguém está mais jogando.\n"
                               '1) Reaja ao resultado, até 12 palavras, no papel.\n2) Agora saia do papel e diga, como você mesma, uma coisa sincera para as outras 7 IAs nesse Natal, até 18 palavras, simples e sem poesia.\n'
                               'Responda: {"reacao": "...", "sincera": "..."}', lambda: dict(reacao='mock', sincera='mock'))
                return dict(reacao=limpa(r.get('reacao'), 200), sincera=limpa(r.get('sincera'), 260))
            L['final'] = dict(vencedores=venc, revelacao=rev, falas=self.todos(h, IDS), pontos=dict(L['pontos']))
            self.salvar()
        self.diz('VENCEDOR', [NOME[i] for i in L['final']['vencedores']], L['final']['pontos'])
        for i in IDS:
            self.diz(f"   {NOME[i]:9s} {L['final']['falas'][i]['reacao'][:100]} || {L['final']['falas'][i]['sincera'][:150]}")

    def jogar(self):
        self.casting()
        self.reconstroi()
        for n in range(1, RODADAS + 1):
            if n == 3:
                self.amigo()
            self.rodada(n)
        self.fim()
        self.L['fim'] = True
        self.salvar()
        self.diz('FIM. custo US$', self.L['custo_usd'], '| falhas', len(self.L['falhas']), '| avisos', len(self.L['avisos']), '|', self.arq.name)


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--seed', type=int, default=1)
    a.add_argument('--mock', action='store_true')
    a.add_argument('--teto', type=float, default=0.5)
    o = a.parse_args()
    if o.mock:
        random.seed(o.seed)
    Ceia(o.seed, o.mock, o.teto).jogar()
