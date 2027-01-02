# prova_pista.py <trilha.wav> <pasta das pistas> <planos.json> <saida.jpg> [titulo]: folha de conferencia da trilha (onda, espectro, volume no tempo, lupas) e medida no ffmpeg
import sys, os, json, re, subprocess, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monta_som import SR, le_wav, janela, lufs, pico_real
from folha import onda, espectro, fonte, y_de
wav, pasta, planos, sai = sys.argv[1:5]; tit = sys.argv[5] if len(sys.argv) > 5 else os.path.basename(wav); W = 1960; x = le_wav(wav); D = len(x) / SR; p = {k: le_wav(f'{pasta}/{k}.wav') for k in ('patas', 'eventos', 'cama')}; R = json.load(open(f'{pasta}/relatorio.json')); ac = R.get('toque_acima_da_cama_db', dict(mediana='-', pior='-')); m = x.mean(1)
K = [l.rstrip('\n').split('\t') for l in open(f'{pasta}/toques.tsv')]; K = [dict(zip(K[0], l)) for l in K[1:]]; P = [dict(nome=n, ini=a) for n, a, _ in __import__('runpy').run_path(planos)['PLANOS']] if planos.endswith('.py') else [q for q in json.load(open(planos)) if q['ini'] < D]
s = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', wav, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = s[s.rindex('Summary'):]; g = lambda e: float(re.search(e, s)[1]); ff = dict(I=g(r'I:\s+(\S+) LUFS'), LRA=g(r'LRA:\s+(\S+) LU'), pico=g(r'Peak:\s+(\S+) dBFS'))
H = 1330; im = Image.new('RGB', (W + 40, H), (12, 13, 18)); d = ImageDraw.Draw(im); X0 = 34; X = lambda t: X0 + t / D * W; d.text((X0, 6), tit, font=fonte(20, True), fill=(255, 225, 120))
d.text((X0, 34), f'ffmpeg: volume {ff["I"]} LUFS, pico real {ff["pico"]} dBTP   |   cama {R["volume"]["cama"]} LUFS, patas {R["volume"]["patas"]}, eventos {R["volume"]["eventos"]}   |   {R["toques"]} toques; acima da cama (2 a 9 kHz): mediana {ac["mediana"]} dB, pior {ac["pior"]} dB', font=fonte(13), fill=(225, 228, 235))
y = 74
for c, n in ((0, 'esquerda'), (1, 'direita')): im.paste(onda(x[:, c], W, 78, teto=np.abs(x).max()), (X0, y)); d.text((X0 + 4, y + 1), n, font=fonte(10), fill=(200, 205, 215)); y += 82
yt = y
for k in K:
    c = {'patas': (120, 190, 255) if k['quem'].startswith('E') else (255, 170, 90), 'eventos': (140, 240, 160)}[k['pista']]
    if k['evento'] == 'solta': continue
    d.line((X(float(k['t'])), yt + (0 if k['pista'] == 'patas' else 12), X(float(k['t'])), yt + (10 if k['pista'] == 'patas' else 24)), fill=c)
u = -99
for k in sorted((k for k in K if k['pista'] == 'eventos'), key=lambda k: float(k['t'])):
    if X(float(k['t'])) > u + 4: d.text((X(float(k['t'])) + 2, yt + 10), k['evento'], font=fonte(9), fill=(150, 220, 165)); u = X(float(k['t'])) + 2 + d.textlength(k['evento'], font=fonte(9))
d.text((X0, yt + 26), 'riscos: patas E (azul) e D (laranja); gestos (verde)', font=fonte(10), fill=(170, 175, 185)); y += 42; im.paste(espectro(m, W, 300, n=2048, piso=-110, teto=-45), (X0, y))
for fr, r in ((100, '100'), (300, '300'), (1000, '1k'), (3000, '3k'), (9000, '9k')): z = y + y_de(fr, 300); d.text((4, z - 6), r, font=fonte(10), fill=(200, 205, 215)); d.line((X0 - 4, z, X0, z), fill=(200, 205, 215))
for q in P: d.line((X(q['ini']), 74, X(q['ini']), y + 300), fill=(255, 90, 120)); d.text((X(q['ini']) + 4, 60), q.get('nome', ''), font=fonte(12, True), fill=(255, 120, 150))
for t in range(0, int(D) + 1): d.text((X(t) - 4, y + 302), str(t), font=fonte(10), fill=(200, 205, 215))
y += 322; h = 150; L = lambda v: y + (np.clip(-v, 10, 70) - 10) / 60 * h; d.rectangle((X0, y, X0 + W, y + h), fill=(20, 22, 30))
for v in range(-70, -9, 10): d.line((X0, L(v), X0 + W, L(v)), fill=(46, 50, 62)); d.text((4, L(v) - 6), str(v), font=fonte(10), fill=(160, 165, 175))
for k, c, w in (('cama', (110, 130, 170), 2), ('patas', (255, 170, 90), 1), ('eventos', (140, 240, 160), 1), (None, (255, 255, 255), 1)):
    v = -.691 + 10 * np.log10(janela(x if k is None else p[k], .4, .05) + 1e-12); d.line([(X(.2 + i * .05), L(a)) for i, a in enumerate(v)], fill=c, width=w)
d.text((X0 + 6, y + 2), 'volume de 0,4 s (LUFS): branco = tudo, azul = cama, laranja = patas, verde = eventos', font=fonte(11), fill=(215, 218, 226)); y += h + 14
tq = [float(k['t']) for k in K if k['evento'] == 'toque']; a = tq[len(tq) // 2] if tq else 1; lup = [(max(0, a - .6), 1.2, 'andar')] + [(float(k['t']) - u, v, n) for e, n, u, v in (('trouxa_encosta', 'a trouxa encosta, cede, o dedo abre', .2, 1.4), ('puxa_entra', 'uma puxada: entra, arrasta, solta', .2, 1.7), ('assenta', 'a pata assenta', .3, 1.2), ('sai_da_agua', 'a pata sai da agua', .2, 1.2), ('pinca_fecha', 'a pinca fecha', .2, .8), ('onda', 'onda', 1.5, 3.)) for k in K if k['evento'] == e]
vis = []; [vis.append(l) for l in lup if l[2] not in [v[2] for v in vis]]; w = (W - 10 * (len(vis) - 1)) // max(1, len(vis))
for i, (t, u, n) in enumerate(vis):
    z = m[int(max(0, t) * SR):int((t + u) * SR)]; q = X0 + i * (w + 10); im.paste(onda(z, w, 70, (255, 190, 120)), (q, y + 16)); im.paste(espectro(z, w, 210, n=512, piso=-100, teto=-38), (q, y + 88)); d.text((q, y), f'{n}: de {t:.2f} a {t + u:.2f} s', font=fonte(11, True), fill=(255, 225, 120))
im.crop((0, 0, W + 40, min(H, y + 312))).save(sai, quality=85); print(json.dumps(dict(ffmpeg=ff, **R), ensure_ascii=False))
