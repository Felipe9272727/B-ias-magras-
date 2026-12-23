# ouve.py <pasta do roteiro> <k> <n>: transcreve cada voz e mostra onde o que se ouve difere do que esta escrito
import sys, json, difflib, re, unicodedata, wave
import numpy as np
from faster_whisper import WhisperModel
B, k, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = json.load(open(B + '/roteiro.json')); V = [s for s in json.load(open(B + '/mixagem.json'))['sons'] if s['tipo'] == 'voz']
F = sorted((f['t'] + (c['t'] if f['t'] < c['t'] - 0.01 or c['t'] == 0 else 0), f['txt'], c['id']) for c in R['cenas'] for f in c['falas'])
F2 = sorted((c['t'] + f['t'], f['txt'], c['id']) for c in R['cenas'] for f in c['falas'])
lim = lambda s: re.sub(r'[^a-z0-9 ]', ' ', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split()
def le(a):
    w = wave.open(a); assert w.getsampwidth() == 2, w.getsampwidth(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).mean(1) / 32768; sr = w.getframerate()
    k = max(1, round(sr / 16000)); x = np.convolve(x, np.ones(k) / k, 'same'); return np.interp(np.arange(0, len(x) / sr, 1 / 16000), np.arange(len(x)) / sr, x).astype(np.float32)
M = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
for i, s in enumerate(V):
    if i % n != k: continue
    t, txt, cena = min(F2, key=lambda f: abs(f[0] - s['t']))
    seg, _ = M.transcribe(le(B + '/pronta/' + s['arq']), language='pt', beam_size=5, condition_on_previous_text=False)
    ou = ' '.join(x.text.strip() for x in seg); r = difflib.SequenceMatcher(None, lim(txt), lim(ou)).ratio()
    print(f"{r:.2f} | {int(s['t'] // 60)}:{s['t'] % 60:04.1f} | {cena} | {s['q']} | {txt} | {ou}", flush=True)
