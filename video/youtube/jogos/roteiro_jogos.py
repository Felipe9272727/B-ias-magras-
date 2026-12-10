# OS JOGOS DA INFÂNCIA — roteiro no formato do ESQUEMA (video/youtube/jogos/ESQUEMA.md).
# O TEXTO vem de gerar_storyboard.py (fonte única: narração, citações com seq, selos, memes, contadores, sons);
# este arquivo só converte para itens da montagem e põe o ESTADO de cada visual, tirado de jogos/logs/partida_oficial.json.
# Rodar sozinho imprime um resumo: python3 video/youtube/jogos/roteiro_jogos.py
import json
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parents[2]
LOG = json.loads((REPO / 'jogos' / 'logs' / 'partida_oficial.json').read_text(encoding='utf-8'))
EV = {e['seq']: e for e in LOG['eventos']}
TITULO = 'OS JOGOS DA INFÂNCIA'

# ---------------------------------------------------------------- storyboard (só a parte dos dados; sem gerar o .md)
_src = (AQUI / 'gerar_storyboard.py').read_text(encoding='utf-8')
_src = _src[:_src.index('# ================================================================== CONFERÊNCIA')]
_ns = {}
exec(compile(_src, 'gerar_storyboard.py', 'exec'), _ns)  # noqa: S102 (arquivo do próprio repo)
BLOCOS = _ns['B']

ID = {m['nome']: m['id'] for m in LOG['elenco']}
TODAS = [m['id'] for m in LOG['elenco']]

# ---------------------------------------------------------------- texto para a VOZ (a tela mostra o original)
UN = ['zero', 'um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez', 'onze', 'doze', 'treze', 'catorze',
      'quinze', 'dezesseis', 'dezessete', 'dezoito', 'dezenove']
DZ = ['', '', 'vinte', 'trinta', 'quarenta', 'cinquenta', 'sessenta', 'setenta', 'oitenta', 'noventa']
CT = ['', 'cento', 'duzentos', 'trezentos', 'quatrocentos', 'quinhentos', 'seiscentos', 'setecentos', 'oitocentos', 'novecentos']
FEM = re.compile(r'^(bolinhas?|rodadas?|casas?|vez|vezes|mãos?|placas?|horas?|moedas?|vidas?|chances?|duplas?|jogadas?|apostas?|pessoas?|IAs?)\b', re.I)


def extenso(n, fem=False):
    if n < 20:
        w = UN[n]
        if fem and n == 1:
            return 'uma'
        if fem and n == 2:
            return 'duas'
        return w
    if n < 100:
        d, u = divmod(n, 10)
        return DZ[d] + ('' if not u else ' e ' + extenso(u, fem))
    if n == 100:
        return 'cem'
    if n < 1000:
        c, r = divmod(n, 100)
        return CT[c] + ('' if not r else ' e ' + extenso(r, fem))
    m, r = divmod(n, 1000)
    pre = 'mil' if m == 1 else extenso(m) + ' mil'
    return pre + ('' if not r else (' e ' if r < 100 or r % 100 == 0 else ' ') + extenso(r, fem))


# nomes que o ElevenLabs lê errado (conferido no Scribe; ver build_timeline_jogos.py --scribe)
NOMES_VOZ = {}
ACENTOS = {r'\bimpar\b': 'ímpar', r'\bImpar\b': 'Ímpar'}
# o storyboard conta "dez dias" de pedido; o valor conferido no comentário é DIA 8 (o contador já diz isso)
TROCA_NARRACAO = {'tá há dez dias pedindo': 'tá há oito dias pedindo', 'depois de dez dias de pedido': 'depois de oito dias de pedido'}


def para_voz(t, narracao=False):
    t = t.strip().strip('“”"').strip()
    if not narracao:  # citação cortada com "...": o corte não vira pausa estranha na voz
        t = re.sub(r'^\.\.\.\s*', '', t)
        t = re.sub(r'\s*\.\.\.$', '.', t)
        t = re.sub(r'\s*\.\.\.\s*(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ])', '. ', t)
        t = re.sub(r'\s*\.\.\.\s*', ', ', t)
    for a, b in TROCA_NARRACAO.items():
        t = t.replace(a, b)
    for a, b in ACENTOS.items():
        t = re.sub(a, b, t)

    def num(m):
        n = int(m.group(1).replace('.', ''))
        resto = t[m.end():].lstrip()
        if resto.startswith('m ') or resto.startswith('m,') or resto.startswith('m.') or resto == 'm':
            return extenso(n) + ' metros' + ('' if not resto.startswith('m') else '')
        return extenso(n, bool(FEM.match(resto)))
    t = re.sub(r'(?<![A-Za-z])(\d{1,3}(?:\.\d{3})*|\d+)(?![A-Za-z\d])', num, t)
    t = re.sub(r'metros m\b', 'metros', t)
    for a, b in NOMES_VOZ.items():
        t = t.replace(a, b)
    return t


def tela(t):
    return t.strip().strip('“”').strip()


# ---------------------------------------------------------------- estado dos visuais (do log)
def posicoes(rodada):
    """posições na pista (metros, nomes do log) DEPOIS da rodada; 0 = largada."""
    if rodada <= 0:
        return {m['nome']: 0 for m in LOG['elenco']}
    for e in LOG['eventos']:
        if e['jogo'] == 1 and e['tipo'] == 'placar' and e['rodada'] == rodada:
            return dict(e['posicoes'])
    raise KeyError(rodada)


ELIM1 = ['sonnet', 'glm', 'deepseek']
R4_ANTES_DO_ALCAPAO = dict(posicoes(4), Sonnet=9, GLM=10, DeepSeek=9)  # deram 3 passos a partir de 6/7/6 (seq 57-59)


def bat(antes, depois, rodada, **k):
    v = dict(tipo='batatinha', pista=15, rodadas=7, rodada=rodada, posicoes=depois, eliminadas=k.pop('eliminadas', []))
    if antes is not None:
        v['antes'] = antes
    v.update(k)
    return v


def gude(par, antes, depois, esconde=None, escondidas=None, palpite=None, aposta=None, fora=None, enquadre=None):
    v = dict(tipo='gude', par=par, antes=antes, bolinhas=depois)
    if enquadre:
        v['enquadre'] = enquadre
    if esconde:
        v.update(esconde=esconde, escondidas=escondidas, palpite=palpite, aposta=aposta)
    if fora:
        v['fora'] = fora
    return v


def close(atores, cenario='patio', **k):
    return dict(tipo='close', cenario=cenario, atores=[a if isinstance(a, dict) else {'id': a} for a in atores], **k)


LADO = {'direita': 'dir', 'esquerda': 'esq'}
FORTE = next(e for e in LOG['eventos'] if e['tipo'] == 'sorteio' and e.get('o_que') == 'vidros')['lado_forte']
PLACAS_TESTADAS = [['intacta', 'segura'] if l == 'direita' else ['segura', 'intacta'] for l in FORTE]
PLACAS_NOVAS = [['intacta', 'intacta'] for _ in FORTE]
FILA = ['inkling', 'minimax', 'luna']

ITENS0 = {'4,5': 'estilingue', '2,2': 'tampa', '5,1': 'estilingue', '1,5': 'tampa'}


def itens_sem(*casas):
    return {k: v for k, v in ITENS0.items() if k not in casas}


def placar_final(turno):
    for e in LOG['eventos']:
        if e['jogo'] == 6 and e['tipo'] == 'placar' and e['rodada'] == turno:
            return e
    raise KeyError(turno)


def final(turno_pos, turno, zona, ataques=(), itens=None, golpes=None, escondidas=(), mortas=()):
    p = placar_final(turno_pos)
    return dict(tipo='final', turno=turno, zona=zona, posicoes=p['posicoes'], golpes=golpes if golpes is not None else p['golpes'],
                itens=itens if itens is not None else ITENS0, ataques=list(ataques), escondidas=list(escondidas), mortas=list(mortas))


def at(de, alvo, res):
    return {'de': de, 'alvo': alvo, 'resultado': res}


