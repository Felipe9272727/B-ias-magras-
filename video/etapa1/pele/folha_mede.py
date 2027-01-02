"""monta as folhas do passo 1. python3 folha_mede.py <pasta crua> <saida>"""
import json, sys
from PIL import Image, ImageDraw, ImageFont
P, S = sys.argv[1:3]; J = json.load(open(S + '/medidas.json')); f = lambda t: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', t)
def rotulo(im, txt, t=20):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, d.textlength(txt, font=f(t)) + 14, t + 12], fill=(0, 0, 0)); d.text((7, 4), txt, font=f(t), fill=(255, 255, 255)); return im
def grade(L, c, nome, q=88):
    w, h = L[0].size; F = Image.new('RGB', (w * c, h * ((len(L) + c - 1) // c)), (20, 20, 20))
    for i, a in enumerate(L): F.paste(a, (i % c * w, i // c * h))
    if F.size[0] > 2000: F = F.resize((2000, F.size[1] * 2000 // F.size[0]), Image.LANCZOS)
    F.save(f'{S}/{nome}.jpg', quality=q)
R = {'carapaca': ('carapaça', 'carapaça, centro'), 'rosto': ('rosto', 'rosto, placa lateral'), 'palma': ('palma da pinça', 'palma E, centro'), 'pata': ('pata', 'própodo da pata E3')}
L = []
for r, (nome, k) in R.items():
    for w in (160, 60, 25): d = J['regioes'][k]['pontos_por_mm']; L.append(rotulo(Image.open(f'{P}/q_{r}_{w}.png').convert('RGB'), f'{nome}: quadro de {w} mm, {1920 / w / d:.1f} ponto de tela por ponto de textura'))
grade(L, 3, 'folha_borra')
L = [rotulo(Image.open(f"{P}/{v['arquivo']}.png").convert('RGB'), f"{k}: {v['pontos_por_mm']} pontos/mm") for k, v in J['regioes'].items()]
for i in range(0, len(L), 6): grade(L[i:i + 6], 3, f'folha_um_para_um_{i // 6 + 1}', 90)
for v in ('frente', 'costas'):
    L = []
    for t, n in (('scan', 'escaneamento'), ('cinza', 'mesma luz, tudo cinza'), ('conta', 'cor sem a luz: tem que ser igual')):
        for g in (-90, -45, 0, 45, 90): L.append(rotulo(Image.open(f'{P}/luz_{v}_{t}_{g}.png').convert('RGB'), f'{n}, luz a {g} graus', 24))
    grade(L, 5, f'folha_luz_{v}')
