# mede_leve.py PASTA_DOS_RESULTADOS SAIDA [clipes]     contra os quadros de verdade (720 linhas). 1 = igual ao de verdade em nitidez e cintila
# nitidez: detalhe de 1 a 3 pixels | cintila: o que muda no grao de um quadro ao seguinte, ja descontado o movimento (fluxo medido no video de verdade) | pulso: nitidez dos quadros inventados / dos vizinhos
import glob, json, os, sys
import cv2, numpy as np
from leve import le, AQUI
R, S = sys.argv[1:3]; CL = (sys.argv[3] if len(sys.argv) > 3 else "p4,chao,praia,mundo").split(","); os.makedirs(S, exist_ok=True)
cz = lambda q: cv2.cvtColor(q, cv2.COLOR_RGB2GRAY).astype(np.float32); fino = lambda g: g - cv2.GaussianBlur(g, (0, 0), 1.0); rms = lambda a, m: float(np.sqrt((a[m] ** 2).mean())) if m.sum() > 300 else float("nan"); db = lambda e: float(10 * np.log10(255 ** 2 / max(e, 1e-9)))
def regioes(q):  # claro = pinca ou espuma; areia = escuro sem cor (no mundo visto de cima, tudo)
    b = cv2.GaussianBlur(q, (0, 0), 5).astype(np.float32); l = b @ np.array([.299, .587, .114], np.float32); k = np.ones((9, 9), np.uint8); cl = l > 95; pel = (b[..., 0] - b[..., 2] > 16); ag = (b[..., 2] - b[..., 0] > 14); ar = (l < 85) & (l > 14) & ~pel & ~ag & (cv2.dilate(cl.astype(np.uint8), k) == 0)
    return cl, cv2.erode(ar.astype(np.uint8), k) > 0
def ssim(a, b):
    f = lambda x: cv2.GaussianBlur(x, (0, 0), 1.5); ma, mb = f(a), f(b); va, vb, c = f(a * a) - ma ** 2, f(b * b) - mb ** 2, f(a * b) - ma * mb; return float((((2 * ma * mb + 6.5) * (2 * c + 58.5)) / ((ma ** 2 + mb ** 2 + 6.5) * (va + vb + 58.5))).mean())