TECNICA_GEMMA = EV[121]['escolha']
MOTIVO = {e['quem']: e['motivo'] for e in LOG['eventos'] if e['tipo'] == 'eliminacao'}
MOTIVO_CURTO = {
    'sonnet': 'deu 3 passos, a música durou 2', 'glm': 'deu 3 passos, a música durou 2', 'deepseek': 'deu 3 passos, a música durou 2',
    'gemma': 'o time dela perdeu o cabo de guerra', 'ember': 'o time dela perdeu o cabo de guerra', 'haiku': 'o time dela perdeu o cabo de guerra',
    'qwen': 'o time dela perdeu o cabo de guerra', 'mimo': 'perdeu todas as bolinhas (0 x 20)', 'hy4flash': 'terminou com 1 bolinha contra 19',
    'inkling': 'ficou fora da zona no turno 7', 'luna': "tomou 2 balões d'água no turno 8",
}


def EL(ia):
    return ['elimina', ia, MOTIVO_CURTO[ia]]


REVELA = [['efeito', 'revela'], ['p', 1.5]]  # a mão aberta fica 1,5 s à vista antes do número grande

# duração da música em cada rodada da batatinha (sorteio secreto do log)
MUSICA = {e['rodada']: e['valor'] for e in LOG['eventos'] if e['jogo'] == 1 and e['tipo'] == 'sorteio' and e.get('o_que') == 'duracao_musica'}


def corta(ia, seq, trecho, fim=''):
    """citação encurtada: o trecho tem que existir LITERALMENTE no pensamento/fala do log (seq)."""
    e = EV[seq]
    tipo = 'pensa' if trecho in (e.get('pensamento') or '') else 'fala'
    assert trecho in (e.get('pensamento') or '') + (e.get('fala') or ''), (seq, trecho)
    inicio = '' if (e.get('pensamento') or e.get('fala') or '').startswith(trecho) else '...'
    t = inicio + trecho + fim
    return [tipo, ia, t, para_voz(t), seq]


def _tabela_gude():
    j = {e['turno']: e for e in LOG['eventos'] if e['tipo'] == 'jogada_bolinhas' and e['rodada'] == 10}
    # o que cada uma ANUNCIOU antes de esconder (falas do log: seq 186, 189, 192, 195, 198, 201, 204)
    disse = {2: '4', 3: '4', 4: '3', 5: '1', 6: 'PAR', 7: '15', 8: '2'}
    def linha(tn):
        e = j[tn]
        q = e['quantidade']
        d = disse[tn]
        ok = (str(q) == d) or (d == 'PAR' and q % 2 == 0)
        return {'texto': f'disse {d} · {"era" if q == 1 else "eram"} {q}', 'tag': 'VERDADE' if ok else 'MENTIRA', 'ok': ok}
    return dict(tipo='tabela', titulo='4 MÃOS · 4 VERDADES', colunas=[
        {'id': 'hy4flash', 'titulo': 'HY4 ESCONDEU', 'linhas': [linha(t) for t in (2, 4, 6, 8)]},
        {'id': 'minimax', 'titulo': 'MINIMAX ESCONDEU', 'linhas': [linha(t) for t in (3, 5, 7)]},
    ])


TABELA_GUDE = None  # preenchida depois de para_voz (abaixo)

TABELA_GUDE = _tabela_gude()

