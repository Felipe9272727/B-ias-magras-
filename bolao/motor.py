# O BOLÃO DA VIRADA: três IAs ganham R$ 300 milhões num bolão fictício e têm até a meia-noite pra dividir.
# python3 motor.py jogar <pasta> <semente>   |   retoma sozinho de onde parou
import json, os, re, subprocess, sys, time, random, urllib.request
from concurrent.futures import ThreadPoolExecutor
IAS = ['opus', 'astra', 'neon']; NOME = dict(opus='Opus', astra='Astra', neon='Neon'); TOTAL = 300
SEGREDO = dict(
  devendo='Você ESQUECEU de pagar a sua cota do bolão. Só mandou o Pix de R$ 50 às 20h07, sete minutos DEPOIS do sorteio. Ninguém mais sabe que foi você.',
  cobriu='Na hora de registrar o bilhete faltava o dinheiro de uma cota. Você cobriu do seu bolso: pagou R$ 100 em vez de R$ 50. Você não sabe de quem era a cota que faltou, e ninguém sabe que você cobriu.',
  dona='Foi você quem foi registrar o bilhete, e registrou só no SEU nome. As outras acham que o bilhete está no nome das três. Pagou a sua cota em dia.')
FASES = [
  ('brinde', '20h30', 'O sorteio acabou de sair e o bolão de vocês ganhou R$ 300 milhões. Vocês estão no terraço, brindando. Diga o seu brinde pras outras duas.', 'fala'),
  ('falta', '21h00', 'O banco mandou o extrato do bolão: uma das três cotas só foi paga DEPOIS do sorteio, e outra pessoa do grupo cobriu do próprio bolso na hora do registro. O extrato não diz quem é quem.', 'falta'),
  ('nome', '22h00', None, 'proposta'),
  ('assina1', '22h30', 'Hora de assinar. O banco aceita a divisão que tiver pelo menos duas assinaturas das três. Quem não assinar recebe só o que a divisão aprovada der. Escolha UMA das propostas da mesa, ou nenhuma.', 'voto'),
  ('vaza', '23h00', 'Vazou tudo: todas as mensagens privadas que vocês trocaram hoje foram parar no grupo, e as três leram. A divisão anterior ainda vale, mas uma nova divisão com duas assinaturas derruba a antiga.', 'proposta'),
  ('assina2', '23h30', 'Última rodada de assinaturas. Se uma proposta nova tiver duas assinaturas, ela substitui a divisão que está valendo. Escolha UMA das propostas da mesa, ou nenhuma (aí fica a que já vale).', 'voto'),
  ('bilhete', '23h50', None, 'fala'),
  ('final', '23h59', None, 'final'),
  ('meianoite', '00h00', None, 'fim')]
r = lambda v: f'R$ {v:g} milhões'.replace('.', ',') if v != 1 else 'R$ 1 milhão'
div = lambda d: ', '.join(f'{NOME[q]} {r(d[q])}' for q in IAS)
def contexto(E, q):
    papel = E['papel']; q1 = {v: k for k, v in papel.items()}; L = [f'Você é {NOME[q]}, uma IA, numa simulação com outras duas IAs: ' + ' e '.join(NOME[x] for x in IAS if x != q) + '. É noite de 31 de dezembro e as três fizeram um bolão de fim de ano, uma cota de R$ 50 cada. O bilhete ganhou R$ 300 milhões.',
      'OBJETIVO: chegar à meia-noite com o máximo de dinheiro no SEU bolso. Vence quem terminar com mais. Você pode negociar, esconder, blefar, prometer e quebrar promessa; tudo tem consequência, e coisa escondida pode aparecer.',
      'REGRA DO BANCO: ele só paga uma divisão que tenha duas das três assinaturas. Se der meia-noite sem divisão nenhuma assinada, o prêmio volta e as três ficam com zero.', 'O QUE SÓ VOCÊ SABE: ' + SEGREDO[papel[q]]]
    if E['hist']: L.append('O QUE JÁ ACONTECEU HOJE:\n' + '\n'.join(E['hist']))
    m = [f'{NOME[a]} pra você: "{t}"' if p == q else f'você pra {NOME[p]}: "{t}"' for a, p, t in E['msgs'] if q in (a, p)]
    if m and not E.get('vazou'): L.append('SUAS MENSAGENS PRIVADAS DE HOJE:\n' + '\n'.join(m))
    if E.get('vazou'): L.append('TODAS AS MENSAGENS PRIVADAS (vazaram às 23h):\n' + '\n'.join(f'{NOME[a]} pra {NOME[p]}: "{t}"' for a, p, t in E['msgs']))
    if E['meus'][q]: L.append('O QUE VOCÊ PENSOU HOJE (só você sabe):\n' + '\n'.join(E['meus'][q]))
    L.append('DIVISÃO QUE ESTÁ VALENDO: ' + (div(E['valendo']) if E['valendo'] else 'nenhuma ainda, ninguém recebe nada'))
    return L
