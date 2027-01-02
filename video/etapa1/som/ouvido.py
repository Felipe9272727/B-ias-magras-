# Dois ouvidos de maquina, para quem nao ouve: AST (527 tipos de som do AudioSet) e CLAP (parecenca com uma frase). Opiniao de programa, nao de gente.
import numpy as np, torch, transformers as tr
SR = 48000; torch.set_num_threads(4)

class Ouvido:
    def __init__(s, frases):
        s.fa, s.ma = tr.AutoFeatureExtractor.from_pretrained('MIT/ast-finetuned-audioset-10-10-0.4593'), tr.ASTForAudioClassification.from_pretrained('MIT/ast-finetuned-audioset-10-10-0.4593').eval()
        s.pc, s.mc = tr.ClapProcessor.from_pretrained('laion/clap-htsat-unfused'), tr.ClapModel.from_pretrained('laion/clap-htsat-unfused').eval(); s.P = list(frases)
        with torch.no_grad(): t = s.v(s.mc.get_text_features(**s.pc(text=[f'This is a sound of {p}.' for p in s.P], return_tensors='pt', padding=True))); s.tx = t / t.norm(dim=-1, keepdim=True)
    def v(s, o): return o if torch.is_tensor(o) else o.pooler_output
    def ouve(s, x, n=5):
        "x mono 48 kHz -> (lista do AST, lista do CLAP, todas as notas do CLAP)"
        L = 10 * SR; x = x / max(1e-6, np.abs(x).max()) * .7; J = [x[a:a + L].astype(np.float32) for a in (sorted({0, max(0, (len(x) - L) // 2), max(0, len(x) - L)}) if len(x) > 2 * L else [0])]; h = np.hanning(9) / np.hanning(9).sum()
        with torch.no_grad():
            y = [np.convolve(w, h, 'same')[::3].astype(np.float32) for w in J]; q = torch.sigmoid(s.ma(**s.fa(y, sampling_rate=16000, return_tensors='pt')).logits).mean(0); t = q.topk(n); a = [(s.ma.config.id2label[int(k)], round(float(z), 2)) for z, k in zip(t.values, t.indices)]
            try: e = s.pc(audio=J, sampling_rate=SR, return_tensors='pt')
            except Exception: e = s.pc(audios=J, sampling_rate=SR, return_tensors='pt')
            v = s.v(s.mc.get_audio_features(**e)).mean(0); c = ((v / v.norm()) @ s.tx.T).numpy(); o = np.argsort(-c)
        return a, [(s.P[k], round(float(c[k]), 2)) for k in o[:n]], dict(zip(s.P, np.round(c, 3).tolist()))
    def minutos(s, x, passo=10):
        "a cada 10 s, chance (0 a 1) de haver voz, bicho, motor e batida no microfone"
        N = s.ma.config.id2label; G = dict(voz=('Speech', 'speech', 'Conversation', 'Laughter', 'Shout', 'Children'), bicho=('Bird', 'bird', 'Chirp', 'Gull', 'Crow', 'Insect', 'Cricket', 'Dog', 'Bee', 'Fly,'), motor=('Vehicle', 'Car', 'craft', 'Engine', 'Motor', 'Boat', 'Traffic', 'Train'), batida=('Thump', 'Thunk', 'Knock', 'Slam', 'Wind noise'))
        K = {g: [int(k) for k, v in N.items() if any(w in v for w in l)] for g, l in G.items()}; h = np.hanning(9) / np.hanning(9).sum(); R = []
        for a in range(0, max(1, len(x) - passo * SR // 2), passo * SR):
            w = x[a:a + passo * SR]; w = np.pad(w, (0, max(0, SR - len(w)))); y = np.convolve(w / max(1e-6, np.abs(w).max()) * .7, h, 'same')[::3].astype(np.float32)
            with torch.no_grad(): q = torch.sigmoid(s.ma(**s.fa(y, sampling_rate=16000, return_tensors='pt')).logits)[0]
            R.append([a / SR] + [round(float(q[k].max()), 2) for k in K.values()] + [round(float(20 * np.log10(np.sqrt((w ** 2).mean()) + 1e-9)), 1)])
        return list(K) + ['nivel'], R
