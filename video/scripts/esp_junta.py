"""Montagem final. Imagem por cena: esp_junta.py video <cena> <planos.json> <quadros3d> <telas> <pasta do mapa> <fontes> <saida.mp4>
Som do filme inteiro: esp_junta.py som <planos.json> <voz> <sons> <musicas> <som.json> <saida.wav>
quadros3d = <plano>_<quadro>.jpg (960x540); telas = <plano>.mp4 (1080p60); voz = CC_FF.mp3 + cortes.json"""
import glob, json, math, os, re, subprocess as sp, sys
import numpy as np
MODO = sys.argv[1]; PASSO = int(os.environ.get('PASSO', 1)); FPS, SR, W, H = 60, 48000, 1920, 1080; AQ = os.path.dirname(os.path.abspath(__file__)); D3 = ('praia', 'baia', 'escarpa')
TIT = {3: ('ANO 100', 'TODAS SOMEM'), 4: ('ANO 200', 'A SECA'), 5: ('ANO 300', 'A DOENÇA'), 6: ('ANO 400', 'TRINTA ANOS DE INVERNO'), 7: ('ANO 500', 'O VULCÃO'), 8: ('ANO 600', 'TODAS SOMEM DE NOVO'), 9: ('ANO 700', 'O METAL'), 10: ('ANO 700', 'POR QUE NINGUÉM LIGA'), 11: ('ANO 800', 'A SEGUNDA DOENÇA'), 12: ('ANO 900', 'A ESTRELA'), 13: ('ANO 1000', 'O ÚLTIMO SÉCULO'), 14: ('MIL ANOS', 'DEPOIS')}
NOME = {'02b': ('TARU', 'o primeiro caranguejo', 'gpt'), '02e': ('ORIN', 'o primeiro pinguim', 'gemini'), '02h': ('TUMA', 'a primeira polvo', 'claude'), '04i': ('RUTI', 'pinguim', 'gemini'), '05f': ('VENI', 'curandeira', 'gemini'), '05l': ('KRABU', 'o último da família do Taru', 'gpt'), '12c': ('RIMVA', 'ferreira, neta do Tovra', 'gemini')}
FALA = {'04e': 'BRAVU', '05c': 'SAPRU', '05e': 'VENI', '11b': 'TOVRA', '11g': 'UM CARANGUEJO'}; BICHO = dict(gpt='caranguejo', gemini='pinguim', claude='polvo'); PARA = dict(claude='gemini', gemini='claude')
LIGOU = {7: '1', 10: '', 12: '', 13: ''}
def planos(f): return json.load(open(f))
if MODO == 'video':
    CENA = int(sys.argv[2]); PJ, Q3, TE, MAPA, FT, OUT = sys.argv[3:9]; sys.argv = ['x', '.', FT]; sys.path.insert(0, AQ); import esp_ceu as C
    sys.argv = ['x', MAPA]; import esp_painel as M
    from PIL import Image, ImageDraw, ImageFilter
    fo, BOLD, SEMI, sv, COR, TXT, CZ = C.fo, C.BOLD, C.SEMI, C.sv, C.COR, C.TXT, C.CZ; _c = {}
    def sombra(im, r=16, k=.85): a = im.split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * 1.6 * k))); s = Image.new('RGBA', im.size, (0, 0, 0, 255)); s.putalpha(a); return Image.alpha_composite(s, im)
    def guarda(k, f):
        if k not in _c: _c[k] = f()
        return _c[k]
    def cola(im, c, a, x=0, y=0):
        if a <= .01: return
        if a < 1: c = c.copy(); c.putalpha(c.split()[3].point(lambda v: int(v * a)))
        im.alpha_composite(c, (int(x), int(y)))
    def titulo(a, b):
        im = Image.new('RGBA', (W, 420)); d = ImageDraw.Draw(im); d.text((960, 150), a, font=fo(BOLD, 190), fill=TXT, anchor='mm'); d.line((820, 268, 1100, 268), fill=(255, 205, 120), width=6); d.text((960, 332), b, font=fo(SEMI, 60), fill=(255, 205, 120), anchor='mm'); return sombra(im, 22)
    def etiqueta(n, sub, z):
        im = Image.new('RGBA', (1100, 190)); d = ImageDraw.Draw(im); d.rounded_rectangle((40, 30, 52, 158), 6, fill=COR[z]); d.text((82, 24), n, font=fo(BOLD, 76), fill=TXT); sub and d.text((84, 112), sub, font=fo(SEMI, 42), fill=COR[z]); return sombra(im, 12)
    def selo(n, quem):
        im = Image.new('RGBA', (760, 210)); d = ImageDraw.Draw(im); d.rounded_rectangle((20, 20, 740, 190), 26, fill=(13, 21, 28, 235), outline=(255, 120, 96), width=6); x = 100 if len(quem) == 1 else 75
        for i, z in enumerate(quem): M.poe(im, M.sil(z, 104 if len(quem) == 1 else 74, COR[z]), x + i * 82, 105, False)
        d.text((205 if len(quem) > 1 else 180, 62), 'NINGUÉM', font=fo(BOLD, 52), fill=TXT); d.text((205 if len(quem) > 1 else 180, 116), 'LIGOU', font=fo(BOLD, 52), fill=TXT); d.text((705, 105), n, font=fo(BOLD, 110), fill=(255, 120, 96), anchor='rm'); return im
    QUEM = {'07f': ['gpt'], '08i': ['claude'], '08j': ['gpt'], '09d': ['gpt'], '11c': ['gpt', 'claude'], '12h': ['claude'], '12i': ['gpt'], '13f': ['claude'], '13g': ['gpt']}
    def por_cima(im, p, t, prim):
        T = p['dur']; i3 = p['onde'] in D3
        for j, (k, z, x, a, b) in enumerate(p['falas']):
            if k == 'T':
                m = re.search(r'NINGUÉM LIGOU · (.+)', x)
                if m and p['id'] in QUEM: n = m.group(1).replace(' e ', '+'); t0 = max(.2, T - 2.9); e = sv((t - t0) / .22); g = guarda('s' + p['id'], lambda: selo(n, QUEM[p['id']])); z_ = 1 + .22 * (1 - e); u = e * (1 - sv((t - T + .32) / .3)); u > .01 and cola(im, g if z_ < 1.01 else g.resize((int(g.width * z_), int(g.height * z_)), Image.BILINEAR), u, W - 60 - g.width * (1 + z_) / 2, 60 - g.height * (z_ - 1) / 2)
                continue
            if not i3: continue
            if k in 'PSC' and a - .1 <= t: fim = min(T, b + .5); al = 1 - sv((t - fim + .35) / .33); cd = Image.new('RGBA', (W, H)); al > .01 and (C.cartao(cd, t - a + .1, 'recado' if k == 'C' else 'pensa', z, x, 690, PARA.get(z)), cola(im, cd, al))
            elif k in 'BAFM' and a - .1 <= t: n, s = (FALA.get(p['id'], BICHO[z].upper()), BICHO[z]) if k == 'B' else (C.DEUSA[z], 'a deusa responde' if k == 'A' else 'deusa do ' + BICHO[z]); al = sv((t - a + .1) / .3) * (1 - sv((t - b - .05) / .3)); cola(im, guarda(f'e{p["id"]}{j}', lambda: etiqueta(n, s, z)), al, 50, 850)
        if p['id'] in NOME: n, s, z = NOME[p['id']]; t0 = T * .42 if p['id'] in ('02b', '02e', '02h', '04i') else .5; cola(im, guarda('n' + p['id'], lambda: etiqueta(n, s, z)), sv((t - t0) / .35) * (1 - sv((t - min(T - .1, t0 + 3.4) + .35) / .35)), 50, 850)
        if prim and CENA in TIT:
            k = sv((t - .15) / .35) * (1 - sv((t - 2.45) / .4))
            if k > .01: not i3 and cola(im, guarda('esc', lambda: Image.new('RGBA', (W, H), (8, 14, 20, 225))), k); cola(im, guarda('tit', lambda: titulo(*TIT[CENA])), k, 0, 330 if not i3 else 560)
        return im
    L = [p for p in planos(PJ) if p['cena'] == CENA]; out = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT], stdin=sp.PIPE); tot = 0
    for n, p in enumerate(L):
        N = round(p['dur'] * FPS); i3 = p['onde'] in D3
        if i3: qd = lambda q: next((f for k in range(q, max(0, q - PASSO), -1) if os.path.exists(f := f'{Q3}/{p["id"]}_{k:05d}.jpg')), None); falta = [q for q in range(1, N + 1) if not qd(q)]; assert not falta, (p['id'], 'faltam quadros', len(falta), falta[:12])
        else: r = sp.Popen(['ffmpeg', '-v', 'error', '-i', f'{TE}/{p["id"]}.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=sp.PIPE); ult = None
        for q in range(1, N + 1):
            if i3: im = Image.open(qd(q)).convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5, 50, 2)).convert('RGBA')
            else: b = r.stdout.read(W * H * 3); ult = b if len(b) == W * H * 3 else ult; im = Image.frombytes('RGB', (W, H), ult).convert('RGBA')
            im = por_cima(im, p, (q - 1) / FPS, n == 0); e = 1.
            if n == 0 and CENA: e = sv(q / 16)
            if n == len(L) - 1: e *= 1 - sv((q - N + (70 if CENA == 14 else 13)) / (68 if CENA == 14 else 13))
            out.stdin.write((im.convert('RGB') if e >= .999 else im.convert('RGB').point(lambda v: int(v * e))).tobytes())
        tot += N; print('ok', p['id'], N, flush=True)
    out.stdin.close(); assert out.wait() == 0; print('CENA', CENA, tot, 'quadros'); sys.exit()
