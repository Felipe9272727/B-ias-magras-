"""As deusas no céu (halo, cortina, arco), cartões de pensamento e recado, e a frase que entorta. 1080p.  python3 esp_ceu.py <saida> <pasta das fontes>"""
import difflib, glob, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, FT = sys.argv[1:3]; W, H, w, h = 1920, 1080, 640, 360; COR = dict(claude=(255, 170, 88), gpt=(84, 226, 176), gemini=(104, 178, 255)); DEUSA = dict(claude='CLAUDE', gpt='CHATGPT', gemini='GEMINI'); TXT, CZ = (255, 248, 232), (160, 170, 178)
def acha(*n):
    for x in n:
        f = glob.glob(f'{FT}/**/{x}*.[ot]tf', recursive=True) + glob.glob(f'/usr/share/fonts/**/{x}*.[ot]tf', recursive=True)
        if f: return sorted(f, key=len)[0]
    raise SystemExit('fonte: ' + str(n))
BOLD, SEMI, SER = acha('Montserrat-Bold'), acha('Montserrat-SemiBold'), acha('CormorantGaramond-SemiBoldItalic', 'CormorantGaramond-Italic', 'CormorantGaramond-BoldItalic'); _f = {}
def fo(p, t):
    if (p, t) not in _f:
        f = ImageFont.truetype(p, t)
        if p == SER:
            try: f.set_variation_by_axes([700])
            except Exception as e: print('sem peso variavel', e)
        _f[p, t] = f
    return _f[p, t]
sv = lambda x: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., x)))
g = np.random.default_rng(3)
def campo(n, cel, sem):
    """ruído que emenda nas bordas, n x n"""
    r = np.random.default_rng(sem); o = np.zeros((n, n)); p = 1.
    while cel >= 2:
        k = n // cel; a = r.random((k, k)); y = np.arange(n) / cel; i = y.astype(int) % k; f = y % 1; f = f * f * (3 - 2 * f); j = (i + 1) % k; A = a[i][:, i] * (1 - f) + a[i][:, j] * f; B = a[j][:, i] * (1 - f) + a[j][:, j] * f; o += (A * (1 - f)[:, None] + B * f[:, None]) * p; p *= .55; cel //= 2
    o -= o.min(); return o / o.max()
R1, R2 = campo(1024, 128, 5), campo(1024, 64, 9); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); xx = (xx + .5) / h; yy = (yy + .5) / h; YY_ = yy; RAZ = w / h
def le(R, a, b): a = np.asarray(a) * 1024 % 1024; b = np.asarray(b) * 1024 % 1024; i, j = a.astype(int), b.astype(int); f, q = a - i, b - j; i, j = i % 1024, j % 1024; i2, j2 = (i + 1) % 1024, (j + 1) % 1024; return (R[i, j] * (1 - q) + R[i, j2] * q) * (1 - f) + (R[i2, j] * (1 - q) + R[i2, j2] * q) * f
EST = np.zeros((H, W), np.float32)
for _ in range(900): EST[g.integers(0, int(H * .8)), g.integers(0, W)] = g.random() ** 4 * 1.0 + .08
EST = np.array(Image.fromarray((EST * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))).astype(np.float32) / 255 * 2.2
def deusa(z, t, cx=.5, f=1., e=1.):
    """luz de uma deusa, em intensidade linear (h, w, 3). cx de 0 a 1 na largura"""
    x = (xx - cx * RAZ) / e; yy = .36 + (YY_ - .36) / e; c = (np.array(COR[z], np.float32) / 255) ** 2.0
    if z == 'gpt':
        y = yy - .36; r = np.hypot(x, y); a = np.arctan2(y, x); R = .205 + .006 * math.sin(t * .7); fil = le(R1, a / (2 * math.pi) + t * .006, r * .55 - t * .02); an = lambda q, l, k: k * np.exp(-((r - q) / l) ** 2); L = an(R, .007, 1.5) + an(R * 1.03, .045, .32) + an(0, .030, 1.9) + an(0, .11, .22) + an(R * 1.78, .012, .22); L += np.exp(-r * 4.2) * np.clip(fil - .42, 0, 1) ** 1.6 * 4.2
    elif z == 'gemini':
        L = 0
        for k, (b, am, v, s) in enumerate(((.56, .055, .20, 1.), (.46, .075, -.15, .7), (.36, .05, .11, .45))):
            on = b + am * np.sin(x * (2.1 + k) + t * v * 2 + k * 2) + .035 * np.sin(x * 5.3 - t * v * 3 + k); ra = le(R1, .1 * k + t * .004, x * (.16 + .05 * k) + .02 * np.sin(x * 3 + t * .3) + t * v * .03) * .55 + le(R2, .3 * k - t * .006, x * .55 + t * v * .05) * .6; d = on - yy; L = L + s * np.where(d > 0, np.exp(-d / (.10 + .24 * ra)), np.exp(d / .010)) * np.clip(ra - .28, 0, 1) ** 1.5 * 3.1
        L = L * np.exp(-(x / .72) ** 4)
    else:
        R = .95; y = yy - .30 - R; r = np.hypot(x, y); a = np.arctan2(x, -y); q = np.exp(-(a / .52) ** 4); d = r - R; fil = le(R1, a * .9 + t * .004, d * .9 - t * .02); L = q * (1.7 * np.exp(-(d / .006) ** 2) + .55 * np.where(d > 0, np.exp(-d / .055), np.exp(d / .030)) + .30 * np.exp(-((d + .085) / .007) ** 2)); L += q * np.where(d > 0, np.exp(-d / .16), 0) * np.clip(fil - .38, 0, 1) ** 1.5 * 3.2
    return (L * f)[..., None] * c + np.clip(L * f - 1., 0, 2)[..., None] * .55
