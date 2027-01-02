# encaixe_teste.sh <versão>: constrói o rosto e testa a emenda com o corpo articulado v1
set -e; export CORPO=${CORPO:-v8}; A=$(dirname $0); V=$1; gh api "repos/$GITHUB_REPOSITORY/contents/video/etapa1/corpo/krav.py?ref=${KRAV:-4042c3ca6ee9cf2925c1cff7c1a7ae23a090710b}" -H 'Accept: application/vnd.github.raw' > $PH/krav.py
[ -f $SAIDA/rosto_$V.blend ] || bash $A/mede.sh monta.py -- $V
bash $A/mede.sh encaixe_teste.py corpo_krav_$CORPO.blend corpo_esqueleto_$CORPO.json -- $V; mv $SAIDA/rosto_$V.blend $PH/
