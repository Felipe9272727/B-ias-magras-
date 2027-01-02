# tudo.sh: constrói o rosto e fotografa na mesma máquina. uso: bash rosto/tudo.sh <versão> <vistas de ve.py separadas por + ou -> [fotos da prova.py...]
# o .blend fica fora do artefato (80 MB); quem sobe para o release é publica.sh
set -e; A=$(dirname $0); V=$1; W=$2; shift 2
gh api "repos/$GITHUB_REPOSITORY/contents/video/etapa1/corpo/krav.py?ref=8906c4c7e3d3899a7e282ad4f40b9c08fad34229" -H 'Accept: application/vnd.github.raw' > $PH/krav.py
bash $A/mede.sh monta.py -- $V
[ "$W" = "-" ] || $BLENDER -b --python-exit-code 7 -P $A/ve.py -- $V ${W//+/ }
[ $# -eq 0 ] || bash $A/prova.sh $V "$@"
mv $SAIDA/rosto_$V.blend $PH/ || true
