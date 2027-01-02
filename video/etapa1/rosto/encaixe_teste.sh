# encaixe_teste.sh <versão>: constrói o rosto e testa a emenda com o corpo articulado v1
set -e; A=$(dirname $0); V=$1; gh api "repos/$GITHUB_REPOSITORY/contents/video/etapa1/corpo/krav.py?ref=ae38f402e1b5b8a55f9dd586a0882bdf7a60fe25" -H 'Accept: application/vnd.github.raw' > $PH/krav.py
[ -f $SAIDA/rosto_$V.blend ] || bash $A/mede.sh monta.py -- $V
bash $A/mede.sh encaixe_teste.py corpo_krav_v1.blend corpo_esqueleto_v1.json -- $V; mv $SAIDA/rosto_$V.blend $PH/