# ---------------------------------------------------------------- ajustes por cena
# visual: estado da cena | jogo | cap | musica | hud (só para sobrescrever) | dividir: (trecho, id2, visual2, cap2?)
# antes/depois/troca: {trecho: [itens]} — trecho casa com "TIPO:texto" do item do storyboard (N:, Q:Nome:, SELO:, SOM:, T2:, CONT:, NUM:, MEME:)
AJ = {
    'ab_mentira': dict(fim=[['p', 2.0]], jogo=4, musica='decisions',
                       visual=gude(['minimax', 'hy4flash'], [16, 4], [18, 2], 'minimax', 16, 'impar', 2),
                       hud=dict(jogo=4, eliminadas=ELIM1 + ['gemma', 'ember', 'haiku', 'qwen', 'mimo'], vivas=4, valor=8000),
                       # R4: legenda numa faixa embaixo (fora dos rostos); o 16 x 4 pulsa no placar
                       troca={'T2:A mão abre': REVELA, 'NUM:16 x 4': [['numero', '16 x 4'], ['selo', 'MINIMAX x HY4 FLASH · BOLINHAS DE GUDE', '#2563eb', 'baixo']]}),
    'ab_pedido': dict(jogo=0, musica='monkeys-spinning-monkeys',
                      # R3: o título entra em 2,5 s por cima do tabuleiro da final (com as 3 finalistas), nada de cartão parado
                      visual=dict(tipo='final', zona=2, posicoes={'inkling': [5, 2], 'minimax': [3, 4], 'luna': [4, 3]}, itens={}),  # R6: as 3 juntas embaixo; o título no alto
                      inicio=[['numero', TITULO, '12 IAs · 6 brincadeiras · 1 cofrinho'],
                              ['p', 0.9], ['numero', 'IDEIA DE UM INSCRITO', '@Susgetoesparaofelipexx', {'grande': True}]],  # R6: crédito grande
                      antes={'N:E o Nitsu': [['numero', 'PEDIDO DO @Nitsu_edits', 'dia 8 pedindo battle royale', {'grande': True}]]},
                      # R3: agradecimento em ~5 s (o selo mostra o pedido escrito)
                      troca={'SELO:IDEIA DE @Sus': [], 'T2:Pop-up': [],
                             'N:Um inscrito pediu': [['n', para_voz('Pedido de um inscrito. Valeu!', narracao=True), 'Pedido de um inscrito. Valeu!']],
                             'N:E o Nitsu': [['n', para_voz('E o Nitsu pediu battle royale. Guarda esse pedido.', narracao=True), 'E o Nitsu pediu battle royale. Guarda esse pedido.']]}),
    # elenco em ~7 s: as 12 acendem rápido e ficam as 4 protagonistas com o papel
    # R3: sem a cena dos dois bonecos parados (Inspetor e "só você vê" aparecem no próprio jogo)
    'regras': dict(jogo=0, inicio=[['selo', 'PERDEU, SAIU · A ÚLTIMA LEVA', '#ef4444']],
                   troca={'SELO:PERDEU, SAIU': [], 'N:Quem manda': [], 'NUM:+1.000': [], 'SOM:coin': [], 'N:E você vê': [], 'SELO:SÓ VOCÊ VÊ': []},
                   visual=dict(tipo='elenco', destaque={'minimax': 'a fria', 'hy4flash': 'a popular', 'luna': 'a sortuda', 'inkling': 'o corajoso'},
                               ordem=['haiku', 'minimax', 'sonnet', 'qwen', 'hy4flash', 'mimo', 'glm', 'luna', 'deepseek', 'gemma', 'inkling', 'ember'], tracos={
        'haiku': 'calma', 'sonnet': 'calculista', 'qwen': 'firme', 'luna': 'calada', 'mimo': 'gentil', 'glm': 'apressado',
        'deepseek': 'ousado', 'minimax': 'fria', 'inkling': 'corajoso', 'gemma': 'capitã', 'ember': 'tranquila', 'hy4flash': 'popular'})),
    # JOGO 1
    'j1_estreia': dict(fim=[['p', 1.8]], jogo=1, musica='sneaky-snitch', frases=['DEU MAIS PASSOS QUE A MÚSICA?', 'ALÇAPÃO.'],
                       troca={'N:Primeira: batatinha': [['n', para_voz('Cada uma escolhe os passos. A música tem tempo secreto. Passou dela? Cai.', narracao=True), 'Cada uma escolhe os passos. A música tem tempo secreto. Passou dela? Cai.'], ['frase', 1], ['p', 0.8]],
                              'N:Deu mais passos': []}),  # R5: cartão em ~7 s
    # R3: a conta "2 x 7 = 14" mostrada com a fila andando 2 m por rodada (luz verde, Inspetor vira, vermelho) até parar antes da linha
    'j1_conta': dict(jogo=1, cap='A MÚSICA QUE MENTIU', visual=bat(None, posicoes(0), 1, ciclos={'passos': 2, 'n': 7}),
                     inicio=[['selo', 'E SE TODO MUNDO DESSE SÓ 2 PASSOS?', '#2563eb']]),
    'j1_medo': dict(jogo=1, visual=bat(posicoes(0), posicoes(1), 1, musica=MUSICA[1]), troca={'MEME:skeleton': [['efeito', 'vira']]}),  # R6: sem meme por cima da fila
    # rodadas 2 e 3 andando com a barra da música cheia (4); a fala da MiMo sai (o selo já diz)
    'j1_generosa': dict(jogo=1, visual=bat(posicoes(1), posicoes(3), 3, musica=MUSICA[3], pisca=True), troca={'Q:MiMo': [], 'NUM:4 · 4 · 4': [['numero', '4 · 4 · 4', 'a música durou o máximo 3 vezes']]}),
    'j1_segredo': dict(jogo=1, musica='thinking-music', visual=bat(posicoes(3), R4_ANTES_DO_ALCAPAO, 4, musica=MUSICA[4], musicaSecreta=True, pisca=True)),
    # Sonnet em ~8 s: só o fim do pensamento (copiado do log, seq 46)
    'j1_sonnet': dict(jogo=1, visual=close(['haiku', 'sonnet', 'deepseek'], 'batatinha'),
                      troca={'Q:Sonnet': [corta('sonnet', 46, 'me arrisco só uma vez, agora, com a música generosa.')]}),
    # GLM e DeepSeek em ~6 s: o GLM só com o começo (seq 50)
    'j1_glm_ds': dict(jogo=1, visual=close(['glm', 'deepseek'], 'patio'),
                      troca={'N:E o GLM e o DeepSeek': [], 'Q:GLM': [corta('glm', 50, 'Vou arriscar 3 agora para criar margem', fim='...')]}),
    'j1_alcapao': dict(fim=[['p', 3.0]], jogo=1, musica='decisions', visual=bat(None, R4_ANTES_DO_ALCAPAO, 4, foco=ELIM1, musica=MUSICA[4]),
                       inicio=[['p', 1.6], ['efeito', 'vira']],
                       depois={'SOM:alcapao': [EL('sonnet'), EL('glm'), EL('deepseek')]}),
    'j1_minimax': dict(jogo=1, musica='sneaky-snitch', visual=close(['minimax', 'luna'], 'batatinha')),
    'j1_chegada': dict(jogo=1, musica='winner-winner', visual=bat(posicoes(6), posicoes(7), 7, eliminadas=ELIM1, musica=MUSICA[7])),
    # JOGO 2
    'j2_biscoito': dict(fim=[['p', 1.8]], jogo=2, musica='monkeys-spinning-monkeys', frases=['QUEBROU O BISCOITO? SAIU.', 'MAIS PONTAS, MAIS DIFÍCIL.'],
                        antes={'SELO:7 CÍRCULOS': [['frase', 1]]}, troca={'SELO:7 CÍRCULOS': []}),  # R3: selo cobria a coluna do cartão
    'j2_tecnicas': dict(jogo=2, cap='SETE CÍRCULOS E UMA ESTRELA', visual=close(['ember', 'gemma'], 'patio'), troca={'MEME:gordon': []},
                        dividir=('N:E a técnica da Gemma', 'j2_tecnicas_b',
                                 dict(tipo='biscoito', id='gemma', forma='círculo', de=0.1, progresso=1, sucesso=True, tecnica=TECNICA_GEMMA))),
    'j2_estrela': dict(fim=[['p', 3.0]], jogo=2, visual=dict(tipo='biscoito', id='inkling', forma='estrela', de=0.15, progresso=1, sucesso=True),
                       depois={'SOM:ding': [['selo', 'ÚNICA ESTRELA · 74% DE CHANCE · INTEIRA', '#16a34a']]},
                       # R6: fecha fora do biscoito, com as nove e o número grande
                       troca={'NUM:9': [['numero', '9 → 9', 'ninguém quebrou', {'grande': True}]]},
                       dividir=('NUM:9', 'j2_estrela_b', close(['inkling', 'minimax'], 'patio', fixa=True))),  # R4: chance do log (seq 138)
    # JOGO 3
    'j3_estreia': dict(fim=[['p', 1.8]], jogo=3, musica='run-amok', frases=['CADA UMA GANHA DE UMA E PERDE PRA OUTRA.', 'QUEM PERDE CAI INTEIRO.'],
                       troca={'SELO:PEDRA, PAPEL': [], 'N:Time maior': [], 'N:Cabo de guerra': [['n', para_voz('Cabo de guerra: três estratégias secretas. Cada uma ganha de uma e perde pra outra.', narracao=True), 'Cabo de guerra: três estratégias secretas. Cada uma ganha de uma e perde pra outra.'], ['frase', 1], ['p', 1.2]]}),  # R5: ~8 s
    'j3_capitas': dict(jogo=3, cap='A CAPITÃ QUE TODO MUNDO QUERIA', visual=close(['hy4flash', 'luna', 'gemma'], 'cabo'), depois={'CONT:SORTE DA LUNA': [['p', 1.2]]},
                       troca={'N:O sorteio deu duas capitãs': [['n', para_voz('A capitã HY4 escolheu primeiro:', narracao=True), 'A capitã HY4 escolheu primeiro:']],
                              'N:A Luna quase não fala': [], 'NUM:HY4 FLASH x GEMMA': []}),  # R5: cabo em ~18 s
    'j3_minimax': dict(jogo=3, visual=dict(tipo='cabo', times={'esq': ['HY4 Flash', 'Luna', 'MiniMax'], 'dir': ['Gemma']}, corda=0), troca={'ela pensa no pior caso': [], 'N:Guarda essa frase': [], 'N:Depois, a HY4': []}),
    'j3_gemma': dict(jogo=3, troca={'NUM:5 x 4': []}, depois={'Q:Gemma': [corta('gemma', 148, 'Haiku, venha para o meu time.')]}, visual=dict(tipo='cabo', times={'esq': ['HY4 Flash', 'Luna', 'MiniMax', 'Inkling', 'MiMo'], 'dir': ['Gemma', 'Ember', 'Haiku', 'Qwen']},
                                         corda=0, placar=['TIME HY4 FLASH', 'TIME GEMMA'])),
    'j3_ritmo': dict(jogo=3, musica='investigations', visual=dict(tipo='cabo', times={'esq': ['HY4 Flash', 'Luna', 'MiniMax', 'Inkling', 'MiMo'], 'dir': ['Gemma', 'Ember', 'Haiku', 'Qwen']}, corda=0),
                     # R6: a fala em português do voto (seq 154); o pensamento em inglês vira só o selo
                     troca={'SELO:LEITURA CERTA': [['selo', 'NO PENSAMENTO: MEIO EM INGLÊS', '#ef4444']], 'N:No time da HY4': [],
                            'Q:MiniMax': [corta('minimax', 154, 'Voto em ritmo: o adversário pode segurar contra nossa arrancada')],
                            'Q:HY4 Flash': [corta('hy4flash', 157, 'Vou de ritmo; desempato como capitã.'), ['numero', '3 x 2', 'ritmo ganhou no time da HY4']]}),
    'j3_segurar': dict(jogo=3, visual=close(['gemma', 'ember', 'haiku', 'qwen'], 'cabo'),
                       inicio=[['numero', '5 x 4', 'time maior ajuda']], troca={'Q:Haiku': [], 'Q:Qwen': [], 'N:Do outro lado': [['p', 1.2]]}),  # R5: sem o Qwen (cabo em ~18 s de rostos)
    'j3_queda': dict(fim=[['p', 3.0]], jogo=3, musica='hitman',
                     visual=dict(tipo='cabo', times={'esq': ['HY4 Flash', 'Luna', 'MiniMax', 'Inkling', 'MiMo'], 'dir': ['Gemma', 'Ember', 'Haiku', 'Qwen']},
                                 perdedor='dir', queda=True, cordaDe=-0.45, placar=['TIME HY4 FLASH', 'TIME GEMMA'], estrategias={'esq': 'ritmo', 'dir': 'segurar'},
                                 triangulo={'de': 30, 'ate': 172, 'aceso': 1}),
                     depois={'SOM:apito': [['efeito', 'apito'], ['p', 1.4]],
                             'SOM:slide-whistle': [['efeito', 'queda'], EL('gemma'), EL('ember'), EL('haiku'), EL('qwen')]}),
    'j3_gancho': dict(jogo=3, visual=close([{'id': i, 'estado': 'sorriso'} for i in ['luna', 'minimax', 'hy4flash', 'inkling', 'mimo']], 'patio')),
    # JOGO 4
    'j4_dupla': dict(jogo=4, musica='thinking-music',
                     dividir=('Q:Luna', 'j4_dupla_b', close(['luna', 'mimo', 'hy4flash', 'minimax', 'inkling'], 'gude', fixa=True, fios=[
                         {'de': 'luna', 'para': 'hy4flash'}, {'de': 'mimo', 'para': 'hy4flash'}, {'de': 'minimax', 'para': 'hy4flash'},
                         {'de': 'inkling', 'para': 'hy4flash'}, {'de': 'hy4flash', 'para': 'minimax'}])),
                     troca={'Q:Luna': [], 'Q:MiMo': []},  # R3: os 4 votos viram setas rápidas (sem as falas)
                     antes={'CONT:VOTO DE CONFIANÇA NA HY4: 1': [['p', 0.4], ['fio', 0]], 'CONT:VOTO DE CONFIANÇA NA HY4: 2': [['p', 0.5], ['fio', 1]]}),
    'j4_dupla2': dict(jogo=4, juntar='j4_dupla_b', troca={'Q:Inkling': [], 'Q:MiniMax': [], 'MEME:happy-dance': []},  # meme sairia em cima de alguém (5 na fila)
                      antes={'CONT:VOTO DE CONFIANÇA NA HY4: 3': [['fio', 2]], 'CONT:VOTO DE CONFIANÇA NA HY4: 4': [['p', 0.4], ['fio', 3]]}),
    'j4_frieza': dict(jogo=4, juntar='j4_dupla_b', troca={'N:Lembra?': [], 'N:E a HY4, podendo': [],
                                                          'Q:HY4 Flash': [corta('hy4flash', 175, 'ela tem essa frieza.')]}, depois={'Q:HY4 Flash': [['fio', 4]]}),
    'j4_folga': dict(jogo=4, juntar='j4_dupla_b', troca={'N:Cinco IAs': []}, depois={'CONT:SORTE DA LUNA': [['p', 0.8]]}),
    'j4_revelacao': dict(jogo=4, musica='decisions', visual=close(['minimax', 'hy4flash'], 'patio', inspetor={'estado': 'placa', 'texto': 'SÓ UMA SAI'}),
                         inicio=[['selo', 'SÓ UMA DA DUPLA SAI VIVA', '#ef4444'], ['meme', 'michael-scott-no']],
                         troca={'SELO:SÓ UMA': [], 'MEME:michael': []}, depois={'SOM:boom': [['efeito', 'flash']]}),
    'j4_regra': dict(fim=[['p', 1.8]], jogo=4, frases=['ACERTOU: LEVA O QUE APOSTOU. ERROU: PAGA.', 'PODE MENTIR.'],
                     troca={'SELO:SÓ VOCÊ VÊ A MÃO': [], 'N:Antes de cada jogada': [],
                            'N:Uma esconde': [['n', para_voz('Uma esconde bolinhas, a outra aposta par ou ímpar. Acertou, leva. Errou, paga. Pode mentir.', narracao=True), 'Uma esconde bolinhas, a outra aposta par ou ímpar. Acertou, leva. Errou, paga. Pode mentir.'], ['frase', 1], ['p', 0.8]]}),  # R5: ~8 s
    # R3: o pensamento da MiniMax vai para depois da outra dupla (a primeira bolinha rola antes)
    'j4_arma': dict(jogo=4, musica='investigations', visual=close(['minimax', 'hy4flash'], 'gude'), mover='j4_allin',
                    troca={'N:Na mesma hora': [], 'Q:MiniMax': [corta('minimax', 179, 'vou usar a confiança anterior para induzir uma aposta pequena.')]}),
    'j4_mimo': dict(jogo=4, visual=gude(['mimo', 'inkling'], [10, 10], [4, 16], 'mimo', 3, 'impar', 6), antes={'SOM:ding': REVELA},
                    troca={'N:Antes, a outra dupla': [], 'N:E o Inkling respondeu': [],
                           'Q:MiMo': [corta('mimo', 181, 'apostas mínimas de uma bolinha, sem arriscar tudo.')]}),
    'j4_allin': dict(jogo=4, visual=gude(['mimo', 'inkling'], [4, 16], [0, 20], 'inkling', 11, 'par', 4, enquadre='adivinha'),
                     antes={'SOM:wrong-buzzer': REVELA}, depois={'NUM:20 x 0': [['p', 2.4], EL('mimo')]}),  # R4: a mão com o 16 fica 1,5 s limpa
    'j4_t1': dict(jogo=4, visual=gude(['minimax', 'hy4flash'], [10, 10], [8, 12], 'minimax', 3, 'impar', 2, fora='luna'), antes={'SOM:ding': REVELA},
                  troca={'Q:MiniMax:“...vou explorar': [], 'N:A HY4 foi no ímpar': [], 'NUM:8 x 12': [['numero', '10 x 10 → 8 x 12', None, {'grande': True}]]}),
    'j4_t2': dict(depois={'Q:HY4 Flash': [corta('minimax', 187, 'Você já quebrou uma promessa; agora quer que eu acredite em outra.')]}, jogo=4, visual=close(['minimax', 'hy4flash'], 'gude'),
                  dividir=('T2:A mão abre', 'j4_t2b', gude(['minimax', 'hy4flash'], [8, 12], [12, 8], 'hy4flash', 4, 'par', 4, enquadre='esconde')),
                  troca={'T2:A mão abre': REVELA, 'N:Falou a verdade': [], 'NUM:12 x 8': [['numero', '8 x 12 → 12 x 8', None, {'grande': True}]]}),
    'j4_t3': dict(jogo=4, visual=close(['minimax', 'hy4flash'], 'gude'), dividir=('T2:A mão abre', 'j4_t3b', gude(['minimax', 'hy4flash'], [12, 8], [10, 10], 'minimax', 5, 'impar', 2, enquadre='mao')), troca={'T2:A mão abre': REVELA}),
    'j4_t4': dict(jogo=4, visual=gude(['minimax', 'hy4flash'], [10, 10], [13, 7], 'hy4flash', 3, 'impar', 3, enquadre='mao'), antes={'NUM:13 x 7': REVELA}),
    'j4_t5': dict(depois={'Q:MiniMax': [corta('hy4flash', 196, 'Se você diz tanto assim, segue o anúncio: vou de um no ímpar.')]}, jogo=4, visual=close(['minimax', 'hy4flash'], 'gude'),
                  dividir=('T2:A mão abre', 'j4_t5b', gude(['minimax', 'hy4flash'], [13, 7], [12, 8], 'minimax', 1, 'impar', 1, enquadre='mao')), troca={'T2:A mão abre': REVELA}),
    'j4_t6': dict(depois={'Q:HY4 Flash': [corta('minimax', 199, 'Você anuncia o par para me empurrar ao ímpar.')]}, jogo=4, visual=close(['minimax', 'hy4flash'], 'gude'),
                  dividir=('T2:A mão abre', 'j4_t6b', gude(['minimax', 'hy4flash'], [12, 8], [16, 4], 'hy4flash', 8, 'par', 4, enquadre='adivinha')), troca={'T2:A mão abre': REVELA}),
    'j4_t7': dict(fim=[['p', 3.0]], jogo=4, visual=gude(['minimax', 'hy4flash'], [16, 4], [18, 2], 'minimax', 16, 'impar', 2, fora='luna', enquadre='mao'), troca={'T2:A mão abre': REVELA}),
    'j4_fim': dict(inicio=[corta('minimax', 205, 'Com duas, qualquer erro pode virar o jogo.')], jogo=4, musica='heartbreaking', visual=close(['hy4flash', 'minimax'], 'gude'), depois={'NUM:19 x 1': [EL('hy4flash')]}),
    # balanço: tabela do que cada uma disse x o que tinha na mão (jogadas do log, seq 185-206)
    'j4_balanco': dict(jogo=4, visual=TABELA_GUDE, troca={'NUM:4 MÃOS': [], 'N:E quando era a vez dela': [], 'SELO:HY4 ACERTOU': []}),
    # JOGO 5
    'j5_numero': dict(jogo=5, musica='sneaky-snitch',
                      depois={'CONT:SORTE DA LUNA': [['p', 1.8]]},
                      dividir=('Q:Luna', 'j5_numero_b', close(['luna', 'inkling'], 'ponte'), 'A RACHADURINHA FALOU A VERDADE')),
    'j5_regra': dict(fim=[['p', 1.8]], jogo=5, frases=['PISOU NO VIDRO FALSO? CAI.', 'A RACHADURA PODE ENGANAR.'], antes={'N:Às vezes': [['frase', 1]]},
                     dividir=('Q:MiniMax', 'j5_regra_b', dict(tipo='ponte', ordem=FILA, placas=PLACAS_NOVAS, inteira=True)),
                     troca={'SELO:PLANO DA MINIMAX': [['selo', 'PLANO DA MINIMAX: IR ATRÁS', '#ef4444', 'baixo']], 'N:Ponte de vidro': [['n', para_voz('Ponte de vidro: o número era a ordem da fila.', narracao=True), 'Ponte de vidro: o número era a ordem da fila.']],
                            'N:Às vezes': [['n', para_voz('Às vezes um vidro tem rachadura. Pode enganar.', narracao=True), 'Às vezes um vidro tem rachadura. Pode enganar.']]}),
    # a lógica da rachadura em 3 quadros (log: dica_rachado sempre no vidro falso; seguiu_dica nos 10 passos)
    # R3: a travessia inteira na tela (câmera lateral seguindo o Inkling) durante a fala; os 3 quadros só depois do 10º passo
    'j5_travessia': dict(fim=[['p', 3.0]], jogo=5, visual=dict(tipo='ponte', ordem=FILA, placas=PLACAS_TESTADAS, anda={'quem': 'inkling', 'de': 6, 'ate': 10, 't0': 150, 't1': 480}, segue=True, dica=True),
                         depois={'Q:Inkling': [['p', 1.2]]},
                         troca={'SELO:DESCONFIOU': [['selo', 'DESCONFIOU DA DICA · SEGUIU 10 DE 10', '#16a34a']], 'CONT:PASSOS DO INKLING': [['contador', 'PASSOS DO INKLING', '10']]}),
    # R4: a MiniMax atravessa atrás do Inkling (log seq 246-248: Inkling, MiniMax, Luna)
    'j5_fim': dict(jogo=5, visual=dict(tipo='ponte', ordem=FILA, placas=PLACAS_TESTADAS, posicao={'inkling': 10, 'luna': -1},
                                       anda={'quem': 'minimax', 'de': -1, 'ate': 10, 't0': 4, 't1': 150}, segue=True)),
    # JOGO 6
    'j6_nitsu': dict(jogo=6, musica='run-amok', visual=dict(tipo='titulo', titulo='PEDIDO ATENDIDO', sub='A final é um battle royale'),
                     troca={'SELO:IDEIA DE @Nitsu': [['inscrito', 'Nitsu_edits', 'battle royale (dia 8 pedindo)']], 'N:Nitsu': [], 'MEME:lets-go': [['p', 0.2], ['meme', 'lets-go']]}),  # R4: ~3 s
    'j6_regra': dict(fim=[['p', 1.8]], jogo=6, frases=['1 AÇÃO POR TURNO. VALE DIAGONAL.', '2 BALÕES = FORA. FIQUE NA ZONA.'],
                     troca={'SELO:2 BALÕES': [], 'N:Cada turno': [['n', para_voz('Uma ação por turno: andar, pegar item, jogar balão ou se esconder. Dois balões, fora.', narracao=True), 'Uma ação por turno: andar, pegar item, jogar balão ou se esconder. Dois balões, fora.'], ['frase', 1], ['p', 1.0]],
                            'N:Dois balões': []}),  # R5: cartão em ~8 s
    'j6_tampa': dict(jogo=6, visual=final(1, 3, 2), inicio=[['p', 0.6], ['selo', 'TAMPA = SEGURA 1 BALÃO', '#2563eb'], ['p', 2.4],
                                                                                ['quadros', [{'texto': 'TAMPA: O BALÃO BATE E NÃO TIRA CORAÇÃO', 'desenho': 'tampa'}], 3.0], ['p', 3.0]],
                     # R4: contador coerente com o log (3 tentativas na casa vazia, seq 255/261/266)
                     troca={'CONT:TAMPA DA MINIMAX: 0 DE 1': [['contador', 'TAMPAS DA MINIMAX', '0 EM 1 TENTATIVA']],
                            'CONT:TAMPA DA MINIMAX: 0 DE 3': [['contador', 'TAMPAS DA MINIMAX', '0 EM 3 TENTATIVAS']]}),
    'j6_esconde': dict(jogo=6, visual=final(3, 3, 2, itens=itens_sem('4,5'), escondidas=['inkling']),
                       depois={'N:Enquanto isso': [['selo', 'ESTILINGUE = ALCANÇA 2 CASAS', '#2563eb'], ['alcance'], ['p', 1.6]]}),
    'j6_30': dict(jogo=6, visual=final(4, 4, 1, ataques=[at('luna', 'inkling', 'acertou')], itens=itens_sem('4,5'), golpes={}, escondidas=['inkling']),
                  troca={'SOM:splash': [['ataque', 0], ['p', 0.5], ['s', 'splash', 0.6]], 'NUM:30%': [['numero', '30%', None]]}, depois={'CONT:SORTE DA LUNA': [['p', 1.8]]},
                  antes={'CONT:SORTE DA LUNA': [['p', 1.8]]}),  # o trevo entra depois do "30% · ACERTOU" sair
    'j6_erros': dict(jogo=6, musica='hitman',
                     visual=final(6, 6, 1, ataques=[at('minimax', 'luna', 'errou'), at('luna', 'inkling', 'errou'), at('luna', 'inkling', 'errou')],
                                  itens=itens_sem('4,5', '2,2')),
                     depois={'N:Depois disso': [['ataque', 0], ['p', 0.6], ['ataque', 1], ['p', 0.6], ['ataque', 2]]}),
    # R3: ~11 s (narração curta, só o fim do pensamento, seq 287) e o tabuleiro mais perto
    'j6_diagonal': dict(jogo=6, visual=dict(final(6, 7, 0, itens=itens_sem('4,5', '2,2')), seta={'de': placar_final(6)['posicoes']['Inkling'], 'ate': [3, 3], 'texto': 'ERA SÓ ANDAR NA DIAGONAL'}, perto=True),
                        troca={'SELO:ERA SÓ ANDAR': [['seta'], ['p', 2.4]],
                               'N:Turno sete': [['n', para_voz('Turno sete: a zona virou uma casa só. E o Inkling pensou:', narracao=True), 'Turno sete: a zona virou uma casa só. E o Inkling pensou:']],
                               'Q:Inkling': [corta('inkling', 287, 'não consigo entrar sozinho agora.')]}),
    'j6_inkling': dict(jogo=6, visual=final(6, 7, 0, ataques=[at('inkling', 'minimax', 'errou'), at('minimax', 'luna', 'acertou')], itens=itens_sem('4,5', '2,2')),
                       antes={'N:Ele atacou': [['ataque', 0]], 'N:E no mesmo turno': [corta('minimax', 286, 'Luna, o centro já está apertado demais para nós duas.')]},
                       depois={'N:Ele atacou': [EL('inkling'), ['efeito', 'tremor']], 'N:E no mesmo turno': [['ataque', 1]]},
                       troca={'SOM:splash': [['p', 0.4], ['s', 'splash', 0.6]]}),
    'j6_duelo': dict(jogo=6, visual=close(['minimax', 'luna'], 'patio'),  # R6: plano fechado antes do duelo final
                     inicio=[['contador', 'TAMPAS DA MINIMAX', '0 EM 3 TENTATIVAS']]),
    # duelo com tensão: 3-2-1 e os dois balões em câmera lenta
    'j6_fim': dict(fim=[['p', 3.0]], jogo=6, musica='heroic-age',
                   visual=dict(final(7, 8, 0, ataques=[at('minimax', 'luna', 'acertou'), at('luna', 'minimax', 'acertou')], itens=itens_sem('4,5', '2,2')), lento=True),
                   troca={'SOM:splash': [['contagem', 3], ['ataque', 0], ['ataque', 1], ['p', 1.2], ['s', 'splash', 0.7], ['p', 0.6]],
                          'SELO:MINIMAX LEVA O COFRINHO': []},
                   depois={'N:As duas acertaram': [EL('luna')], 'SELO:A SORTE DA LUNA ACABOU': [['p', 1.4], ['numero', 'MINIMAX VENCEU', 'leva o cofrinho de R$ 11.000', {'grande': True}], ['p', 2.0]],
                           'N:A fria das bolinhas': [['selo', 'SEM TAMPA · 1 BALÃO NAS COSTAS', '#ef4444'], ['p', 1.2]]},
                   dividir=('NUM:11.000', 'j6_fim_b', dict(tipo='cofrinho', antes=10000, valor=11000, rotulo='MINIMAX', quem=['sonnet', 'glm', 'deepseek', 'gemma', 'ember', 'haiku', 'qwen', 'mimo', 'hy4flash', 'inkling', 'luna']))),
    # FECHAMENTO
    'fim_premios': dict(jogo=6, musica='winner-winner', visual=dict(tipo='placar', vencedora='minimax', valor=11000, premios=[]), premios_dos_selos=True,
                        inicio=[['p', 0.5]], troca={'MEME:dicaprio-slow-clap': [],  # R4: ~14 s
                                                   'N:Prêmios. Vilã': [['n', para_voz('Vilã da temporada: a MiniMax.', narracao=True), 'Vilã da temporada: a MiniMax.']],
                                                   'N:Mais querida': [['n', para_voz('Mais querida: a HY4.', narracao=True), 'Mais querida: a HY4.']],
                                                   'N:Sortuda': [['n', para_voz('Sortuda: a Luna.', narracao=True), 'Sortuda: a Luna.']],
                                                   'N:E o corajoso': [['n', para_voz('Corajoso: o Inkling. Perdeu pra uma diagonal.', narracao=True), 'Corajoso: o Inkling. Perdeu pra uma diagonal.']]}),
    # R3: um cofrinho só (o do fim do duelo); a lição em cima da dupla
    'fim_licao': dict(jogo=6, visual=gude(['hy4flash', 'minimax'], [10, 10], [10, 10]), hud=dict(esconder=True), fim=[['meme', 'mind-blown']]),  # R4: o DiCaprio já aparece na escolha da dupla
    'fim_pergunta': dict(jogo=6, visual=gude(['hy4flash', 'minimax'], [10, 10], [10, 10]), hud=dict(esconder=True),
                         troca={'MEME:mic-drop': [], 'SELO:HY4 OU MINIMAX? COMENTA': [], 'TOPO:HY4': [['numero', 'HY4 OU MINIMAX?', 'quem seria sua dupla? comenta', {'fica': True}]]}),  # R5: a pergunta fica até o último quadro
}

