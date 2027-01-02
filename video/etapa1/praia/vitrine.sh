# roda a vitrine e junta tudo em folhas pequenas (as imagens soltas ficam na pasta de trabalho da maquina)
set -e; D=$(dirname $0); $BLENDER -b --python-exit-code 7 -P $D/vitrine.py -- "$@" 2>&1 | grep -v "^Fra:\|^Saved\|^$\|^ Time\|glTF import"
if [ "$1" = ceus ]; then python3 - <<'P'
import numpy as np, os
from PIL import Image, ImageDraw
z=np.load(os.environ['PH']+'/soltas/ceus.npz'); I=z['img']; h,w=I.shape[1:3]; w2=620; h2=round(h*w2/w); n=3; m=-(-len(I)//n); F=Image.new('RGB',(n*(w2+4),m*(h2+16))); d=ImageDraw.Draw(F)
for k in range(len(I)): x,y=k%n*(w2+4),k//n*(h2+16); F.paste(Image.fromarray(I[k]).resize((w2,h2)),(x,y+14)); d.text((x+3,y),f"{z['nomes'][k]}  sol a {z['alt'][k]:.1f} graus",fill=(255,225,60))
F.save(os.environ['SAIDA']+'/ceus.jpg',quality=88)
P
else python3 $D/folha.py "$SAIDA/folha_$2.jpg" 6 330 $(ls "$PH"/soltas/*_[012].jpg); fi
