# mesma simulação, sem guardar no release: para experimentar. O quinto argumento troca medidas só neste ensaio (veja TROCA em buraco.py)
export TROCA="$5"; SEM_RELEASE=1 bash "$(dirname "$0")/buraco.sh" "$1" "$2" "$3" "$4"
