# placa.py: o pedido único do bloco luz para a placa do Colab (T4). Quem roda é o integrador, DENTRO do Colab:
#   curl -fsSL https://raw.githubusercontent.com/Felipe9272727/B-ias-magras-/etapa1-luz/video/etapa1/luz/placa.py | python3 - custo
# tarefas:  custo     medida curta: tempo por quadro, memória da máquina e da placa de cada plano (1080 linhas, 64 amostras, persistente, desfoque), do mais leve ao mais pesado, e a conta da Cena A e da demo
#           detalhe   o que mais pesa no quadro (P3) e o plano (a) da praia
#           T1 T2 T3  os três testes curtos do tempo.json, 960x540, 30 por segundo, com desfoque: sai um .mp4 e uma folha de cada
#           igual     4 quadros iguais aos do GitHub, para o confere.py
#           fluidez   30 com desfoque x 60 nativo x 60 interpolado, 2 s, 1080 linhas
#           cena      a Cena A inteira (600 quadros, 1080 linhas, 64 amostras); retoma de onde parou
# variáveis: CORPO=<insumo .blend> ESQ=<insumo .json do esqueleto> MOV=<insumo .npz> trocam as peças (sem nada: corpo v1 do bloco CORPO; CORPO=cinza: boneco); CENA= e CAMERAS= também      resultado: /content/saida_luz.zip
# exemplo:   curl -fsSL .../placa.py | MOV=<novo>.npz python3 - T1 T2 T3
import json, os, re, subprocess as sp, sys, time
T0 = time.time(); RAMO = os.environ.get('RAMO', 'etapa1-luz'); R, PH, SA, BL = '/content/r1', '/content/ph', '/content/saida', '/content/blender/blender'; tarefas = sys.argv[1:] or ['custo']
def roda(c, **k): return sp.run(c, shell=True, text=True, executable='/bin/bash', **k)
def diz(*a): print('[%5.0f s]' % (time.time() - T0), *a, flush=True)
diz(roda('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; nproc; free -g | sed -n 2p', capture_output=True).stdout.replace('\n', ' | ')); os.makedirs(PH, exist_ok=True); os.makedirs(SA, exist_ok=True)
if not os.path.exists(BL): roda('apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6 zip ffmpeg > /dev/null 2>&1; mkdir -p /content/blender; for u in https://download.blender.org/release https://mirrors.ocf.berkeley.edu/blender/release https://ftp.nluug.nl/pub/graphics/blender/release; do curl -fsSL --retry 3 $u/Blender4.2/blender-4.2.3-linux-x64.tar.xz | tar xJ -C /content/blender --strip-components=1 && break; done', check=True)
if os.path.exists(R): roda(f'cd {R} && git fetch -q --depth 1 origin {RAMO} && git checkout -q -f FETCH_HEAD', check=True)
else: roda(f'git clone -q --depth 1 --filter=blob:none --sparse -b {RAMO} https://github.com/Felipe9272727/B-ias-magras-.git {R} && cd {R} && git sparse-checkout set --no-cone /video/etapa1/', check=True)
os.environ.update(PH=PH, SAIDA=SA, BLENDER=BL); L = f'{R}/video/etapa1/luz'; os.environ.setdefault('CENA', 'luz/cena_a.py'); os.environ.setdefault('MOV', 'cenaA.npz'); os.environ.setdefault('CORPO', re.search(r'^boneco (\S+)', open(f'{L}/blocos.txt').read(), re.M)[1]); os.environ.setdefault('ESQ', 'corpo_esqueleto_v1.json'); base = ' '.join(f'{k.lower()}={os.environ[k]}' for k in ('MOV', 'CENA', 'CAMERAS', 'CORPO') if os.environ.get(k)); diz('pronto')
if 'cena_a.py' in os.environ.get('CENA', ''): diz(roda(f'cd {R} && bash {L}/traz.sh 2>&1 | tail -8', capture_output=True).stdout.strip().replace('\n', ' | '))


LIMITE = float(os.environ.get('LIMITE', 11))
def vigia(p, nome):
    """olha a memória 5 vezes por segundo e encerra só este processo antes de a máquina (12,9 GB, sem troca) cair. Devolve o pico em GB"""
    pico = 0.
    while p.poll() is None:
        try: g = int(re.search(r'VmRSS:\s+(\d+)', open(f'/proc/{p.pid}/status').read())[1]) / 2 ** 20
        except (OSError, TypeError): g = 0.
        pico = max(pico, g)
        if g > LIMITE: p.kill(); p.wait(); diz(f'ERRO {nome}: passou de {LIMITE:.0f} GB na máquina e foi encerrado; a sessão continua'); break
        time.sleep(.2)
    return pico
def guarda(): roda(f'cd {SA} && rm -f ../saida_luz.zip && zip -q -0 -r ../saida_luz.zip . -x "cena_a/*" "quadros/*"')


