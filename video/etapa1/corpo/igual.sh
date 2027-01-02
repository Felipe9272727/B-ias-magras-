# igual.sh <a.blend> <b.blend>
for f in "$1" "$2"; do gh release download etapa1-insumos -R "$GITHUB_REPOSITORY" -p "$f" -D "$PH" --clobber || exit 1; done; $BLENDER -b --python-exit-code 7 -P video/etapa1/corpo/igual.py -- "$PH/$1" "$PH/$2"
