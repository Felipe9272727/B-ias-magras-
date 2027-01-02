"""python3 semente.py <pasta praia> <pasta do chao.py> <esqueleto.json> <semente…>: qual sorteio de passadas serve melhor aos planos da praia. Só as patas, 30 quadros por segundo.
Uma linha por semente: pé no chão que a pata não alcança, pé fora do alvo no ar, batida que sobra entre vizinhas, graus fora da faixa do CORPO, dáctilo mais deitado, e as pisadas da D1 no plano (b)"""
import io, json, contextlib, os, sys
import numpy as np
import praia_anda as pa, passos as ps
p0, costa, rot = pa.arma(); e = ps.Esqueleto(sys.argv[3]); FX = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faixa_patas.json'))); FX = FX.get('faixa', FX); ceu = lambda A, k, v: np.degrees(np.arcsin(np.einsum('nj,nj->n', v, A.Rc[k][:, 2]) / np.linalg.norm(v, axis=1)))
for sem in map(int, sys.argv[4:]):
    with contextlib.redirect_stdout(io.StringIO()):
        A, p = ps.monta_cena(dict(p0, semente=sem), e, costa.altura, rot.AFUNDA); k = np.array([A.i(t) for t in np.arange(0, 10.2, 1 / 30)]); ang, er, pts, ap = ps.patas_ang(A, k)
    T, chao_, ar, fora, deita = A.t[k], [], [], [], []
    for i, x in enumerate(ps.PATAS):
        j = int(A.erro_apoio[x].argmax()); chao_.append((round(float(A.erro_apoio[x][j]), 1), x, round(float(T[j]), 2))); ar.append((round(er[x]['pior_mm'], 1), x)); o = A.osso[x]; g = ceu(A, k, o[:, 2] - o[:, 3]); deita.append((round(float(g.min())) - (30 if x[1] == '4' else 40), x, round(float(T[g.argmin()]), 2)))
        for y in ps.PARTES:
            n = f'pata_{x}_{y}'; l = np.array(FX[n], float).reshape(-1, 2) if n in FX else np.zeros((0, 2)); g = np.degrees(ang[n]).reshape(len(T), -1)
            for c in range(min(g.shape[1], len(l))): f = np.maximum(l[c, 0] - g[:, c], g[:, c] - l[c, 1]); fora.append((round(float(f.max())), x, y, c, round(float(T[f.argmax()]), 2)))
    b = sorted(((v[0], n, v[1]) for n, v in A.bate.items()), reverse=True); nota = max(chao_)[0] + .25 * max(ar)[0] + b[0][0] + .25 * max(fora)[0] + max(0, -min(deita)[0])
    print('semente %3d nota %.1f | no chão' % (sem, nota), sorted(chao_)[-2:], '| no ar', sorted(ar)[-2:], '| batida', b[:2], '| faixa', sorted(fora)[-2:], '| folga do dáctilo', min(deita), '| D1 em b', [(round(float(l[0]), 2), round(float(l[1]), 2), [round(float(v), 3) for v in l[2]]) for l in A.ap['D1'] if 6.2 < l[0] < 8.6], flush=True)
