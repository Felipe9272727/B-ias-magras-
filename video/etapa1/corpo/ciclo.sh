# ciclo.sh <pecas.npz> <saida.blend> <provas>: monta, guarda no release e ja prova na mesma maquina (a fila e dividida com os outros blocos)
bash video/etapa1/corpo/monta.sh "$1" "$2" tudo sobe || exit 1
bash video/etapa1/corpo/prova.sh "$2" "$3"