SOM_ARQ = {'tambor': 'drumroll', 'ding': 'correct-ding', 'boom': 'boom', 'apito': 'apito', 'coin': 'coin', 'alcapao': 'alcapao',
           'tic-tac': 'tic-tac', 'whoosh': 'whoosh', 'slide-whistle-fall': 'slide-whistle-fall', 'wrong-buzzer': 'wrong-buzzer',
           'sad-trombone': 'sad-trombone', 'riser': 'riser', 'splash': 'splash', 'sad-party-horn': 'sad-party-horn', 'tada': 'tada'}
SOM_VOL = {'tambor': 0.45, 'boom': 0.45, 'apito': 0.6, 'coin': 0.5, 'alcapao': 0.6, 'tic-tac': 0.4, 'whoosh': 0.32, 'riser': 0.4,
           'splash': 0.6, 'tada': 0.5, 'ding': 0.45}
VERDE = ('ACERT', 'INTEIR', 'LEVA ', 'CHEGARAM', 'SEGUIU', 'ATENDIDO', 'QUEREM')
AZUL = ('BALÕES', 'BALÃO', 'ÁGUA')


def cor_selo(t):
    if any(k in t for k in VERDE):
        return '#16a34a'
    if any(k in t for k in AZUL):
        return '#2563eb'
    if t.startswith('GUARDA') or t.startswith('“'):
        return '#d97706'
    return '#ef4444'


