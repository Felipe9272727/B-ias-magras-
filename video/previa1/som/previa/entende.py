# entende.py <mistura.mp3> <pasta da voz> <saida>: um programa de transcricao ouve cada fala limpa e a mesma fala dentro da mistura; palavra que some na mistura e palavra coberta
import sys, json, os, re, subprocess, difflib, unicodedata
import numpy as np
from faster_whisper import WhisperModel
mix, pv, sai = sys.argv[1:4]; C = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/cortes.json')); m = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8')
def le(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
def ouve(x): return ' '.join(s.text.strip() for s in m.transcribe(np.concatenate([np.zeros(4800, np.float32), x, np.zeros(4800, np.float32)]), language='pt', beam_size=5, condition_on_previous_text=False)[0])
P = lambda s: re.findall(r'[a-z0-9]+', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
M = le(mix); T = E = 0; R = []
for f in C['falas']:
    a = ouve(le(f'{pv}/{f["arq"]}')); b = ouve(M[int(f['ini'] * 16000):int((f['fim'] + .1) * 16000)]); p, q = P(a), P(b); o = [x for x in difflib.SequenceMatcher(None, p, q, False).get_opcodes() if x[0] != 'equal']; e = sum(max(x[2] - x[1], x[4] - x[3]) for x in o); T += len(p); E += e
    R += [f"{f['ini']:6.1f} s  {len(p):3d} palavras, {e} diferentes" + ''.join(f"\n          limpa: {' '.join(p[x[1]:x[2]]) or '-'} | mistura: {' '.join(q[x[3]:x[4]]) or '-'}" for x in o) + f"\n          {b}"]
R += [f'TOTAL {T} palavras, {E} diferentes ({100 * E / T:.1f}%)']; print('\n'.join(R)); open(sai + '/entende.txt', 'w').write('\n'.join(R) + '\n')
