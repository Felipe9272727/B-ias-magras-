# placa.py: o pedido único do bloco luz para a placa do Colab (T4). Quem roda é o integrador, DENTRO do Colab, sempre num commit fixo:
#   C=<commit de 40 letras>; curl -fsSL https://raw.githubusercontent.com/Felipe9272727/B-ias-magras-/$C/video/etapa1/luz/placa.py | COMMIT=$C python3 - custo
# Só baixa coisa pública: o Blender oficial, este repositório no COMMIT, os blocos e insumos de blocos.txt. Não usa nem pede chave.
# tarefas:  custo     medida curta: 2 quadros de cada plano (P3, P4, P1, P2), 1080 linhas, 64 amostras: segundos por quadro, memória da máquina e da placa, um zip por plano, e a previsão de T1, T2, T3 e da Cena A
#           detalhe   o que mais pesa no quadro (P3)
#           T1 T2 T3  os três testes curtos do tempo.json, 960x540, 30 por segundo, com desfoque: sai um .mp4 e uma folha de cada
#           igual     4 quadros iguais aos do GitHub, para o confere.py
#           fluidez   30 com desfoque x 60 nativo x 60 interpolado, 2 s, 1080 linhas
#           medida    bicho vestido em P1 e P2 (CORPO= e CORPO2= os dois modos de pele), D2, e os planos a (64 contra 32 amostras) e b: memória e segundos por quadro. Use TETO=80
#           pacote    a medida curta (até 25 min, com TETO=25): P1 P2 D2 b a, cada um sozinho e depois juntos: segundos por quadro, quadros por minuto, ocupação e memória da placa. CABEM= processos por vez (padrão: pela memória da placa)
#           juntos    o mesmo plano (SO=P1) com 1, 2 e 3 processos na mesma placa: quadros por minuto
#           demo      a demo em 1080 linhas, um processo por plano: SO="P1 P2 P3 P4" (padrão), "D2 b", "a", ou com quadros "P2:170-222". A cada 30 quadros sai um vídeo em /content/partes: baixe durante a sessão. Caiu? falta.py diz o SO que falta
#                     PLANOS=4: quatro planos ao mesmo tempo, e quando um acaba o próximo da fila já entra: a montagem de um não deixa a placa parada. SO="D2*2 P4*2 a P1" diz quantos processos vão em cada plano (sem o *, vale JUNTOS). Ponha os planos maiores primeiro
# variáveis: CORPO= MOV= ESQ= trocam as peças travadas; CASA= outra pasta no lugar de /content; GPU=0 é o ensaio sem placa (quadro pequeno)      MOTOR=optix|cuda obriga um (sem ele: OptiX, e CUDA se não houver)      JUNTOS=2 processos por plano na demo      LIMITE= GB (padrão: 80% da máquina)      resultado: /content/luz_<plano>.zip e /content/saida_luz.zip
import json, os, re, subprocess as sp, sys, time
T0 = time.time(); COMMIT = os.environ.get('COMMIT', ''); CASA = os.environ.get('CASA', '/content'); GPU = os.environ.get('GPU', '1'); R, PH, SA, BL = (f'{CASA}/{x}' for x in ('r1', 'ph', 'saida', 'blender/blender')); tarefas = sys.argv[1:] or ['custo']
def roda(c, **k): return sp.run(c, shell=True, text=True, executable='/bin/bash', **k)
def diz(*a): print('[%5.0f s]' % (time.time() - T0), *a, flush=True)
if not re.fullmatch('[0-9a-f]{40}', COMMIT): sys.exit('ERRO: falta COMMIT=<as 40 letras do commit>; não rodo no topo do ramo')
if GPU == '1' and roda('nvidia-smi > /dev/null 2>&1').returncode: sys.exit('ERRO: esta máquina está sem placa')
diz(roda('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; nproc; free -g | sed -n 2p', capture_output=True).stdout.replace('\n', ' | ')); os.makedirs(PH, exist_ok=True); os.makedirs(SA, exist_ok=True)
if not os.path.exists(BL): roda('apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6 zip ffmpeg > /dev/null 2>&1; mkdir -p {C}/blender; for u in https://download.blender.org/release https://mirrors.ocf.berkeley.edu/blender/release https://ftp.nluug.nl/pub/graphics/blender/release; do curl -fsSL --retry 3 $u/Blender4.2/blender-4.2.3-linux-x64.tar.xz | tar xJ -C {C}/blender --strip-components=1 && break; done'.replace('{C}', CASA), check=True)
if not os.path.exists(R): roda(f'git clone -q --depth 1 --filter=blob:none --sparse --no-checkout https://github.com/Felipe9272727/B-ias-magras-.git {R} && cd {R} && git sparse-checkout set --no-cone /video/etapa1/', check=True)
roda(f'cd {R} && git fetch -q --depth 1 --filter=blob:none origin {COMMIT} && git checkout -q -f {COMMIT}', check=True); diz('commit', COMMIT[:7], '|', ' | '.join(l.strip() for l in open(f'{R}/video/etapa1/luz/blocos.txt') if l[0] != '#'))
os.environ.update(PH=PH, SAIDA=SA, BLENDER=BL); L = f'{R}/video/etapa1/luz'; os.environ.setdefault('CENA', 'luz/cena_a.py'); os.environ.setdefault('MOV', 'cenaA.npz'); os.environ.setdefault('CORPO', re.search(r'^boneco (\S+)', open(f'{L}/blocos.txt').read(), re.M)[1]); base = ' '.join(f'{k.lower()}={os.environ[k]}' for k in ('MOV', 'CENA', 'CAMERAS', 'CORPO') if os.environ.get(k)); diz('pronto')
if 'cena_a.py' in os.environ.get('CENA', ''): diz(roda(f'cd {R} && bash {L}/traz.sh 2>&1 | tail -8', capture_output=True).stdout.strip().replace('\n', ' | '))
for c in sorted({os.environ['CORPO'], os.environ.get('CORPO2', '')}):
    if c.endswith('.blend') and not os.path.exists(f'{PH}/{c}'): roda(f'curl -fsSL --retry 4 -o {PH}/_{c} https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/{c} && mv {PH}/_{c} {PH}/{c}', check=True); diz('BICHO', c, os.path.getsize(f'{PH}/{c}') >> 20, 'MB')
    if c.startswith('taru_'): r = roda(f'bash {L}/traz_taru.sh {c} 2>&1 | tail -4', capture_output=True); diz(c, r.stdout.strip().replace('\n', ' | '))