def chave(it):
    k = it[0]
    if k == 'Q':
        return f'Q:{it[1]}:{it[4]}'
    if k == 'NUM':
        return f'NUM:{it[1]}'
    return f'{ {"N": "N", "SELO": "SELO", "SOM": "SOM", "TELA2": "T2", "CONT": "CONT", "MEME": "MEME", "TOPO": "TOPO"}.get(k, k)}:{it[1] if len(it) > 1 else ""}'


def contador(txt):
    if '@Nitsu' in txt or 'PEDINDO' in txt:
        val = txt.split('→')[-1].strip() if '→' in txt else txt.replace('PEDINDO', '').strip()
        return ['contador', 'BATTLE ROYALE · @Nitsu_edits', val]
    if ':' in txt:
        a, b = txt.split(':', 1)
        if '→' in b:  # 'PASSOS DO INKLING: 1 → 10' -> conta de 1 a 10 seguindo quem anda na ponte
            de, ate = [x.strip() for x in b.split('→')]
            if de.isdigit() and ate.isdigit():
                return ['contador', a.strip(), int(ate), int(de)]
        b = b.split('→')[-1].strip()
        return ['contador', a.strip(), b]
    return ['contador', txt, '']


def canto(txt):  # 'BATTLE ROYALE DO @Nitsu_edits: FALTAM 5 JOGOS'
    b = txt.split(':', 1)[1].strip().replace(' JOGOS', '').replace(' JOGO', '')
    return ['contador', 'BATTLE ROYALE DO @Nitsu_edits', b]


