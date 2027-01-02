# prova.sh <saida.blend> <prova> [peso] [montar: pecas.npz cru.npz]: provas em cima do boneco que esta no release
N=corpo_esqueleto_${1##*_}; bash video/etapa1/corpo/prepara.sh "$1" "${N%.blend}.json" > /dev/null || exit 1
$BLENDER -b --python-exit-code 7 -P video/etapa1/corpo/provas.py -- "$PH/$1" "$PH/${N%.blend}.json" "$2" ${3:-perto}