RAM = int(re.search(r'MemTotal:\s+(\d+)', open('/proc/meminfo').read())[1]) / 2 ** 20; LIMITE = float(os.environ.get('LIMITE', .8 * RAM)); TETO = float(os.environ.get('TETO', 0)) * 60                # TETO=80: nada começa nem continua depois de 80 minutos de sessão, para dar tempo de baixar tudo
diz(f'máquina com {RAM:.0f} GB e {os.cpu_count()} processadores; encerro um processo se passar de {LIMITE:.1f} GB somando todos')
def familia(p):
    """o Blender de cada pedido (o próprio processo, ou o neto de quem chamou por um .sh)"""
    try:
        if open(f'/proc/{p}/comm').read().strip() == 'blender': return p
    except OSError: return 0
    for f in sp.run(['pgrep', '-P', str(p)], capture_output=True, text=True).stdout.split():
        b = familia(int(f))
        if b: return b
    return 0
def memoria(p):
    try: return int(re.search(r'VmRSS:\s+(\d+)', open(f'/proc/{p}/status').read())[1]) / 2 ** 20
    except (OSError, TypeError): return 0.
import threading
FILA = []; TRAVA = threading.Lock(); TRAVA_ZIP = threading.Lock(); TRAVA_PRAIA = threading.RLock(); SEM_ESPACO = set(); PLANOS = int(os.environ.get('PLANOS', 1))                # FILA: todos os processos abertos, do mais velho para o mais novo. SEM_ESPACO: quem saiu por falta de memória
def vigia(ps, nome):
    """olha a memória 5 vezes por segundo e encerra o Blender mais novo antes de a máquina cair (o Colab não tem troca). Devolve o pico da soma em GB"""
    pico = 0.; quem = {}
    while any(p.poll() is None for p in ps):
        vivos = [p for p in ps if p.poll() is None]
        for p in vivos:
            if not quem.get(p.pid): quem[p.pid] = familia(p.pid)
        with TRAVA:
            FILA[:] = [(p, b or familia(p.pid), m) for p, b, m in FILA if p.poll() is None]; g = sum(memoria(b) for p, b, m in FILA if b); novo = FILA[-1] if FILA else None
            if g > LIMITE and novo: SEM_ESPACO.add(novo[2])
            if g > LIMITE and novo and novo[0] not in vivos: novo[1] and sp.run(['kill', '-9', str(novo[1])]); novo[0].kill(); FILA.pop(); diz(f'ERRO {novo[2]}: a soma de todos passou de {LIMITE:.1f} GB; encerrei o mais novo, e o que faltou dele volta depois'); continue
        pico = max(pico, g); fim = TETO and time.time() - T0 > TETO; motivo = 'acabou o tempo da sessão' if fim else f'a soma passou de {LIMITE:.1f} GB' if g > LIMITE else ''
        for p in () if not motivo else vivos if fim else vivos[-1:]: quem[p.pid] and sp.run(['kill', '-9', str(quem[p.pid])]); p.kill(); p.wait(); diz(f'ERRO {nome}: {motivo}; encerrei um processo e a sessão continua')
        time.sleep(.2)
    return pico
