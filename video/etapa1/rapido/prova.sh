# prova.sh <nome> <quadros> [modos=0,5] chave=valor...: congela o plano num processo e toca noutro, com o espião ligado. As imagens do modo 0 têm de ser iguais às do base.sh
#   modos: 0 = os mesmos grãos soltos de hoje; K = os grãos perto das pegadas que não se mexem em K quadros vão numa malha só (junta=K)      fita=<quadros>: quadros gravados na fita, se forem mais que os desenhados
P=$(cd "$(dirname "$0")" && pwd); L=$P/../luz; bash "$L/traz.sh" || exit 3; N=$1; Q=$2; shift 2; nproc; D=$PH/_$N; mkdir -p "$D"; C=$(awk '$1=="taru"{t=$2} $1=="boneco"{b=$2} END{print t ? t : b}' "$L/blocos.txt"); MODOS=0; FITA=$Q; R=()
case " $* " in *" corpo=taru_"*) bash "$L/traz_taru.sh" "$(printf '%s\n' "$@" | sed -n 's/^corpo=//p' | tail -1)" || exit 3;; esac
for a in "$@"; do case "$a" in modos=*) MODOS=${a#modos=};; fita=*) FITA=${a#fita=};; corpo=*) C=; R+=("$a");; *) R+=("$a");; esac; done; case "$C" in taru_*) bash "$L/traz_taru.sh" "$C" || exit 3;; esac
roda() { "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$N cena=luz/cena_a.py mov=cenaA.npz ${C:+corpo=$C} res=1920x1080 formato=png refaz=1 "${R[@]}" "$@"; }
limpa() { grep -v "^Fra:\|^Saved\|^ Time\|^$\|^Info" "$1"; }
roda quadros=$FITA saida=$D congela=$D/pronto > "$D/congela.txt" 2>&1; S=$?; limpa "$D/congela.txt" > "$SAIDA/$N-congela.txt"; grep "CENA PRONTA\|CONGELA\|DESCANSO\|FOTOS\|AVISO\|MOTORISTA\|MEMORIA" "$D/congela.txt" | cut -c1-900; [ $S = 0 ] || { tail -40 "$D/congela.txt"; exit $S; }
ls "$D/pronto/mov" | wc -l; du -sh "$D/pronto"/*; cp "$D/pronto/ficha.json" "$SAIDA/$N-ficha.json"; rm -rf "$PH/blocos.fora"; mv "$PH/blocos" "$PH/blocos.fora"                 # sem os blocos: se faltar alguma coisa na cena pronta, aparece
for k in ${MODOS//,/ }; do                                                                                              # modo 5ps = junta=5, pares=1 e sem o mar
  X=(); case $k in *s*) X+=(some=mar+mar_longe+lamina);; esac; case $k in *p*) X+=(pares=1);; esac; case $k in *a*) X+=(area=1);; esac; case $k in *f*) X+=(fino=2,14,30);; esac; case $k in *g*) X+=(fino=4,14,30);; esac; case $k in *F*) X+=(fino=0,4,30);; esac
  T=$D/j$k; mkdir -p "$T" "$SAIDA/$N-j$k"; roda quadros=$Q saida=$T pronto=$D/pronto junta=${k//[a-zA-Z]/} "${X[@]}" espia=1 > "$T/log.txt" 2>&1; S=$?; echo "=== MODO $k"
  [ $S = 0 ] || tail -40 "$T/log.txt"; python3 "$L/etapas.py" "$T/log.txt"; python3 "$P/refeitos.py" "$T/log.txt" | cut -c1-700; limpa "$T/log.txt" > "$SAIDA/$N-j$k-log.txt"; cp "$T"/q*.png "$SAIDA/$N-j$k/"; grep "^Fra:" "$T/log.txt" | grep -v "Sample " | gzip > "$SAIDA/$N-j$k-fra.gz"; grep "QUADRO\|MEDIDA\|CENA PRONTA\|PRONTO\|ESPIA" "$T/log.txt" | cut -c1-700; [ $S = 0 ] || break
done
mv "$PH/blocos.fora" "$PH/blocos"; exit $S
