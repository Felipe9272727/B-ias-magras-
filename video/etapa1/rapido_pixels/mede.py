# mede.py <pasta nativa> <pasta guia> <saida.json> nome=pasta ...      compara cada técnica com o nativo de 1080 linhas e 64 amostras, quadro a quadro e entre quadros vizinhos
#   psnr, ssim, lpips     erro da imagem (lpips: rede que imita o olho; menor é melhor). "b" = só no bicho, "a" = só na areia
#   fino                  quanto sobra do detalhe de 1 a 3 pixels (1 = igual ao nativo; menor = mole; maior = inventou ou chia)
#   vizinho               erro da diferença entre um quadro e o seguinte contra a mesma diferença no nativo, em níveis de 255
#   cintila               o que muda na areia parada depois de descontar o movimento da câmera, dividido pelo mesmo no nativo (1 = igual; maior = cintila)
#   pulso                 detalhe fino nos quadros inventados dividido pelo dos renderizados (1 = não pulsa)
#   degrau                quanto a areia sai do lugar certo de um quadro para o outro, em pixels (câmera em degraus aparece aqui): média e pior
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import comum as C
nat, guia, saida = sys.argv[1:4]; N = C.pasta(nat); N = {k: N[k] for k in sorted(N)[:int(os.environ.get('QMAX', 30))]}; BORDA = 20; corta = lambda a: a[BORDA:-BORDA, BORDA:-BORDA]
try:
    import lpips, torch; torch.set_num_threads(int(os.environ.get("FIOS", os.cpu_count()))); rede = lpips.LPIPS(net='alex', verbose=False).eval(); tens = lambda a: torch.from_numpy(a.copy()).permute(2, 0, 1)[None] * 2 - 1
    def olho(x, y):
        with torch.no_grad(): return float(rede(tens(x), tens(y)))
except Exception as e: print('sem lpips', repr(e)[:200]); olho = lambda x, y: float('nan')
G = {}
def g(k):
    if k not in G: p = f'{guia}/g{k:05d}.npz'; G[k] = dict(np.load(p)) if os.path.exists(p) else None
    return G[k]
def db(e): return float(-10 * np.log10(max(e, 1e-12)))


def passo(a, b, k):
    """compara o quadro k com o seguinte na areia parada: o que sobra depois de levar o seguinte de volta pelo vetor do Blender, e o deslocamento que falta explicar"""
    q = g(k); v = q['vai']; H, W = a.shape; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); x, y = X + v[..., 0], Y + v[..., 1]; prox = g(k + 1); fora = C.engorda(q['quem'] != 0, 9)
    if prox is not None: fora |= C.engorda(prox['quem'] != 0, 9)
    ok = ~fora & (x > 4) & (x < W - 5) & (y > 4) & (y < H - 5); w = C.busca(b, x, y); d = w - a; D = C.fino(d); s = C.borra(a, 1.); gy, gx = np.gradient(s); e = C.borra(w, 1.) - s; calmo = ok & (np.abs(C.borra(d, 5.)) < .012); L = []      # sombra que anda muda o tom: fica fora da conta do degrau
    for j in range(BORDA, H - BORDA - 72, 72):
        for i in range(BORDA, W - BORDA - 72, 72):
            m = calmo[j:j + 72, i:i + 72]
            if m.mean() < .8: continue
            X_, Y_, E = gx[j:j + 72, i:i + 72][m], gy[j:j + 72, i:i + 72][m], e[j:j + 72, i:i + 72][m]; M = np.array([[X_ @ X_, X_ @ Y_], [X_ @ Y_, Y_ @ Y_]]); L.append(-np.linalg.solve(M + 1e-9 * np.eye(2), np.array([X_ @ E, Y_ @ E])))
    m = np.median(L, 0) if L else np.zeros(2); return float(np.sqrt((D[ok] ** 2).mean())) if ok.any() else 0., float(np.hypot(*m)), m.tolist()


base = {}
def tempo(S, K):
    R = [passo(C.cinza(S[k]), C.cinza(S[k + 1]), k) for k in K if k in S and k + 1 in S and g(k) is not None]; return np.array([r[0] for r in R]), np.array([r[1] for r in R]), [r[2] for r in R]
I = {k: C.le(p) for k, p in N.items()}; K = sorted(I); cb = os.environ.get('BASE', '')      # BASE=arquivo: a conta do nativo fica guardada para os outros processos
if cb and os.path.exists(cb): base = dict(np.load(cb))
else:
    base = dict(zip(['r', 'd', 'v'], tempo(I, K)))
    if cb: np.savez(cb, **base)