def guarda(nome=''):
  with TRAVA_ZIP: roda(f'cd {SA} && rm -f ../saida_luz.zip && zip -q -0 -r ../saida_luz.zip . -x "demo_*/*" "quadros/*" > /dev/null 2>&1' + (f' && rm -f ../luz_{nome}.zip && zip -q -0 -r ../luz_{nome}.zip {nome}' if nome else ''))


def render(nome, args, mostra='MEDIDA|AVISO|Error|CAMERA|APOIO', comando='', juntos=1, trava=None):
    """juntos=3: três processos na mesma placa, cada um com um quadro em cada três"""
    if TETO and time.time() - T0 > TETO: diz('PULOU', nome, ': acabou o tempo da sessão'); return f'{SA}/{nome}'
    d = f'{SA}/{nome}'; os.makedirs(d, exist_ok=True); t = time.time(); v = sp.Popen(GPU == '0' and f'exec sleep 9999 > {d}/placa.txt' or f'exec nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -l 2 > {d}/placa.txt', shell=True); ps = []; g = os.environ.get('MOTOR', GPU) if GPU == '1' else GPU
    for i in range(1, juntos + 1):
        a = f'gpu={g} nome={nome} saida={d}'; fim = f' > {d}/log{i if i > 1 else ""}.txt 2>&1'; c = comando.replace('demo.sh 1/1', f'demo.sh {i}/{juntos}')          # nos planos da praia a divisão é por pedaços seguidos: um ponto dela muda de um processo para outro, e alternado ele piscaria
        if not comando and juntos > 1: fim = f' passo={i}/{juntos}' + fim
        ps.append(sp.Popen(f'{c} {a} {args}{fim}' if comando else f'cd {R} && exec {BL} -b --python-exit-code 7 -P {L}/render.py -- {a} {base} {args}{fim}', shell=True, executable='/bin/bash'))
        with TRAVA: FILA.append((ps[-1], 0, nome))
        if i == 1 and (juntos > 1 or trava and PLANOS > 1):                                                                    # o primeiro baixa as peças; os outros só entram depois, senão dois gravam o mesmo arquivo
            while ps[0].poll() is None and not re.search('praia pronta|CENA PRONTA|PRAIA fora', open(f'{d}/log.txt', errors='ignore').read() if os.path.exists(f'{d}/log.txt') else ''): time.sleep(1)
        if i == 1 and trava: trava.release()
    alto = vigia(ps, nome); v.terminate(); v.wait(); usada = max([int(x) for x in open(f'{d}/placa.txt').read().split() if x.isdigit()] or [0]); diz(f'MEMORIA {nome}: máquina {alto:.1f} GB, placa {usada / 1024:.1f} GB, processos {juntos}')
    for i, p in enumerate(ps, 1):
        s = open(f'{d}/log{i if i > 1 else ""}.txt', errors='ignore').read(); m = re.search(r'PRONTO para.*', s); m and diz(f'{nome} processo {i}:', m[0][:200])
        for l in s.splitlines():
            if re.search(mostra, l): diz(l[:260])
        if p.returncode: diz('ERRO', nome, 'processo', i, p.returncode, s[-900:])
    diz(nome, 'total', round(time.time() - t), 's'); guarda(nome); return d


