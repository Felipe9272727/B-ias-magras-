"""Recorta o relevo real do sul da Islandia (Copernicus GLO-30, tres ladrilhos) para o voo alto. python3 mundo_dados.py <pasta com 020.tif 019.tif 018.tif> <saida.npz>"""
import sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; A = np.concatenate([np.asarray(Image.open(f'{sys.argv[1]}/{w}.tif'), np.float32) for w in ('020', '019', '018')], 1); A = np.where(A < 0, 0, A)
h, w = A.shape; lat = lambda j: 64 - (j + .5) / 3600; A = A[int(.06 * h):int(.70 * h), int(.10 * w):int(.86 * w)]; np.savez_compressed(sys.argv[2], z=np.round(A * 10).astype(np.uint16), lon0=-20 + .10 * 3, lat0=64 - .06, passo=np.array([3. / w, 1. / h])); print('mundo', A.shape, A.max())
