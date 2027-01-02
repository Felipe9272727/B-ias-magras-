"""mede um trecho de video real: tira o movimento da camera pelo chao, segue o casco e devolve curva, folha de quadros e fita do tempo (quimografo).
uso: ref_mede.py <saida> <nome> <url> <ini> <fim> <larg> [caixa x0,y0,x1,y1] [L em fracao da largura] [linhas y do quimografo] [recorte x0,y0,x1,y1] [estabiliza 0|1]"""
import subprocess, sys, json, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
a = sys.argv[1:] + ['-'] * 12; S, N, U = a[:3]; A, B, W = float(a[3]), float(a[4]), int(a[5]); num = lambda s: [float(x) for x in s.split(',')] if s != '-' else None
CX, L, LIN, REC, EST = num(a[6]), (num(a[7]) or [None])[0], num(a[8]), num(a[9]), a[10] != '0'
F = lambda n: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', n); UA = ['-user_agent', 'Mozilla/5.0 (pesquisa de movimento)']
s = next(x for x in json.loads(subprocess.run(['ffprobe', '-v', 'error', *UA, '-show_streams', '-of', 'json', U], capture_output=True, text=True).stdout)['streams'] if x['codec_type'] == 'video')
p, q = s['avg_frame_rate'].split('/'); Q = float(p) / float(q); Q = Q if 5 < Q < 121 else 30.; sar = s.get('sample_aspect_ratio', '1:1').split(':'); sar = float(sar[0]) / max(1, float(sar[1])) if sar[0] != '0' else 1.; H = int(round(W * s['height'] / (s['width'] * sar) / 2)) * 2
r = subprocess.run(['ffmpeg', '-v', 'error', *UA, '-ss', str(A), '-i', U, '-t', str(B - A), '-vf', f'scale={W}:{H},setsar=1', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True); r = r.stdout; n = len(r) // (W * H * 3)
X = np.frombuffer(r, np.uint8)[:n * W * H * 3].reshape(n, H, W, 3); G = [cv2.cvtColor(x, cv2.COLOR_RGB2GRAY) for x in X]; t = A + np.arange(n) / Q; print(N, s['width'], s['height'], 'qps', round(Q, 3), 'quadros', n, 'tela', W, H)
lk = dict(winSize=(25, 25), maxLevel=4, criteria=(3, 40, .003)); M = [np.eye(3)]
def casa(g0, g1, P):
    P1, ok, _ = cv2.calcOpticalFlowPyrLK(g0, g1, P, None, **lk); P0, ok2, _ = cv2.calcOpticalFlowPyrLK(g1, g0, P1, None, **lk); b = (ok[:, 0] & ok2[:, 0]).astype(bool) & (np.linalg.norm(P - P0, axis=2)[:, 0] < .7); return P1, b
cx = np.array([CX[0] * W, CX[1] * H, CX[2] * W, CX[3] * H]) if CX else None; corpo = cx.copy() if CX else None
if EST:                                        # movimento da camera: pontos do chao, fora do bicho
    lug = corpo.copy() if CX else None
    for k in range(1, n):
        m = np.full((H, W), 255, np.uint8)
        if CX: w, h = lug[2] - lug[0], lug[3] - lug[1]; m[int(max(0, lug[1] - .5 * h)):int(lug[3] + 1.6 * h), int(max(0, lug[0] - .9 * w)):int(lug[2] + .9 * w)] = 0
        P = cv2.goodFeaturesToTrack(G[k - 1], 600, .006, 7, mask=m)
        if P is None or len(P) < 12: M.append(M[-1]); continue
        P1, b = casa(G[k - 1], G[k], P); T, inl = cv2.estimateAffinePartial2D(P1[b], P[b], ransacReprojThreshold=1.2, maxIters=4000); T = np.vstack([T, [0, 0, 1]]) if T is not None else np.eye(3); M.append(M[-1] @ T)
        if CX: P = cv2.goodFeaturesToTrack(G[k - 1][int(lug[1]):int(lug[3]), int(lug[0]):int(lug[2])], 80, .01, 4); P = P + np.float32([int(lug[0]), int(lug[1])]) if P is not None else None
        if CX and P is not None: P1, b = casa(G[k - 1], G[k], np.float32(P)); lug = lug + np.tile(np.median((P1 - P)[b][:, 0], 0), 2) if b.sum() > 4 else lug
else: M = [np.eye(3)] * n
E = [cv2.warpAffine(X[k], M[k][:2], (W, H), borderValue=(90, 90, 90)) if EST else X[k] for k in range(n)]; C = []
if CX:                                         # segue o casco ja no chao parado
    GE = [cv2.cvtColor(x, cv2.COLOR_RGB2GRAY) for x in E]; c0 = np.array([(cx[0] + cx[2]) / 2, (cx[1] + cx[3]) / 2]); AC = np.eye(3); bx = cx.copy(); C = [(c0[0], c0[1], 0., 1.)]
    for k in range(1, n):
        x0, y0, x1, y1 = [int(v) for v in bx]; x0, y0 = max(0, x0), max(0, y0); P = cv2.goodFeaturesToTrack(GE[k - 1][y0:y1, x0:x1], 200, .005, 4) if x1 - x0 > 20 and x0 < W - 20 and y1 - y0 > 15 else None; T = None
        if P is not None: P = np.float32(P + np.float32([x0, y0])); P1, b = casa(GE[k - 1], GE[k], P); T = cv2.estimateAffinePartial2D(P[b], P1[b], ransacReprojThreshold=1., maxIters=3000)[0] if b.sum() > 7 else None
        if T is None: C.append((np.nan,) * 4); break
        AC = np.vstack([T, [0, 0, 1]]) @ AC; c = AC @ [c0[0], c0[1], 1]; C.append((c[0], c[1], np.degrees(np.arctan2(AC[1, 0], AC[0, 0])), np.hypot(AC[0, 0], AC[1, 0]))); d = c[:2] - c0; bx = cx + np.tile(d, 2)
    C = np.array(C); Lp = (L or (CX[2] - CX[0])) * W; x, y = (C[:, 0] - C[0, 0]) / Lp, -(C[:, 1] - C[0, 1]) / Lp; tc = t[:len(C)]
    lis = lambda v, s=1.0: np.convolve(np.pad(v, 3, 'edge'), (lambda g: g / g.sum())(np.exp(-.5 * (np.arange(-3, 4) / s) ** 2)), 'valid'); vx = np.gradient(lis(x), tc); vy = np.gradient(lis(y), tc)
    np.savetxt(f'{S}/{N}.csv', np.c_[tc, x, y, C[:, 2], C[:, 3], vx, vy], fmt='%.4f', delimiter=',', header='t,x_L,y_L,giro_graus,escala,vx_Ls,vy_Ls'); print('deslocou', np.nanmin(x).round(2), np.nanmax(x).round(2), 'L; velocidade media', np.nanmean(np.hypot(vx, vy)).round(2), 'L/s')
    for k in range(len(tc)): print(f'{tc[k]:.3f} x {x[k]:+.3f} y {y[k]:+.3f} giro {C[k, 2]:+.1f} vx {vx[k]:+.2f} vy {vy[k]:+.2f}')
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; fg, ax = plt.subplots(3, 1, figsize=(11, 8), sharex=True); ax[0].plot(tc, vx, label='vx L/s'); ax[0].plot(tc, vy, label='vy L/s'); ax[0].legend(); ax[1].plot(tc, y * 100, label='altura, % de L'); ax[1].legend(); ax[2].plot(tc, C[:, 2], label='giro, graus'); ax[2].legend(); [v.grid(True) for v in ax]; fg.tight_layout(); fg.savefig(f'{S}/{N}_curva.png', dpi=80)
R = [int(REC[0] * W), int(REC[1] * H), int(REC[2] * W), int(REC[3] * H)] if REC else [0, 0, W, H]; f = F(15)
for p0 in range(0, n, 24):                     # folhas de 24 quadros seguidos, no quadro original
    q = list(range(p0, min(n, p0 + 24))); w = 340; h = int(round((R[3] - R[1]) * w / (R[2] - R[0]))); I = Image.new('RGB', (w * 6, h * -(-len(q) // 6)))
    for j, k in enumerate(q): im = Image.fromarray(X[k][R[1]:R[3], R[0]:R[2]]).resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im); d.rectangle((0, 0, 62, 17), fill=(0, 0, 0)); d.text((2, 0), f'{t[k]:.3f}', font=f, fill=(255, 230, 60)); I.paste(im, (w * (j % 6), h * (j // 6)))
    I.save(f'{S}/{N}_folha{p0 // 24}.jpg', quality=82)
if LIN:                                        # fita do tempo: uma linha da imagem parada, tempo para baixo
    z = max(4, 900 // n)
    for y0 in LIN: yy = int(y0 * H); fita = np.stack([np.median(e[max(0, yy - 2):yy + 3], 0) for e in E]).astype(np.uint8); I = Image.fromarray(np.repeat(fita, z, 0)); d = ImageDraw.Draw(I); [d.text((2, k * z), f'{t[k]:.2f}', font=F(11), fill=(255, 230, 60)) for k in range(0, n, 3)]; I.save(f'{S}/{N}_fita{int(y0 * 100):02d}.jpg', quality=85)
