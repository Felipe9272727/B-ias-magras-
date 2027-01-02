"""gesto_d1.py: gesto PROVISÓRIO do close da pinça esquerda (demo 10 a 15 s), até o bloco ANDAR mandar o dele: o bicho parado como na Cena A, a pinça abre e fecha devagar.
uso: python3 gesto_d1.py <cenaA.npz> <esqueleto.json> <saida.npz>"""
import json, sys
import numpy as np
ent, esq, sai = sys.argv[1:4]; d = dict(np.load(ent, allow_pickle=False)); E = json.load(open(esq))['pecas']; N = [str(x) for x in d['pecas']]; q = float(d['qps']); pal, ded = N.index('pinca_E_palma'), N.index('pinca_E_dedo'); n0 = np.array((1., -.016, -.015)); m0 = np.array((.0788, -.0049, -.0157)) - E['pinca_E_palma']['pivo']
M = d['mundo'].astype(float); n = M[:, pal, :3, :3] @ n0; c = M[:, pal, :3, :3] @ m0 + M[:, pal, :3, 3]; az = np.degrees(np.arctan2(n[:, 1], n[:, 0])) % 360; nota = np.abs((az - 308 + 180) % 360 - 180) + 200 * np.maximum(.035 - c[:, 2], 0) * 10 + 60 * np.abs(n[:, 2]); nota[: int(4 * q)] += 1e3; k = int(np.argmin(nota))      # a pose da própria cena em que a espiral olha para a câmera
ax = np.array(E['pinca_E_dedo']['eixos'][0], float); ax /= np.linalg.norm(ax); K = np.array(((0, -ax[2], ax[1]), (ax[2], 0, -ax[0]), (-ax[1], ax[0], 0)))
gira = lambda g: np.eye(3) + np.sin(np.radians(g)) * K + (1 - np.cos(np.radians(g))) * K @ K
ponta = np.array(E['pinca_E_dedo']['ponta']) - E['pinca_E_dedo']['pivo']; fixa = np.array(E['pinca_E_palma']['ponta_fixa']) - E['pinca_E_dedo']['pivo']; vao = lambda g: np.linalg.norm(gira(g) @ ponta - fixa); sinal = 1 if vao(20) > vao(0) else -1; T = int(5 * q) + 1
t = np.arange(T) / q; s = lambda a, b: (lambda u: u ** 3 * (10 - 15 * u + 6 * u * u))(np.clip((t - a) / (b - a), 0, 1)); ang = sinal * 22 * (s(.9, 2.1) - s(2.9, 4.2)); W = np.repeat(M[k][None], T, 0); R0 = M[k, pal, :3, :3]; piv = R0 @ (np.array(E['pinca_E_dedo']['pivo']) - E['pinca_E_palma']['pivo']) + M[k, pal, :3, 3]
for i in range(T): W[i, ded, :3, :3] = R0 @ gira(ang[i]); W[i, ded, :3, 3] = piv
if 'provisao' in N: W[:, N.index('provisao'), 2, 3] = -1.
r = {a: (np.repeat(v[k][None], T, 0) if v.ndim and len(v) == len(M) else v) for a, v in d.items()}; r['mundo'] = W.astype(d['mundo'].dtype); r['pisadas'] = d['pisadas'][:0]; np.savez_compressed(sai, **r)
print('GESTO pose do quadro %d; espiral em %s olhando para %.0f graus, inclinada %.0f; dedo abre %.1f mm' % (k + 1, c[k].round(3), az[k], np.degrees(np.arcsin(n[k, 2])), 1000 * (vao(sinal * 22) - vao(0))))
