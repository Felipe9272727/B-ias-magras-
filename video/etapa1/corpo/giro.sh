# giro.sh <corpo.blend> <esqueleto.json> <movimento.npz> mede|fotos|varre ...: material do release e cameras travadas da LUZ
set -e
bash video/etapa1/corpo/prepara.sh "$1" "$2" "$3" > /dev/null; L=$PH/_luz_corpo
git clone -q --filter=blob:none --no-checkout -b etapa1-luz "https://github.com/$GITHUB_REPOSITORY.git" "$L"; (cd "$L" && git sparse-checkout set --no-cone /video/etapa1/luz/ /video/etapa1/cena_a/ && git checkout -q -f ${LUZ:-4b5fc56}); export PYTHONPATH=$L/video/etapa1/luz:$PYTHONPATH LUZ_PY=$L/video/etapa1/luz
b=$PH/$1 e=$PH/$2 m=$PH/$3; shift 3; $BLENDER -b --python-exit-code 7 -P video/etapa1/corpo/giro.py -- "$b" "$e" "$m" "$@"
