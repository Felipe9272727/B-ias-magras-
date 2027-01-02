# cena_cinza.sh <parte> <de quantas> <N do andar_cenaA_v<N>.npz no release> [filme | vistas = só uma das duas coisas]: a cena A em cinza, um pedaço por máquina: as câmeras do filme em 1280 e as três vistas de trabalho. Saem dois vídeos e os quadros soltos
set -e
A=video/etapa1/andar; I=$1; DE=$2; export PYTHONDONTWRITEBYTECODE=1 PH=${PH:-$HOME/ph}
. $A/insumos.sh
gh release download etapa1-insumos -p $boneco -D $PH
for i in $(seq 1 ${5:-1}); do gh release download etapa1-insumos -p andar_cenaA_v${3:?falta o numero da versao}.npz -O $PH/c.npz --clobber && break; sleep 20; done; [ -s $PH/c.npz ]      # quinto argumento = quantas vezes tenta, quando o motor roda na mesma rodada
read T0 T1 <<< $(python3 -c "n=570; a=n*$I//$DE; b=n*($I+1)//$DE-1; print(a/30, b/30)")
QUER="filme lado frente cima"; [ "$4" = filme ] && QUER=filme; [ "$4" = vistas ] && QUER="lado frente cima"
for v in $QUER; do
  LG=480; [ $v = lado ] && LG=960; [ $v = filme ] && LG=1280
  $BLENDER -b --python-exit-code 7 -P $A/cinza.py -- $PH/c.npz $E $C $v $PH/q_$v $T0 $T1 CY $LG $PH/$boneco perto argila | grep -v "^Fra:\|^Saved\|^ Time\|^Time\|^$"
done
N0=$((10#$(ls $PH/q_${QUER%% *} | head -1 | sed 's/\.jpg//')))
V="-c:v libx264 -preset slow -g 30 -pix_fmt yuv420p -movflags +faststart"
if [ "$4" != vistas ]; then
  mkdir -p $SAIDA/filme; cp $PH/q_filme/*.jpg $SAIDA/filme/
  ffmpeg -loglevel error -y -framerate 30 -start_number $N0 -i $PH/q_filme/%05d.jpg -crf 21 $V $SAIDA/filme_$I.mp4
fi
[ "$4" = filme ] && exit 0
ffmpeg -loglevel error -y -framerate 30 -start_number $N0 -i $PH/q_lado/%05d.jpg -framerate 30 -start_number $N0 -i $PH/q_frente/%05d.jpg -framerate 30 -start_number $N0 -i $PH/q_cima/%05d.jpg -filter_complex "[1][2]hstack[b];[0][b]vstack" -crf 24 $V $SAIDA/parte_$I.mp4
python3 - $PH $SAIDA <<'P'
import sys, os
from PIL import Image
ph, sai = sys.argv[1:]
for f in sorted(os.listdir(ph + '/q_lado')):                                # quadros montados, para as folhas
    im = Image.new('RGB', (960, 810)); im.paste(Image.open(f'{ph}/q_lado/{f}'), (0, 0)); im.paste(Image.open(f'{ph}/q_frente/{f}'), (0, 540)); im.paste(Image.open(f'{ph}/q_cima/{f}'), (480, 540)); im.save(f'{sai}/{f}', quality=86)
P