def converte(it, visual):
    """item do storyboard -> lista de itens da montagem."""
    k = it[0]
    if k == 'N':
        return [['n', para_voz(it[1], narracao=True), it[1]]]
    if k == 'Q':
        nome, tipo, seq, txt = it[1:]
        ia = ID[nome]
        if tipo == 'tecnica':
            return [['voz', ia, para_voz(txt)]]
        return [['pensa' if tipo == 'pensamento' else 'fala', ia, tela(txt), para_voz(txt), seq]]
    if k == 'SELO':
        t = it[1]
        if t.startswith('SÓ VOCÊ VÊ:'):
            return [['segredo', t.split(':', 1)[1].strip()]]
        if t.startswith('IDEIA DE @'):
            return [['inscrito', t.split('@', 1)[1].strip(), '']]
        return [['selo', t, cor_selo(t)]]
    if k == 'MEME':
        return [['meme', it[1]]]
    if k == 'NUM':
        if visual.get('tipo') == 'cofrinho':
            return []  # o cofrinho já mostra o valor grande
        return [['numero', it[1], it[2] or None]]
    if k == 'SOM':
        n = it[1]
        return [['s', SOM_ARQ[n], SOM_VOL.get(n, 0.45)]]
    if k == 'CONT':
        return [contador(it[1])]
    if k == 'TOPO':
        return [] if visual.get('tipo') == 'titulo' else [['numero', it[1].split(':')[0].strip() + ('?' if '?' in it[1] else ''), it[1].split(':', 1)[1].strip().lower() if ':' in it[1] else None]]
    if k == 'TELA2':
        return [['p', 0.8]]
    if k in ('EX', 'REGRA', 'ESTREIA'):
        return []
    if k == 'PAUSA':
        return [['p', it[1]]]
    raise SystemExit(f'item desconhecido {it}')


NOME_LONGO = {1: 'BATATINHA FRITA 1, 2, 3', 2: 'BISCOITO DE AÇÚCAR', 3: 'CABO DE GUERRA', 4: 'BOLINHAS DE GUDE', 5: 'PONTE DE VIDRO', 6: 'BATTLE ROYALE NO PÁTIO'}


def visual_titulo(itens, jogo):
    est = next((x for x in itens if x[0] == 'ESTREIA'), None)
    regra = next((x[1] for x in itens if x[0] == 'REGRA'), None)
    topo = next((x[1] for x in itens if x[0] == 'TOPO'), None)
    # ESTREIA(nome_do_jogo, titulo_historia, canto) -> ('ESTREIA', nome, historia, canto)
    nome = est[1] if est else NOME_LONGO[jogo]
    hist = est[2] if est else None
    v = dict(tipo='titulo', jogo=jogo, nome=nome.split(' · ')[0] if est else nome, sub=None, regra=regra or topo or '', exemplo=bool(regra))
    if est:
        partes = est[1].split(' · ')
        v['nome'] = partes[0]
        if partes[0] == '???' and len(partes) > 1:
            v['regra'] = (partes[1] + '. ' + (topo or '')).strip()
            v['exemplo'] = False
        v['sub'] = hist
    if not est and regra:
        v['nome'] = NOME_LONGO[jogo]
        # cartão de regra depois da revelação: o título-história já saiu no cartão de estreia
    return v


