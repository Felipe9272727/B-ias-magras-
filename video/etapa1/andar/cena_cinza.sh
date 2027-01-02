# cena_cinza.sh <parte> <de quantas>: a cena A em cinza, três vistas, um pedaço por máquina. Sai um vídeo do pedaço e os quadros soltos
set -e
A=video/etapa1/andar; I=$1; DE=$2; export PYTHONDONTWRITEBYTECODE=1 PH=${PH:-$HOME/ph}
git fetch -q --depth 1 origin etapa1-chao && git archive FETCH_HEAD video/etapa1/chao | tar x -C $PH
git fetch -q --depth 1 origin etapa1-corpo && git archive FETCH_HEAD video/etapa1/corpo | tar x
git fetch -q --depth 1 origin etapa1 && git archive FETCH_HEAD video/etapa1/cena_a | tar x -C $PH
gh release download etapa1-insumos -p corpo_krav_v1.blend -D $PH
C=$PH/video/etapa1/chao; E=$A/esqueleto_krav.json
if [ -f $A/cena_a.npz ]; then cp $A/cena_a.npz $PH/c.npz; else python3 $A/passos.py cenaA $E $C $PH/c.npz; fi
read T0 T1 <<< $(python3 -c "n=600; a=n*$I//$DE; b=n*($I+1)//$DE-1; print(a/30, b/30)")
for v in lado frente cima; do
  LG=480; [ $v = lado ] && LG=960
  $BLENDER -b --python-exit-code 7 -P $A/cinza.py -- $PH/c.npz $E $C $v $PH/q_$v $T0 $T1 CY $LG $PH/corpo_krav_v1.blend perto argila | grep -v "^Fra:\|^Saved\|^ Time\|^$"
done
N0=$((10#$(ls $PH/q_lado | head -1 | sed 's/\.jpg//')))
ffmpeg -loglevel error -y -framerate 30 -start_number $N0 -i $PH/q_lado/%05d.jpg -framerate 30 -start_number $N0 -i $PH/q_frente/%05d.jpg -framerate 30 -start_number $N0 -i $PH/q_cima/%05d.jpg -filter_complex "[1][2]hstack[b];[0][b]vstack" -c:v libx264 -crf 24 -preset slow -g 30 -pix_fmt yuv420p -movflags +faststart $SAIDA/parte_$I.mp4
python3 - $PH $SAIDA <<'P'
import sys, os
from PIL import Image
ph, sai = sys.argv[1:]
for f in sorted(os.listdir(ph + '/q_lado')):                                # quadros montados, para as folhas
    im = Image.new('RGB', (960, 810)); im.paste(Image.open(f'{ph}/q_lado/{f}'), (0, 0)); im.paste(Image.open(f'{ph}/q_frente/{f}'), (0, 540)); im.paste(Image.open(f'{ph}/q_cima/{f}'), (480, 540)); im.save(f'{sai}/{f}', quality=86)
P
