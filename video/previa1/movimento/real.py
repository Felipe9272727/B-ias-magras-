#!/usr/bin/env python3
# real.py: render 3D simples -> video realista com a mesma camera e o mesmo movimento (LTX destilada + LoRA 3DREAL da fal).
#   python3 -u real.py lista_real.json --saida saida --minutos 60
# modo 720  = uma etapa de 8 passos em 1280x704 com o 3D como guia
# modo 1080 = 8 passos em 960x544 com o guia + ampliacao x2 da propria LTX + 3 passos em 1920x1088 (sem LoRA nem guia; 1080r = com os dois)
import argparse, concurrent.futures as cf, hashlib, json, os, shutil, subprocess, sys, threading, time, traceback, zipfile
import anima as A
from anima import diz, limpa, mem_gb, cobre, Pronto

LORA = ("fal/LTX-2.3-3DREAL-LoRA", "ec65f04eb6cb0bac1bb66fe69a0b94aa8b30d979")
BASES = {"25": A.LTX, "23": ("diffusers/LTX-2.3-Distilled-Diffusers", "432e0d3c2d1769aaa4d295f9243f7062bf6b47ee",
         ["model_index.json", "scheduler/*", "tokenizer/*", "text_encoder/*", "connectors/*", "transformer/*", "vae/*", "audio_vae/*"])}
TAM = {"544": (960, 544), "720": (1280, 704), "1080": (1920, 1088), "1080r": (1920, 1088)}
FPS = 30
POUPA = False  # placa pequena e antiga (T4): baixa em duas partes, divide o modelo de texto e faz a conta em fp16
A.VERSOES += ["peft==0.22.0"]


def le_video(f, n):  # quadros RGB, respeitando a faixa de cor do arquivo
    import numpy as np
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().split(",")[:2])
    b = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, h, w, 3)


def grava(fr, destino, crf=14):
    n, h, w, _ = fr.shape; tmp = destino + ".parte.mp4"
    c = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
         "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", tmp]
    p = subprocess.run(c, input=fr.tobytes(), capture_output=True)
    if p.returncode: raise RuntimeError("ffmpeg: " + p.stderr.decode()[-400:])
    os.replace(tmp, destino)


def ancestral():  # passo ancestral (eta 1) que deixa quieto o que e guia ou primeiro quadro
    import math, torch
    from diffusers import FlowMatchEulerDiscreteScheduler
    class Anc(FlowMatchEulerDiscreteScheduler):
        def step(self, v, t, x, return_dict=False, **k):
            if self.step_index is None: self._init_step_index(t)
            s, n = float(self.sigmas[self.step_index]), float(self.sigmas[self.step_index + 1]); X = x.float(); x0 = X - s * v.float(); y = x0
            if n > 1e-8:
                d = n * n / s; y = (d / s) * X + (1 - d / s) * x0; r = (1 - n) / (1 - d); y = r * y + torch.randn_like(y) * math.sqrt(max(0.0, n * n - d * d * r * r))
                fixo = (v.abs() < 1e-3).all(-1, keepdim=True); y = torch.where(fixo, X, y)
            self._step_index += 1
            return (y.to(x.dtype),)
    return Anc


PREC = {"meio": True}
class Estourou(Exception): pass


def poupa(tr):  # a T4 nao faz bf16 de verdade: a conta vai em fp16; se estourar, atencao em fp32 e o resto em bf16 emulado
    import torch
    import torch.nn.functional as F
    velho, sdpa = tr.forward, F.scaled_dot_product_attention; dv = A.D
    def novo(*a, **k):
        if PREC["meio"]:
            with torch.autocast(dv, dtype=torch.float16 if dv == "cuda" else torch.bfloat16): return velho(*a, **k)
        return velho(*a, **k)
    def atencao(query, key, value, attn_mask=None, **r):
        if query.dtype != torch.bfloat16: return sdpa(query, key, value, attn_mask=attn_mask, **r)
        m = attn_mask.float() if attn_mask is not None and attn_mask.is_floating_point() else attn_mask; return sdpa(query.float(), key.float(), value.float(), attn_mask=m, **r).to(query.dtype)
    tr.forward = novo; F.scaled_dot_product_attention = atencao; torch.nn.functional.scaled_dot_product_attention = atencao


