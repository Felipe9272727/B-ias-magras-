# pacote.py: a medida curta da placa. Quem chama é o placa.py (tarefa pacote), e ela usa as funções dele.
# 1. os planos montam ao mesmo tempo, um processo cada, e ficam esperando o sinal (a memória da máquina diz quantos)
# 2. entram na placa os primeiros que cabem: aquecem juntos (um quadro, que não conta), cada um faz um quadro sozinho, e depois todos juntos por uma janela de tempo
# 3. para os outros entrarem saem os mais antigos; quem já foi medido fica fazendo companhia
# Planos diferentes juntos custam à placa o mesmo que o mesmo plano repetido, e assim uma montagem só serve para as duas medidas.
# SO="P1 P2 D2 b a"   CABEM= processos na placa (padrão: pela memória dela, 4,4 GB cada)   MONTA= GB da máquina por processo (8,5)   JANELA= segundos da medida junta (100)   QUANTOS="3 5" (padrão: 3 e o máximo)
import glob
vram = float((roda('nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits', capture_output=True).stdout.split() or ['0'])[0]) / 1024 if GPU == '1' else 99.
planos = os.environ.get('SO', 'P1 P2 D2 b a').split(); LIM = float(os.environ.get('LIMITE', .9 * RAM)); montam = max(1, int(LIM / float(os.environ.get('MONTA', 8.5)))); cabe = min(montam, len(planos), int(os.environ.get('CABEM', max(1, int(vram * .92 / 4.4)))))
JANELA = float(os.environ.get('JANELA', 100)); COMECO = dict(P1=60, P2=180, P3=270, P4=449, D2=850, D1=60, a=88, b=268); G = f'{SA}/pacote'; os.makedirs(G, exist_ok=True)
diz(f'PACOTE: placa com {vram:.0f} GB, até {cabe} processos nela; até {montam} montados na máquina; planos', planos); P, quem, feitos, tentou, aberto, tab = {}, {}, {}, {}, {}, {}; espera = planos[:]; na_placa = []; medidos = set()
uso = open(f'{G}/placa.txt', 'w'); olho = sp.Popen('nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits -l 1 | while read -r l; do echo "$(date +%s) $l"; done', shell=True, stdout=uso) if GPU == '1' else None


class Acabou(Exception): pass
def placa_entre(a, b):
    """ocupação média (%) e pico de memória (GB) da placa entre dois instantes"""
    L = [l.replace(',', ' ').split() for l in open(f'{G}/placa.txt')]; L = [(float(x[1]), float(x[2])) for x in L if len(x) == 3 and a <= float(x[0]) <= b]; return (sum(x[0] for x in L) / len(L), max(x[1] for x in L) / 1024) if L else (0., 0.)
def tem(n, x): return os.path.exists(f'{G}/{n}_{x}')
def vivo(n): return n in P and P[n].poll() is None
def registro(n): return open(f'{G}/{n}.log', errors='ignore').read() if os.path.exists(f'{G}/{n}.log') else ''
def mata(n):
    if vivo(n): quem.get(n) and sp.run(['kill', '-9', str(quem[n])]); P[n].kill(); P[n].wait()
def turma(n): return 'praia' if n in 'ab' else 'costa' if n == 'P1' or n[0] == 'D' else n          # quem baixa as mesmas peças
def abre(n):
    [os.remove(f) for f in glob.glob(f'{G}/{n}_*')]; d = f'{G}/q_{n}'; os.makedirs(d, exist_ok=True); q = f'{COMECO[n]}-{COMECO[n] + 29}'; feitos[n] = 0; quem.pop(n, 0); tentou[n] = tentou.get(n, 0) + 1; aberto[n] = time.time()
    x = f'gpu={os.environ.get("MOTOR", GPU) if GPU == "1" else GPU} nome={n} saida={d} sinal={G}/{n} refaz=1 formato=png {tamanho(n)} > {G}/{n}.log 2>&1'
    P[n] = sp.Popen(f'{praia(q)} {x}' if n in 'ab' else f'cd {R} && exec {BL} -b --python-exit-code 7 -P {L}/render.py -- {base} plano={n} quadros={q} ' + ('cameras=luz/cameras_demo.py ' if n[0] == 'D' else '') + ('corpo=nenhum ' if n == 'D2' else '') + x, shell=True, executable='/bin/bash')
