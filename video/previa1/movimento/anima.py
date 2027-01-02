#!/usr/bin/env python3
# anima.py: imagem parada -> plano com movimento pequeno e camera parada (1920x1080, 30 quadros por segundo).
# Feito para uma maquina nova do Google Colab. Um modelo por vez, carregado uma vez so, clipes em fila.
#
#   python3 -u anima.py lista.json --modelos ltx,wan --minutos 38
#
# lista.json: [{"nome","imagem"(arquivo ou endereco),"pedido","segundos","semente","recortes":[[x,y],...],"extra":bool,"modelos":[...]}]
# saida/: clipes/NOME__MODELO.mp4, folhas/, registro.jsonl. Quem ja esta no registro com o mesmo pedido nao e refeito.
#
# ltx = LTX-2.5 destilado (22B), 8+3 passos, 1920x1088 nativo a 30 q/s. Licenca comunitaria LTX-2.x (livre abaixo de US$ 10 mi/ano;
#       obriga a dizer que foi gerado por maquina).
# wan = Wan 2.2 I2V A14B destilado em 4 passos (lightx2v), 1280x720 a 16 q/s, dobrado para 30 q/s com RIFE 4.26. Apache 2.0 / MIT.
import argparse, concurrent.futures as cf, gc, hashlib, json, math, os, shutil, subprocess, sys, threading, time, traceback, urllib.request, zipfile

T0 = time.time()
VERSOES = ["diffusers==0.44.0", "transformers==5.27.1", "accelerate==1.16.0", "huggingface_hub==2.9.0", "hf_xet==1.8.2",
           "safetensors==0.8.0", "ftfy==6.3.1", "av==19.2.0", "sentencepiece==0.2.3"]
LTX = ("unsloth/LTX-2.5-FP8", "9001a61f9b788e21ae7e7e2eca2ea2ee66041570",
       ["model_index.json", "LICENSE", "NOTICE", "scheduler/*", "tokenizer/*", "text_encoder/*", "connectors/*", "transformer/*", "vae/*",
        "audio_vae/*", "latent_upsampler/*"])
WAN = ("Wan-AI/Wan2.2-I2V-A14B-Diffusers", "596658fd9ca6b7b71d5057529bbf319ecbc61d74",
       ["model_index.json", "scheduler/*", "tokenizer/*", "text_encoder/*", "vae/*", "transformer/config.json", "transformer_2/config.json"])
WAN4 = ("lightx2v/Wan2.2-Distill-Models", "52699089e1dac804cbedd2400d0d2aea969577de")
WAN4_PESOS = {"720p": ("wan2.2_i2v_A14b_high_noise_lightx2v_4step_720p_260412.safetensors", "wan2.2_i2v_A14b_low_noise_lightx2v_4step_720p_260412.safetensors"),
              "leve": ("wan2.2_i2v_A14b_high_noise_lightx2v_4step_1030.safetensors", "wan2.2_i2v_A14b_low_noise_lightx2v_4step.safetensors")}
RIFE_COD = "https://raw.githubusercontent.com/HolyWu/vs-rife/3488617283db7c428a83ba4a19382285da698b6a/vsrife/"
RIFE_PESO = "https://github.com/HolyWu/vs-rife/releases/download/model/flownet_v4.26.pkl"
CU_HORA = {"RTX PRO 6000": 9.4, "A100-SXM4-80GB": 7.5, "A100-SXM4-40GB": 5.4, "L4": 1.9, "T4": 1.3}


def diz(*a):
    print(f"[{time.time() - T0:6.0f}s]", *a, flush=True)


def instala():
    t = time.time()
    r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check"] + VERSOES, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-2500:]); raise SystemExit("ERRO na instalacao")
    diz(f"instalado em {time.time() - t:.0f} s")


