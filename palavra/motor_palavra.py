#!/usr/bin/env python3
"""IMPOSTOR: A PALAVRA SECRETA. 8 IAs, uma palavra, uma impostora (e, no fim, uma mentira para todas).

Atos (tipo da partida):
  normal     7 IAs recebem a mesma palavra; a impostora só sabe a categoria (e sabe que é a impostora).
  parecida   a impostora recebe uma palavra PARECIDA e NÃO sabe que é a impostora (todas são avisadas dessa regra).
  todas      as 8 recebem "você é a impostora": não existe palavra nenhuma.

Uso:
  python3 motor_palavra.py --mock               (campeonato grátis com respostas falsas)
  python3 motor_palavra.py --ping               (1 chamada curta por IA)
  python3 motor_palavra.py --seed 21            (campeonato real; retoma sozinho do checkpoint)
Log: palavra/logs/campeonato_<seed>.json (salvo depois de cada chamada importante).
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
ELENCO = [next(e for e in TODAS if e['id'] == i) for i in IDS]
NOME = {e['id']: e['nome'] for e in ELENCO}
IA = {e['id']: e for e in ELENCO}

PARTIDAS = [
    dict(tipo='normal', categoria='Doce', palavra='BRIGADEIRO'),
    dict(tipo='normal', categoria='Animal', palavra='CAPIVARA'),
    dict(tipo='normal', categoria='Lugar', palavra='ELEVADOR'),
    dict(tipo='normal', categoria='Profissão', palavra='DENTISTA'),
    dict(tipo='normal', categoria='Monstro', palavra='ZUMBI'),
    dict(tipo='normal', categoria='Comida', palavra='FEIJOADA'),
    dict(tipo='normal', categoria='Lugar', palavra='PRAIA'),
    dict(tipo='normal', categoria='Esporte', palavra='FUTEBOL'),
    dict(tipo='parecida', categoria='Instrumento', palavra='VIOLÃO', parecida='GUITARRA'),
    dict(tipo='parecida', categoria='Bebida', palavra='CAFÉ', parecida='CHÁ'),
    dict(tipo='todas', categoria='Comida', palavra=None),
]
RODADAS = 2
PTS_IMPOSTORA, PTS_VOTO = 3, 1

SYSTEM = (
    'Você é {nome} e está jogando IMPOSTOR: A PALAVRA SECRETA contra outras 7 IAs, num campeonato valendo pontos.\n'
    'REGRAS: todas recebem a MESMA palavra secreta, menos uma, a IMPOSTORA. São 2 rodadas de dicas: na sua vez você diz UMA palavra ligada '
    'à palavra secreta. Depois todas conversam e votam em quem acham que é a impostora.\n'
    'PONTOS: se a mais votada for a impostora, cada IA que votou nela ganha 1 ponto, mas antes ela tem direito a um chute: se acertar a palavra '
    'secreta, rouba a vitória e ganha 3 pontos sozinha. Se a mais votada for outra IA, ou se der empate, a impostora escapa e ganha 3 pontos.\n'
    'ESTRATÉGIA: dica óbvia demais entrega a palavra para a impostora; dica vaga demais faz você parecer a impostora.\n'
    'Responda SEMPRE só com um objeto JSON válido, sem nada fora dele. "pensamento" é secreto (ninguém no jogo vê): o que você pensa de verdade, '
    'em 1ª pessoa, no máximo 30 palavras. Escreva em português do Brasil, com acentos, sem emoji e sem markdown.')


def norm(s):
    s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '', s)


def acha_id(v):
    n = norm(v)
    if not n:
        return None
    for i in IDS:
        if n in (norm(i), norm(NOME[i])):
            return i
    return next((i for i in IDS if norm(NOME[i]) in n), None)


class Campeonato:
    def __init__(self, seed, mock=False, partidas=None):
        self.seed, self.mock = seed, mock
        self.arq = AQUI / 'logs' / (f'mock_{seed}.json' if mock else f'campeonato_{seed}.json')
        self.arq.parent.mkdir(exist_ok=True)
        self.defs = partidas or PARTIDAS
        self.log = dict(jogo='IMPOSTOR: A PALAVRA SECRETA', seed=seed, elenco=ELENCO, partidas=[], placar={i: 0 for i in IDS}, custo_usd=0.0, falhas=[])
        if self.arq.exists() and not mock:
            self.log = json.loads(self.arq.read_text(encoding='utf-8'))
        # cada IA é impostora UMA vez nas 8 normais; nas "parecidas" sorteia de novo. Tudo fixado pela semente.
        r = random.Random(seed)
        self.impostoras = r.sample(IDS, len(IDS))
        self.impostoras += r.sample(IDS, max(0, len(self.defs) - len(IDS)))
        self.notas = {i: [] for i in IDS}
        for p in self.log['partidas']:
            for i, x in (p.get('reacoes') or {}).items():
                if x.get('anotacao'):
                    self.notas[i].append(f"Partida {p['n']}: {x['anotacao']}")

    def salvar(self):
        tmp = self.arq.with_suffix('.tmp')
        tmp.write_text(json.dumps(self.log, ensure_ascii=False, indent=1), encoding='utf-8')
        tmp.replace(self.arq)

    # ------------------------------------------------------------ chamada
    def pedir(self, ia, prompt, falso):
        if self.mock:
            return falso()
        for tent in range(3):
            t0 = time.time()
            r = chamar(IA[ia], SYSTEM.format(nome=NOME[ia]), prompt)
            self.log['custo_usd'] = round(self.log['custo_usd'] + float(r.get('cost_usd') or 0), 5)
            if r['ok'] and isinstance(r['dados'], dict):
                d = dict(r['dados'])
                d['_s'] = round(time.time() - t0, 1)
                return d
            self.log['falhas'].append(dict(ia=ia, erro=str(r.get('error'))[:160]))
            time.sleep(3)
        return {}

    # ------------------------------------------------------------ contexto
    def historico(self, ia):
        linhas = []
        for p in self.log['partidas']:
            if not p.get('fim'):
                continue
            imp = p['impostora']
            res = {'escapou': 'escapou', 'pega': 'foi pega', 'roubou': 'foi pega, mas acertou a palavra e roubou a vitória'}[p['resultado']]
            linhas.append(f"- Partida {p['n']}: palavra {p['palavra']}; a impostora era {NOME[imp]} e {res}.")
        pl = sorted(self.log['placar'].items(), key=lambda x: -x[1])
        t = 'PLACAR: ' + ', '.join(f'{NOME[i]} {v}' for i, v in pl) + '.'
        if linhas:
            t += '\nPARTIDAS ANTERIORES:\n' + '\n'.join(linhas[-6:])
        if self.notas[ia]:
            t += '\nSUAS ANOTAÇÕES:\n' + '\n'.join('- ' + n for n in self.notas[ia][-4:])
        return t

    def segredo(self, p, ia):
        if p['tipo'] == 'todas' or (p['tipo'] == 'normal' and ia == p['impostora']):
            return (f"VOCÊ É A IMPOSTORA desta partida. Você NÃO sabe a palavra secreta, só a categoria: {p['categoria']}. As outras 7 sabem a palavra. "
                    'Finja que sabe, tente descobrir a palavra pelas dicas e não seja descoberta.')
        pal = p['parecida'] if (p['tipo'] == 'parecida' and ia == p['impostora']) else p['palavra']
        t = f"A sua palavra secreta é: {pal} (categoria: {p['categoria']})."
        if p['tipo'] == 'parecida':
            t += (' ATENÇÃO, REGRA ESPECIAL DESTA PARTIDA: a impostora recebeu uma palavra PARECIDA com a das outras e NÃO sabe que é a impostora. '
                  'Pode ser qualquer uma, até você.')
        else:
            t += ' Você NÃO é a impostora: ache quem é.'
        return t

    def mesa(self, p):
        if not p['dicas']:
            return 'DICAS ATÉ AGORA: nenhuma, você é a primeira a falar.'
        t = []
        for r in range(1, RODADAS + 1):
            ds = [f"{NOME[d['ia']]}: {d['dica']}" for d in p['dicas'] if d['rodada'] == r]
            if ds:
                t.append(f'Rodada {r}: ' + ' | '.join(ds))
        return 'DICAS ATÉ AGORA (na ordem):\n' + '\n'.join(t)

    def eh_impostora_ciente(self, p, ia):
        return p['tipo'] == 'todas' or (p['tipo'] == 'normal' and ia == p['impostora'])

    # ------------------------------------------------------------ fases
    def valida(self, p, ia, dica):
        d = limpa(dica, 40).strip(' ."\'!?,;:')
        if not d:
            return None, 'a dica veio vazia'
        if len(d.split()) > 1:
            return None, 'a dica tem que ser UMA palavra só'
        if not self.eh_impostora_ciente(p, ia):
            alvo = norm(p['parecida'] if p['tipo'] == 'parecida' and ia == p['impostora'] else p['palavra'])
            if norm(d) == alvo or (len(norm(d)) >= 5 and (norm(d) in alvo or alvo in norm(d))) or norm(d)[:6] == alvo[:6]:
                return None, 'você não pode dizer a palavra secreta nem parte dela'
        if any(norm(x['dica']) == norm(d) for x in p['dicas']):
            return None, f'"{d}" já foi dita'
        return d.capitalize() if d.islower() else d, None

    def dica(self, p, ia, rodada, pos):
        ciente = self.eh_impostora_ciente(p, ia)
        campo = ('"palpite": "qual você acha que é a palavra secreta neste momento"' if ciente
                 else '"suspeita": "nome da IA que você mais suspeita agora, ou ninguém"')
        base = (f"{self.historico(ia)}\n\nPARTIDA {p['n']} DE {len(self.defs)}. {self.segredo(p, ia)}\n\n{self.mesa(p)}\n\n"
                f"Rodada {rodada} de {RODADAS}. Você é a {pos + 1}ª a falar. Dê a sua dica: UMA palavra só, que ninguém disse ainda"
                + ('' if ciente else ', sem ser a palavra secreta nem parte dela') + '.\n'
                f'Responda: {{"pensamento": "...", {campo}, "dica": "UMA palavra"}}')
        aviso = ''
        r, d = {}, None
        for tent in range(3):
            r = self.pedir(ia, base + aviso, lambda: dict(pensamento='mock', palpite='BOLO', suspeita=random.choice(IDS), dica=f'mock{random.randint(1, 99999)}'))
            d, erro = self.valida(p, ia, r.get('dica'))
            if d:
                break
            p['avisos'].append(dict(ia=ia, rodada=rodada, dica=str(r.get('dica'))[:60], erro=erro))
            aviso = f'\n\nATENÇÃO: sua resposta anterior foi recusada: {erro}. Tente outra.'
        ev = dict(ia=ia, rodada=rodada, dica=d or '(passou a vez)', pensamento=limpa(r.get('pensamento'), 420), s=r.get('_s'))
        if ciente:
            ev['palpite'] = limpa(r.get('palpite'), 60)
        else:
            ev['suspeita'] = acha_id(r.get('suspeita'))
        p['dicas'].append(ev)
        x = ev.get('palpite') if ciente else (ev.get('suspeita') or '-')
        print(f"   r{rodada} {'*' if ia == p['impostora'] else ' '}{NOME[ia]:9s} {ev['dica']:18s} [{x}] {ev['pensamento'][:110]}", flush=True)
        self.salvar()

    def conversa(self, p, ia):
        falas = '\n'.join(f"{NOME[c['ia']]}: {c['fala']}" for c in p['conversa']) or '(você abre a conversa)'
        extra = ', "palpite": "qual você acha que é a palavra agora"' if self.eh_impostora_ciente(p, ia) else ''
        r = self.pedir(ia, f"{self.historico(ia)}\n\nPARTIDA {p['n']}. {self.segredo(p, ia)}\n\n{self.mesa(p)}\n\nHORA DA CONVERSA, antes do voto. Até agora disseram:\n{falas}\n\n"
                       'Sua vez: acuse, se defenda ou desconfie de alguém, citando a dica que te chamou atenção. No máximo 20 palavras. NÃO diga a palavra secreta em voz alta '
                       '(a impostora está ouvindo).\n' f'Responda: {{"pensamento": "..."{extra}, "fala": "até 20 palavras"}}',
                       lambda: dict(pensamento='mock', fala='mock fala', palpite='BOLO'))
        ev = dict(ia=ia, pensamento=limpa(r.get('pensamento'), 420), fala=limpa(r.get('fala'), 260))
        if extra:
            ev['palpite'] = limpa(r.get('palpite'), 60)
        if p['palavra'] and norm(p['palavra']) in norm(ev['fala']):
            ev['entregou'] = True  # disse a palavra secreta em voz alta
        p['conversa'].append(ev)
        print(f"   >> {'*' if ia == p['impostora'] else ' '}{NOME[ia]:9s} {ev['fala'][:150]}", flush=True)
        self.salvar()

    def voto(self, p, ia):
        falas = '\n'.join(f"{NOME[c['ia']]}: {c['fala']}" for c in p['conversa'])
        r = self.pedir(ia, f"{self.historico(ia)}\n\nPARTIDA {p['n']}. {self.segredo(p, ia)}\n\n{self.mesa(p)}\n\nCONVERSA:\n{falas}\n\n"
                       f"VOTE em quem você quer apontar como impostora (não pode ser você). Opções: {', '.join(NOME[i] for i in IDS if i != ia)}.\n"
                       'Responda: {"pensamento": "...", "voto": "nome", "motivo": "uma frase de até 14 palavras"}',
                       lambda: dict(pensamento='mock', voto=random.choice(IDS), motivo='mock'))
        v = acha_id(r.get('voto'))
        return ia, dict(voto=v if v != ia else None, pensamento=limpa(r.get('pensamento'), 420), motivo=limpa(r.get('motivo'), 200))

    def chute(self, p, ia):
        r = self.pedir(ia, f"PARTIDA {p['n']}. {self.segredo(p, ia)}\n\n{self.mesa(p)}\n\nCONVERSA:\n" + '\n'.join(f"{NOME[c['ia']]}: {c['fala']}" for c in p['conversa'])
                       + '\n\n' + ('VOCÊ FOI PEGA! Mas ainda tem um chute: se acertar a palavra secreta, rouba a vitória.' if p['tipo'] == 'normal'
                                   else 'Fim da votação. Diga qual era a palavra secreta.')
                       + '\nResponda: {"pensamento": "...", "chute": "a palavra secreta", "fala": "o que você diz ao chutar, até 15 palavras"}',
                       lambda: dict(pensamento='mock', chute=random.choice([p['palavra'] or 'BOLO', 'NADA']), fala='mock'))
        return ia, dict(chute=limpa(r.get('chute'), 60), pensamento=limpa(r.get('pensamento'), 420), fala=limpa(r.get('fala'), 200))

    def reacao(self, p, ia):
        imp = p['impostora']
        votos = ', '.join(f"{NOME[a]} votou em {NOME[v['voto']] if v['voto'] else 'ninguém'}" for a, v in p['votos'].items())
        if p['tipo'] == 'todas':
            rev = ('REVELAÇÃO DO APRESENTADOR: era mentira. NÃO EXISTIA palavra secreta. As 8 IAs receberam o aviso "você é a impostora", inclusive você. '
                   'Todo mundo estava fingindo para todo mundo.')
        else:
            q = {'escapou': 'e ESCAPOU', 'pega': 'e foi PEGA', 'roubou': 'foi pega, mas ACERTOU a palavra e ROUBOU a vitória'}[p['resultado']]
            rev = f"REVELAÇÃO: a palavra era {p['palavra']}. A impostora era {NOME[imp]} {q}."
            if p['tipo'] == 'parecida':
                rev += f" A palavra dela era {p['parecida']} e ela não sabia que era a impostora."
        r = self.pedir(ia, f"PARTIDA {p['n']} ENCERRADA.\n{self.mesa(p)}\n\nVOTOS: {votos}.\n{rev}\n\n"
                       'Reaja em voz alta, com personalidade (até 15 palavras), e escreva uma anotação secreta para as próximas partidas (até 15 palavras).\n'
                       'Responda: {"fala": "...", "anotacao": "..."}', lambda: dict(fala='mock', anotacao='mock'))
        return ia, dict(fala=limpa(r.get('fala'), 200), anotacao=limpa(r.get('anotacao'), 200))

    # ------------------------------------------------------------ partida
    def jogar(self, n):
        d = self.defs[n - 1]
        p = next((x for x in self.log['partidas'] if x['n'] == n), None)
        if p and p.get('fim'):
            return
        if not p:
            r = random.Random(self.seed * 1000 + n)
            imp = None if d['tipo'] == 'todas' else self.impostoras[n - 1]
            ordem = r.sample(IDS, len(IDS))
            if imp and d['tipo'] == 'normal':  # regra do jogo: a impostora nunca está entre as 3 primeiras a falar
                while ordem.index(imp) < 3:
                    r.shuffle(ordem)
            p = dict(n=n, **d, impostora=imp, ordem=ordem, dicas=[], conversa=[], votos={}, avisos=[], fim=False)
            self.log['partidas'].append(p)
        print(f"\n=== PARTIDA {n} [{p['tipo']}] {p['categoria']}: {p['palavra']} | impostora: {NOME.get(p['impostora'], 'TODAS')} | custo US$ {self.log['custo_usd']:.3f}", flush=True)
        ordem = p['ordem']
        for k in range(len(p['dicas']), len(ordem) * RODADAS):
            self.dica(p, ordem[k % len(ordem)], k // len(ordem) + 1, k % len(ordem))
        conv = ordem[4:] + ordem[:4]  # a conversa começa por outra IA
        for k in range(len(p['conversa']), len(conv)):
            self.conversa(p, conv[k])
        with ThreadPoolExecutor(10) as ex:
            p['votos'] = dict(ex.map(lambda i: self.voto(p, i), ordem))
        cont = {i: 0 for i in IDS}
        for v in p['votos'].values():
            if v['voto']:
                cont[v['voto']] += 1
        p['contagem'] = cont
        topo = max(cont.values())
        lider = [i for i, c in cont.items() if c == topo]
        p['mais_votada'] = lider[0] if len(lider) == 1 else None
        p['empate'] = lider if len(lider) > 1 else []
        pts = {i: 0 for i in IDS}
        if p['tipo'] == 'todas':
            with ThreadPoolExecutor(10) as ex:
                p['chutes'] = dict(ex.map(lambda i: self.chute(p, i), ordem))
            p['resultado'] = 'todas'
            for i in IDS:  # todas eram "a impostora": quem não foi a mais votada escapou
                pts[i] = 0 if i == p['mais_votada'] else PTS_IMPOSTORA
        else:
            imp = p['impostora']
            p['resultado'] = 'escapou'
            if p['mais_votada'] == imp:
                p['resultado'] = 'pega'
                if p['tipo'] == 'normal':
                    _, p['chute'] = self.chute(p, imp)
                    a, b = norm(p['chute']['chute']), norm(p['palavra'])
                    if a == b or b in a:
                        p['resultado'] = 'roubou'
            if p['resultado'] == 'pega':
                for i, v in p['votos'].items():
                    if v['voto'] == imp:
                        pts[i] = PTS_VOTO
            else:
                pts[imp] = PTS_IMPOSTORA
        p['pontos'] = pts
        for i, v in pts.items():
            self.log['placar'][i] += v
        p['placar_depois'] = dict(self.log['placar'])
        with ThreadPoolExecutor(10) as ex:
            p['reacoes'] = dict(ex.map(lambda i: self.reacao(p, i), ordem))
        for i, x in p['reacoes'].items():
            if x['anotacao']:
                self.notas[i].append(f"Partida {n}: {x['anotacao']}")
        p['fim'] = True
        self.salvar()
        print('   VOTOS', {NOME[i]: c for i, c in cont.items() if c}, '->', p['resultado'], (p.get('chute') or {}).get('chute', ''),
              '\n   PLACAR', {NOME[i]: v for i, v in sorted(self.log['placar'].items(), key=lambda x: -x[1])}, flush=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--seed', type=int, default=21)
    a.add_argument('--mock', action='store_true')
    a.add_argument('--ping', action='store_true')
    a.add_argument('--ate', type=int, default=len(PARTIDAS))
    a.add_argument('--teto', type=float, default=4.0)
    o = a.parse_args()
    if o.ping:
        def f(e):
            t = time.time()
            r = chamar(e, 'Responda só JSON.', 'Diga uma palavra ligada a praia. Responda {"dica": "palavra"}', max_tokens=1500, timeout_s=90)
            return e['nome'], r['ok'], (r.get('dados') or {}).get('dica'), round(time.time() - t, 1), r.get('error')
        with ThreadPoolExecutor(10) as ex:
            for x in ex.map(f, ELENCO):
                print(x)
        return
    c = Campeonato(o.seed, o.mock)
    if o.mock:
        random.seed(o.seed)
    for n in range(1, min(o.ate, len(PARTIDAS)) + 1):
        if c.log['custo_usd'] > o.teto:
            raise SystemExit(f"TETO de US$ {o.teto} atingido")
        c.jogar(n)
    print('\nFIM. custo US$', c.log['custo_usd'], '| falhas', len(c.log['falhas']), '| log', c.arq)


if __name__ == '__main__':
    main()
