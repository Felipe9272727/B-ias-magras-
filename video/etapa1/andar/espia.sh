# espia.sh <N do npz no release> <t> [t…]: quadros soltos do filme em 1280, para olhar antes de gastar máquina
set -e
A=video/etapa1/andar; N=$1; shift; export PYTHONDONTWRITEBYTECODE=1 PH=${PH:-$HOME/ph}
. $A/insumos.sh
gh release download etapa1-insumos -p $boneco -D $PH; gh release download etapa1-insumos -p andar_cenaA_v$N.npz -O $PH/c.npz
for t in "$@"; do
  $BLENDER -b --python-exit-code 7 -P $A/cinza.py -- $PH/c.npz $E $C filme $PH/q $t $t CY 1280 $PH/$boneco perto argila | grep -v "^Fra:\|^Saved\|^ Time\|^Time\|^$"
done
cp $PH/q/*.jpg $SAIDA/
