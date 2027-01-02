# conserta o resultado da IA sem placa: brilho e nitidez iguais do comeco ao fim e, se houver mascara, a areia solta volta do render
# uso: conserta.py ENTRADA_3D.mp4 RESULTADO.mp4 SAIDA.mp4 [--render AREIA.mp4 --mascara MASCARA.mp4]
import argparse, subprocess, sys
import cv2, numpy as np
ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ("entrada", "resultado", "saida")]; ap.add_argument("--render"); ap.add_argument("--mascara"); a = ap.parse_args()
def le(f, n=None, tam=None):
    c = cv2.VideoCapture(f); v = []
    while n is None or len(v) < n:
        ok, q = c.read()
        if not ok: break
        v.append(cv2.resize(q, tam, interpolation=cv2.INTER_AREA) if tam and (q.shape[1], q.shape[0]) != tam else q)
    return v
O = le(a.resultado); N = len(O); H, W = O[0].shape[:2]; E = le(a.entrada, N, (W, H)); assert len(E) == N, (len(E), N)
bl = lambda x, s: cv2.GaussianBlur(x.astype(np.float32), (0, 0), s); alisa = lambda v, s: np.stack([(np.exp(-.5 * ((np.arange(len(v)) - k) / s) ** 2)[(...,) + (None,) * (v.ndim - 1)] * v).sum(0) / np.exp(-.5 * ((np.arange(len(v)) - k) / s) ** 2).sum() for k in range(len(v))])
# chao parado = onde o 3D nao mudou de luz em relacao ao primeiro quadro: ali a luz da IA tambem nao pode mudar
e0, o0 = bl(E[0], 10), bl(O[0], 10); h0 = np.abs(O[0] - bl(O[0], 1.2)).mean(2)
def mede(T):
    g, r = [], []
    for k in range(N):
        m = np.abs(bl(E[k], 10) - e0).max(2) < 5; m = m if m.mean() > .05 else np.ones_like(m); b = bl(T[k], 10); h = np.abs(T[k] - bl(T[k], 1.2)).mean(2)
        g.append([np.median(b[..., c][m] / np.maximum(1, o0[..., c][m])) for c in range(3)]); r.append(h[m].mean() / h0[m].mean())
    return np.array(g), np.array(r)
g, r = mede(O); G, A = alisa(g, 3.0), np.clip(1 / alisa(r, 1.0), .8, 1.4); S = []
for k in range(N):
    x = O[k].astype(np.float32); b = bl(x, 1.2); S.append(np.clip((b + A[k] * (x - b)) / G[k], 0, 255).round().astype(np.uint8))
g2, r2 = mede(S); li = lambda v: " ".join(f"{v[round(k)]:.3f}" for k in np.linspace(0, N - 1, 9))
print("MEDIDA brilho antes ", li(g.mean(1))); print("MEDIDA brilho depois", li(g2.mean(1))); print("MEDIDA nitidez antes ", li(r)); print("MEDIDA nitidez depois", li(r2))
if a.render:
    R, M = le(a.render, N, (W, H)), le(a.mascara, N, (W, H)); assert len(R) == len(M) == N; P, D = [], lambda m, k: cv2.dilate(m, np.ones((k, k), np.uint8))
    for k in range(N):  # a cor da areia do render casa com a areia da IA num anel em volta
        m = (M[k].max(2) > 100).astype(np.uint8); anel = (D(m, 61) - D(m, 9)).astype(bool)
        P.append([[S[k][..., c][anel].mean(), S[k][..., c][anel].std() + 1, R[k][..., c][anel].mean(), R[k][..., c][anel].std() + 1] for c in range(3)] if anel.sum() > 500 else [[0, 1, 0, 1]] * 3)
    P = alisa(np.array(P, np.float32), 4.0)
    for k in range(N):
        al = np.clip(bl(D((M[k].max(2) > 100).astype(np.uint8), 5) * 1.0, 2.0), 0, 1)[..., None]; p = P[k]; q = (R[k] - p[:, 2]) * np.clip(p[:, 1] / p[:, 3], .5, 2) + p[:, 0]; S[k] = np.clip(S[k] * (1 - al) + q * al, 0, 255).round().astype(np.uint8)
    print("MEDIDA areia do render em", round(float(np.mean([(m.max(2) > 100).mean() for m in M])) * 100, 2), "% do quadro")
def grava(v, f, crf):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{v[0].shape[1]}x{v[0].shape[0]}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", str(crf), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", f], stdin=subprocess.PIPE)
    [p.stdin.write(q.tobytes()) for q in v]; p.stdin.close(); assert p.wait() == 0
grava(S, a.saida, 14); cv2.imwrite(a.saida[:-4] + "_folha.jpg", np.concatenate([np.concatenate([cv2.resize(T[k], (640, round(H * 640 / W)), interpolation=cv2.INTER_AREA) for k in (0, N // 2, N - 1)], 1) for T in (O, S)], 0), [1, 90]); print("PRONTO", a.saida)
