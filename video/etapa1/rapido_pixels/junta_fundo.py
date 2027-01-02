# junta_fundo.py <pasta do rende_fundo.py> <fundo_P4.json> <fundo_P4.npz>      fecha os quadros do meio: areia parada vinda dos dois inteiros vizinhos (pela profundidade), bicho, sombra e areia mexida dos retângulos renderizados, com a emenda macia
import glob, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C, tocha as t
D, P, N = sys.argv[1], json.load(open(sys.argv[2])), np.load(sys.argv[3]); W, H, Z = N['tamanho']; n_ = {int(k): i for i, k in enumerate(N['quadro'])}; R = {int(k): v for k, v in P['retangulos'].items()}; I = P['inteiros']; G = {}
def manta(nome, m, r=0): a = np.unpackbits(N[nome][n_[m]], axis=-1)[:, :W].astype(np.float32); v = torch.nn.functional.interpolate(torch.from_numpy(a)[None, None].to(t.d), scale_factor=int(Z), mode='nearest')[0, 0] > 0; return t.engorda(v, r) if r else v
def chave(k):
    if k not in G: [G.pop(v) for v in list(G) if v < k - 40]; z = torch.from_numpy(np.load(f'{D}/guia/g{k:05d}.npz')['z']).to(t.d); G[k] = (t.abre(f'{D}/q{k:05d}.png'), z, torch.zeros_like(z), t.cam(D, k))
    return G[k]
fila = ThreadPoolExecutor(3); n = 0; t0 = time.time()
for a, b in zip(I, I[1:]):
    for m in range(a + 1, b):
        if not os.path.exists(f'{D}/cam{m:05d}.json'): continue
        cm = t.cam(D, m); s = (m - a) / (b - a); (ra, va, _), (rb, vb, _) = (t.traz(*chave(k), cm) for k in (a, b)); va, vb = va & ~manta('muda_a', m), vb & ~manta('muda_b', m); wa, wb = t.borra(va) * (1 - s) * va, t.borra(vb) * s * vb; r = (ra * wa + rb * wb) / (wa + wb).clamp(min=1e-4); novo = torch.zeros_like(r); tem = torch.zeros_like(va)
        for j, (x0, y0, x1, y1) in enumerate(R[m]): novo[:, y0:y1, x0:x1] = t.abre(f'{D}/q{m:05d}_{j}.png'); tem[y0:y1, x0:x1] = True
        quer = (manta('falta', m, 3) | ~(va | vb)) & tem; w = t.borra(quer, 4) * tem; w = torch.where(~(va | vb) & tem, torch.ones_like(w), w); fila.submit(t.grava, f'{D}/q{m:05d}.png', r * (1 - w) + novo * w); n += 1
fila.shutdown(); print('JUNTA', n, 'quadros do meio em', t.d, '%.2f s cada' % ((time.time() - t0) / max(n, 1)), flush=True)
