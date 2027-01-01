"""fotos no Colab: pausa o filme, fotografa lote.txt do ramo RAMO com dois processos, retoma o filme"""
import os, subprocess as sp, threading, time, glob
RAMO = open('/content/ramo_fotos.txt').read().strip(); R = '/content/rf'; SA = '/content/fotos'; t0 = time.time(); os.makedirs(SA, exist_ok=True)
sh = lambda c: sp.run(c, shell=True, text=True, capture_output=True)
pausa = sh("pgrep -f '[c]ontent/filme.py'").stdout.split(); [sh(f'kill -STOP {p}') for p in pausa]; sh("pkill -9 -x blender"); time.sleep(3); print('pausados', pausa, flush=True)   # o filme retoma do quadro em que parou
try:
    if not os.path.exists(R): sh(f'git clone -q --depth 1 --filter=blob:none --sparse -b {RAMO} https://github.com/Felipe9272727/B-ias-magras-.git {R} && cd {R} && git sparse-checkout set --no-cone /video/scripts/ /video/especies3d/')
    print(sh(f'cd {R} && git fetch -q --depth 1 origin {RAMO} && git checkout -q -f FETCH_HEAD && git log -1 --format=%s').stdout, flush=True)
    fila = [l.split() for l in open(f'{R}/video/especies3d/lote.txt') if l.strip()]; tr = threading.Lock()
    fila = [f for f in fila if len(glob.glob(f'{SA}/{f[0]}/*.jpg')) < len(f[1].split(','))]
    POL = {'03c', '05a', '05c', '07d', '08d', '08e', '08i', '09g', '10c', '12b', '12h', '11c', '04b', '05d'}   # polvo pesa: um por vez
    pesadas = [f for f in fila if f[0] in POL]; leves = [f for f in fila if f[0] not in POL]
    def w(n, so):
        while True:
            with tr:
                if so == 'leves' and leves: p, q, am, d = leves.pop(0)
                elif n == 0 and not leves and pesadas and so == 'pesadas': p, q, am, d = pesadas.pop(0)
                else: return
            D = f'{SA}/{p}'; sh(f'rm -rf {D}; mkdir -p {D}'); t = time.time(); c = sp.run(f'cd {R} && GPU=1 timeout 600 /content/blender/blender -b --python-exit-code 7 -P video/scripts/esp_filme.py -- /content/ph {D} {q} {am} {p}:{d} > {D}/log.txt 2>&1', shell=True).returncode
            print(p, c, len(glob.glob(D + '/*.jpg')), round(time.time() - t), 's', sh(f"grep -h 'Error' {D}/log.txt | tail -1").stdout.strip()[:200], flush=True)
    T = [threading.Thread(target=w, args=(n, 'leves')) for n in range(2)]; [t.start() for t in T]; [t.join() for t in T]; w(0, 'pesadas')
finally: [sh(f'kill -CONT {p}') for p in pausa]; print('ACABOU, filme retomado', round(time.time() - t0), flush=True)
