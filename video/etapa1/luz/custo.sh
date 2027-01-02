# custo.sh: onde vai o tempo de cada quadro na cena integrada. uso: custo.sh <nome> <quadros> chave=valor...
L=$(cd "$(dirname "$0")" && pwd); bash "$L/traz.sh" || exit 3; N=$1; Q=$2; shift 2; nproc; D=$PH/_$N; mkdir -p $D
"$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$N saida=$D cena=luz/cena_a.py mov=cenaA.npz quadros=$Q formato=jpg refaz=1 "$@" > $D/log.txt 2>&1; S=$?
grep "QUADRO\|MEDIDA\|VARIACAO\|GRAOS\|MONTADO\|JUNTOS\|REACAO\|CENA PRONTA\|AVISO\|REBATE\|Error\|line " $D/log.txt | cut -c1-200; [ $S = 0 ] || tail -25 $D/log.txt; python3 "$L/etapas.py" $D/log.txt; python3 "$L/folha.py" "$SAIDA/$N.jpg" 3 2000 $(ls $D/q*.jpg); cp $D/q*.jpg "$SAIDA/"; exit $S
