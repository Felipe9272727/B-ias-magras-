# antiga.sh <commit> <fotos...>: refaz fotos com a pele de um commit velho, no quadro da prova de hoje, para comparar
set -e
C=$1; shift; gh release download etapa1-insumos -p corpo_base_v0.blend -D $PH --clobber
git fetch -q --depth 1 origin $C 2>/dev/null || git fetch -q --unshallow origin
mkdir -p $PH/velha; for f in $(git ls-tree --name-only $C video/etapa1/pele/); do git show $C:$f > $PH/velha/$(basename $f); done
sed -i "s/larg \/ 1000, 100, float/larg \/ 1000, float(k.get('lente', 100)), float/" $PH/velha/prova.py
$BLENDER -b --python-exit-code 7 -P $PH/velha/prova.py -- "$@"
python3 - <<'P'
import glob, os
from PIL import Image
for f in glob.glob(os.environ['SAIDA'] + '/*.png'): Image.open(f).convert('RGB').save(f[:-3] + 'jpg', quality=92); os.remove(f)
P