def inteiro(p, k, t, d):
    x = d["latents"]; diz(f"passo {k + 1}, maior valor {float(x.abs().max()):.1f}")
    if not bool(x.isfinite().all()): raise Estourou(f"passo {k}")
    return d


class Real:
    def __init__(s, qual): s.q = qual; s.textos = {}
    def baixa(s, parte=None):
        repo, rev, arq = BASES[s.q]; txt = ("text_encoder/*", "connectors/*", "tokenizer/*"); s.d = A.baixa(repo, rev, [x for x in arq if parte is None or x in ("model_index.json", "scheduler/*") or (x in txt) == (parte == "texto")])
    def joga_texto(s):  # o modelo de texto ja fez o que tinha de fazer: libera o disco
        for sub in ("text_encoder", "connectors"):
            for f in os.listdir(os.path.join(s.d, sub)):
                x = os.path.join(s.d, sub, f)
                if f.endswith(".safetensors"): y = os.path.realpath(x); os.remove(x); os.path.exists(y) and os.remove(y)
    def codifica(s, itens):
        import torch
        from diffusers import LTX2InContextPipeline
        sem = dict.fromkeys(["transformer", "vae", "audio_vae", "vocoder", "processor", "prompt_enhancer"])
        if A.D == "cuda" and torch.cuda.get_device_properties(0).total_memory < 35e9:  # L4: o modelo de texto nao cabe inteiro; parte dele fica na memoria da maquina
            from transformers import Gemma3ForConditionalGeneration, Gemma4UnifiedForConditionalGeneration
            te = (Gemma4UnifiedForConditionalGeneration if s.q == "25" else Gemma3ForConditionalGeneration).from_pretrained(s.d, subfolder="text_encoder", torch_dtype=torch.bfloat16, device_map="auto", max_memory={0: "5GiB" if POUPA else "11GiB", "cpu": "40GiB"})
            p = LTX2InContextPipeline.from_pretrained(s.d, torch_dtype=torch.bfloat16, text_encoder=te, **sem); p.connectors.to(A.D)
        else: p = LTX2InContextPipeline.from_pretrained(s.d, torch_dtype=torch.bfloat16, **sem).to(A.D)
        with torch.no_grad():
            for t in sorted({i["pedido"] for i in itens}):
                e, m, _, _ = p.encode_prompt(prompt=t, do_classifier_free_guidance=False, max_sequence_length=1024, device=A.D)
                s.textos[t] = [o.cpu() for o in p.connectors(e, m, padding_side=p.tokenizer_padding_side)]
    def carrega(s, bloco, loras):
        import torch
        from diffusers import LTX2InContextPipeline, LTX2LatentUpsamplePipeline
        from diffusers.pipelines.ltx2.latent_upsampler import LTX2LatentUpsamplerModel
        p = LTX2InContextPipeline.from_pretrained(s.d, torch_dtype=torch.bfloat16, **dict.fromkeys(["text_encoder", "tokenizer", "connectors", "vocoder", "processor", "prompt_enhancer"]))
        for n, f in loras.items():
            p.load_lora_weights(os.path.dirname(f), weight_name=os.path.basename(f), adapter_name=n.replace("-", "_"))
        nl = 0
        for n, w in p.transformer.named_parameters():
            if "lora_" in n: w.data = w.data.to(torch.bfloat16); w.requires_grad_(False); nl += 1
        diz("LoRA no modelo:", nl, "pesos,", list(p.transformer.peft_config)); assert nl, "a LoRA nao entrou"
        if POUPA: p.vae.to(torch.float32)
        if bloco:
            p.transformer.enable_group_offload(onload_device=torch.device(A.D), offload_device=torch.device("cpu"), offload_type="block_level", num_blocks_per_group=1, use_stream=True,
                                                   low_cpu_mem_usage=os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") < 50e9)  # com 50 GB, os pesos ficam presos na memoria (lidos do disco a cada passo ficava 3x mais lento)
            p.vae.to(A.D); p.audio_vae.to(A.D); s.ladrilho = (512, 512, None, 448, 448)
        else: p.to(A.D); s.ladrilho = (960, 960, None, 768, 768)
        if POUPA: poupa(p.transformer); s.ladrilho = (384, 384, None, 320, 320)
        p.connectors = Pronto.novo(A.D, torch.bfloat16); p.set_progress_bar_config(disable=True); s.p = p; s.euler = p.scheduler; s.anc = ancestral().from_config(p.scheduler.config); s.sobe = None
        if os.path.isdir(os.path.join(s.d, "latent_upsampler")):
            s.sobe = LTX2LatentUpsamplePipeline(vae=p.vae, latent_upsampler=LTX2LatentUpsamplerModel.from_pretrained(s.d, subfolder="latent_upsampler", torch_dtype=torch.bfloat16).to(A.D)); s.sobe.set_progress_bar_config(disable=True)
    def gera(s, i):  # qualquer numero de quadros; com "trecho", faz em pedacos e emenda
        import numpy as np
        if i.get("espera"):  # comeca com o primeiro quadro parado, para a nitidez assentar, e corta esse comeco
            k = i["espera"]; v, q = s.gera({**i, "espera": 0, "entrada": np.concatenate([np.repeat(i["entrada"][:1], k, 0), i["entrada"]])}); return v[k:], q
        fr = i["entrada"]; N = len(fr); T = int(i.get("trecho") or 10 ** 9); O = int(i.get("sobra", 9)); pedaco = lambda f: np.concatenate([f, np.repeat(f[-1:], -(len(f) - 1) % 8, 0)])
        if N <= T: v, q = s._um(i, pedaco(fr), [i["foto"]] if i["real"] else None, 0); return v[:N], q
        sai, ini, q, k = None, 0, {}, 0
        while sai is None or len(sai) < N:  # O quadros prontos do fim de um pedaco abrem o pedaco seguinte
            f = fr[ini:ini + T]; cab = ([i["foto"]] if i["real"] else None) if sai is None else list(sai[ini:ini + O]); v, p = s._um(i, pedaco(f), cab, k); v = v[:len(f)]
            if sai is None: sai = v
            else:
                if O > 1:  # dissolve curto dentro dos quadros repetidos, para a troca nao aparecer
                    w = np.linspace(0, 1, O + 2)[1:-1, None, None, None]; sai = sai.copy(); sai[ini:ini + O] = np.round(sai[ini:ini + O] * (1 - w) + v[:O] * w).astype(np.uint8)
                sai = np.concatenate([sai, v[O:]])
            i.setdefault("emendas", []).append(ini) if k else None; q = {x: round(q.get(x, 0) + p.get(x, 0), 1) for x in p}; k += 1; ini += T - O
        return sai[:N], q
    def _um(s, i, fr, abre, parte):
        import numpy as np, torch
        from PIL import Image
        from diffusers.pipelines.ltx2.pipeline_ltx2_condition import LTX2VideoCondition
        from diffusers.pipelines.ltx2.pipeline_ltx2_ic_lora import LTX2ReferenceCondition
        from diffusers.pipelines.ltx2.utils import DISTILLED_SIGMA_VALUES as S1, STAGE_2_DISTILLED_SIGMA_VALUES as S2
        p = s.p; W, H = TAM[i["modo"]]; dois = i["modo"].startswith("1080"); w, h = (W // 2, H // 2) if dois else (W, H)
        n = len(fr); p.vae.use_tiling = False; p.scheduler = s.anc if i.get("agendador") == "ancestral" else s.euler
        p.connectors.atual = s.textos[i["pedido"]]; g = torch.Generator(A.D).manual_seed(i["semente"] + parte); torch.manual_seed(i["semente"] + 10000 + parte)
        guia = lambda a, b: [LTX2ReferenceCondition(frames=[cobre(Image.fromarray(f), a, b) for f in fr], strength=1.0)]
        im = lambda x, a, b: cobre(x if isinstance(x, Image.Image) else Image.fromarray(x), a, b)
        foto = lambda a, b: None if not abre else [LTX2VideoCondition(frames=im(abre[0], a, b) if len(abre) == 1 else [im(x, a, b) for x in abre], index=0, strength=1.0, crf=18 if parte == 0 else 0)]
        c = dict(prompt_embeds=torch.zeros(1, 1, 8, dtype=torch.bfloat16, device=A.D), prompt_attention_mask=torch.ones(1, 1, dtype=torch.long, device=A.D), num_frames=n, frame_rate=float(FPS), guidance_scale=1.0,
                 audio_guidance_scale=1.0, stg_scale=0.0, audio_stg_scale=0.0, modality_scale=1.0, audio_modality_scale=1.0, generator=g, output_type="latent", return_dict=False)
        t = time.time(); tr = p.transformer; tr.set_adapters([i["lora"].replace("-", "_")], [float(i.get("forca", 1.0))]); tr.enable_adapters(); R = guia(w, h); q = {"preparo": time.time() - t}; t = time.time()
        lat, som = p(height=h, width=w, sigmas=list(S1), reference_conditions=R, conditions=foto(w, h), **c, **(dict(callback_on_step_end=inteiro) if POUPA else {})); q["etapa1"] = s._marca(t); t = time.time()
        if dois:
            alto = s.sobe(latents=lat, output_type="latent", return_dict=False)[0]; p.vae.use_tiling = False
            if i["modo"] == "1080": tr.disable_adapters()
            lat, _ = p(height=H, width=W, sigmas=list(S2), latents=alto, audio_latents=som, noise_scale=S2[0], conditions=foto(W, H), reference_conditions=guia(W, H) if i["modo"] == "1080r" else None, **c)
            q["etapa2"] = s._marca(t); t = time.time()
        p.vae.enable_tiling(*s.ladrilho)
        with torch.no_grad(): v = p.vae.decode(lat.to(A.D, p.vae.dtype), None, return_dict=False)[0][0]
        v = ((v.float() + 1) * 127.5).round_().clamp_(0, 255).to(torch.uint8).permute(1, 2, 3, 0).cpu().numpy(); p.vae.use_tiling = False; q["decodifica"] = s._marca(t)
        return v, {k: round(x, 1) for k, x in q.items()}
    def _marca(s, t):
        import torch
        if A.D == "cuda": torch.cuda.synchronize()
        return time.time() - t


# ---------------------------------------------------------------- conferencia: folhas, lado a lado e movimento
def letra(txt, tam):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.load_default(size=tam); w = int(f.getlength(txt)) + 16; im = Image.new("RGB", (w, tam + 12), (0, 0, 0)); ImageDraw.Draw(im).text((8, 4), txt, font=f, fill=(255, 255, 255)); return np.array(im)


def confere(ent, sai, base, emendas=None):
    import cv2, numpy as np
    n, H, W, _ = sai.shape; red = lambda f, w: cv2.resize(f, (w, round(H * w / W)), interpolation=cv2.INTER_AREA)
    def jpg(nome, T): cv2.imwrite(nome, T[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
    a, b = letra("3D simples", 22), letra("com IA", 22); lado = []
    for e, o in zip(ent, sai):
        q = np.concatenate([red(e, 960), red(o, 960)], 1); q = q[:q.shape[0] // 2 * 2]; q[10:10 + a.shape[0], 10:10 + a.shape[1]] = a; q[10:10 + b.shape[0], 970:970 + b.shape[1]] = b; lado.append(q)
    grava(np.stack(lado), base + "_lado.mp4", 18)
    ks = [round(k * (n - 1) / 5) for k in range(6)]; jpg(base + "_tempo.jpg", np.concatenate([np.concatenate([np.concatenate([red(ent[k], 640), red(sai[k], 640)], 0) for k in ks[j:j + 3]], 1) for j in (0, 3)], 0))
    # fluxo otico da entrada e da saida: o mesmo movimento no mesmo lugar?
    cin = lambda f: cv2.cvtColor(cv2.resize(f, (640, 352), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY); E, O = [cin(f) for f in ent], [cin(f) for f in sai]
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); err, cor, mag = [], [], []
    for k in range(0, n - 2, 2):
        fe, fo = d.calc(E[k], E[k + 2], None), d.calc(O[k], O[k + 2], None); me = np.hypot(fe[..., 0], fe[..., 1]); z = me > 0.7; mag.append(float(me.mean()))
        if z.sum() < 800: continue
        err.append(float(np.median(np.hypot(*(fe - fo)[z].T)) / max(.7, np.median(me[z])))); x, y = fe[z].ravel(), fo[z].ravel(); cor.append(float(np.corrcoef(x, y)[0, 1]))
    dif = np.array([np.abs(O[k + 1].astype(np.int16) - O[k]).mean() for k in range(n - 1)])
    s = np.convolve(dif, np.ones(11), "valid") if n > 12 else dif; k0 = int(min(s.argmax(), n - 12)) if n > 12 else 0
    jpg(base + "_12.jpg", np.concatenate([np.concatenate([red(sai[k], 480) for k in range(j, min(n, j + 4))], 1) for j in range(k0, min(n - 3, k0 + 12), 4)], 0))
    m = lambda v, f=np.median: round(float(f(v)), 3) if len(v) else None
    return dict(fluxo_erro_relativo=m(err), fluxo_correlacao=m(cor), fluxo_correlacao_pior=m(cor, np.min), mov_entrada_px=m(mag, np.mean), emenda_sobre_mediana=[round(float(dif[max(0, x - 1):x + 10].max() / max(1e-3, np.median(dif))), 2) for x in (emendas or [])], dif_media=m(dif, np.mean), dif_pico_sobre_mediana=round(float(dif.max() / max(1e-3, np.median(dif))), 2))


def chave(i): return hashlib.sha1(json.dumps([i["nome"], i["pedido"], i["quadros"], i["semente"], i["modo"], i["modelo"], i.get("agendador"), i.get("forca"), i.get("trecho"), i.get("sobra"), i.get("vaivem"), i["sha"]] + ([i["espera"]] if i.get("espera") else [])).encode()).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("lista"); ap.add_argument("--saida", default="saida"); ap.add_argument("--minutos", type=float, default=60); ap.add_argument("--lote", type=int, default=2)
    ap.add_argument("--pular", default=""); ap.add_argument("--entrada", default="entrada_real"); ap.add_argument("--so", default=""); ap.add_argument("--poupa", action="store_true"); ap.add_argument("--sem-instalar", action="store_true"); a = ap.parse_args()
    A.AQUI = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault("HF_XET_HIGH_PERFORMANCE", "1"); os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
    if not a.sem_instalar: A.instala(); subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "-q", "torchao"])  # o do Colab e velho e o peft recusa
    import torch
    from PIL import Image
    A.D = "cuda" if torch.cuda.is_available() else "cpu"; gb = torch.cuda.get_device_properties(0).total_memory / 1e9 if A.D == "cuda" else 0; bloco = A.D == "cuda" and gb < 70
    placa = torch.cuda.get_device_name(0) if A.D == "cuda" else "sem placa"; ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9; torch.backends.cuda.matmul.allow_tf32 = True
    global POUPA; POUPA = a.poupa or 0 < gb < 20
    diz(f"PLACA {placa} {gb:.0f} GB | RAM {ram:.0f} GB | torch {torch.__version__} | disco livre {shutil.disk_usage('.').free / 1e9:.0f} GB")
    S = a.saida; [os.makedirs(f"{S}/{p}", exist_ok=True) for p in ("clipes", "folhas", "lotes")]; ent = os.path.join(os.path.dirname(os.path.abspath(a.lista)), a.entrada)
    itens = [i for i in json.load(open(a.lista)) if not a.so or i["nome"] in a.so.split(",")]; vid = {}
    for i in itens:
        f = f"{ent}/{i['clipe']}.mp4"; vid.setdefault(f, None); g = f"{ent}/{i['clipe']}_real.png"; i["sha"] = hashlib.sha1(open(f, "rb").read() + open(g, "rb").read()).hexdigest()[:12]; i["foto"] = Image.open(g).convert("RGB")
        if vid[f] is None: vid[f] = le_video(f, 10 ** 6)
        q = i["quadros"]; x = vid[f][:min(q, 10 ** 6)]
        if i.get("vaivem"):  # video longo de prova: vai e volta ate completar
            import numpy as np
            x = vid[f][:i["vaivem"]]; c = np.concatenate([x, x[-2:0:-1]]); x = c[np.arange(q) % len(c)]
        i["entrada"] = x
    reg = f"{S}/registro.jsonl"; feito = {json.loads(l)["chave"] for l in open(reg)} if os.path.exists(reg) else set()
    if a.pular and os.path.exists(a.pular): feito |= set(open(a.pular).read().split())
    fila = [i for i in itens if chave(i) not in feito]; quais = [q for q in BASES if any(i["modelo"] == q for i in fila)]
    rede = cf.ThreadPoolExecutor(1); disco = cf.ThreadPoolExecutor(4); trava = threading.Lock(); vaga = threading.Semaphore(6); mods = {q: Real(q) for q in quais}
    dl = A.baixa(*LORA, [f"3DREAL-{n}.safetensors" for n in sorted({i["lora"] for i in fila})]); loras = {n: f"{dl}/3DREAL-{n}.safetensors" for n in sorted({i["lora"] for i in fila})}
    desce = {q: rede.submit(mods[q].baixa, "texto" if POUPA else None) for q in quais}; mon = A.Placa(); mon.start(); prontos = []; est = {"lote": 0}; fim = A.T0 + a.minutos * 60; tempos = {}
    def guarda(i, fr, q, dt, mem):
        try:
            id_ = i["nome"]; base = f"{S}/folhas/{id_}"; h, w = fr.shape[1:3]; import numpy as np
            e = np.stack([np.array(cobre(Image.fromarray(f), w, h)) for f in i["entrada"][:len(fr)]]); grava(fr[:, 4:-4] if h == 1088 else fr, f"{S}/clipes/{id_}.mp4"); med = confere(e, fr, base, i.get("emendas")); seg = len(fr) / FPS
            r = dict(chave=chave(i), nome=id_, clipe=i["clipe"], lora=i["lora"], modo=i["modo"], modelo=i["modelo"], primeiro_quadro=i["real"], segundos_de_placa=round(dt, 1), segundos_de_filme=round(seg, 2), placa_por_segundo=round(dt / seg, 2), partes=q, memoria_gb=mem, placa=placa, blocos=bloco, emendas=i.get("emendas"), quadros=len(fr), tamanho=f"{w}x{h}", **med)
            with trava: open(reg, "a").write(json.dumps(r) + "\n"); prontos.append(id_)
            diz("MEDIDA", id_, json.dumps({k: v for k, v in r.items() if k not in ("chave", "nome", "clipe", "lora", "placa")}))
        except Exception as e: diz("ERRO ao gravar", i["nome"], type(e).__name__, str(e)[:300]); traceback.print_exc()
        finally: vaga.release()
    def empacota(tudo=False):
        with trava:
            if not prontos or (len(prontos) < a.lote and not tudo): return
            ids = prontos[:]; prontos.clear(); est["lote"] += 1; z = f"{S}/lotes/lote_{est['lote']:02d}.zip"
        with zipfile.ZipFile(z + ".parte", "w", zipfile.ZIP_STORED) as Z:
            for d in ids:
                Z.write(f"{S}/clipes/{d}.mp4", f"clipes/{d}.mp4")
                for x in ("_lado.mp4", "_tempo.jpg", "_12.jpg"): Z.write(f"{S}/folhas/{d}{x}", f"folhas/{d}{x}")
            Z.write(reg, "registro.jsonl")
        os.replace(z + ".parte", z); print(f"LOTE lote_{est['lote']:02d}.zip {len(ids)} clipes {os.path.getsize(z) / 1e6:.0f} MB", flush=True)
    for q in quais:
        m = mods[q]; f = [i for i in fila if i["modelo"] == q]
        if fim - time.time() < 240: diz("PAROU POR TEMPO antes do modelo", q); break
        try:
            desce[q].result(); t = time.time(); m.codifica(f); limpa(); diz(q, f"{len(m.textos)} pedidos codificados em {time.time() - t:.0f} s"); t = time.time()
            if POUPA: m.joga_texto(); m.baixa("resto")
            m.carrega(bloco, loras); limpa()
            diz(q, f"carregado em {time.time() - t:.0f} s, {'por blocos' if bloco else 'tudo na placa'}, {mem_gb():.0f} GB na placa")
        except Exception: diz("ERRO ao preparar", q); traceback.print_exc(); continue
        ini = time.time()
        for i in f:
            tam = len(i["entrada"]); custo = max([x / y * tam for (mo, _), v in tempos.items() if mo == i["modo"] for x, y in v] or [120])
            if time.time() + custo * 1.15 > fim: diz("PAROU POR TEMPO antes de", i["nome"]); continue
            vaga.acquire(); r = None; t = time.time()
            for tenta in (1, 2):
                try:
                    if A.D == "cuda": torch.cuda.reset_peak_memory_stats()
                    t = time.time(); r = m.gera(i); break
                except torch.cuda.OutOfMemoryError as e: diz("SEM MEMORIA em", i["nome"], len(i["entrada"]), "quadros", str(e)[:160]); m.ladrilho = (512, 512, None, 448, 448); i.pop("emendas", None); limpa()
                except Estourou as e: diz("ESTOUROU em fp16", e, "-> bf16"); PREC["meio"] = False
                except Exception: diz("ERRO", i["nome"]); traceback.print_exc(); break
            if r is None: vaga.release(); limpa(); continue
            dt = time.time() - t; mem = round(torch.cuda.max_memory_allocated() / 1e9, 1) if A.D == "cuda" else 0; tempos.setdefault((i["modo"], q), []).append((dt, tam))
            diz("SEGUNDOS", i["nome"], f"{dt:.1f} s para {len(r[0]) / FPS:.1f} s de filme, pico {mem} GB", json.dumps(r[1])); disco.submit(guarda, i, r[0], r[1], dt, mem); empacota()
        diz("MEMORIA pico", mon.pico, "MB | uso medio", mon.media(ini), "%"); m.__dict__.pop("p", None); m.__dict__.pop("sobe", None); m.__dict__.pop("euler", None); m.textos = {}; limpa()
    disco.shutdown(wait=True); empacota(True); cu = next((v for k, v in A.CU_HORA.items() if k in placa), None)
    for (mo, q), v in sorted(tempos.items()):
        x = v[1:] or v; ps = sum(d for d, _ in x) / (sum(n for _, n in x) / FPS); diz("PREVISAO", q, mo, f"{ps:.1f} s de placa por segundo de filme; 47,8 min = {ps * 2868 / 3600:.1f} h", f"= {ps * 2868 / 3600 * cu:.0f} unidades" if cu else "")
    print("ACABOU", flush=True)


if __name__ == "__main__": main()
