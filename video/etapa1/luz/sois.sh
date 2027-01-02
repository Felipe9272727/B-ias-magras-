# sois.sh <nome> <quadro> <azimute do sol> ...: o mesmo quadro com o sol em outros lugares (só para escolher a luz)
L=$(cd "$(dirname "$0")" && pwd); bash "$L/traz.sh" || exit 3; N=$1; Q=$2; shift 2; C=$(awk '$1=="boneco"{print $2}' "$L/blocos.txt")
for a in "$@"; do "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$N saida=$SAIDA/$N prefixo=s${a}_ cena=luz/cena_a.py mov=cenaA.npz corpo=$C quadros=$Q res=960x540 amostras=24 azimute=$a 2>&1 | grep "QUADRO\|Error\|LUZ\|line \|ESCONDE" | cut -c1-260; done
