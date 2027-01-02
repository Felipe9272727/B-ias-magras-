# fila.sh <largura> <altura> <amostras> <luz> <azimute> [clareza]
set -e
gh release download etapa1-insumos -p corpo_base_v0.blend -D $PH --clobber
$BLENDER -b --python-exit-code 7 -P video/etapa1/pele/fila.py -- "$@"
python3 -c "
import os; from PIL import Image
f = os.environ['SAIDA'] + '/fila.png'; Image.open(f).convert('RGB').save(f[:-3] + 'jpg', quality=92); os.remove(f)"