# as partes da demo: quadros de cada plano, e como cada um roda. Um processo por parte, sempre
PARTES = dict(P1=(1, 120), P2=(121, 222), P3=(223, 342), P4=(343, 586), D2=(593, 900), D1=(1, 150), a=(1, 180), b=(181, 300))        # P4 e D2 com as sobras da fusão
def praia(q):
    """os planos a e b: o script do bloco PRAIA, em pasta própria, com as versões que ela trava, menos o renderizador, que é o deste commit"""
    os.makedirs(f'{CASA}/ph_praia', exist_ok=True); b = f'{PH}/blocos/video/etapa1/praia/blocos.txt'; t = open(b).read(); open(b, 'w').write(re.sub(r'(?m)^luz .*$', 'luz ' + os.environ.get('LUZ_PRAIA', COMMIT), t)); return f'env -u MOV -u ESQ -u CORPO -u CENA PH={CASA}/ph_praia bash {PH}/blocos/video/etapa1/praia/demo.sh 1/1 {q}'
def parte(n, quadros, extra, nome, mostra=None, juntos=1):
    """rende um pedaço de um plano da demo. Os planos a e b são do bloco PRAIA, com as versões que ele trava, em pasta separada para não misturar com as daqui"""
    m = mostra or 'MEDIDA|AVISO|CENA PRONTA|Error|QUADRO .*0 '; q = ','.join('%d-%d' % x if x[0] != x[1] else str(x[0]) for x in quadros)
    if n in 'ab':
        TRAVA_PRAIA.acquire()
        try: return render(nome, extra, m, praia(q), juntos, TRAVA_PRAIA)
        finally:
            try: TRAVA_PRAIA.release()                                                               # só se saiu antes de soltar
            except RuntimeError: pass
    return render(nome, f'plano={n} quadros={q} ' + ('cameras=luz/cameras_demo.py ' if n[0] == 'D' else '') + ('corpo=nenhum ' if n == 'D2' else '') + extra, m, juntos=juntos)
def limpa(d):
    """quadro gravado pela metade (queda no meio da gravação) sai, para ser refeito"""
    for x in os.listdir(d):
        if x.endswith('.png') and (os.path.getsize(f'{d}/{x}') < 20000 or b'IEND' not in open(f'{d}/{x}', 'rb').read()[-16:]): os.remove(f'{d}/{x}'); diz('quadro cortado ou vazio, será refeito:', x)
def prontos(d):
    f = f'{d}/feitos.txt'; return {int(x) for x in open(f)} if os.path.exists(f) else set()
def pacotes(n, d, fim, bloco=30):
    """a cada 30 quadros seguidos prontos, um vídeo quase sem perda em /content/partes, para baixar durante a sessão. O nome diz os quadros: é dele que se retoma"""
    P = f'{CASA}/partes'; os.makedirs(P, exist_ok=True)
    while True:
        acabou = fim.is_set(); acabou and limpa(d); ja = prontos(d); tem = sorted(int(x[1:6]) for x in os.listdir(d) if re.fullmatch(r'q\d{5}\.png', x) and int(x[1:6]) not in ja and os.path.getsize(f'{d}/{x}') > 20000 and (acabou or time.time() - os.path.getmtime(f'{d}/{x}') > 10)); grupos = []          # os mais novos ainda podem estar sendo gravados
        for q in tem:
            if grupos and q == grupos[-1][-1] + 1 and len(grupos[-1]) < bloco: grupos[-1].append(q)
            else: grupos.append([q])
        for g in grupos:
            f = f'{P}/{n}_{g[0]:05d}-{g[-1]:05d}.mp4'
            if os.path.exists(f) or len(g) < bloco and not acabou: continue
            r = roda(f'ffmpeg -v error -y -framerate 30 -start_number {g[0]} -i {d}/q%05d.png -frames:v {len(g)} -c:v libx264 -preset medium -crf 10 -pix_fmt yuv420p {P}/_{n}.mp4 && mv {P}/_{n}.mp4 {f}')
            if r.returncode: diz('ERRO no pacote', f); continue
            diz('PARTE', os.path.basename(f), round(os.path.getsize(f) / 2 ** 20, 1), 'MB'); open(f'{d}/feitos.txt', 'a').write(''.join(f'{q}\n' for q in g)); [GUARDA_PNG or os.remove(f'{d}/q{q:05d}.png') for q in g]
        if acabou: return
        fim.wait(15)
GUARDA_PNG = os.environ.get('GUARDA_PNG') == '1'


