"""roda DENTRO do Colab (uma sessão, uma placa). Lê LOTE (linhas '<plano> <quadros> <amostras> <duracao>'), renderiza na placa e deixa /content/saida.zip"""
import os, subprocess as sp, time, threading
RAMO = os.environ.get('RAMO', 'especies-colab'); R = '/content/r'; t0 = time.time()
def roda(c, **k): return sp.run(c, shell=True, text=True, **k)
print(roda('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; nproc; free -g | sed -n 2p', capture_output=True).stdout, flush=True)
if not os.path.exists('/content/blender/blender'):
    roda('apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6 zip > /dev/null 2>&1; mkdir -p /content/blender; curl -fsSL --retry 3 https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz | tar xJ -C /content/blender --strip-components=1', check=True)
if os.path.exists(R): roda(f'cd {R} && git fetch -q --depth 1 origin {RAMO} && git checkout -q -f FETCH_HEAD', check=True)
else: roda(f'git clone -q --depth 1 --filter=blob:none --sparse -b {RAMO} https://github.com/Felipe9272727/B-ias-magras-.git {R} && cd {R} && git sparse-checkout set --no-cone /video/scripts/ /video/especies3d/', check=True)
roda(f"cd {R}; mkdir -p /content/ph /content/saida; python3 video/scripts/esp_baixa.py /content/ph $(grep -m1 '^# MATERIAL:' video/scripts/esp_filme.py | cut -d: -f2-) > /dev/null; cp video/especies3d/*.glb /content/ph/", check=True); print('pronto para render', round(time.time() - t0), 's', flush=True)
for l in open(f'{R}/video/especies3d/colab/lote.txt'):
    if not l.strip(): continue
    p, q, am, d = l.split(); D = f'/content/saida/{p}'; os.makedirs(D, exist_ok=True); t = time.time()
    pr = sp.Popen(f'cd {R} && GPU=1 /content/blender/blender -b --python-exit-code 7 -P video/scripts/esp_filme.py -- /content/ph {D} {q} {am} {p}:{d} > {D}/log.txt 2>&1', shell=True)
    while pr.poll() is None: time.sleep(20); print('.', p, len([f for f in os.listdir(D) if f.endswith('.jpg')]), round(time.time() - t), 's', flush=True)
    n = len([f for f in os.listdir(D) if f.endswith('.jpg')]); print('FEITO', p, 'codigo', pr.returncode, n, 'quadros', round(time.time() - t), 's', flush=True); print(roda(f"grep -h 'GPU\\|TEMPO\\|POSE\\|Error\\|PLUMAGEM' {D}/log.txt | tail -6", capture_output=True).stdout, flush=True)
roda('cd /content/saida && rm -f ../saida.zip && zip -q -0 -r ../saida.zip .'); print('ACABOU', round(time.time() - t0), 's', os.path.getsize('/content/saida.zip') // 1e6, 'MB', flush=True)
