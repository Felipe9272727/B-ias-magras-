# video real de referencia (Commons, CC0 e CC BY): tira de quadros e kimografo de uma coluna, para comparar com a nossa onda
cd "$PH"; A='estudo-3d/1.0'
curl -fsSL --retry 4 -A "$A" -o a.webm 'https://upload.wikimedia.org/wikipedia/commons/1/14/Plage_d%27Isola_Rossa_-_2017_-_vagues.webm'; sleep 5
curl -fsSL --retry 4 -A "$A" -o b.webm 'https://upload.wikimedia.org/wikipedia/commons/2/29/Waves_waving_at_Apollo_Beach_%28Canaveral_National_Seashore%2C_Florida%2C_GEDC7077%29.webm'
mkdir -p qa qb; ffmpeg -v error -ss 0 -t 14 -i a.webm -vf fps=25,scale=960:-2 -q:v 3 qa/%04d.jpg; ffmpeg -v error -ss 20 -t 24 -i b.webm -vf fps=25,scale=960:-2 -q:v 3 qb/%04d.jpg
python3 - <<'P'
import os, glob, numpy as np
from PIL import Image
S = os.environ['SAIDA']
for k in 'ab':
    F = sorted(glob.glob(f'q{k}/*.jpg')); n = len(F); print(k, n); K = np.stack([np.asarray(Image.open(f).convert('RGB'))[:, 476:484].mean(1) for f in F]).transpose(1, 0, 2); Image.fromarray(K.astype(np.uint8)).save(f'{S}/kimo_{k}.jpg', quality=90)
    P = F[::max(1, n // 24)][:24]; w, h = Image.open(P[0]).size; w2, h2 = 480, 480 * h // w; X = Image.new('RGB', (4 * w2, 6 * h2))
    for i, f in enumerate(P): X.paste(Image.open(f).resize((w2, h2)), (i % 4 * w2, i // 4 * h2))
    X.save(f'{S}/tira_{k}.jpg', quality=86)
P
