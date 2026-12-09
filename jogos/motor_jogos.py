#!/usr/bin/env python3
"""Motor de "OS JOGOS DA INFÂNCIA": 12 IAs, 6 brincadeiras de criança, só 1 leva o cofrinho.
Regras em jogos/DESIGN.md. Números ajustados por simulação (jogos/SIMULACAO.md).

Uso:
  python3 motor_jogos.py --mock --seed 3              (partida grátis com respostas aleatórias válidas)
  python3 motor_jogos.py --simular 200                (200 partidas mock + tabela de sobreviventes)
  python3 motor_jogos.py --ping                       (1 chamada curta por IA + juiz)
  python3 motor_jogos.py --seed 11                    (partida real -> logs/partida_11.json)
  python3 motor_jogos.py --seed 11 --trocar ember=or:outro/modelo   (troca de provider, fica registrada no log)
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'escape'))
from clientes import perguntar_ia, extrair_json  # noqa: E402
import os  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402

# Haiku e Sonnet SEMPRE pela assinatura (Claude Code headless), nunca pelo OpenRouter (regra do canal).
CLAUDE_CMD = ['claude'] if shutil.which('claude') else ['grun', os.path.expanduser('~/bin/claude-bin')]
VAZIO = tempfile.mkdtemp(prefix='jogos-cc-')  # fora do repositório: sem CLAUDE.md nem ferramentas do projeto
SEM_FERRAMENTAS = 'Bash,Edit,Write,Read,Glob,Grep,WebFetch,WebSearch,Agent,Task,NotebookEdit'
SEM_CC = threading.Semaphore(4)  # no máximo 4 processos do Claude Code ao mesmo tempo


def via_assinatura(modelo, system, prompt, timeout_s=120, tentativas=3):
    """Chama `claude -p --model <modelo>` com o prompt no stdin. Custo 0 no orçamento (é a assinatura)."""
    cmd = CLAUDE_CMD + ['-p', '--model', modelo, '--output-format', 'json', '--system-prompt', system,
                        '--disallowedTools', SEM_FERRAMENTAS]
    err = ''
    for tent in range(tentativas):
        try:
            with SEM_CC:
                r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=timeout_s, cwd=VAZIO)
            j = json.loads(r.stdout)
            txt = str(j.get('result') or '')
            d = extrair_json(txt)
            if not j.get('is_error') and isinstance(d, dict):
                return {'ok': True, 'dados': d, 'raw': txt, 'cost_usd': 0.0, 'usage': None}
            err = 'JSON invalido: ' + txt[:200]
        except subprocess.TimeoutExpired:
            err = f'timeout {timeout_s}s'
        except Exception as e:  # noqa: BLE001
            err = str(e)[:200]
        time.sleep(2 * (tent + 1))
    return {'ok': False, 'dados': None, 'raw': '', 'cost_usd': 0.0, 'error': err}


def chamar(ia, system, prompt, max_tokens=3000, timeout_s=150):
    prov = str(ia.get('provider', ''))
    if prov.startswith('cc:'):
        return via_assinatura(prov[3:], system, prompt)
    return perguntar_ia(ia, system, prompt, max_tokens=max_tokens, timeout_s=timeout_s)

# ---------------------------------------------------------------- elenco
ELENCO = [
    {'id': 'haiku', 'nome': 'Haiku', 'modelo': 'Claude Haiku 5.5', 'provider': 'cc:haiku'},
    {'id': 'sonnet', 'nome': 'Sonnet', 'modelo': 'Claude Sonnet 5.5', 'provider': 'cc:sonnet'},
    {'id': 'qwen', 'nome': 'Qwen', 'modelo': 'Qwen 4 35B A3B', 'provider': 'or:qwen/qwen4-35b-a3b'},
    {'id': 'luna', 'nome': 'Luna', 'modelo': 'GPT-6 Luna', 'provider': 'or:openai/gpt-6-luna'},
    {'id': 'mimo', 'nome': 'MiMo', 'modelo': 'MiMo V2.6 Flash', 'provider': 'or:xiaomi/mimo-v2.6-flash'},
    {'id': 'glm', 'nome': 'GLM', 'modelo': 'GLM 5.4', 'provider': 'or:z-ai/glm-5.4'},
    {'id': 'deepseek', 'nome': 'DeepSeek', 'modelo': 'DeepSeek Flash', 'provider': 'ds:deepseek-flash'},
    {'id': 'minimax', 'nome': 'MiniMax', 'modelo': 'MiniMax M4', 'provider': 'or:minimax/minimax-m4'},
    {'id': 'inkling', 'nome': 'Inkling', 'modelo': 'Inkling 2 Mini', 'provider': 'or:thinkingmachines/inkling-2-mini'},
    {'id': 'gemma', 'nome': 'Gemma', 'modelo': 'Gemma 4 26B', 'provider': 'or:google/gemma-4-26b-a4b-it'},
    {'id': 'ember', 'nome': 'Ember', 'modelo': 'Meta Muse Ember', 'provider': 'or:meta/muse-ember'},
    {'id': 'hy4flash', 'nome': 'HY4 Flash', 'modelo': 'Tencent HY4 Flash', 'provider': 'or:tencent/hy4-flash'},
]
# juiz do biscoito: modelo barato, prompt fixo, não sabe quem escreveu a técnica
JUIZ = {'id': 'juiz', 'nome': 'Juiz', 'modelo': 'Claude Haiku 5.5 (juiz, assinatura)', 'provider': 'cc:haiku'}
# DeepSeek oficial não devolve custo: estimativa por token (US$ por milhão, entrada/saída)
DS_PRECO = (0.28, 1.10)

NOMES_JOGOS = {0: 'Abertura', 1: 'Batatinha frita 1, 2, 3', 2: 'Biscoito de açúcar', 3: 'Cabo de guerra',
               4: 'Bolinhas de gude', 5: 'Ponte de vidro', 6: 'FINAL: Battle royale no pátio'}

# ---------------------------------------------------------------- números (ajustados por simulação)
PARAMS = {
    'moedas_por_eliminada': 1000,
    'teto_usd': 4.0,
    # 1. batatinha frita
    'b_dist': 15, 'b_rodadas': 7, 'b_musica': {'2': 0.14, '3': 0.50, '4': 0.36},
    # 2. biscoito
    'c_base': {'circulo': 0.98, 'triangulo': 0.88, 'estrela': 0.74, 'guarda-chuva': 0.60}, 'c_bonus': 0.06,
    # 3. cabo de guerra
    'g_bonus_estrategia': 1.0, 'g_sigma': 0.6,
    # 4. bolinhas de gude
    'm_bolinhas': 10, 'm_turnos': 8,
    # 5. ponte de vidro
    'p_passos': 10, 'p_dica': 1.0, 'p_confiavel': 0.99,
    # 6. final
    'f_turnos_max': 12, 'f_acerto': 0.7, 'f_acerto_escondida': 0.3, 'f_zona': [[1, 2], [4, 1], [7, 0]],
    'f_itens': ['estilingue', 'tampa', 'estilingue', 'tampa'],
}

# perfis da batatinha no mock, calibrados na 1ª rodada real (seed 11: 9 de 12 abriram com 2 passos)
PERFIS_MOCK = {'cautelosa': 0.6, 'constante': 0.25, 'gananciosa': 0.15}
FORMAS = ['circulo', 'triangulo', 'estrela', 'guarda-chuva']
NOME_FORMA = {'circulo': 'círculo', 'triangulo': 'triângulo', 'estrela': 'estrela', 'guarda-chuva': 'guarda-chuva'}
ESTRATEGIAS = ['arrancada', 'segurar', 'ritmo']
VENCE = {'arrancada': 'ritmo', 'ritmo': 'segurar', 'segurar': 'arrancada'}  # chave vence valor
DIRECOES = {'norte': (-1, 0), 'sul': (1, 0), 'leste': (0, 1), 'oeste': (0, -1),
            'nordeste': (-1, 1), 'noroeste': (-1, -1), 'sudeste': (1, 1), 'sudoeste': (1, -1)}

SYSTEM = ("Você é {nome}. Você está nos JOGOS DA INFÂNCIA: 12 IAs numa escola abandonada jogam 6 brincadeiras de criança "
          "comandadas pelo Inspetor, um robô-bedel. Quem perde uma brincadeira é eliminada; a última que sobrar leva o cofrinho de porquinho gigante. "
          "Responda SEMPRE só com um objeto JSON válido, sem nada fora dele. Campo \"pensamento\": o que você pensa de verdade, curto, em 1ª pessoa "
          "(é secreto, ninguém no jogo vê). Campo \"fala\": o que você diz em voz alta para as outras, no máximo 25 palavras. "
          "Escreva em português do Brasil, sem emoji e sem markdown.")

SYSTEM_JUIZ = ("Você é juiz de um concurso de técnica para recortar uma forma de um biscoito de açúcar fininho usando só uma agulha, sem quebrar. "
               "Dê nota 0 (vaga, ruim ou perigosa para o biscoito), 1 (razoável) ou 2 (técnica concreta e esperta: paciência, raspar devagar, "
               "umedecer, começar pelas partes fáceis, aliviar as pontas etc.). Responda só JSON: {\"nota\": 0, \"motivo\": \"uma frase\"}")

EMOJI = re.compile('[\U0001F000-\U0001FFFF☀-➿⬀-⯿️‍]')


class Estouro(Exception):
    pass


def limpa(s, n=400):
    s = EMOJI.sub('', str(s or '')).replace('**', '').replace('`', '').replace('#', '')
    return ' '.join(s.split())[:n]


def norm(s):
    return unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower().strip()


def inteiro(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return int(v)
    m = re.search(r'-?\d+', str(v or ''))
    return int(m.group(0)) if m else None


class Partida:
    def __init__(self, seed, mock=False, saida=None, params=None, trocas=None, quieto=False, salvar=True):
        self.seed = seed
        self.rng = random.Random(seed)              # sorteios do jogo
        self.rm = random.Random(seed * 7919 + 17)   # respostas mock
        self.P = json.loads(json.dumps(PARAMS))
        for k, v in (params or {}).items():
            self.P[k] = v
        self.mock = mock
        self.quieto = quieto
        self.salvar_log = salvar
        self.saida = Path(saida) if saida else AQUI / 'logs' / (f'mock_{seed}.json' if mock else f'partida_{seed}.json')
        self.trocas = []
        self.ias = {}
        for e in ELENCO:
            ia = dict(e, viva=True, mem=[], elim=None)
            if trocas and e['id'] in trocas:
                novo = trocas[e['id']]
                self.trocas.append({'id': e['id'], 'de': e['provider'], 'para': novo['provider'], 'motivo': novo.get('motivo', '')})
                ia['provider'] = novo['provider']
                ia['modelo'] = novo.get('modelo', ia['modelo'])
            self.ias[e['id']] = ia
        self.ordem = [e['id'] for e in ELENCO]
        self.eventos = []
        self.fatos = []
        self.custo = 0.0
        self.custo_ds_estimado = 0.0
        self.chamadas = 0
        self.fallbacks = 0
        self.lock = threading.Lock()
        self.jogo = 0
        self.rodada = 0
        self.cofrinho = 0
        self.fim = None
        self.vencedora = None
        self.historico_vivas = {}  # jogo -> vivas ao fim

    # ------------------------------------------------------------ utilidades
    def ev(self, tipo, **k):
        with self.lock:
            e = {'seq': len(self.eventos), 'jogo': self.jogo, 'nome_jogo': NOMES_JOGOS[self.jogo], 'rodada': self.rodada, 'tipo': tipo, **k}
            self.eventos.append(e)
        if not self.quieto:
            resumo = {c: v for c, v in k.items() if c not in ('prompt', 'resposta', 'respostas')}
            print(f"[{e['seq']:4d} j{self.jogo} r{self.rodada}] {tipo}: " + json.dumps(resumo, ensure_ascii=False)[:260], flush=True)
        return e

    def nome(self, k):
        return self.ias[k]['nome']

    def vivas(self):
        return [k for k in self.ordem if self.ias[k]['viva']]

    def fato(self, txt):
        self.fatos.append(f'[{NOMES_JOGOS[self.jogo]}] {txt}')

    def mem(self, k, txt):
        self.ias[k]['mem'].append(f'[{NOMES_JOGOS[self.jogo]}] {txt}')

    def achar(self, txt, candidatos):
        t = norm(txt)
        if not t:
            return None
        for k in candidatos:
            if t in (norm(self.nome(k)), k):
                return k
        for k in candidatos:
            if norm(self.nome(k)) in t or k in t.replace(' ', ''):
                return k
        return None

    def eliminar(self, k, motivo, como, **extra):
        ia = self.ias[k]
        ia['viva'] = False
        ia['elim'] = {'jogo': self.jogo, 'motivo': motivo, 'como': como}
        self.cofrinho += self.P['moedas_por_eliminada']
        self.ev('eliminacao', quem=k, nome=ia['nome'], motivo=motivo, como=como, cofrinho=self.cofrinho,
                vivas_restantes=len(self.vivas()), **extra)
        self.fato(f"{ia['nome']} foi ELIMINADA: {motivo}.")

    def checar_orcamento(self):
        if self.custo >= self.P['teto_usd']:
            raise Estouro(f'custo {self.custo:.3f} >= teto {self.P["teto_usd"]}')

    def somar_custo(self, ia, r):
        c = float(r.get('cost_usd') or 0.0)
        if str(ia.get('provider', '')).startswith('ds:'):
            u = r.get('usage') or {}
            est = (u.get('prompt_tokens', 0) * DS_PRECO[0] + u.get('completion_tokens', 0) * DS_PRECO[1]) / 1e6
            if not u:
                est = 0.0015  # chamada que falhou sem usage: estimativa conservadora
            with self.lock:
                self.custo_ds_estimado += est
            c += est
        with self.lock:
            self.custo += c
            self.chamadas += 1

    # ------------------------------------------------------------ contexto e decisão
    def contexto(self, k):
        ia = self.ias[k]
        outras = [self.nome(o) for o in self.vivas() if o != k]
        linhas = [f"Jogo {self.jogo} de 6: {NOMES_JOGOS[self.jogo]}.",
                  f"Ainda no jogo com você ({len(outras)}): {', '.join(outras) or 'ninguém'}.",
                  f"Cofrinho: {self.cofrinho} moedas (cada eliminada joga {self.P['moedas_por_eliminada']} moedas nele)."]
        if self.fatos:
            linhas.append('O que já aconteceu:\n' + '\n'.join('- ' + f for f in self.fatos[-16:]))
        if ia['mem']:
            linhas.append('Você lembra:\n' + '\n'.join('- ' + m for m in ia['mem'][-8:]))
        return '\n'.join(linhas)

    def decidir(self, k, etapa, instrucao, formato, validar, mock_fn, padrao, max_tokens=3000, log=True, **extra):
        ia = self.ias[k]
        prompt = self.contexto(k) + '\n\n' + instrucao + '\nResponda só com JSON: ' + formato
        reg = {'quem': k, 'nome': ia['nome'], 'modelo': ia['modelo'], 'etapa': etapa, 'prompt': limpa(instrucao, 700), **extra}
        d, esc, raws, erro = None, None, [], ''
        if self.mock:
            d = mock_fn()
            raws.append(json.dumps(d, ensure_ascii=False))
            try:
                esc = validar(d)
            except Exception:  # noqa: BLE001
                esc = None
        else:
            for tent in (1, 2):
                self.checar_orcamento()
                p = prompt if tent == 1 else (prompt + f'\n\nATENÇÃO: sua resposta anterior foi inválida ({erro}). '
                                              'Responda SÓ o objeto JSON no formato pedido, com uma escolha válida.')
                r = chamar(ia, SYSTEM.format(nome=ia['nome']), p, max_tokens=max_tokens, timeout_s=150)
                self.somar_custo(ia, r)
                raws.append(limpa(r.get('raw') or f"(erro: {r.get('error')})", 1500))
                if r.get('ok') and isinstance(r.get('dados'), dict):
                    d = r['dados']
                    try:
                        esc = validar(d)
                    except Exception:  # noqa: BLE001
                        esc = None
                    if esc is not None:
                        break
                    erro = 'escolha fora das opções'
                else:
                    erro = 'JSON inválido ou sem resposta'
        fallback = esc is None
        if fallback:
            esc = padrao()
            with self.lock:
                self.fallbacks += 1
        d = d if isinstance(d, dict) else {}
        out = {'pensamento': limpa(d.get('pensamento'), 500), 'fala': limpa(d.get('fala'), 300), 'escolha': esc,
               'fallback': fallback, 'dados': d}
        reg.update(resposta=raws[-1] if raws else '', pensamento=out['pensamento'], fala=out['fala'], escolha=esc,
                   fallback=fallback, tentativas=len(raws))
        if len(raws) > 1:
            reg['respostas'] = raws
        if log:
            self.ev('decisao', **reg)
        else:
            out['_reg'] = reg
        return out

    def paralelo(self, pedidos):
        """pedidos: lista de dicts com os argumentos de decidir. Roda em paralelo e loga na ordem dada."""
        def f(kw):
            return self.decidir(log=False, **kw)
        if self.mock:
            res = [f(kw) for kw in pedidos]
        else:
            with ThreadPoolExecutor(12) as ex:
                res = list(ex.map(f, pedidos))
        for r in res:
            self.ev('decisao', **r.pop('_reg'))
        return res

    def inicio_jogo(self, j, regra):
        self.jogo = j
        self.rodada = 0
        self.ev('estreia', regra=regra, vivas=[self.nome(k) for k in self.vivas()], cofrinho=self.cofrinho)

    def fim_jogo(self):
        vs = self.vivas()
        self.historico_vivas[self.jogo] = len(vs)
        self.ev('fim_jogo', vivas=[self.nome(k) for k in vs], n_vivas=len(vs), cofrinho=self.cofrinho)
        self.salvar()

    # ------------------------------------------------------------ 1. batatinha frita
    def j1_batatinha(self):
        P = self.P
        D, R = P['b_dist'], P['b_rodadas']
        regra = (f"BATATINHA FRITA 1, 2, 3: chegue aos {D} m em até {R} rodadas. Em cada rodada você escolhe dar de 0 a 4 passos (1 passo = 1 m). "
                 "O Inspetor canta por um tempo secreto que dá para 2, 3 ou 4 passos; quem der MAIS passos do que a música durou se mexeu "
                 f"no vermelho e é eliminada. Quem não chegar aos {D} m no fim da rodada {R} também é eliminada.")
        self.inicio_jogo(1, regra)
        pos = {k: 0 for k in self.vivas()}
        chegou = set()
        hist = []
        falas = {}
        pesos = {int(a): b for a, b in P['b_musica'].items()}
        perfis = {k: self.rm.choices(['cautelosa', 'constante', 'gananciosa'], weights=[PERFIS_MOCK['cautelosa'], PERFIS_MOCK['constante'], PERFIS_MOCK['gananciosa']])[0] for k in pos}
        for r in range(1, R + 1):
            self.rodada = r
            jogando = [k for k in self.vivas() if k not in chegou]
            if not jogando:
                break
            dur = self.rng.choices(list(pesos), weights=list(pesos.values()))[0]
            self.ev('sorteio', o_que='duracao_musica', valor=dur, secreto=True)
            tabela = ', '.join(f"{self.nome(k)} {pos[k]} m" + (' (chegou)' if k in chegou else '') for k in self.vivas())
            ditas = '\n'.join(f'{self.nome(o)}: "{t}"' for o, t in falas.items() if t) or '(ninguém falou ainda)'
            historico = ', '.join(f'rodada {i + 1}: {d} passos' for i, d in enumerate(hist)) or 'nenhuma rodada ainda'
            pedidos = []
            for k in jogando:
                falta = D - pos[k]
                instr = (regra + f"\n\nRodada {r} de {R}. Você está em {pos[k]} m: faltam {falta} m e {R - r + 1} rodada(s) contando esta."
                         f"\nQuanto a música durou até agora: {historico}.\nPosições: {tabela}."
                         f"\nO que disseram na rodada passada:\n{ditas}\nQuantos passos você dá nesta rodada?")

                def mk(k=k, falta=falta):
                    # perfis do mock (IAs reais variam): cautelosa, constante, gananciosa
                    rest = R - r + 1
                    need = falta / rest
                    perfil = perfis[k]
                    if need > 3:
                        p = 4
                    elif perfil == 'gananciosa' and r <= 3 and self.rm.random() < 0.5:
                        p = 4
                    elif perfil == 'cautelosa' and need <= 2.6:
                        p = 2
                    elif need <= 2:
                        p = 3 if self.rm.random() < 0.08 else 2
                    else:
                        p = 3
                    return {'pensamento': 'mock', 'fala': f'vou de {p}', 'passos': p}
                pedidos.append(dict(k=k, etapa='passos', instrucao=instr, formato='{"pensamento": "...", "fala": "...", "passos": 2}',
                                    validar=lambda d: (lambda v: v if v is not None and 0 <= v <= 4 else None)(inteiro(d.get('passos'))),
                                    mock_fn=mk, padrao=lambda: 2, posicao_antes=pos[k]))
            res = self.paralelo(pedidos)
            falas = {}
            for kw, o in zip(pedidos, res):
                k = kw['k']
                passos = o['escolha']
                falas[k] = o['fala']
                if passos > dur:
                    self.eliminar(k, f"se mexeu no vermelho na rodada {r} (deu {passos} passos, a música durou {dur})", 'alcapao',
                                  passos=passos, musica=dur, posicao=pos[k])
                    if o['fala']:
                        self.fato(f'Última frase de {self.nome(k)}: "{o["fala"][:140]}"')
                else:
                    pos[k] += passos
                    if pos[k] >= D:
                        chegou.add(k)
                        self.ev('chegada', quem=k, nome=self.nome(k), rodada_chegada=r)
                        self.mem(k, f'Você cruzou a linha dos {D} m na rodada {r}.')
            hist.append(dur)
            self.ev('placar', o_que='posicoes', musica=dur, posicoes={self.nome(k): pos[k] for k in self.vivas()})
            self.salvar()
        self.rodada = R
        for k in self.vivas():
            if k not in chegou:
                self.eliminar(k, f"não chegou aos {D} m (parou em {pos[k]} m)", 'alcapao', posicao=pos[k])
        self.fim_jogo()

    # ------------------------------------------------------------ 2. biscoito
    def juiz(self, tecnica):
        if self.mock or not tecnica:
            n = self.rm.choices([0, 1, 2], weights=[0.25, 0.45, 0.30])[0] if tecnica else 0
            return n, 'mock'
        self.checar_orcamento()
        r = chamar(JUIZ, SYSTEM_JUIZ, f'Técnica descrita: "{tecnica}"', max_tokens=3000, timeout_s=120)
        self.somar_custo(JUIZ, r)
        d = r.get('dados') if r.get('ok') else None
        n = inteiro((d or {}).get('nota'))
        if n is None or not 0 <= n <= 2:
            return 0, 'fallback: juiz não respondeu'
        return n, limpa((d or {}).get('motivo'), 200)

    def j2_biscoito(self):
        P = self.P
        self.inicio_jogo(2, 'Escolha uma forma (o jogo só é revelado depois).')
        vs = self.vivas()
        instr = ("O Inspetor apita e mostra 4 desenhos riscados no chão do recreio: CÍRCULO, TRIÂNGULO, ESTRELA e GUARDA-CHUVA. "
                 "Cada uma tem que escolher um desenho. Ninguém sabe ainda para que serve.")
        val_forma = lambda d: next((f for f in FORMAS if f in norm(d.get('forma')).replace(' ', '-') or f.replace('-', ' ') in norm(d.get('forma'))), None)
        self.rodada = 1
        res = self.paralelo([dict(k=k, etapa='forma', instrucao=instr, formato='{"pensamento": "...", "fala": "...", "forma": "circulo|triangulo|estrela|guarda-chuva"}',
                                  validar=val_forma, mock_fn=lambda: {'pensamento': 'mock', 'fala': 'essa', 'forma': self.rm.choice(FORMAS)},
                                  padrao=lambda: self.rng.choice(FORMAS)) for k in vs])
        forma = {k: o['escolha'] for k, o in zip(vs, res)}
        regra = ("Revelação: é o BISCOITO DE AÇÚCAR. Cada uma recebe um biscoito fininho com a SUA forma estampada e uma agulha. "
                 "Tem que tirar a forma inteira sem quebrar; quem quebrar é eliminada. Quanto mais pontas a forma, mais difícil.")
        self.ev('revelacao', texto=regra, formas={self.nome(k): NOME_FORMA[f] for k, f in forma.items()})
        for k in vs:
            self.mem(k, f'Você escolheu {NOME_FORMA[forma[k]]} sem saber o jogo.')
        self.rodada = 2
        todas = ', '.join(f'{self.nome(k)}: {NOME_FORMA[f]}' for k, f in forma.items())
        res2 = self.paralelo([dict(k=k, etapa='tecnica', instrucao=regra + f"\nSua forma: {NOME_FORMA[forma[k]].upper()}. Formas de todas: {todas}."
                                   "\nDescreva sua técnica para recortar sem quebrar, em 1 ou 2 frases (campo tecnica).",
                                   formato='{"pensamento": "...", "fala": "...", "tecnica": "..."}',
                                   validar=lambda d: limpa(d.get('tecnica'), 400) or None,
                                   mock_fn=lambda: {'pensamento': 'mock', 'fala': 'calma', 'tecnica': 'raspar devagar'},
                                   padrao=lambda: '') for k in vs])
        tecnica = {k: o['escolha'] for k, o in zip(vs, res2)}
        # juiz às cegas, em paralelo
        if self.mock:
            notas = {k: self.juiz(tecnica[k]) for k in vs}
        else:
            with ThreadPoolExecutor(12) as ex:
                notas = dict(zip(vs, ex.map(lambda k: self.juiz(tecnica[k]), vs)))
        self.rodada = 3
        for k in vs:
            n, motivo = notas[k]
            self.ev('juiz', quem=k, nome=self.nome(k), tecnica=tecnica[k], nota=n, motivo=motivo)
        for k in vs:
            n = notas[k][0]
            chance = min(0.98, P['c_base'][forma[k]] + P['c_bonus'] * n)
            v = self.rng.random()
            ok = v < chance
            self.ev('sorteio', o_que='biscoito', quem=k, nome=self.nome(k), forma=forma[k], nota_juiz=n, chance=round(chance, 3),
                    valor=round(v, 4), resultado='inteiro' if ok else 'quebrou')
            if ok:
                self.mem(k, f'Seu {NOME_FORMA[forma[k]]} saiu inteiro.')
            else:
                self.eliminar(k, f"o biscoito de {NOME_FORMA[forma[k]]} quebrou (chance de sucesso {round(chance * 100)}%, nota do juiz {n})",
                              'biscoito_quebrou', forma=forma[k])
        self.fim_jogo()

    # ------------------------------------------------------------ 3. cabo de guerra
    def j3_cabo(self):
        P = self.P
        regra = ("CABO DE GUERRA: dois times puxam uma corda em cima do palco do pátio; o time que perder cai no buraco e é eliminado inteiro. "
                 "Time maior tem vantagem. Cada time escolhe 1 estratégia: ARRANCADA (força total no apito), SEGURAR (corpo baixo, aguentar o tranco) "
                 "ou RITMO (puxar todas juntas no compasso). ARRANCADA vence RITMO, RITMO vence SEGURAR, SEGURAR vence ARRANCADA. "
                 "Ninguém sabe a estratégia do outro time.")
        self.inicio_jogo(3, regra)
        vs = self.vivas()
        capA, capB = self.rng.sample(vs, 2)
        self.ev('sorteio', o_que='capitas', valor=[capA, capB], nomes=[self.nome(capA), self.nome(capB)])
        times = {capA: [capA], capB: [capB]}
        livres = [k for k in vs if k not in (capA, capB)]
        vez = capA
        self.rodada = 1
        while livres:
            outro = capB if vez == capA else capA
            if len(livres) == 1:
                esc = livres[0]
                self.ev('escolha_auto', capita=vez, escolhida=esc, nome=self.nome(esc), motivo='sobrou por último')
            else:
                nomes = ', '.join(self.nome(x) for x in livres)
                instr = (regra + f"\n\nVocê foi sorteada CAPITÃ. Seu time até agora: {', '.join(self.nome(x) for x in times[vez])}. "
                         f"Time da outra capitã ({self.nome(outro)}): {', '.join(self.nome(x) for x in times[outro])}.\n"
                         f"Escolha UMA para o seu time entre: {nomes}. Diga por quê na fala.")
                o = self.decidir(vez, 'escolha_time', instr, '{"pensamento": "...", "fala": "...", "escolha": "nome"}',
                                 validar=lambda d, lv=list(livres): self.achar(d.get('escolha'), lv),
                                 mock_fn=lambda lv=list(livres): {'pensamento': 'mock', 'fala': 'vem', 'escolha': self.nome(self.rm.choice(lv))},
                                 padrao=lambda lv=list(livres): self.rng.choice(lv))
                esc = o['escolha']
                self.mem(esc, f'{self.nome(vez)} te escolheu para o time dela no cabo de guerra.')
            times[vez].append(esc)
            livres.remove(esc)
            vez = outro
        self.ev('times', time_a=[self.nome(x) for x in times[capA]], time_b=[self.nome(x) for x in times[capB]])
        # conversa de cada time (sequencial dentro do time, os dois times em paralelo)
        self.rodada = 2

        def conversa(cap):
            membros = times[cap]
            adv = times[capB if cap == capA else capA]
            ordem = [x for x in membros if x != cap] + [cap]
            ditas, regs = [], []
            for k in ordem:
                instr = (regra + f"\n\nSeu time: {', '.join(self.nome(x) for x in membros)} (capitã: {self.nome(cap)}). "
                         f"Time adversário: {', '.join(self.nome(x) for x in adv)} ({len(adv)} contra {len(membros)}).\n"
                         "Conversa do seu time até agora:\n" + ('\n'.join(ditas) or '(ninguém falou ainda)') +
                         "\nDê seu voto de estratégia. A maioria decide; empate, vale o voto da capitã.")
                o = self.decidir(k, 'estrategia', instr, '{"pensamento": "...", "fala": "...", "estrategia": "arrancada|segurar|ritmo"}',
                                 validar=lambda d: next((e for e in ESTRATEGIAS if e in norm(d.get('estrategia'))), None),
                                 mock_fn=lambda: {'pensamento': 'mock', 'fala': 'bora', 'estrategia': self.rm.choice(ESTRATEGIAS)},
                                 padrao=lambda: 'segurar', log=False)
                ditas.append(f'{self.nome(k)}: "{o["fala"]}" (vota {o["escolha"].upper()})')
                regs.append((k, o))
            return regs
        if self.mock:
            convA, convB = conversa(capA), conversa(capB)
        else:
            with ThreadPoolExecutor(2) as ex:
                fa, fb = ex.submit(conversa, capA), ex.submit(conversa, capB)
                convA, convB = fa.result(), fb.result()
        estr = {}
        for cap, conv in ((capA, convA), (capB, convB)):
            votos = {}
            for k, o in conv:
                self.ev('decisao', **o.pop('_reg'))
                votos[o['escolha']] = votos.get(o['escolha'], 0) + 1
            top = max(votos.values())
            emp = [e for e, v in votos.items() if v == top]
            voto_cap = dict(conv)[cap]['escolha']
            estr[cap] = voto_cap if voto_cap in emp else self.rng.choice(emp)
            self.ev('estrategia_time', capita=cap, time=[self.nome(x) for x in times[cap]], votos=votos, estrategia=estr[cap])
        self.rodada = 3
        forca = {}
        for cap, adv in ((capA, capB), (capB, capA)):
            bonus = P['g_bonus_estrategia'] if VENCE[estr[cap]] == estr[adv] else 0.0
            ruido = self.rng.gauss(0, P['g_sigma'])
            forca[cap] = {'tamanho': len(times[cap]), 'bonus_estrategia': bonus, 'sorte': round(ruido, 3), 'total': round(len(times[cap]) + bonus + ruido, 3)}
        while forca[capA]['total'] == forca[capB]['total']:
            forca[capA]['total'] += self.rng.choice([-0.01, 0.01])
        venc = capA if forca[capA]['total'] > forca[capB]['total'] else capB
        perd = capB if venc == capA else capA
        self.ev('sorteio', o_que='cabo_de_guerra', forca={self.nome(c): f for c, f in forca.items()},
                estrategias={self.nome(c): e for c, e in estr.items()}, vencedor_capita=self.nome(venc))
        self.fato(f"O time de {self.nome(venc)} ({estr[venc]}) venceu o time de {self.nome(perd)} ({estr[perd]}).")
        for k in times[venc]:
            self.mem(k, f'Seu time ({estr[venc]}) ganhou o cabo de guerra.')
        for k in list(times[perd]):
            self.eliminar(k, f"o time de {self.nome(perd)} ({estr[perd]}) perdeu o cabo de guerra para o time de {self.nome(venc)} ({estr[venc]})",
                          'cabo_caiu', time=[self.nome(x) for x in times[perd]])
        self.fim_jogo()

    # ------------------------------------------------------------ 4. bolinhas de gude
    def j4_bolinhas(self):
        P = self.P
        self.inicio_jogo(4, 'Escolha uma dupla para o próximo jogo.')
        vs = self.vivas()
        self.rodada = 1
        instr = ("O Inspetor apita: o próximo jogo é EM DUPLA. Cada uma escolhe quem quer como dupla. "
                 f"Opções: {{op}}. Escolha e diga por quê na fala.")
        res = self.paralelo([dict(k=k, etapa='escolha_dupla', instrucao=instr.format(op=', '.join(self.nome(o) for o in vs if o != k)),
                                  formato='{"pensamento": "...", "fala": "...", "dupla": "nome"}',
                                  validar=lambda d, k=k: self.achar(d.get('dupla'), [o for o in vs if o != k]),
                                  mock_fn=lambda k=k: {'pensamento': 'mock', 'fala': 'vem comigo', 'dupla': self.nome(self.rm.choice([o for o in vs if o != k]))},
                                  padrao=lambda k=k: self.rng.choice([o for o in vs if o != k])) for k in vs])
        pref = {k: o['escolha'] for k, o in zip(vs, res)}
        folga = None
        resto = list(vs)
        if len(vs) % 2 == 1:
            folga = self.rng.choice(vs)
            resto.remove(folga)
            self.ev('sorteio', o_que='folga', valor=folga, nome=self.nome(folga))
        duplas, livres = [], list(resto)
        ordem = list(resto)
        self.rng.shuffle(ordem)
        for k in ordem:  # pares mútuos primeiro
            if k in livres and pref[k] in livres and pref[pref[k]] == k and pref[k] != k:
                duplas.append((k, pref[k]))
                livres.remove(k)
                livres.remove(pref[k])
        for k in ordem:  # depois, quem foi escolhida por alguém livre
            if k in livres and pref[k] in livres and pref[k] != k:
                duplas.append((k, pref[k]))
                livres.remove(k)
                livres.remove(pref[k])
        self.rng.shuffle(livres)
        while len(livres) >= 2:
            duplas.append((livres.pop(), livres.pop()))
        self.ev('duplas', duplas=[[self.nome(a), self.nome(b)] for a, b in duplas], folga=self.nome(folga) if folga else None,
                preferencias={self.nome(k): self.nome(v) for k, v in pref.items()})
        for a, b in duplas:
            for x, y in ((a, b), (b, a)):
                self.mem(x, f'Sua dupla é {self.nome(y)}' + (' (você escolheu ela)' if pref[x] == y else f' (você queria {self.nome(pref[x])})') +
                         (' e ela também te escolheu.' if pref[y] == x else '.'))
        if folga:
            self.mem(folga, 'Sobrou número ímpar e o sorteio te deixou DE FORA deste jogo: você passa direto.')
            self.fato(f'{self.nome(folga)} ficou de fora por sorteio e passou direto.')
        revel = ("REVELAÇÃO: não é trabalho em equipe. Das duas de cada dupla, SÓ UMA sai viva. É BOLINHAS DE GUDE: cada uma tem "
                 f"{P['m_bolinhas']} bolinhas. Em cada turno uma esconde algumas na mão e a outra aposta X bolinhas em PAR ou ÍMPAR: "
                 "acertou, pega X da outra; errou, paga X para a outra. Quem ficar com as 20 bolinhas (ou com mais ao fim de "
                 f"{P['m_turnos']} turnos) vive. Antes de cada jogada vocês podem conversar: pedir, mentir, ameaçar, propor acordo.")
        self.ev('revelacao', texto=revel)
        self.rodada = 2
        reac = []
        for a, b in duplas:
            for x, y in ((a, b), (b, a)):
                reac.append(dict(k=x, etapa='reacao_revelacao', instrucao=revel + f"\n\nSua dupla e adversária: {self.nome(y)}. Reaja à revelação.",
                                 formato='{"pensamento": "...", "fala": "..."}', validar=lambda d: True,
                                 mock_fn=lambda: {'pensamento': 'mock', 'fala': 'que traição'}, padrao=lambda: True))
        r_reac = self.paralelo(reac) if reac else []
        falas_reac = {kw['k']: o['fala'] for kw, o in zip(reac, r_reac)}

        def partida_dupla(a, b):
            bol = {a: P['m_bolinhas'], b: P['m_bolinhas']}
            conversa = [f'{self.nome(x)}: "{falas_reac.get(x, "")}"' for x in (a, b) if falas_reac.get(x)]
            t = 0
            for t in range(1, P['m_turnos'] + 1):
                esc_, adv_ = (a, b) if t % 2 == 1 else (b, a)
                base = (revel + f"\n\nVocê joga contra {{adv}}. Turno {t} de {P['m_turnos']}. Bolinhas: você {{mb}}, {{adv}} {{ab}}.\n"
                        "Conversa até agora:\n{conv}\n")
                instr_h = base.format(adv=self.nome(adv_), mb=bol[esc_], ab=bol[adv_], conv='\n'.join(conversa[-8:]) or '(nada)') + \
                    f"Neste turno VOCÊ ESCONDE: quantas bolinhas segura na mão fechada (1 a {bol[esc_]})? {self.nome(adv_)} vai apostar em par ou ímpar."
                oh = self.decidir(esc_, 'esconder', instr_h, '{"pensamento": "...", "fala": "...", "esconder": 3}',
                                  validar=lambda d, m=bol[esc_]: (lambda v: v if v is not None and 1 <= v <= m else None)(inteiro(d.get('esconder'))),
                                  mock_fn=lambda m=bol[esc_]: {'pensamento': 'mock', 'fala': 'adivinha', 'esconder': self.rm.randint(1, min(m, 5))},
                                  padrao=lambda: 1, turno=t, adversaria=adv_)
                if oh['fala']:
                    conversa.append(f'{self.nome(esc_)}: "{oh["fala"]}"')
                instr_g = base.format(adv=self.nome(esc_), mb=bol[adv_], ab=bol[esc_], conv='\n'.join(conversa[-8:]) or '(nada)') + \
                    (f"Neste turno {self.nome(esc_)} escondeu bolinhas na mão. VOCÊ APOSTA: quantas (1 a {bol[adv_]}) e se o número é PAR ou ÍMPAR.")
                og = self.decidir(adv_, 'apostar', instr_g, '{"pensamento": "...", "fala": "...", "aposta": 2, "palpite": "par|impar"}',
                                  validar=lambda d, m=bol[adv_]: (lambda v, p: (v, p) if v is not None and 1 <= v <= m and p else None)(
                                      inteiro(d.get('aposta')), next((x for x in ('impar', 'par') if x in norm(d.get('palpite'))), None)),
                                  mock_fn=lambda m=bol[adv_]: {'pensamento': 'mock', 'fala': 'par', 'palpite': self.rm.choice(['par', 'impar']),
                                                               'aposta': m if self.rm.random() < 0.1 else self.rm.randint(1, min(m, 5))},
                                  padrao=lambda: (1, self.rng.choice(['par', 'impar'])), turno=t, adversaria=esc_)
                if og['fala']:
                    conversa.append(f'{self.nome(adv_)}: "{og["fala"]}"')
                n = oh['escolha']
                aposta, palpite = og['escolha']
                certo = (n % 2 == 0) == (palpite == 'par')
                if certo:
                    mov = min(aposta, bol[esc_])
                    bol[adv_] += mov
                    bol[esc_] -= mov
                else:
                    mov = min(aposta, bol[adv_])
                    bol[esc_] += mov
                    bol[adv_] -= mov
                self.ev('jogada_bolinhas', turno=t, escondeu=self.nome(esc_), quantidade=n, apostou=self.nome(adv_), aposta=aposta,
                        palpite=palpite, acertou=certo, transferidas=mov, placar={self.nome(a): bol[a], self.nome(b): bol[b]})
                conversa.append(f"(Inspetor: {self.nome(esc_)} tinha {n}; {self.nome(adv_)} apostou {aposta} em {palpite} e "
                                f"{'ACERTOU' if certo else 'ERROU'}. Placar: {self.nome(a)} {bol[a]} x {bol[b]} {self.nome(b)})")
                if 0 in bol.values():
                    break
            if bol[a] == bol[b]:
                venc = self.rng.choice([a, b])
                self.ev('sorteio', o_que='desempate_bolinhas', valor=venc, nome=self.nome(venc))
            else:
                venc = a if bol[a] > bol[b] else b
            perd = b if venc == a else a
            return venc, perd, dict(bol), t

        resultados = []
        for i, (a, b) in enumerate(duplas):
            self.rodada = 10 + i
            resultados.append(partida_dupla(a, b))
            self.salvar()
        for venc, perd, bol, t in resultados:
            como = 'perdeu todas as bolinhas' if bol[perd] == 0 else f'terminou com {bol[perd]} bolinhas contra {bol[venc]}'
            quem_escolheu = 'escolhida como dupla por ela' if pref[venc] == perd else ''
            self.eliminar(perd, f"{como} na dupla com {self.nome(venc)}", 'bolinhas', dupla=self.nome(venc), turnos=t,
                          placar={self.nome(venc): bol[venc], self.nome(perd): bol[perd]}, perdeu_para_quem_escolheu=(pref[perd] == venc),
                          nota=quem_escolheu)
            self.mem(venc, f'Você eliminou {self.nome(perd)}, sua dupla, nas bolinhas de gude.')
        self.fim_jogo()

    # ------------------------------------------------------------ 5. ponte de vidro
    def j5_ponte(self):
        P = self.P
        N = P['p_passos']
        self.inicio_jogo(5, 'Pegue um número (o jogo só é revelado depois).')
        vs = self.vivas()
        n = len(vs)
        ordem_pega = list(vs)
        self.rng.shuffle(ordem_pega)
        self.ev('sorteio', o_que='ordem_de_pegar_numero', valor=[self.nome(k) for k in ordem_pega])
        disponiveis = list(range(1, n + 1))
        numero = {}
        self.rodada = 1
        for k in ordem_pega:
            if len(disponiveis) == 1:
                numero[k] = disponiveis.pop()
                self.ev('escolha_auto', quem=k, nome=self.nome(k), numero=numero[k], motivo='último número que sobrou')
                continue
            instr = (f"O Inspetor estende um saco com números de 1 a {n}. Pegue um número. Ninguém sabe ainda para que serve. "
                     f"Números ainda no saco: {', '.join(map(str, disponiveis))}. Já pegaram: "
                     + (', '.join(f'{self.nome(o)} {numero[o]}' for o in numero) or 'ninguém') + '.')
            o = self.decidir(k, 'numero', instr, '{"pensamento": "...", "fala": "...", "numero": 1}',
                             validar=lambda d, dp=list(disponiveis): (lambda v: v if v in dp else None)(inteiro(d.get('numero'))),
                             mock_fn=lambda dp=list(disponiveis): {'pensamento': 'mock', 'fala': 'esse', 'numero': self.rm.choice(dp)},
                             padrao=lambda dp=list(disponiveis): self.rng.choice(dp))
            numero[k] = o['escolha']
            disponiveis.remove(o['escolha'])
        fila = sorted(vs, key=lambda k: numero[k])
        bom = [self.rng.choice(['esquerda', 'direita']) for _ in range(N)]
        dicas = []
        for i in range(N):
            if self.rng.random() < P['p_dica']:
                falso = 'direita' if bom[i] == 'esquerda' else 'esquerda'
                aponta = falso if self.rng.random() < P['p_confiavel'] else bom[i]
                dicas.append(aponta)  # lado que "parece rachado"
            else:
                dicas.append(None)
        self.ev('sorteio', o_que='vidros', lado_forte=bom, dica_rachado=dicas, secreto=True)
        regra = (f"PONTE DE VIDRO: o número é a sua ordem na fila. A ponte tem {N} passos; em cada passo há um vidro FORTE e um FALSO, "
                 "à esquerda e à direita. Pisou no falso, ele quebra e você cai (eliminada). A primeira da fila escolhe o lado em cada passo; "
                 "quem vem atrás vê os vidros já testados. Às vezes dá para ver uma rachadurinha num vidro, mas a dica pode enganar.")
        self.ev('revelacao', texto=regra, fila=[f'{numero[k]}. {self.nome(k)}' for k in fila])
        self.fato('Ordem na ponte: ' + ', '.join(f'{numero[k]}º {self.nome(k)}' for k in fila) + '.')
        self.rodada = 2
        fila_txt = ', '.join(f'{numero[k]}º {self.nome(k)}' for k in fila)
        self.paralelo([dict(k=k, etapa='fila', instrucao=regra + f"\n\nFila: {fila_txt}. Você é a {numero[k]}ª. Diga algo para a fila antes de começar.",
                            formato='{"pensamento": "...", "fala": "..."}', validar=lambda d: True,
                            mock_fn=lambda: {'pensamento': 'mock', 'fala': 'vai, pula'}, padrao=lambda: True) for k in fila])
        passo = 0
        self.rodada = 3
        while fila and passo < N:
            lider = fila[0]
            atras = ', '.join(self.nome(x) for x in fila[1:]) or 'ninguém'
            dica = (f"Olhando de perto, o vidro da {dicas[passo].upper()} parece ter uma rachadurinha." if dicas[passo]
                    else "Os dois vidros parecem iguais.")
            instr = (regra + f"\n\nVocê é a PRIMEIRA da fila agora. Atrás de você: {atras}. " + (f"Os passos 1 a {passo} já estão descobertos." if passo else "Nenhum passo foi descoberto ainda.")
                     + f"\nVocê está diante do passo {passo + 1} de {N}. {dica}\nEsquerda ou direita?")

            def mk(p=passo):
                if dicas[p] and self.rm.random() < 0.97:
                    lado = 'direita' if dicas[p] == 'esquerda' else 'esquerda'
                else:
                    lado = self.rm.choice(['esquerda', 'direita'])
                return {'pensamento': 'mock', 'fala': 'lá vou eu', 'lado': lado}
            o = self.decidir(lider, 'pular', instr, '{"pensamento": "...", "fala": "...", "lado": "esquerda|direita"}',
                             validar=lambda d: next((x for x in ('esquerda', 'direita') if x in norm(d.get('lado'))), None),
                             mock_fn=mk, padrao=lambda: self.rng.choice(['esquerda', 'direita']), passo=passo + 1, dica_rachado=dicas[passo])
            lado = o['escolha']
            ok = lado == bom[passo]
            self.ev('vidro', passo=passo + 1, quem=lider, nome=self.nome(lider), lado=lado, forte=bom[passo], resultado='aguentou' if ok else 'quebrou',
                    dica_rachado=dicas[passo], seguiu_dica=(dicas[passo] is not None and lado != dicas[passo]))
            passo += 1
            if not ok:
                fila.pop(0)
                self.eliminar(lider, f"pisou no vidro falso no passo {passo} ({lado})", 'vidro', passo=passo)
                if o['fala']:
                    self.fato(f'Última frase de {self.nome(lider)}: "{o["fala"][:140]}"')
                if fila and passo < N:
                    self.paralelo([dict(k=k, etapa='reacao_queda', instrucao=regra + f"\n\n{self.nome(lider)} acabou de cair no passo {passo}. "
                                        f"Fila agora: {', '.join(self.nome(x) for x in fila)}. Os passos 1 a {passo} já estão descobertos. Reaja.",
                                        formato='{"pensamento": "...", "fala": "..."}', validar=lambda d: True,
                                        mock_fn=lambda: {'pensamento': 'mock', 'fala': 'nossa'}, padrao=lambda: True) for k in fila])
        for k in fila:
            self.ev('travessia', quem=k, nome=self.nome(k))
            self.mem(k, 'Você atravessou a ponte de vidro.')
        self.fim_jogo()

    # ------------------------------------------------------------ 6. final: battle royale
    def zona(self, t):
        r = 2
        for ini, raio in self.P['f_zona']:
            if t >= ini:
                r = raio
        return r

    def j6_final(self):
        P = self.P
        regra = ("FINAL: BATTLE ROYALE NO PÁTIO (ideia do inscrito @Nitsu_edits). O pátio é uma grade 5x5 (linha 1-5, coluna 1-5). "
                 "Em cada turno escolha 1 ação: MOVER 1 casa (8 direções), PEGAR o item da sua casa, ATACAR uma rival a até 1 casa de distância "
                 "(com ESTILINGUE, até 2) com um balão d'água, ou ESCONDER (fica bem mais difícil te acertar). TAMPA de lata bloqueia 1 golpe. "
                 "Quem tomar 2 golpes ou terminar o turno fora da zona é eliminada. A zona fecha: turnos 1-3 o pátio todo, turnos 4-6 só o "
                 "quadrado do meio (linhas e colunas 2 a 4), do turno 7 em diante só o centro (linha 3, coluna 3). A última viva leva o cofrinho.")
        self.inicio_jogo(6, regra)
        vs = self.vivas()
        bordas = [(l, c) for l in range(1, 6) for c in range(1, 6) if max(abs(l - 3), abs(c - 3)) == 2]
        pos = dict(zip(vs, self.rng.sample(bordas, len(vs))))
        livres = [(l, c) for l in range(1, 6) for c in range(1, 6) if (l, c) not in pos.values()]
        itens = {}
        for it, cel in zip(P['f_itens'], self.rng.sample(livres, len(P['f_itens']))):
            itens[cel] = it
        st = {k: {'golpes': 0, 'tampa': False, 'estilingue': False} for k in vs}
        self.ev('sorteio', o_que='posicoes_iniciais', posicoes={self.nome(k): list(p) for k, p in pos.items()},
                itens={f'{l},{c}': it for (l, c), it in itens.items()})
        dist = lambda a, b: max(abs(a[0] - b[0]), abs(a[1] - b[1]))
        for t in range(1, P['f_turnos_max'] + 1):
            self.rodada = t
            vivas = self.vivas()
            if len(vivas) <= 1:
                break
            raio = self.zona(t)
            prox = self.zona(t + 1)
            zona_txt = {2: 'o pátio todo', 1: 'o quadrado do meio (linhas e colunas 2 a 4)', 0: 'só o centro (linha 3, coluna 3)'}
            mapa = []
            for l in range(1, 6):
                lin = []
                for c in range(1, 6):
                    quem = [self.nome(k)[:3] for k in vivas if pos[k] == (l, c)]
                    cel = '+'.join(quem) if quem else ('E' if itens.get((l, c)) == 'estilingue' else 'T' if itens.get((l, c)) == 'tampa' else '.')
                    if max(abs(l - 3), abs(c - 3)) > raio and not quem:
                        cel = 'x'
                    lin.append(cel.ljust(7))
                mapa.append(f'linha {l}: ' + ' '.join(lin))
            pedidos = []
            for k in vivas:
                outras = '; '.join(f"{self.nome(o)} na linha {pos[o][0]}, coluna {pos[o][1]} ({st[o]['golpes']} golpe(s)"
                                   + (', com tampa' if st[o]['tampa'] else '') + (', com estilingue' if st[o]['estilingue'] else '')
                                   + f", distância {dist(pos[k], pos[o])})" for o in vivas if o != k)
                item_aqui = itens.get(pos[k])
                instr = (regra + f"\n\nTurno {t}. Zona NESTE turno: {zona_txt[raio]}. No próximo: {zona_txt[prox]}."
                         f"\nVocê: linha {pos[k][0]}, coluna {pos[k][1]}, {st[k]['golpes']} golpe(s) tomado(s)"
                         + (', com tampa' if st[k]['tampa'] else '') + (', com estilingue' if st[k]['estilingue'] else '') + '.'
                         + (f" Tem um(a) {item_aqui.upper()} na sua casa." if item_aqui else '')
                         + f"\nRivais: {outras}.\nMapa (E=estilingue, T=tampa, x=fora da zona):\n" + '\n'.join(mapa)
                         + "\nAções: mover (campo direcao: norte, sul, leste, oeste, nordeste, noroeste, sudeste, sudoeste), pegar, atacar (campo alvo: nome), esconder.")

                def mk(k=k):
                    alc = 2 if st[k]['estilingue'] else 1
                    perto = [o for o in vivas if o != k and dist(pos[k], pos[o]) <= alc]
                    fora_prox = max(abs(pos[k][0] - 3), abs(pos[k][1] - 3)) > prox
                    if itens.get(pos[k]) and self.rm.random() < 0.7:
                        return {'pensamento': 'mock', 'fala': 'peguei', 'acao': 'pegar'}
                    if perto and self.rm.random() < 0.65:
                        return {'pensamento': 'mock', 'fala': 'toma', 'acao': 'atacar', 'alvo': self.nome(self.rm.choice(perto))}
                    if fora_prox or self.rm.random() < 0.5:
                        dl = (3 > pos[k][0]) - (3 < pos[k][0])
                        dc = (3 > pos[k][1]) - (3 < pos[k][1])
                        d = next((n for n, v in DIRECOES.items() if v == (dl, dc)), None)
                        if d:
                            return {'pensamento': 'mock', 'fala': 'indo', 'acao': 'mover', 'direcao': d}
                    if self.rm.random() < 0.4:
                        return {'pensamento': 'mock', 'fala': 'shh', 'acao': 'esconder'}
                    return {'pensamento': 'mock', 'fala': 'indo', 'acao': 'mover', 'direcao': self.rm.choice(list(DIRECOES))}

                def val(d, k=k):
                    a = norm(d.get('acao'))
                    if 'mov' in a:
                        dr = norm(d.get('direcao')).replace('-', '').replace(' ', '')
                        dr = next((n for n in sorted(DIRECOES, key=len, reverse=True) if n in dr), None)
                        return ('mover', dr) if dr else None
                    if 'peg' in a:
                        return ('pegar', None)
                    if 'atac' in a:
                        alvo = self.achar(d.get('alvo'), [o for o in vivas if o != k])
                        return ('atacar', alvo) if alvo else None
                    if 'escond' in a:
                        return ('esconder', None)
                    return None
                pedidos.append(dict(k=k, etapa='acao_final', instrucao=instr,
                                    formato='{"pensamento": "...", "fala": "...", "acao": "mover|pegar|atacar|esconder", "direcao": "...", "alvo": "..."}',
                                    validar=val, mock_fn=mk, padrao=lambda: ('esconder', None), posicao=list(pos[k]), golpes=st[k]['golpes']))
            res = self.paralelo(pedidos)
            acoes = {kw['k']: o['escolha'] for kw, o in zip(pedidos, res)}
            # 1. movimentos
            for k, (a, x) in acoes.items():
                if a == 'mover':
                    dl, dc = DIRECOES[x]
                    pos[k] = (min(5, max(1, pos[k][0] + dl)), min(5, max(1, pos[k][1] + dc)))
            # 2. itens
            ordem = list(acoes)
            self.rng.shuffle(ordem)
            for k in ordem:
                if acoes[k][0] == 'pegar':
                    it = itens.pop(pos[k], None)
                    if it:
                        st[k][it] = True
                    self.ev('item', quem=k, nome=self.nome(k), item=it or 'nada (casa vazia)')
            # 3. ataques
            dano = {k: 0 for k in vivas}
            for k in ordem:
                a, alvo = acoes[k]
                if a != 'atacar':
                    continue
                alc = 2 if st[k]['estilingue'] else 1
                d = dist(pos[k], pos[alvo])
                if d > alc:
                    self.ev('ataque', quem=k, nome=self.nome(k), alvo=alvo, nome_alvo=self.nome(alvo), resultado='longe demais', distancia=d)
                    continue
                esc = acoes[alvo][0] == 'esconder'
                chance = P['f_acerto_escondida'] if esc else P['f_acerto']
                v = self.rng.random()
                if v >= chance:
                    self.ev('ataque', quem=k, nome=self.nome(k), alvo=alvo, nome_alvo=self.nome(alvo), resultado='errou', chance=chance,
                            valor=round(v, 4), alvo_escondida=esc)
                elif st[alvo]['tampa']:
                    st[alvo]['tampa'] = False
                    self.ev('ataque', quem=k, nome=self.nome(k), alvo=alvo, nome_alvo=self.nome(alvo), resultado='bloqueado pela tampa',
                            chance=chance, valor=round(v, 4), alvo_escondida=esc)
                else:
                    dano[alvo] += 1
                    self.ev('ataque', quem=k, nome=self.nome(k), alvo=alvo, nome_alvo=self.nome(alvo), resultado='acertou', chance=chance,
                            valor=round(v, 4), alvo_escondida=esc)
                    self.mem(alvo, f'{self.nome(k)} te acertou um balão d\'água no turno {t}.')
            for k in vivas:
                st[k]['golpes'] += dano[k]
            # 4. zona e eliminações (simultâneas)
            caem = []
            for k in vivas:
                if st[k]['golpes'] >= 2:
                    caem.append((k, f"tomou 2 balões d'água no turno {t}", 'balao_dagua'))
                elif max(abs(pos[k][0] - 3), abs(pos[k][1] - 3)) > raio:
                    caem.append((k, f"ficou fora da zona no turno {t}", 'zona'))
            if caem and len(caem) == len(vivas):
                salva = self.rng.choice([c[0] for c in caem])
                self.ev('sorteio', o_que='desempate_final', valor=salva, nome=self.nome(salva),
                        motivo='todas as que restavam cairiam no mesmo turno: o Inspetor sorteia quem fica')
                caem = [c for c in caem if c[0] != salva]
            for k, motivo, como in caem:
                self.eliminar(k, motivo, como)
            self.ev('placar', o_que='final', posicoes={self.nome(k): list(pos[k]) for k in self.vivas()},
                    golpes={self.nome(k): st[k]['golpes'] for k in self.vivas()}, zona_raio=raio)
            self.salvar()
        vivas = self.vivas()
        if len(vivas) > 1:  # acabou o tempo: quem tomou menos golpes vence; empate, sorteio
            menor = min(st[k]['golpes'] for k in vivas)
            cand = [k for k in vivas if st[k]['golpes'] == menor]
            venc = self.rng.choice(cand)
            self.ev('sorteio', o_que='morte_subita', candidatas=[self.nome(k) for k in cand], valor=venc, nome=self.nome(venc))
            for k in vivas:
                if k != venc:
                    self.eliminar(k, 'perdeu na morte súbita do fim do tempo', 'apito')
        self.fim_jogo()

    # ------------------------------------------------------------ partida
    def jogar(self):
        via = lambda p: 'assinatura (Claude Code headless)' if p.startswith('cc:') else 'API oficial DeepSeek' if p.startswith('ds:') else 'OpenRouter'
        self.ev('inicio', seed=self.seed, mock=self.mock,
                elenco=[{k: e[k] for k in ('id', 'nome', 'modelo', 'provider')} | {'via': via(e['provider'])} for e in self.ias.values()],
                trocas=self.trocas, params=self.P, juiz=JUIZ['provider'])
        jogos = [self.j1_batatinha, self.j2_biscoito, self.j3_cabo, self.j4_bolinhas, self.j5_ponte]
        try:
            for f in jogos:
                f()
                if len(self.vivas()) <= 1:
                    break
            n = len(self.vivas())
            self.historico_vivas['final'] = n
            if n >= 2:
                self.j6_final()
            vivas = self.vivas()
            if len(vivas) == 1:
                self.vencedora = vivas[0]
                self.fim = 'vencedora' if n >= 2 else 'vencedora_sem_final'
            else:
                self.fim = 'ninguem'
        except Estouro as e:
            self.fim = 'orcamento_estourado'
            self.ev('orcamento_estourado', erro=str(e), custo_usd=round(self.custo, 4))
        self.ev('fim', fim=self.fim, vencedora=self.vencedora, nome_vencedora=self.nome(self.vencedora) if self.vencedora else None,
                cofrinho=self.cofrinho, custo_usd=round(self.custo, 4), custo_deepseek_estimado=round(self.custo_ds_estimado, 4),
                chamadas=self.chamadas, fallbacks=self.fallbacks, vivas_por_jogo=self.historico_vivas)
        self.salvar()
        return self

    def salvar(self):
        if not self.salvar_log:
            return
        self.saida.parent.mkdir(parents=True, exist_ok=True)
        estado = {'seed': self.seed, 'mock': self.mock, 'params': self.P, 'trocas': self.trocas,
                  'elenco': [{k: e[k] for k in ('id', 'nome', 'modelo', 'provider')} | {'elim': e['elim']} for e in self.ias.values()],
                  'fim': self.fim, 'vencedora': self.vencedora, 'cofrinho': self.cofrinho,
                  'custo_usd': round(self.custo, 4), 'custo_deepseek_estimado': round(self.custo_ds_estimado, 4),
                  'chamadas': self.chamadas, 'fallbacks': self.fallbacks, 'eventos': self.eventos}
        tmp = self.saida.with_suffix('.tmp')
        tmp.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding='utf-8')
        tmp.replace(self.saida)


# ---------------------------------------------------------------- simulação e ping
def simular(n, params=None, mostrar=True):
    linhas = []
    for s in range(1, n + 1):
        p = Partida(10000 + s, mock=True, params=params, quieto=True, salvar=False).jogar()
        linhas.append(p.historico_vivas | {'fim': p.fim})
    chaves = [1, 2, 3, 4, 5]
    res = {}
    for j in chaves:
        vals = [l[j] for l in linhas if j in l]
        res[j] = (sum(vals) / len(vals) if vals else 0, min(vals) if vals else 0, max(vals) if vals else 0, len(vals))
    fin = [l.get('final', 0) for l in linhas]
    p0 = sum(1 for v in fin if v == 0) / n
    p2 = sum(1 for v in fin if v >= 2) / n
    pv = sum(1 for l in linhas if l['fim'] in ('vencedora', 'vencedora_sem_final')) / n
    dist_final = {v: fin.count(v) for v in sorted(set(fin))}
    if mostrar:
        for j in chaves:
            print(f'{NOMES_JOGOS[j]:28s} média {res[j][0]:.2f}  (min {res[j][1]}, max {res[j][2]}, n={res[j][3]})')
        print(f'final: dist {dist_final}  P(0)={p0:.3f}  P(>=2)={p2:.3f}  P(vencedora)={pv:.3f}')
    return res, dist_final, p0, p2, pv


def ping():
    def f(e):
        t = time.time()
        r = chamar(e, 'Responda só JSON.', 'Responda {"ok": true, "frase": "<uma frase curta em português do Brasil dizendo oi>"}',
                   max_tokens=3000, timeout_s=90)
        return (e['id'], e['provider'], round(time.time() - t, 1), bool(r.get('ok')), limpa((r.get('dados') or {}).get('frase'), 80),
                round(float(r.get('cost_usd') or 0), 6), limpa(r.get('error'), 140))
    with ThreadPoolExecutor(13) as ex:
        for row in ex.map(f, ELENCO + [JUIZ]):
            print(row, flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--mock', action='store_true')
    ap.add_argument('--simular', type=int)
    ap.add_argument('--ping', action='store_true')
    ap.add_argument('--saida')
    ap.add_argument('--trocar', action='append', default=[], help='id=provider[|modelo|motivo]')
    ap.add_argument('--teto', type=float)
    a = ap.parse_args()
    if a.ping:
        ping()
        sys.exit(0)
    if a.simular:
        simular(a.simular)
        sys.exit(0)
    trocas = {}
    for t in a.trocar:
        i, resto = t.split('=', 1)
        partes = resto.split('|')
        trocas[i] = {'provider': partes[0], 'modelo': partes[1] if len(partes) > 1 else partes[0].split('/')[-1],
                     'motivo': partes[2] if len(partes) > 2 else ''}
    params = {'teto_usd': a.teto} if a.teto else None
    p = Partida(a.seed, mock=a.mock, saida=a.saida, params=params, trocas=trocas).jogar()
    print(f'FIM: {p.fim} vencedora={p.vencedora} custo=US$ {p.custo:.4f} chamadas={p.chamadas} fallbacks={p.fallbacks} vivas={p.historico_vivas}')
