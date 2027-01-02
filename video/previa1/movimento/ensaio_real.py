# ensaio sem placa do R3.py: LoRA de verdade contra os pesos de verdade (so nomes e formas) e o programa inteiro com modelo minusculo
import json, os, subprocess, sys
import numpy as np, torch
import anima, real as R3
falhas = []
def ok(nome, cond, extra=""):
    print(("PASSOU " if cond else "FALHOU ") + nome, extra, flush=True)
    if not cond: falhas.append(nome)
from safetensors.torch import save_file, load_file
from huggingface_hub import snapshot_download
from diffusers import AutoencoderKLLTX2Audio, AutoencoderKLLTX2Video, LTX2VideoTransformer3DModel, LTX2InContextPipeline, FlowMatchEulerDiscreteScheduler, LTX2ImageToVideoPipeline, LTX2Vocoder
from diffusers.pipelines.ltx2 import LTX2TextConnectors
from diffusers.pipelines.ltx2.latent_upsampler import LTX2LatentUpsamplerModel
from transformers import AutoTokenizer, Gemma3ForConditionalGeneration
# 1. a LoRA de verdade entra no transformer de verdade das duas bases (na memoria "meta", sem pesos)
dl = snapshot_download(R3.LORA[0], revision=R3.LORA[1], allow_patterns=["3DREAL-light.safetensors"])
for q, (repo, rev, _) in R3.BASES.items():
    d = snapshot_download(repo, revision=rev, allow_patterns=["transformer/config.json", "model_index.json", "scheduler/*", "tokenizer/*"])
    with torch.device("meta"): tr = LTX2VideoTransformer3DModel.from_config(json.load(open(d + "/transformer/config.json")))
    sd = LTX2InContextPipeline.lora_state_dict(dl, weight_name="3DREAL-light.safetensors"); tr.load_lora_adapter(sd, adapter_name="light", prefix="transformer", low_cpu_mem_usage=True)
    ls = {k: v for k, v in tr.named_parameters() if "lora_" in k}; ok(f"LoRA na base {q}", len(ls) == 960 and ls['transformer_blocks.47.ff.net.2.lora_A.light.weight'].shape == (16, 16384), f"{len(ls)} pesos")
    tk = AutoTokenizer.from_pretrained(d, subfolder="tokenizer"); ns = [len(tk(i["pedido"]).input_ids) for i in json.load(open("lista_real.json"))]; ok(f"pedidos cabem na base {q}", max(ns) < 1000, f"maior {max(ns)}"); print(q, "agendador", open(d + "/scheduler/scheduler_config.json").read().replace("\n", " ")[:500])
    idx = json.load(open(d + "/model_index.json"))
    if q == "25": dt = d
# 2. modelo minusculo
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

os.makedirs("mini_lora", exist_ok=True); g = torch.Generator().manual_seed(1)
for nome, r in (("light", 2), ("strong-v2", 4)):
    sd = {}
    for k, w in tr.state_dict().items():
        if k.endswith(".weight") and any(x in k for x in (".attn1.to_q", ".attn1.to_out.0", ".attn2.to_v", ".ff.net.0.proj", ".ff.net.2")): b = "diffusion_model." + k[:-7]; sd[b + ".lora_A.weight"] = torch.randn(r, w.shape[1], generator=g); sd[b + ".lora_B.weight"] = torch.randn(w.shape[0], r, generator=g) * .3
    save_file(sd, f"mini_lora/3DREAL-{nome}.safetensors")
