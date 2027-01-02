# ab.sh <plano> <quadros: 1,90,178 ou 1-60> [chave=valor do render.py]: um plano da abertura com caranguejo (a chave do corte). Igual no GitHub e na placa. Sai <plano>_qNNNNN.png em $SAIDA; intervalo (1-60) vira também um mp4
# Os outros blocos vêm nas versões de blocos.txt (traz.sh), o bicho é o taru de blocos.txt com a cor do povo, o movimento sai de mov_ab.py
A=$(cd "$(dirname "$0")" && pwd); L=$(dirname "$A"); export PLANO=$1; Q=$2; shift 2; V() { awk -v k="$1" '$1==k{print $2}' "$L/blocos.txt"; }; C=$(V taru); B=$PH/blocos/video/etapa1
bash "$L/traz.sh" cenaA 30 > "$PH/traz.log" 2>&1 || { tail -5 "$PH/traz.log"; exit 3; }; bash "$L/traz_taru.sh" "$C" || exit 3
[ -f "$PH/andar_praia_v5.npz" ] || { curl -fsSL --retry 4 -o "$PH/_apv5.$$" https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/andar_praia_v5.npz && mv "$PH/_apv5.$$" "$PH/andar_praia_v5.npz"; } || exit 4
rm -f "$PH"/ab_*.npz; PYTHONDONTWRITEBYTECODE=1 python3 "$B/andar/ab_mov.py" "$PLANO" "$A" "$B" "$PH/krav_esqueleto.json" "$PH/andar_praia_v5.npz" "$PH" || exit 4
M=; [ -f "$PH/ab_0.npz" ] && M=$PH/ab_0.npz; Z=$PH/saida_$PLANO; mkdir -p "$Z" "$SAIDA"
"$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- cena="$A/cena_ab.py" cameras="$A/cameras_ab.py" mov="$M" corpo="$C" quadros="$Q" saida="$Z" formato=png res=1280x720 amostras=32 "$@" || exit 7
case "$Q" in *-*) P1=$(ls "$Z"/q*.png | head -1 | sed 's/.*q0*\([0-9]*\)\.png/\1/'); ffmpeg -v error -y -framerate 30 -start_number "$P1" -i "$Z/q%05d.png" -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -movflags +faststart "$SAIDA/$PLANO-$P1.mp4";; esac
for f in "$Z"/q*.png; do mv "$f" "$SAIDA/${PLANO}_$(basename "$f")"; done; ls "$SAIDA" | head -80
