"""mesma_areia.py: a MESMA areia (plana, ao sol, de 8 a 25 cm do buraco, sem ninguém na frente) tem o mesmo brilho em todos os planos?
uso: ANDAR=<pasta do andar> python3 mesma_areia.py <mov.npz> <esqueleto> <pasta chao.py> <cameras.py> imagem.jpg=quadro ...        diferença acima de 0,15 ponto de luz é exposição errada"""
import sys
import numpy as np
from PIL import Image
import rascunho, contas
mov, esq, pasta, cams = sys.argv[1:5]; s = rascunho.Cena(mov, esq, pasta, cams); R = {}
for par in sys.argv[5:]:
    arq, f = par.rsplit('=', 1); t = (int(f) - 1) / 30; nome = next(n for n, a, b in s.C.PLANOS if a <= t + 1e-6 < b); W, H = 480, 270
    im = np.asarray(Image.open(arq).convert('RGB').resize((W, H), Image.LANCZOS), float) / 255; lin = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4) @ (.2126, .7152, .0722)
    buf, Q, nn, _, o, _ = s.pinta(s.C.camera(nome, t, s.corpo), t, W, H, False); k = buf.clip(0); d = np.hypot(Q[k, 0], Q[k, 1]); n = len(s.no_mundo(t)[0]); m = (buf >= n) & (d > .08) & (d < .25) & (nn[k, 2] > .985) & s.sol_em[k].astype(bool); m = m.reshape(H, W)
    for a in (0, 1): m = m & np.roll(m, 1, a) & np.roll(m, -1, a)                                    # longe das beiras
    v = lin[m]; R[par] = (nome, int(f), m.sum(), np.median(v) if m.sum() > 60 else np.nan)
ref = np.nanmedian([r[3] for r in R.values()])
for nome, f, n, v in R.values(): print('%s q%d: %5d pontos, brilho %.3f, %+.2f ponto de luz contra a mediana dos planos' % (nome, f, n, v, np.log2(v / ref)))
