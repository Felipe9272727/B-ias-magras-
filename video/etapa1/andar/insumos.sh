# insumos.sh: traz para $PH o que é dos outros blocos, nos commits de versoes.txt e em nenhum outro. Motor e prova leem daqui. Usar com ". insumos.sh"
. $A/versoes.txt
pega() { git fetch -q --depth 1 origin $1 && git archive $1 $2 | tar x -C $3; }
pega $chao video/etapa1/chao $PH; pega $luz video/etapa1/luz $PH; pega $cena video/etapa1/cena_a $PH; pega $corpo video/etapa1/corpo .
echo "VERSOES chao ${chao:0:7} luz ${luz:0:7} corpo ${corpo:0:7} $boneco"
C=$PH/video/etapa1/chao; E=$A/esqueleto_krav.json
