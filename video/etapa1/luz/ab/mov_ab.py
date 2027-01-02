"""python3 mov_ab.py <plano> <pasta dos blocos> <esqueleto.json> <pasta de saída>: o movimento de cada bicho de um plano da abertura, com o motor do ANDAR. Um arquivo por bicho: ab_0.npz, ab_1.npz...; a concha vai como peça no do primeiro"""
import json, math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); nome, B, ESQ, SAI = sys.argv[1:5]; sys.path[:0] = [AQUI, B + '/praia', B + '/andar', B + '/chao']
import lugar as L; L.usa()
import passos, planos
import costa as C
import planos_ab as P
e = passos.Esqueleto(ESQ); dur = P.QUADROS[nome] / 30 + 12 / 30
def falha(m, piso):
    """mm: o pior afastamento entre a ponta que devia estar no chão e o chão"""
    q = np.asarray(m['ponta']); return float(np.max(np.abs(q[..., 2] - piso(q[..., 0], q[..., 1]))[np.asarray(m['apoio'], bool)])) * 1000
def melhor(p, piso):
    """o sorteio de passada às vezes deixa um pé sem alcance: tenta outros, sempre na mesma ordem, e fica com o primeiro bom"""
    B_ = None
    for k in range(8):
        m = passos.anda(dict(p, semente=p.get('semente', 1) + 100 * k), e, piso); f = falha(m, piso)
        if B_ is None or f < B_[1]: B_ = (m, f)
        if f < 5.5: break
    return B_
def um(ib):
    i, b = ib; piso = b.get('chao', L.com_pedra) or C.altura
    p = dict(nome=nome, chao='praia', qps=30, dur=dur + .1, afunda=.0022, **b['plano']); m, err = melhor(p, piso); N = [str(x) for x in m['pecas']]; i_ = [k for k, n in enumerate(N) if n != 'provisao']; W = np.asarray(m['mundo'], float); m['pecas'] = np.array([N[k] for k in i_]); m['mundo'] = m['mundo'][:, i_]; info = json.loads(str(m['info']))
    print('BICHO', i, b.get('quem', ''), 'casco de', np.round(L.local(*W[0, N.index('corpo'), :2, 3]), 2), 'a', np.round(L.local(*W[-1, N.index('corpo'), :2, 3]), 2), 'erro da pata mm', round(err, 1), flush=True)
    c = b.get('concha')
    if c and 'fixa' in c: X = np.tile(P.concha_no_chao(L, c['fixa']), (len(W), 1, 1)); m['pecas'] = np.append(m['pecas'], 'concha'); m['mundo'] = np.concatenate([m['mundo'], X[:, None].astype(np.float32)], 1)
    elif c:                                                                # a concha anda presa na palma até a hora de soltar; nessa hora ela está exatamente no lugar dela em cima da pedra
        w = W[:, N.index('pinca_E_palma')]; T = np.arange(len(w)) / 30; q = int(round(c['solta'] * 30)) if 'solta' in c else None
        R_, o = w[:, :3, :3], w[:, :3, 3]; ponta = R_ @ (passos.pega(e, 'E') - np.array(e.p['pinca_E_palma']['pivo'], float)) + o; u = ponta - o; u[:, 2] = 0; u /= np.linalg.norm(u, axis=1)[:, None]      # a boca da pinça e para onde ela aponta
        if q is not None:
            fim = P.concha_na_pedra(L); X = w @ (np.linalg.inv(w[q]) @ fim); X[q:] = fim; v = ponta[q] - fim[:3, 3]; print('SOLTA: boca da pinça a', np.round(np.array(L.local(*ponta[q, :2])) * 1000 - np.array(L.CONCHA) * 1000, 1), 'mm do meio da concha e', round(float(v[2]) * 1000, 1), 'mm acima do fundo dela; corre até lá', [np.round(np.r_[L.local(*ponta[k, :2]), ponta[k, 2] - L.nivel_pedra()] * 1000).astype(int).tolist() for k in range(0, len(w), 8)], flush=True)
        else:
            X = np.tile(np.eye(4), (len(w), 1, 1)); X[:, :3, 0] = np.c_[u[:, 1], -u[:, 0], 0 * u[:, 0]]; X[:, :3, 1] = -u; X[:, :3, 3] = ponta + u * .019 - np.array((0, 0, .0095))
        m['pecas'] = np.append(m['pecas'], 'concha'); m['mundo'] = np.concatenate([m['mundo'], X[:, None].astype(np.float32)], 1); g = np.degrees(np.arccos(np.clip(X[:, 2, 2], -1, 1))); print('CONCHA inclina de', round(float(g[0]), 1), 'a', round(float(g[-1]), 1), 'graus; mais alta', round(float(X[:, 2, 3].max() - L.nivel_pedra()) * 1000), 'mm acima da pedra', flush=True)
    if hasattr(P, 'rosto_de'): m.update(P.rosto_de(b, i, len(m['mundo'])))
    passos.grava(f'{SAI}/ab_{i}.npz', m)


if __name__ == '__main__':
    from multiprocessing import Pool
    T = list(enumerate(P.bichos(nome)))
    if len(T) > 1 and os.environ.get('UM') != '1':
        with Pool(min(4, len(T))) as q: q.map(um, T, chunksize=1)
    else: [um(x) for x in T]