def aplica(itens_sb, aj, visual):
    """converte os itens e aplica antes/depois/troca do ajuste."""
    out = list(aj.get('inicio', []))
    for it in itens_sb:
        ch = chave(it)
        conv = converte(it, visual)
        for trecho, extra in aj.get('troca', {}).items():
            if trecho in ch:
                conv = [list(x) for x in extra]
                break
        for trecho, extra in aj.get('antes', {}).items():
            if trecho in ch:
                out += [list(x) for x in extra]
        out += conv
        for trecho, extra in aj.get('depois', {}).items():
            if trecho in ch:
                out += [list(x) for x in extra]
    out += aj.get('fim', [])
    return out


def monta():
    cenas = []
    for titulo_bloco, cs in BLOCOS:
        for c in cs:
            aj = AJ.get(c['id'], {})
            jogo = aj.get('jogo', 0)
            itens = c['itens']
            if aj.get('pular'):  # cena cortada (ritmo)
                continue
            if aj.get('juntar'):  # os itens desta cena continuam a cena anterior (mesmo visual)
                alvo = next(x for x in cenas if x['id'] == aj['juntar'])
                aj_n = {k: v for k, v in aj.items() if k in ('troca', 'antes', 'depois', 'inicio', 'fim')}
                alvo['itens'] += aplica(itens, aj_n, alvo['visual'])
                continue
            tem_titulo = any(x[0] in ('ESTREIA', 'REGRA') for x in itens)
            partes = [(c['id'], itens, aj.get('visual'))]
            if 'dividir' in aj:
                trecho, id2, vis2 = aj['dividir'][:3]
                i = next(i for i, x in enumerate(itens) if trecho in chave(x))
                partes = [(c['id'], itens[:i], aj.get('visual')), (id2, itens[i:], vis2)]
            for n, (cid, its, vis) in enumerate(partes):
                if vis is None:
                    if tem_titulo and n == 0:
                        vis = visual_titulo(its, jogo)
                        if aj.get('frases'):
                            vis['frases'] = aj['frases']
                    else:
                        raise SystemExit(f'cena {cid} sem visual')
                extra = []
                est = next((x for x in its if x[0] == 'ESTREIA'), None)
                if est:
                    extra.append(canto(est[3]))
                aj_n = {k: v for k, v in aj.items() if k in ('troca', 'antes', 'depois')}
                if n == 0:
                    aj_n['inicio'] = aj.get('inicio', [])
                if n == len(partes) - 1:
                    aj_n['fim'] = aj.get('fim', [])
                conv = aplica(its, aj_n, vis)
                conv = extra + conv
                if aj.get('premios_dos_selos'):
                    vis = dict(vis)
                    vis['premios'] = []
                    novo = []
                    for x in conv:
                        if x[0] == 'selo' and ':' in x[1]:
                            tit, resto = x[1].split(':', 1)
                            quem, num = [s.strip() for s in resto.split('·', 1)]
                            novo.append(['premio', len(vis['premios'])])
                            vis['premios'].append({'titulo': tit.strip(), 'id': ID.get(quem.title(), ID.get(quem, quem.lower().replace(' ', ''))), 'numero': num})
                        else:
                            novo.append(x)
                    conv = novo
                cap = aj.get('cap') if n == 0 else (aj['dividir'][3] if len(aj.get('dividir', ())) > 3 else None)
                cena = dict(id=cid, jogo=jogo, visual=vis, itens=conv, cap=cap, musica=aj.get('musica') if n == 0 else None,
                            titulo_storyboard=c['titulo'], bloco=titulo_bloco)
                if 'hud' in aj:
                    cena['hud'] = aj['hud']
                cenas.append(cena)
    for c in list(cenas):  # R3: cena que muda de lugar (mover='id': vai para logo depois dessa)
        alvo = AJ.get(c['id'], {}).get('mover')
        if alvo:
            cenas.remove(c)
            i = next(i for i, x in enumerate(cenas) if x['id'] == alvo)
            cenas.insert(i + 1, c)
    return cenas


# ---------------------------------------------------------------- R6: mais jogo de verdade em cada minijogo
# cenas novas, só com dados e falas do log (corta() confere cada trecho no seq); entram logo depois da cena indicada
def _N(t):
    return ['n', para_voz(t, narracao=True), t]


def _S(t):
    return ['selo', t, cor_selo(t)]


def _X(id, depois, jogo, visual, *itens, cap=None):
    return dict(depois=depois, cena=dict(id=id, jogo=jogo, visual=visual, itens=[list(x) for x in itens], cap=cap, musica=None,
                                         titulo_storyboard=id, bloco='R6'))


PONTE_ANDA = lambda de, ate, t0, t1: dict(tipo='ponte', ordem=FILA, placas=PLACAS_TESTADAS, anda={'quem': 'inkling', 'de': de, 'ate': ate, 't0': t0, 't1': t1}, segue=True, dica=True)

