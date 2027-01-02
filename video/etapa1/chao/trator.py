"""Conta rápida da areia empurrada pela mão (trator.c), para escolher o lugar e a altura dos montes antes da simulação com grãos.
    roda(mao_andar.npz ou None, tan, ...) -> volumes que entraram na cova por gesto, cobertura da trouxa, relevo e o mapa final
Afere com ensaios já simulados: python3 trator.py afere"""
import ctypes, os, subprocess, sys, tempfile, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chao, puxa, trouxa
from chao import suave

D = 1.5; GX = np.arange(-105, 105, D) + D / 2; GY = np.arange(-75, 60, D) + D / 2; X, Y = np.meshgrid(GX, GY); NY, NX = X.shape; T0, T1, PASSO = 10.8, 16.9, 90
_lib = None


def lib():
    global _lib
    if _lib is None:
        c = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trator.c'); so = os.path.join(tempfile.mkdtemp(), 'trator.so'); subprocess.run([os.environ.get('CC', 'cc'), '-O3', '-ffast-math', '-shared', '-fPIC', c, '-o', so, '-lm'], check=True); _lib = ctypes.CDLL(so)
    return _lib


def _p(a, t=ctypes.c_float): return a.ctypes.data_as(ctypes.POINTER(t))


def topo_trouxa():
    C, rb = trouxa.bolas(); M = puxa.provisao(puxa.MARCOS['alisa'][-1][2]); W = (C @ M[:3, :3].T + M[:3, 3]) * 1e3; r = rb * 1e3; T = np.full(X.shape, -99.)
    for (x, y, z), q in zip(W, r): d2 = (X - x) ** 2 + (Y - y) ** 2; m = d2 < q * q; T[m] = np.maximum(T[m], z + np.sqrt(q * q - d2[m]))
    return T, W, r


def formas(npz=None, t0=T0, t1=T1, passo=PASSO):
    """(passos, 40, 8) em milímetros: as duas mãos"""
    puxa._andar = None
    if npz is not None: puxa.usa_andar(npz, maos=True); return np.array([np.concatenate([puxa.mao(l, t) for l in 'DE']) * 1e3 for t in np.arange(t0, t1, 1 / passo)], np.float32)
    R = np.zeros((len(np.arange(t0, t1, 1 / passo)), 2 * puxa.N_PA, 8), np.float32)
    for n, t in enumerate(np.arange(t0, t1, 1 / passo)):
        for k, quem in ((0, 'pinca_D'), (puxa.N_PA, 'pinca_E')):
            g = puxa.gesto(quem, t)
            if g: F = puxa.pa(g); R[n, k:k + len(F)] = F * 1e3
    return R


def envelope(K):
    B = np.zeros(X.shape, np.float32); K = np.ascontiguousarray(K, np.float32); lib().envelope(NX, NY, ctypes.c_float(D), ctypes.c_float(GX[0]), ctypes.c_float(GY[0]), _p(K), len(K), ctypes.c_float(60.), _p(B)); return B


def roda(K, tan=.60, tan_monte=None, tan_sulco=None, voltas=14, passa=0., fotos=()):
    """usa as medidas de agora em chao (MONTES, TOPO, LEQUE, FUNDO, BOCA). `passa` = parte da areia que a mão não leva"""
    x, y = X / 1e3, Y / 1e3; raso = chao.sem_cova(x, y) * 1e3; H = chao.altura(x, y, 0., parada=True) * 1e3; T, W, rb = topo_trouxa(); cova = np.hypot(X, Y) < 34; piso = np.maximum(T, -40.); ini = H.copy(); H = np.maximum(H, T).astype(np.float32)
    tg = np.full(X.shape, tan); tg = np.where(chao.monte(x, y) > .0005, tan_monte or tan, tg)
    if tan_sulco: tg = np.minimum(tg, tan + (tan_sulco - tan) * suave(.027 - puxa.rastro(x, y), 0, .008) * suave(np.hypot(x, y), .034, .042))
    gest = puxa.puxadas(); quando = np.array([min(int((g[2] + .1 - T0) * PASSO), len(K) - 1) for g in gest] + [int((f - T0) * PASSO) for f in fotos], np.int32); F = np.zeros((len(quando), NY, NX), np.float32); piso = piso.astype(np.float32); tg = tg.astype(np.float32); h0 = H.copy(); f_ = ctypes.c_float
    lib().roda(NX, NY, f_(D), f_(GX[0]), f_(GY[0]), _p(H), _p(piso), _p(tg), _p(K), len(K), K.shape[1], voltas, f_(passa), _p(quando, ctypes.c_int), len(quando), _p(F))
    i = np.clip(np.round((W[:, 0] - GX[0]) / D).astype(int), 0, NX - 1); j = np.clip(np.round((W[:, 1] - GY[0]) / D).astype(int), 0, NY - 1); cob = H[j, i] - W[:, 2] - rb; z = (H - raso)[np.hypot(X, Y) < 65]
    return dict(vol=[round(float((f - h0)[cova].sum()) * D * D / 1e3, 1) for f in F[:len(gest)]], cobre=(round(float(np.percentile(cob, 2)), 1), round(float(np.median(cob)), 1)), relevo=(round(float(np.percentile(z, 2)), 1), round(float(np.percentile(z, 98)), 1)), H=H, raso=raso, ini=ini, fotos=F[len(gest):])


def resumo(r): return {k: r[k] for k in ('vol', 'cobre', 'relevo')}


if __name__ == '__main__':
    chao.usa('A'); a = np.load(sys.argv[2], allow_pickle=False); K = formas(a); I = formas(None); L2 = ((.062, -.019, .038, -.0165), (.039, -.036, .030, -.025)); E = dict(m1=(.0135, .0145, .0084, .0090, .0054, .0060, 1.), m2=(.0153, .0165, .0074, .0080, .0045, .0050, 1.), m3=(.0153, .0165, .0093, .0100, .0067, .0075, 1.), m4=(.0135, .0145, .0084, .0090, .0054, .0060, .55)); real = dict(m1=(1.9, 3.6, 5.1, 5.1), m2=(2.3, 3.5, 5.0, 5.0), m3=(2.4, 4.0, 6.0, 5.9), m4=(2.1, 3.9, 5.5, 5.5), k=(6.6, 10.8, 13.2, 13.2))
    PV = [dict(de=(-.0560, -.0110), ate=(-.0090, .0100), z=-.0030, curva=-.1), dict(de=(.0730, -.0180), ate=(.0060, .0080), z=-.0030, curva=.15, trava=(.46, .15)), dict(de=(.0450, -.0440), ate=(.0140, -.0070), z=-.0030, curva=0.)]
    for tan, tm, ts in ((.60, None, None), (.5, None, None), (.60, .45, None), (.60, .45, .3)):
        err = []; txt = []
        for n, h in E.items():
            chao.TOPO = (.007, h[6]); chao.MONTES = ((-.050, -.0105, -.037, -.0080, *h[:2]), (*L2[0], *h[2:4]), (*L2[1], *h[4:6])); puxa.PUXA = PV; t = time.time(); r = roda(K, tan, tm, ts); v = [*r['vol'][:3], r['vol'][5]]; err += list(np.subtract(v, real[n])); txt.append(f"{n} {v} x {real[n]} cobre {r['cobre']} relevo {r['relevo']} {time.time() - t:.1f} s")
        print('tan', tan, tm, ts, 'erro medio', np.mean(err).round(2), 'desvio', np.std(err).round(2)); [print('   ', s) for s in txt]
