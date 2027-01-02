"""pisca.py <pasta>: cintilação em quadros seguidos. Para cada prova: erro de cada quadro contra a referência do MESMO quadro (média de r1 e r2); o que muda desse erro de um quadro para o outro é o que pisca (movimento de verdade não conta). O ruído da própria referência é medido pela diferença entre r1 e r2 e descontado.
ponto = desvio ponto a ponto; mancha = depois de borrar 3 pontos (é o que o olho vê piscar); pior = mancha no pior quadrado de 32; verdade = quanto a própria imagem muda de um quadro para o outro, depois de borrar (o movimento, para comparar)"""
import glob, os, sys
import numpy as np
from mede import le, borra, casas
def pisca(p, mostra=True):
    N = {}
    for f in glob.glob(p + '/*_0????.png'): N.setdefault(os.path.basename(f)[:-10], []).append(f[-9:-4])
    Q = sorted(N.pop('r1')); dois = sorted(N.pop('r2', [])) == Q; A = {q: le(f'{p}/r1_{q}.png') for q in Q}; B = {q: le(f'{p}/r2_{q}.png') for q in Q} if dois else A; ref = {q: (A[q] + B[q]) / 2 for q in Q}; R = {}; bor = {q: borra(ref[q], 3.) for q in Q}
    rp = float(np.mean([(((A[q] - B[q]) / 2) ** 2).mean() for q in Q])); rm = np.mean([casas(borra((A[q] - B[q]) / 2, 3.) ** 2) for q in Q], axis=0); verdade = float(np.sqrt(np.mean([((bor[a] - bor[b]) ** 2).mean() for a, b in zip(Q, Q[1:])]))); raiz = lambda v: float(np.sqrt(max(0., v)))
    for n in sorted(N):
        L = [q for q in Q if q in N[n]]
        if len(L) < 2: continue
        E = {q: le(f'{p}/{n}_{q}.png') - ref[q] for q in L}; D = [E[b] - E[a] for a, b in zip(L, L[1:])]; G = np.mean([casas(borra(d, 3.) ** 2) for d in D], axis=0) / 2 - rm
        R[n] = dict(ponto=raiz(np.mean([(d ** 2).mean() for d in D]) / 2 - rp), mancha=raiz(G.mean()), pior=raiz(G.max()), erro=raiz(np.mean([(E[q] ** 2).mean() for q in L]) - rp))
        if mostra: print('PISCA %-10s %d quadros: ponto %.2f  mancha %.3f  pior %.2f  erro %.2f   (a imagem muda %.2f)' % (n, len(L), R[n]['ponto'], R[n]['mancha'], R[n]['pior'], R[n]['erro'], verdade))
    return R
if __name__ == '__main__': pisca(sys.argv[1])
