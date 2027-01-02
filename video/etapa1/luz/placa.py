# placa.py: o pedido único do bloco luz para a placa do Colab (T4). Quem roda é o integrador, DENTRO do Colab, sempre num commit fixo:
#   C=<commit de 40 letras>; curl -fsSL https://raw.githubusercontent.com/Felipe9272727/B-ias-magras-/$C/video/etapa1/luz/placa.py | COMMIT=$C python3 - custo
# Só baixa coisa pública: o Blender oficial, este repositório no COMMIT, os blocos e insumos de blocos.txt. Não usa nem pede chave.
# tarefas:  custo     medida curta: 2 quadros de cada plano (P3, P4, P1, P2), 1080 linhas, 64 amostras: segundos por quadro, memória da máquina e da placa, um zip por plano, e a previsão de T1, T2, T3 e da Cena A
#           detalhe   o que mais pesa no quadro (P3)
#           T1 T2 T3  os três testes curtos do tempo.json, 960x540, 30 por segundo, com desfoque: sai um .mp4 e uma folha de cada
#           igual     4 quadros iguais aos do GitHub, para o confere.py
#           fluidez   30 com desfoque x 60 nativo x 60 interpolado, 2 s, 1080 linhas
#           cena      a Cena A inteira (600 quadros, 1080 linhas, 64 amostras), um processo por plano; retoma de onde parou
# variáveis: CORPO= MOV= ESQ= trocam as peças travadas; CASA= outra pasta no lugar de /content; GPU=0 é o ensaio sem placa (quadro pequeno)      resultado: /content/luz_<plano>.zip e /content/saida_luz.zip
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
def guarda(nome=''): roda(f'cd {SA} && rm -f ../saida_luz.zip && zip -q -0 -r ../saida_luz.zip . -x "cena_a*/*" "quadros/*"' + (f' && rm -f ../luz_{nome}.zip && zip -q -0 -r ../luz_{nome}.zip {nome}' if nome else ''))


def render(nome, args, mostra='MEDIDA|AVISO|Error|CAMERA|APOIO'):
    d = f'{SA}/{nome}'; os.makedirs(d, exist_ok=True); t = time.time(); v = sp.Popen(GPU == '0' and f'exec sleep 9999 > {d}/placa.txt' or f'exec nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -l 2 > {d}/placa.txt', shell=True); p = sp.Popen(f'cd {R} && exec {BL} -b --python-exit-code 7 -P {L}/render.py -- gpu={GPU} nome={nome} saida={d} {base} {args} > {d}/log.txt 2>&1', shell=True, executable='/bin/bash'); alto = vigia(p, nome); s = open(f'{d}/log.txt').read(); v.terminate(); v.wait(); usada = max([int(x) for x in open(f'{d}/placa.txt').read().split() if x.isdigit()] or [0]); diz(f'MEMORIA {nome}: máquina {alto:.1f} GB, placa {usada / 1024:.1f} GB')
    for l in s.splitlines():
        if re.search(mostra, l): diz(l[:260])
    if p.returncode: diz('ERRO', nome, p.returncode, s[-900:])
    diz(nome, 'total', round(time.time() - t), 's'); guarda(nome); return d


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
if 'igual' in tarefas: render('igual_placa', 'quadros=46,192,319,450 res=960x540 amostras=24 formato=jpg conferir=1 refaz=1')
if 'fluidez' in tarefas: roda(f'cd {R} && bash {L}/fluidez.sh {os.environ.get("INICIO", "2")} 2 {base} res=1920x1080 amostras=64 2>&1 | tail -40')
if 'cena' in tarefas:
    for p, (a, b) in RELOGIO['planos'].items(): render('cena_a_' + p, f'quadros={round(a * 30) + 1}-{round(b * 30)} res=1920x1080 amostras=64 formato=png', 'MEDIDA|AVISO|Error|CAMERA|QUADRO .*0 ')
guarda(); diz('ACABOU:', roda(f'ls -la {CASA}/*.zip | cut -d" " -f5-', capture_output=True).stdout.strip())
