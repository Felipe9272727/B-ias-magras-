# pronta.sh <versão> <fotos...>: mede a haste tombando (mira.py) e fotografa com o rosto do release sobre o corpo já vestido pela PELE (pele_krav_v9.blend)
set -e; A=$(dirname $0); while [[ $1 == *=* && $1 != *:* ]]; do export "$1"; shift; done; V=$1; shift; export PRONTA=${PRONTA-pele_krav_v9.blend} PELE=${PELE:-dbae838d5f25157c8ce0deb4fc1d5a0ab98e40e5}
gh api "repos/$GITHUB_REPOSITORY/contents/video/etapa1/corpo/krav.py?ref=4042c3ca6ee9cf2925c1cff7c1a7ae23a090710b" -H 'Accept: application/vnd.github.raw' > $PH/krav.py
[ -n "$SEM_MIRA" ] || { cp $A/rosto_esqueleto.json $PH/; bash $A/mede.sh mira.py rosto_$V.blend corpo_esqueleto_v8.json -- $V; }
bash $A/prova.sh $V "$@"
