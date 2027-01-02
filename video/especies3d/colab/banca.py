"""banca de medida dentro do Colab: a mesma cena da prova em varias resolucoes e amostras, um processo por vez; tempo = diferenca entre fotos seguidas (a primeira, que carrega a cena, nao conta)"""
import glob, os, subprocess as sp, time
RAMO = 'especies-prova'; R = '/content/r'; SA = '/content/banca'; t0 = time.time(); os.makedirs(SA, exist_ok=True)
def roda(c, **k): return sp.run(c, shell=True, text=True, **k)
print(roda('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; nproc; free -g | sed -n 2p', capture_output=True).stdout, flush=True)
if not os.path.exists('/content/blender/blender'):
    roda('apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6 zip > /dev/null 2>&1; mkdir -p /content/blender; curl -fsSL --retry 3 https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz | tar xJ -C /content/blender --strip-components=1', check=True)
if os.path.exists(R): roda(f'cd {R} && git fetch -q --depth 1 origin {RAMO} && git checkout -q -f FETCH_HEAD', check=True)
else: roda(f'git clone -q --depth 1 --filter=blob:none --sparse -b {RAMO} https://github.com/Felipe9272727/B-ias-magras-.git {R} && cd {R} && git sparse-checkout set --no-cone /video/scripts/ /video/especies3d/', check=True)
roda(f"cd {R}; mkdir -p /content/ph; python3 video/scripts/esp_baixa.py /content/ph $(grep -m1 '^# MATERIAL:' video/scripts/esp_filme.py | cut -d: -f2-) hdri:syferfontein_18d_clear_puresky > /dev/null; cp video/especies3d/*.glb /content/ph/", check=True); print('pronto', round(time.time() - t0), 's', flush=True)
C = [(t, r, a) for t, r, a in [('perto', '960x540', 24), ('perto', '1600x900', 16), ('perto', '1600x900', 32), ('perto', '1920x1080', 16), ('perto', '1920x1080', 32), ('perto', '1920x1080', 64), ('rosto', '1920x1080', 48), ('-', '1920x1080', 32)]]
for t, r, a in C:
    n = f"{t.replace('-', 'aberto')}_{r}_{a}"; D = f'{SA}/{n}'; os.makedirs(D, exist_ok=True)
    if len(glob.glob(D + '/*.jpg')) >= 4: continue
    t1 = time.time(); c = roda(f"cd {R} && PROVA=luz,lente,ceu,fundo,areia,tralha,casca TOMADA={'' if t == '-' else t} RES={r} AZ_SOL=60 GPU=1 timeout 900 /content/blender/blender -b --python-exit-code 7 -P video/scripts/esp_filme.py -- /content/ph {D} 23-26 {a} 01c1:292 > {D}/log.txt 2>&1").returncode
    m = sorted(os.path.getmtime(f) for f in glob.glob(D + '/*.jpg')); print('MEDIDA', n, 'codigo', c, 'quadros', len(m), 's por quadro', [round(y - x, 1) for x, y in zip(m, m[1:])], 'total', round(time.time() - t1), 's', roda(f"grep -h 'GPU\\|Error' {D}/log.txt | tail -2 | tr '\\n' ' '", capture_output=True).stdout[:200], flush=True)
roda(f'cd {SA} && rm -f ../banca.zip && zip -q -0 -r ../banca.zip . -i "*00023.jpg" "*.txt"'); print('ACABOU', round(time.time() - t0), 's', flush=True)
