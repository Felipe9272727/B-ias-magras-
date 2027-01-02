# folga.sh: o bicho cabe no quadro o plano inteiro? Mede a distância dele às bordas em P1 a P4, a cada 3 quadros. Obrigatório para toda câmera ou movimento novo. Não renderiza nada
L=$(cd "$(dirname "$0")" && pwd); bash "$L/traz.sh" || exit 3; C=$(awk '$1=="boneco"{print $2}' "$L/blocos.txt")
"$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=folga saida=$SAIDA cena=luz/cena_a.py mov=cenaA.npz corpo=$C quadros=1 folga=3 "$@" 2>&1 | grep "FOLGA\|Error\|line "; exit ${PIPESTATUS[0]}
