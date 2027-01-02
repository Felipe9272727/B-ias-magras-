# folha de quadros: python3 folha.py pasta saida.jpg [colunas] [largura de cada um]
import glob, os, sys
from PIL import Image, ImageDraw
F = sorted(glob.glob(sys.argv[1] + '/*.jpg')); C = int(sys.argv[3]) if len(sys.argv) > 3 else 4; W = int(sys.argv[4]) if len(sys.argv) > 4 else 480; H = W * 9 // 16
if not F: sys.exit('sem quadros')
n = len(F); S = Image.new('RGB', (C * W, -(-n // C) * (H + 20)), (18, 18, 18)); d = ImageDraw.Draw(S)
for i, f in enumerate(F): x, y = i % C * W, i // C * (H + 20); S.paste(Image.open(f).convert('RGB').resize((W - 4, H - 2), Image.LANCZOS), (x + 2, y + 19)); d.text((x + 6, y + 3), os.path.basename(f)[:-4], fill=(230, 220, 200), font_size=13)
S.save(sys.argv[2], quality=86); print(sys.argv[2], S.size)
