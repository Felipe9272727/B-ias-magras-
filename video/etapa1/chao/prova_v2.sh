# refaz as conchas e, na mesma máquina, fotografa a cena montada com elas
set -e
aqui=$(cd "$(dirname "$0")" && pwd); bash $aqui/coisas_traz.sh; cd $aqui; CHAO_SEM_REACAO=1 $BLENDER -b --python-exit-code 7 -P $aqui/foto.py -- "$@"
