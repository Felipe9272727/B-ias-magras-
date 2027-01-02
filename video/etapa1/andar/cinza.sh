# cinza.sh <plano> <vista> <t0> <t1> [motor] [largura] [folha: t0 passo n]: motor + prova em cinza no Blender, vídeo de 60 quadros por segundo e folha de quadros
set -e
A=video/etapa1/andar; N=$1; V=$2; T0=$3; T1=$4; MO=${5:-CY}; LG=${6:-960}; F0=${7:-$T0}; FP=${8:-0.0166667}; FN=${9:-24}
git fetch -q --depth 1 origin etapa1-chao && git archive FETCH_HEAD video/etapa1/chao/chao.py | tar x -C $PH
C=$PH/video/etapa1/chao; E=${ESQ:-$A/esqueleto_prov.json}; export PYTHONDONTWRITEBYTECODE=1
python3 $A/passos.py $N $E $C $PH/$N.npz
X=""; [ "$MO" = WB ] && X="xvfb-run -a -s '-screen 0 1280x1024x24'"
eval $X $BLENDER -b --python-exit-code 7 -P $A/cinza.py -- $PH/$N.npz $E $C $V $PH/q_${N}_$V $T0 $T1 $MO $LG $CORPO | grep -v "^Fra:\|^Saved\|^ Time\|^$"
I=$(ls $PH/q_${N}_$V | head -1 | sed 's/^0*//; s/\.jpg//'); I=${I:-0}
ffmpeg -loglevel error -y -framerate 60 -start_number $I -i $PH/q_${N}_$V/%05d.jpg -c:v libx264 -crf 22 -preset slow -pix_fmt yuv420p -movflags +faststart $SAIDA/${N}_$V.mp4
python3 $A/folha.py $PH/q_${N}_$V 60 $F0 $FP $FN $SAIDA/${N}_$V.jpg
