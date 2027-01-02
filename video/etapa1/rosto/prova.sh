# prova.sh: fotos do rosto com a pele e a luz da praia. uso: bash rosto/prova.sh <versão> <foto:chaves>...   (o rosto vem do release, ou de $SAIDA se acabou de ser montado)
set -e; A=$(dirname $0); V=$1; R=repos/$GITHUB_REPOSITORY/contents/video/etapa1; PE=${PELE:-7a7e99897f8f6a285cea79b220414d15f93459d9}; CO=8906c4c7e3d3899a7e282ad4f40b9c08fad34229
pega() { gh api "$R/$1?ref=$2" -H 'Accept: application/vnd.github.raw' > $PH/$(basename $1); }
pega corpo/krav.py $CO; for f in pele.py cena.py bruto.py cerdas_raiz.json; do pega pele/$f $PE; done
I=(); [ -f $SAIDA/rosto_$V.blend ] || I=(rosto_$V.blend rosto_recorte_$V.npz)
[ -f $SAIDA/rosto_esqueleto.json ] || cp $A/rosto_esqueleto.json $PH/
bash $A/mede.sh prova.py "${I[@]}" -- "$@"
