# prova.sh <saida.blend> <prova> [peso] [montar: pecas.npz cru.npz]: provas em cima do boneco que esta no release
N=corpo_esqueleto_${1##*_}; bash video/etapa1/corpo/prepara.sh "$1" "${N%.blend}.json" > /dev/null || exit 1
case "$2" in *rosto*) { gh api "repos/$GITHUB_REPOSITORY/contents/video/etapa1/rosto/recorte.py?ref=etapa1-rosto" -H "Accept: application/vnd.github.raw" > $PH/rosto_recorte.py || exit 1; };; esac
for q in $(case "$2" in *:*) echo "$2";; *) echo "${2//,/ }";; esac); do $BLENDER -b --python-exit-code 7 -P video/etapa1/corpo/provas.py -- "$PH/$1" "$PH/${N%.blend}.json" "$q" ${3:-perto} || exit 1; done