RELOGIO = json.load(open(f'{R}/video/etapa1/cena_a/tempo.json'))
M = 'QUADRO |MEDIDA|VARIACAO|JUNTOS|CENA PRONTA|CHAO do plano|AVISO|Error'; G = 'res=1920x1080 amostras=64 formato=jpg refaz=1 '
if 'custo' in tarefas:                                                                               # um plano por processo, do mais leve ao mais pesado: se o último cair, os zips dos outros já estão prontos
    if GPU == '0': G = 'res=480x270 amostras=1 formato=jpg refaz=1 '
    seg, monta, areia = {}, {}, {}
    for n, q in (('P3', '318-319'), ('P4', '449-450'), ('P1', '45-46'), ('P2', '191-192')):
        t = time.time(); x = [(float(v), float(w)) for v, w in re.findall(r'QUADRO \d+ P\w+ ([\d.]+) s \(areia ([\d.]+)\)', open(render('custo_' + n, f'quadros={q} {G}', M) + '/log.txt').read())]
        if len(x) == 2: seg[n], areia[n] = x[1]; monta[n] = time.time() - t - x[1][0]
    diz('SEGUNDOS por quadro inteiro, já montado:', {k: round(v, 1) for k, v in seg.items()}, '| disso, esperando o processador mover a areia:', areia, '| montagem com o primeiro quadro:', {k: round(v) for k, v in monta.items()})
    falta = [p for p in RELOGIO['planos'] if p not in seg]
    if falta: diz('SEM PREVISÃO: faltou medir', falta)
    else:
        teste = [('T' + k[1], (v[1] - v[0]) * 30, next(p for p, (a, b) in RELOGIO['planos'].items() if a <= v[0] < b)) for k, v in RELOGIO['testes_antes_do_render_final'].items()]; cena = sum(monta[p] + (b - a) * 30 * seg[p] for p, (a, b) in RELOGIO['planos'].items())
        diz('PREVISÃO em minutos de placa (T1 a T3 são o teto: contam o tempo de 1080 linhas, e eles são em 540):', ', '.join(f'{n} até {(monta[p] + k * seg[p]) / 60:.0f}' for n, k, p in teste), '| Cena A inteira, 600 quadros:', round(cena / 60), '(montagem %d, areia no processador %d, placa o resto)' % (sum(monta.values()) / 60, sum((b - a) * 30 * areia[p] for p, (a, b) in RELOGIO['planos'].items()) / 60))
if 'detalhe' in tarefas:
    for n, a in (('P3', 'quadros=317-319 variacoes=desfoque:0,parados:0,vivos:0,amostras:32,persistente:0 '), ('P3_sem_alivio', 'quadros=317-319 alivia=0 ')): render('detalhe_' + n, a + G, M); diz(n, 'por etapa'); print(roda(f'python3 {L}/etapas.py {SA}/detalhe_{n}/log.txt', capture_output=True).stdout, flush=True)
for k, v in RELOGIO['testes_antes_do_render_final'].items():
    if k[:2] in tarefas:
        d = render(k[:2], f'quadros=s{v[0]}-{v[1]} res=960x540 amostras=32 formato=jpg', 'MEDIDA|AVISO|CENA PRONTA|Error'); roda(f'ffmpeg -v error -y -framerate 30 -start_number {round(v[0] * 30) + 1} -i {d}/q%05d.jpg -c:v libx264 -crf 15 -pix_fmt yuv420p {SA}/{k}.mp4; python3 {L}/folha.py {SA}/{k}.jpg 4 2000 $(ls {d}/q*.jpg | awk "NR%8==1"); mkdir -p {SA}/quadros; mv {d}/q*.jpg {SA}/quadros/')
