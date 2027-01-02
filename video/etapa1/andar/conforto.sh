# conforto.sh <lado> <hora…>: o mapa de conforto do braço, na nuvem, uma hora por processador
set -e
A=video/etapa1/andar; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 PH=${PH:-$HOME/ph}; . $A/insumos.sh; rm -f $C/reacao_altura.npz; export PYTHONPATH=$PWD/$A:$C; L=$1; shift
for h in "$@"; do python3 $A/conforto.py $E $C $L $h 10 > $SAIDA/conforto_${L}_$h.txt 2>&1 & done; wait; cat $SAIDA/conforto_${L}_*.txt