def legenda(q, t): q = q.copy(); cv2.rectangle(q, (0, 0), (12 + 11 * len(t), 26), (0, 0, 0), -1); cv2.putText(q, t, (6, 19), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 1, cv2.LINE_AA); return q
T = {}
for c in CL:
    f = {os.path.basename(x)[:-4].split("__")[1]: x for x in sorted(glob.glob(f"{R}/{c}__*.mp4"))}
    if not f: continue
    V = le(f"{AQUI}/entrada_leve/{c}.mp4"); reg = [json.loads(l) for l in open(os.path.join(os.path.dirname(R.rstrip("/")), "registro.jsonl"))] if os.path.exists(os.path.join(os.path.dirname(R.rstrip("/")), "registro.jsonl")) else []; cx = {r["chave"].split("__")[1]: r.get("caixa") for r in reg if r["clipe"] == c}; grupos = {}
    for n in f: grupos.setdefault(cx.get(n) if not n.startswith("rife") else "meio", []).append(n)
    for g, nomes in grupos.items():
        meio = g == "meio"; A = {n: le(f[n]) for n in nomes}; N = min(len(a) for a in A.values()); v = V[:N]
        if not meio:
            b = np.stack([cv2.resize(q, (960, 540), interpolation=cv2.INTER_AREA) for q in v]); x, y, w, h = map(int, g.split(",")) if g else (0, 0, 960, 540); gr = np.stack([cv2.resize(q, (1920, 1080), interpolation=cv2.INTER_LANCZOS4)[2 * y:2 * (y + h), 2 * x:2 * (x + w)] for q in v]); A = {"comum_de_720": gr, "comum_de_540": np.stack([cv2.resize(q[y:y + h, x:x + w], (2 * w, 2 * h), interpolation=cv2.INTER_LANCZOS4) for q in b]), **A}; ref = gr
        else: m = v.copy(); m[1:-1:2] = ((v[:-2:2].astype(np.uint16) + v[2::2] + 1) // 2).astype(np.uint8); A = {"de_verdade": v, "mistura": m, **A}; ref = v
        H, W = ref.shape[1:3]; base = [cz(q) for q in ref]; M = [regioes(q) for q in ref]; X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)); fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); pares = list(range(0, N - 1, 1 if N < 50 else 3)); F = {k: fl.calc(base[k].astype(np.uint8), base[k + 1].astype(np.uint8), None) for k in pares}
        cv2.imwrite(f"{S}/{c}_{'meio' if meio else 'amplia'}_regioes.jpg", np.where(M[N // 2][1][..., None], [0, 200, 0], np.where(M[N // 2][0][..., None], [0, 0, 220], ref[N // 2][:, :, ::-1])).astype(np.uint8))
        # na ampliacao o erro e medido em 720 linhas, onde existe verdade
        esc = 1 if meio else 1.5; red = lambda q: q if meio else cv2.resize(q, (round(W / esc), round(H / esc)), interpolation=cv2.INTER_AREA); vv = [red(q) for q in ref] if not meio else v; ks = range(1, N - 1, 2) if meio else range(N); mv = [regioes(q) for q in vv]; BF = [fino(cz(q)) for q in vv]
        def cint(a):
            g_ = [None] * N; z = ([], [])
            for k in pares:
                for j in (k, k + 1): g_[j] = fino(cz(a[j])) if g_[j] is None else g_[j]
                d = cv2.remap(g_[k + 1], X + F[k][..., 0], Y + F[k][..., 1], cv2.INTER_CUBIC) - g_[k]; z[0].append(rms(d, M[k][1])); z[1].append(rms(d, M[k][0])); g_[k] = None
            return np.nanmean(z[0]) if not np.all(np.isnan(z[0])) else np.nan, np.nanmean(z[1]) if not np.all(np.isnan(z[1])) else np.nan
        bz = cint(ref)
        for n, a in A.items():
            L = []
            for k in ks:
                q = red(a[k]); e = ((q.astype(np.float32) - vv[k]) ** 2).mean(-1); fq = fino(cz(q)); cl, ar = mv[k]; r = lambda m: rms(fq, m) / max(rms(BF[k], m), 1e-6); p = lambda m: db(e[m].mean()) if m.sum() > 300 else float("nan"); cor = lambda m: float(np.corrcoef(fq[m], BF[k][m])[0, 1]) if m.sum() > 300 and n not in ("de_verdade",) else float("nan"); L.append((db(e.mean()), ssim(cz(q), cz(vv[k])), p(ar), p(cl), r(ar), r(cl), cor(ar), cor(cl)))
            L = np.array(L); mm = [None if np.all(np.isnan(L[:, i])) else round(float(np.nanmean(L[:, i])), 3) for i in range(8)]; z = cint(a); o = dict(zip(["erro_db", "ssim", "erro_areia_db", "erro_claro_db", "nitidez_areia", "nitidez_claro", "grao_certo_areia", "textura_certa_claro"], mm)); o.update(cintila_areia=round(float(z[0] / bz[0]), 3), cintila_claro=round(float(z[1] / bz[1]), 3), piores=[int(list(ks)[i]) for i in np.argsort(L[:, 3] if not np.all(np.isnan(L[:, 3])) else L[:, 0])[:3]])
            if meio: i_ = [rms(fino(cz(a[k])), M[k][1] if M[k][1].sum() > 300 else np.ones((H, W), bool)) for k in range(N)]; o["pulso"] = round(float(np.mean(i_[1:-1:2]) / np.mean(i_[::2])), 3)
            T[f"{c}|{'meio' if meio else 'amplia'}|{n}"] = o; print("MEDE", c, n, json.dumps(o), flush=True)
        # folha de recortes sem reducao e video lado a lado
        pr = [n for n in A if n != "comum_de_720"] if not meio else [n for n in A if n != "mistura"]; todos = (["comum_de_720"] if not meio else []) + pr; kk = [max(1, N // 4) | 1, (N // 2) | 1]; cl = M[kk[1]][0]; ys, xs = np.nonzero(cl); cy, cx_ = (int(np.median(ys)), int(np.median(xs))) if len(ys) > 500 else (H // 2, W // 2); lw, lh = min(480, W), min(300, H); y0, x0 = min(max(cy - lh // 3, 0), H - lh), min(max(cx_ - lw // 2, 0), W - lw); ar = M[kk[1]][1].astype(np.float32); s_ = cv2.boxFilter(ar, -1, (lw, lh)); _, _, _, (ax, ay) = cv2.minMaxLoc(s_); ay, ax = min(max(ay - lh // 2, 0), H - lh), min(max(ax - lw // 2, 0), W - lw); linhas = [np.hstack([legenda(A[n][k][j:j + lh, i:i + lw], n) for n in todos]) for k in kk for j, i in ((y0, x0), (ay, ax))]; cv2.imwrite(f"{S}/{c}_{'meio' if meio else 'amplia'}{'_rec' if g and not meio else ''}.jpg", np.vstack(linhas)[:, :, ::-1], [1, 92])
json.dump(T, open(f"{S}/medidas.json", "w"), indent=1)
