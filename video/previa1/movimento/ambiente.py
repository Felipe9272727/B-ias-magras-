#!/usr/bin/env python3
# ambiente.py: plano B, sem modelo de video. O ambiente se move e o bicho so respira. Roda em processador (GitHub Actions), 0 unidade.
#
#   python3 -u ambiente.py lista_b.json --saida saida_b [--so-mascaras] [--parte 0/4]
#
# lista_b.json: [{"nome","imagem","segundos","semente","bicho":"crab|penguin|octopus"(ou vazio),"altura_m":altura da camera,
#   "vento":1 (direita) ou -1, e forcas de 0 a 2: "agua","onda","junco","neve","areia","nevoa","luz","submerso","respira","cabeca","paralaxe",
#   "clipe": mp4 de um modelo (modo misto: o ambiente vem do clipe e o bicho volta da foto), "recortes":[[x,y],...]}]
#
# Como funciona: acha o bicho (Grounding DINO + SAM 2.1), a agua/ceu/neve/mato (OneFormer COCO) e a profundidade (Depth Anything V2 Small),
# separa o bicho do fundo em duas camadas e desloca cada parte com campos suaves. Onde nada se mexe, o pixel e o da foto.
# Licencas dos quatro modelos: Apache 2.0, Apache 2.0, MIT, Apache 2.0.
import argparse, glob, json, math, os, sys, time, traceback, zipfile
import cv2, numpy as np
from anima import cobre, folhas, grava_mp4, mede

W, H, FPS = 1920, 1080, 30
w2, h2 = W // 2, H // 2                       # os campos de movimento sao calculados na metade do tamanho
T0 = time.time()
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
gx, gy = np.meshgrid((np.arange(w2, dtype=np.float32) + .5) * 2, (np.arange(h2, dtype=np.float32) + .5) * 2)   # em pixels do quadro cheio