# ---------- som
PJ, VO, SO, MU, SJ, OUT = sys.argv[2:8]; P = planos(PJ); COR_ = json.load(open(f'{VO}/cortes.json')); S_ = json.load(open(SJ))
def le(f, ini=0, dur=None, filtro=None): b = sp.run(['ffmpeg', '-v', 'error', '-ss', str(ini), *(['-t', str(dur)] if dur else []), '-i', f, *(['-af', filtro] if filtro else []), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
def rms(x): a = np.abs(x).max(1) > 1e-3; return 20 * np.log10(np.sqrt(np.mean(x[a] ** 2)) + 1e-9) if a.any() else -99
nivel = lambda x, db: x * 10 ** ((db - rms(x)) / 20)
def rampa(x, a, b):
    x = x.copy(); na, nb = min(len(x) // 2, int(a * SR)), min(len(x) // 2, int(b * SR))
    if na: x[:na] *= np.linspace(0, 1, na)[:, None]
    if nb: x[-nb:] *= np.linspace(1, 0, nb)[:, None]
    return x
def reflexos(x, L, cauda=.6):
    r = np.concatenate([x, np.zeros((int(cauda * SR), 2), np.float32)]); n0 = len(x)
    for i, (atr, g) in enumerate(L): n = int(atr * SR); m = min(n0, len(r) - n); r[n:n + m] += x[:m] * g * np.array((1, .8) if i % 2 else (.8, 1), np.float32)
    return r
SALA = ((.031, .22), (.053, .17), (.089, .12), (.137, .08)); ECO = ((.22, .42), (.44, .20), (.66, .09))
def fala(c, i, k, z):
    f = f'{VO}/{c:02d}_{i:02d}.mp3'; a, b = COR_[f'{c:02d}_{i:02d}']; tom = {'gpt': .93, 'gemini': 1.09, 'claude': 1.0}.get(z, 1) * (.97 if z == 'claude' else 1); x = rampa(le(f, a, b - a, f'asetrate=44100*{tom},aresample=44100,atempo={1 / tom:.5f}' if k == 'B' else None), .01, .04); x = nivel(x, -19)
    if k == 'V':   # o povo inteiro repete: três vozes um pouco fora do tempo
        y = x.copy()
        for t_, atr, g, pan in ((.95, .045, .5, (1, .4)), (1.045, .085, .45, (.4, 1))): v = le(f, a, b - a, f'asetrate=44100*{t_},aresample=44100,atempo={1 / t_:.5f}'); v = nivel(v, -19) * g * np.array(pan, np.float32); n = int(atr * SR); m = min(len(v), len(y) - n); y[n:n + m] += v[:m]
        x = nivel(reflexos(y, SALA), -19)
    elif k in 'PS': x = reflexos(x, ECO, .8)
    elif k in 'EAFCM': x = nivel(reflexos(x, SALA if k != 'C' else SALA[:2], .3), -19)
    return np.tanh(x / .8) * .8
DUR = sum(round(p['dur'] * FPS) for p in P) / FPS; NT = int((DUR + 1) * SR); V, E, A, Mz = [np.zeros((NT, 2), np.float32) for _ in range(4)]; feito = set()
def poe(z, x, t): i = int(t * SR); i < len(z) and z[i:i + len(x)].__iadd__(x[:len(z) - i])
_s = {}
def som(n):
    if n not in _s: _s[n] = le(f'{SO}/{n}.mp3')
    return _s[n]
def laco(n, dur):
    x = som(n); N = int(dur * SR)
    if len(x) < SR * 3: return None
    k = int(1.0 * SR); y = x
    while len(y) < N + k: a = y[-k:] * np.linspace(1, 0, k)[:, None] + x[:k] * np.linspace(0, 1, k)[:, None]; y = np.concatenate([y[:-k], a, x[k:]])
    return y[:N]
def forte(x, dur):
    n = int(dur * SR)
    if len(x) <= n: return x
    e = np.add.reduceat((x ** 2).mean(1), np.arange(0, len(x), 4800)); w = max(1, n // 4800); ac = np.convolve(e, np.ones(w), 'valid'); return x[int(ac.argmax()) * 4800:][:n]
t = 0; INI = {}; MARCA = {}
for p in P:
    T = round(p['dur'] * FPS) / FPS; INI[p['id']] = t; MARCA.setdefault(p['cena'], t)
    for k, z, x, a, b in p['falas']:
        if k == 'T': continue
        ch = (p['cena'], x)
        if ch in feito or a < -.01: continue
        feito.add(ch); c, i = (p['cena'], p['ind'][[y[2] for y in p['falas']].index(x)]); poe(V, fala(c, i, k, z), t + a)
    s = S_.get(p['id'], {})
    for n, db in s.get('ambiente', []):
        x = laco(n, T + .8) if os.path.exists(f'{SO}/{n}.mp3') else None
        if x is not None: poe(A, rampa(nivel(x, float(db)), .5, .8), max(0, t - .1))
    for n, u, db, d in s.get('efeitos', []):
        if os.path.exists(f'{SO}/{n}.mp3'): poe(E, rampa(nivel(forte(som(n), float(d)), float(db)), .02, min(.5, float(d) * .35)), t + float(u) * T)
    t += T
MUS = json.load(open(f'{MU}/musicas.json')); C_ = sorted(MARCA.items())
for j, (c, a) in enumerate(C_):
    n = MUS.get(str(c)); b = C_[j + 1][1] if j + 1 < len(C_) else DUR
    if n: _s.pop('mus', None); x = le(f'{MU}/{n}', 0, b - a + 3); x = x if len(x) >= (b - a) * SR else np.concatenate([x, x])[:int((b - a + 2) * SR)]; poe(Mz, rampa(nivel(x, -35), 2.0, 3.0), max(0, a - .8))
env = np.convolve(np.abs(V).max(1)[::480] > .012, np.ones(40) / 40, 'same'); env = np.repeat(np.clip(env * 1.6, 0, 1), 480)[:NT]; env = np.pad(env, (0, NT - len(env)))[:, None].astype(np.float32)
mix = V + E * (1 - .22 * env) + A * (1 - .30 * env) + Mz * (1 - .38 * env); mix = np.tanh(mix * 10 ** (2.5 / 20) / .78) * .78; mix = mix[:int(DUR * SR)]; print('duração', round(DUR, 1), 'pico', float(np.abs(mix).max()), 'voz', round(rms(V), 1), 'efeitos', round(rms(E), 1), 'ambiente', round(rms(A), 1), 'música', round(rms(Mz), 1))
o = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', OUT], stdin=sp.PIPE); o.stdin.write(mix.astype('<f4').tobytes()); o.stdin.close(); assert o.wait() == 0
