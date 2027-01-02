# planeja.py <contornos.npz> <plano, ex. P4, ou quadros 403-415> [K=8] [n=3] [folga=14]      para o reaproveitamento de fundo: quais quadros saem inteiros e, nos do meio, que retângulos da tela precisam de render. Grava $SAIDA/fundo_<plano>.json (lido pelo rende_fundo.py) e .npz (lido pelo junta_fundo.py)
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C, mascara as M
o = dict(K='8', n='3', folga='14'); o.update(a.split('=', 1) for a in sys.argv[3:]); KF, NR, FO = (int(o[k]) for k in ('K', 'n', 'folga')); B = M.Bicho(sys.argv[1]); Z = 4; W, H = 1920 // Z, 1080 // Z; p = sys.argv[2]; Y, X = np.mgrid[0:H, 0:W].astype(float)
Q = [k for k, v in zip(sorted(B.q), B.plano) if v == p] if p[0] == 'P' else list(range(int(p.split('-')[0]), int(p.split('-')[1]) + 1)); I = sorted(set(Q[::KF]) | {Q[-1]}); cam = {k: M.Pequena(B.camera(k), Z) for k in Q}; S = {k: B.mancha(k, cam[k], W, H, folga=max(1, FO // Z)) for k in Q}; R, N, A_, B_ = {}, {}, {}, {}
for a, b in zip(I, I[1:]):
    for m in range(a + 1, b):
        mud = [np.any([M.leva_chao(S[t], cam[t], cam[m], W, H, X, Y) for t in lado], 0) for lado in (range(a, m + 1), range(m, b + 1))]; f = C.engorda(S[m] | mud[0] & mud[1], 2); N[m], A_[m], B_[m] = f, mud[0], mud[1]; R[m] = [[int(max(0, r[0] * Z - 16)), int(max(0, r[1] * Z - 16)), int(min(1920, r[2] * Z + 16)), int(min(1080, r[3] * Z + 16))] for r in M.retangulos(f, NR, 8)[1]]
ar = [sum((r[2] - r[0]) * (r[3] - r[1]) for r in v) / (1920 * 1080) for v in R.values()]; nome = f'fundo_{p}'; s = os.environ.get('SAIDA', '.')
json.dump(dict(K=KF, inteiros=I, retangulos={str(k): v for k, v in R.items()}), open(f'{s}/{nome}.json', 'w')); np.savez_compressed(f'{s}/{nome}.npz', quadro=np.array(sorted(N)), falta=np.packbits(np.array([N[k] for k in sorted(N)]), axis=-1), muda_a=np.packbits(np.array([A_[k] for k in sorted(N)]), axis=-1), muda_b=np.packbits(np.array([B_[k] for k in sorted(N)]), axis=-1), tamanho=np.array([W, H, Z]))
print(f'PLANEJA {p}: {len(I)} inteiros, {len(R)} do meio com {np.mean(ar):.0%} da tela em ate {NR} retangulos (mancha exata {np.mean([v.mean() for v in N.values()]):.0%}); pixels no total: {(len(I) + sum(ar)) / len(Q):.0%} do que seria')
