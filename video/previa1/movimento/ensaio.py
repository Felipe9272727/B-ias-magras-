# ensaio sem placa: confere as chaves dos pesos de verdade e roda o anima.py inteiro com modelos minusculos
import json, os, struct, subprocess, sys, urllib.request
import numpy as np, torch
import anima
from PIL import Image
falhas = []
def ok(nome, cond, extra=""):
    print(("PASSOU " if cond else "FALHOU ") + nome, extra, flush=True)
    if not cond: falhas.append(nome)

def cabecalho(repo, rev, arq):
    u = f"https://huggingface.co/{repo}/resolve/{rev}/{arq}"
    def faixa(a, b): return urllib.request.urlopen(urllib.request.Request(u, headers={"Range": f"bytes={a}-{b}", "User-Agent": "curl/8"}), timeout=90).read()
    n = struct.unpack("<Q", faixa(0, 7))[0]; h = json.loads(faixa(8, 7 + n)); h.pop("__metadata__", None); return {k: tuple(v["shape"]) for k, v in h.items()}
def texto(repo, rev, arq): return json.loads(urllib.request.urlopen(f"https://huggingface.co/{repo}/resolve/{rev}/{arq}", timeout=90).read())

# 1. pesos do Wan destilado entram no diffusers?
from diffusers import WanTransformer3DModel, LTX2VideoTransformer3DModel, AutoencoderKLLTX2Video, AutoencoderKLLTX2Audio, AutoencoderKLWan
from diffusers.loaders.single_file_utils import convert_wan_transformer_to_diffusers
def no_meta(cls, cfg):
    with torch.device("meta"): return {k: tuple(v.shape) for k, v in cls.from_config(cfg).state_dict().items()}
quer = no_meta(WanTransformer3DModel, texto(anima.WAN[0], anima.WAN[1], "transformer/config.json"))
for arq in sum(map(list, anima.WAN4_PESOS.values()), []):
    c = convert_wan_transformer_to_diffusers({k: torch.empty(s, device="meta") for k, s in cabecalho(*anima.WAN4, arq).items()}); tem = {k: tuple(v.shape) for k, v in c.items()}
    ok("chaves " + arq[:60], tem == quer, f"{len(tem)} de {len(quer)}; faltam {sorted(set(quer) - set(tem))[:3]} sobram {sorted(set(tem) - set(quer))[:3]}")
# 2. pesos do LTX-2.5
from diffusers.pipelines.ltx2 import LTX2TextConnectors
from diffusers.pipelines.ltx2.latent_upsampler import LTX2LatentUpsamplerModel
R, V = anima.LTX[0], anima.LTX[1]
arv = [f["path"] for f in json.loads(urllib.request.urlopen(f"https://huggingface.co/api/models/{R}/tree/{V}?recursive=true", timeout=90).read()) if f["type"] == "file"]
for pasta, cls in (("transformer", LTX2VideoTransformer3DModel), ("connectors", LTX2TextConnectors), ("vae", AutoencoderKLLTX2Video), ("audio_vae", AutoencoderKLLTX2Audio), ("latent_upsampler", LTX2LatentUpsamplerModel)):
    tem = {}
    for f in arv:
        if f.startswith(pasta + "/") and f.endswith(".safetensors"): tem.update(cabecalho(R, V, f))
    quer = no_meta(cls, texto(R, V, pasta + "/config.json")); ok("chaves LTX " + pasta, tem == quer, f"{len(tem)} de {len(quer)}; faltam {sorted(set(quer) - set(tem))[:3]} sobram {sorted(set(tem) - set(quer))[:3]}")
from transformers import AutoConfig, AutoTokenizer, Gemma4UnifiedForConditionalGeneration, Gemma3ForConditionalGeneration, T5EncoderModel
from huggingface_hub import snapshot_download
dt = snapshot_download(R, revision=V, allow_patterns=["text_encoder/*.json", "tokenizer/*", "model_index.json", "scheduler/*"])
cfg = AutoConfig.from_pretrained(dt, subfolder="text_encoder")
with torch.device("meta"): te = Gemma4UnifiedForConditionalGeneration(cfg)
idx = [f for f in arv if f.startswith("text_encoder/") and f.endswith(".safetensors")]; tem = {}
for f in idx: tem.update(cabecalho(R, V, f))
q = {k: tuple(v.shape) for k, v in te.state_dict().items()}; falta = [k for k in q if k not in tem and not any(x in k for x in ("lm_head", "embed_vision", "embed_audio", "vision_tower", "audio_tower"))]; ok("chaves do texto LTX (so a parte de texto e usada)", not falta and all(tem[k] == q[k] for k in q if k in tem), f"{len(tem)} no arquivo, {len(q)} no modelo; faltam {falta[:4]}; fora do texto {[k for k in q if k not in tem][:6]}; sobram {[k for k in tem if k not in q][:6]}")
tk = AutoTokenizer.from_pretrained(dt, subfolder="tokenizer"); ok("tokenizador LTX", len(tk("a crab on the beach").input_ids) > 3, type(tk).__name__)
lista = json.load(open("lista_teste.json")); ns = [len(tk(i["pedido"]).input_ids) for i in lista]; ok("pedidos cabem no LTX (1024)", max(ns) < 1000, str(ns))
dw = snapshot_download(anima.WAN[0], revision=anima.WAN[1], allow_patterns=["tokenizer/*"]); tw = AutoTokenizer.from_pretrained(dw, subfolder="tokenizer"); ns = [len(tw(i["pedido"]).input_ids) for i in lista]
ok("pedidos cabem no Wan (512)", max(ns) < 512, str(ns))

