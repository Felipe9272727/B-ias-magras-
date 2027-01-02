# tira do insumo do bloco PRAIA as peças que o chão usa (lava, capim seco, alga de ressaca, galho), corta, encolhe e guarda num insumo próprio
set -e
aqui=$(cd "$(dirname "$0")" && pwd); gh release download etapa1-insumos -p praia_insumos_v3.blend -D $PH
$BLENDER -b --python-exit-code 7 -P $aqui/pedras_corta.py -- $PH/praia_insumos_v3.blend $SAIDA
python3 - $SAIDA <<'P'
import glob, sys
from PIL import Image, ImageDraw
L = sorted(glob.glob(sys.argv[1] + '/v_*.jpg')); n = 6; F = Image.new('RGB', (n * 320, (len(L) + n - 1) // n * 262), (20, 20, 20)); d = ImageDraw.Draw(F)
for k, a in enumerate(L): x, y = k % n * 320, k // n * 262; F.paste(Image.open(a).resize((318, 242)), (x, y + 18)); d.text((x + 4, y + 3), a.split('/v_')[1][:-4], fill=(240, 220, 120))
F.save(sys.argv[1] + '/pecas.jpg', quality=88)
P
rm $SAIDA/v_*.jpg; ls -l $SAIDA; gh release upload etapa1-insumos $SAIDA/chao_pedras_v1.blend --clobber && rm $SAIDA/chao_pedras_v1.blend
