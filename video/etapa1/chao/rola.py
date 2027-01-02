"""Prepara, compila e roda a simulação da areia (rola.c). Entradas e saídas em metros; lá dentro é milímetro."""
import os, struct, subprocess, tempfile
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
PADRAO = dict(passos_s=960, voltas=7, atrito=.22, mola=4e6, perde=1000., freio=2.5, acorda=12., dorme=12, manso=0, folga=.16, cel=1.0)


def compila(onde=None):
    prog = os.path.join(onde or tempfile.gettempdir(), 'rola'); alvo = ['-march=x86-64-v3'] if os.uname().machine == 'x86_64' else []
    subprocess.run(['gcc', '-O3', *alvo, '-fopenmp', os.path.join(AQUI, 'rola.c'), '-o', prog, '-lm'], check=True); return prog


def roda(pos, raio, vivo, fundo, caixa, tempo, qps=60, capsulas=None, prog=None, pasta=None, solto=None, **muda):
    """pos (n,3), raio (n,), vivo (n,) = começa solto; fundo(x, y) = chão firme; caixa = (x0, y0, z0, x1, y1, z1).
    capsulas(t) -> (k, 8): ponta a, ponta b, raio em a, raio em b; raio 0 = fora de cena.
    Devolve (eventos, final): eventos = lista de (quadro, índices, posições) só de quem saiu do lugar."""
    p = dict(PADRAO, **muda); mm = np.array(caixa, float) * 1000; passos = int(round(tempo * p['passos_s'])); cada = p['passos_s'] // qps; n = len(pos)
    cx, cy = (int(np.ceil((mm[3 + k] - mm[k]) / p['cel'])) + 1 for k in (0, 1))
    gx, gy = np.meshgrid(mm[0] + np.arange(cx) * p['cel'], mm[1] + np.arange(cy) * p['cel']); F = np.asarray(fundo(gx / 1000, gy / 1000)) * 1000
    C = np.stack([np.asarray(capsulas(s / p['passos_s'])) for s in range(passos + 1)]) * 1000 if capsulas else np.zeros((passos + 1, 1, 8)); pasta = pasta or tempfile.mkdtemp()
    with open(f'{pasta}/entra.bin', 'wb') as f:
        f.write(struct.pack('<9i14f', n, cx, cy, C.shape[1], passos, cada, p['voltas'], p['dorme'], p['manso'], 1 / p['passos_s'], p['atrito'], p['mola'], p['perde'], p['freio'], p['acorda'], *mm, p['cel'], p['folga']))
        for v, tipo in ((np.asarray(pos) * 1000, '<f4'), (np.asarray(raio) * 1000, '<f4'), (vivo, 'u1'), (F, '<f4'), (C, '<f4'), (np.ones(n) if solto is None else solto, '<f4')): f.write(np.ascontiguousarray(v, tipo).tobytes())
    subprocess.run([prog or compila(pasta), f'{pasta}/entra.bin', f'{pasta}/sai.bin'], check=True)
    d = open(f'{pasta}/sai.bin', 'rb').read(); k = 0; ev = []
    while True:
        q, = struct.unpack_from('<i', d, k); k += 4
        if q < 0: break
        m, = struct.unpack_from('<i', d, k); k += 4; i = np.frombuffer(d, '<i4', m, k); k += 4 * m; ev.append((q, i, np.frombuffer(d, '<f4', 3 * m, k).reshape(m, 3) / 1000)); k += 12 * m
    return ev, np.frombuffer(d, '<f4', 3 * n, k).reshape(n, 3) / 1000


def pilha(caixa, topo, fundo, meio=.00066, espalha=.22, menor=.00044, maior=.00108, semente=5, sobe=1.10):
    """enche de grãos o espaço entre `fundo` e `topo` (funções de x, y); ao assentar, a superfície cai em `topo`"""
    g = np.random.default_rng(semente); e = meio * 1.06; x0, y0, _, x1, y1, _ = caixa
    nx, ny = int((x1 - x0) / e), int((y1 - y0) / (e * .866)); X, Y = np.meshgrid(np.arange(nx), np.arange(ny)); P, D = [], []
    xs, ys = x0 + (X + .5 * (Y & 1) + .25) * e, y0 + (Y + .5) * e * .866; z0, z1 = fundo(xs, ys), topo(xs, ys); camadas = int(np.ceil((z1 - z0).max() / (e * sobe))) + 1
    for k in range(camadas):
        z = z0 + (k + .55) * e * sobe; ok = z < z1 + .2 * e; n = int(ok.sum())
        if not n: continue
        P.append(np.stack([xs[ok] + (k % 2) * .5 * e, ys[ok] + (k % 2) * .29 * e, z[ok]], 1) + g.uniform(-.30, .30, (n, 3)) * e); D.append(np.clip(meio * np.exp(espalha * g.normal(size=n)), menor, maior))
    return np.concatenate(P), np.concatenate(D) / 2
