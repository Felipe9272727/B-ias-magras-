# interpola.py <pasta com todos os quadros> <pasta de saida> <metodo> [guia]      usa so os quadros pares da lista (15 por segundo) e inventa os do meio; os pares saem copiados
# metodos: repete (segura o quadro) | mistura | rife | rife05 (fluxo procurado em meia escala, para salto grande) | rifel (o fluxo da RIFE, mas a imagem levada com Lanczos: a RIFE leva com bilinear e amolece a areia) | film | vetor (vetor e profundidade do Blender; buraco coberto pela pasta RESERVA) | misto (areia parada pelo vetor, bicho e sombra pela RESERVA)
import json, os, shutil, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C
ent, sai, met = sys.argv[1:4]; guia = sys.argv[4] if len(sys.argv) > 4 else ''; Q = C.pasta(ent); K = sorted(Q); P = [(a, a + 1, a + 2) for a in K[::2] if a + 1 in Q and a + 2 in Q]; os.makedirs(sai, exist_ok=True); tt = []
for k in {x for a, _, b in P for x in (a, b)}: shutil.copy(Q[k], f'{sai}/q{k:05d}.png')
if met in ('rife', 'rife05', 'rifel', 'film'):
    import torch; torch.set_num_threads(os.cpu_count()); torch.set_grad_enabled(False)
    def t_(p, m): x = torch.from_numpy(C.le(p).copy()).permute(2, 0, 1)[None]; h, w = x.shape[2:]; return torch.nn.functional.pad(x, (0, -w % m, 0, -h % m), mode='replicate'), h, w
    if met == 'film': net = torch.jit.load(os.environ['FILM'], map_location='cpu').eval(); faz = lambda x, y: net(x, y, x.new_full((1, 1), .5)); M = 64
    else:
        sys.path.insert(0, os.environ['RIFE']); from train_log.IFNet_HDv3 import IFNet; rn = IFNet().eval(); w = torch.load(os.environ['RIFE'] + '/train_log/flownet.pkl', map_location='cpu', weights_only=True); f = rn.load_state_dict({k.replace('module.', ''): v for k, v in w.items()}, strict=False); print('RIFE faltando', f.missing_keys[:3], flush=True); e = [32, 16, 8, 4, 2] if met == 'rife05' else [16, 8, 4, 2, 1]; M = 256 if met == 'rife05' else 128
        def faz(x, y):
            s = rn(torch.cat((x, y), 1), .5, e)
            if met != 'rifel': return s[2][-1]
            f, k = s[0][-1][0].numpy(), torch.sigmoid(s[1])[0, 0].numpy()[..., None]; Y, X = np.mgrid[0:f.shape[1], 0:f.shape[2]].astype(np.float32); p, q = (v[0].permute(1, 2, 0).numpy() for v in (x, y)); return torch.from_numpy(C.busca(p, X + f[0], Y + f[1]) * k + C.busca(q, X + f[2], Y + f[3]) * (1 - k)).permute(2, 0, 1)[None]
    for a, m, b in P: x, h, w = t_(Q[a], M); y, *_ = t_(Q[b], M); t = time.time(); r = faz(x, y); tt.append(time.time() - t); C.grava(f'{sai}/q{m:05d}.png', r[0, :, :h, :w].permute(1, 2, 0).numpy())
for a, m, b in P if met in ('repete', 'mistura') else (): x, y = C.le(Q[a]), C.le(Q[b]); C.grava(f'{sai}/q{m:05d}.png', x if met == 'repete' else (x + y) / 2); tt.append(0)
if met in ('vetor', 'misto'):
    import vetor; reserva = C.pasta(os.environ.get('RESERVA', '/nada'))
    for a, m, b in P: t = time.time(); r, furo = vetor.meio(C.le(Q[a]), C.le(Q[b]), np.load(f'{guia}/g{a:05d}.npz'), np.load(f'{guia}/g{b:05d}.npz'), C.le(reserva[m]) if m in reserva else None, misto=met == 'misto'); tt.append(time.time() - t); C.grava(f'{sai}/q{m:05d}.png', r); print('vetor', m, 'sem origem %.2f%%' % (100 * furo), flush=True)
json.dump(dict(metodo=met, inventados=[m for _, m, _ in P], segundos_por_quadro=round(float(np.mean(tt)), 3)), open(sai + '/tempo.json', 'w')); print('INTERPOLA', sai, met, len(P), 'quadros inventados', '%.2f s cada' % np.mean(tt), flush=True)
