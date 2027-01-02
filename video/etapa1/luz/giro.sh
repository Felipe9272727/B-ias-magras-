# giro.sh: a mesma areia ao sol nos quatro planos e com P3 girada; 0S = sem curva, para ler a luz de verdade
L=$(cd "$(dirname "$0")" && pwd); export ESQ=corpo_esqueleto_v1.json; bash "$L/traz.sh" || exit 3; F=""; g="res=960x540 amostras=32 formato=jpg fundo=0 corpo=corpo_krav_v1.blend cena=luz/cena_a.py mov=cenaA.npz revela=0S saida=$SAIDA"
r() { "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- $g "$@" 2>&1 | grep "QUADRO\|Error\|LUZ" | cut -c1-240; }
for x in P1:46 P2:192 P4:450; do n=${x%:*}; q=${x#*:}; r quadros=$q prefixo=$n; F="$F $SAIDA/$n$(printf %05d $q).jpg::$n"; done
for n in G308 G296 G284 G272 G210 G196; do r cameras=luz/cameras_giro.py plano=$n quadros=319 prefixo=$n; F="$F $SAIDA/${n}00319.jpg::$n"; done
python3 "$L/folha.py" "$SAIDA/giro.jpg" 3 2000 $F; cp "$PH/cenaA.npz" "$SAIDA/"; ls "$SAIDA"
