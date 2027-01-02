# perfil.sh <nome> chave=valor...   quanto cada etapa, tinta e objeto pesa nos raios, pelo contador do próprio Cycles (só existe no processador; na placa o cruzamento de raios é mais barato e a tinta pesa mais)
N=$1; shift; A=$(cd "$(dirname "$0")" && pwd); L=$A/../luz; D=$SAIDA/$N; mkdir -p "$D"
bash "$L/traz.sh" || exit 3; case " $* " in *" corpo=taru_"*) bash "$L/traz_taru.sh" || exit 3;; esac
"$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- --cycles-print-stats nome=$N saida=$D cena=luz/cena_a.py mov=cenaA.npz res=1920x1080 refaz=1 "$@" > $PH/log.txt 2>&1; S=$?
grep "QUADRO\|CENA PRONTA\|Error\|line " $PH/log.txt | cut -c1-200; grep -v "^Fra:\|^Saved\|^ Time\|^$\|^Info" $PH/log.txt | sed -n '/[Ss]tatistics/,$p' | cut -c1-170 | head -400 > "$D/perfil.txt"; grep -n -i -A28 "kernel stat\|shader stat\|object stat" "$D/perfil.txt" | head -150; gzip -c $PH/log.txt > "$D/log.txt.gz"; exit $S
