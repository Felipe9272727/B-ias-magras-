# prova.sh <nome> <quadros> chave=valor...: congela o plano num processo e toca noutro, com o espião ligado. As imagens têm de ser iguais às do base.sh
P=$(cd "$(dirname "$0")" && pwd); L=$P/../luz; bash "$L/traz.sh" || exit 3; N=$1; Q=$2; shift 2; nproc; D=$PH/_$N; mkdir -p "$D"; C=$(awk '$1=="boneco"{print $2}' "$L/blocos.txt")
case " $* " in *" corpo="*) C=;; esac
roda() { "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$N cena=luz/cena_a.py mov=cenaA.npz ${C:+corpo=$C} quadros=$Q res=1920x1080 formato=png refaz=1 "$@"; }
limpa() { grep -v "^Fra:\|^Saved\|^ Time\|^$\|^Info" "$1"; }
roda saida=$D congela=$D/pronto "$@" > "$D/congela.txt" 2>&1; S=$?; limpa "$D/congela.txt" > "$SAIDA/$N-congela.txt"; grep "CENA PRONTA\|CONGELA\|FOTOS\|AVISO\|MOTORISTA\|MEMORIA" "$D/congela.txt" | cut -c1-900; [ $S = 0 ] || { tail -40 "$D/congela.txt"; exit $S; }
ls -la "$D/pronto" | head; du -sh "$D/pronto"/*; cp "$D/pronto/ficha.json" "$SAIDA/$N-ficha.json"; rm -rf "$PH/blocos.fora"; mv "$PH/blocos" "$PH/blocos.fora"                 # sem os blocos: se faltar alguma coisa na cena pronta, aparece
roda saida=$D pronto=$D/pronto espia=1 "$@" > "$D/log.txt" 2>&1; S=$?; mv "$PH/blocos.fora" "$PH/blocos"
[ $S = 0 ] || tail -40 "$D/log.txt"; python3 "$L/etapas.py" "$D/log.txt"; python3 "$P/refeitos.py" "$D/log.txt" | cut -c1-900; limpa "$D/log.txt" > "$SAIDA/$N-log.txt"; cp "$D"/q*.png "$SAIDA/"; grep "QUADRO\|MEDIDA\|CENA PRONTA\|PRONTO\|ESPIA" "$D/log.txt" | cut -c1-900; exit $S
