"""python3 folhas_prova.py <pasta com filme/NNNNN.jpg e pN.txt> <saida> [versão]: as folhas dos juízes, com a hora em cada quadro e, no canto, os commits de onde tudo saiu"""
import glob, os, re, sys
from PIL import Image, ImageDraw, ImageFont
d, o, v = sys.argv[1], sys.argv[2], (sys.argv[3:] or [''])[0]
F = {int(os.path.basename(a)[:5]): a for a in glob.glob(d + '/filme/*.jpg')}
linhas = {m for a in glob.glob(d + '/[fv][0-9]*.txt') for m in re.findall(r'^VERSOES (.*)$', open(a, errors='replace').read(), re.M)}
if len(linhas) != 1:
    print('CUIDADO: as partes não saíram todas dos mesmos commits:', linhas or 'nenhuma linha VERSOES')
pe = f'andar {v}  ' + ' / '.join(sorted(linhas))
seg = lambda a, b: [n / 30 for n in range(round(a * 30), round(b * 30) + 1)]
FOLHAS = dict(
    J1_andar=(4, seg(3.2, 3.84)), J1_freada=(5, seg(5.45, 6.42)),
    J2_para_e_poe=(4, [5.4, 6.0, 6.4, 7.0, 7.45, 7.8, 8.2, 8.6, 9.1, 9.5, 9.8, 10.0, 10.2, 10.37, 10.5, 10.7, 11.07, 11.3, 11.6, 12.0]),
    J3_puxa_e_alisa=(4, [12.9, 13.2, 13.4, 13.6, 13.8, 14.1, 14.5, 14.8, 15.1, 15.4, 15.9, 16.2, 16.6, 16.9, 17.2, 17.5, 17.9, 18.1, 18.3, 18.7]),
    J4_quatro_planos=(3, [.5, 1.9, 3.5, 4.6, 6.0, 8.0, 9.0, 10.63, 12.0, 13.6, 16.2, 19.5]))
letra = ImageFont.load_default(size=22)
for nome, (c, ts) in FOLHAS.items():
    w = 1960 // c; h = w * 9 // 16; S = Image.new('RGB', (w * c, h * ((len(ts) + c - 1) // c) + 30), (30, 30, 30))
    for i, t in enumerate(ts):
        n = round(t * 30)
        if n not in F:
            print('falta', nome, round(t, 2)); continue
        m = Image.open(F[n]).resize((w, h), Image.LANCZOS)
        ImageDraw.Draw(m).text((8, 5), '%.2f s' % t, fill=(200, 20, 20), font=letra)
        S.paste(m, (w * (i % c), h * (i // c)))
    ImageDraw.Draw(S).text((8, S.height - 27), pe, fill=(200, 200, 200), font=ImageFont.load_default(size=17))
    S.save(f'{o}/folha_{nome}.jpg', quality=85); print(nome, S.size, os.path.getsize(f'{o}/folha_{nome}.jpg'))