# 3. modelos minusculos gravados em disco e lidos pelo mesmo caminho do programa
from diffusers import FlowMatchEulerDiscreteScheduler, LTX2ImageToVideoPipeline, LTX2Vocoder, UniPCMultistepScheduler, WanImageToVideoPipeline
tok = AutoTokenizer.from_pretrained("hf-internal-testing/tiny-gemma3"); te = Gemma3ForConditionalGeneration.from_pretrained("hf-internal-testing/tiny-gemma3"); tc = te.config.text_config
tr = LTX2VideoTransformer3DModel(in_channels=4, out_channels=4, patch_size=1, patch_size_t=1, num_attention_heads=2, attention_head_dim=8, cross_attention_dim=16, audio_in_channels=4, audio_out_channels=4, audio_num_attention_heads=2,
    audio_attention_head_dim=4, audio_cross_attention_dim=8, num_layers=2, qk_norm="rms_norm_across_heads", caption_channels=tc.hidden_size, rope_double_precision=False, rope_type="split")
con = LTX2TextConnectors(caption_channels=tc.hidden_size, text_proj_in_factor=tc.num_hidden_layers + 1, video_connector_num_attention_heads=4, video_connector_attention_head_dim=8, video_connector_num_layers=1,
    video_connector_num_learnable_registers=None, audio_connector_num_attention_heads=4, audio_connector_attention_head_dim=8, audio_connector_num_layers=1, audio_connector_num_learnable_registers=None, connector_rope_base_seq_len=32,
    rope_theta=10000.0, rope_double_precision=False, causal_temporal_positioning=False, rope_type="split")
vae = AutoencoderKLLTX2Video(in_channels=3, out_channels=3, latent_channels=4, block_out_channels=(8,), decoder_block_out_channels=(8,), layers_per_block=(1,), decoder_layers_per_block=(1, 1), spatio_temporal_scaling=(True,),
    decoder_spatio_temporal_scaling=(True,), decoder_inject_noise=(False, False), downsample_type=("spatial",), upsample_residual=(False,), upsample_factor=(1,), timestep_conditioning=False, patch_size=1, patch_size_t=1, encoder_causal=True, decoder_causal=False)
av = AutoencoderKLLTX2Audio(base_channels=4, output_channels=2, ch_mult=(1,), num_res_blocks=1, attn_resolutions=None, in_channels=2, resolution=32, latent_channels=2, norm_type="pixel", causality_axis="height", dropout=0.0,
    mid_block_add_attention=False, sample_rate=16000, mel_hop_length=160, is_causal=True, mel_bins=8)
voc = LTX2Vocoder(in_channels=16, hidden_channels=32, out_channels=2, upsample_kernel_sizes=[4, 4], upsample_factors=[2, 2], resnet_kernel_sizes=[3], resnet_dilations=[[1, 3, 5]], leaky_relu_negative_slope=0.1, output_sampling_rate=16000)
LTX2ImageToVideoPipeline(scheduler=FlowMatchEulerDiscreteScheduler(), vae=vae, audio_vae=av, text_encoder=te, tokenizer=tok, connectors=con, transformer=tr, vocoder=voc).save_pretrained("mini_ltx")
LTX2LatentUpsamplerModel(in_channels=4, mid_channels=32, num_blocks_per_stage=1).save_pretrained("mini_ltx/latent_upsampler")
real, mini_ = json.load(open(dt + "/model_index.json")), json.load(open("mini_ltx/model_index.json")); mini_.update({k: v for k, v in real.items() if k not in mini_ or k in ("_class_name", "processor", "prompt_enhancer", "duration_head")})
json.dump(mini_, open("mini_ltx/model_index.json", "w")); print("indice de verdade misturado:", sorted(k for k in mini_))  # o indice do repositorio tem pecas que nao baixamos
def tw_(): return WanTransformer3DModel(patch_size=(1, 2, 2), num_attention_heads=2, attention_head_dim=12, in_channels=36, out_channels=16, text_dim=32, freq_dim=256, ffn_dim=32, num_layers=2, cross_attn_norm=True, qk_norm="rms_norm_across_heads", rope_max_seq_len=32)
T = "hf-internal-testing/tiny-random-t5"
WanImageToVideoPipeline(tokenizer=AutoTokenizer.from_pretrained(T), text_encoder=T5EncoderModel(AutoConfig.from_pretrained(T)).eval(), vae=AutoencoderKLWan(base_dim=3, z_dim=16, dim_mult=[1, 1, 1, 1], num_res_blocks=1, temperal_downsample=[False, True, True]),
    scheduler=UniPCMultistepScheduler(prediction_type="flow_prediction", use_flow_sigmas=True, flow_shift=3.0), transformer=tw_(), transformer_2=tw_(), boundary_ratio=0.9).save_pretrained("mini_wan")
