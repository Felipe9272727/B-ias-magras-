"""Corta o relevo real (Copernicus GLO-30) em leque visto da praia e guarda em dados/teide_v3.npz. Roda em qualquer python com numpy e PIL.
uso: python3 teide_dados.py <Copernicus_DSM_COG_10_N28_00_W017_00_DEM.tif> <saida.npz>"""
import sys, math
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
LA, LO, EIXO = 28.0298, -16.5522, 325.0      # canto sudeste da praia de La Tejita; eixo da camera (azimute)
im = Image.open(sys.argv[1]); t = im.tag_v2[33922]; e = im.tag_v2[33550]; A = np.asarray(im, np.float32); A = np.where(A < -500, 0, A)
def Z(la, lo):
    x = (lo - t[3]) / e[0]; y = (t[4] - la) / e[1]; i = np.clip(np.floor(x).astype(int), 0, A.shape[1] - 2); j = np.clip(np.floor(y).astype(int), 0, A.shape[0] - 2); fx = x - i; fy = y - j
    return (A[j, i] * (1 - fx) + A[j, i + 1] * fx) * (1 - fy) + (A[j + 1, i] * (1 - fx) + A[j + 1, i + 1] * fx) * fy
az = np.arange(-85, 75.01, .05); r = np.concatenate([np.geomspace(200, 2000, 90)[:-1], np.geomspace(2000, 17000, 130)[:-1], np.arange(17000, 33000, 90.), np.linspace(33000, 46000, 24)])
g = np.radians(EIXO + az)[None]; R = r[:, None]; lat = LA + R * np.cos(g) / 111320; z = (lat > 28.0003) * Z(lat, LO + R * np.sin(g) / (111320 * math.cos(math.radians(LA)))); q = np.round(np.maximum(z, 0) * 10).astype(np.int32); d = np.diff(q, axis=0, prepend=0)
assert abs(d).max() < 32767; np.savez_compressed(sys.argv[2], dz=d.astype(np.int16), r=r.astype(np.float32), az=az.astype(np.float32)); Re = 6371000 / .87; el = np.degrees(np.arctan2(z - 1.2 - R * R / 2 / Re, R)); k = np.unravel_index(np.argmax(el[250:420]), el[250:420].shape)
print(z.shape, 'cume', z.max().round(1), 'm; ponto mais alto do ceu', el.max().round(2), 'graus'); m = el.max(0)
for a in range(-85, 76, 5): i = int(round((a + 85) / .05)); print(a, round(float(m[i]), 2), end=' | ')