def render(nome, args, mostra='MEDIDA|AVISO|Error|CAMERA|APOIO'):
    d = f'{SA}/{nome}'; os.makedirs(d, exist_ok=True); t = time.time(); v = sp.Popen(f'exec nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -l 2 > {d}/placa.txt', shell=True); p = sp.Popen(f'cd {R} && exec {BL} -b --python-exit-code 7 -P {L}/render.py -- gpu=1 nome={nome} saida={d} {base} {args} > {d}/log.txt 2>&1', shell=True, executable='/bin/bash'); alto = vigia(p, nome); s = open(f'{d}/log.txt').read(); v.terminate(); v.wait(); usada = max([int(x) for x in open(f'{d}/placa.txt').read().split() if x.isdigit()] or [0]); diz(f'MEMORIA {nome}: máquina {alto:.1f} GB, placa {usada / 1024:.1f} GB')
    for l in s.splitlines():
        if re.search(mostra, l): diz(l[:260])
    if p.returncode: diz('ERRO', nome, p.returncode, s[-900:])
    diz(nome, 'total', round(time.time() - t), 's'); guarda(); return d


RELOGIO = json.load(open(f'{R}/video/etapa1/cena_a/tempo.json'))
M = 'QUADRO |MEDIDA|VARIACAO|JUNTOS|CENA PRONTA|CHAO do plano|AVISO|Error'; G = 'res=1920x1080 amostras=64 formato=jpg refaz=1 '
if 'custo' in tarefas:
    novo = ''                                                                                         # um plano por processo, do mais leve ao mais pesado: se o último cair, os outros já estão no zip
    for n, q in (('P3', '317-319'), ('P4', '449-451'), ('P1', '45-47'), ('P2_instancias', '191-192 graos=inst'), ('P2_malha', '191-192 graos=malha')): novo += re.sub(r'(QUADRO \d+) P2 ', r'\1 %s ' % n, open(render('custo_' + n, f'quadros={q} {G}', M) + '/log.txt').read())
    seg = {}
    for p, x in re.findall(r'QUADRO \d+ (P\w+) ([\d.]+) s', novo): seg.setdefault(p, []).append(float(x))
    conta = {p: sum(v[1:]) / len(v[1:]) for p, v in seg.items() if len(v) > 1}; dois = {k: conta.pop(k) for k in ('P2_instancias', 'P2_malha') if k in conta}; diz('P2, as duas formas:', dois); dois and conta.update(P2=min(dois.values())); falta = [p for p in RELOGIO['planos'] if p not in conta]
    if falta: diz('SEM CONTA: faltou medir', falta)
    else: tot = sum((b - a) * 30 * conta[p] for p, (a, b) in RELOGIO['planos'].items()); diz('CONTA, s por quadro:', {p: [round(x, 1) for x in v] for p, v in seg.items()}, '(o primeiro de cada plano monta tudo). Cena A, 600 quadros: %.2f h de placa; demo, 1350 quadros pela mesma média: %.2f h' % (tot / 3600, tot * 2.25 / 3600))
if 'detalhe' in tarefas:
    for n, a in (('P3', 'quadros=317-319 variacoes=desfoque:0,parados:0,vivos:0,amostras:32,persistente:0 '), ('P3_sem_alivio', 'quadros=317-319 alivia=0 ')): render('detalhe_' + n, a + G, M); diz(n, 'por etapa'); print(roda(f'python3 {L}/etapas.py {SA}/detalhe_{n}/log.txt', capture_output=True).stdout, flush=True)
    t = time.time(); d = f'{SA}/praia_a'; os.makedirs(d, exist_ok=True)                                # o plano (a) da demo, com as versões travadas do bloco PRAIA, em pasta separada
    p = roda(f'cd {R} && git fetch -q --depth 1 origin etapa1-praia && mkdir -p /content/praia && git archive FETCH_HEAD video/etapa1/praia | tar x -C /content/praia && PH=/content/ph_praia SAIDA={d} bash /content/praia/video/etapa1/praia/demo.sh 1/1 90-92 res=1920x1080 amostras=64 > {d}/log.txt 2>&1'); s = open(f'{d}/log.txt').read(); [diz('PRAIA', l[:200]) for l in s.splitlines() if re.search('QUADRO |MEDIDA|Error|ERRO', l)]; p.returncode and diz('ERRO praia', s[-700:]); diz('praia total', round(time.time() - t), 's')
for k, v in RELOGIO['testes_antes_do_render_final'].items():
    if k[:2] in tarefas:
        d = render(k[:2], f'quadros=s{v[0]}-{v[1]} res=960x540 amostras=32 formato=jpg', 'MEDIDA|AVISO|CENA PRONTA|Error'); roda(f'ffmpeg -v error -y -framerate 30 -start_number {round(v[0] * 30) + 1} -i {d}/q%05d.jpg -c:v libx264 -crf 15 -pix_fmt yuv420p {SA}/{k}.mp4; python3 {L}/folha.py {SA}/{k}.jpg 4 2000 $(ls {d}/q*.jpg | awk "NR%8==1"); mkdir -p {SA}/quadros; mv {d}/q*.jpg {SA}/quadros/')
if 'igual' in tarefas: render('igual_placa', 'quadros=46,192,319,450 res=960x540 amostras=24 formato=jpg conferir=1 refaz=1')
if 'fluidez' in tarefas: roda(f'cd {R} && bash {L}/fluidez.sh {os.environ.get("INICIO", "2")} 2 {base} res=1920x1080 amostras=64 2>&1 | tail -40')
if 'cena' in tarefas: render('cena_a', os.environ.get('QUADROS', 'quadros=1-600') + ' res=1920x1080 amostras=64 formato=png', 'MEDIDA|AVISO|Error|CAMERA|QUADRO .*0 ')
guarda(); diz('ACABOU: /content/saida_luz.zip', roda('ls -la /content/saida_luz.zip | cut -d" " -f5-', capture_output=True).stdout.strip())
