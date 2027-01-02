# video_real.sh <endereco> <inicio s> <duracao s> <nome> [colunas, ex .3,.5,.7]     tira de 24 quadros e quimografos (a coluna ao longo do tempo) de um video livre, para medir a onda de verdade
cd "$PH"; curl -fsSL --retry 4 -A estudo-3d/1.0 -o v.bin "$1" || exit 3; rm -rf q; mkdir q; ffmpeg -v error -ss "$2" -t "$3" -i v.bin -vf fps=25,scale=960:-2 -q:v 3 q/%05d.jpg; ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of csv v.bin
python3 - "$4" "${5:-.3,.5,.7}" <<'P'
import glob, os, sys, numpy as np
from PIL import Image
S, n_, C = os.environ['SAIDA'], sys.argv[1], [float(c) for c in sys.argv[2].split(',')]; F = sorted(glob.glob('q/*.jpg')); n = len(F); print(n, 'quadros a 25 por segundo'); A = [Image.open(f).convert('RGB') for f in F]; w, h = A[0].size
L = [Image.fromarray(np.stack([np.asarray(a.crop((int(c * w) - 3, 0, int(c * w) + 3, h))).mean(1) for a in A]).transpose(1, 0, 2).astype(np.uint8)).resize((max(n, 900), h)) for c in C]; T = Image.new('RGB', (L[0].width, (h + 6) * len(L))); [T.paste(k, (0, i * (h + 6))) for i, k in enumerate(L)]; T.save(f'{S}/{n_}_kimo.jpg', quality=90)
P = A[::max(1, n // 24)][:24]; h2 = 480 * h // w; X = Image.new('RGB', (4 * 480, 6 * h2)); [X.paste(a.resize((480, h2)), (i % 4 * 480, i // 4 * h2)) for i, a in enumerate(P)]; X.save(f'{S}/{n_}_tira.jpg', quality=86)
P
