# encaixe_teste.sh <versão>: constrói o rosto e testa a emenda com o corpo articulado v1
set -e; export CORPO=${CORPO:-v4}; A=$(dirname $0); V=$1; gh api "repos/$GITHUB_REPOSITORY/contents/video/etapa1/corpo/krav.py?ref=${KRAV:-cff220384d4d43d3585a7ede03de6bbc468cf709}" -H 'Accept: application/vnd.github.raw' > $PH/krav.py
[ -f $SAIDA/rosto_$V.blend ] || bash $A/mede.sh monta.py -- $V
bash $A/mede.sh encaixe_teste.py corpo_krav_$CORPO.blend corpo_esqueleto_$CORPO.json -- $V; mv $SAIDA/rosto_$V.blend $PH/
