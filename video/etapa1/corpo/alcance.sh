# alcance.sh <esqueleto.json> <movimento.npz>
for f in "$1" "$2"; do gh release download etapa1-insumos -R "$GITHUB_REPOSITORY" -p "$f" -D "$PH" --clobber || exit 1; done; python3 video/etapa1/corpo/alcance.py "$PH/$1" "$PH/$2"
