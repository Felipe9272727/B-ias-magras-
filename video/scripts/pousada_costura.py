"""costura: filme de uma corrida anterior + cenas novas = filme novo, sem renderizar o resto
Uso: pousada_costura.py <filme antigo> <roteiro antigo> <roteiro novo> <cenas trocadas, com vírgula> <pasta com parte-*/r_*.mp4>
Escreve <pasta>/parte-costura/c_000000.mp4 ... na ordem do filme e apaga os remendos soltos."""
import glob, json, os, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
velho, rv, rn, tr, D = sys.argv[1:6]; S = set(tr.strip().split(',')); q = lambda x: round(x * 60)
A = {c['id']: c for c in json.load(open(rv))['cenas']}; N = json.load(open(rn))['cenas']; tot = max(q(c['t'] + c['d']) for c in N)
conta = lambda p: int(sp.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p], capture_output=True, text=True, check=True).stdout.strip().split(',')[0])
novos = {}
for p in sorted(glob.glob(f'{D}/parte-*/r_*.mp4')):
    a = int(os.path.basename(p)[2:8]); n = conta(p); print('novo', p, a, n)
    for k in range(n): novos[a + k] = (p, k)
L = []  # um por quadro: (arquivo, quadro)
for c in N:
    a, b = q(c['t']), q(c['t'] + c['d'])
    if c['id'] in S:
        f = [k for k in range(a, b) if k not in novos]
        if f: sys.exit(f"faltam {len(f)} quadros novos em {c['id']}")
        L += [novos[k] for k in range(a, b)]
    else:
        v = A.get(c['id'])
        if not v: sys.exit(f"{c['id']} não existe no filme antigo: coloque na lista")
        if abs(v['d'] - c['d']) > 0.02: sys.exit(f"{c['id']} mudou de duração ({v['d']} para {c['d']}): coloque na lista")
        va, vb = q(v['t']), q(v['t'] + v['d']); L += [(velho, min(vb - 1, va + k)) for k in range(b - a)]
assert len(L) == tot, (len(L), tot)
G = []
for p, k in L:
    if G and G[-1][0] == p and G[-1][1] + G[-1][2] == k and G[-1][2] < 1500: G[-1][2] += 1
    else: G.append([p, k, 1])
os.makedirs(f'{D}/parte-costura', exist_ok=True); print(len(G), 'pedaços,', tot, 'quadros')
def corta(x):
    i, (p, a, n) = x; s = f'{D}/parte-costura/c_{i:06d}.mp4'
    sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{max(0, a - 0.5) / 60:.6f}', '-i', p, '-frames:v', str(n), '-vf', 'setpts=N/60/TB', '-r', '60', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-g', '120', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '15360', '-an', s], check=True)
    m = conta(s); assert m == n, (s, p, a, n, m); return n
with ThreadPoolExecutor(4) as ex: print('costurado:', sum(ex.map(corta, enumerate(G))), 'quadros')
for p in glob.glob(f'{D}/parte-*/r_*.mp4'): os.remove(p)
