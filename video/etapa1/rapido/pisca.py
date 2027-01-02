"""pisca.py <pasta>: cintilação em quadros seguidos. Para cada prova: erro de cada quadro contra a referência do MESMO quadro; o que muda desse erro de um quadro para o outro é o que pisca (movimento de verdade não conta).
ponto = desvio ponto a ponto; mancha = depois de borrar 3 pontos (é o que o olho vê piscar); pior = no pior quadrado de 32; verdade = quanto a própria imagem muda de um quadro para o outro, depois de borrar (o movimento, para comparar)"""
import glob, os, sys
import numpy as np
from mede import le, borra, casas
def pisca(p, mostra=True):
    N = {}
    for f in glob.glob(p + '/*_0????.png'): N.setdefault(os.path.basename(f)[:-10], []).append(f[-9:-4])
    Q = sorted(N.pop('r1')); N.pop('r2', None); ref = {q: le(f'{p}/r1_{q}.png') for q in Q}; R = {}; bor = {q: borra(ref[q], 3.) for q in Q}; verdade = float(np.sqrt(np.mean([((bor[a] - bor[b]) ** 2).mean() for a, b in zip(Q, Q[1:])])))
    for n in sorted(N):
        L = [q for q in Q if q in N[n]]; E = {q: le(f'{p}/{n}_{q}.png') - ref[q] for q in L}; D = [E[b] - E[a] for a, b in zip(L, L[1:])]; G = [borra(d, 3.) for d in D]
        R[n] = dict(ponto=float(np.sqrt(np.mean([(d ** 2).mean() for d in D]) / 2)), mancha=float(np.sqrt(np.mean([(g ** 2).mean() for g in G]) / 2)), pior=float(np.sqrt(max(casas(g ** 2).max() for g in G) / 2)), erro=float(np.sqrt(np.mean([(E[q] ** 2).mean() for q in L]))))
        if mostra: print('PISCA %-10s %d quadros: ponto %.2f  mancha %.3f  pior %.2f  erro com o ruído da referência %.2f   (a imagem muda %.2f)' % (n, len(L), R[n]['ponto'], R[n]['mancha'], R[n]['pior'], R[n]['erro'], verdade))
    return R
if __name__ == '__main__': pisca(sys.argv[1])
