# real.sh: o som de verdade dos videos reais de caranguejo que o estudo usou (so para medir, nao entra no filme)
cd "$(dirname "$0")"; C=$PH/cand; mkdir -p $C v
python3 -m venv --system-site-packages $PH/v; . $PH/v/bin/activate; pip install -q "numpy>=2" pillow transformers; pip install -q torch --index-url https://download.pytorch.org/whl/cpu
while read n u; do [ -z "$n" ] && continue; curl -fsSL --retry 3 -A "Mozilla/5.0" -o v/$n "$u" && ffmpeg -v error -i v/$n -vn -ar 48000 $C/$n.flac < /dev/null || echo "SEM SOM $n"; sleep 2; done < real.txt
python3 - $C <<'P'
import sys, glob, json, os
C = sys.argv[1]; json.dump({os.path.basename(p)[:-5]: dict(id=os.path.basename(p)[:-5], familia='real', licenca='-', autor='video real', titulo=os.path.basename(p)[:-5]) for p in sorted(glob.glob(C + '/*.flac'))}, open(C + '/fichas.json', 'w'))
P
python3 mede.py $C $SAIDA; cp $C/*.flac $SAIDA; du -sh $SAIDA
