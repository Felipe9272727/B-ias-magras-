# mesma simulação para experimentar: o quinto argumento troca medidas só neste ensaio (veja TROCA em buraco.py). Com `guarda` no sexto, o resultado vai para o release com o nome do ensaio
export TROCA="$5"; [ "$6" = guarda ] || export SEM_RELEASE=1; bash "$(dirname "$0")/buraco.sh" "$1" "$2" "$3" "$4"
