# prova.sh: fotos do rosto com a pele e a luz da praia. uso: bash rosto/prova.sh <versão> <foto:chaves>...   (o rosto vem do release, ou de $SAIDA se acabou de ser montado)
set -e; A=$(dirname $0); V=$1; R=repos/$GITHUB_REPOSITORY/contents/video/etapa1; PE=${PELE:-af37ee26578b7aa27b89ee5ff7d91228af51cca9}; CO=${KRAV:-1e0dff738adf57bfa5a86f60bfb9c39f240832f1}; export CORPO=${CORPO:-v4}
pega() { gh api "$R/$1?ref=$2" -H 'Accept: application/vnd.github.raw' > $PH/$(basename $1); }
pega corpo/krav.py $CO; for f in pele.py cena.py bruto.py cerdas_raiz.json; do pega pele/$f $PE; done
I=(corpo_krav_$CORPO.blend corpo_esqueleto_$CORPO.json); [ -f $SAIDA/rosto_$V.blend ] || I+=(rosto_$V.blend rosto_recorte_$V.npz)
[ -f $SAIDA/rosto_esqueleto.json ] || cp $A/rosto_esqueleto.json $PH/
bash $A/mede.sh prova.py "${I[@]}" -- "$@"
