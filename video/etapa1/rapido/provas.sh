# provas.sh <nome> <lista> chave=valor...   monta a cena uma vez e rende a lista de provas do ciclos.py; no fim junta os tempos só dos raios e mede contra a referência (r1, r2)
N=$1; LISTA=$2; shift 2; A=$(cd "$(dirname "$0")" && pwd); L=$A/../luz; D=$SAIDA/$N; mkdir -p "$D"; nproc; lscpu | grep "Model name"
bash "$L/traz.sh" || exit 3; case " $* " in *" corpo=taru_"*) bash "$L/traz_taru.sh" || exit 3;; esac
"$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$N saida=$D provas=rapido/ciclos.py lista=rapido/$LISTA cena=luz/cena_a.py mov=cenaA.npz res=1920x1080 "$@" > $PH/log.txt 2>&1; S=$?
grep "^BASE\|^CORPO\|^TARU\|FEITA\|GRAVA\|PAROU\|MEMORIA\|AVISO\|Error\|CENA PRONTA\|SEM CONTAGEM\|line \|PRONTO\|JUNTOS" $PH/log.txt | cut -c1-330; [ $S = 0 ] || tail -30 $PH/log.txt | cut -c1-300
python3 "$A/tempos.py" $PH/log.txt "$D"; gzip -c $PH/log.txt > "$D/log.txt.gz"; python3 "$A/mede.py" "$D" || true; [ "$(ls "$D"/r1_*.png 2>/dev/null | wc -l)" -gt 2 ] && (cd "$A" && python3 pisca.py "$D"); exit $S