def cuida():
    """chamada em toda espera: abre quem falta, encerra o último aberto se a máquina for encher, e para tudo no fim do tempo. Devolve a memória somada"""
    global montam
    if TETO and time.time() - T0 > TETO: raise Acabou
    v = [n for n in P if vivo(n)]
    for n in v:
        if not quem.get(n): quem[n] = familia(P[n].pid)
    soma = sum(memoria(quem[n]) for n in v if quem.get(n))
    if soma > LIM: n = max(v, key=aberto.get); mata(n); montam = max(1, len(v) - 1); diz(f'ERRO {n}: a soma passou de {LIM:.0f} GB; encerrado', '' if tentou[n] > 1 else 'e volta quando houver lugar'); tentou[n] < 2 and espera.insert(0, n); return soma
    vagas = montam - len([m for m in P if vivo(m)]); espera.sort(key=planos.index)               # quem voltou para a fila retoma o seu lugar
    for n in espera[:max(vagas, 0)]:                                                                # quem ainda não pode abrir guarda o lugar: a ordem do pedido vale
        if all(re.search('praia pronta|CENA PRONTA|PRAIA fora', registro(m)) for m in P if vivo(m) and turma(m) == turma(n)): espera.remove(n); abre(n)          # dois não baixam a mesma peça ao mesmo tempo
    return soma
def faz(n): k = feitos[n]; feitos[n] += 1; open(f'{G}/{n}_vai{k}', 'w').close(); return k
def tempo(n, k): return os.path.getmtime(f'{G}/{n}_fim{k}') - os.path.getmtime(f'{G}/{n}_vai{k}')


