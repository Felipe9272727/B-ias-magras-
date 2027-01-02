# maos.sh <aponta> <inclina> <cai> [começo fim voltas]: só as mãos nas puxadas, na nuvem, somando tantos graus ao jeito da mão
set -e
A=video/etapa1/andar; export PYTHONDONTWRITEBYTECODE=1 PH=${PH:-$HOME/ph}; . $A/insumos.sh
rm -f $C/reacao_altura.npz; export PYTHONPATH=$PWD/$A:$C JEITO_MAIS="$1 $2 $3"; shift 3
python3 $A/maos.py $E $C "$@" 2>&1 | tee $SAIDA/maos.txt