if 'igual' in tarefas: [render(f'igual_{q}', f'quadros={q} res=960x540 amostras=24 formato=png conferir=1 refaz=1') for q in (46, 192, 319, 450)]          # um plano por processo: junto, o segundo plano já não sai igual
if 'fluidez' in tarefas: roda(f'cd {R} && bash {L}/fluidez.sh {os.environ.get("INICIO", "2")} 2 {base} res=1920x1080 amostras=64 2>&1 | tail -40')
if 'demo' in tarefas:                                                                                # SO="P1 P2:170-222 D2" escolhe partes e quadros (falta.py escreve essa linha); sem SO, a Cena A
    from concurrent.futures import ThreadPoolExecutor
    def plano_da_demo(w):
        j = re.search(r'[*](\d+)', w); n, _, q = re.sub(r'[*]\d+', '', w).partition(':'); qs = [(int(x.split('-')[0]), int(x.split('-')[-1])) for x in q.split(',')] if q else [PARTES[n]]; d = f'{SA}/demo_{n}'; os.makedirs(d, exist_ok=True); J = int(j[1] if j else os.environ.get('JUNTOS', 1))
        for vez in range(4):                                                                         # um processo caiu por memória? o que faltou volta com um processo a menos
            if 'demo_' + n in SEM_ESPACO:                                                            # saiu por falta de memória: espera um dos outros acabar antes de voltar
                SEM_ESPACO.discard('demo_' + n); k = len([1 for p, _, _ in list(FILA) if p.poll() is None]); diz(n, 'espera uma vaga na memória')
                while k and len([1 for p, _, _ in list(FILA) if p.poll() is None]) >= k and not (TETO and time.time() - T0 > TETO): time.sleep(3)
            limpa(d); feito = prontos(d) | {int(x[1:6]) for x in os.listdir(d) if re.fullmatch(r'q\d{5}\.png', x)}; quer = [x for a, b in qs for x in range(a, b + 1) if x not in feito]; faixas = []
            for x in quer:
                if faixas and x == faixas[-1][1] + 1: faixas[-1][1] = x
                else: faixas.append([x, x])
            if not quer: diz(n, 'está pronto'); break
            fim = threading.Event(); h = threading.Thread(target=pacotes, args=(n, d, fim), daemon=True); h.start(); parte(n, [tuple(f) for f in faixas], os.environ.get('TAMANHO', 'res=1920x1080 amostras=' + os.environ.get('AMOSTRAS', '64')) + ' formato=png', 'demo_' + n, juntos=min(max(J - vez, 1), len(quer))); fim.set(); h.join()
            if TETO and time.time() - T0 > TETO: break
    def sem_queda(w):
        try: plano_da_demo(w)
        except Exception as e: diz('ERRO no plano', w, repr(e)[:300])
    with ThreadPoolExecutor(PLANOS) as x: list(x.map(sem_queda, os.environ.get('SO', 'P1 P2 P3 P4').split()))
