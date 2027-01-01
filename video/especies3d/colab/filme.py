"""render de verdade DENTRO do Colab: le colab/render.txt, dois processos por vez na mesma placa, retoma de onde parou, e no fim de cada plano junta os quadros num video quase sem perda."""
import glob, os, subprocess as sp, threading, time
RAMO = os.environ.get('RAMO', 'especies-render'); R = '/content/r'; SA = '/content/filme'; t0 = time.time(); os.makedirs(SA, exist_ok=True)
def roda(c): return sp.run(c, shell=True, text=True, capture_output=True)
r = roda(f'cd {R} && git fetch -q --depth 1 origin {RAMO} && git checkout -q -f FETCH_HEAD && git log -1 --format=%s'); print(r.stdout, r.stderr, flush=True)
L = [l.split() for l in open(f'{R}/video/especies3d/colab/render.txt') if l.strip()]; fila = list(L); tr = threading.Lock()
def quadros(l): return range(int(l[1]), int(l[2]) + 1, int(l[4]))
def trabalha(w):
    while True:
        with tr:
            if not fila: return
            l = fila.pop(0)
        D = f'{SA}/{l[0]}'; os.makedirs(D, exist_ok=True)
        for v in range(2):
            falta = [q for q in quadros(l) if not os.path.exists(f'{D}/{q:05d}.jpg')]
            if not falta: break
            t = time.time(); c = sp.run(f'cd {R} && GPU=1 /content/blender/blender -b --python-exit-code 7 -P video/scripts/esp_filme.py -- /content/ph {D} {falta[0]}-{l[2]}/{l[4]} 5 {l[0]}:{l[3]} > {SA}/log_{l[0]}_{l[1]}.txt 2>&1', shell=True).returncode
            print(w, l[0], l[1], 'codigo', c, len(falta), 'quadros', round((time.time() - t) / len(falta), 2), 's cada', round(time.time() - t0), flush=True)
        with tr: pronto = all(os.path.exists(f'{D}/{q:05d}.jpg') for k in L if k[0] == l[0] for q in quadros(k))
        if pronto: print(roda(f"cd {D} && ffmpeg -v error -y -framerate 30 -pattern_type glob -i '*.jpg' -c:v libx264 -preset medium -crf 11 -pix_fmt yuv444p {SA}/t4_{l[0]}.mp4 && ls -la {SA}/t4_{l[0]}.mp4").stdout, flush=True)
T = [threading.Thread(target=trabalha, args=(w,)) for w in range(2)]; [t.start() for t in T]; [t.join() for t in T]; print('ACABOU', round(time.time() - t0), flush=True)
