# novo.sh <versão> <fotos...>: o mesmo que tudo.sh, com a pele mais nova publicada no ramo etapa1-pele
set -e; export PELE=${PELE:-128579e224f23927c8463ecd3c83e08b9f850c9b}; V=$1; shift; bash $(dirname $0)/tudo.sh $V - "$@"
