# junto.sh <versão> <fotos...>: uma máquina só: constrói o rosto, testa a emenda nos três pesos e fotografa. corpo: variável CORPO (padrão v4)
set -e; A=$(dirname $0); V=$1; shift; bash $A/encaixe_teste.sh $V; mv $PH/rosto_$V.blend $SAIDA/; bash $A/prova.sh $V "$@"; mv $SAIDA/rosto_$V.blend $PH/
