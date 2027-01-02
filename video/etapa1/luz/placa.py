# placa.py: tudo o que o bloco luz precisa medir na placa do Colab (T4). Quem roda é o integrador, DENTRO do Colab:
#   curl -fsSL https://raw.githubusercontent.com/Felipe9272727/B-ias-magras-/etapa1-luz/video/etapa1/luz/placa.py | python3 - tempos igual
# tarefas:  tempos  (~12 min)  onde vão os segundos de cada quadro      igual (~2 min)  4 quadros iguais aos do GitHub, para conferir
#           fluidez (~25 min)  30 com desfoque x 60 nativo x 60 interpolado, 2 s, 1080 linhas
#           cena    a Cena A inteira (600 quadros, 1080 linhas, 64 amostras); retoma de onde parou
# variáveis: CENA=luz/cena_a.py MOV=cenaA.npz usa as peças dos outros blocos (versões de luz/blocos.txt); CAMERAS= e INICIO= também trocam     resultado: /content/saida_luz.zip
# exemplo:   curl -fsSL .../placa.py | CENA=luz/cena_a.py MOV=cenaA.npz python3 - tempos fluidez
import os, re, subprocess as sp, sys, time
T0 = time.time(); RAMO = os.environ.get('RAMO', 'etapa1-luz'); R, PH, SA, BL = '/content/r1', '/content/ph', '/content/saida', '/content/blender/blender'; tarefas = sys.argv[1:] or ['tempos', 'igual']
def roda(c, **k): return sp.run(c, shell=True, text=True, executable='/bin/bash', **k)
def diz(*a): print('[%5.0f s]' % (time.time() - T0), *a, flush=True)
diz(roda('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; nproc; free -g | sed -n 2p', capture_output=True).stdout.replace('\n', ' | ')); os.makedirs(PH, exist_ok=True); os.makedirs(SA, exist_ok=True)
if not os.path.exists(BL): roda('apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6 zip ffmpeg > /dev/null 2>&1; mkdir -p /content/blender; for u in https://download.blender.org/release https://mirrors.ocf.berkeley.edu/blender/release https://ftp.nluug.nl/pub/graphics/blender/release; do curl -fsSL --retry 3 $u/Blender4.2/blender-4.2.3-linux-x64.tar.xz | tar xJ -C /content/blender --strip-components=1 && break; done', check=True)
if os.path.exists(R): roda(f'cd {R} && git fetch -q --depth 1 origin {RAMO} && git checkout -q -f FETCH_HEAD', check=True)
else: roda(f'git clone -q --depth 1 --filter=blob:none --sparse -b {RAMO} https://github.com/Felipe9272727/B-ias-magras-.git {R} && cd {R} && git sparse-checkout set --no-cone /video/etapa1/', check=True)
os.environ.update(PH=PH, SAIDA=SA, BLENDER=BL); L = f'{R}/video/etapa1/luz'; base = ' '.join(f'{k.lower()}={os.environ[k]}' for k in ('MOV', 'CENA', 'CAMERAS') if os.environ.get(k)); diz('pronto')
if 'cena_a.py' in os.environ.get('CENA', ''): diz(roda(f'cd {R} && bash {L}/traz.sh 2>&1 | tail -8', capture_output=True).stdout.strip().replace('\n', ' | '))


def render(nome, args, mostra='MEDIDA|AVISO|Error|CAMERA|APOIO'):
    d = f'{SA}/{nome}'; os.makedirs(d, exist_ok=True); t = time.time(); p = roda(f'cd {R} && {BL} -b --python-exit-code 7 -P {L}/render.py -- gpu=1 nome={nome} saida={d} {base} {args} > {d}/log.txt 2>&1'); s = open(f'{d}/log.txt').read()
    for l in s.splitlines():
        if re.search(mostra, l): diz(l[:260])
    if p.returncode: diz('ERRO', nome, p.returncode, s[-900:])
    diz(nome, 'total', round(time.time() - t), 's'); return d


if 'tempos' in tarefas:                                                 # 12 quadros seguidos da P3 (pinça mexendo); o primeiro não conta
    B = 'quadros=352-363 res=1920x1080 formato=jpg refaz=1 '
    for n, a in (('como_estava', 'amostras=64 limpeza=cpu persistente=0'), ('limpeza_na_placa', 'amostras=64 persistente=0'), ('placa_e_persistente', 'amostras=64'), ('32_amostras', 'amostras=32'), ('128_amostras', 'amostras=128'), ('em_png', 'amostras=64 formato=png'), ('60_nativo', 'amostras=64 qps=60 quadros=704-715'), ('sem_desfoque', 'amostras=64 desfoque=0')): render(n, B + a, 'MEDIDA|ERRO|Error')
if 'igual' in tarefas: render('igual_placa', 'quadros=100,200,361,520 res=960x540 amostras=24 formato=jpg conferir=1 refaz=1')
if 'fluidez' in tarefas: roda(f'cd {R} && bash {L}/fluidez.sh {os.environ.get("INICIO", "2")} 2 {base} res=1920x1080 amostras=64 2>&1 | tail -40')
if 'cena' in tarefas: render('cena_a', os.environ.get('QUADROS', 'quadros=0-599') + ' res=1920x1080 amostras=64 formato=png', 'MEDIDA|AVISO|Error|CAMERA|QUADRO .*0 ')
roda(f'cd {SA} && rm -f ../saida_luz.zip && zip -q -0 -r ../saida_luz.zip . -x "cena_a/*"'); diz('ACABOU: /content/saida_luz.zip', roda('ls -la /content/saida_luz.zip | cut -d" " -f5-', capture_output=True).stdout.strip())