def diz(*a): print(f"[{time.time() - T0:6.0f}s]", *a, flush=True)
def suave(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def borra(x, s): return cv2.GaussianBlur(x, (0, 0), s)
def meio(x): return cv2.resize(x, (w2, h2), interpolation=cv2.INTER_AREA)
def cheio(x): return cv2.resize(x, (W, H), interpolation=cv2.INTER_LINEAR)


def guiado(I, p, r, eps):  # filtro guiado: leva a mascara ate a borda de verdade da foto
    m = lambda z: cv2.blur(z, (2 * r + 1, 2 * r + 1)); mi, mp = m(I), m(p); a = (m(I * p) - mi * mp) / (m(I * I) - mi * mi + eps)
    return m(a) * I + m(mp - a * mi)


def nuvem(n, lo, hi, sem):  # ruido suave que se repete sem emenda; lo..hi = ciclos por lado; media 0, desvio 1
    k = np.hypot(np.fft.fftfreq(n)[:, None] * n, np.fft.rfftfreq(n)[None] * n); k[0, 0] = 1e9
    f = np.fft.rfft2(np.random.default_rng(sem).standard_normal((n, n))) * (k >= lo) * np.exp(-(k / hi) ** 2) / k ** 1.2
    x = np.fft.irfft2(f, s=(n, n)); return ((x - x.mean()) / x.std()).astype(np.float32)


def olha(tex, u, v):
    n = tex.shape[0]; return cv2.remap(tex, np.mod(u, n).astype(np.float32), np.mod(v, n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def vagar(t, sem, freq=(.11, .19, .31)):  # balanco lento que nunca se repete igual, entre -1 e 1
    r = np.random.default_rng(sem); f = r.uniform(0, 2 * math.pi, 3); return sum(math.sin(2 * math.pi * q * t + p) * a for q, p, a in zip(freq, f, (.5, .33, .17)))


# ---------------------------------------------------------------- ver a foto
class Olhos:
    P = {"dino": ("IDEA-Research/grounding-dino-tiny", "a2bb814dd30d776dcf7e30523b00659f4f141c71"),
         "sam": ("facebook/sam2.1-hiera-large", "665f8e2ad61cf5f53d65644ff27c8ee525124610"),
         "cena": ("shi-labs/oneformer_coco_swin_large", "3a263017ca5c75adbea145f25f81b118243d4394"),
         "prof": ("depth-anything/Depth-Anything-V2-Small-hf", "5426e4f0f36572d16453bbda7a8389317b1bef99")}
    GRUPOS = {"agua": ["sea", "water-other", "river"], "ceu": ["sky-other-merged"], "mato": ["grass-merged", "tree-merged", "flower", "potted plant"],
              "pedra": ["rock-merged", "mountain-merged", "wall-stone"], "neve": ["snow"], "chao": ["sand", "dirt-merged", "gravel", "pavement-merged", "road", "floor-other-merged"]}

    def __init__(s):
        import transformers as tr, torch
        torch.set_grad_enabled(False); s.torch = torch; c = lambda q: dict(pretrained_model_name_or_path=s.P[q][0], revision=s.P[q][1])
        s.dp, s.dm = tr.AutoProcessor.from_pretrained(**c("dino")), tr.AutoModelForZeroShotObjectDetection.from_pretrained(**c("dino")).eval()
        s.sp, s.sm = tr.Sam2Processor.from_pretrained(**c("sam")), tr.Sam2Model.from_pretrained(**c("sam")).eval()
        s.cp, s.cm = tr.OneFormerProcessor.from_pretrained(**c("cena")), tr.OneFormerForUniversalSegmentation.from_pretrained(**c("cena")).eval()
        s.pp, s.pm = tr.AutoImageProcessor.from_pretrained(**c("prof")), tr.AutoModelForDepthEstimation.from_pretrained(**c("prof")).eval()

    def caixas(s, im, texto, corte=.3, menor=900):
        e = s.dp(images=im, text=texto, return_tensors="pt"); o = s.dm(**e)
        r = s.dp.post_process_grounded_object_detection(o, e["input_ids"], threshold=corte, text_threshold=.2, target_sizes=[(H, W)])[0]
        b, n = r["boxes"].numpy(), r["scores"].numpy(); fica = []
        for i in np.argsort(-n):  # tira caixa repetida ou que engole as outras
            x0, y0, x1, y1 = b[i]; a = (x1 - x0) * (y1 - y0)
            if a < menor or a > .9 * W * H: continue
            if any(max(0, min(x1, c[2]) - max(x0, c[0])) * max(0, min(y1, c[3]) - max(y0, c[1])) > .6 * min(a, (c[2] - c[0]) * (c[3] - c[1])) for c, _ in fica): continue
            fica.append((b[i], float(n[i])))
        return fica

    def recorta(s, im, caixas):  # uma mascara por caixa
        if not caixas: return []
        e = s.sp(images=im, input_boxes=[[[float(v) for v in c] for c in caixas]], return_tensors="pt"); o = s.sm(**e, multimask_output=False)
        m = s.sp.post_process_masks(o.pred_masks, e["original_sizes"], binarize=False)[0]
        return [1 / (1 + np.exp(-np.clip(x[0].numpy().astype(np.float32), -20, 20))) for x in m]

    def pontos(s, im, pts):  # [x, y, 1 ou 0]: 1 = e isto, 0 = nao e
        e = s.sp(images=im, input_points=[[[[x * W, y * H] for x, y, _ in pts]]], input_labels=[[[int(q) for *_, q in pts]]], return_tensors="pt"); o = s.sm(**e, multimask_output=False)
        m = s.sp.post_process_masks(o.pred_masks, e["original_sizes"], binarize=False)[0][0][0].numpy().astype(np.float32); return 1 / (1 + np.exp(-np.clip(m, -20, 20)))

    def cena(s, im, cinza):
        o = s.cm(**s.cp(images=im, task_inputs=["semantic"], return_tensors="pt")); nomes = s.cm.config.id2label
        m = s.torch.nn.functional.interpolate(o.masks_queries_logits, size=(h2, w2), mode="bilinear", align_corners=False).sigmoid()[0]; c = o.class_queries_logits.softmax(-1)[0, :, :-1]
        o = s.torch.einsum("qc,qhw->chw", c, m).numpy(); o = o / (o.sum(0) + .05)
        g = {k: sum(o[int(i)] for i, n in nomes.items() if n in v) for k, v in s.GRUPOS.items()}; topo = sorted(((float(o[i].mean()), nomes[i]) for i in range(len(o))), reverse=True)[:7]
        return {k: np.clip(guiado(cinza, v.astype(np.float32), 6, 3e-4), 0, 1) for k, v in g.items()}, [(n, round(p, 2)) for p, n in topo]

    def fundo(s, im, cinza):  # 0 = longe, 1 = perto
        o = s.pm(**s.pp(images=im, return_tensors="pt")).predicted_depth[0].numpy().astype(np.float32)
        d = cv2.resize(o, (w2, h2), interpolation=cv2.INTER_CUBIC); a, b = np.percentile(d, [1, 99.5]); d = np.clip((d - a) / (b - a), 0, 1.2)
        return np.clip(guiado(cinza, d, 6, 1e-3), 0, 1.2)


# ---------------------------------------------------------------- pecas do ambiente
class Ondas:  # ondulacao: soma de ondas no plano da agua, vistas em perspectiva, sempre com pouca deformacao
    def __init__(s, yh, alt, sem, forca, rumo=0.0, lento=1.0):
        r = np.random.default_rng(sem); d = np.maximum(gy / H - yh, 1e-3); Z = 1 / d; X = (gx / W - .5) * W / H * Z; n = 18; s.w = []; L = []
        for i in range(n):
            lam = .15 * (18 / .15) ** ((i + r.uniform(0, .8)) / n) / alt; k = 2 * math.pi / lam; a = rumo + r.normal() * .36; dx, dz = math.sin(a), -math.cos(a)
            py, px = lam * d * d * H / abs(dz), lam * d * H / max(abs(dx), 1e-3); lp = 1 / np.sqrt(1 / py ** 2 + 1 / px ** 2)
            f = suave(6, 16, lp) * (1 - suave(300, 620, lp)); am = np.minimum(.02 * lam * d * H, .017 * lp) * f * forca
            th = k * (dx * X + dz * Z) + r.uniform(0, 2 * math.pi); c, q = np.cos(th), np.sin(th); s.w.append(min(math.sqrt(9.8 / alt * k), 2 * math.pi * .9) * lento)
            h = .5 * dx / max(abs(dx), .3); L += [np.stack([-h * am * q, am * c, f * c]), np.stack([h * am * c, am * q, f * q])]
        s.L = np.stack(L).astype(np.float32).reshape(2 * n, -1); s.w = np.array(s.w); s.luz = .022 * forca

    def __call__(s, t):
        c = np.empty(len(s.L), np.float32); c[0::2], c[1::2] = np.cos(s.w * t), np.sin(s.w * t); o = (c @ s.L).reshape(3, h2, w2); return o[0], o[1], o[2] * s.luz


class Agua:  # camada propria: a agua continua por baixo da pedra e da areia, entao nada do chao e arrastado junto
    T = 2.8
    def __init__(s, fundo, M, yh, L, sem, ceu, chao):
        ys, xs = np.nonzero(M > .03); y0, x0 = int(max(0, ys.min() - 20)), int(max(0, xs.min() - 20)); y1, x1 = int(min(h2, ys.max() + 21)), int(min(w2, xs.max() + 21))
        s.q2 = np.s_[y0:y1, x0:x1]; s.q = np.s_[2 * y0:2 * y1, 2 * x0:2 * x1]; s.tam = (2 * (x1 - x0), 2 * (y1 - y0)); dentro = (M > .8).astype(np.uint8); el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
        anel = cv2.dilate(dentro, el(61)) - dentro; f2 = (np.clip(meio(fundo), 0, 1) * 255).astype(np.uint8); p = cv2.inpaint(f2, anel, 3, cv2.INPAINT_TELEA).astype(np.float32) / 255
        W_ = (dentro | anel).astype(np.float32); md = borra(p * W_[..., None], 11) / (borra(W_, 11)[..., None] + 1e-3); Mf = cheio(M); k = suave(.75, .97, Mf)[..., None]
        s.placa = (fundo * k + cheio(p) * (1 - k))[s.q].astype(np.float32); s.media = cheio(md)[s.q]; s.M = Mf[s.q]; s.x, s.y = GX[s.q] - 2 * x0, GY[s.q] - 2 * y0
        g = borra(np.clip(chao, 0, 1), 45); ix, iy = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=5), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=5); z = np.hypot(ix, iy); z = z.max() * .08 + z; ix, iy = ix / z, np.maximum(iy / z, 0) + .12
        z = np.hypot(ix, iy) + 1e-6; ix, iy = borra(ix / z, 12), borra(iy / z, 12); vel = 24 * L["onda"] * np.clip((gy / H - yh) / .13, 0, 2); s.vx, s.vy = (ix * vel)[s.q2], (iy * vel)[s.q2]
        s.fase = .30 * olha(nuvem(512, 1, 5, sem + 11), gx * .30, gy * .9)[s.q2]; am = 9 * L["onda"] * np.clip((gy / H - yh) / .18, 0, 1.3); s.ax, s.ay = (ix * am)[s.q2], (iy * am)[s.q2]; s.onda = L["onda"] > 0
        luma = cv2.cvtColor(s.placa, cv2.COLOR_RGB2GRAY); s.cl = np.clip((luma - borra(luma, 10)) / .14, 0, 1); s.b1, s.b2 = nuvem(512, 6, 60, sem + 2), nuvem(512, 6, 60, sem + 3); s.gx, s.gy = GX[s.q], GY[s.q]; s.forca = L["agua"]

    def up(s, x): return cv2.resize(x.astype(np.float32), s.tam, interpolation=cv2.INTER_LINEAR)
    def tira(s, dx, dy): return cv2.remap(s.placa, s.x - s.up(dx), s.y - s.up(dy), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)

    def __call__(s, t, rx, ry, lz, par):
        rx, ry, par = rx[s.q2] + par[s.q2], ry[s.q2], s.up(par[s.q2]); M = cv2.remap(s.M, s.x - par, s.y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if s.onda:  # duas copias defasadas; o peso soma a energia, entao o contraste nao pulsa
            F, e = 0, 0
            for i in (0, .5):
                tau = (np.mod(t / s.T + s.fase + i, 1) - .5) * s.T; w = np.cos(math.pi * tau / s.T) ** 2; wf = s.up(w)[..., None]; F = F + (s.tira(s.vx * tau + rx, s.vy * tau + ry) - s.media) * wf; e = e + wf * wf
            F = s.media + F / np.sqrt(e); a = .5 - .5 * math.cos(2 * math.pi * t / 5.4 + .5)
            M = np.maximum(M, .8 * cv2.remap(s.M, s.x - s.up(s.ax * a) - par, s.y - s.up(s.ay * a), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))  # a beirada avanca e volta
        else: F = s.tira(rx, ry)
        br = np.clip(olha(s.b1, s.gx * .8 + 13 * t, s.gy * 1.7) * olha(s.b2, s.gx * .8 - 11 * t, s.gy * 1.7 + 5 * t), -1, 1.5); return F * (1 + s.up(lz[s.q2]) + .40 * s.forca * s.cl * br)[..., None], M[..., None]


class Mato:  # junco e capim: o pe fica, a ponta balanca; rajadas de vento atravessam o campo
    def __init__(s, M, perto, sem, forca, vento):
        h = np.zeros(w2, np.float32); A = np.zeros((h2, w2), np.float32)
        for y in range(h2 - 1, -1, -1): h = (h + 1) * (M[y] > .4) + np.maximum(h - 6, 0) * (M[y] <= .4); A[y] = h
        loc = np.clip(.30 * h2 * perto, 10, 160); hn = borra(np.clip(A / loc, 0, 1), 3); m = borra(cv2.dilate(M, np.ones((9, 9))), 4)
        s.A = (hn ** 1.5 * m * (1.5 + 15 * np.clip(perto, 0, 1)) * forca).astype(np.float32); s.v = vento
        s.g, s.f = nuvem(512, 1, 6, sem), nuvem(512, 3, 14, sem + 1); z = 1 / np.clip(.35 + perto, .35, 1.2); s.u, s.q = gx * .26 * z, gy * .5 * z
        s.fase = 3.0 * olha(s.f, gx * .45 * z, gy * .25 * z); s.w = 2 * math.pi * .55

    def __call__(s, t):
        g = suave(-1.3, 1.7, olha(s.g, s.u - s.v * 62 * t, s.q)); b = np.sin(s.w * t + s.fase) * (.25 + .75 * g) * .5 + np.sin(s.w * 1.83 * t + 1.7 * s.fase) * .16 * g
        x = s.A * (s.v * (g - .45) * .9 + b); return x, np.abs(x) * .12


class Flocos:  # neve, poeira ou particula na agua, com profundidade e rastro
    def __init__(s, n, sem, vx, vy, tam, perto=(.25, 1.3), turb=.02):
        r = np.random.default_rng(sem); s.p = np.exp(r.uniform(math.log(perto[0]), math.log(perto[1]), n)); s.u, s.v = r.uniform(0, 1.3, n), r.uniform(0, 1.3, n)
        s.vx, s.vy = vx * r.uniform(.7, 1.3, n), vy * r.uniform(.7, 1.3, n); s.t = tam * r.uniform(.6, 1.4, n); s.f = r.uniform(0, 6.28, (n, 2)); s.w = r.uniform(.5, 1.6, (n, 2)); s.turb = turb

    def onde(s, t):
        x = np.mod(s.u + s.vx * s.p * t, 1.3) - .15 + s.turb * s.p * np.sin(s.w[:, 0] * t * 2 + s.f[:, 0]); y = np.mod(s.v + s.vy * s.p * t, 1.3) - .15 + s.turb * s.p * np.sin(s.w[:, 1] * t * 2 + s.f[:, 1])
        return x * W, y * H

    def __call__(s, t, perto):  # devolve a cobertura 0..1, ja escondida atras do que esta mais perto
        x, y = s.onde(t); dx, dy = s.vx * s.p * W / FPS * .5, s.vy * s.p * H / FPS * .5; A = np.zeros((H, W), np.float32)
        for lo, hi, bl in ((0, .45, .6), (.45, .85, .8), (.85, 9, 1.6)):
            L = np.zeros((H, W), np.uint8)
            for i in np.nonzero((s.p >= lo) & (s.p < hi))[0]:
                g = s.t[i] * s.p[i]; c = int(255 * min(1, g / 1.2)); q = 16
                cv2.line(L, (int((x[i] - dx[i] / 2) * q), int((y[i] - dy[i] / 2) * q)), (int((x[i] + dx[i] / 2) * q), int((y[i] + dy[i] / 2) * q)), c, max(1, int(round(g))), cv2.LINE_AA, 4)
            if L.any(): A = np.maximum(A, borra(L.astype(np.float32) / 255, bl) * suave(.10, -.02, perto - (lo + min(hi, 1.3)) / 2))
        return A


class Veu:  # neve ou po correndo rente ao chao, em perspectiva
    def __init__(s, M, yh, sem, forca, vento):
        d = np.maximum(gy / H - yh, .012); s.X, s.Z = (gx / W - .5) * W / H / d, -np.log(d); s.M = (M * suave(.012, .06, gy / H - yh) * forca).astype(np.float32)
        s.a, s.b, s.v = nuvem(512, 2, 26, sem), nuvem(512, 4, 60, sem + 1), vento

    def __call__(s, t):
        a = olha(s.a, s.X * 34 - s.v * 26 * t, s.Z * 110 + 3 * t); b = olha(s.b, s.X * 52 - s.v * 44 * t, s.Z * 170 + 200 - 4 * t); return s.M * suave(.15, 2.1, a + .55 * b)


class Nevoa:
    def __init__(s, perto, ceu, yh, sem, forca, vento):
        s.M = (np.clip(1 - 1.5 * perto, 0, 1) ** 1.3 * (1 - suave(.1, .9, ceu) * .8) * np.exp(-((gy / H - yh - .05) / .17) ** 2) * .5 * forca).astype(np.float32)
        s.a, s.b, s.v = nuvem(512, 1, 9, sem), nuvem(512, 2, 18, sem + 1), vento

    def __call__(s, t): return s.M * suave(-1.2, 2.0, olha(s.a, gx * .20 - s.v * 7 * t, gy * .42) + .5 * olha(s.b, gx * .30 - s.v * 13 * t, gy * .6 + 1.5 * t))


class Mar_fundo:  # debaixo d'agua: a luz dancante vem da curvatura de uma superficie ondulada (raios que se juntam)
    def __init__(s, yh, sem, forca):
        r = np.random.default_rng(sem); s.n = 384; u = np.arange(s.n) / s.n * 2 * math.pi; s.k = []; s.f = []
        while len(s.k) < 16:
            k = r.integers(-9, 10, 2); q = math.hypot(*k)
            if 3 <= q <= 9.5: s.k.append(k); s.f.append(r.uniform(0, 6.28))
        s.k, s.f = np.array(s.k), np.array(s.f); s.q = np.hypot(*s.k.T); s.a = .020 / s.q; s.w = .62 * np.sqrt(s.q)
        s.ex = np.exp(1j * (s.k[:, :1] * u[None])).astype(np.complex64); s.ey = np.exp(1j * (s.k[:, 1:] * u[None])).astype(np.complex64)
        d = np.maximum(gy / H - yh, .03); s.X, s.Z = (gx / W - .5) * W / H / d, 1 / d; s.forca = forca

    def __call__(s, t):
        e = np.exp(1j * (s.f - s.w * t)) * s.a; f = lambda c: np.real(np.einsum("i,iy,ix->yx", (e * c).astype(np.complex64), s.ey, s.ex, optimize=True))
        D = 1.9; xx, yy, xy = f(-s.k[:, 0] ** 2), f(-s.k[:, 1] ** 2), f(-s.k[:, 0] * s.k[:, 1]); j = np.abs((1 + D * xx) * (1 + D * yy) - (D * xy) ** 2)
        c = borra(np.clip(1 / (j + .16), 0, 5).astype(np.float32), .8); c = (c - c.mean()) / (c.std() + 1e-6); return olha(c, s.X * 105, s.Z * 105)


class Bicho:  # camada do bicho: pe preso no chao, corpo assenta, parte grossa respira, cabeca mexe pouco
    def __init__(s, foto, alfa, perto, tipo, sem, L, cabecas):
        ys, xs = np.nonzero(alfa > .5); s.x0, s.x1 = max(0, xs.min() - 60), min(W, xs.max() + 61); s.y0, s.y1 = max(0, ys.min() - 60), min(H, ys.max() + 61)
        q = np.s_[s.y0:s.y1, s.x0:s.x1]; s.foto, s.alfa = foto[q], alfa[q]; s.x, s.y = GX[q], GY[q]; s.tipo, s.sem = tipo, sem; s.perto = float(np.median(perto[alfa > .6]))
        pe = float(np.percentile(ys, 99)); topo = float(np.percentile(ys, 1)); s.alt = max(20.0, pe - topo); h = (pe - s.y) / s.alt
        dt = cv2.distanceTransform((s.alfa > .5).astype(np.uint8), cv2.DIST_L2, 5); s.r = float(dt.max()); miolo = (dt > .62 * s.r).astype(np.uint8)
        s.c = (float(s.x[miolo > 0].mean()), float(s.y[miolo > 0].mean())); longe = cv2.distanceTransform(1 - miolo, cv2.DIST_L2, 5)
        s.peito = np.exp(-(longe / (.62 * s.r)) ** 2) * suave(.10, .30, h); s.peso = suave(.06, .80, h) * (1 if tipo != "octopus" else .5)
        s.cab = []; s.L = L; s.ponta = None
        if tipo == "octopus":
            g = np.hypot(s.x - s.c[0], s.y - s.c[1]); fino = suave(.42, .12, borra(dt, 6) / s.r); s.ponta = (borra(fino * suave(.9, 2.6, g / s.r), 14) * .028 * s.r, 2.6 * olha(nuvem(256, 1, 4, s.sem), s.x * .22, s.y * .22), 2.6 * olha(nuvem(256, 1, 4, s.sem + 1), s.x * .22, s.y * .22))
        for (cx0, cy0, cx1, cy1) in cabecas:
            if tipo == "crab": bx, by = (cx0 + cx1) / 2, cy1; s.cab.append((bx, by, suave(0, .8, (by - s.y) / (cy1 - cy0)) * suave(1.1, .75, np.abs(s.x - bx) / (.6 * (cx1 - cx0) + 6)))); continue  # haste do olho
            hx, hy, t = (cx0 + cx1) / 2, (cy0 + cy1) / 2, max(cx1 - cx0, cy1 - cy0); vx, vy = s.c[0] - hx, s.c[1] - hy; n = math.hypot(vx, vy) + 1e-6
            bx, by = hx + vx / n * min(n, .95 * t), hy + vy / n * min(n, .95 * t); eixo = ((s.x - bx) * (hx - bx) + (s.y - by) * (hy - by)) / (math.hypot(hx - bx, hy - by) ** 2 + 1e-6)
            s.cab.append((bx, by, suave(.05, .95, eixo)))

    def olhar(s, t, k):  # a cabeca para, vira um pouco, para: nao e balanco de mola
        r = np.random.default_rng(s.sem * 31 + k); alvo, ini, a = 0.0, 0.0, 0.0
        while True:
            dur = r.uniform(1.1, 2.3); novo = float(np.clip(alvo * .3 + r.normal() * .75, -1, 1))
            if t < ini + dur: return a + (alvo - a) * float(suave(0, .45, t - ini))
            a, alvo, ini = alvo, novo, ini + dur

    def __call__(s, t):
        L = s.L; w = {"octopus": .36, "penguin": .27}.get(s.tipo, .22); f = s.sem * 1.7; b = (.5 - .5 * math.cos(2 * math.pi * w * t + f)) ** 1.4 - .4
        am = {"octopus": .050, "penguin": .018}.get(s.tipo, .007) * L["respira"] * b; ax, ay = (1, 1) if s.tipo == "octopus" else (1, .35)
        dx, dy = (s.x - s.c[0]) * am * ax * s.peito, (s.y - s.c[1]) * am * ay * s.peito
        j = .0055 * s.alt * L["respira"]; dx = dx + s.peso * j * vagar(t, s.sem + 5); dy = dy + s.peso * j * .55 * (vagar(t, s.sem + 9) - .6 * b)
        if s.ponta: p, u, v = s.ponta; p = p * L["respira"]; dx, dy = dx + p * np.sin(1.35 * t + u), dy + p * np.sin(1.05 * t + v)
        for k, (bx, by, p) in enumerate(s.cab):
            a = math.radians({"penguin": 1.7, "crab": 6.0}.get(s.tipo, .6) * L["cabeca"] * s.olhar(t, k)); c, q = math.cos(a) - 1, math.sin(a); u, v = s.x - bx, s.y - by
            dx, dy = dx + p * (c * u - q * v), dy + p * (q * u + c * v)
        mx, my = (s.x - s.x0 - dx).astype(np.float32), (s.y - s.y0 - dy).astype(np.float32)
        return cv2.remap(s.foto, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), np.clip(cv2.remap(s.alfa, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 0, 1)


# ---------------------------------------------------------------- um plano
PADRAO = dict(segundos=5, semente=7, bicho="", altura_m=1.6, vento=1, agua=1, onda=1, junco=1, neve=0, areia=0, nevoa=0, luz=.6, submerso=0, respira=1, cabeca=1, paralaxe=0, horizonte=None)


def ver(l, olhos, pasta):  # mascaras e profundidade, com cache em disco e uma folha para conferir
    from PIL import Image
    arq = os.path.join(pasta, "mascaras", l["nome"] + ".npz"); im = cobre(Image.open(l["imagem"]).convert("RGB"), W, H); foto = np.asarray(im).astype(np.float32) / 255
    if os.path.exists(arq): z = np.load(arq); return foto, {k: z[k].astype(np.float32) / 255 for k in z.files if k not in ("cab", "nb")} | {"cab": z["cab"], "nb": int(z["nb"])}
    cinza = meio(cv2.cvtColor(foto, cv2.COLOR_RGB2GRAY)); m, topo = olhos.cena(im, cinza)
    if l.get("agua_pontos"): m["agua"] = np.clip(guiado(cinza, meio(olhos.pontos(im, l["agua_pontos"])), 5, 3e-4), 0, 1)
    m["perto"] = olhos.fundo(im, cinza) / 1.2; cx = olhos.caixas(im, l["bicho"] + ".") if l["bicho"] else []
    cg = cv2.cvtColor(foto, cv2.COLOR_RGB2GRAY); bs = [suave(.25, .75, guiado(cg, a, 5, 2e-4)) for a in olhos.recorta(im, [c for c, _ in cx])]; b = [(c, n, a) for (c, n), a in zip(cx, bs) if (a > .5).sum() > 1500]
    parte = {"penguin": ("head.", .25), "crab": ("eyestalk. crab eye.", .13)}.get(l["bicho"]); cab = [list(map(float, c)) for c, _ in olhos.caixas(im, *parte, 200)] if parte else []
    if l["bicho"] == "crab": cab = [c for c in cab if any((c[2] - c[0]) * (c[3] - c[1]) < .03 * (k[2] - k[0]) * (k[3] - k[1]) and c[3] < k[1] + .5 * (k[3] - k[1]) and c[3] - c[1] > .8 * (c[2] - c[0]) for k, _ in cx)]
    for i, (_, _, a) in enumerate(b): m[f"b{i}"] = a
    diz(l["nome"], "cena:", topo, "| bichos:", [(round(n, 2), [int(v) for v in c]) for c, n, _ in b], "| cabecas:", [[int(v) for v in c] for c in cab])
    os.makedirs(os.path.dirname(arq), exist_ok=True); np.savez_compressed(arq, cab=np.array(cab, np.float32).reshape(-1, 4), nb=len(b), **{k: np.clip(v * 255, 0, 255).astype(np.uint8) for k, v in m.items()})
    q = [meio(foto)]; cores = {"agua": (0, .4, 1), "ceu": (0, 1, 1), "mato": (0, 1, 0), "pedra": (1, 0, 1), "chao": (1, .7, 0), "neve": (1, 1, 1)}; c = q[0] * .45
    for k, v in cores.items(): c = c + m[k][..., None] * .5 * np.array(v, np.float32)
    a = q[0] * .35
    for i in range(len(b)): a = a + meio(m[f"b{i}"])[..., None] * np.array([(.65, .3, .1), (.1, .6, .2), (.2, .2, .7), (.5, .5, 0)][i % 4], np.float32)
    for x0, y0, x1, y1 in cab: cv2.rectangle(a, (int(x0 / 2), int(y0 / 2)), (int(x1 / 2), int(y1 / 2)), (1, 1, 0), 2)
    q += [c, a, np.repeat(m["perto"][..., None] * 1.2, 3, 2)]; T = np.vstack([np.hstack(q[:2]), np.hstack(q[2:])]); cv2.imwrite(os.path.join(pasta, "mascaras", l["nome"] + ".jpg"), np.clip(T[:, :, ::-1] * 255, 0, 255).astype(np.uint8))
    return foto, {k: v.astype(np.float32) for k, v in m.items()} | {"cab": np.array(cab, np.float32).reshape(-1, 4), "nb": len(b)}


def faz(l, olhos, pasta):
    L = {**PADRAO, **l}; foto, m = ver(L, olhos, pasta); sem = L["semente"]; v = L["vento"]; n = round(L["segundos"] * FPS); p2 = m["perto"] * 1.2; perto = cheio(p2)
    nb = m["nb"]; A = [m[f"b{i}"] for i in range(nb)]; todos = np.max(A, 0) if nb else np.zeros((H, W), np.float32); livre = 1 - suave(.2, .8, meio(todos))
    # fundo sem bicho: so um anel de 44 pixels e preenchido, o resto nunca aparece
    fundo = foto
    if nb:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)); fora = cv2.dilate((todos > .15).astype(np.uint8), k); anel = fora - cv2.erode(fora, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (89, 89)))
        fundo = cv2.inpaint((foto * 255).round().astype(np.uint8), anel, 5, cv2.INPAINT_TELEA).astype(np.float32) / 255; fundo = np.where(cv2.dilate(fora, k)[..., None] > 0, fundo, foto)
    agua, ceu, mato = m["agua"], m["ceu"], m["mato"]
    for q in (agua, ceu, mato):  # atras do bicho a mascara continua, para o fundo passar inteiro
        if nb: f = borra(q * livre, 24) / (borra(livre, 24) + 1e-3); q[:] = q * livre + f * (1 - livre)
    agua = suave(.35, .75, agua); mato = suave(.3, .7, mato); ceu = suave(.35, .75, ceu); linhas = np.nonzero(agua.mean(1) > .06)[0]
    yh = L["horizonte"] if L["horizonte"] is not None else (linhas[0] / h2 - .004 if len(linhas) and linhas[0] / h2 < .6 else .22); chao = np.clip(1 - agua - ceu, 0, 1)
    diz(l["nome"], f"horizonte {yh:.3f} | agua {agua.mean():.2f} mato {mato.mean():.2f} ceu {ceu.mean():.2f} | {nb} bichos")
    P = {}; cinza = cv2.cvtColor(foto, cv2.COLOR_RGB2GRAY)
    if L["submerso"]:  # longe a agua treme um pouco; a superficie, vista de baixo, corre
        P["refrata"] = (Ondas(-.25, 1.2, sem, .55 * L["submerso"], lento=.55), suave(.55, .05, p2)); P["mar"] = Mar_fundo(yh, sem, L["submerso"]); agua = agua * 0
        P["flocos"] = Flocos(150, sem, .010 * v, .004, 1.7, turb=.012)
    if L["agua"] and (agua > .5).mean() > .002:
        P["ondas"] = Ondas(yh, L["altura_m"], sem, L["agua"], .2 * v); P["agua"] = Agua(fundo, agua, yh, L, sem, ceu, chao)
    if L["junco"] and mato.max() > .5: P["mato"] = Mato(mato, p2, sem, L["junco"], v)
    if L["neve"]: P["veu"] = Veu(chao * (1 - .8 * mato), yh, sem, .62 * L["neve"], v); P["flocos"] = Flocos(int(1300 * L["neve"]), sem, .26 * v, .05, 2.2)
    if L["areia"]: P["veu"] = Veu(chao * (1 - .8 * mato), yh, sem, .20 * L["areia"], v)
    if L["nevoa"]: P["nevoa"] = Nevoa(p2, ceu, yh, sem, L["nevoa"], v)
    sombra = nuvem(512, 1, 3, sem + 4); tom = foto.reshape(-1, 3)[np.argsort(cinza.ravel())[int(.90 * W * H)::997]].mean(0)
    alta = foto[int(max(0, yh - .06) * H):int((yh + .01) * H) + 1].reshape(-1, 3); nev = np.median(alta, 0) if len(alta) else tom
    cab = [[c for c in m["cab"] if a[int(np.clip((c[1] + c[3]) / 2, 0, H - 1)), int(np.clip((c[0] + c[2]) / 2, 0, W - 1))] > .4] for a in A]
    B = sorted([Bicho(foto, a, perto, L["bicho"], sem + 13 * i, L, c) for i, (a, c) in enumerate(zip(A, cab))], key=lambda b: b.perto)
    clipe = None
    if L.get("clipe"):  # modo misto: o ambiente vem do modelo de video
        c = cv2.VideoCapture(L["clipe"]); clipe = []
        while len(clipe) < n:
            ok, q = c.read()
            if not ok: break
            clipe.append(cv2.cvtColor(q, cv2.COLOR_BGR2RGB))
        n = len(clipe); pena = borra(cv2.dilate(todos, np.ones((15, 15))), 11)
    S = np.empty((n, H, W, 3), np.uint8); t1 = time.time()
    for i in range(n):
        t = i / FPS; Dx, Dy, Lz = np.zeros((h2, w2), np.float32), np.zeros((h2, w2), np.float32), np.zeros((h2, w2), np.float32)
        if "refrata" in P: a, b, c = P["refrata"][0](t); q = P["refrata"][1]; Dx += a * q; Dy += b * q; Lz += c * q
        if "mato" in P: a, b = P["mato"](t); Dx += a; Dy += b
        par = L["paralaxe"] * (t / max(t, L["segundos"]) - .5) * 2; dp = (par * (p2 - .5) * 18).astype(np.float32); Dx += dp
        F = cv2.remap(fundo, GX - cheio(Dx), GY - cheio(Dy), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101) if clipe is None else clipe[i].astype(np.float32) / 255
        if "agua" in P and clipe is None: a, m_ = P["agua"](t, *P["ondas"](t), dp); q = P["agua"].q; F[q] = F[q] * (1 - m_) + a * m_
        if clipe is not None and nb: F = F * (1 - pena[..., None]) + foto * pena[..., None]
        so = 1 + .07 * L["luz"] * (olha(sombra, gx * .07 - v * 3.5 * t, gy * .12) * (1 - ceu)) if clipe is None else np.ones_like(Dx); G = cheio(so * (1 + Lz))[..., None]; sb = cheio(so.astype(np.float32))
        if clipe is None:
            if "mar" in P: ca = P["mar"](t); F = F * (1 + cheio((ca * suave(.10, .45, p2) * .085).astype(np.float32))[..., None] * L["submerso"])
            F = F * G
            if "nevoa" in P: a = cheio(P["nevoa"](t))[..., None]; F = F * (1 - a) + nev * a
            ve = cheio(P["veu"](t)) if "veu" in P else None; cor = np.array([.93, .95, .98], np.float32) * max(.55, float(tom.mean())) if L["neve"] else tom * .9
            if ve is not None: F = F * (1 - ve[..., None]) + cor * ve[..., None]
            for b in B:
                q = np.s_[b.y0:b.y1, b.x0:b.x1]; f, a = b(t); f = f * sb[q][..., None]
                if par: M = np.float32([[1, 0, par * (b.perto - .5) * 18], [0, 1, 0]]); f, a = [cv2.warpAffine(z, M, (z.shape[1], z.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for z in (f, a)]; a = np.clip(a, 0, 1)
                if "mar" in P: f = f * (1 + .05 * cheio(ca)[q][..., None] * L["submerso"])
                if ve is not None: z = (ve[q] * suave(.20, 0, (b.y.max() - 60 - b.y) / b.alt))[..., None]; f = f * (1 - z) + cor * z
                F[q] = F[q] * (1 - a[..., None]) + f * a[..., None]
            if "flocos" in P: a = P["flocos"](t, perto)[..., None] * (.75 if L["neve"] else .35); F = F * (1 - a) + (cor if L["neve"] else tom) * a
        S[i] = np.clip(F * 255 + .5, 0, 255).astype(np.uint8)
    seg = time.time() - t1; d = {k: os.path.join(pasta, k) for k in ("clipes", "folhas")}
    for k in d.values(): os.makedirs(k, exist_ok=True)
    nome = l["nome"] + ("__misto" if clipe is not None else "__planob"); t1 = time.time(); grava_mp4(S, FPS, f"{d['clipes']}/{nome}.mp4"); med, dif = mede(S); folhas(S, dif, f"{d['folhas']}/{nome}", L.get("recortes"))
    f_ = [np.repeat(S[:, max(0, int(y * H) - 150):max(0, int(y * H) - 150) + 300, int(x * W)].transpose(1, 0, 2), 3, 1) for x, y in L.get("recortes") or [[.5, .3], [.5, .7]]]; al = min(q.shape[0] for q in f_); cv2.imwrite(f"{d['folhas']}/{nome}_fatias.jpg", np.hstack([np.hstack([q[:al], np.zeros((al, 6, 3), np.uint8)]) for q in f_])[:, :, ::-1])
    r = {"nome": nome, "quadros": n, "s_quadros": round(seg, 1), "s_gravar": round(time.time() - t1, 1), **med}; diz("FEITO", json.dumps(r)); return r


def main():
    p = argparse.ArgumentParser(); p.add_argument("lista"); p.add_argument("--saida", default="saida_b"); p.add_argument("--so-mascaras", action="store_true"); p.add_argument("--parte", default="0/1"); a = p.parse_args()
    i, k = map(int, a.parte.split("/")); lista = json.load(open(a.lista))[i::k]; os.makedirs(a.saida, exist_ok=True); falta = [l for l in lista if not os.path.exists(f"{a.saida}/mascaras/{l['nome']}.npz")]
    t = time.time(); o = Olhos() if falta else None; diz(f"modelos prontos em {time.time() - t:.0f} s"); R = []; ruim = 0
    for l in lista:
        try:
            t = time.time(); r = ver({**PADRAO, **l}, o, a.saida) and {} if a.so_mascaras else faz(l, o, a.saida); r["s_total"] = round(time.time() - t, 1); R.append(r)
        except Exception: ruim += 1; diz("ERRO", l["nome"]); traceback.print_exc()
    json.dump(R, open(f"{a.saida}/registro_{i}.json", "w"), indent=1); diz(f"RESUMO {len(R)} feitos, {ruim} com erro"); sys.exit(1 if ruim else 0)


if __name__ == "__main__": main()
