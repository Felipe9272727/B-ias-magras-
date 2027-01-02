# foto.sh <fotos...>: baixa o corpo, roda prova.py e deixa só JPG
set -e
gh release download etapa1-insumos -p corpo_base_v0.blend -D $PH --clobber
$BLENDER -b --python-exit-code 7 -P video/etapa1/pele/prova.py -- "$@"
python3 - <<'P'
import glob, os
from PIL import Image
for f in glob.glob(os.environ['SAIDA'] + '/*.png'): Image.open(f).convert('RGB').save(f[:-3] + 'jpg', quality=92); os.remove(f)
P
