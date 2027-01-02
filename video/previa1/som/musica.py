# musica.py <saida>: baixa as faixas de musica_lista.txt (Kevin MacLeod) e as da biblioteca do Scott Buckley, le a licenca na fonte, mede a curva de volume, o tom, os tambores e pergunta ao CLAP
import sys, os, re, json, html, subprocess, time, urllib.parse, numpy as np, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from folha import le, SR, junta
from monta_som import janela
from PIL import Image, ImageDraw
from ouvido import Ouvido
sai = sys.argv[1]; aqui = os.path.dirname(os.path.abspath(__file__)); os.makedirs('/tmp/m', exist_ok=True); H = {'User-Agent': 'Mozilla/5.0 (compatible; music-license-check)'}; F = []
km = {p['title']: p for p in requests.get('https://incompetech.com/music/royalty-free/pieces.json', timeout=60).json()}
for t in open(aqui + '/musica_lista.txt').read().splitlines():
    if t in km: F.append(dict(autor='Kevin MacLeod', titulo=t, url=km[t]['url'], licenca=km[t]['license'], pagina='https://incompetech.com/music/royalty-free/index.html?isrc=' + str(km[t]['isrc']), feel=km[t]['feel'], instr=km[t]['instruments']))
    else: print('nao achei', t)
base = 'https://www.scottbuckley.com.au/library/'
try:
    L = []
    for u in [base] + [f'{base}page/{k}/' for k in range(2, 9)]:
        r = requests.get(u, headers=H, timeout=60); print(u, r.status_code, len(r.text)); a = re.findall(r'href="(https://www\.scottbuckley\.com\.au/library/[a-z0-9\-]+/)"', r.text); L += [x for x in dict.fromkeys(a) if x not in L]; time.sleep(1.5)
        if not r.ok: break
    L = [u for u in L if not re.search(r'/(page|category|tag|feed|comments|wp-content|using-this-music|faq|about)/', u)]; print(len(L), 'paginas', L)
    for u in L[:130]:
        r = requests.get(u, headers=H, timeout=60); time.sleep(1); t = r.text; m = re.findall(r'https?://[^"\'\s]+?\.mp3', t); c = re.findall(r'(CC[- ]BY[^<]{0,60}|creativecommons\.org/licenses/[a-z\-]+/[0-9.]+)', t); d = re.search(r'<meta (?:name|property)="(?:og:)?description" content="([^"]*)"', t); ti = re.search(r'<title>([^<]*)', t)
        if m: F.append(dict(autor='Scott Buckley', titulo=html.unescape(ti.group(1)).split(' - ')[0].split(' – ')[0].strip(), url=m[0], licenca=' ; '.join(sorted(set(c)))[:200], pagina=u, feel=html.unescape(d.group(1))[:200] if d else '', instr=''))
except Exception as e: print('SB falhou', repr(e))
print(len(F), 'faixas')
P = ['slow majestic orchestral music with low strings', 'deep solemn cello and double bass', 'grand cinematic music opening wide', 'mysterious quiet ambient music', 'sad slow piano music', 'warm hopeful orchestral music', 'scary horror music', 'aggressive action music with drums', 'music with a steady drum beat', 'cheap synthesizer midi music', 'peaceful curious light music', 'a choir singing softly', 'a person singing lyrics', 'electronic synthesizer pad']
O = Ouvido(P); T = []; K = 'C C# D D# E F F# G G# A A# B'.split(); MA = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]); MI = np.array([6.33, 2.68, 3.52, 5.38, 2.6, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
for k, f in enumerate(F):
    p = f'/tmp/m/{k:03d}.mp3'
    try:
        r = requests.get(f['url'].replace('http://', 'https://'), headers=H, timeout=240); r.raise_for_status(); open(p, 'wb').write(r.content); x = le(p, 1, dur=420)
    except Exception as e: print('FALHOU', f['titulo'], repr(e)[:120]); continue
    f['n'] = k; f['dur'] = round(len(x) / SR, 1); q = -.691 + 10 * np.log10(janela(x, 3, 1) + 1e-12); f['curva'] = [round(float(v), 1) for v in q]; n = 16384; W = np.hanning(n); c = np.zeros(12); fr = np.fft.rfftfreq(n, 1 / SR); ok = (fr > 60) & (fr < 2000); pc = (np.round(12 * np.log2(np.maximum(fr, 1) / 440)) + 9).astype(int) % 12; ce = []
    for i in range(0, len(x) - n, n): X = np.abs(np.fft.rfft(x[i:i + n] * W)) ** 2; c += np.bincount(pc[ok], np.sqrt(X[ok]), 12); ce.append((X * fr).sum() / (X.sum() + 1e-12))
    z = [(np.corrcoef(c, np.roll(M, t))[0, 1], K[t] + m) for M, m in ((MA, ''), (MI, 'm')) for t in range(12)]; z.sort(reverse=True); f['tom'] = z[0][1] + '/' + z[1][1]; f['centro'] = int(np.median(ce))
    e = np.array([np.sqrt((x[i:i + 960] ** 2).mean()) for i in range(0, len(x) - 960, 480)]); d = np.maximum(0, np.diff(20 * np.log10(e + 1e-5))); f['ataques'] = round(float(((d[1:-1] > 4) & (d[1:-1] >= d[:-2]) & (d[1:-1] > d[2:])).sum() / f['dur']), 2); f['notas'] = O.ouve(x)[2]; T.append(f); print(f['titulo'], f['dur'], f['tom'], f['ataques'], flush=True)
json.dump(T, open(sai + '/musicas.json', 'w'), ensure_ascii=False)
w = 620; R = []
for f in T:
    im = Image.new('RGB', (w, 92), 'white'); g = ImageDraw.Draw(im); b = f['notas']; top = sorted(b, key=lambda k: -b[k])[:3]; g.text((4, 2), f"{f['n']} {f['autor'][0]} {f['titulo'][:44]} {f['dur']:.0f}s tom {f['tom']} centro {f['centro']} ataques {f['ataques']}", fill='black'); g.text((4, 14), ' | '.join(f'{k[:34]} {b[k]:.2f}' for k in top), fill='#444')
    for s in range(0, int(f['dur']), 30): X = 4 + s * (w - 8) / 420; g.line((X, 28, X, 90), fill='#ddd'); g.text((X + 1, 80), str(s), fill='#999')
    for s, v in enumerate(f['curva']): X = 4 + s * (w - 8) / 420; h = max(0, min(58, (v + 50) * 1.4)); g.line((X, 90 - h, X, 90), fill='#2266aa')
    R.append(im)
for z in range(0, len(R), 40): junta(R[z:z + 40], 2, f'{sai}/musicas_{z // 40}.jpg', q=82)
open(sai + '/musicas.tsv', 'w').write('\n'.join('\t'.join(map(str, [f['n'], f['autor'], f['titulo'], f['dur'], f['tom'], f['centro'], f['ataques'], round(max(f['curva']) - np.percentile(f['curva'], 10), 1), f['licenca'], ' '.join(f"{k.split()[0]}_{k.split()[1]}={v:.2f}" for k, v in f['notas'].items()), f['feel'], f['pagina'], f['url']])) for f in T))