if 'pacote' in tarefas:
    # a medida curta: os planos montam ao mesmo tempo, um processo cada, e ficam esperando. Depois rende um por vez (dois quadros, vale o segundo) e, por fim, os primeiros k juntos por uma janela de tempo.
    # planos diferentes ao mesmo tempo custam à placa o mesmo que o mesmo plano repetido, e poupam montagem. Placa pequena: divide em grupos que caibam nela
    vram = float((roda('nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits', capture_output=True).stdout.split() or ['24000'])[0]) / 1024 if GPU == '1' else 99.; cabe = int(os.environ.get('CABEM', max(1, int(vram * .92 / 4.4)))); planos = os.environ.get('SO', 'P1 P2 D2 b a').split(); grupos = [planos[i:i + cabe] for i in range(0, len(planos), cabe)]; RES = os.environ.get('TAMANHO', 'res=1920x1080 amostras=64'); JANELA = float(os.environ.get('JANELA', 130)); LIM = float(os.environ.get('LIMITE', .9 * RAM)); COMECO = dict(P1=60, P2=180, P3=270, P4=449, D2=850, a=88, b=268); tab = {}; G = f'{SA}/pacote'; os.makedirs(G, exist_ok=True)
    diz(f'PACOTE: placa com {vram:.0f} GB, até {cabe} processos por vez; grupos', grupos); uso = open(f'{G}/placa.txt', 'w'); olho = sp.Popen("nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits -l 1 | while read -r l; do echo \"$(date +%s) $l\"; done", shell=True, stdout=uso) if GPU == '1' else None
    def placa_entre(a, b):
        L = [l.replace(',', ' ').split() for l in open(f'{G}/placa.txt')]; L = [(float(x[1]), float(x[2])) for x in L if len(x) == 3 and a <= float(x[0]) <= b]; return (sum(x[0] for x in L) / len(L), max(x[1] for x in L) / 1024) if L else (0., 0.)
    for g in grupos:
        t1 = time.time(); P = {}; feitos = {n: 0 for n in g}
        for n in g:
            S = f'{G}/{n}'; [os.remove(f) for f in __import__('glob').glob(S + '_*')]; d = f'{G}/q_{n}'; os.makedirs(d, exist_ok=True); q = f'{COMECO[n]}-{COMECO[n] + 29}'; x = f'gpu={os.environ.get("MOTOR", GPU) if GPU == "1" else GPU} nome={n} saida={d} sinal={S} refaz=1 formato=png {RES} > {G}/{n}.log 2>&1'
            P[n] = sp.Popen(f'{praia(q)} {x}' if n in 'ab' else f'cd {R} && exec {BL} -b --python-exit-code 7 -P {L}/render.py -- {base} plano={n} quadros={q} ' + ('cameras=luz/cameras_demo.py ' if n[0] == 'D' else '') + ('corpo=nenhum ' if n == 'D2' else '') + x, shell=True, executable='/bin/bash')
            if n in 'ab' and len([m for m in g if m in 'ab']) > 1:                                    # a e b baixam as mesmas peças: um de cada vez
                while P[n].poll() is None and not re.search('praia pronta|CENA PRONTA', open(f'{G}/{n}.log', errors='ignore').read()): time.sleep(1)
        quem = {}
        def tem(n, x): return os.path.exists(f'{G}/{n}_{x}')
        def vivo(n): return P[n].poll() is None
        def cuida():
            """memória e tempo: encerra o último da fila antes de a máquina cair"""
            for n in g:
                if vivo(n) and not quem.get(n): quem[n] = familia(P[n].pid)
            soma = sum(memoria(quem[n]) for n in g if vivo(n) and quem.get(n)); tarde = TETO and time.time() - T0 > TETO
            for n in (g if tarde else [m for m in g if vivo(m)][-1:] if soma > LIM else []):
                if vivo(n): quem.get(n) and sp.run(['kill', '-9', str(quem[n])]); P[n].kill(); P[n].wait(); diz(f'ERRO {n}:', 'acabou o tempo' if tarde else f'a soma passou de {LIM:.0f} GB', '; encerrado')
            return soma
        def faz(n):
            k = feitos[n]; feitos[n] += 1; open(f'{G}/{n}_vai{k}', 'w').close(); return k
        def tempo(n, k): return os.path.getmtime(f'{G}/{n}_fim{k}') - os.path.getmtime(f'{G}/{n}_vai{k}')
        while any(vivo(n) and not tem(n, 'pronto') for n in g): cuida(); time.sleep(.5)
        diz('montados juntos em %.0f s:' % (time.time() - t1), {n: (re.findall(r'plano montado em ([\d.]+) s', open(f'{G}/{n}.log', errors='ignore').read()) or ['caiu'])[0] for n in g}, '| memória somada %.1f GB' % cuida())
        for n in g:
            for _ in range(2):
                if not vivo(n): break
                k = faz(n); a = time.time()
                while vivo(n) and not tem(n, f'fim{k}'): cuida(); time.sleep(.1)
                if tem(n, f'fim{k}'): tab.setdefault(n, {})[1] = tempo(n, k); u, v = placa_entre(a, time.time()); diz(f'SOZINHO {n}: {tempo(n, k):.1f} s no quadro; placa ocupada {u:.0f}% do tempo, {v:.1f} GB no total dos processos; este usa {memoria(quem.get(n, 0)):.1f} GB da máquina')
        for j in sorted({int(x) for x in os.environ.get('QUANTOS', f'{min(3, len(g))} {len(g)}').split() if 1 < int(x) <= len(g)}):
            h = [n for n in g if vivo(n)][:j]; a = time.time(); abertos = {n: faz(n) for n in h}; D = {n: [] for n in h}
            if len(h) < j: diz('só', len(h), 'de', j, 'continuam de pé')
            while any(vivo(n) and k is not None for n, k in abertos.items()):
                soma = cuida()
                for n, k in abertos.items():
                    if k is not None and tem(n, f'fim{k}'): D[n].append((os.path.getmtime(f'{G}/{n}_fim{k}'), tempo(n, k))); abertos[n] = faz(n) if time.time() - a < JANELA and feitos[n] < 29 else None
                time.sleep(.1)
            b = min((max(x[0] for x in D[n]) for n in h if D[n]), default=time.time()); cheio = {n: [x[1] for x in D[n] if x[0] <= b + .5] or [x[1] for x in D[n][:1]] for n in h}; u, v = placa_entre(a, b); tot = sum(60 / (sum(c) / len(c)) for c in cheio.values() if c)
            for n, c in cheio.items():
                if c: tab.setdefault(n, {})[len(h)] = sum(c) / len(c)
            diz(f'JUNTOS {len(h)} ({" ".join(h)}): {tot:.2f} quadros por minuto na placa; placa ocupada {u:.0f}%, {v:.1f} GB; máquina {soma:.1f} GB; segundos por quadro', {n: [round(x, 1) for x in c] for n, c in cheio.items()})
        for n in g:
            if vivo(n): quem.get(n) and sp.run(['kill', '-9', str(quem[n])]); P[n].kill(); P[n].wait()
        for n in g:
            for x in os.listdir(f'{G}/q_{n}'): x != f'q{COMECO[n] + 1:05d}.png' and os.remove(f'{G}/q_{n}/{x}')          # fica um quadro de cada plano, para comparar com o do GitHub
            s = open(f'{G}/{n}.log', errors='ignore').read(); m = re.search(r'PRONTO para.*', s); diz(n, m[0][:160] if m else 'NÃO MONTOU: ' + s[-700:]); e = re.findall(r'(?i)[^\n]*(?:out of memory|out of GPU)[^\n]*', s); e and diz('AVISO', n, 'placa sem memória:', e[0][:200])
    olho and (roda('pkill -P %d' % olho.pid), olho.kill()); K = sorted({k for v in tab.values() for k in v}); diz('TABELA segundos por quadro | plano | ' + ' | '.join(f'{k} processo(s)' for k in K))
    for n in planos: diz('TABELA', n, '|', ' | '.join('%.1f' % tab.get(n, {})[k] if k in tab.get(n, {}) else '-' for k in K), '| quadros por minuto:', ' | '.join('%.2f' % (60 / tab[n][k]) if k in tab.get(n, {}) else '-' for k in K))
    roda(f'cd {SA} && rm -f ../luz_pacote.zip && zip -q -r ../luz_pacote.zip pacote')
