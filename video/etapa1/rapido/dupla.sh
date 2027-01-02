# dupla.sh <nome> <lista> chave=valor...   as provas da lista e, na mesma máquina, o perfil do Cycles no quadro inteiro com 12 amostras
N=$1; A=$(cd "$(dirname "$0")" && pwd); bash "$A/provas.sh" "$@"; S=$?; shift 2; P=(); for a in "$@"; do case "$a" in recorte=*) ;; *) P+=("$a");; esac; done; bash "$A/perfil.sh" ${N}_perfil amostras=12 "${P[@]}"; exit $S
