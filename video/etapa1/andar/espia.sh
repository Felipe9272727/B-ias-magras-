# espia.sh <N> <largura> <hora…>: quadros soltos do filme (câmeras provisórias, areia parada), para olhar antes de gastar máquina
set -e
A=video/etapa1/andar; N=$1; LG=$2; shift 2; export PYTHONDONTWRITEBYTECODE=1 PH=${PH:-$HOME/ph} CAMERAS=prova HORAS="$*"
. $A/insumos.sh
rm -f $C/reacao_altura.npz
gh release download etapa1-insumos -p $boneco -D $PH --clobber; gh release download etapa1-insumos -p andar_cenaA_v$N.npz -O $PH/c.npz --clobber
$BLENDER -b --python-exit-code 7 -P $A/cinza.py -- $PH/c.npz $E $C filme $PH/q 0 1 CY $LG $PH/$boneco perto argila | grep -v "^Fra:\|^Saved\|^ Time\|^Time\|^$"
cp $PH/q/*.jpg $SAIDA/