class L(anima.Ltx):
    def __init__(s, a): super().__init__(a); s.W, s.H = 128, 64
    def baixa(s): s.d = "mini_ltx"
class W(anima.Wan):
    def __init__(s, a): super().__init__(a); s.W, s.H, s.N = 128, 64, 9
    def baixa(s): s.d = "mini_wan"; s.pesos = ["a", "b"]; anima.baixa_rife()
WanTransformer3DModel.from_single_file = classmethod(lambda c, f, config=None, subfolder=None, torch_dtype=None: c.from_pretrained(config, subfolder=subfolder, torch_dtype=torch_dtype))
anima.MODELOS.update(ltx=L, wan=W); _f = anima.folhas; anima.folhas = lambda fr, dif, base, rec: _f(fr, dif, base, [])
mini = [dict(i, segundos=0.3) for i in lista[:2]] + [dict(lista[0], nome="anc", segundos=0.3, agendador="ancestral", modelos=["ltx"], extra=True)]; json.dump(mini, open("lista_mini.json", "w"))
sys.argv = ["anima.py", "lista_mini.json", "--modelos", "ltx,wan", "--saida", "saida_mini", "--sem-instalar", "--lote", "2", "--minutos", "20"]
anima.main(); r = [json.loads(l) for l in open("saida_mini/registro.jsonl")]
ok("cinco clipes", sorted(x["nome"] + x["modelo"] for x in r) == sorted([mini[0]["nome"] + "ltx", mini[1]["nome"] + "ltx", "ancltx", mini[0]["nome"] + "wan", mini[1]["nome"] + "wan"]), str([(x["nome"], x["modelo"], x["quadros"]) for x in r]))
for x in r:
    f = f"saida_mini/clipes/{x['nome']}__{x['modelo']}.mp4"; s = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate,nb_frames,pix_fmt,color_space", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()
    ok("mp4 " + f, "1920,1080" in s and "30/1" in s and "yuv420p" in s, s)
n0 = len(r); anima.T0 = __import__("time").time(); anima.main(); ok("retomada nao refaz", len(open("saida_mini/registro.jsonl").readlines()) == n0); print(os.listdir("saida_mini/lotes"))

# 4. RIFE de verdade: uma foto que anda 16 pontos entre dois quadros tem que aparecer a 4 e a 12
im = np.array(Image.open("imagens/onda.jpg").convert("RGB").resize((1280, 720))); a_, b_ = im[40:616, 40:1064], im[40:616, 24:1048]
v = torch.from_numpy(np.stack([a_, b_])).permute(0, 3, 1, 2).float() / 255; s = anima.Rife().multiplica(v, 2); erros = []
for q, alvo in zip(s, (4, 12)): erros.append(min(range(0, 17), key=lambda d: np.abs(q[50:-50, 60:-60].astype(int) - im[40:616, 40 - d:1064 - d][50:-50, 60:-60]).mean()))
ok("RIFE no lugar certo", erros == [4, 12], str(erros))
# 5. medidas: camera que anda 30 px tem que ser vista; folhas com recorte 1:1
g = np.array(Image.open("imagens/onda.jpg").convert("RGB").resize((1980, 1114))); fr = np.stack([g[10:1090, k * 2:1920 + k * 2] for k in range(16)]); m, dif = anima.mede(fr); ok("ve a camera andar", m["camera_px"] and 22 < m["camera_px"] < 30, json.dumps(m))
fr = np.stack([g[10:1090, 10:1930]] * 16); m, dif = anima.mede(fr); ok("camera parada da zero", m["camera_px"] < 1, json.dumps(m)); _f(fr, dif, "prova", [[0.5, 0.5], [0.99, 0.02]]); ok("recorte 1:1", Image.open("prova_rec2.jpg").size == (1616, 912), str(Image.open("prova_rec2.jpg").size))
print("FALHAS", falhas); sys.exit(len(falhas))
