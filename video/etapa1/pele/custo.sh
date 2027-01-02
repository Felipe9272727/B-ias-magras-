set -e
gh release download etapa1-insumos -p corpo_base_v0.blend -D $PH --clobber
$BLENDER -b --python-exit-code 7 -P video/etapa1/pele/custo.py -- "$@"