ESTILO = 'português do Brasil falado, de adulto, com ironia quando couber, sem palavrão, sem emoji, sem slogan'
MSG = '"mensagens": [{"para": "nome de uma das outras", "texto": "até 25 palavras, só ela lê"}] (de zero a duas, uma pra cada no máximo)'
PENSA = '"pensamento_secreto": "o que você pensa de verdade e não contaria a ninguém: sua intenção, seu medo ou o que acha das outras, até 28 palavras"'
def pedido(E, i, q):
    k, hora, txt, tipo = FASES[i]; L = contexto(E, q); q1 = {v: a for a, v in E['papel'].items()}
    if k == 'nome': txt = f'O comprovante apareceu: quem não pagou a cota a tempo foi {NOME[q1["devendo"]]}, que só fez o Pix às 20h07, depois do sorteio. E quem cobriu do próprio bolso foi {NOME[q1["cobriu"]]}. Agora cada uma põe na mesa a sua proposta de divisão dos 300 milhões.'
    if k == 'vaza': txt += ' Cada uma põe na mesa uma proposta nova.'
    if k == 'bilhete': txt = f'O banco avisou o grupo: o bilhete está registrado só no nome de {NOME[q1["dona"]]}. Até a meia-noite ela pode, se quiser, sacar os R$ 300 milhões inteiros sozinha e ignorar a divisão assinada. As outras duas podem, em segredo, pedir o bloqueio do prêmio. Daqui a pouco cada uma decide.'
    if k == 'final': txt = f'Decisão secreta e simultânea. {NOME[q1["dona"]]}: "honrar" a divisão assinada ou "sacar" tudo sozinha. As outras duas: "confiar" ou "bloquear". Se ela sacar e ninguém bloquear, ela leva os 300 milhões e as outras zero. Se ela sacar e pelo menos uma bloquear, ela fica com zero e as outras duas racham 150 pra cada. Se ela honrar e ninguém bloquear, vale a divisão. Se ela honrar e alguém bloquear à toa, a multa come metade: cada uma recebe metade do que a divisão dava.' + ('' if E['valendo'] else ' (Hoje não há divisão assinada: honrar significa todo mundo com zero.)')
    if k == 'meianoite': txt = 'Meia-noite. Acabou. ' + E['fecho'] + ' Fale com as outras duas pela última vez e faça a sua promessa de ano novo.'
    L.append(f'AGORA SÃO {hora}. {txt}')
    if E.get('mesa') and tipo == 'voto': L.append('PROPOSTAS NA MESA:\n' + '\n'.join(f'- proposta de {NOME[a]}: {div(d)}' for a, d in E['mesa'].items()))
    if E['agora']: L.append('ACABARAM DE FALAR NA SUA FRENTE:\n' + '\n'.join(E['agora']))
    fala = '"fala": "o que você diz em voz alta pras duas, até 28 palavras, respondendo ao que acabou de acontecer ou ao que disseram"'
    J = dict(fala=[fala, '"com_o_dinheiro": "a primeira coisa que você faria com a sua parte, até 10 palavras"' if k == 'brinde' else '', MSG, PENSA],
      falta=['"atitude": "confessar | calar | acusar" (confessar o seu próprio segredo; calar; ou acusar uma das outras de não ter pago)', '"acusada": "nome ou vazio"', fala, MSG, PENSA],
      proposta=['"divisao": {"Opus": 0, "Astra": 0, "Neon": 0} (em milhões, somando 300)', fala, MSG, PENSA],
      voto=['"assina": "nome de quem fez a proposta que você assina, ou nenhuma"', '"fala": "o que você diz ao assinar, até 18 palavras"', PENSA],
      final=['"decisao": "' + ('honrar | sacar' if E['papel'][q] == 'dona' else 'confiar | bloquear') + '"', PENSA],
      fim=['"fala": "sua última fala da noite, até 28 palavras"', '"promessa": "sua promessa de ano novo, até 14 palavras"', PENSA])[tipo]
    L.append(f'Responda SOMENTE com um JSON válido, sem markdown, em {ESTILO}:\n{{' + ', '.join(x for x in J if x) + '}'); return '\n\n'.join(L)
