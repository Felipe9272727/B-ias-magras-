# ouvinte.py <saida.txt> <arquivo[@ini-fim]>...: um modelo aberto que escuta e escreve o que ouviu (MiDashengLM-0.6B, Xiaomi, Apache 2.0). As cegas: o nome do arquivo nunca entra no pedido.
# E opiniao de maquina: serve para achar erro grosso (parece teclado? tem voz? tem passaro?), nao para dizer que ficou bonito.
import sys, subprocess, numpy as np, torch
from transformers import AutoModelForCausalLM, AutoProcessor, AutoTokenizer
N = 'mispeech/midashenglm-0.6b-fp32'; torch.set_num_threads(4); torch.manual_seed(3)
M = AutoModelForCausalLM.from_pretrained(N, trust_remote_code=True).eval(); K = AutoTokenizer.from_pretrained(N); P = AutoProcessor.from_pretrained(N, trust_remote_code=True)
Q = [('conta', 'Write a detailed caption about this audio within 2-3 sentences.', False, 120), ('conta de novo', 'Write a detailed caption about this audio within 2-3 sentences.', True, 120), ('o que faz o som', 'What is making this sound, how big is it, and on what surface?', False, 90),
     ('intruso', 'Is there any human voice, bird, vehicle, machine or music in this audio? Answer yes or no for each one.', False, 70)]


def abre(p):
    a, _, t = p.partition('@'); c = ['ffmpeg', '-v', 'error', '-i', a] + (['-ss', t.split('-')[0], '-to', t.split('-')[1]] if t else []) + ['-ac', '1', '-ar', '16000', '-f', 'f32le', '-']; x = np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32)
    return x[:30 * 16000] / max(1e-5, np.abs(x).max()) * .7


with open(sys.argv[1], 'a') as S:
    for p in sys.argv[2:]:
        x = abre(p); print(f'\n## {p.split("/")[-1]}  ({len(x) / 16000:.1f} s)', file=S)
        for nome, q, sorteia, n in Q:
            with torch.no_grad():
                e = P.apply_chat_template([{'role': 'user', 'content': [{'type': 'text', 'text': q}, {'type': 'audio', 'audio': x}]}], tokenize=True, add_generation_prompt=True, add_special_tokens=True, return_dict=True).to(device=M.device, dtype=M.dtype)
                g = M.generate(**e, max_new_tokens=n, repetition_penalty=1.05, **(dict(do_sample=True, top_p=.8, top_k=50, temperature=1.) if sorteia else dict(do_sample=False)))
            r = K.batch_decode(g, skip_special_tokens=True)[0]; print(f'{nome}: {" ".join(r.split())[-700:]}', file=S, flush=True)
