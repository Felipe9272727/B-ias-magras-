# IA que ECONOMIZA render. A: 540 linhas -> 1080 (FlashVSR v1.1, SPAN, Real-ESRGAN compacta). B: joga fora um quadro sim, um nao, e recria com RIFE 4.26.
# uso: leve.py TESTES(flash,span,compacta,rife,rifec) [--clipes p4,chao,praia,mundo] [--quadros N] [--caixa x,y,w,h no 540] [--saida D --minutos N --pular f]
import argparse, hashlib, json, os, subprocess, sys, time, traceback, urllib.request, zipfile
T0 = time.time(); AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
def diz(*a): print(f"[{time.time() - T0:6.0f}s]", *a, flush=True)
COD = "https://codeload.github.com/lihaoyun6/FlashVSR_plus/tar.gz/a8031d271d3f4b238306f423cbd46c0da417bee8"; PESOS = ("JunhaoZhuang/FlashVSR-v1.1", "2aa7e1f3ab50e743537d1eca243fb0bff442b336")
REDES = {"span": "https://github.com/OpenModelDB/model-hub/releases/download/span/2x-spanx2_ch48.safetensors", "compacta": "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth"}


def le(f, n=None):
    import cv2, numpy as np
    c = cv2.VideoCapture(f); v = []
    while n is None or len(v) < n:
        ok, q = c.read()
        if not ok: break
        v.append(q[:, :, ::-1].copy())
    return np.stack(v)


def grava(v, f, crf):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{v.shape[2]}x{v.shape[1]}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "fast", "-crf", str(crf), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", f], stdin=subprocess.PIPE)
    [p.stdin.write(q.tobytes()) for q in v]; p.stdin.close(); assert p.wait() == 0


def baixa(u, f):
    for k in range(4):
        if os.path.exists(f): break
        try: urllib.request.urlretrieve(u, f + ".parte"); os.replace(f + ".parte", f)
        except Exception as e: diz("BAIXA DE NOVO", u[-40:], e); time.sleep(5)
    return f


