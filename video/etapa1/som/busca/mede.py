# mede.py <pasta com flac e fichas.json> <saida>: mede cada candidato, pergunta a dois ouvidos de maquina (AST e CLAP) e desenha as folhas
import sys, os, json, glob, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from folha import SR, le, db, faixa, junta
from acha import alto, rms, toques
from ouvido import Ouvido
pasta, saida = sys.argv[1:3]; ficha = json.load(open(f'{pasta}/fichas.json')); so = sys.argv[3].split(',') if len(sys.argv) > 3 else None
FX = [20, 120, 500, 2000, 6000, 12000, 20000]

def mede(x):
    r = db(rms(x, 960)); q = np.argsort(r)[:max(1, len(r) // 10)]; n = 4096; f = np.fft.rfftfreq(n, 1 / SR); W = np.hanning(n)
    def esp(idx): P = np.mean([np.abs(np.fft.rfft(x[i:i + n] * W, n) * 2 / W.sum()) ** 2 for i in idx if i + n <= len(x)] or [np.zeros(n // 2 + 1)], 0); return P
    Pq = esp([k * 960 for k in q[:200]]); Pt = esp(range(0, max(1, len(x) - n), max(n, len(x) // 300))); fx = lambda P: [round(10 * np.log10(P[(f >= a) & (f < b)].sum() + 1e-14)) for a, b in zip(FX, FX[1:])]
    zum = max((10 * np.log10(Pq[np.abs(f - h) < 9].max() / (np.median(Pq[(np.abs(f - h) > 15) & (np.abs(f - h) < 45)]) + 1e-18) + 1e-9) for h in (50, 60, 100, 120, 150, 180)), default=0)
    g = lambda a, b: 10 * np.log10(Pt[(f >= a) & (f < b)].mean() + 1e-16); corte = g(13000, 14500) - g(17500, 19500)
    T, chao = toques(x); s1 = db(rms(x, SR)) if len(x) > 2 * SR else r
    m = dict(dur=round(len(x) / SR, 1), pico=round(float(db(np.abs(x).max())), 1), snr=round(float(np.percentile(r, 99.5) - np.percentile(r, 5))), fundo=round(float(np.percentile(r, 5))), varia=round(float(s1.std()), 1), fundo_faixas=fx(Pq), tudo_faixas=fx(Pt), zumbido=round(float(zum)), corte_agudo=round(float(corte)), toques=len(T))
    if len(T): M = np.median(T, 0); m.update(por_s=round(len(T) / m['dur'], 1), subida_ms=int(M[1]), queda_ms=int(M[2]), centro_hz=int(M[3]), grave=round(float(M[4]), 2), acima_fundo=int(M[5]))
    return m

ids = [i for i in ficha if os.path.exists(f'{pasta}/{i}.flac') and (not so or ficha[i]['familia'] in so)]; AU = {}
for i in ids:
    p = f'{pasta}/{i}.flac'; j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', p], capture_output=True, text=True).stdout)['streams'][0]
    x = le(p, 1, dur=600); AU[i] = x; ficha[i].update(orig=f"{j['sample_rate']} Hz {j['channels']}c {j.get('bits_per_raw_sample', '?')}b", **mede(x) if len(x) > 4800 else dict(dur=0))

P = ['a small crab walking on dry sand', 'an insect or tiny animal scuttling', 'fingers tapping lightly on sand', 'a person walking on sand', 'a person walking on gravel', 'sand being poured', 'sand trickling down', 'digging in sand', 'crunching dry leaves', 'crumpling paper', 'plastic bag crinkling', 'cracking a nut shell', 'cracking an egg shell', 'seashells clicking together', 'stones hitting each other', 'tapping on a hard surface', 'scraping a stone', 'creaking', 'soft wind in dry grass', 'wind noise on a microphone', 'distant ocean surf', 'a small wave washing on a sandy beach', 'big waves crashing', 'foam bubbles popping', 'a fizzy drink', 'rain', 'fire crackling', 'people talking', 'birds singing', 'insects buzzing', 'car traffic', 'an airplane', 'music', 'an electronic synthesizer', 'white noise', 'footsteps on wood', 'writing with a pencil']
O = Ouvido(P); longos = open(f'{saida}/minutos.tsv', 'w')
for i in ids:
    if len(AU[i]) > 4800: a, c, _ = O.ouve(AU[i]); ficha[i]['ast'] = [f'{k} {v:.2f}' for k, v in a]; ficha[i]['clap'] = [f'{k} {v:.2f}' for k, v in c]
    if len(AU[i]) > 40 * SR and os.environ.get('MINUTOS'):
        K, R = O.minutos(AU[i]); longos.write(f'{i} {ficha[i]["titulo"][:50]}\n  s\t' + '\t'.join(K) + '\n' + '\n'.join('  ' + '\t'.join(map(str, r)) for r in R) + '\n'); longos.flush()

fam = {}
for i in ids: fam.setdefault(ficha[i]['familia'], []).append(i)
for f, I in fam.items():
    for z in range(0, len(I), 16):
        T = []
        for i in I[z:z + 16]:
            c = ficha[i]; x = AU[i]; x = x[:int(os.environ.get('ATE', 60)) * SR]
            T.append(faixa(x, 990, f'{i} {c["licenca"]} {c["titulo"][:70]}', [f'{c["autor"][:20]} {c.get("dur")}s {c["orig"]} pico {c.get("pico")} fundo {c.get("fundo")} dif {c.get("snr")} varia {c.get("varia")} | toques {c.get("toques")} ({c.get("por_s")}/s) sobe {c.get("subida_ms")} cai {c.get("queda_ms")} ms centro {c.get("centro_hz")} Hz grave {c.get("grave")} acima {c.get("acima_fundo")}', 'AST ' + ', '.join(c.get('ast', [])[:4]) + ' | CLAP ' + ', '.join(c.get('clap', [])[:3])]))
        print(f, z, junta(T, 2, f'{saida}/{f}_{z // 16}.jpg', q=80), flush=True)
with open(f'{saida}/medidas.tsv', 'w') as s:
    K = ['familia', 'id', 'licenca', 'autor', 'titulo', 'orig', 'dur', 'pico', 'snr', 'fundo', 'varia', 'zumbido', 'corte_agudo', 'toques', 'por_s', 'subida_ms', 'queda_ms', 'centro_hz', 'grave', 'acima_fundo', 'fundo_faixas', 'tudo_faixas', 'ast', 'clap']; s.write('\t'.join(K) + '\n')
    for i in ids: s.write('\t'.join(str(ficha[i].get(k, '')) for k in K) + '\n')
json.dump({i: ficha[i] for i in ids}, open(f'{saida}/medidas.json', 'w'), ensure_ascii=False)