def baixa(repo, rev, arquivos):
    from huggingface_hub import snapshot_download
    for k in range(5):
        try:
            t = time.time(); d = snapshot_download(repo, revision=rev, allow_patterns=arquivos, max_workers=16)
            n = sum(os.path.getsize(os.path.join(p, f)) for p, _, fs in os.walk(d) for f in fs)
            diz(f"baixado {repo} ({n / 1e9:.1f} GB) em {time.time() - t:.0f} s"); return d
        except Exception as e:
            diz("BAIXA DE NOVO", repo, type(e).__name__, str(e)[:300]); time.sleep(8 * (k + 1))
    raise RuntimeError(f"nao baixou {repo}")


def cobre(im, w, h):  # enche o quadro sem deformar
    from PIL import Image
    s = max(w / im.width, h / im.height); nw, nh = max(w, round(im.width * s)), max(h, round(im.height * s))
    im = im.resize((nw, nh), Image.LANCZOS); x, y = (nw - w) // 2, (nh - h) // 2
    return im.crop((x, y, x + w, y + h))


# ---------------------------------------------------------------- saida: mp4, folhas e medidas
def grava_mp4(fr, fps, destino):
    n, h, w, _ = fr.shape; tmp = destino + ".parte.mp4"
    vf = "scale=1920:1080:flags=lanczos:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p"
    c = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-vf", vf,
         "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-r", str(fps), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-movflags", "+faststart", tmp]
    p = subprocess.Popen(c, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for f in fr: p.stdin.write(f.tobytes())
        p.stdin.close()
    except BrokenPipeError: pass
    e = p.stderr.read().decode(); p.wait()
    if p.returncode: raise RuntimeError("ffmpeg: " + e[-400:])
    os.replace(tmp, destino)


def mede(fr):  # numeros que ajudam a achar defeito: luz que pisca, pulo, quadro parado, camera que anda
    import cv2, numpy as np
    p = [cv2.cvtColor(cv2.resize(f, (640, 360), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY) for f in fr]; n = len(p)
    luz = np.array([x.mean() for x in p]); dif = np.array([np.abs(p[i + 1].astype(np.int16) - p[i]).mean() for i in range(n - 1)])
    m = {"luz_pulo": round(float(np.abs(np.diff(luz)).max()), 2), "luz_anda": round(float(luz.max() - luz.min()), 2),
         "mov_medio": round(float(dif.mean()), 2), "mov_pico_sobre_mediana": round(float(dif.max() / max(1e-3, np.median(dif))), 2),
         "quadros_parados": int((dif < 0.02).sum())}
    a = cv2.goodFeaturesToTrack(p[0], 700, 0.01, 6); ini = a; x = p[0]
    try:
        for i in range(4, n, 4):
            b, ok, _ = cv2.calcOpticalFlowPyrLK(x, p[i], a, None, winSize=(21, 21), maxLevel=3); ok = ok.ravel() == 1
            a, ini, x = b[ok].reshape(-1, 1, 2), ini[ok], p[i]
        M, dentro = cv2.estimateAffinePartial2D(ini, a, method=cv2.RANSAC, ransacReprojThreshold=1.5)
        c = M @ np.array([320, 180, 1.0]) - np.array([320, 180]); z = math.hypot(M[0, 0], M[1, 0])
        m.update(camera_px=round(float(np.hypot(*c)) * 3, 1), camera_zoom_pct=round((z - 1) * 100, 2), pontos_fixos_pct=round(100 * float(dentro.mean())))
    except Exception: m["camera_px"] = None
    return m, dif


def folhas(fr, dif, base, recortes):
    import cv2, numpy as np
    def junta(qs, col, nome):
        h, w = qs[0].shape[:2]; lin = math.ceil(len(qs) / col); T = np.zeros((lin * (h + 4), col * (w + 4), 3), np.uint8)
        for k, q in enumerate(qs): T[(k // col) * (h + 4):(k // col) * (h + 4) + h, (k % col) * (w + 4):(k % col) * (w + 4) + w] = q
        cv2.imwrite(nome, T[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    peq = lambda f: cv2.resize(f, (480, 270), interpolation=cv2.INTER_AREA)
    n = len(fr); junta([peq(fr[round(i * (n - 1) / 7)]) for i in range(8)], 4, base + "_tempo.jpg")
    s = np.convolve(dif, np.ones(11), "valid") if len(dif) >= 11 else dif; a = int(min(max(0, s.argmax()), max(0, n - 12)))  # o trecho que mais mexe
    junta([peq(f) for f in fr[a:a + 12]], 4, base + "_12.jpg")
    for k, (rx, ry) in enumerate(recortes or []):
        h, w = fr.shape[1:3]; x, y = int(min(max(0, rx * w - 200), w - 400)), int(min(max(0, ry * h - 150), h - 300))
        junta([f[y:y + 300, x:x + 400] for f in fr[a:a + 12]], 4, f"{base}_rec{k + 1}.jpg")
    return a


# ---------------------------------------------------------------- modelos
class Pronto:  # cria, no lugar do conector de texto, uma peca que devolve o texto ja codificado
    @staticmethod
    def novo(D, dtype):
        import torch
        class P(torch.nn.Module):
            atual = None
            device = property(lambda s: torch.device(D)); dtype = property(lambda s: _dt)
            def forward(s, *a, **k): return tuple(s.atual)
        _dt = dtype; return P()


def agendador_4():  # receita do lightx2v: passos 1000, 750, 500, 250 com desvio 5, Euler direto
    import torch
    from diffusers import FlowMatchEulerDiscreteScheduler
    class Passos4(FlowMatchEulerDiscreteScheduler):
        def set_timesteps(self, num_inference_steps=None, device=None, **k):
            s = torch.tensor([1.0, 0.75, 0.5, 0.25]); s = 5 * s / (1 + 4 * s)
            self.num_inference_steps = 4; self.timesteps = (s * 1000).to(device); self.sigmas = torch.cat([s, torch.zeros(1)]); self._i = 0
        def step(self, v, t, x, return_dict=False, **k):
            y = x.float() + float(self.sigmas[self._i + 1] - self.sigmas[self._i]) * v.float(); self._i += 1
            return (y.to(x.dtype),)
    return Passos4()


def agendador_ancestral():  # o que o repositorio oficial do LTX usa a partir da versao 2.5 (eta 1)
    import torch
    from diffusers import FlowMatchEulerDiscreteScheduler
    class Ancestral(FlowMatchEulerDiscreteScheduler):
        def step(self, v, t, x, return_dict=False, **k):
            if self.step_index is None: self._init_step_index(t)
            s, n = float(self.sigmas[self.step_index]), float(self.sigmas[self.step_index + 1]); X = x.float(); x0 = X - s * v.float(); y = x0
            if n > 1e-8:
                d = n * n / s; y = (d / s) * X + (1 - d / s) * x0; r = (1 - n) / (1 - d)
                y = r * y + torch.randn_like(y) * math.sqrt(max(0.0, n * n - d * d * r * r))
            self._step_index += 1
            return (y.to(x.dtype),)
    return Ancestral


class Ltx:
    nome, fps = "ltx", 30
    def __init__(s, a): s.a = a; s.W, s.H = 1920, 1088; s.textos = {}; s.blocos = (512, 512, None, 448, 448)
    def baixa(s): s.d = baixa(*LTX)
    def codifica(s, itens):
        import torch
        from diffusers import LTX2ImageToVideoPipeline
        vazio = dict.fromkeys(["transformer", "vae", "audio_vae", "vocoder", "processor", "prompt_enhancer", "duration_head"])
        p = LTX2ImageToVideoPipeline.from_pretrained(s.d, torch_dtype=torch.bfloat16, **vazio).to(D)
        s._textos(p, itens)
    def _textos(s, p, itens):
        import torch
        with torch.no_grad():
            for i in itens:
                e, m, _, _ = p.encode_prompt(prompt=i["pedido"], do_classifier_free_guidance=False, max_sequence_length=1024, device=D)
                s.textos[i["nome"]] = [o.cpu() for o in p.connectors(e, m, padding_side="left")]
    def carrega(s, bloco):
        import torch
        from diffusers import LTX2ImageToVideoPipeline
        from diffusers.pipelines.ltx2.latent_upsampler import LTX2LatentUpsamplerModel
        vazio = dict.fromkeys(["text_encoder", "tokenizer", "connectors", "vocoder", "processor", "prompt_enhancer", "duration_head"])
        p = LTX2ImageToVideoPipeline.from_pretrained(s.d, torch_dtype=torch.bfloat16, **vazio)
        s._monta(p, LTX2LatentUpsamplerModel.from_pretrained(s.d, subfolder="latent_upsampler", torch_dtype=torch.bfloat16), bloco)
    def _monta(s, p, sobe, bloco):
        import torch
        from diffusers import LTX2LatentUpsamplePipeline
        if bloco:
            p.transformer.enable_group_offload(onload_device=torch.device(D), offload_device=torch.device("cpu"), offload_type="block_level",
                                               num_blocks_per_group=1, use_stream=True, low_cpu_mem_usage=True)
            p.vae.to(D); p.audio_vae.to(D)
        else: p.to(D); s.blocos = (960, 960, None, 768, 768)
        p.connectors = Pronto.novo(D, p.vae.dtype); p.set_progress_bar_config(disable=True)
        s.p = p; s.sobe = LTX2LatentUpsamplePipeline(vae=p.vae, latent_upsampler=sobe.to(D)); s.sobe.set_progress_bar_config(disable=True)
        s.euler = p.scheduler; s.anc = agendador_ancestral().from_config(p.scheduler.config)
    def gera(s, i):
        import numpy as np, torch
        from PIL import Image
        from diffusers.pipelines.ltx2.utils import DISTILLED_SIGMA_VALUES as S1, STAGE_2_DISTILLED_SIGMA_VALUES as S2, apply_image_conditioning_crf
        W, H, p = s.W, s.H, s.p; n = 8 * max(1, round(i["segundos"] * s.fps / 8)) + 1
        p.vae.use_tiling = False; p.scheduler = s.anc if i.get("agendador", s.a.ltx_agendador) == "ancestral" else s.euler
        im = cobre(i["im"], W, H); p.connectors.atual = s.textos[i["nome"]]; g = torch.Generator(D).manual_seed(i["semente"]); torch.manual_seed(i["semente"] + 10000)
        c = dict(image=im, prompt_embeds=torch.zeros(1, 1, 8, dtype=p.vae.dtype, device=D), prompt_attention_mask=torch.ones(1, 1, dtype=torch.long, device=D),
                 num_frames=n, frame_rate=float(s.fps), guidance_scale=1.0, audio_guidance_scale=1.0, stg_scale=0.0, audio_stg_scale=0.0, modality_scale=1.0,
                 audio_modality_scale=1.0, generator=g, image_crf=18, output_type="latent", return_dict=False, motion_speed=float(i.get("ritmo", 1.0)))
        lat, som = p(height=H // 2, width=W // 2, sigmas=list(S1), **c)
        alto = s.sobe(latents=lat, output_type="latent", return_dict=False)[0]
        with torch.no_grad():  # a 2a etapa parte da foto em tamanho cheio, como no programa oficial (senao o 1o quadro fica macio)
            p.vae.use_tiling = False; x = p.video_processor.preprocess(Image.fromarray(apply_image_conditioning_crf(np.array(im), 18)), height=H, width=W).to(D, p.vae.dtype)
            alto[:, :, :1] = p.vae.encode(x.unsqueeze(2)).latent_dist.mode().to(alto)
        lat, _ = p(sigmas=list(S2), latents=alto, audio_latents=som, noise_scale=S2[0], **c)
        p.vae.enable_tiling(*s.blocos); lat = lat.to(D, p.vae.dtype)
        with torch.no_grad(): v = p.vae.decode(lat, None, return_dict=False)[0][0]
        v = ((v.float() + 1) * 127.5).round_().clamp_(0, 255).to(torch.uint8).permute(1, 2, 3, 0).cpu().numpy(); y = (v.shape[1] - v.shape[1] * 1080 // 1088) // 2
        return v[:, y:v.shape[1] - y] if y else v


class Wan:
    nome, fps = "wan", 30
    def __init__(s, a): s.a = a; s.W, s.H, s.N = 1280, 720, 81; s.textos = {}
    def baixa(s):
        s.pesos = [os.path.join(baixa(*WAN4, list(WAN4_PESOS[s.a.wan_peso])), f) for f in WAN4_PESOS[s.a.wan_peso]]; s.d = baixa(*WAN); baixa_rife()
    def codifica(s, itens):
        import torch
        from diffusers import WanImageToVideoPipeline
        p = WanImageToVideoPipeline.from_pretrained(s.d, torch_dtype=torch.bfloat16, transformer=None, transformer_2=None, vae=None).to(D); s._textos(p, itens)
    def _textos(s, p, itens):
        import torch
        with torch.no_grad():
            for i in itens: s.textos[i["nome"]] = p.encode_prompt(prompt=i["pedido"], do_classifier_free_guidance=False, max_sequence_length=512, device=D)[0].cpu()
    def carrega(s, bloco):
        import torch
        from diffusers import AutoencoderKLWan, WanImageToVideoPipeline, WanTransformer3DModel
        t = []
        for f, sub in zip(s.pesos, ("transformer", "transformer_2")):
            m = WanTransformer3DModel.from_single_file(f, config=s.d, subfolder=sub, torch_dtype=torch.bfloat16); t.append(m if bloco else m.to(D)); diz("carregado", sub)
        v = AutoencoderKLWan.from_pretrained(s.d, subfolder="vae", torch_dtype=torch.float32)
        s._monta(WanImageToVideoPipeline(tokenizer=None, text_encoder=None, vae=v, scheduler=agendador_4(), transformer=t[0], transformer_2=t[1], boundary_ratio=0.9), bloco)
    def _monta(s, p, bloco):
        import torch
        if bloco:
            for m in (p.transformer, p.transformer_2):
                m.enable_group_offload(onload_device=torch.device(D), offload_device=torch.device("cpu"), offload_type="block_level", num_blocks_per_group=1,
                                       use_stream=True, low_cpu_mem_usage=True)
            p.vae.to(D); p.vae.enable_tiling()
        else: p.to(D)
        p.scheduler = agendador_4(); p.set_progress_bar_config(disable=True); s.p = p; s.rife = Rife()
    def gera(s, i):
        import torch
        g = torch.Generator(D).manual_seed(i["semente"])
        v = s.p(image=cobre(i["im"], s.W, s.H), prompt_embeds=s.textos[i["nome"]].to(D), height=s.H, width=s.W, num_frames=s.N, num_inference_steps=4,
                guidance_scale=1.0, guidance_scale_2=1.0, generator=g, output_type="pt", return_dict=False)[0][0].float()
        return s.rife.multiplica(v, 2 if i["segundos"] <= 6.5 else 3)  # 81 quadros a 16 viram 5,3 s (x2) ou 8 s em camera lenta (x3)


def baixa_rife():
    d = os.path.join(AQUI, "rife426"); os.makedirs(d, exist_ok=True); open(os.path.join(d, "__init__.py"), "a").close()
    for u in (RIFE_COD + "IFNet_HDv3_v4_26.py", RIFE_COD + "warplayer.py", RIFE_PESO):
        f = os.path.join(d, u.split("/")[-1])
        if not os.path.exists(f): urllib.request.urlretrieve(u, f + ".parte"); os.replace(f + ".parte", f)


class Rife:
    def __init__(s):
        import torch
        sys.path.insert(0, AQUI)
        from rife426.IFNet_HDv3_v4_26 import IFNet
        e = torch.load(os.path.join(AQUI, "rife426", "flownet_v4.26.pkl"), map_location="cpu", weights_only=True)
        s.n = IFNet(1, False); r = s.n.load_state_dict({k.replace("module.", ""): v for k, v in e.items()}, strict=False); s.n.eval().to(D)
        if r.missing_keys: raise RuntimeError(f"RIFE sem {r.missing_keys[:4]}")
    def multiplica(s, v, k):  # v: [F,3,H,W] de 0 a 1. Amostra sempre entre dois quadros (1/4 e 3/4) para a nitidez nao pulsar
        import numpy as np, torch, torch.nn.functional as F
        f, _, h, w = v.shape; ph, pw = math.ceil(h / 64) * 64, math.ceil(w / 64) * 64; sai = np.empty(((f - 1) * k, h, w, 3), np.uint8)
        gx = torch.linspace(-1, 1, pw, device=D).view(1, 1, 1, pw).expand(-1, -1, ph, -1); gy = torch.linspace(-1, 1, ph, device=D).view(1, 1, ph, 1).expand(-1, -1, -1, pw)
        grade = torch.cat([gx, gy], 1); div = torch.tensor([(pw - 1) / 2, (ph - 1) / 2], device=D)
        with torch.no_grad():
            a = F.pad(v[:1], (0, pw - w, 0, ph - h), mode="replicate"); fa = s.n.encode(a)
            for i in range(f - 1):
                b = F.pad(v[i + 1:i + 2], (0, pw - w, 0, ph - h), mode="replicate"); fb = s.n.encode(b)
                for j in range(k):
                    o = s.n(a, b, torch.full((1, 1, ph, pw), (j + 0.5) / k, device=D), div, grade, fa, fb)[0, :, :h, :w]
                    sai[i * k + j] = (o * 255).round().clamp(0, 255).to(torch.uint8).permute(1, 2, 0).cpu().numpy()
                a, fa = b, fb
        return sai


MODELOS = {"ltx": Ltx, "wan": Wan}


# ---------------------------------------------------------------- fila
class Placa(threading.Thread):  # mede o uso da placa de 2 em 2 segundos
    def __init__(s): super().__init__(daemon=True); s.u = []; s.pico = 0
    def run(s):
        while True:
            try:
                u, m = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split("\n")[0].split(",")
                s.u.append((time.time(), int(u))); s.pico = max(s.pico, int(m))
            except Exception: pass
            time.sleep(2)
    def media(s, t): x = [u for q, u in s.u if q >= t]; return round(sum(x) / len(x)) if x else None


def chave(i, mod):
    return hashlib.sha1(json.dumps([i["sha"], i["pedido"], i["segundos"], i["semente"], i.get("agendador"), i.get("ritmo"), mod]).encode()).hexdigest()[:16]


def main():
    global D, AQUI
    ap = argparse.ArgumentParser(); ap.add_argument("lista"); ap.add_argument("--modelos", default="ltx,wan"); ap.add_argument("--saida", default="saida")
    ap.add_argument("--minutos", type=float, default=40); ap.add_argument("--lote", type=int, default=6); ap.add_argument("--wan-peso", default="720p", choices=list(WAN4_PESOS))
    ap.add_argument("--ltx-agendador", default="euler", choices=["euler", "ancestral"]); ap.add_argument("--pular", default=""); ap.add_argument("--sem-instalar", action="store_true")
    a = ap.parse_args(); AQUI = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("HF_XET_HIGH_PERFORMANCE", "1"); os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
    if not a.sem_instalar: instala()
    import torch
    from PIL import Image
    D = "cuda" if torch.cuda.is_available() else "cpu"; gb = torch.cuda.get_device_properties(0).total_memory / 1e9 if D == "cuda" else 0
    placa = torch.cuda.get_device_name(0) if D == "cuda" else "sem placa"; ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
    torch.backends.cuda.matmul.allow_tf32 = True; diz(f"PLACA {placa} {gb:.0f} GB | RAM {ram:.0f} GB | torch {torch.__version__} | disco livre {shutil.disk_usage('.').free / 1e9:.0f} GB")
    S = a.saida
    for p in ("clipes", "folhas", "lotes"): os.makedirs(f"{S}/{p}", exist_ok=True)
    itens = json.load(open(a.lista)); base = os.path.dirname(os.path.abspath(a.lista))
    def abre(i):
        u = i["imagem"]; f = u if os.path.isabs(u) else os.path.join(base, u)
        if u.startswith("http"):
            f = f"{S}/img_{i['nome']}" + os.path.splitext(u)[1]
            for k in range(4):
                try: urllib.request.urlretrieve(u, f); break
                except Exception as e: diz("imagem de novo", i["nome"], e); time.sleep(3 * (k + 1))
        i["sha"] = hashlib.sha1(open(f, "rb").read()).hexdigest()[:12]; i["im"] = Image.open(f).convert("RGB"); i.setdefault("segundos", 5); i.setdefault("semente", 7); return i
    with cf.ThreadPoolExecutor(8) as ex: itens = list(ex.map(abre, itens))
    itens.sort(key=lambda i: bool(i.get("extra")))  # os extras por ultimo
    reg = f"{S}/registro.jsonl"; feito = {json.loads(l)["chave"] for l in open(reg)} if os.path.exists(reg) else set()
    if a.pular and os.path.exists(a.pular): feito |= set(open(a.pular).read().split())
    nomes = [m for m in a.modelos.split(",") if m]; mods = {m: MODELOS[m](a) for m in nomes}; rede = cf.ThreadPoolExecutor(1); disco = cf.ThreadPoolExecutor(3); trava = threading.Lock(); vaga = threading.Semaphore(4)
    livre = shutil.disk_usage(S).free / 1e9
    if D == "cuda" and "wan" in nomes and livre < (215 if "ltx" in nomes else 140): a.wan_peso = "leve"; diz(f"disco com {livre:.0f} GB: Wan com os pesos menores")
    desce = {m: rede.submit(mods[m].baixa) for m in nomes}  # o 2o modelo desce enquanto o 1o trabalha
    mon = Placa(); mon.start(); prontos = []; estado = {"lote": 0}; resumo = {}
    def guarda(i, m, fr, t, mem, ch):
        try:
            id_ = f"{i['nome']}__{m.nome}"; t1 = time.time(); med, dif = mede(fr); ini = folhas(fr, dif, f"{S}/folhas/{id_}", i.get("recortes")); grava_mp4(fr, m.fps, f"{S}/clipes/{id_}.mp4")
            r = dict(chave=ch, nome=i["nome"], modelo=m.nome, segundos_de_placa=round(t, 1), segundos_de_video=round(len(fr) / m.fps, 2), quadros=len(fr), memoria_gb=mem, placa=placa,
                     semente=i["semente"], agendador=i.get("agendador"), inicio_folha=ini, gravar_s=round(time.time() - t1, 1), mb=round(os.path.getsize(f"{S}/clipes/{id_}.mp4") / 1e6, 1), **med)
            with trava: open(reg, "a").write(json.dumps(r) + "\n"); prontos.append(id_)
            diz("MEDIDA", id_, json.dumps({k: v for k, v in r.items() if k not in ("chave", "nome", "modelo", "placa")}))
        except Exception as e: diz("ERRO ao gravar", i["nome"], m.nome, type(e).__name__, str(e)[:300])
        finally: vaga.release()
    def empacota(tudo=False):
        with trava:
            if not prontos or (len(prontos) < a.lote and not tudo): return
            ids = prontos[:]; prontos.clear(); estado["lote"] += 1; z = f"{S}/lotes/lote_{estado['lote']:02d}.zip"
        with zipfile.ZipFile(z + ".parte", "w", zipfile.ZIP_STORED) as Z:
            for d in ids:
                Z.write(f"{S}/clipes/{d}.mp4", f"clipes/{d}.mp4")
                for f in sorted(os.listdir(f"{S}/folhas")):
                    if f.startswith(d + "_") and f[len(d):].split(".")[0] in ("_tempo", "_12", "_rec1", "_rec2", "_rec3", "_rec4"): Z.write(f"{S}/folhas/{f}", f"folhas/{f}")
            Z.write(reg, "registro.jsonl")
        os.replace(z + ".parte", z); print(f"LOTE lote_{estado['lote']:02d}.zip {len(ids)} clipes {os.path.getsize(z) / 1e6:.0f} MB", flush=True)
    fim = T0 + a.minutos * 60
    for nm in nomes:
        m = mods[nm]; fila = [i for i in itens if nm in i.get("modelos", nomes) and chave(i, nm) not in feito]
        if not fila: diz(nm, "nada a fazer"); continue
        try:
            desce[nm].result(); bloco = D == "cuda" and gb < 70
            if nm == "wan" and bloco and ram < 75: diz("ERRO wan precisa de 75 GB de RAM nesta placa; pulado"); continue
            t = time.time(); m.codifica(fila); limpa(); diz(nm, f"{len(fila)} pedidos codificados em {time.time() - t:.0f} s"); t = time.time(); m.carrega(bloco); limpa()
            if D == "cuda" and livre < 230: shutil.rmtree(os.path.dirname(os.path.dirname(m.d)), ignore_errors=True)  # ja esta na memoria
            diz(nm, f"carregado em {time.time() - t:.0f} s, modo {'por blocos' if bloco else 'tudo na placa'}, {mem_gb():.0f} GB na placa")
        except Exception: diz("ERRO ao preparar", nm); traceback.print_exc(); continue
        ts = []; ini = time.time()
        for i in fila:
            if time.time() + (max(ts) * 1.15 if ts else 90) > fim: diz("PAROU POR TEMPO antes de", i["nome"], nm); break
            vaga.acquire(); t = time.time(); fr = None
            for tenta in (1, 2):
                try:
                    if D == "cuda": torch.cuda.reset_peak_memory_stats()
                    fr = m.gera(i); break
                except torch.cuda.OutOfMemoryError: diz("sem memoria em", i["nome"], "-> blocos menores"); m.blocos = (512, 512, None, 448, 448); m.p.vae.enable_tiling(); limpa()
                except Exception: diz("ERRO", i["nome"], nm); traceback.print_exc(); break
            if fr is None: vaga.release(); continue
            dt = time.time() - t; ts.append(dt); mem = round(torch.cuda.max_memory_allocated() / 1e9, 1) if D == "cuda" else 0
            diz("SEGUNDOS", i["nome"], nm, f"{dt:.1f} s para {len(fr) / m.fps:.1f} s de video, pico {mem} GB"); disco.submit(guarda, i, m, fr, dt, mem, chave(i, nm)); del fr; empacota()
        if ts:
            uso = mon.media(ini); q = ts[1:] or ts; md = sum(q) / len(q); cu = next((v for k, v in CU_HORA.items() if k in placa), None)
            resumo[nm] = dict(clipes=len(ts), media_s=round(md, 1), uso_da_placa_pct=uso); diz("MEMORIA pico", mon.pico, "MB")
            diz("PREVISAO", nm, f"170 clipes: {170 * md / 60:.0f} min", f"= {170 * md / 3600 * cu:.0f} unidades" if cu else "", f"| uso medio da placa {uso}%")
        m.__dict__.pop("p", None); m.__dict__.pop("sobe", None); m.__dict__.pop("rife", None); m.textos = {}; limpa()
    disco.shutdown(wait=True); empacota(True); json.dump(resumo, open(f"{S}/resumo.json", "w")); diz("RESUMO", json.dumps(resumo)); print("ACABOU", flush=True)


def limpa():
    import torch
    gc.collect()
    if torch.cuda.is_available(): torch.cuda.empty_cache()


def mem_gb():
    import torch
    return torch.cuda.memory_allocated() / 1e9 if torch.cuda.is_available() else 0


if __name__ == "__main__": main()
