# veste.sh <corpo.blend> <esqueleto.json> <saida.blend> <sobe|nao|pronto> [fotos...]: veste o corpo em peças e fotografa (pronto = usa a saída que já está no release)
set -e
git fetch -q --depth 1 origin etapa1-corpo; for a in krav.py pose.py ajustes.json; do git show FETCH_HEAD:video/etapa1/corpo/$a > $PH/$a; done
E=$1; J=$2; O=$3; SOBE=$4; shift 4
if [ "$SOBE" = pronto ]; then gh release download etapa1-insumos -p "$O" -p "$J" -D $PH --clobber; else
gh release download etapa1-insumos -p "$E" -p "$J" -D $PH --clobber
$BLENDER -b --python-exit-code 7 -P video/etapa1/pele/veste.py -- $PH/$E $PH/$J $PH/$O; fi
if [ "$SOBE" = sobe ]; then gh release upload etapa1-insumos $PH/$O --clobber; fi
if [ "$1" = custo ]; then $BLENDER -b --python-exit-code 7 -P video/etapa1/pele/custo_v1.py -- $PH/$O $PH/$J $2
elif [ "$1" = fila ]; then shift; $BLENDER -b --python-exit-code 7 -P video/etapa1/pele/fila.py -- $PH/$O $PH/$J "$@"
elif [ $# != 0 ]; then $BLENDER -b --python-exit-code 7 -P video/etapa1/pele/prova_v1.py -- $PH/$O $PH/$J "$@"; fi
python3 - <<'P'
import glob, os
from PIL import Image
for f in glob.glob(os.environ['SAIDA'] + '/*.png'): Image.open(f).convert('RGB').save(f[:-3] + 'jpg', quality=92); os.remove(f)
P
