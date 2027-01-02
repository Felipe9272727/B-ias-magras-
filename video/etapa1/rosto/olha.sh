# olha.sh <escaneamento>: inventário do rosto com régua
set -e; A=$(dirname $0); $BLENDER -b --python-exit-code 7 -P $A/olha.py -- $1; python3 $A/grade.py $SAIDA; rm -f $SAIDA/cortes.npz
