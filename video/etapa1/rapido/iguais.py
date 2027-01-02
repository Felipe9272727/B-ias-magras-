"""iguais.py <antes> <depois>: os mesmos quadros pelos dois caminhos, ponto a ponto (0 a 255). Sai com erro se algum ponto mudar mais de 3 ou a média passar de 0,01"""
import glob, os, sys
import numpy as np
from PIL import Image
A, B = sys.argv[1:3]; ruim = 0; L = sorted(os.path.basename(p) for p in glob.glob(f'{A}/q*.png')); assert L, 'sem quadros'
for n in L:
    if not os.path.exists(f'{B}/{n}'): print('IGUAIS', n, 'FALTA'); ruim = 1; continue
    a, b = (np.asarray(Image.open(f'{x}/{n}').convert('RGB')).astype(np.int16) for x in (A, B)); d = np.abs(a - b); m = d.max(2)
    print('IGUAIS', os.path.basename(B), n, 'máxima', int(d.max()), 'média %.5f' % d.mean(), 'pontos que mudam %.5f%%' % (100 * (m > 0).mean()), 'acima de 2: %.5f%%' % (100 * (m > 2).mean()), 'acima de 10: %.5f%%' % (100 * (m > 10).mean())); ruim |= d.max() > 3 or d.mean() > .01
sys.exit(int(ruim))