try:
    while True:
        falta = [n for n in planos if n not in medidos and (n in espera or vivo(n))]; na_placa = [m for m in na_placa if vivo(m)]
        if not falta: break
        cabe = min(cabe, montam); novos = falta[:cabe]
        while na_placa and len(na_placa) + len(novos) > cabe: mata(na_placa.pop(0))
        while any(n in espera or vivo(n) and not tem(n, 'pronto') for n in novos):
            de_pe = [m for m in P if vivo(m)]
            if len(de_pe) >= montam and any(n in espera for n in novos):                            # a máquina está cheia e falta abrir alguém deste grupo
                if na_placa: mata(na_placa.pop(0))
                elif any(n in de_pe for n in novos): novos = [n for n in novos if n not in espera]; continue
                else: m = max(de_pe, key=aberto.get); mata(m); tentou[m] -= 1; espera.append(m)
            cuida(); time.sleep(.5)
        diz('MONTADOS:', {n: '%.0f s, %.1f GB' % (os.path.getmtime(f'{G}/{n}_pronto') - aberto[n], memoria(quem.get(n, 0))) if tem(n, 'pronto') else 'caiu' for n in novos}); [diz('NÃO MONTOU', n, registro(n)[-700:]) for n in novos if not tem(n, 'pronto')]
        novos = [n for n in novos if vivo(n)]; na_placa += novos; ab = {n: faz(n) for n in novos}; a = time.time()
        if os.environ.get('DERRUBA') in novos and tentou[os.environ['DERRUBA']] == 1: time.sleep(1); mata(os.environ['DERRUBA']); open(f'{G}/{os.environ["DERRUBA"]}.log', 'a').write('\nensaio: Out of memory\n')          # só no ensaio: finge que a placa encheu
        while any(vivo(n) and not tem(n, f'fim{k}') for n, k in ab.items()): cuida(); time.sleep(.1)
        u, v = placa_entre(a, time.time()); diz(f'AQUECIDOS juntos em {time.time() - a:.0f} s; placa ocupada {u:.0f}%, {v:.1f} GB')
        for n in [n for n in novos if not vivo(n)]:
            e = re.findall(r'(?i)[^\n]*(?:out of memory|out of gpu|failed to allocate)[^\n]*', registro(n)); diz('CAIU', n, '| ' + e[0][:160] if e else registro(n)[-500:]); novos.remove(n); na_placa.remove(n)
            if e and tentou[n] < 2 and na_placa: cabe = len(na_placa); espera.append(n); diz(f'na placa cabem {cabe}; {n} volta depois')
        for n in novos:
            if not vivo(n): continue
            k = faz(n); a = time.time()
            while vivo(n) and not tem(n, f'fim{k}'): cuida(); time.sleep(.05)
            if tem(n, f'fim{k}'): tab.setdefault(n, {})[1] = tempo(n, k); u, v = placa_entre(a, time.time()); diz(f'SOZINHO {n}: {tempo(n, k):.1f} s no quadro; placa ocupada {u:.0f}% do tempo')
        g = [n for n in na_placa if vivo(n)]
        for j in sorted({int(x) for x in os.environ.get('QUANTOS', f'{len(g)} {0 if medidos else 3}').split() if 1 < int(x) <= len(g)}):
            h = g[:j]; a = time.time(); ab = {n: faz(n) for n in h}; D = {n: [] for n in h}
            while any(vivo(n) and k is not None for n, k in ab.items()):
                soma = cuida()
                for n, k in ab.items():
                    if k is not None and tem(n, f'fim{k}'): D[n].append((os.path.getmtime(f'{G}/{n}_fim{k}'), tempo(n, k))); ab[n] = faz(n) if time.time() - a < JANELA and feitos[n] < 29 else None
                time.sleep(.05)
            b = min((max(x[0] for x in D[n]) for n in h if D[n]), default=time.time()); cheio = {n: [x[1] for x in D[n] if x[0] <= b + .5] or [x[1] for x in D[n][:1]] for n in h}; u, v = placa_entre(a, b)          # só contam os quadros feitos com todos ainda trabalhando
            for n, c in cheio.items():
                if c: tab.setdefault(n, {})[j] = sum(c) / len(c)
            diz(f'JUNTOS {j} ({" ".join(h)}): {sum(60 * len(c) / sum(c) for c in cheio.values() if c):.2f} quadros por minuto na placa; placa ocupada {u:.0f}%, {v:.1f} GB; máquina {soma:.1f} GB; segundos por quadro', {n: [round(x, 1) for x in c] for n, c in cheio.items()})
        medidos |= set(novos)
except Acabou: diz('O TEMPO ACABOU: o que não está na tabela não foi medido')
finally:
    [mata(n) for n in P]
    if olho: roda(f'pkill -P {olho.pid}'); olho.kill()
for n in P:
    for x in os.listdir(f'{G}/q_{n}'): x != f'q{COMECO[n] + 1:05d}.png' and os.remove(f'{G}/q_{n}/{x}')          # fica um quadro de cada plano, para comparar com o do GitHub
    m = re.search(r'PRONTO para.*', registro(n)); diz(n, m[0][:160] if m else 'NÃO MONTOU')
K = sorted({k for v in tab.values() for k in v}); diz('TABELA segundos por quadro em cada processo | plano | ' + ' | '.join(f'{k} na placa' for k in K))
for n in planos: diz('TABELA', n, '|', ' | '.join('%.1f' % tab.get(n, {})[k] if k in tab.get(n, {}) else '-' for k in K))
roda(f'cd {SA} && rm -f ../luz_pacote.zip && zip -q -r ../luz_pacote.zip pacote')