print('NATIVO quadros', len(K), 'residuo da areia %.4f' % base['r'].mean(), 'degrau medio %.3f px' % base['d'].mean(), flush=True); T = {'nativo': dict(residuo=float(base['r'].mean()), degrau=float(base['d'].mean()), degrau_pior=float(base['d'].max()))}
fin = {k: C.fino(C.cinza(a)) for k, a in I.items()}
for par in sys.argv[4:]:
    nome, d = par.split('=', 1); P = C.pasta(d); J = [k for k in sorted(P) if k in I]
    if not J: print('SEM QUADROS', nome, d); continue
    S = {k: C.le(P[k]) for k in J}; t = json.load(open(d + '/tempo.json')) if os.path.exists(d + '/tempo.json') else {}; inv = set(t.get('inventados', [])) & set(J); V = sorted(inv) or J; L = []
    for k in V:
        a, b = I[k], S[k]; e = ((a - b) ** 2).mean(-1); q = g(k); mb = C.engorda(q['quem'] == 1, 4) if q is not None else np.zeros(e.shape, bool); anda = C.engorda((q['quem'] == 1) & (np.hypot(*(q['vai'] - np.median(q['vai'][q['quem'] == 0], 0)).transpose(2, 0, 1)) > 15), 12) if q is not None and (q['quem'] == 1).any() and (q['quem'] == 0).any() else np.zeros(e.shape, bool)
        mb, anda, ee = corta(mb), corta(anda), corta(e); fb, fa = corta(C.fino(C.cinza(b))), corta(fin[k]); ma = ~corta(C.engorda(q['quem'] != 0, 9)) if q is not None else ~mb; r = lambda m: float(np.sqrt((fb[m] ** 2).mean() / (fa[m] ** 2).mean())) if m.sum() > 400 else float('nan')
        L.append(dict(q=k, psnr=db(ee.mean()), ssim=float(corta(C.ssim(C.cinza(a), C.cinza(b))).mean()), lpips=olho(corta(a), corta(b)), psnr_b=db(ee[mb].mean()) if mb.sum() > 400 else float('nan'), psnr_a=db(ee[ma].mean()) if ma.sum() > 400 else float('nan'), psnr_pata=db(ee[anda].mean()) if anda.sum() > 400 else float('nan'), fino_b=r(mb), fino_a=r(ma)))
    m = {c: float(np.nanmean([x[c] for x in L])) for c in L[0] if c != 'q' and not np.all(np.isnan([x[c] for x in L]))}; viz = [(np.abs(corta((S[k + 1] - S[k]) - (I[k + 1] - I[k]))).mean() * 255, np.abs(corta(S[k + 1] - S[k])).mean() / np.abs(corta(I[k + 1] - I[k])).mean()) for k in J if k + 1 in S]; m.update(vizinho=float(np.mean([v[0] for v in viz])) if viz else None, energia=float(np.mean([v[1] for v in viz])) if viz else None)
    JJ = [k for k in J if k + 1 in S and g(k) is not None]; r, dd, vv = tempo(S, JJ); rb = np.array([base['r'][[x for x in K if x + 1 in I and g(x) is not None].index(k)] for k in JJ])
    if len(r): m.update(cintila=float(r.mean() / rb.mean()), degrau=float(dd.mean()), degrau_pior=float(dd.max()))
    if inv: f = lambda k: float(np.sqrt((corta(C.fino(C.cinza(S[k])))[~corta(C.engorda(g(k)['quem'] != 0, 9))] ** 2).mean())) / float(np.sqrt((corta(fin[k])[~corta(C.engorda(g(k)['quem'] != 0, 9))] ** 2).mean())); m['pulso'] = float(np.mean([f(k) for k in inv]) / np.mean([f(k) for k in J if k not in inv]))
    pio = sorted(L, key=lambda x: x['psnr_pata'] if x['psnr_pata'] == x['psnr_pata'] else 99)[:3]; m.update(quadros=len(V), s_por_quadro=t.get('segundos_por_quadro'), piores=[(x['q'], round(x['psnr_pata'], 1)) for x in pio]); T[nome] = m; print('MEDE %-22s' % nome, ' '.join('%s %s' % (c, ('%.3f' if c in ('ssim', 'lpips', 'degrau', 'degrau_pior', 'pulso', 'fino_a', 'fino_b', 'cintila', 'energia') else '%.2f') % v) for c, v in m.items() if isinstance(v, float)), 'n', len(V), 'piores', m['piores'], flush=True)
json.dump(T, open(saida, 'w'), indent=1)
