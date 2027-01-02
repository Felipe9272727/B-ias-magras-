# prova.sh <saida.blend> <prova> [peso] [montar: pecas.npz cru.npz]: provas em cima do boneco que esta no release
N=corpo_esqueleto_${1##*_}; for i in $(seq 1 60); do gh release view etapa1-insumos --json assets -q ".assets[].name" | grep -qx "${N%.blend}.json" && break; sleep 20; done   # espera o boneco que outra maquina esta montando
 bash video/etapa1/corpo/prepara.sh "$1" "${N%.blend}.json" > /dev/null || exit 1
[ "$2" = rosto ] && { gh api "repos/$GITHUB_REPOSITORY/contents/video/etapa1/rosto/recorte.py?ref=etapa1-rosto" -H "Accept: application/vnd.github.raw" > $PH/rosto_recorte.py || exit 1; }
$BLENDER -b --python-exit-code 7 -P video/etapa1/corpo/provas.py -- "$PH/$1" "$PH/${N%.blend}.json" "$2" ${3:-perto}