# ---------------------------------------------------------------- FlashVSR
def denso(q, k, v, mask_id=None, is_causal=False, tensor_layout="HND"):  # a mesma atencao por blocos, sem o nucleo de placa: serve no ensaio e de reserva
    import torch, torch.nn.functional as F
    m = mask_id.bool(); o = []
    for i in range(0, q.shape[2], 2048):
        b = q[:, :, i:i + 2048]; x = m[:, :, i // 128:(i + b.shape[2] + 127) // 128].repeat_interleave(128, 2)[:, :, :b.shape[2]].repeat_interleave(64, 3)[..., :k.shape[2]]; o.append(torch.nan_to_num(F.scaled_dot_product_attention(b, k, v, attn_mask=x)))
    return torch.cat(o, 2)


class Flash:
    def __init__(s, D):
        import tarfile, io, torch
        from huggingface_hub import snapshot_download
        s.D = D; s.t = torch.float16 if D == "cuda" else torch.float32; p = os.path.join(AQUI, "flash_cod"); t = time.time()
        if not os.path.isdir(p): b = urllib.request.urlopen(COD, timeout=120).read(); os.makedirs(p); tarfile.open(fileobj=io.BytesIO(b)).extractall(p, filter="data")
        raiz = os.path.join(p, os.listdir(p)[0]); sys.path.insert(0, raiz); w = snapshot_download(PESOS[0], revision=PESOS[1], allow_patterns=["diffusion_pytorch_model_streaming_dmd.safetensors", "LQ_proj_in.ckpt", "TCDecoder.ckpt"]); diz(f"FlashVSR baixado em {time.time() - t:.0f} s"); t = time.time()
        from src import ModelManager, FlashVSRTinyPipeline
        from src.models import wan_video_dit as W
        from src.models.TCDecoder import build_tcdecoder
        from src.models.utils import Causal_LQ4x_Proj
        if D == "cpu": W.sparse_sageattn = denso
        else:  # o nucleo rapido da conta certa nesta placa?
            try:
                a = [torch.randn(1, 12, n, 128, device=D, dtype=s.t) for n in (2048, 4096, 4096)]; m = torch.rand(1, 12, 16, 64, device=D) > .5; x, y = W.sparse_sageattn(*a, mask_id=m.to(torch.int8)).float(), denso(*a, mask_id=m).float(); c = float(torch.corrcoef(torch.stack([x.flatten(), y.flatten()]))[0, 1]); diz(f"nucleo rapido confere com a conta cheia: {c:.3f}"); assert c > .9
            except Exception as e: diz("NUCLEO RAPIDO FALHOU, vai a conta cheia:", type(e).__name__, str(e)[:200]); W.sparse_sageattn = denso
        mm = ModelManager(torch_dtype=s.t, device="cpu"); mm.load_models([f"{w}/diffusion_pytorch_model_streaming_dmd.safetensors"]); P = FlashVSRTinyPipeline.from_model_manager(mm, device=D); assert P.dit is not None, "modelo nao reconhecido"
        P.TCDecoder = build_tcdecoder(new_channels=[512, 256, 128, 128], device=D, dtype=s.t, new_latent_channels=16 + 768); r = P.TCDecoder.load_state_dict(torch.load(f"{w}/TCDecoder.ckpt", map_location="cpu", weights_only=True), strict=False); assert not r.missing_keys, r.missing_keys[:4]; P.TCDecoder.clean_mem()
        L = Causal_LQ4x_Proj(in_dim=3, out_dim=1536, layer_num=1); L.load_state_dict(torch.load(f"{w}/LQ_proj_in.ckpt", map_location="cpu", weights_only=True), strict=True); P.dit.LQ_proj_in = L.to(D, dtype=s.t)
        P.to(D, dtype=s.t); P.enable_vram_management(num_persistent_param_in_dit=None); P.init_cross_kv(prompt_path=f"{raiz}/models/posi_prompt.pth"); P.load_models_to_device(["dit"]); s.P = P; diz(f"FlashVSR carregado em {time.time() - t:.0f} s")
    def faixa(s, lr):  # lr: [N,h,w,3] com h e w multiplos de 64 -> [N,2h,2w,3] de 0 a 1
        import torch, torch.nn.functional as F
        N, h, w, _ = lr.shape; f = (N + 3) // 8 * 8 + 1; assert f - 4 == N, f"quadros tem que ser 8n+5: {N}"; H, W = 2 * h, 2 * w
        x = torch.cat([F.interpolate(torch.from_numpy(lr[min(k, N - 1)]).to(s.D).permute(2, 0, 1)[None].float() / 255, size=(H, W), mode="bicubic", align_corners=False).clamp(0, 1).mul(2).sub(1).to(s.t) for k in range(f)]).permute(1, 0, 2, 3)[None]
        y = s.P(prompt="", negative_prompt="", cfg_scale=1.0, num_inference_steps=1, seed=0, tiled=False, LQ_video=x, num_frames=f, height=H, width=W, is_full_block=False, if_buffer=True, topk_ratio=2.0 * 768 * 1280 / (H * W), kv_ratio=3.0, local_range=11, color_fix=False, unload_dit=False)
        assert bool(torch.isfinite(y).all()), "numero estourou"; y = y.float().add(1).div(2).clamp(0, 1).permute(1, 2, 3, 0).cpu().numpy(); assert y.shape == (N, H, W, 3), y.shape; return y
    def faz(s, lr):
        import cv2, numpy as np
        N, h, w, _ = lr.shape; ph = -h % 64; a = np.pad(lr, ((0, 0), (ph // 2, ph - ph // 2), (0, 0), (0, 0)), mode="reflect"); C = [(0, w)] if w <= 512 else [(0, 512), (w - 512, w)]; assert all((b - c) % 64 == 0 for c, b in C)
        S = np.zeros((N, 2 * (h + ph), 2 * w, 3), np.float32); Q = np.zeros((1, 1, 2 * w, 1), np.float32)
        for c, b in C:  # duas faixas com emenda larga e macia
            y = s.faixa(a[:, :, c:b]); r = np.ones(2 * (b - c), np.float32); e = 2 * (C[0][1] - C[-1][0]) if len(C) > 1 else 0
            if e and c == 0: r[-e:] = np.linspace(1, 0, e + 2)[1:-1]
            if e and c > 0: r[:e] = np.linspace(0, 1, e + 2)[1:-1]
            S[:, :, 2 * c:2 * b] += y * r[None, None, :, None]; Q[:, :, 2 * c:2 * b] += r[None, None, :, None]
        S = (S / Q)[:, ph // 2 * 2:ph // 2 * 2 + 2 * h]; o = []
        for k in range(N):  # a cor e a luz vem da entrada: so o detalhe fino e da IA
            q = cv2.resize(lr[k], (2 * w, 2 * h), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255; o.append(((S[k] + cv2.GaussianBlur(q - S[k], (0, 0), 8)).clip(0, 1) * 255).round().astype(np.uint8))
        return np.stack(o)


class Rede:  # quadro a quadro
    def __init__(s, D, n):
        import torch
        from spandrel import ModelLoader
        s.D = D; f = baixa(REDES[n], os.path.join(AQUI, REDES[n].split("/")[-1])); diz("PESO", n, hashlib.sha256(open(f, "rb").read()).hexdigest()[:16]); m = ModelLoader(device="cpu").load_from_file(f); m.eval().to(D); s.meio = D == "cuda" and m.supports_half
        if s.meio: m.half()
        s.m = m
    def faz(s, lr):
        import numpy as np, torch
        o = []
        with torch.no_grad():
            for q in lr:
                x = torch.from_numpy(q).to(s.D).permute(2, 0, 1)[None].float() / 255; y = s.m(x.half() if s.meio else x).float().clamp(0, 1)
                if y.shape[3] != 2 * q.shape[1]: y = torch.nn.functional.interpolate(y, size=(2 * q.shape[0], 2 * q.shape[1]), mode="area")
                o.append((y[0].permute(1, 2, 0) * 255).round().to(torch.uint8).cpu().numpy())
        return np.stack(o)


class Meio:  # quadro do meio; "rifec" leva a imagem com nucleo cubico, para a areia amolecer menos
    def __init__(s, D, n):
        import anima as A, torch
        A.D, A.AQUI = D, AQUI; A.baixa_rife(); s.D = D; s.r = A.Rife()
        if n == "rifec":
            g = torch.nn.functional.grid_sample
            def cub(input, grid, mode="bilinear", padding_mode="zeros", align_corners=None): return g(input, grid, mode="bicubic" if input.shape[1] == 3 else mode, padding_mode=padding_mode, align_corners=align_corners).clamp(0, 1) if input.shape[1] == 3 else g(input, grid, mode=mode, padding_mode=padding_mode, align_corners=align_corners)
            s.troca = (g, cub)
        else: s.troca = None
    def faz(s, v):
        import numpy as np, torch
        o = []
        if s.troca: torch.nn.functional.grid_sample = s.troca[1]
        try:
            for k in range(len(v) - 1): o.append(s.r.multiplica(torch.from_numpy(v[k:k + 2]).to(s.D).permute(0, 3, 1, 2).float() / 255, 1)[0])
        finally:
            if s.troca: torch.nn.functional.grid_sample = s.troca[0]
        return np.stack(o)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("testes"); ap.add_argument("--clipes", default="p4,chao,praia,mundo"); ap.add_argument("--quadros", type=int, default=0); ap.add_argument("--caixa", default=""); ap.add_argument("--saida", default="saida"); ap.add_argument("--minutos", type=float, default=40); ap.add_argument("--pular", default=""); ap.add_argument("--marca", default=""); ap.add_argument("--sem-instalar", action="store_true"); a = ap.parse_args()
    os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
    if not a.sem_instalar:
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "spandrel==0.4.1", "einops", "triton", "safetensors", "huggingface_hub", "opencv-python-headless"], capture_output=True, text=True)
        if r.returncode: print(r.stderr[-1500:])
    import cv2, gc, numpy as np, torch
    D = "cuda" if torch.cuda.is_available() else "cpu"; gpu = torch.cuda.get_device_name(0) if D == "cuda" else "sem placa"; diz("PLACA", gpu, "| torch", torch.__version__); S = a.saida; [os.makedirs(f"{S}/{x}", exist_ok=True) for x in ("leve", "lotes")]; reg = f"{S}/registro.jsonl"; feito = set(open(a.pular).read().split()) if a.pular and os.path.exists(a.pular) else set(); lote = 0
    for t in a.testes.split(","):
        M = None
        for c in a.clipes.split(","):
            amplia = t in ("flash", "span", "compacta"); nome = f"{c}__{t}{a.marca}"
            if (amplia and c == "mundo") or nome in feito: continue
            if time.time() - T0 > a.minutos * 60 - 240: diz("PAROU POR TEMPO antes de", nome); continue
            try:
                if M is None: M = Flash(D) if t == "flash" else Rede(D, t) if amplia else Meio(D, t)
                v = le(f"{AQUI}/entrada_leve/{c}.mp4"); n = min(a.quadros or 93, len(v))
                if amplia:
                    n = (n - 5) // 8 * 8 + 5; e = np.stack([cv2.resize(q, (960, 540), interpolation=cv2.INTER_AREA) for q in v[:n]])
                    if a.caixa: x, y, w, h = map(int, a.caixa.split(",")); e = e[:, y:y + h, x:x + w]
                else: n = (n - 1) // 2 * 2 + 1; e = v[:n:2]
                if D == "cuda": torch.cuda.reset_peak_memory_stats()
                i = time.time(); o = M.faz(e); D == "cuda" and torch.cuda.synchronize(); s = time.time() - i; mem = round(torch.cuda.max_memory_allocated() / 1e9, 1) if D == "cuda" else None
                if not amplia: z = v[:n].copy(); z[1::2] = o; o = z
                grava(o, f"{S}/leve/{nome}.mp4", 6 if not amplia else 8); pf = s / (n / 30); r = dict(chave=nome, clipe=c, teste=t, quadros=n, segundos=round(s, 1), por_segundo_de_filme=round(pf, 2), previa_156s_em_minutos=round(pf * 156 / 60, 1), por_quadro=round(s / (n if amplia else n // 2), 3), memoria_gb=mem, placa=gpu, tamanho=f"{o.shape[2]}x{o.shape[1]}", caixa=a.caixa or None); open(reg, "a").write(json.dumps(r) + "\n"); diz("MEDIDA", nome, json.dumps(r)); lote += 1; z = f"{S}/lotes/lote_{lote:02d}.zip"
                with zipfile.ZipFile(z + ".parte", "w") as Z: Z.write(f"{S}/leve/{nome}.mp4", f"leve/{nome}.mp4"); Z.write(reg, "registro.jsonl")
                os.replace(z + ".parte", z); print(f"LOTE lote_{lote:02d}.zip 1 clipes {os.path.getsize(z) / 1e6:.0f} MB", flush=True)
            except Exception as x: diz("ERRO em", nome, type(x).__name__, str(x)[:300]); traceback.print_exc()
            if D == "cuda": torch.cuda.empty_cache()
        M = None; gc.collect(); D == "cuda" and torch.cuda.empty_cache()
    diz("ACABOU")
if __name__ == "__main__": main()
