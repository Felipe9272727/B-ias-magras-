# mede a cor da pinca, do casco e do chao quadro a quadro, seguindo os MESMOS pontos pelo movimento do 3D, e testa dois consertos:
# A = jogar fora os primeiros quadros; B = casar cor e nitidez com o quadro 0 levado pelo movimento do 3D (com a sombra que o 3D diz que mudou)
# uso: acabamento.py ENTRADA_3D.mp4 RESULTADO.mp4 REGIOES.json|- SAIDA [MASCARA.mp4 [areia]]
# a mascara vem do 3D: vermelho = bicho, verde = grao andando, azul = trouxa. Com "areia", o grao solto do render entra por cima da IA, com a cor casada.
# etapa padrao depois da IA: casa cor e nitidez com o quadro 0 pelo movimento do 3D. Sem regioes, mede bicho e chao inteiros.
import json, subprocess, sys
import cv2, numpy as np
fe, fo, fr, sd = sys.argv[1:5]; fm = sys.argv[5] if len(sys.argv) > 5 else None; areia = len(sys.argv) > 6
def le(f, n=None, t=None):
    c = cv2.VideoCapture(f); v = []
    while n is None or len(v) < n:
        ok, q = c.read()
        if not ok: break
        v.append(cv2.resize(q, t, interpolation=cv2.INTER_AREA) if t else q)
    return v
O = le(fo); N = len(O); H, W = O[0].shape[:2]; E = le(fe, N, (W, H)); bl = lambda x, s: cv2.GaussianBlur(np.asarray(x, np.float32), (0, 0), s)
J = json.load(open(fr)) if fr != "-" else {}; nomes = [k for k in J if k != "limiar"] or (["bicho", "chao"] if fm else ["tudo"]); V3 = le(fm, N, (W, H)) if fm else None; assert not fm or len(V3) == N, "mascara com outro numero de quadros"
bicho = lambda t: ((V3[t][..., 2] > 110) & (V3[t][..., 1] < 110)).astype(np.uint8) if fm else (bl(E[t], 2).mean(2) > J["limiar"]).astype(np.uint8) if "limiar" in J else np.zeros((H, W), np.uint8)
L = np.zeros((H, W), np.uint8)
B0 = bicho(0)
for k, n in enumerate(nomes):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(J[n])], 1) if n in J else m.fill(1); m &= 1 if n == "tudo" else (1 - B0) if n == "chao" else cv2.erode(B0, np.ones((5, 5), np.uint8)); L[m > 0] = k + 1
d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setUseSpatialPropagation(True); cz = lambda q: cv2.cvtColor(q, cv2.COLOR_BGR2GRAY); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
am = lambda x, mx, my, q=cv2.INTER_LINEAR: cv2.remap(x, mx, my, q, borderMode=cv2.BORDER_REPLICATE)
X, Y = gx.copy(), gy.copy(); val = np.ones((H, W), np.float32); lo = lambda q: np.log(bl(q, 3) + 2); eo, oo = lo(E[0]), lo(O[0]); hf = lambda q: np.abs(q - bl(q, 1.2)).mean(2); h0 = bl(hf(O[0].astype(np.float32)), 4)
M = {n: [] for n in nomes}; C = []; S = []; folha = []
for t in range(N):
    if t:  # de onde, no quadro 0, veio cada ponto do quadro t
        a, b = cz(E[t - 1]), cz(E[t]); v = d.calc(b, a, None); u = d.calc(a, b, None); mx, my = gx + v[..., 0], gy + v[..., 1]; volta = np.hypot(v[..., 0] + am(u[..., 0], mx, my), v[..., 1] + am(u[..., 1], mx, my))
        val = am(val, mx, my) * (volta < 1.0); X, Y = am(X, mx, my), am(Y, mx, my)
    R = am(L, X, Y, cv2.INTER_NEAREST); ok = val > .9; som = lo(E[t]) - am(eo, X, Y); alvo = am(oo, X, Y) + np.clip(som, -.5, .5); dif = lo(O[t]) - alvo  # quanto a IA se afastou do que devia ser
    h = bl(hf(O[t].astype(np.float32)), 4); hr = np.log((h + .5) / (am(h0, X, Y) + .5)); Lab = cv2.cvtColor(O[t].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    for k, n in enumerate(nomes):
        m = (R == k + 1) & ok; m = m if m.sum() > 300 else None
        M[n].append([float(np.median(dif[..., 2][m])), float(np.median(dif[..., 1][m])), float(np.median(dif[..., 0][m])), float(np.median(hr[m])), *[float(np.median(Lab[..., c][m])) for c in range(3)], int(m.sum())] if m is not None else [np.nan] * 7 + [0])
    # conserto B: por classe (bicho e chao), campo liso de correcao
    bi = bl(bicho(t) * 1.0, 1.5); cor = np.zeros((H, W, 3), np.float32); ni = np.zeros((H, W), np.float32)
    for peso in (bi, 1 - bi):
        w = (peso * ok).astype(np.float32); z = bl(w, 45) + 1e-4; glob = [float((np.clip(dif[..., c], -.6, .6) * w).sum() / (w.sum() + 1e-3)) for c in range(3)]; conf = np.clip(z / .05, 0, 1)
        cor += peso[..., None] * np.stack([conf * bl(np.clip(dif[..., c], -.6, .6) * w, 45) / z + (1 - conf) * glob[c] for c in range(3)], 2); ni += peso * float((np.clip(hr, -.8, .8) * w).sum() / (w.sum() + 1e-3))
    C.append(cv2.resize(cor, (W // 4, H // 4))); S.append(cv2.resize(ni, (W // 4, H // 4)))
g = lambda V, t, s: sum(np.exp(-.5 * ((k - t) / s) ** 2) * V[k] for k in range(N)) / sum(np.exp(-.5 * ((k - t) / s) ** 2) for k in range(N)); OUT = []
for t in range(N):
    c, n = cv2.resize(g(C, t, 2.5), (W, H)), cv2.resize(g(S, t, 2.5), (W, H)); x = O[t].astype(np.float32); b = bl(x, 1.2); OUT.append(np.clip((b + np.clip(np.exp(-n), .8, 1.6)[..., None] * (x - b)) * np.exp(-np.clip(c, -.4, .4)), 0, 255).round().astype(np.uint8))
if areia:  # grao que anda: junta os quadros vizinhos para a mascara nao piscar; a cor casa num anel de chao em volta
    D = lambda m, k: cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))); vd = [((q[..., 1] > 110) & (q[..., 2] < 110)).astype(np.uint8) for q in V3]; MA, P = [], []
    for t in range(N):
        m = np.max(vd[max(0, t - 1):t + 2], 0); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); m = D(m, 5) & (1 - bicho(t)); MA.append(m); an = ((D(m, 61) - D(m, 11)) & (1 - D(bicho(t), 7))).astype(bool)
        P.append([[OUT[t][..., c][an].mean(), OUT[t][..., c][an].std() + 1, E[t][..., c][an].mean(), E[t][..., c][an].std() + 1] for c in range(3)] if an.sum() > 500 else None)
    bons = [k for k in range(N) if P[k] is not None]; assert bons, "nenhum grao na mascara"
    for t in range(N):
        w = np.array([np.exp(-.5 * ((k - t) / 5) ** 2) for k in bons]) + 1e-9; p = (w[:, None, None] * np.array([P[k] for k in bons])).sum(0) / w.sum(); al = (bl(MA[t] * 1.0, 1.8) * (1 - bl(bicho(t) * 1.0, .8)))[..., None]
        q = (E[t] - p[:, 2]) * np.clip(p[:, 1] / p[:, 3], .5, 2) + p[:, 0]; OUT[t] = np.clip(OUT[t] * (1 - al) + q * al, 0, 255).round().astype(np.uint8)
    print("MEDIDA grao solto cobre", round(float(np.mean(MA)) * 100, 2), "% do quadro")
