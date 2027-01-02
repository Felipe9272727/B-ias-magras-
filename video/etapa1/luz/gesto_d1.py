"""gesto_d1.py: o movimento do close da pinça esquerda (D1, demo 10 a 15 s), tirado da própria Cena A: o trecho em que a espiral olha para a câmera, em câmera lenta (o bicho respira, troca o peso, mexe os olhos), e por cima a pinça abre e fecha devagar.
uso: python3 gesto_d1.py <cenaA.npz> <esqueleto.json> <saida.npz>"""
import json, sys
import numpy as np
ent, esq, sai = sys.argv[1:4]; d = dict(np.load(ent, allow_pickle=False)); E = json.load(open(esq))['pecas']; N = [str(x) for x in d['pecas']]; q = float(d['qps']); pal, ded = N.index('pinca_E_palma'), N.index('pinca_E_dedo'); n0 = np.array((1., -.016, -.015)); m0 = np.array((.0788, -.0049, -.0157)) - E['pinca_E_palma']['pivo']
DUR, LENTO = 7.0, .205                                             # segundos que saem; quanto do tempo da cena passa em cada segundo
M = d['mundo'].astype(float); n = M[:, pal, :3, :3] @ n0; c = M[:, pal, :3, :3] @ m0 + M[:, pal, :3, 3]; az = np.degrees(np.arctan2(n[:, 1], n[:, 0])) % 360; el = np.degrees(np.arcsin(n[:, 2])); J = int(np.ceil(DUR * LENTO * q)) + 1
anda = np.r_[0, 1000 * np.linalg.norm(np.diff(c, axis=0), axis=1)]; nota = np.abs((az - 318 + 180) % 360 - 180) + 1.5 * np.abs(el) + 2000 * np.maximum(.035 - c[:, 2], 0) + 4 * anda; nota[: int(6.5 * q)] += 1e3; media = np.convolve(nota, np.ones(J) / J, 'valid'); k = int(np.argmin(media))      # já parado (depois de 6,5 s), espiral de frente, mão alta e quieta
T = int(round(DUR * q)) + 1; t = np.arange(T) / q; u = k + t * LENTO * q; i = np.minimum(u.astype(int), len(M) - 2); f = u - i; g = np.exp(-.5 * (np.arange(-12, 13) / 4.) ** 2); g /= g.sum()
def lento(v):
    if v.dtype.kind not in 'f': return v[np.round(u).astype(int)]
    w = f.reshape((-1,) + (1,) * (v.ndim - 1)); x = v[i].astype(float) * (1 - w) + v[i + 1] * w; x = np.concatenate([2 * x[:1] - x[12:0:-1], x, 2 * x[-1:] - x[-2:-14:-1]]); return np.stack([np.tensordot(g, x[a:a + 25], 1) for a in range(T)])
W = lento(M); a, _, b = np.linalg.svd(W[..., :3, :3]); W[..., :3, :3] = a @ b
ax = np.array(E['pinca_E_dedo']['eixos'][0], float); ax /= np.linalg.norm(ax); K = np.array(((0, -ax[2], ax[1]), (ax[2], 0, -ax[0]), (-ax[1], ax[0], 0)))
gira = lambda g: np.eye(3) + np.sin(np.radians(g)) * K + (1 - np.cos(np.radians(g))) * K @ K
ponta = np.array(E['pinca_E_dedo']['ponta']) - E['pinca_E_dedo']['pivo']; fixa = np.array(E['pinca_E_palma']['ponta_fixa']) - E['pinca_E_dedo']['pivo']; vao = lambda g: np.linalg.norm(gira(g) @ ponta - fixa); sinal = 1 if vao(20) > vao(0) else -1
s = lambda a, b: (lambda u: u ** 3 * (10 - 15 * u + 6 * u * u))(np.clip((t - a) / (b - a), 0, 1)); ang = sinal * (22 * (s(.7, 2.0) - s(2.8, 4.1)) + 6 * s(4.5, 5.8)); piv = np.array(E['pinca_E_dedo']['pivo']) - E['pinca_E_palma']['pivo']
for j in range(T): W[j, ded, :3, :3] = W[j, pal, :3, :3] @ gira(ang[j]); W[j, ded, :3, 3] = W[j, pal, :3, :3] @ piv + W[j, pal, :3, 3]
W[:, N.index('dobra_pinca_E_dedo')] = W[:, ded]                       # a pele da junta anda presa ao dedo; sem isto ela ficava na palma e a junta abria um rasgo preto
# a pose no mundo: girado 42 graus para o sol bater na espiral, num canto plano a 9 cm da cova. Conta de 02/01/2027 sobre o chão do commit d91bc5f: os oito pés ficam 3,6 mm dentro da areia, com erro de até 0,3 mm
POSE = np.array([[0.74312, 0.66915, -0.0032, 0.04211], [-0.669, 0.74305, 0.01785, 0.07667], [0.01432, -0.01113, 0.99984, 0.00129]] + [[0, 0, 0, 1.]])
W = POSE @ W; r_ponta = lento(d['ponta']) @ POSE[:3, :3].T + POSE[:3, 3]
if 'provisao' in N: W[:, N.index('provisao'), 2, 3] = -1.
r = {a: (lento(v) if v.ndim and len(v) == len(M) else v) for a, v in d.items()}; r['mundo'] = W.astype(d['mundo'].dtype); r['ponta'] = r_ponta.astype(d['ponta'].dtype); r['pisadas'] = d['pisadas'][:0]; np.savez_compressed(sai, **r)
print('GESTO D1: cena de %.2f a %.2f s, %.2f da velocidade; espiral olhando para %.0f a %.0f graus, inclinada %.0f a %.0f; anda no máximo %.2f mm por quadro; dedo abre %.1f mm' % (k / q, u[-1] / q, LENTO, az[k:k + J].min(), az[k:k + J].max(), el[k:k + J].min(), el[k:k + J].max(), 1000 * np.linalg.norm(np.diff(W[:, pal, :3, 3], axis=0), axis=1).max(), 1000 * (vao(sinal * 22) - vao(0))))
