# base.sh <nome> <quadros> chave=valor...: o render de hoje, medido. Perfil da montagem e de cada quadro (Python), etapas do Cycles, e os quadros em png para comparar depois.
# TRILHA=1 refaz os dois últimos quadros com o registro detalhado do Cycles e diz onde ele fica parado
P=$(cd "$(dirname "$0")" && pwd); L=$P/../luz; bash "$L/traz.sh" || exit 3; N=$1; Q=$2; shift 2; nproc; D=$PH/_$N; mkdir -p "$D"; C=$(awk '$1=="taru"{t=$2} $1=="boneco"{b=$2} END{print t ? t : b}' "$L/blocos.txt")
case " $* " in *" corpo=taru_"*) bash "$L/traz_taru.sh" "$(printf '%s\n' "$@" | sed -n 's/^corpo=//p' | tail -1)" || exit 3;; esac
case " $* " in *" corpo="*) C=;; esac; case "$C" in taru_*) bash "$L/traz_taru.sh" "$C" || exit 3;; esac
"$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$N saida=$D cena=luz/cena_a.py mov=cenaA.npz ${C:+corpo=$C} quadros=$Q res=1920x1080 formato=png refaz=1 perfil=tudo "$@" > "$D/log.txt" 2>&1; S=$?
[ $S = 0 ] || tail -40 "$D/log.txt"; python3 "$L/etapas.py" "$D/log.txt"; python3 "$P/refeitos.py" "$D/log.txt" | cut -c1-900; grep -v "^Fra:\|^Saved\|^ Time\|^$\|^Info" "$D/log.txt" > "$SAIDA/$N-log.txt"; cp "$D"/q*.png "$SAIDA/"; grep "ESPIA\|QUADRO\|MEDIDA\|CENA PRONTA\|REACAO\|MONTADO\|JUNTOS\|ENXUGA\|MEMORIA\|GRAOS\|SIMULADOS" "$D/log.txt" | cut -c1-900; exit $S