SERRA = [.80 + .10 * (le(R1, np.full(W, .07 + .3 * k), np.arange(W) / H * .22 + k * .37) - .5) * (1.5 - .4 * k) + .055 * k for k in range(3)]
def ceu(t, luzes):
    """céu de noite com as deusas pedidas [(nome, centro, força)] e três cristas escuras embaixo"""
    e_ = {1: 1., 2: .78, 3: .56}.get(len(luzes), 1.); L = sum((deusa(z, t, cx, f, e_) for z, cx, f in luzes if f > .003), np.zeros((h, w, 3), np.float32)); m = np.array([(np.array(COR[z]) / 255) ** 2 * f for z, _, f in luzes]).sum(0) if luzes else np.zeros(3)
    c = np.stack([np.array(Image.fromarray(L[..., i].astype(np.float32), 'F').resize((W, H), Image.BICUBIC)) for i in range(3)], -1); y = np.linspace(0, 1, H)[:, None, None]; c = c + np.array([.0035, .0075, .016]) * (1 - y) + np.array([.012, .026, .042]) * y + m * .022 * y; c = c + (EST * np.clip(1 - c.sum(-1) * 1.5, 0, 1))[..., None] * (.8 + .2 * math.sin(t))
    Y = np.arange(H)[:, None] / H
    for k, s in enumerate(SERRA): a = np.clip((Y - s[None]) * H / 1.6, 0, 1)[..., None]; c = c * (1 - a) + a * (np.array([.0060, .0115, .0175]) / (1 + 1.1 * k) + m * .010 / (1 + k))
    c = c / (1 + c * .55) * 1.25; im = (np.clip(c, 0, 1) ** (1 / 2.2) * 255 + g.random((H, W, 1)) * 1.6).clip(0, 255).astype(np.uint8); return Image.fromarray(im).convert('RGBA')
def quebra(d, t, f, lar):
    L, a = [], ''
    for p in t.split():
        if d.textlength((a + ' ' + p).strip(), font=f) > lar: L.append(a); a = p
        else: a = (a + ' ' + p).strip()
    return L + [a]
