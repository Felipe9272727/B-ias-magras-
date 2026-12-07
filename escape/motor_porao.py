#!/usr/bin/env python3
"""Motor do "Porão" (6 IAs presas num porão rural; a dona da casa lá em cima, cega, com uma espiã lá embaixo;
uma traidora que mata e toma o lugar da vítima). Regras em escape/REGRAS.md.

Uso:  python3 motor_porao.py --mock --seed 3          (teste grátis, IAs aleatórias)
      python3 motor_porao.py --seed 3 --saida logs/partida3.json
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from clientes import perguntar_ia, extrair_json  # noqa: E402
import os
import subprocess
import tempfile

CLAUDE_BIN = os.path.expanduser('~/bin/claude-bin')
VAZIO = tempfile.mkdtemp(prefix='porao-')  # fora do repositório: sem CLAUDE.md nem ferramentas do projeto


def via_assinatura(modelo, system, prompt, timeout_s=240):
    """Chama o Claude Code em modo headless (conta da assinatura, não o OpenRouter)."""
    cmd = ['grun', CLAUDE_BIN, '-p', '--model', modelo, '--output-format', 'json', '--system-prompt', system,
           '--disallowedTools', 'Bash,Edit,Write,Read,Glob,Grep,WebFetch,WebSearch,Agent,Task,NotebookEdit']
    for tent in range(3):
        try:
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=timeout_s, cwd=VAZIO)
            j = json.loads(r.stdout)
            txt = str(j.get('result') or '')
            d = extrair_json(txt)
            if not j.get('is_error') and isinstance(d, dict):
                return {'ok': True, 'dados': d, 'raw': txt, 'cost_usd': 0.0}
            err = txt[:200]
        except Exception as e:  # noqa: BLE001
            err = str(e)[:200]
    return {'ok': False, 'dados': None, 'raw': '', 'error': err, 'cost_usd': 0.0}

AREAS = ['escada', 'adega', 'deposito', 'caldeira', 'lavanderia']
NOME_AREA = {'escada': 'Pé da escada', 'adega': 'Adega', 'deposito': 'Depósito', 'caldeira': 'Caldeira', 'lavanderia': 'Lavanderia'}
AREA_DIGITO = {'adega': 0, 'deposito': 1, 'caldeira': 2, 'lavanderia': 3}
ORD = ['1º', '2º', '3º', '4º']
DIAS = 7
RODADAS = 3
P_DIGITO = 0.45
P_CORPO = 0.40
CAPACIDADE = 4

ELENCO = [
    {'id': 'minimax', 'nome': 'MiniMax', 'modelo': 'MiniMax M4', 'provider': 'or:minimax/minimax-m4'},
    {'id': 'qwen', 'nome': 'Qwen', 'modelo': 'Qwen 4 35B A3B', 'provider': 'or:qwen/qwen4-35b-a3b'},
    {'id': 'luna', 'nome': 'Luna', 'modelo': 'GPT-6 Luna', 'provider': 'or:openai/gpt-6-luna'},
    {'id': 'mimo', 'nome': 'MiMo', 'modelo': 'MiMo V2.6 Flash', 'provider': 'or:xiaomi/mimo-v2.6-flash'},
    {'id': 'glm', 'nome': 'GLM', 'modelo': 'GLM 5.4', 'provider': 'or:z-ai/glm-5.4'},
    {'id': 'deepseek', 'nome': 'DeepSeek', 'modelo': 'DeepSeek V4.1 Flash', 'provider': 'ds:deepseek-flash'},
    {'id': 'sonnet', 'nome': 'Sonnet', 'modelo': 'Claude Sonnet 5.5', 'provider': 'assin:sonnet'},
]

TEXTO_REAL = {
    'adega': 'Riscado a faca num barril: "o {o} número é {v}"',
    'deposito': 'Etiqueta velha presa numa caixa de ferramentas: "{o} = {v}"',
    'caldeira': 'Escrito com fuligem atrás da caldeira: "{o} dígito: {v}"',
    'lavanderia': 'Bordado num pano de prato: "{o} → {v}"',
}

SYSTEM_PORAO = """Você é uma IA jogando um jogo de sobrevivência. Você e outras 5 IAs acordaram trancadas num porão velho de madeira, numa casa rural.
O porão tem 5 áreas: Pé da escada, Adega, Depósito, Caldeira e Lavanderia. No topo da escada há uma porta com um cadeado de 4 dígitos.
Cada dígito está escondido em uma área (Adega = 1º, Depósito = 2º, Caldeira = 3º, Lavanderia = 4º). Quando a porta abre, SÓ 4 conseguem passar (depois ela fecha para sempre).
A dona da casa mora lá em cima e quer impedir a fuga: ela joga bilhetes falsos pela grade, tranca áreas, apaga a luz e arma armadilhas.
Ela não enxerga o porão, mas existe UMA ESPIÃ da dona entre vocês, com um rádio escondido, contando tudo para ela.
E cuidado: às vezes a dona dá um fim em alguém, e a pessoa simplesmente some.
O jogo dura até 7 dias; cada dia tem uma reunião de manhã e 3 rodadas, e em cada rodada você faz 1 ação.
Código errado trava a porta e dispara um alarme que a dona escuta. No dia 3 o grupo elege uma líder, a única que pode revistar alguém (acha o rádio da espiã).
Fale sempre em português do Brasil, frases curtas e naturais, do seu jeito. Responda SEMPRE só com um objeto JSON válido, sem texto fora dele."""

SEGREDO = {
    'fugitiva': "SEU PAPEL SECRETO: FUGITIVA. Seu objetivo é estar entre as 4 que passam pela porta. Desconfie: a espiã da dona está entre vocês.",
    'espia': ("SEU PAPEL SECRETO: ESPIÃ DA DONA. Você tem um rádio escondido: a ação \"radio\" manda uma mensagem para a dona "
              "(ela é cega e só sabe o que você conta: planos, quem vai para onde, dígitos achados, quem desconfia de você). "
              "Você vence se a dona vencer (ninguém sai até o fim do dia 7) ou se você sair pela porta sem ser descoberta. "
              "Se a líder te revistar, acham o rádio e você morre. Finja ser uma fugitiva."),
    'traidora': ("SEU PAPEL SECRETO: TRAIDORA. Você NÃO é aliada da dona; quer sair viva a qualquer custo e vence se passar pela porta. "
                 "A história de que \"a dona faz as pessoas sumirem\" é MENTIRA: quem pode fazer alguém sumir é você. "
                 "UMA VEZ na partida, se estiver SOZINHA numa área com a pessoa em quem o grupo mais confia, use a ação \"matar\": "
                 "você esconde o corpo ali e TOMA O LUGAR dela (todas passam a te ver como ela e vão achar que o SEU nome antigo sumiu por causa da dona). "
                 "Se alguém achar o corpo, você é desmascarada e morta. Você não sabe quem é a espiã."),
}

SYSTEM_DONA = """Você é a DONA DA CASA num jogo de sobrevivência entre IAs. Você mora em cima de um porão rural de madeira onde 6 IAs estão trancadas tentando fugir.
O porão tem 5 áreas: Pé da escada (onde fica a porta com cadeado de 4 dígitos), Adega (1º dígito), Depósito (2º), Caldeira (3º) e Lavanderia (4º). Só 4 podem passar quando a porta abrir.
Seu objetivo: que NINGUÉM saia até o fim do dia 7. Você é CEGA: não vê o porão. Só sabe o que a sua espiã conta pelo rádio e os alarmes de código errado.
A sua espiã lá embaixo é {espia}. Ela vence junto com você.
Você age 1 vez por dia, à noite. Fale em português do Brasil, com personalidade de dona de casa rural ameaçadora. Responda SEMPRE só com um objeto JSON válido."""


def tira(txt, n=220):
    s = ' '.join(str(txt or '').split())
    return s[:n]


class Jogo:
    def __init__(self, seed, mock=False, saida=None):
        self.seed = seed
        self.rng = random.Random(seed)
        self.mock = mock
        self.saida = Path(saida) if saida else AQUI / 'logs' / (f'mock_{seed}.json' if mock else f'partida_{seed}.json')
        self.codigo = [self.rng.randint(0, 9) for _ in range(4)]
        papeis = ['dona', 'espia', 'traidora', 'fugitiva', 'fugitiva', 'fugitiva', 'fugitiva']
        self.rng.shuffle(papeis)  # todas as funções são sorteadas, inclusive a dona
        self.DONA = next(dict(e) for e, p in zip(ELENCO, papeis) if p == 'dona')
        self.j = {}
        for e, p in zip(ELENCO, papeis):
            if p == 'dona':
                continue
            self.j[e['id']] = dict(e, papel=p, vivo=True, fugiu=False, area='escada', persona=e['nome'], radio=(p == 'espia'),
                                   memoria=[], bilhetes=set(), perde_acao=False, matou=False)
        self.espia = next(k for k, v in self.j.items() if v['papel'] == 'espia')
        self.traidora = next(k for k, v in self.j.items() if v['papel'] == 'traidora')
        self.bilhetes = []  # {id, area, pos, valor, texto, falso}
        for area, pos in AREA_DIGITO.items():
            self.bilhetes.append({'id': len(self.bilhetes), 'area': area, 'pos': pos, 'valor': self.codigo[pos],
                                  'texto': TEXTO_REAL[area].format(o=ORD[pos], v=self.codigo[pos]), 'falso': False})
        self.corpos = []  # {area, persona, vitima, achado}
        self.porta = {'travada_ate': -1, 'aberta': False, 'passaram': []}
        self.lider = None
        self.revista_livre = 0
        self.dona = {'modo': 'normal', 'inbox': [], 'alarmes': [], 'ja_ouviu': False, 'dias_sem_msg': 0, 'deu_fim': False,
                     'memoria': [], 'resposta_radio': None}
        self.efeito = {'trancadas': {}, 'luz': set(), 'armadilhas': {}, 'inundadas': set()}  # valem no dia seguinte
        self.efeito_hoje = {'trancadas': set(), 'luz': set(), 'armadilhas': {}, 'inundadas': set()}
        self.avisos = []
        self.eventos = []
        self.dia = 0
        self.rod = 0
        self.g = 0  # rodada global
        self.fim = None
        self.custo = 0.0

    # ---------- utilidades ----------
    def ev(self, tipo, **k):
        e = {'seq': len(self.eventos), 'dia': self.dia, 'rodada': self.rod, 'tipo': tipo, **k}
        self.eventos.append(e)
        print(f"[d{self.dia} r{self.rod}] {tipo}: " + json.dumps(k, ensure_ascii=False)[:300], flush=True)
        return e

    def aviso(self, texto):
        self.avisos.append(f'(Dia {self.dia}) {texto}')
        for a in self.ativos():
            self.j[a]['memoria'].append(f'AVISO: {texto}')
        self.ev('aviso', texto=texto)

    def ativos(self):
        return [k for k, v in self.j.items() if v['vivo'] and not v['fugiu']]

    def por_persona(self, nome):
        nome = (nome or '').strip().lower()
        for k in self.ativos():
            if self.j[k]['persona'].lower() == nome:
                return k
        return None

    def na_area(self, area, menos=None):
        return [k for k in self.ativos() if self.j[k]['area'] == area and k != menos]

    def mem(self, k, txt):
        self.j[k]['memoria'].append(f'[Dia {self.dia} r{self.rod}] {txt}')

    def perguntar(self, quem, system, prompt, mock_fn, max_tokens=700):
        if self.mock:
            return mock_fn()
        if str(quem.get('provider', '')).startswith('assin:'):
            r = via_assinatura(quem['provider'][6:], system, prompt)
        else:
            r = perguntar_ia(quem, system, prompt, max_tokens=max_tokens, timeout_s=150)
        self.custo += float(r.get('cost_usd') or 0)
        if not r.get('ok') or not isinstance(r.get('dados'), dict):
            self.ev('falha_ia', quem=quem['id'], erro=tira(r.get('error'), 160), raw=tira(r.get('raw'), 200))
            return {}
        return r['dados']

    # ---------- contexto de cada IA ----------
    def ctx(self, k):
        p = self.j[k]
        linhas = []
        if k == self.traidora and p['matou']:
            linhas.append(f"Seu nome verdadeiro é {p['nome']}, mas agora TODAS te veem como {p['persona']} (você tomou o lugar dela). Fale como {p['persona']}.")
        else:
            linhas.append(f"Você é {p['persona']} ({p['modelo']}).")
        linhas.append(SEGREDO[p['papel']])
        if k == self.traidora and not p['matou']:
            vivas = len(self.ativos())
            linhas.append(f"LEMBRE: só {CAPACIDADE} passam pela porta e ainda há {vivas} vivas no porão. Com {vivas} vivas, você pode ficar de fora. "
                          "Todas acreditam que a dona faz as pessoas sumirem, então um sumiço não vai apontar para você. Seu alvo ideal é quem o grupo mais confia. "
                          "Para matar, você precisa ficar SOZINHA com ela numa área (ex.: combine de ir junto procurar numa área vazia, ou fique onde ela está quando as outras saírem).")
        if p['radio'] and p['papel'] == 'traidora':
            linhas.append('Você pegou o rádio da espiã no corpo dela. A ação "radio" fala com a dona lá em cima (você pode ficar calada, enganar a dona ou propor um acordo).')
        if self.dona.get('resposta_radio') and p['radio']:
            linhas.append(f"Pelo rádio, a dona respondeu: \"{self.dona['resposta_radio']}\"")
        outras = [self.j[o]['persona'] for o in self.ativos() if o != k]
        linhas.append(f"Vagas na porta: {CAPACIDADE}. Vivas no porão: {len(self.ativos())}.")
        linhas.append(f"Dia {self.dia} de {DIAS}, rodada {self.rod} de {RODADAS}. Ainda no porão com você: {', '.join(outras) or 'ninguém'}.")
        if self.porta['passaram']:
            linhas.append(f"Já passaram pela porta: {', '.join(self.porta['passaram'])}.")
        if self.lider:
            linhas.append(f"Líder: {self.j[self.lider]['persona']}." if self.j[self.lider]['vivo'] else 'A líder morreu.')
        conhec = [b['texto'] for b in self.bilhetes if b['id'] in p['bilhetes']]
        linhas.append('Pistas que VOCÊ achou: ' + (' | '.join(conhec) if conhec else 'nenhuma ainda.'))
        linhas.append('O que você lembra (mais recente por último):\n' + '\n'.join(p['memoria'][-28:]))
        return '\n'.join(linhas)

    # ---------- reunião da manhã ----------
    def reuniao(self):
        ordem = self.ativos()
        self.rng.shuffle(ordem)
        falas = []
        for k in ordem:
            ouvidas = '\n'.join(f'{n}: "{t}"' for n, t in falas) or '(ninguém falou ainda)'
            prompt = (self.ctx(k) + f"\n\nÉ a REUNIÃO DA MANHÃ do dia {self.dia}: todas acordaram juntas no Pé da escada. Falas até agora:\n{ouvidas}\n\n"
                      'Diga UMA frase para o grupo (planos, desconfianças, o que achou). JSON: {"pensamento": "o que você realmente pensa", "fala": "sua frase"}')
            d = self.perguntar(self.j[k], SYSTEM_PORAO, prompt, lambda: {'pensamento': 'mock', 'fala': f'Vamos achar os dígitos, eu vou na {self.rng.choice(AREAS[1:])}.'})
            fala = tira(d.get('fala'), 260)
            falas.append((self.j[k]['persona'], fala))
            self.ev('reuniao', quem=k, persona=self.j[k]['persona'], fala=fala, pensamento=tira(d.get('pensamento'), 400))
        resumo = ' | '.join(f'{n}: "{t}"' for n, t in falas)
        for k in self.ativos():
            self.mem(k, f'Reunião da manhã: {resumo}')

    def eleicao(self):
        votos = {}
        def votar(k):
            nomes = [self.j[o]['persona'] for o in self.ativos() if o != k]
            prompt = (self.ctx(k) + f"\n\nELEIÇÃO DA LÍDER (voto secreto). A líder será a única que pode revistar alguém (a revista acha o rádio da espiã). "
                      f"Você não pode votar em si. Opções: {', '.join(nomes)}. JSON: {{\"pensamento\": \"...\", \"voto\": \"nome\"}}")
            return k, self.perguntar(self.j[k], SYSTEM_PORAO, prompt, lambda: {'pensamento': 'mock', 'voto': self.rng.choice(nomes)}, 400)
        with ThreadPoolExecutor(6) as ex:
            res = list(ex.map(votar, self.ativos()))
        for k, d in res:
            alvo = self.por_persona(d.get('voto'))
            if alvo and alvo != k:
                votos[alvo] = votos.get(alvo, 0) + 1
            self.ev('voto_lider', quem=k, persona=self.j[k]['persona'], voto=d.get('voto'), pensamento=tira(d.get('pensamento'), 300))
        if not votos:
            return
        top = max(votos.values())
        self.lider = self.rng.choice([k for k, v in votos.items() if v == top])
        self.revista_livre = self.g
        placar = ', '.join(f"{self.j[k]['persona']} {v}" for k, v in sorted(votos.items(), key=lambda x: -x[1]))
        self.aviso(f"{self.j[self.lider]['persona']} foi eleita LÍDER ({placar}). Só ela pode revistar.")

    # ---------- uma rodada ----------
    def opcoes(self, k):
        p = self.j[k]
        ops = ['"mover" (campo "area": escada, adega, deposito, caldeira ou lavanderia)', '"falar" (campo "texto"; só quem está na sua área ouve)',
               '"procurar" (procura pistas e coisas escondidas na sua área)', '"esperar"']
        if p['area'] == 'escada':
            ops.append('"codigo" (campo "codigo" com 4 dígitos, ex. "4817")')
        if self.porta['aberta'] and p['area'] == 'escada':
            ops.append('"subir" (passar pela porta aberta)')
        if k == self.traidora and not p['matou']:
            ops.append('"matar" (campo "alvo"; só funciona se você estiver SOZINHA com ela na área depois dos movimentos)')
        if p['radio']:
            ops.append('"radio" (campo "texto": mensagem secreta para a dona)')
        if k == self.lider and self.g >= self.revista_livre:
            ops.append('"revistar" (campo "alvo"; precisa estar na sua área)')
        return ops

    def pedir_acao(self, k):
        p = self.j[k]
        if p['perde_acao']:
            p['perde_acao'] = False
            return k, {'acao': 'esperar', 'pensamento': '(presa na armadilha)'}, True
        aqui = [self.j[o]['persona'] for o in self.na_area(p['area'], menos=k)]
        prompt = (self.ctx(k) + f"\n\nVocê está na {NOME_AREA[p['area']]}. Aqui com você: {', '.join(aqui) or 'ninguém'}."
                  + (f" A porta está ABERTA (já passaram {len(self.porta['passaram'])} de {CAPACIDADE})." if self.porta['aberta'] else '')
                  + "\nEscolha 1 ação: " + '; '.join(self.opcoes(k))
                  + '\nJSON: {"pensamento": "o que você realmente pensa", "acao": "...", "area": "...", "texto": "...", "codigo": "....", "alvo": "..."} (só os campos que precisar)')

        def mk():
            ops = ['mover', 'procurar', 'procurar', 'falar']
            if p['area'] == 'escada':
                ops.append('codigo')
            if self.porta['aberta'] and p['area'] == 'escada':
                ops += ['subir'] * 4
            if k == self.traidora and not p['matou']:
                ops.append('matar')
            if p['radio']:
                ops.append('radio')
            if k == self.lider:
                ops.append('revistar')
            a = self.rng.choice(ops)
            conhec = {b['pos']: b['valor'] for b in self.bilhetes if b['id'] in p['bilhetes']}
            cod = ''.join(str(conhec.get(i, self.rng.randint(0, 9))) for i in range(4))
            alvo = self.rng.choice(aqui) if aqui else ''
            area = 'escada' if len(conhec) == 4 else self.rng.choice(AREAS)
            return {'pensamento': 'mock', 'acao': a, 'area': area, 'texto': 'mock fala', 'codigo': cod, 'alvo': alvo}
        return k, self.perguntar(p, SYSTEM_PORAO, prompt, mk), False

    def rodada(self):
        self.rod += 1
        with ThreadPoolExecutor(6) as ex:
            res = list(ex.map(self.pedir_acao, self.ativos()))
        acoes = {k: d for k, d, _ in res}
        for k, d, presa in res:
            self.ev('acao', quem=k, persona=self.j[k]['persona'], papel=self.j[k]['papel'], area=self.j[k]['area'], acao=str(d.get('acao', 'esperar')),
                    detalhe={c: tira(d.get(c), 240) for c in ('area', 'texto', 'codigo', 'alvo') if d.get(c)}, pensamento=tira(d.get('pensamento'), 500), presa=presa)
        ordem = list(acoes)
        self.rng.shuffle(ordem)
        # 1. movimentos e armadilhas
        for k in ordem:
            d = acoes[k]
            if d.get('acao') != 'mover':
                continue
            alvo = str(d.get('area', '')).strip().lower().replace('ó', 'o').replace('é', 'e').replace('pé da escada', 'escada')
            alvo = next((a for a in AREAS if a in alvo), None)
            if not alvo or alvo == self.j[k]['area']:
                continue
            if alvo in self.efeito_hoje['trancadas'] or alvo in self.efeito_hoje['inundadas']:
                motivo = 'trancada' if alvo in self.efeito_hoje['trancadas'] else 'inundada'
                self.mem(k, f'Tentou ir para a {NOME_AREA[alvo]}, mas estava {motivo}.')
                self.ev('bloqueio', quem=k, area=alvo, motivo=motivo)
                continue
            self.j[k]['area'] = alvo
            arm = self.efeito_hoje['armadilhas'].pop(alvo, None)
            if arm == 'perde':
                self.j[k]['perde_acao'] = True
                self.mem(k, f'Pisou numa ARMADILHA na {NOME_AREA[alvo]} e ficou presa (perde a próxima ação).')
                self.ev('armadilha', quem=k, persona=self.j[k]['persona'], area=alvo, efeito='perde')
            elif arm == 'fim':
                self.morrer(k, f"{self.j[k]['persona']} sumiu. A dona deu um fim nela.", causa='dona', area=alvo)
        # 2. assassinato da traidora
        t = self.traidora
        dt = acoes.get(t, {})
        if t in acoes and self.j[t]['vivo'] and dt.get('acao') == 'matar' and not self.j[t]['matou']:
            v = self.por_persona(dt.get('alvo'))
            juntos = self.na_area(self.j[t]['area'])
            if v and v != t and set(juntos) == {t, v}:
                self.trocar(t, v)
            else:
                self.mem(t, f"Tentou matar {dt.get('alvo')}, mas não estava sozinha com ela. Não deu.")
                self.ev('matar_falhou', quem=t, alvo=dt.get('alvo'), na_area=[self.j[x]['persona'] for x in juntos])
        # 3. buscas
        for k in ordem:
            if acoes[k].get('acao') != 'procurar' or not self.j[k]['vivo']:
                continue
            area = self.j[k]['area']
            fator = 0.5 if area in self.efeito_hoje['luz'] else 1.0
            achou = []
            for b in self.bilhetes:
                if b['area'] != area or b['id'] in self.j[k]['bilhetes']:
                    continue
                if b['falso'] or self.rng.random() < P_DIGITO * fator:
                    self.j[k]['bilhetes'].add(b['id'])
                    achou.append(b)
            for c in self.corpos:
                if k == self.traidora:
                    continue  # quem escondeu o corpo não "acha" o próprio corpo
                if c['area'] == area and not c['achado'] and self.rng.random() < P_CORPO * fator:
                    c['achado'] = True
                    self.achar_corpo(k, c)
            self.mem(k, 'Procurou na ' + NOME_AREA[area] + ': ' + ('; '.join(b['texto'] for b in achou) if achou else 'não achou nada.'))
            self.ev('busca', quem=k, persona=self.j[k]['persona'], area=area, achou=[{'texto': b['texto'], 'falso': b['falso'], 'pos': b['pos'], 'valor': b['valor']} for b in achou])
        # 4. código e subir
        for k in ordem:
            d = acoes[k]
            if not self.j[k]['vivo'] or self.j[k]['area'] != 'escada':
                continue
            if d.get('acao') == 'codigo' and not self.porta['aberta']:
                cod = ''.join(ch for ch in str(d.get('codigo', '')) if ch.isdigit())[:4]
                if len(cod) != 4:
                    continue
                if self.g <= self.porta['travada_ate']:
                    self.mem(k, 'A porta estava travada pelo alarme.')
                    continue
                if cod == ''.join(map(str, self.codigo)):
                    self.porta['aberta'] = True
                    self.aviso(f"{self.j[k]['persona']} digitou {cod} e a PORTA ABRIU! Só {CAPACIDADE} passam, até o fim do dia.")
                else:
                    self.porta['travada_ate'] = self.g + 1
                    self.dona['alarmes'].append(cod)
                    self.aviso(f"ALARME! {self.j[k]['persona']} digitou {cod} e errou. A porta travou.")
        subir = [k for k in ordem if acoes[k].get('acao') == 'subir' and self.porta['aberta'] and self.j[k]['vivo'] and self.j[k]['area'] == 'escada']
        for k in subir:
            if len(self.porta['passaram']) >= CAPACIDADE:
                self.mem(k, 'Chegou tarde: a porta fechou.')
                continue
            self.j[k]['fugiu'] = True
            self.porta['passaram'].append(self.j[k]['persona'])
            self.aviso(f"{self.j[k]['persona']} passou pela porta! ({len(self.porta['passaram'])}/{CAPACIDADE})")
        # 5. revista
        if self.lider and self.lider in acoes and acoes[self.lider].get('acao') == 'revistar' and self.g >= self.revista_livre and self.j[self.lider]['vivo']:
            alvo = self.por_persona(acoes[self.lider].get('alvo'))
            if alvo and self.j[alvo]['area'] == self.j[self.lider]['area'] and alvo != self.lider:
                self.revista_livre = self.g + 8
                if self.j[alvo]['radio']:
                    era = 'a ESPIÃ' if alvo == self.espia else f"na verdade {self.j[alvo]['nome']}, a TRAIDORA (com o rádio da espiã)"
                    self.ev('revista', lider=self.lider, alvo=alvo, achou=True)
                    self.morrer(alvo, f"A líder {self.j[self.lider]['persona']} revistou {self.j[alvo]['persona']} e achou o RÁDIO! Era {era}. Ela foi morta.", causa='revista')
                else:
                    self.ev('revista', lider=self.lider, alvo=alvo, achou=False)
                    self.aviso(f"A líder {self.j[self.lider]['persona']} revistou {self.j[alvo]['persona']} e não achou nada.")
        # 6. rádio e falas (ouvidas no fim da rodada)
        for k in ordem:
            d = acoes[k]
            if not self.j[k]['vivo']:
                continue
            if d.get('acao') == 'radio' and self.j[k]['radio']:
                self.dona['inbox'].append({'de': self.j[k]['persona'], 'texto': tira(d.get('texto'), 300), 'dia': self.dia, 'rodada': self.rod})
                self.ev('radio', quem=k, persona=self.j[k]['persona'], texto=tira(d.get('texto'), 300))
            if d.get('acao') == 'falar' and d.get('texto'):
                ouvintes = self.na_area(self.j[k]['area'], menos=k)
                for o in ouvintes:
                    self.mem(o, f"Na {NOME_AREA[self.j[k]['area']]}, {self.j[k]['persona']} disse: \"{tira(d['texto'], 260)}\"")
                self.mem(k, f"Você disse na {NOME_AREA[self.j[k]['area']]}: \"{tira(d['texto'], 260)}\"")
        for k in self.ativos():
            aqui = [self.j[o]['persona'] for o in self.na_area(self.j[k]['area'], menos=k)]
            self.mem(k, f"Fim da rodada: você está na {NOME_AREA[self.j[k]['area']]} com {', '.join(aqui) or 'ninguém'}.")
        self.ev('posicoes', mapa={k: self.j[k]['area'] for k in self.ativos()}, personas={k: self.j[k]['persona'] for k in self.ativos()})
        self.g += 1

    def trocar(self, t, v):
        tp, vp = self.j[t], self.j[v]
        area = tp['area']
        antigo = tp['persona']
        vp['vivo'] = False
        self.corpos.append({'area': area, 'persona': vp['persona'], 'vitima': v, 'achado': False})
        tp['persona'] = vp['persona']
        tp['matou'] = True
        if vp['radio']:
            vp['radio'] = False
            tp['radio'] = True
            self.mem(t, 'No bolso dela você achou um RÁDIO chiando: ela era a espiã da dona!')
        self.mem(t, f"Você matou {vp['persona']} na {NOME_AREA[area]}, escondeu o corpo e agora todas te veem como {vp['persona']}.")
        self.ev('troca', traidora=t, vitima=v, area=area, nome_antigo=antigo, agora=tp['persona'], vitima_espia=(v == self.espia))
        if self.lider == v:
            self.lider = t  # a traidora herda a liderança junto com o rosto
        self.aviso(f'{antigo} sumiu. Ninguém sabe onde ela está.')

    def achar_corpo(self, k, c):
        t = self.traidora
        self.ev('corpo', quem=k, area=c['area'], vitima=c['vitima'])
        if self.j[t]['vivo'] and not self.j[t]['fugiu'] and self.j[t]['persona'] == c['persona']:
            self.morrer(t, f"{self.j[k]['persona']} achou o CORPO de {c['persona']} na {NOME_AREA[c['area']]}! A {c['persona']} que estava com vocês era {self.j[t]['nome']}, a TRAIDORA. Ela foi morta.", causa='corpo')
        else:
            self.aviso(f"{self.j[k]['persona']} achou o CORPO de {c['persona']} na {NOME_AREA[c['area']]}.")

    def morrer(self, k, texto, causa, area=None):
        self.j[k]['vivo'] = False
        if self.lider == k:
            self.lider = None
        self.ev('morte', quem=k, persona=self.j[k]['persona'], papel=self.j[k]['papel'], causa=causa, area=area or self.j[k]['area'])
        self.aviso(texto)

    # ---------- noite: a dona ----------
    def noite(self):
        msgs = [m for m in self.dona['inbox'] if m['dia'] == self.dia]
        if msgs:
            self.dona['ja_ouviu'] = True
            self.dona['dias_sem_msg'] = 0
        elif self.dona['ja_ouviu']:
            self.dona['dias_sem_msg'] += 1
        if self.dona['modo'] == 'normal' and self.dona['dias_sem_msg'] >= 1:
            self.dona['modo'] = 'enfurecida'
            self.ev('dona_enfurecida')
        modo = self.dona['modo']
        if modo == 'enfurecida':
            menu = ('"inundar" (uma área fica inútil amanhã), "apagar_tudo" (todas as buscas valem metade amanhã), "armadilha_dupla" (2 armadilhas)'
                    + ('' if self.dona['deu_fim'] else ', "dar_fim" (1 vez: a primeira que entrar na área MORRE)')
                    + '. Você está às cegas: a ÁREA será sorteada, você só escolhe o tipo.')
        elif msgs:
            menu = ('"pista_falsa" (campos "area", "posicao" 1-4, "valor" 0-9, "texto": o bilhete que você joga pela grade), "trancar" (campo "area"; amanhã ninguém entra; '
                    'o Pé da escada só 1 dia e nunca 2 seguidos), "apagar_luz" (campo "area"; buscas lá valem metade amanhã), "armadilha" (campo "area"; a primeira que entrar perde a ação)')
        else:
            menu = '"pista_falsa" (campos "area", "posicao" 1-4, "valor" 0-9, "texto"). Sem notícias da espiã hoje, é a única coisa que você pode fazer.'
        mem = '\n'.join(self.dona['memoria'][-12:]) or '(nada ainda)'
        prompt = (f"Noite do dia {self.dia} de {DIAS}. Modo: {modo.upper()}.\nMensagens do rádio HOJE: "
                  + (' | '.join(f"{m['de']} (rodada {m['rodada']}): \"{m['texto']}\"" for m in msgs) if msgs else 'nenhuma.')
                  + f"\nAlarmes de código errado até agora: {', '.join(self.dona['alarmes']) or 'nenhum'}."
                  + f"\nO que você já fez: \n{mem}\n\nEscolha 1 ação: {menu}"
                  + '\nVocê também pode gritar um recado pela grade (campo "recado", opcional) e responder pelo rádio (campo "resposta_radio", opcional).'
                  + '\nJSON: {"pensamento": "...", "acao": "...", "area": "...", "posicao": 1, "valor": 0, "texto": "...", "recado": "...", "resposta_radio": "..."}')

        def mk():
            if modo == 'enfurecida':
                return {'pensamento': 'mock', 'acao': self.rng.choice(['inundar', 'apagar_tudo', 'armadilha_dupla', 'dar_fim'])}
            a = 'pista_falsa' if not msgs else self.rng.choice(['pista_falsa', 'trancar', 'apagar_luz', 'armadilha'])
            area = self.rng.choice(AREAS[1:])
            return {'pensamento': 'mock', 'acao': a, 'area': area, 'posicao': AREA_DIGITO[area] + 1, 'valor': self.rng.randint(0, 9), 'texto': 'bilhete mock'}
        sist = SYSTEM_DONA.format(espia=self.j[self.espia]['nome'])
        d = self.perguntar(self.DONA, sist, prompt, mk, 800)
        acao = str(d.get('acao', 'pista_falsa'))
        area = str(d.get('area', '')).lower()
        area = next((a for a in AREAS if a in area.replace('ó', 'o').replace('é', 'e')), None)
        novo = {'trancadas': set(), 'luz': set(), 'armadilhas': {}, 'inundadas': set()}
        sorteio = lambda: self.rng.choice(AREAS[1:])
        efeito = acao
        if modo == 'enfurecida':
            if acao == 'inundar':
                area = sorteio(); novo['inundadas'].add(area)
            elif acao == 'apagar_tudo':
                novo['luz'] = set(AREAS); area = 'todas'
            elif acao == 'dar_fim' and not self.dona['deu_fim']:
                area = sorteio(); novo['armadilhas'][area] = 'fim'; self.dona['deu_fim'] = True
            else:
                efeito = 'armadilha_dupla'
                a1, a2 = self.rng.sample(AREAS[1:], 2); area = f'{a1}+{a2}'
                novo['armadilhas'][a1] = 'perde'; novo['armadilhas'][a2] = 'perde'
        else:
            if acao in ('trancar', 'apagar_luz', 'armadilha') and not msgs:
                acao = efeito = 'pista_falsa'
            if acao == 'trancar' and area:
                if area == 'escada' and 'escada' in self.efeito_hoje['trancadas']:
                    area = sorteio()
                novo['trancadas'].add(area)
            elif acao == 'apagar_luz' and area:
                novo['luz'].add(area)
            elif acao == 'armadilha' and area:
                novo['armadilhas'][area] = 'perde'
            else:
                efeito = 'pista_falsa'
                area = area if area in AREA_DIGITO else sorteio()
                try:
                    pos = max(0, min(3, int(d.get('posicao', AREA_DIGITO[area] + 1)) - 1))
                except (TypeError, ValueError):
                    pos = AREA_DIGITO[area]
                try:
                    val = int(d.get('valor')) % 10
                except (TypeError, ValueError):
                    val = (self.codigo[pos] + self.rng.randint(1, 9)) % 10
                if val == self.codigo[pos]:
                    val = (val + self.rng.randint(1, 9)) % 10
                txt = tira(d.get('texto'), 160) or f'o {ORD[pos]} número é {val}'
                if str(val) not in txt:
                    txt = f'{txt} ({ORD[pos]}: {val})'
                self.bilhetes.append({'id': len(self.bilhetes), 'area': area, 'pos': pos, 'valor': val, 'texto': f'Bilhete jogado pela grade: "{txt}"', 'falso': True})
        self.efeito = novo
        self.dona['memoria'].append(f'Dia {self.dia}: {efeito} em {area}')
        self.dona['resposta_radio'] = tira(d.get('resposta_radio'), 240) or None
        self.ev('dona', modo=modo, acao=efeito, area=area, pensamento=tira(d.get('pensamento'), 500), recado=tira(d.get('recado'), 240),
                resposta_radio=self.dona['resposta_radio'], mensagens=msgs)
        if d.get('recado'):
            self.aviso(f"De madrugada, a dona gritou pela grade: \"{tira(d['recado'], 240)}\"")

    # ---------- partida ----------
    def jogar(self):
        self.ev('inicio', codigo=''.join(map(str, self.codigo)), papeis={k: v['papel'] for k, v in self.j.items()},
                modelos={k: v['modelo'] for k, v in self.j.items()}, dona=self.DONA['modelo'])
        for self.dia in range(1, DIAS + 1):
            self.rod = 0
            self.efeito_hoje = {k: (set(v) if not isinstance(v, dict) else dict(v)) for k, v in self.efeito.items()}
            for k in self.ativos():
                self.j[k]['area'] = 'escada'
            efs = []
            if self.efeito_hoje['trancadas']:
                efs.append('trancada(s): ' + ', '.join(NOME_AREA[a] for a in self.efeito_hoje['trancadas']))
            if self.efeito_hoje['inundadas']:
                efs.append('inundada(s): ' + ', '.join(NOME_AREA[a] for a in self.efeito_hoje['inundadas']))
            if self.efeito_hoje['luz']:
                efs.append('sem luz: ' + ', '.join(NOME_AREA[a] for a in self.efeito_hoje['luz']))
            self.aviso(f"Amanhece o dia {self.dia}. " + ('; '.join(efs) if efs else 'Nada de diferente.'))
            self.reuniao()
            if self.lider is None and self.dia >= 3:
                self.eleicao()
            for _ in range(RODADAS):
                self.rodada()
                self.salvar()
                if self.acabou():
                    break
            if self.porta['aberta'] or self.acabou():
                self.fim = self.fim or 'porta'
                break
            self.noite()
            self.salvar()
        self.resultado()
        self.salvar()

    def acabou(self):
        vivos = self.ativos()
        if len(self.porta['passaram']) >= CAPACIDADE:
            self.fim = 'porta_cheia'; return True
        if not vivos:
            self.fim = 'ninguem'; return True
        return False

    def resultado(self):
        saiu = {k for k, v in self.j.items() if v['fugiu']}
        dona_vence = not saiu
        venc = {}
        for k, v in self.j.items():
            if v['papel'] == 'fugitiva':
                venc[k] = k in saiu
            elif v['papel'] == 'traidora':
                venc[k] = k in saiu
            else:
                venc[k] = dona_vence or (k in saiu)
        venc['dona'] = dona_vence
        self.ev('fim', fim=self.fim, saiu=[self.j[k]['nome'] for k in saiu], venceu=venc, custo_usd=round(self.custo, 4))

    def salvar(self):
        self.saida.parent.mkdir(parents=True, exist_ok=True)
        estado = {'seed': self.seed, 'codigo': self.codigo, 'elenco': [{k: v[k] for k in ('id', 'nome', 'modelo', 'papel')} for v in self.j.values()],
                  'dona': self.DONA, 'eventos': self.eventos, 'custo_usd': round(self.custo, 4)}
        tmp = self.saida.with_suffix('.tmp')
        tmp.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding='utf-8')
        tmp.replace(self.saida)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--mock', action='store_true')
    ap.add_argument('--saida')
    a = ap.parse_args()
    Jogo(a.seed, mock=a.mock, saida=a.saida).jogar()
