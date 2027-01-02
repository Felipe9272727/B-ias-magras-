"""python3 mov_ab.py <plano> <pasta dos blocos> <esqueleto.json> <pasta de saída>: o movimento de cada bicho de um plano da abertura, com o motor do ANDAR. Um arquivo por bicho: ab_0.npz, ab_1.npz...; a concha vai como peça no do primeiro"""
import json, math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); nome, B, ESQ, SAI = sys.argv[1:5]; sys.path[:0] = [AQUI, B + '/praia', B + '/andar', B + '/chao']
import lugar as L; L.usa()
import passos, planos
import planos_ab as P
e = passos.Esqueleto(ESQ); dur = P.QUADROS[nome] / 30 + 12 / 30; m0 = None
for i, b in enumerate(P.bichos(nome)):
    p = dict(nome=nome, chao='praia', qps=30, dur=dur + .1, afunda=.0022, **b['plano']); m = passos.anda(p, e, b.get('chao', L.com_pedra)); N = [str(x) for x in m['pecas']]; i_ = [k for k, n in enumerate(N) if n != 'provisao']; W = np.asarray(m['mundo'], float); m['pecas'] = np.array([N[k] for k in i_]); m['mundo'] = m['mundo'][:, i_]; info = json.loads(str(m['info']))
    print('BICHO', i, b.get('quem', ''), 'casco de', np.round(L.local(*W[0, N.index('corpo'), :2, 3]), 2), 'a', np.round(L.local(*W[-1, N.index('corpo'), :2, 3]), 2), 'erro da pata mm', round(float(np.max(np.abs(np.asarray(m['ponta'])[..., 2] - b.get('chao', L.com_pedra)(np.asarray(m['ponta'])[..., 0], np.asarray(m['ponta'])[..., 1]))[np.asarray(m['apoio'], bool)])) * 1000, 1), flush=True)
    c = b.get('concha')
    if c:                                                                # a concha anda presa na palma até a hora de soltar; nessa hora ela está exatamente no lugar dela em cima da pedra
        w = W[:, N.index('pinca_E_palma')]; T = np.arange(len(w)) / 30; q = int(round(c['solta'] * 30)) if 'solta' in c else None
        if q is not None: fim = P.concha_na_pedra(L); X = w @ (np.linalg.inv(w[q]) @ fim); X[q:] = fim
        else: X = w @ np.array(c['pega'], float)
        m['pecas'] = np.append(m['pecas'], 'concha'); m['mundo'] = np.concatenate([m['mundo'], X[:, None].astype(np.float32)], 1); g = np.degrees(np.arccos(np.clip(X[:, 2, 2], -1, 1))); print('CONCHA inclina de', round(float(g[0]), 1), 'a', round(float(g[-1]), 1), 'graus; mais alta', round(float(X[:, 2, 3].max() - L.nivel_pedra()) * 1000), 'mm acima da pedra', flush=True)
    passos.grava(f'{SAI}/ab_{i}.npz', m)
