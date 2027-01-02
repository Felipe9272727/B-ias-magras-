# mede.py <quais membros, ex. D1,garraE ou todos> <vistas?>: pontas, comprimento, raio por fatia e closes com regua ao longo do membro
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
from malha import *
import membros as mb
from PIL import Image, ImageDraw
quais = argumentos()[0] if argumentos() else 'todos'
z = np.load(PH + '/corpo_base_v0.npz'); V, F, U, M, pelo = z['V'].astype(float), z['F'].astype(int), z['U'], z['M'], z['pelo']
Fc = F[~pelo]; G = grafo(V, Fc)
_, cr = normais(V, Fc); ar = np.linalg.norm(cr, axis=1) / 2; area = sum(np.bincount(Fc[:, k], ar / 3, len(V)) for k in range(3))
topo = np.flatnonzero((np.hypot(V[:, 0], V[:, 1]) < .003) & (area > 0)); src = topo[np.argmax(V[topo, 2])]
d = anda(G, src); diz('distancia pronta, maior', np.nanmax(d[np.isfinite(d)]))
pk = mb.picos(d, G, .006)
print('PICOS ponto, distancia mm, encontro mm, lugar mm')
for p, v, e in pk: print('  ', p, round(v * 1000, 1), round(e * 1000, 1), (V[p] * 1000).round(1))
np.savez(SA + '/picos.npz', p=np.array([p for p, _, _ in pk]), v=np.array([(v, e) for _, v, e in pk]))
diz('fim dos picos')
