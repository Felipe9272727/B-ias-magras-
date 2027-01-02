# novo.sh <versão> <fotos...>: o mesmo que tudo.sh, com a pele mais nova publicada no ramo etapa1-pele
set -e; export PELE=${PELE:-dbae838d5f25157c8ce0deb4fc1d5a0ab98e40e5}; V=$1; shift; bash $(dirname $0)/tudo.sh $V - "$@"
