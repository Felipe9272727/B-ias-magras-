# ab_varios.sh <plano[:partes[:velho]]>...: vários planos da abertura, um atrás do outro, na mesma máquina; cada um na sua pasta
S=$SAIDA; P=$PH; c=0; for x in "$@"; do IFS=: read p n v <<< "$x"; export SAIDA=$S/$p$v PH=$P/$p$v; mkdir -p $SAIDA $PH; echo "==== $x"; bash video/etapa1/andar/ab_prova.sh $p 0 ${n:-1} $v || c=1; rm -rf $PH; done; exit $c
