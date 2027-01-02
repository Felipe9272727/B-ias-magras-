# mede.sh: prepara scipy, pillow e a base do corpo, e roda o script pedido. uso: bash rosto/mede.sh <script.py> [insumo...] -- [argumentos]
set -e; A=$(dirname $0); S=$1; shift; I=(); while [ $# -gt 0 ] && [ "$1" != "--" ]; do I+=("$1"); shift; done; [ $# -gt 0 ] && shift
PY=$(command ls -d $HOME/blender/4.2/python/bin/python3.* | grep -v config | head -1); $PY -m ensurepip > /dev/null 2>&1 || true
$PY -m pip install -q --no-deps --target $PH/pip scipy==1.14.1 pillow==10.4.0 2>&1 | tail -1 || true
for a in corpo_base_v0.blend corpo_base_v0.npz "${I[@]}"; do gh release download etapa1-insumos -p "$a" -D $PH --clobber; done
$BLENDER -b --python-exit-code 7 -P $A/$S -- "$@"
