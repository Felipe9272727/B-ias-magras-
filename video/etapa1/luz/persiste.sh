# persiste.sh: a imagem com dados persistentes sai igual à sem? mesmos quadros nos dois modos (bicho andando, pinça, areia cobrindo, corte de câmera) e diferença ponto a ponto
L=$(cd "$(dirname "$0")" && pwd); Q=${1:-100,101,361,362,470,500,530}
for p in 1 0; do mkdir -p $SAIDA/p$p; $BLENDER -b --python-exit-code 7 -P $L/render.py -- nome=persistente_$p saida=$SAIDA/p$p conferir=1 persistente=$p quadros=$Q res=960x540 amostras=16 ${@:2} 2>&1 | grep "MEDIDA\|QUADRO\|AVISO\|Error\|PRONTO"; done
python3 - <<P
import glob, os, sys
import numpy as np
from PIL import Image
m = 0
for a in sorted(glob.glob('$SAIDA/p1/q*.png')):
    x, y = (np.asarray(Image.open(p).convert('RGB')).astype(int) for p in (a, a.replace('/p1/', '/p0/'))); d = np.abs(x - y); m = max(m, int(d.max())); print('PERSISTENTE', os.path.basename(a), 'maior diferença', d.max(), 'de 255; pontos diferentes', int((d.max(2) > 0).sum()), 'de', d.shape[0] * d.shape[1])
print('PERSISTENTE', 'IMAGEM IGUAL' if m == 0 else 'maior diferença %d' % m)
P
python3 $L/confere.py $SAIDA/p1 $SAIDA/p0 | tail -12; python3 $L/folha.py $SAIDA/persiste.jpg 3 1800 $(ls $SAIDA/p1/q*.png | head -6); rm -f $SAIDA/p?/q*.png