print("pesos da LoRA pequena", len(sd))
def _baixa(repo, rev, arqs): return os.path.abspath("mini_lora") if "3DREAL" in repo else os.path.abspath("mini_ltx")
anima.baixa = _baixa; R3.TAM = {"720": (64, 32), "1080": (64, 64), "1080r": (64, 64)}
L = json.load(open("lista_real.json")); quer = ["taru_cava__light", "taru_cava__strong-v2", "taru_cava__light_sem", "taru_cava__strong-v2_1080", "taru_cava__strong-v2_1080r", "taru_cava__strong-v2_anc", "taru_cava__light_ltx23", "taru_cava__strong-v2_texto_espera"]; emd = ["taru_cava__strong-v2_emenda9", "taru_cava__strong-v2_emenda1", "taru_cava__strong-v2_longo8"]
json.dump([dict(i, quadros=17) for i in L if i["nome"] in quer] + [dict(next(i for i in L if i["nome"] == quer[0]), nome="sem_lora", forca=0.0, quadros=17), dict(next(i for i in L if i["nome"] == "polvo_anda__light"), nome="outro_guia", quadros=20, real=False)] + [dict(i, quadros=41, **({"trecho": 17} if "trecho" in i else {"vaivem": 17})) for i in L if i["nome"] in emd], open("lista_mini.json", "w"))
sys.argv = ["real.py", "lista_mini.json", "--saida", "saida_mini", "--sem-instalar", "--minutos", "9"]; R3.main(); r = {json.loads(l)["nome"]: json.loads(l) for l in open("saida_mini/registro.jsonl")}
ok("todos os clipes", set(r) == set(quer) | {"sem_lora", "outro_guia"} | set(emd), str(list(r)))
q = lambda n: R3.le_video(f"saida_mini/clipes/{n}.mp4", 99).astype(int); df = lambda a, b: float(np.abs(q(a)[:17] - q(b)[:17]).mean())
ok("a LoRA muda o resultado", df("taru_cava__light", "sem_lora") > .3 and df("taru_cava__light", "taru_cava__strong-v2") > .3, f"{df('taru_cava__light', 'sem_lora'):.2f} {df('taru_cava__light', 'taru_cava__strong-v2'):.2f}")
ok("o guia muda o resultado", df("outro_guia", "taru_cava__light_sem") > .05, f"{df('outro_guia', 'taru_cava__light_sem'):.2f}"); ok("o primeiro quadro muda o resultado", df("taru_cava__light", "taru_cava__light_sem") > .05, f"{df('taru_cava__light', 'taru_cava__light_sem'):.2f}")
n0 = len(open("saida_mini/registro.jsonl").readlines()); anima.T0 = __import__("time").time(); R3.main(); ok("retomada nao refaz", len(open("saida_mini/registro.jsonl").readlines()) == n0); print(os.listdir("saida_mini/lotes"))
ok("tamanho certo e emendas", r["outro_guia"]["quadros"] == 20 and all(r[x]["quadros"] == 41 for x in emd) and r[emd[0]]["emendas"] == [8, 16, 24] and r[emd[1]]["emendas"] == [16, 32], str([(x, r[x]["quadros"], r[x]["emendas"]) for x in emd]))
# 2b. caminho da T4, com uma copia do modelo que pode ser apagada
import shutil; shutil.copytree("mini_ltx", "mini_t4"); anima.baixa = lambda repo, rev, arqs: os.path.abspath("mini_lora" if "3DREAL" in repo else "mini_t4"); R3.TAM["544"] = (64, 32)
json.dump([dict(i, quadros=17) for i in json.load(open("lista_t4.json"))], open("lista_mini4.json", "w")); sys.argv = ["real.py", "lista_mini4.json", "--saida", "saida_t4", "--sem-instalar", "--minutos", "9", "--poupa"]; anima.T0 = __import__("time").time(); R3.main()
r4 = [json.loads(l) for l in open("saida_t4/registro.jsonl")]; ok("caminho da T4", len(r4) == 2 and not [f for f in os.listdir("mini_t4/text_encoder") if f.endswith(".safetensors")], str([x["nome"] for x in r4])); R3.POUPA = False
# 3. a conferencia: o proprio video com outra cor tem que dar movimento igual; o video ao contrario tem que dar diferente
v = R3.le_video("entrada_real/polvo_anda.mp4", 33); m1 = R3.confere(v, 255 - v, "prova_igual"); m2 = R3.confere(v, v[::-1], "prova_torto"); ok("medida do movimento", m1["fluxo_correlacao"] > .8 and m2["fluxo_correlacao"] < .5, f"{m1} {m2}")
for c in ("taru_cava", "caranguejo_perto"):
    from PIL import Image; f = R3.le_video(f"entrada_real/{c}.mp4", 500); z = np.array(Image.open(f"../../../video/previa1/movimento/entrada_real/{c}_real.png")); ok("le " + c, f.shape[1:] == (720, 1280, 3) and (len(f) - 1) % 8 == 0, str(f.shape))
print("FALHAS", falhas); sys.exit(len(falhas))
