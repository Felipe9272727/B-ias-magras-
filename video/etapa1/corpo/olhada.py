# olhada.py: barriga, olhos e boca de perto, com regua em mm no referencial do contrato
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
import vista as vt
z = np.load(PH + '/corpo_base_v0.npz'); k = ~z['pelo'].astype(bool); V, F, U, M = z['V'].astype(float), z['F'].astype(int)[k], z['U'].astype(float)[k], z['M'].astype(int)[k]
imgs = vt.prepara_cena(); o = vt.objeto('foto', V, F, U, M, imgs)
c = V[F].mean(1); x = np.abs(c[:, 0]); tronco = (x < .044)
o2 = vt.objeto('tronco', V, F[tronco], U[tronco], M[tronco], imgs); o.hide_render = True
def foto(nome, cen, olho, cima, larg, res, eu, ev, passo, n):
    pix = camera_orto(cen, olho, cima, larg, res, 1.); return quadricula(fotografa('g', 24), pix, cen, eu, ev, passo, n, nome)
folha([foto('barriga de baixo x/y', (0, .005, 0), (0, 0, -1), (0, -1, 0), .07, (1600, 1700), 0, 1, .002, 30)], 1, 'barriga', 1700, 88)
folha([foto('barriga de tras x/z', (0, .03, -.005), (0, 1, 0), (0, 0, 1), .07, (1600, 1100), 0, 2, .002, 30)], 1, 'tras', 1700, 88)
folha([foto('barriga inclinada', (0, .012, -.015), (0, .7, -.7), (0, -.7, -.7), .06, (1500, 1300), 0, 1, .002, 30)], 1, 'barriga_inclinada', 1600, 88)
folha([foto('frente x/z', (0, -.03, .0), (0, -1, 0), (0, 0, 1), .075, (1700, 1000), 0, 2, .002, 30)], 1, 'frente', 1700, 88)
folha([foto('cima x/y', (0, -.015, .02), (0, 0, 1), (0, 1, 0), .085, (1700, 1000), 0, 1, .002, 30)], 1, 'cima', 1700, 88); diz('fim')
