# monta.sh: constrói o rosto e dá a olhada rápida. uso: bash rosto/monta.sh <versão> [vistas...]
set -e; A=$(dirname $0); V=$1; shift
gh api "repos/$GITHUB_REPOSITORY/contents/video/etapa1/corpo/krav.py?ref=8906c4c7e3d3899a7e282ad4f40b9c08fad34229" -H 'Accept: application/vnd.github.raw' > $PH/krav.py
bash $A/mede.sh monta.py -- $V
$BLENDER -b --python-exit-code 7 -P $A/ve.py -- $V "$@"
