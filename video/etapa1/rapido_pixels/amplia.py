# amplia.py <pasta de quadros pequenos> <pasta de saida> <largura final> <metodo> [pesos] [maximo de quadros]      metodos: lanczos | nitido (lanczos + CAS do ffmpeg) | rede (qualquer .pth/.safetensors que o spandrel abre) | vsr (BasicVSR++, usa os quadros vizinhos)
import json, os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C
ent, sai, L, met = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; pesos = sys.argv[5] if len(sys.argv) > 5 else ''; Q = C.pasta(ent); K = sorted(Q)[:int(sys.argv[6]) if len(sys.argv) > 6 else None]; w, h = Image.open(Q[K[0]]).size; A = h * L // w; os.makedirs(sai, exist_ok=True); tt = []
def ao_tamanho(a):
    """encolhe ou estica para o tamanho final com Lanczos, na imagem de 8 bits como o ffmpeg faz"""
    i = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); return i if i.size == (L, A) else i.resize((L, A), Image.LANCZOS)
if met == 'lanczos':
    for k in K: t = time.time(); Image.open(Q[k]).convert('RGB').resize((L, A), Image.LANCZOS).save(f'{sai}/q{k:05d}.png', compress_level=3); tt.append(time.time() - t)
elif met == 'nitido':
    for k in K: t = time.time(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', Q[k], '-vf', f'scale={L}:{A}:flags=lanczos+accurate_rnd+full_chroma_int,format=gbrp,cas=0.6', '-pix_fmt', 'rgb24', f'{sai}/q{k:05d}.png'], check=True); tt.append(time.time() - t)
else:
    import torch; torch.set_num_threads(os.cpu_count()); torch.set_grad_enabled(False); tensor = lambda p: torch.from_numpy(C.le(p).copy()).permute(2, 0, 1)[None]
    if met == 'rede':
        from spandrel import ModelLoader; m = ModelLoader(device='cpu').load_from_file(pesos); m.eval(); print('REDE', os.path.basename(pesos), m.architecture.name, 'x%d' % m.scale, '%.2f M parametros' % (sum(p.numel() for p in m.model.parameters()) / 1e6), flush=True)
        for k in K: t = time.time(); y = m(tensor(Q[k])); ao_tamanho(y[0].permute(1, 2, 0).numpy()).save(f'{sai}/q{k:05d}.png', compress_level=3); tt.append(time.time() - t)
    if met == 'vsr':
        import vsrpp; m = vsrpp.abre(pesos); t = time.time(); y = m(torch.stack([tensor(Q[k])[0] for k in K])[None])[0]
        for k, v in zip(K, y): ao_tamanho(v.permute(1, 2, 0).numpy()).save(f'{sai}/q{k:05d}.png', compress_level=3)
        tt = [(time.time() - t) / len(K)] * len(K)
json.dump(dict(metodo=met, pesos=os.path.basename(pesos), de=[w, h], para=[L, A], quadros=len(K), segundos_por_quadro=round(float(np.mean(tt)), 3)), open(sai + '/tempo.json', 'w')); print('AMPLIA', sai, met, os.path.basename(pesos), f'{w}x{h} -> {L}x{A}', len(K), 'quadros', '%.2f s cada' % np.mean(tt), flush=True)
