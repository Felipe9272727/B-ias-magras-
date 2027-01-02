# cor_p2.sh: P2 com cartão cinza de 18% e branco de 90%, com e sem o preenchimento só do bicho, em várias exposições e curvas.  Sai uma folha por preenchimento
L=$(cd "$(dirname "$0")" && pwd); export ESQ=corpo_esqueleto_v1.json; bash "$L/traz.sh" || exit 3; F=""
for r in 0 .25 .7; do D=$SAIDA/r$r; mkdir -p "$D"
  "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- cena=luz/cena_a.py mov=cenaA.npz corpo=corpo_krav_v1.blend saida=$D quadros=192 res=960x540 amostras=32 formato=jpg fundo=0 cartoes=1 tom=0 rebate=$r revela=-.5,-1,-1.5,-.5A,-1A "$@" 2>&1 | grep "IMAGEM\|QUADRO\|REBATE\|Error\|LUZ\|exposi" | cut -c1-240
  for e in "" _e-.5 _e-1 _e-1.5 _e-.5A _e-1A; do F="$F $D/q00192$e.jpg::rebate_${r}_exposicao${e#_e}"; done; done
python3 "$L/folha.py" "$SAIDA/cor_p2.jpg" 6 2000 $F; ls "$SAIDA"/r*
