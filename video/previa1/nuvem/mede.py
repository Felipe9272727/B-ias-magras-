# Prova da câmera: a viagem é macia? o bicho deforma? Uso: python3 mede.py filme.mp4 linha.json saida.json pasta_de_figuras
# Segue pontos da imagem com precisão de fração de ponto e compara com o movimento de um corpo rígido (andar, girar e aproximar).
import json, os, sys
import cv2, numpy as np, onnxruntime as ort
V, L, OUT, FIG = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4]; os.makedirs(FIG, exist_ok=True); cap = cv2.VideoCapture(V); Q = []
while True:
    ok, f = cap.read()
    if not ok: break
    Q.append(f)
R = ort.InferenceSession(os.path.expanduser('~/modelos/isnet.onnx'), providers=['CPUExecutionProvider'])
def bicho(f):
    x = cv2.resize(f[:, :, ::-1], (1024, 1024)).astype(np.float32) / 255 - .5; y = R.run(None, {R.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0].squeeze(); y = (y - y.min()) / (np.ptp(y) + 1e-6); m = cv2.resize(y, f.shape[1::-1]) > .6
    n, rot, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); return rot == 1 + int(np.argmax(st[1:, 4])) if n > 1 else m
def semelhanca(a, b, w=None):                                            # melhor encaixe rígido: z = escala e giro, t = deslocamento
    w = np.ones(len(a)) if w is None else w; A, B = a @ [1, 1j], b @ [1, 1j]; ma, mb = (w * A).sum() / w.sum(), (w * B).sum() / w.sum(); z = (w * np.conj(A - ma) * (B - mb)).sum() / (w * abs(A - ma) ** 2).sum(); return z, mb - z * ma, np.abs(B - (z * A + mb - z * ma))
def encaixa(a, b):
    w = np.ones(len(a))
    for _ in range(6): z, t, r = semelhanca(a, b, w); s = max(np.median(r) * 1.48, .02); w = (r < 3.5 * s).astype(float)
    return semelhanca(a, b, w) + (w > 0,)
LK = dict(winSize=(31, 31), maxLevel=4, criteria=(3, 60, 1e-4)); cz = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); rel = {}
for p in L['planos']:
    a, b = p['q0'], p['q1'] - 1; G = [cz(f) for f in Q[a:b + 1]]; n = len(G); m = bicho(Q[a]); dentro = cv2.erode(m.astype(np.uint8), np.ones((9, 9))); fora = 1 - cv2.dilate(m.astype(np.uint8), np.ones((45, 45))); H, W = G[0].shape
    pts = {k: cv2.goodFeaturesToTrack(G[0], 700, .004, 7, mask=(x * 255).astype(np.uint8)) for k, x in (('bicho', dentro), ('cenario', fora))}; T = {}
    for k, P0 in pts.items():
        if P0 is None or len(P0) < 25: continue
        P, viva, caminho = P0.copy(), np.ones(len(P0), bool), [(0j, 1 + 0j)]; A = P0[:, 0].astype(np.float64)
        for i in range(1, n):
            P2, s, _ = cv2.calcOpticalFlowPyrLK(G[i - 1], G[i], P, None, **LK); viva &= s[:, 0] == 1; P = P2; z, t, r, ok = encaixa(A[viva], P[viva, 0].astype(np.float64)); c = complex(W / 2, H / 2); caminho.append((z * c + t - c, z))
        # encaixe direto do primeiro com o último quadro, para não somar erro
        fim, s, _ = cv2.calcOpticalFlowPyrLK(G[0], G[-1], P0, P.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **LK); volta, s2, _ = cv2.calcOpticalFlowPyrLK(G[-1], G[0], fim, P0.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **LK); bom = viva & (s[:, 0] == 1) & (s2[:, 0] == 1) & (np.abs(volta - P0)[:, 0].max(1) < .35)
        T[k] = dict(a=A[bom], b=fim[bom, 0].astype(np.float64), cam=np.array([x[0] for x in caminho]), z=np.array([x[1] for x in caminho]))
    d = T.get('bicho') or T['cenario']; z, t, r, ok = encaixa(d['a'], d['b']); v = np.diff(d['cam']); q = np.abs(np.diff(d['z']) * (W / 4)); vel = np.hypot(np.abs(v), q); ac = np.abs(np.diff(vel)); R_ = dict(quadros=n, pontos_no_bicho=int(len(d['a'])), andou_px=round(float(np.hypot(abs(d['cam'][-1]), abs(d['z'][-1] - 1) * W / 4)), 1), aproximou=round(float(abs(z)), 4), girou_graus=round(float(np.degrees(np.angle(z))), 4), deforma_rms_px=round(float(np.sqrt((r[ok] ** 2).mean())), 3), deforma_p95_px=round(float(np.percentile(r, 95)), 3), deforma_max_px=round(float(r.max()), 3),
        velocidade_px_por_quadro=dict(inicio=round(float(vel[:3].mean()), 3), meio=round(float(vel[n // 2 - 3:n // 2 + 3].mean()), 3), fim=round(float(vel[-3:].mean()), 3), menor=round(float(vel.min()), 3)), tranco_max_px=round(float(ac.max()), 3), tranco_medio_px=round(float(ac.mean()), 4), quadros_parados=int((vel < .02).sum()))
    if 'bicho' in T and 'cenario' in T: c = T['cenario']; res = np.abs(c['b'] @ [1, 1j] - (z * (c['a'] @ [1, 1j]) + t)); R_['cenario_se_separa_px'] = dict(mediana=round(float(np.median(res)), 2), p95=round(float(np.percentile(res, 95)), 2))
    rel[p['id']] = R_; print(p['id'], json.dumps(R_, ensure_ascii=False), flush=True)
    im = Q[a].copy()
    for k, cor in (('cenario', (255, 190, 90)), ('bicho', (90, 220, 120))):
        if k in T:
            for x, y in zip(T[k]['a'], T[k]['b']): cv2.arrowedLine(im, tuple(int(v) for v in x), tuple(int(v) for v in y), cor, 1, cv2.LINE_AA, tipLength=.2)
    cv2.imwrite(f'{FIG}/{p["id"]}_pontos.jpg', im); g = np.full((260, W, 3), 24, np.uint8); ymax = max(vel.max() * 1.2, .1); xy = np.stack([np.linspace(20, W - 20, len(vel)), 240 - vel / ymax * 210], 1).astype(np.int32); cv2.polylines(g, [xy], False, (120, 220, 250), 2, cv2.LINE_AA); cv2.putText(g, f'{p["id"]}: pontos da tela por quadro (topo = {ymax:.2f})', (24, 30), 0, .7, (230, 230, 230), 1, cv2.LINE_AA); cv2.imwrite(f'{FIG}/{p["id"]}_velocidade.jpg', g)
json.dump(rel, open(OUT, 'w'), ensure_ascii=False, indent=1)
