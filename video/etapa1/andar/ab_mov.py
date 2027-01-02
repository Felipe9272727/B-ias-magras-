"""python3 ab_mov.py <plano> <pasta ab da LUZ> <pasta dos blocos> <esqueleto.json> <andar_praia_v5.npz> <pasta de saída>: o movimento de todos os bichos de um plano da abertura. É o mov_ab.py da LUZ, e quem anda ganha um trecho do andar aprovado (passeio_ab.py)"""
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); nome, AB, B, ESQ, PRAIA, SAI = sys.argv[1:7]; sys.path[:0] = [AB, AQUI]; sys.argv = ['mov_ab.py', nome, B, ESQ, SAI]
import mov_ab as m, passeio_ab
do_motor = m.melhor
def melhor(p, piso):
    w = p.get('passeio')
    if not w: return do_motor(p, piso)
    r = passeio_ab.trecho(dict(np.load(PRAIA)), m.e, piso, w['de'], w['ritmo'], int(round(p['dur'] * 30)) + 1, w['fim'], p['rumo'], w['braco']); return r, m.falha(r, piso)
m.melhor = melhor
if __name__ == '__main__':
    from multiprocessing import Pool
    T = list(enumerate(m.P.bichos(nome)))
    if os.environ.get('UM') == '1': [m.um(x) for x in T]
    else:
        with Pool(min(4, max(len(T), 1))) as q: q.map(m.um, T, chunksize=1)
