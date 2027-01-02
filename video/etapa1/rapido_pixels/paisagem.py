# paisagem.py <pasta>      plano sem bicho: só alguns quadros são renderizados inteiros; os outros saem deles pela profundidade e pela câmera, sem rede e sem adivinhar nada. Placa ou processador
#   a pasta tem q*.png (os renderizados), guia/g*.npz deles (z e quem), cam*.json de TODOS os quadros pedidos. Onde há água (quem = 4) o quadro do meio tem de vir renderizado em agua/q*.png
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C, tocha as t
D = sys.argv[1]; Q = C.pasta(D); K = sorted(Q); T = sorted(int(f[3:8]) for f in os.listdir(D) if f.startswith('cam') and f.endswith('.json')); AGUA = C.pasta(D + '/agua'); G = {}
def chave(k):
    if k not in G: [G.pop(v) for v in list(G) if v < k - 64]; g = np.load(f'{D}/guia/g{k:05d}.npz'); G[k] = (t.abre(Q[k]), torch.from_numpy(g['z']).to(t.d), torch.from_numpy(g['quem'] == 4).to(t.d), t.cam(D, k))
    return G[k]
fila = ThreadPoolExecutor(3); n = 0; furo = []; t0 = time.time()
for a, b in zip(K, K[1:]):
    for m in [v for v in T if a < v < b]:
        cm = t.cam(D, m); s = (m - a) / (b - a); (ra, va, ga), (rb, vb, gb) = (t.traz(*chave(k), cm) for k in (a, b)); wa, wb = t.borra(va) * (1 - s) * va, t.borra(vb) * s * vb; r = (ra * wa + rb * wb) / (wa + wb).clamp(min=1e-4); f = ~(va | vb); furo.append(float(f.float().mean())); r = torch.where(f, rb, r)
        if m in AGUA: w = (t.borra(torch.maximum(ga * va, gb * vb) > .02, 4) * 3).clamp(0, 1); r = r * (1 - w) + t.abre(AGUA[m]) * w
        fila.submit(t.grava, f'{D}/q{m:05d}.png', r); n += 1
fila.shutdown(); print('PAISAGEM', n, 'quadros feitos de', len(K), 'renderizados, em', t.d, '%.2f s cada; sem origem no pior quadro %.2f%%' % ((time.time() - t0) / max(n, 1), 100 * max(furo or [0])), flush=True)