if 'juntos' in tarefas:                                                                              # vale a pena dividir a placa? o mesmo plano com 1, 2 e 3 processos: quadros por minuto depois de montado
    n = os.environ.get('SO', 'P1').split()[0]; a = PARTES[n][0] + 40
    for k in (int(x) for x in os.environ.get('QUANTOS', '1 2 3').split()):
        d = parte(n, [(a, a + 4 * k - 1)], os.environ.get('TAMANHO', 'res=1920x1080 amostras=64') + ' formato=png refaz=1', f'juntos_{n}_{k}', M, juntos=k); S = [float(x) for i in range(1, k + 1) for x in re.findall(r'QUADRO \d+ \w+ ([\d.]+) s', open(f'{d}/log{i if i > 1 else ""}.txt').read())[1:]] if os.path.isdir(d) and os.path.exists(f'{d}/log.txt') else []
        S and diz(f'JUNTOS {n} com {k} processo(s): {sum(S) / len(S):.1f} s por quadro em cada um, {60 * k / (sum(S) / len(S)):.2f} quadros por minuto na placa')
if 'medida' in tarefas:                                                                              # a sessão de medida: memória e tempo com o bicho vestido nos dois modos de pele, D2, e os planos da praia; em (a), 64 contra 32 amostras no mesmo quadro
    K = 'res=1920x1080 formato=png refaz=1 amostras=' if GPU == '1' else 'res=480x270 formato=png refaz=1 amostras='; n64, n32 = ('64', '32') if GPU == '1' else ('2', '1'); C1 = os.environ['CORPO']; C2 = os.environ.get('CORPO2', ''); F = {}
    for n, q, c, am in [('P1', (60, 61), C1, n64), ('P2', (191, 192), C1, n64), ('a', (88, 89), '', n64), ('a', (88, 88), '', n32), ('D2', (850, 851), '', n64), ('b', (268, 269), '', n64)] + [(n, q, C2, n64) for n, q in (('P1', (60, 61)), ('P2', (191, 192))) if C2]:
        nome = f'medida_{n}_{am}' + ('_pele2' if c and c == C2 else ''); F[nome] = re.findall(r'QUADRO \d+ \w+ ([\d.]+) s', (lambda f: open(f).read() if os.path.exists(f) else '')(parte(n, [q], f'{K}{am} ' + (f'corpo={c}' if c else ''), nome, M + '|PELE|RECORTA') + '/log.txt'))
    diz('MEDIDAS, segundos por quadro (o último conta):', F)
guarda(); diz('ACABOU:', roda(f'ls -la {CASA}/*.zip | cut -d" " -f5-', capture_output=True).stdout.strip())
