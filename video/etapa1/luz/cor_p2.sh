# cor_p2.sh <nome> <quadro>: a cena inteira com cartão cinza de 18% e branco de 90% (P2), sem e com o preenchimento só do bicho, em várias exposições; A = curva de alto contraste
L=$(cd "$(dirname "$0")" && pwd); export ESQ=corpo_esqueleto_v1.json; bash "$L/traz.sh" || exit 3; N=$1; Q=$2; shift 2; F=""; K=$(printf "%05d" $Q)
for r in 0 .25; do D=$SAIDA/r$r; mkdir -p "$D"
  "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- cena=luz/cena_a.py mov=cenaA.npz corpo=corpo_krav_v1.blend saida=$D quadros=$Q res=960x540 amostras=32 formato=jpg cartoes=1 tom=0 rebate=$r revela=.3,-.3,-.6,-1,.3A,0A,-.3A,-.6A,-1A "$@" 2>&1 | grep "^COR\|QUADRO\|REBATE\|Error\|MEMORIA" | cut -c1-240
  for e in _e.3 "" _e-.3 _e-.6 _e-1 _e.3A _e0A _e-.3A _e-.6A _e-1A; do F="$F $D/q$K$e.jpg::rebate_${r}_exposicao_${e#_e}"; done; done
python3 "$L/folha.py" "$SAIDA/$N.jpg" 5 2400 $F; ls "$SAIDA"/r*