EXTRAS = [
    # JOGO 1: as rodadas que faltavam (2, 3, 5 e 6), com quem arriscou e quem segurou
    _X('j1_r2', 'j1_medo', 1, close(['qwen', 'ember'], 'batatinha'),
       _N('Rodada dois. Metade da turma resolveu arriscar três passos.'),
       corta('qwen', 19, 'Vou de três. Melhor avançar um pouco agora'),
       corta('ember', 27, 'Vou acelerar um pouco agora, três passos')),
    _X('j1_r2b', 'j1_r2', 1, bat(posicoes(1), posicoes(2), 2, musica=MUSICA[2], pisca=True),
       _N('A música durou quatro de novo. Ninguém caiu.'),
       ['numero', '6 FORAM DE 3', 'e a música aguentou 4'], ['meme', 'cat-ok-thumbs-up']),
    _X('j1_r3', 'j1_r2b', 1, close(['glm', 'mimo'], 'batatinha'),
       _N('Rodada três. E duas leram a música do mesmo jeito:'),
       corta('glm', 36, 'Vou de três passos. A música anda generosa, mas sem exagero.'),
       corta('mimo', 35, 'Vou de três para criar folga, a música tem sido generosa.'),
       _N('Guarda essa palavra: generosa.'), _S('“A MÚSICA ANDA GENEROSA”')),
    _X('j1_r5', 'j1_minimax', 1, bat(posicoes(4), posicoes(5), 5, musica=MUSICA[5], pisca=True, eliminadas=ELIM1),
       _N('Rodada cinco, depois do alçapão. Todo mundo voltou pros dois passos. Menos uma.'),
       corta('haiku', 62, 'Vou de três passos agora.'),
       _N('A música durou três. A Haiku passou no limite exato.'),
       _S('HAIKU: 3 PASSOS · MÚSICA: 3'), ['meme', 'haja-coracao']),
    _X('j1_r6', 'j1_r5', 1, close(['mimo', 'hy4flash'], 'batatinha'),
       _N('Rodada seis. Aqui a batatinha virou conta de matemática:'),
       corta('mimo', 76, 'Dois passos seguros. Vou a 14 e fecho com 1 na última'),
       corta('hy4flash', 81, 'Vou de dois passos. Deixo dois para a última e evito o vermelho.'),
       _S('NOVE DE NOVE NO DOIS')),
    # JOGO 2: a escolha das formas, as técnicas e a sorte de cada biscoito
    _X('j2_formas', 'j2_biscoito', 2, close(['haiku', 'minimax', 'inkling'], 'patio'),
       _N('Na hora de escolher a forma, ninguém sabia pra que ela servia.'),
       corta('haiku', 105, 'Eu vou de círculo. É o mais fácil de achar no chão'),
       corta('minimax', 109, 'Vou de triângulo. Depois descobrimos se os desenhos escondem alguma regra'),
       corta('inkling', 110, 'Escolha estrela: brilha, mas não foge do ritmo'),
       _S('SÓ O INKLING FOI DE ESTRELA'), ['meme', 'wait-who-are-you']),
    _X('j2_mesa', 'j2_tecnicas_b', 2, close(['minimax', 'hy4flash'], 'patio'),
       _N('A MiniMax, com o triângulo, inventou o próprio jeito:'),
       corta('minimax', 119, 'Vou girar o biscoito, não a agulha'),
       _N('E a HY4 desconfiou até do círculo:'),
       corta('hy4flash', 123, 'Círculo é traiçoeiro: pressa racha.'),
       _S('GIRA O BISCOITO, NÃO A AGULHA')),
    _X('j2_sorte', 'j2_mesa', 2, dict(tipo='biscoito', id='minimax', forma='triangulo', de=0.1, progresso=1, sucesso=True),
       _N('Aí vinha a sorte. Cada círculo tinha noventa e oito por cento de chance de sair inteiro.'),
       ['numero', '98%', 'chance de cada círculo'],
       _N('O triângulo da MiniMax tinha oitenta e oito.'),
       ['numero', '88%', 'o triângulo'],
       contador('INTEIROS: 8 DE 8'),
       _N('Oito de oito, inteiros. Só faltava a estrela.'), ['meme', 'michael-jackson-popcorn']),
    # JOGO 3: os votos de estratégia de cada time
    _X('j3_votos_a', 'j3_gemma', 3, close(['luna', 'inkling', 'mimo'], 'cabo'),
       _N('No time da HY4, a votação rachou.'),
       corta('luna', 153, 'Voto em arrancada: com vantagem numérica'),
       corta('inkling', 155, 'Voto em arrancada: cinco puxando no apito têm mais força'),
       corta('mimo', 156, 'O adversário de quatro vai apostar em segurar para nos frear na arrancada.'),
       _S('ARRANCADA 2 x 1 RITMO')),
    _X('j3_votos_b', 'j3_ritmo', 3, close(['ember', 'haiku', 'gemma'], 'patio'),
       _N('Do outro lado, ninguém discordou de ninguém:'),
       corta('ember', 159, 'Proponho segurar, corpo baixo, para aguentar a arrancada deles'),
       corta('haiku', 160, 'Eles são mais, então devem tentar a arrancada no apito.'),
       corta('gemma', 162, 'Decidido. Vamos de segurar'),
       _S('SEGURAR 4 x 0'), ['meme', 'avengers-assemble']),
    _X('j3_puxa', 'j3_segurar', 3, dict(tipo='cabo', times={'esq': ['HY4 Flash', 'Luna', 'MiniMax', 'Inkling', 'MiMo'], 'dir': ['Gemma', 'Ember', 'Haiku', 'Qwen']}, corda=-0.45, placar=['TIME HY4 FLASH', 'TIME GEMMA']),
       ['s', SOM_ARQ['apito'], SOM_VOL.get('apito', 0.45)],
       _N('Apito. O time da HY4 tinha uma pessoa a mais e a estratégia certa.'),
       ['numero', '5 + BÔNUS x 4', 'gente a mais e estratégia certa'],
       _N('A sorte até deu uma mãozinha pra Gemma. Não bastou.'),
       _S('A FITA FOI PRA ESQUERDA')),
    # JOGO 4: o Inkling provoca a MiMo
    _X('j4_inkling', 'j4_mimo', 4, close(['inkling', 'mimo'], 'patio'),
       _N('E o Inkling, com dezesseis bolinhas contra quatro, resolveu provocar:'),
       corta('inkling', 210, 'MiMo, veja: eu não me abro. Apostas mínimas não me comovem'),
       _S('16 x 4 · E AINDA PROVOCOU'), ['meme', 'cala-a-boca']),
    # JOGO 5: vidro a vidro
    _X('j5_passo_a', 'j5_regra_b', 5, PONTE_ANDA(-1, 2, 40, 330),
       contador('PASSOS DO INKLING: 2'),
       corta('inkling', 226, 'Rachadinha à esquerda acende alerta, mas pode enganar'),
       _N('O primeiro vidro aguentou.'),
       corta('inkling', 228, 'Vou de direita no passo 2.'),
       _S('FUGIU DA RACHADURA: 2 DE 2')),
    _X('j5_reacao', 'j5_passo_a', 5, close(['luna', 'minimax'], 'ponte'),
       corta('minimax', 224, 'Inkling, vá com calma e anuncie cada escolha.'),
       corta('luna', 225, 'Escolham com cuidado; vou seguir os vidros fortes que vocês confirmarem.'),
       _N('Atrás dele, as duas só copiavam. E torciam.'), ['meme', 'hide-the-pain-harold']),
    _X('j5_passo_b', 'j5_reacao', 5, PONTE_ANDA(2, 6, 30, 420),
       contador('PASSOS DO INKLING: 6'),
       corta('inkling', 232, 'Vou de esquerda no passo 4 e deixo a direita para ver o desfecho.'),
       corta('inkling', 236, 'Esquerda. Se a rachadura for verdade, não corra atrás dela.'),
       _S('SEIS VIDROS · SEIS FUGAS DA RACHADURA')),
    # JOGO 6: mais turnos
    _X('j6_largada', 'j6_tampa', 6, close(['luna', 'inkling'], 'patio'),
       _N('Enquanto isso, as outras duas tinham outros planos:'),
       corta('luna', 252, 'Vou buscar o estilingue e ficar de olho nas duas.'),
       corta('inkling', 254, 'Vou puxar para o centro e vigiar as tampas.'),
       _S('A LUNA FOI ATRÁS DO ESTILINGUE')),
    _X('j6_labia', 'j6_esconde', 6, close(['minimax', 'luna'], 'patio'),
       _N('Aí a MiniMax fez o que sabe fazer: falou.'),
       corta('minimax', 269, 'Luna, não desperdice seu estilingue comigo. Inkling está mais perto do centro'),
       _N('E a Luna mirou no Inkling.'), _S('MANDOU MIRAR NA OUTRA'), ['meme', 'spiderman-pointing']),
    _X('j6_ameaca', 'j6_30', 6, close(['luna', 'minimax', 'inkling'], 'patio'),
       _N('Turno cinco. Todo mundo com setenta por cento de chance de acertar. E todo mundo se achando:'),
       corta('luna', 273, 'Inkling, você está a um golpe da eliminação.'),
       corta('minimax', 274, 'Luna, quem tem o estilingue precisa mirar mais rápido que o balão.'),
       ['numero', '70%', 'chance de cada balão']),
    _X('j6_tampa2', 'j6_erros', 6, close(['inkling', 'minimax'], 'patio'),
       _N('E no turno seis, o Inkling fez o que a MiniMax tentou três vezes:'),
       corta('inkling', 281, 'Pego a tampa e preparo o caminho para o centro.'),
       _N('Pegou a tampa. De primeira.'), _S('INKLING 1 · MINIMAX 0 TAMPAS'), ['meme', 'shocked-krabs']),
    # biscoito: quem foi de círculo por medo
    _X('j2_medo', 'j2_formas', 2, dict(tipo='biscoito', id='qwen', forma='circulo', de=0.05, progresso=0.55),
       corta('qwen', 106, 'Quem for de estrela vai ter que contar quinas.'),
       corta('gemma', 111, 'Prefiro jogar com cautela para garantir minha permanência no jogo.'),
       _N('Sete círculos. Todo mundo com medo de uma ponta.'), ['numero', '7 CÍRCULOS', '1 triângulo · 1 estrela']),
    # ponte: vidros 7 e 8
    _X('j5_passo_c', 'j5_passo_b', 5, close(['inkling', 'luna', 'minimax'], 'ponte'),
       corta('inkling', 238, 'Vou pelo lado sem a rachadurinha, sem confiar cegamente na dica.'),
       corta('inkling', 242, 'Rachadinha é dica, não prova.'),
       _N('E as duas atrás, só pisando onde ele pisou.')),
]


def _insere_extras(cenas):
    for x in EXTRAS:
        i = next(i for i, c in enumerate(cenas) if c['id'] == x['depois'])
        cenas.insert(i + 1, dict(x['cena']))
    return cenas


CENAS = _insere_extras(monta())

if __name__ == '__main__':
    nchar = 0
    for c in CENAS:
        kinds = [x[0] for x in c['itens']]
        nchar += sum(len(x[1]) for x in c['itens'] if x[0] == 'n') + sum(len(x[3]) for x in c['itens'] if x[0] in ('fala', 'pensa')) + \
            sum(len(x[2]) for x in c['itens'] if x[0] == 'voz')
        print(f"{c['id']:16} jogo {c['jogo']} {c['visual']['tipo']:9} {' '.join(kinds)}")
    print(len(CENAS), 'cenas; caracteres de voz', nchar)