ks = [k for k in (0, 2, 4, 8, 12, 16, 24, 36, 48, 60, 72, 84, 110, 140) if k < N - 1] + [N - 1]; print("MEDIDA quadros", ks)
for n in nomes:
    V = np.array(M[n])
    for c, r in ((0, "vermelho %"), (1, "verde %"), (2, "azul %"), (3, "nitidez %")): print("MEDIDA", n.ljust(10), r.ljust(11), " ".join("   . " if np.isnan(V[k, c]) else f"{(np.exp(V[k, c]) - 1) * 100:+5.0f}" for k in ks))
    for c, r in ((4, "L"), (5, "a"), (6, "b")): print("MEDIDA", n.ljust(10), r.ljust(11), " ".join("   . " if np.isnan(V[k, c]) else f"{V[k, c]:5.1f}" for k in ks))
json.dump(M, open(sd + "_cor.json", "w"))
def grava(v, f, crf):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{v[0].shape[1]}x{v[0].shape[0]}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", str(crf), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", f], stdin=subprocess.PIPE)
    [p.stdin.write(q.tobytes()) for q in v]; p.stdin.close(); assert p.wait() == 0
grava(OUT, sd + "_final.mp4", 14); K = [0, 12, N // 2, 3 * N // 4, N - 1]; faixa = lambda T: np.concatenate([cv2.resize(T[k], (480, round(H * 480 / W)), interpolation=cv2.INTER_AREA) for k in K], 1)
q = O[-1].copy(); cores = [(0, 0, 255), (0, 255, 0), (255, 0, 0), (0, 255, 255)]
for k in range(len(nomes)): q[(R == k + 1) & (val > .9)] = cores[k]
q0 = O[0].copy()
for k in range(len(nomes)): q0[L == k + 1] = cores[k]
cv2.imwrite(sd + "_finalfolha.jpg", np.concatenate([faixa(O), faixa(OUT)], 0), [1, 92]); cv2.imwrite(sd + "_regioes.jpg", np.concatenate([q0, cv2.addWeighted(q, .5, O[-1], .5, 0)], 1), [1, 88]); print("PRONTO")
