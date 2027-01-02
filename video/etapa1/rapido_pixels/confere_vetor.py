# confere_vetor.py <pasta com guia/ e cam*.json>: o vetor do Blender na areia parada tem de ser igual ao que a câmera e a profundidade dão. Se o sinal ou a ordem dos canais for outra, acerta os arquivos da guia
import itertools, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C, mascara as M
D = sys.argv[1]; K = sorted(int(f[1:6]) for f in os.listdir(D + '/guia') if f.endswith('.npz')) if os.path.isdir(D + '/guia') else []
def cam(k): d = json.load(open(f'{D}/cam{k:05d}.json')); return M.Camera(d['pos'], d['giro'], d['mm'], d['sensor'], d['janela'])
P = [(k, k + 1) for k in K if k + 1 in K]; P = P[::max(1, len(P) // 3)][:4]
if not P: print('VETOR sem guia para conferir'); sys.exit()
E = {}; anda = []
for a, b in P:
    g = np.load(f'{D}/guia/g{a:05d}.npz'); z = g['z']; H, W = z.shape; Y, X = np.mgrid[0:H, 0:W].astype(float); ok = (g['quem'] == 0) & (z < 50); x, y, _ = cam(b).tela(cam(a).mundo(X, Y, np.minimum(z, 1e4).astype(float))); dx, dy = (x - X)[ok], (y - Y)[ok]; anda.append(np.median(np.hypot(dx, dy)))
    for nome in ('vai', 'vem'):
        for troca, sx, sy in itertools.product((0, 1), (1, -1), (1, -1)): v = g[nome][ok]; u = v[:, ::-1] if troca else v; E.setdefault((nome, troca, sx, sy), []).append(np.median(np.hypot(sx * u[:, 0] - dx, sy * u[:, 1] - dy)))
R = sorted((float(np.mean(v)), k) for k, v in E.items()); certo = float(np.mean(E['vai', 0, 1, 1])); print('VETOR areia anda %.2f px por quadro; erro do vetor como gravado %.3f px; melhor leitura %s com %.3f px' % (np.mean(anda), certo, R[0][1], R[0][0]), flush=True)
if certo > .25 and R[0][0] < .5 * certo:
    nome, troca, sx, sy = R[0][1]; print('VETOR acertando os arquivos', flush=True); f = lambda v: (v[..., ::-1] if troca else v) * np.array((sx, sy), np.float32)
    for k in K: p = f'{D}/guia/g{k:05d}.npz'; g = dict(np.load(p)); a, b = (g['vai'], g['vem']) if nome == 'vai' else (g['vem'], g['vai']); g['vai'], g['vem'] = f(a).astype(np.float32), f(b).astype(np.float32); np.savez_compressed(p, **g)