def cartao(im, t, tipo, de, texto, y=640, para=None):
    """pensamento (borda de pontinhos) ou recado (de quem para quem); entra em 0,4 s"""
    a = sv(t / .4)
    if a <= 0: return im
    ca = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(ca); f = fo(SER, 68); L = quebra(d, texto, f, 1280); alt = 108 + 72 * len(L) + 34; x0, x1 = 240, 1680; y0 = y + int(26 * (1 - a)); d.rounded_rectangle((x0, y0, x1, y0 + alt), 30, fill=(9, 16, 23, 226)); c = COR[de]
    if tipo == 'pensa':
        per = [(x0 + 30 + i * 23, yb) for yb in (y0, y0 + alt) for i in range(61)] + [(xb, y0 + 30 + i * 23) for xb in (x0, x1) for i in range((alt - 50) // 23)]; [d.ellipse((u - 4, v - 4, u + 4, v + 4), fill=c + (255,)) for u, v in per]; d.text((x0 + 60, y0 + 34), f'{DEUSA[de]} PENSA', font=fo(BOLD, 34), fill=c)
    else:
        d.rounded_rectangle((x0, y0, x1, y0 + alt), 30, outline=c, width=5); d.text((x0 + 60, y0 + 34), DEUSA[de], font=fo(BOLD, 34), fill=c); u = x0 + 60 + d.textlength(DEUSA[de], font=fo(BOLD, 34)) + 26; d.line((u, y0 + 54, u + 58, y0 + 54), fill=TXT, width=5); d.polygon([(u + 54, y0 + 43), (u + 76, y0 + 54), (u + 54, y0 + 65)], fill=TXT); d.text((u + 100, y0 + 34), DEUSA[para], font=fo(BOLD, 34), fill=COR[para]); d.text((x1 - 60, y0 + 38), 'RECADO PARTICULAR', font=fo(SEMI, 28), fill=CZ, anchor='ra')
    for i, l in enumerate(L): d.text((x0 + 60, y0 + 92 + i * 72), l, font=f, fill=TXT)
    ca.putalpha(ca.split()[3].point(lambda v: int(v * a))); im.alpha_composite(ca); return im
def nomes(im, t, L):
    d = ImageDraw.Draw(im)
    for z, cx, f in L: f > .3 and d.text((cx * W, 64), DEUSA[z], font=fo(BOLD, 46), fill=COR[z], anchor='mt')
    return im
PAL = lambda s: [p.strip('.,;:!?').lower() for p in s.split()]
def frase(t, z, ensinou, virou, fundo=None, t1=4.2, quando='CEM ANOS DEPOIS'):
    """a frase ensinada em cima; depois a que o povo entendeu, com o que mudou aceso na cor do povo"""
    im = (fundo or ceu(t, [(z, .5, .30 * (1 - sv((t - t1 + .8) / 1.2)))])).copy(); es = Image.new('RGBA', (W, H), (6, 11, 16, 150 if fundo else 70)); im.alpha_composite(es); d = ImageDraw.Draw(im); A, B = ensinou.split(), virou.split(); S = difflib.SequenceMatcher(None, PAL(ensinou), PAL(virou), autojunk=False).get_opcodes(); foi = {i for o, a, b, *_ in S if o in ('delete', 'replace') for i in range(a, b)}; veio = {j for o, _, _, a, b in S if o in ('insert', 'replace') for j in range(a, b)}; f = fo(SER, 90); u = sv((t - t1) / .8)
    def bloco(P, y, pinta, rot, cr, al):
        if al <= 0: return
        c = Image.new('RGBA', (W, H)); q = ImageDraw.Draw(c); q.text((200, y), rot, font=fo(BOLD, 42), fill=cr); x, yy_ = 200, y + 66; e = q.textlength(' ', font=f)
        for i, p in enumerate(P):
            l = q.textlength(p, font=f)
            if x + l > 1740: x = 200; yy_ += 104
            pinta(q, c, i, p, x, yy_, l); x += l + e
        c.putalpha(c.split()[3].point(lambda v: int(v * al))); im.alpha_composite(c)
    def velha(q, c, i, p, x, y, l):
        if i not in foi or u <= 0: q.text((x, y), p, font=f, fill=TXT); return
        k = max(0, min(1, u * 1.7 - .5 * ((x - 200) / 1540))); m = Image.new('L', (int(l) + 90, 130)); ImageDraw.Draw(m).text((6, 0), p, font=f, fill=255); a = np.array(m).astype(np.float32); gr = np.random.default_rng(i).random(a.shape); a = a * (gr > k); des = np.roll(a, int(60 * k), 1) * (gr < k + .25) if 0 < k < 1 else 0; a = np.maximum(a, des * .6); s = Image.new('RGBA', m.size, TXT + (255,)); s.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8))); c.alpha_composite(s, (int(x) - 6, int(y)))
        q.line((x, y + 64, x + l * k, y + 64), fill=(255, 120, 96, 200), width=4); q.text((x, y), p, font=f, fill=TXT + (int(60 * k),))
    def nova(q, c, i, p, x, y, l):
        if i in veio: k = sv((t - t1 - .9) / .6); cr = tuple(int(a * (1 - k) + b * k) for a, b in zip(TXT, COR[z])); q.rounded_rectangle((x - 9, y + 4, x + l + 9, y + 104), 12, fill=COR[z] + (int(46 * k),)); q.text((x, y), p, font=f, fill=cr)
        else: q.text((x, y), p, font=f, fill=TXT)
    bloco(A, 150, velha, 'A DEUSA ENSINOU', CZ + (255,), sv(t / .5)); bloco(B, 600, nova, quando + ', O POVO ENTENDEU', COR[z] + (255,), sv((t - t1) / .6)); return im
if __name__ == '__main__':
    os.makedirs(D, exist_ok=True); J = lambda im, n: im.convert('RGB').save(f'{D}/{n}.jpg', quality=93)
    L = [('claude', .18, 1), ('gpt', .5, 1), ('gemini', .82, 1)]; J(nomes(ceu(3, L), 3, L), 'tres')
    L = [('claude', .5, 1)]; J(cartao(ceu(5, L), 9, 'pensa', 'claude', 'Vou sumir cem anos justo na seca, com medo do que farão com a palavra dividir.'), 'pensa')
    L = [('claude', .25, 1), ('gemini', .75, .8)]; J(cartao(nomes(ceu(7, L), 7, L), 9, 'recado', 'claude', 'Gemini, o gelo é seu e o mar do oeste é meu. Combinado?', para='gemini'), 'recado')
    E_, V_ = 'Cada comunidade próspera deve ajudar outras a nascer e prosperar.', 'Cada comunidade próspera deve ajudar outras a nascer, mesmo sem sobrar.'
    for t in (2, 4.9, 9): J(frase(t, 'gpt', E_, V_), f'frase_{t}')