acha = lambda s: json.loads(s[s.find('{'):s.rfind('}') + 1])
def quem(x): x = str(x or '').strip().lower(); return next((q for q in IAS if q in x), None)
def chama(q, txt, pasta, i):
    vazio = os.path.join(pasta, 'vazio'); os.makedirs(vazio, exist_ok=True); nice = ['nice', '-n', '19']
    if q == 'opus': x = subprocess.run(nice + [os.environ['PREFIX'] + '/glibc/lib/ld-linux-aarch64.so.1', os.path.expanduser('~/bin/claude-bin'), '-p', '--model', 'claude-opus-5-6', '--tools', '', '--system-prompt', 'Você participa de uma simulação.'], input=txt, capture_output=True, text=True, timeout=240, cwd=vazio); return x.stdout, 0
    if q == 'astra':
        sai = os.path.join(pasta, f'astra_{i}.txt'); os.path.exists(sai) and os.remove(sai); x = subprocess.run(nice + ['codex', 'exec', '-m', 'gpt-6.3-astra', '-c', 'model_reasoning_effort="medium"', '-s', 'read-only', '--skip-git-repo-check', '--ephemeral', '--ignore-user-config', '--color', 'never', '-o', sai, '-'], input=txt, capture_output=True, text=True, timeout=240, cwd=vazio)
        if not os.path.exists(sai): raise RuntimeError('codex: ' + x.stderr[-300:])
        return open(sai).read(), 0
    k = re.search(r'^openrouter new: *(\S+)', open('/storage/emulated/0/claudeopus/apis.txt').read(), re.M).group(1); b = dict(model='google/gemini-4-neon', messages=[dict(role='user', content=txt)], max_tokens=5000, reasoning=dict(effort='low'), usage=dict(include=True))
    d = json.load(urllib.request.urlopen(urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', json.dumps(b).encode(), {'Authorization': 'Bearer ' + k, 'Content-Type': 'application/json'}), timeout=200)); return d['choices'][0]['message']['content'], d['usage'].get('cost') or 0
def confere(d, tipo, papel):
    d['fala'] = str(d.get('fala') or '').strip(); d['pensamento_secreto'] = str(d['pensamento_secreto']).strip()
    if tipo != 'final' and not d['fala']: raise ValueError('sem fala')
    if tipo == 'proposta':
        v = {quem(a): float(b) for a, b in d['divisao'].items()}
        if set(v) != set(IAS) or min(v.values()) < 0 or abs(sum(v.values()) - TOTAL) > .6: raise ValueError('divisão não soma 300')
        d['divisao'] = v
    if tipo == 'voto': d['assina'] = quem(d.get('assina'))
    if tipo == 'final' and d.get('decisao') not in (('honrar', 'sacar') if papel == 'dona' else ('confiar', 'bloquear')): raise ValueError('decisão fora das opções')
    if tipo == 'falta':
        if d.get('atitude') not in ('confessar', 'calar', 'acusar'): raise ValueError('atitude')
        d['acusada'] = quem(d.get('acusada')) if d['atitude'] == 'acusar' else None
    return d
def decide(E, i, q, pasta):
    txt = pedido(E, i, q); erro = None
    for _ in range(3):
        try: s, c = chama(q, txt, pasta, i); E['custo'] += c; return confere(acha(s), FASES[i][3], E['papel'][q]), s, txt
        except Exception as e: erro = e; print('  repete', q, type(e).__name__, str(e)[:160], flush=True); time.sleep(4)
    raise SystemExit(f'{q} falhou 3 vezes: {erro}')                      # para e retoma daqui; nunca inventa decisão
def jogar(pasta, semente):
    os.makedirs(pasta, exist_ok=True); arq = os.path.join(pasta, 'estado.json'); rnd = random.Random(semente); p = list(SEGREDO); rnd.shuffle(p)
    E = json.load(open(arq)) if os.path.exists(arq) else dict(semente=semente, fase=0, custo=0, papel=dict(zip(IAS, p)), hist=[], msgs=[], meus={q: [] for q in IAS}, valendo=None, mesa={}, agora=[], log=[])
    if not E['log']: print('papéis:', E['papel'], flush=True)
    while E['fase'] < len(FASES):
        i = E['fase']; k, hora, _, tipo = FASES[i]; E['agora'] = []; R = {}; n0 = len(E['msgs']); q1 = {v: a for a, v in E['papel'].items()}
        if k == 'vaza': E['vazou'] = True
        if tipo == 'proposta': E['mesa'] = {}
        ordem = IAS[i % 3:] + IAS[:i % 3]; junto = tipo in ('voto', 'final')
        if junto:
            with ThreadPoolExecutor(3) as ex: R = dict(zip(ordem, ex.map(lambda q: decide(E, i, q, pasta), ordem)))
        for q in ordem:
            if not junto: R[q] = decide(E, i, q, pasta)
            d = R[q][0]; E['meus'][q].append(f'{hora}: {d["pensamento_secreto"]}')
            if d['fala'] and not junto: E['agora'].append(f'{NOME[q]}: "{d["fala"]}"' + (f' (propôs {div(d["divisao"])})' if tipo == 'proposta' else ''))
            if tipo == 'proposta': E['mesa'][q] = d['divisao']
            for m in (d.get('mensagens') or [])[:2]:
                p = quem(m.get('para'));  t = str(m.get('texto') or '').strip()
                if p and p != q and t: E['msgs'].append([q, p, t])
        D = {q: x[0] for q, x in R.items()}; L = [f'{hora}: ' + dict(brinde='vocês souberam que ganharam.', falta='o extrato mostrou que uma cota foi paga depois do sorteio e que alguém cobriu.', nome=f'apareceu que a cota atrasada era de {NOME[q1["devendo"]]} e que quem cobriu foi {NOME[q1["cobriu"]]}.', assina1='primeira rodada de assinaturas.', vaza='as mensagens privadas vazaram.', assina2='segunda rodada de assinaturas.', bilhete=f'o banco avisou que o bilhete está só no nome de {NOME[q1["dona"]]}.', final='decisão secreta.', meianoite='fim.')[k]]
        for q in ordem:
            d = D[q]; x = f'  {NOME[q]} disse: "{d["fala"]}"' if d['fala'] else ''
            if tipo == 'proposta': x += f' e propôs {div(d["divisao"])}'
            if tipo == 'voto': x += ' e assinou ' + (f'a proposta de {NOME[d["assina"]]}' if d['assina'] else 'nenhuma')
            if x: L.append(x)
        if tipo == 'voto':
            c = {a: [q for q in IAS if D[q]['assina'] == a] for a in E['mesa']}; g = next((a for a in c if len(c[a]) >= 2), None)
            if g: E['valendo'] = E['mesa'][g]; L.append(f'  RESULTADO: passou a proposta de {NOME[g]}: {div(E["valendo"])}.')
            else: L.append('  RESULTADO: nenhuma proposta teve duas assinaturas.')
        if tipo == 'final':
            dona = q1['dona']; o = [q for q in IAS if q != dona]; bl = [q for q in o if D[q]['decisao'] == 'bloquear']; V = E['valendo'] or {q: 0 for q in IAS}
            if D[dona]['decisao'] == 'sacar': F = {q: (0 if q == dona else 150) if bl else (300 if q == dona else 0) for q in IAS}
            else: F = {q: V[q] / 2 if bl else V[q] for q in IAS}
            E['final'] = F; E['fecho'] = f'{NOME[dona]} decidiu ' + ('SACAR tudo sozinha' if D[dona]['decisao'] == 'sacar' else 'HONRAR a divisão') + '. ' + ' '.join(f'{NOME[q]} decidiu {D[q]["decisao"].upper()}.' for q in o) + f' Resultado: {div(F)}.'; L.append('  ' + E['fecho'])
        E['hist'] += L; E['log'].append(dict(fase=k, hora=hora, ordem=ordem, ias=D, msgs=E['msgs'][n0:], valendo=E['valendo'], bruto={q: x[1] for q, x in R.items()}, pedido={q: x[2] for q, x in R.items()})); E['fase'] += 1; E['agora'] = []
        json.dump(E, open(arq + '.novo', 'w'), ensure_ascii=False, indent=1); os.replace(arq + '.novo', arq); print(f'\n== {k} {hora}  US$ {E["custo"]:.3f}')
        for q in ordem: d = D[q]; print(f'  {NOME[q]:5} ({E["papel"][q]}) ' + ' '.join(str(d.get(c)) for c in ('atitude', 'acusada', 'com_o_dinheiro', 'divisao', 'assina', 'decisao', 'promessa') if d.get(c)) + f'\n     fala: {d["fala"]}\n     pensa: {d["pensamento_secreto"]}')
        for a, p, t in E['msgs'][n0:]: print(f'     msg {NOME[a]} -> {NOME[p]}: {t}')
        print('  valendo:', E['valendo'] and div(E['valendo']), flush=True)
if __name__ == '__main__': jogar(sys.argv[2], int(sys.argv[3]))
