# vetor.py: o quadro do meio feito com o que o Blender sabe: para onde cada ponto vai (vetor) e quem está na frente (profundidade). Nada é adivinhado onde um dos dois quadros viu o ponto
import numpy as np
import comum as C
def de_um_lado(img, g, chave):
    """a imagem levada para o instante do meio; busca com Lanczos no lugar exato, sem borrar com a soma dos vizinhos"""
    v = g[chave]; z = np.where(g['z'] > 1e5, 1e5, g['z']).astype(np.float32); dx, dy, zz, ok = C.espalha(None, z, v[..., 0], v[..., 1]); H, W = z.shape; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); x, y = X - dx, Y - dy; ok &= (x > -1) & (x < W) & (y > -1) & (y < H); return C.busca(img, x, y), np.where(ok, zz, np.inf), ok
def meio(a, b, ga, gb, reserva=None, tol=.012, misto=False):
    """misto: só a areia parada vem do vetor; bicho, sombra que andou (o vetor da areia não sabe da sombra) e areia que anda vêm da reserva"""
    A, za, oa = de_um_lado(a, ga, 'vai'); B, zb, ob = de_um_lado(b, gb, 'vem'); igual = oa & ob & (np.abs(za - zb) < tol * np.minimum(za, zb)); wa = np.where(igual, .5, np.where(oa & (za < zb), 1., 0.)); wb = np.where(igual, .5, np.where(ob & (zb <= za) & ~igual & ~(oa & (za < zb)), 1., 0.)); furo = ~(oa | ob)
    wa, wb = C.borra(wa.astype(np.float32), .7), C.borra(wb.astype(np.float32), .7); s = np.maximum(wa + wb, 1e-4)[..., None]; r = (A * wa[..., None] + B * wb[..., None]) / s
    if misto and reserva is not None:
        mexe = C.engorda(~igual, 1) | C.engorda((np.abs(C.borra(A, 2.) - C.borra(B, 2.)).max(-1) > .035) & igual, 4)
        for g, k in ((ga, 'vai'), (gb, 'vem')): dx, dy, _, ok = C.espalha(None, np.minimum(g['z'], 1e5).astype(np.float32), g[k][..., 0], g[k][..., 1]); H, W = dx.shape; Y, X = np.mgrid[0:H, 0:W]; mexe |= C.engorda(np.where(ok, g['quem'][np.clip(np.round(Y - dy).astype(int), 0, H - 1), np.clip(np.round(X - dx).astype(int), 0, W - 1)] != 0, True), 3)
        m = C.borra(mexe.astype(np.float32), 1.5)[..., None]; return r * (1 - m) + reserva * m, mexe.mean()
    if furo.any(): m = C.borra(C.engorda(furo, 1).astype(np.float32), .7)[..., None]; r = r * (1 - m) + (reserva if reserva is not None else (a + b) / 2) * m
    return r, furo.mean()
