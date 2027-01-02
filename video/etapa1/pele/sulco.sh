set -e
gh release download etapa1-insumos -p corpo_base_v0.blend -D $PH --clobber
$BLENDER -b --python-exit-code 7 -P video/etapa1/pele/sulco.py
python3 - <<'P'
import glob, os
from PIL import Image
S = os.environ['SAIDA']; F = Image.new('RGB', (1800, 3600)); n = ['cima', 'perto', 'lado', 'frente']
for i, a in enumerate(n):
    for k in range(2): F.paste(Image.open(f'{S}/{a}{k}.png').convert('RGB'), (k * 900, i * 900))
F.crop((0, 0, 1800, 1800)).save(S + '/sulco1.jpg', quality=88); F.crop((0, 1800, 1800, 3600)).save(S + '/sulco2.jpg', quality=88); [os.remove(f) for f in glob.glob(S + '/*.png')]
P
