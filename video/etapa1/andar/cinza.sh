# cinza.sh <plano> <vista ou tres> <t0> <t1> [motor] [folha: t0 passo n]: motor do andar + prova em cinza no Blender, vídeo de 60 quadros por segundo e folha de quadros
set -e
A=video/etapa1/andar; N=$1; V=$2; T0=$3; T1=$4; MO=${5:-CY}; F0=${6:-$T0}; FP=${7:-0.0166667}; FN=${8:-24}
git fetch -q --depth 1 origin etapa1-chao && git archive FETCH_HEAD video/etapa1/chao/chao.py | tar x -C $PH
C=$PH/video/etapa1/chao; E=${ESQ:-$A/esqueleto_prov.json}; export PYTHONDONTWRITEBYTECODE=1
python3 $A/passos.py $N $E $C $PH/$N.npz; python3 $A/mede.py $PH/$N.npz $E $C $SAIDA/${N}_curva > $SAIDA/${N}_medidas.txt
X=""; [ "$MO" = WB ] && X="xvfb-run -a -s '-screen 0 1280x1024x24'"
[ "$V" = tres ] && VS="lado frente cima" || VS=$V
for v in $VS; do
  LG=960; [ "$V" = tres ] && [ $v != lado ] && LG=480
  eval $X $BLENDER -b --python-exit-code 7 -P $A/cinza.py -- $PH/$N.npz $E $C $v $PH/q_$v $T0 $T1 $MO $LG $CORPO | grep -v "^Fra:\|^Saved\|^ Time\|^$"
  python3 $A/folha.py $PH/q_$v 60 $F0 $FP $FN $SAIDA/${N}_$v.jpg
done
I=$(ls $PH/q_$v | head -1 | sed 's/\.jpg//'); I=$((10#$I)); Q="-c:v libx264 -crf 21 -preset slow -pix_fmt yuv420p -movflags +faststart"
if [ "$V" = tres ]; then
  ffmpeg -loglevel error -y -framerate 60 -start_number $I -i $PH/q_lado/%05d.jpg -framerate 60 -start_number $I -i $PH/q_frente/%05d.jpg -framerate 60 -start_number $I -i $PH/q_cima/%05d.jpg -filter_complex "[1][2]hstack[b];[0][b]vstack" $Q $SAIDA/${N}_tres.mp4
else ffmpeg -loglevel error -y -framerate 60 -start_number $I -i $PH/q_$V/%05d.jpg $Q $SAIDA/${N}_$V.mp4; fi
ls -la $SAIDA
