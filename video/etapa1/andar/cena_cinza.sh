# cena_cinza.sh <parte> <de quantas> [N do andar_cenaA_v<N>.npz; sem ele usa o cena_a.npz da pasta] [filme = só as câmeras do filme]: a cena A em cinza, um pedaço por máquina: as câmeras do filme em 1280 e as três vistas de trabalho. Saem dois vídeos e os quadros soltos
set -e
A=video/etapa1/andar; I=$1; DE=$2; export PYTHONDONTWRITEBYTECODE=1 PH=${PH:-$HOME/ph}
. $A/insumos.sh
gh release download etapa1-insumos -p corpo_krav_v2.blend -D $PH
if [ -n "$3" ]; then
  for k in $(seq 90); do gh release download etapa1-insumos -p andar_cenaA_v$3.npz -O $PH/c.npz --clobber 2>/dev/null && break; sleep 10; done
  test -s $PH/c.npz
else cp $A/cena_a.npz $PH/c.npz; fi
read T0 T1 <<< $(python3 -c "n=600; a=n*$I//$DE; b=n*($I+1)//$DE-1; print(a/30, b/30)")
for v in filme ${4:+nada} lado frente cima; do
  [ $v = nada ] && break
  LG=480; [ $v = lado ] && LG=960; [ $v = filme ] && LG=1280
  $BLENDER -b --python-exit-code 7 -P $A/cinza.py -- $PH/c.npz $E $C $v $PH/q_$v $T0 $T1 CY $LG $PH/corpo_krav_v2.blend perto argila | grep -v "^Fra:\|^Saved\|^ Time\|^Time\|^$"
done
mkdir -p $SAIDA/filme; cp $PH/q_filme/*.jpg $SAIDA/filme/
N0=$((10#$(ls $PH/q_filme | head -1 | sed 's/\.jpg//')))
V="-c:v libx264 -preset slow -g 30 -pix_fmt yuv420p -movflags +faststart"
ffmpeg -loglevel error -y -framerate 30 -start_number $N0 -i $PH/q_filme/%05d.jpg -crf 21 $V $SAIDA/filme_$I.mp4
[ -n "$4" ] && exit 0
ffmpeg -loglevel error -y -framerate 30 -start_number $N0 -i $PH/q_lado/%05d.jpg -framerate 30 -start_number $N0 -i $PH/q_frente/%05d.jpg -framerate 30 -start_number $N0 -i $PH/q_cima/%05d.jpg -filter_complex "[1][2]hstack[b];[0][b]vstack" -crf 24 $V $SAIDA/parte_$I.mp4
python3 - $PH $SAIDA <<'P'
import sys, os
from PIL import Image
ph, sai = sys.argv[1:]
for f in sorted(os.listdir(ph + '/q_lado')):                                # quadros montados, para as folhas
    im = Image.new('RGB', (960, 810)); im.paste(Image.open(f'{ph}/q_lado/{f}'), (0, 0)); im.paste(Image.open(f'{ph}/q_frente/{f}'), (0, 540)); im.paste(Image.open(f'{ph}/q_cima/{f}'), (480, 540)); im.save(f'{sai}/{f}', quality=86)
P
