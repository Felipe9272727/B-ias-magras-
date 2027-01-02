# custo.sh: onde vai o tempo de cada quadro na cena integrada. Imagem mínima (320x180, 1 amostra): o que sobra é o custo fixo de montar o quadro
L=$(cd "$(dirname "$0")" && pwd); bash "$L/traz.sh" || exit 3; Q=${1:-352-357}; nproc; lscpu | grep "Model name"
r() { n=$1; shift; "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$n saida=$PH/_$n cena=luz/cena_a.py mov=cenaA.npz quadros=$Q formato=jpg refaz=1 "$@" 2>&1 | grep "QUADRO\|MEDIDA\|GRAOS\|MONTADO\|Error\|ERRO" | cut -c1-140; }
r fixo_persistente res=320x180 amostras=1
r fixo_sem_persistente res=320x180 amostras=1 persistente=0
r fixo_sem_desfoque res=320x180 amostras=1 desfoque=0
r inteiro_persistente res=960x540 amostras=16
r inteiro_sem_persistente res=960x540 amostras=16 persistente=0
