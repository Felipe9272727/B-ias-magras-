# cor_p2.sh <nome> <quadro>: a cena inteira na luz escolhida, com e sem cartão cinza de 18% e branco de 90%; 0S = sem curva, para ler a luz de verdade
L=$(cd "$(dirname "$0")" && pwd); export ESQ=corpo_esqueleto_v1.json; bash "$L/traz.sh" || exit 3; N=$1; Q=$2; shift 2; K=$(printf "%05d" $Q)
for c in 0 1; do "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- cena=luz/cena_a.py mov=cenaA.npz corpo=$(awk '$1=="boneco"{print $2}' "$L/blocos.txt") saida=$SAIDA prefixo=c$c quadros=$Q res=$([ $c = 0 ] && echo 1920x1080 || echo 960x540) amostras=32 formato=jpg cartoes=$c revela=-.3A,0S "$@" > $SAIDA/_l 2>&1 || { tail -30 $SAIDA/_l; exit 5; }
  grep "^COR\|QUADRO\|REBATE\|Error\|MEMORIA\|^ENXUGA\|^FORA\|^REACAO\|^SIMUL\|^JUNTOS\|AVISO\|LUZ" $SAIDA/_l | cut -c1-240; done; rm -f $SAIDA/_l
python3 "$L/folha.py" "$SAIDA/$N.jpg" 2 2000 "$SAIDA/c0$K.jpg::escolhida" "$SAIDA/c0${K}_e-.3A.jpg::mais_escura_-0,3" "$SAIDA/c1$K.jpg::cartoes" "$SAIDA/c1${K}_e0S.jpg::sem_curva"; ls "$SAIDA"
