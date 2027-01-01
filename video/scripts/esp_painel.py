"""Mapa animado, placar, painel dos povos e balança da conversão, em 1080p.  python3 esp_painel.py <pasta com relevo_*.png, regioes.png e sil_*.png> [filme]"""
import glob, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = sys.argv[1]; AQ = os.path.dirname(os.path.abspath(__file__)); G = json.load(open(f'{AQ}/../especies3d/mapa_dados.json')); IND = json.load(open(f'{D}/indice.json'))
Q = ['claude', 'gpt', 'gemini']; ORD = ['gpt', 'gemini', 'claude']; NOME = dict(claude='POLVO', gpt='CARANGUEJO', gemini='PINGUIM'); POVO = dict(claude='OCTARI', gpt='KRÁVI', gemini='NIVAI'); DEUSA = dict(claude='CLAUDE', gpt='CHATGPT', gemini='GEMINI'); SIL = dict(claude='polvo_0', gpt='caranguejo_0', gemini='pinguim_35')
COR = dict(claude=(255, 170, 88), gpt=(84, 226, 176), gemini=(104, 178, 255)); FUNDO, TXT, CZ = (13, 21, 28), (255, 248, 232), (150, 160, 166)
def acha(*n):
    for x in n:
        f = glob.glob(f'/usr/share/fonts/**/{x}*.[ot]tf', recursive=True)
        if f: return sorted(f)[0]
    raise SystemExit('fonte: ' + str(n))
TINTA = .60; MAR = .74
BOLD, SEMI = acha('Montserrat-Bold', 'Montserrat'), acha('Montserrat-SemiBold', 'Montserrat'); _f = {}
def fo(p, t): return _f.setdefault((p, t), ImageFont.truetype(p, t))
reg = np.array(Image.open(f'{D}/regioes.png').convert('L')).astype(int) // 7; H, W = reg.shape; RL = {k: np.array(Image.open(f'{D}/relevo_{k}.png').convert('RGB')).astype(np.float32) for k in set(IND)}
yy, xx = np.mgrid[0:H, 0:W]; CEN = [(xx[reg == c].mean(), yy[reg == c].mean()) for c in range(35)]
def grossa(m, n):
    for _ in range(n): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m
def macia(m, r=.9): return np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)[..., None] / 255
DIV = macia(grossa((reg != np.roll(reg, 1, 0)) | (reg != np.roll(reg, 1, 1)), 0) & (yy > 0) & (xx > 0)); _s = {}
def sil(q, t, cor):
    k = (q, t, cor)
    if k not in _s: a = Image.open(f'{D}/sil_{SIL[q]}.png').split()[3]; a = a.crop(a.getbbox()); e = t / max(a.size); a = a.resize((max(1, round(a.width * e)), max(1, round(a.height * e))), Image.LANCZOS); im = Image.new('RGBA', a.size, cor + (255,)); im.putalpha(a); _s[k] = im
    return _s[k]
def poe(im, s, cx, cy, sombra=True):
    x, y = round(cx - s.width / 2), round(cy - s.height / 2)
    if sombra: b = Image.new('RGBA', (s.width + 24, s.height + 24)); b.paste((0, 0, 0, 255), (12, 14), s.split()[3]); a = b.split()[3].filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, int(v * .9))); b.putalpha(a); im.alpha_composite(b, (max(0, x - 12), max(0, y - 12)))
    im.alpha_composite(s, (max(0, x), max(0, y)))
sv = lambda x: (lambda x: x * x * (3 - 2 * x))(max(0., min(1., x)))
def linha(k, tp=None, tn=None, tc=None):
    """o que acontece no mapa do século k: lista (instante, duração, célula, de, para, tipo) e o tempo total"""
    a = sum(G[k - 1]['mapa'], []) if k else [''] * 35; b = sum(G[k]['mapa'], []); L = []; t = .9 if tp is None else tp; at = a[:]
    for c in [i * 7 + j for i, j in G[k]['perdas']]: L.append((t, .7, c, at[c], '', 'perda')); at[c] = ''
    if G[k]['perdas']: t += 1.6
    t = t if tn is None else tn
    nv = [i * 7 + j for i, j in G[k]['novas']] if k else [c for c in range(35) if b[c]]
    for n, c in enumerate(sorted(nv, key=lambda c: (Q.index(b[c]), c))): L.append((t + n * .16, .45, c, at[c], b[c], 'nova')); at[c] = b[c]
    if nv: t += len(nv) * .16 + 1.
    t = t if tc is None else tc
    for c in [i * 7 + j for i, j in G[k]['conv']]: L.append((t, 1.1, c, at[c], b[c], 'conv')); at[c] = b[c]; t += 1.9
    assert at == b, (k, at, b); return a, L, t + 1.2
def tinta(k, c): return MAR if sum(map(list, G[k]['chao']), [])[c][0].upper() == 'M' else TINTA
def mapa(k, t, tp=None, tn=None, tc=None, niveis=True):
    a, L, fim = linha(k, tp, tn, tc); dono = a[:]; mix = np.zeros((35, 4), np.float32); puls = np.zeros(35, np.float32)
    for c in range(35):
        if a[c]: mix[c] = (*COR[a[c]], tinta(k, c))
    rl = RL[IND[max(0, k - 1)]]; u = sv(t / .9); rl = rl * (1 - u) + RL[IND[k]] * u; var = np.zeros((H, W), np.float32); lim = {}
    for t0, d, c, de, pa, tp in L:
        p = (t - t0) / d
        if p <= 0: continue
        al = np.array((*(COR[pa] if pa else (40, 40, 44)), tinta(k, c) if pa else .0), np.float32)
        if tp == 'conv' and p < 1: lim[c] = (p, al)                         # varre de um lado ao outro
        else: q = sv(p); mix[c] = mix[c] * (1 - q) + al * q if de else np.array((*al[:3], al[3] * q))
        if p >= .5: dono[c] = pa
        puls[c] = max(puls[c], max(0, 1 - p / 1.6) if p > 0 else 0)
    cam = mix[reg]
    for c, (p, al) in lim.items(): m = (reg == c) & (xx < CEN[c][0] - 115 + 230 * p); cam[m] = al
    f = cam[..., 3:]; lum = rl.mean(-1, keepdims=True) / 255; med = np.bincount(reg.ravel(), lum.ravel(), 35)[reg][..., None] / np.bincount(reg.ravel(), minlength=35)[reg][..., None]; im = rl * (1 - f) + (cam[..., :3] * np.clip(.86 + .72 * (lum - med), .55, 1.12)) * f; im += (puls[reg][..., None]) * 78
    dn = np.array([Q.index(x) + 1 if x else 0 for x in dono])[reg]; fr = ((dn != np.roll(dn, 2, 0)) | (dn != np.roll(dn, 2, 1))) & (yy > 2) & (xx > 2); fr = macia(grossa(fr, 2), 1.); im = im * (1 - DIV * .38) + np.array((255, 246, 226)) * DIV * .38; im = im * (1 - fr * .9) + np.array((255, 250, 238)) * fr * .9
    q = FUNDO_IM() if FUNDO_IM else Image.new('RGBA', (1920, 1080), FUNDO + (255,)); mk = Image.new('L', (W, H)); ImageDraw.Draw(mk).rounded_rectangle((0, 0, W - 1, H - 1), 22, 255); q.paste(Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)), (80, 90), mk); d = ImageDraw.Draw(q)
    for c in range(35):
        if dono[c]: poe(q, sil(dono[c], 62, (255, 255, 255)), 80 + CEN[c][0], 90 + CEN[c][1])
    x = 1392; d.text((x, 78), f'ANO {G[k]["ano"]}', font=fo(BOLD, 92), fill=TXT); n = {z: dono.count(z) for z in Q}; topo = max(n.values())
    for m, z in enumerate(ORD):
        y = 226 + m * 208; d.rounded_rectangle((x, y, 1840, y + 186), 20, fill=(24, 35, 44), outline=COR[z] if n[z] == topo and topo else (44, 58, 68), width=5 if n[z] == topo and topo else 2); poe(q, sil(z, 92, COR[z]), x + 66, y + 93, False); d.text((x + 128, y + 22), NOME[z], font=fo(BOLD, 30), fill=TXT); nv = G[k]['povo'][z]['nivel'] if t > fim - 1.6 or not k else G[k - 1]['povo'][z]['nivel']; d.text((x + 128, y + 72), nv.upper(), font=fo(SEMI, 32), fill=COR[z]); d.text((1826, y + 116), str(n[z]), font=fo(BOLD, 84), fill=TXT, anchor='rm')
        g = {None: '', True: 'DEUSA FICOU', False: 'DEUSA SUMIU'}[G[k]['povo'][z]['ficou']]; d.text((x + 128, y + 122), g, font=fo(SEMI, 25), fill=CZ)
    lv = 35 - sum(n.values()); d.text((x, 872), 'TERRA LIVRE', font=fo(SEMI, 36), fill=CZ); d.text((1840, 894), str(lv), font=fo(BOLD, 84), fill=TXT if lv else (255, 120, 96), anchor='rm')
    d.rounded_rectangle((x, 948, 1840, 972), 12, fill=(36, 48, 57)); px = x
    for z in ORD:
        w = 448 * n[z] / 35
        if w > 1: d.rectangle((px, 948, px + w - 3, 972), fill=COR[z]); px += w
    return q.convert('RGB')
FUNDO_IM = None
BAR = ['FORÇA', 'INTELIGÊNCIA', 'UNIÃO', 'FERTILIDADE']
def painel(k, t, acesas={}):
    q = Image.new('RGBA', (1920, 1080), FUNDO + (255,)); d = ImageDraw.Draw(q)
    for m, z in enumerate(['gpt', 'gemini', 'claude']):
        x, y = 80 + m * 600, 90; p = G[k]['povo'][z]; d.rounded_rectangle((x, y, x + 560, y + 900), 26, fill=(22, 33, 42), outline=COR[z], width=4); poe(q, sil(z, 190, COR[z]), x + 130, y + 128, False); d.text((x + 250, y + 40), NOME[z], font=fo(BOLD, 40), fill=TXT); d.text((x + 250, y + 94), 'povo ' + POVO[z][0] + POVO[z][1:].lower(), font=fo(SEMI, 34), fill=CZ); d.text((x + 250, y + 142), 'deusa: ' + DEUSA[z], font=fo(SEMI, 30), fill=COR[z]); d.text((x + 250, y + 186), p['nivel'].upper(), font=fo(BOLD, 34), fill=TXT)
        for b, v in enumerate(p['barras']):
            yb = y + 268 + b * 122; on = not acesas or b in acesas.get(z, ()); c = COR[z] if on else tuple(int(c * .32 + f * .68) for c, f in zip(COR[z], (22, 33, 42))); d.text((x + 34, yb), BAR[b], font=fo(BOLD, 34), fill=TXT if on else (92, 104, 112)); vv = v * sv((t - .5 - b * .12) / .9); d.text((x + 526, yb + 42), str(round(vv)), font=fo(BOLD, 64), fill=TXT if on else (92, 104, 112), anchor='rm')
            for s in range(10): xs = x + 34 + s * 41; d.rounded_rectangle((xs, yb + 50, xs + 35, yb + 84), 7, fill=(40, 53, 63)); ch = max(0, min(1, vv - s)); ch > .02 and d.rounded_rectangle((xs, yb + 50, xs + 35 * ch, yb + 84), min(7, int(17 * ch)), fill=c)
        d.text((x + 34, y + 776), 'MUDANÇAS DE CORPO', font=fo(SEMI, 30), fill=CZ)
        for s in range(4): xs = x + 34 + s * 66; d.ellipse((xs, y + 822, xs + 46, y + 868), fill=COR[z] if s < p['corpo'] else None, outline=COR[z], width=4)
    return q.convert('RGB')
def balanca(za, zb, k, t, chance=None):
    q = Image.new('RGBA', (1920, 1080), FUNDO + (255,)); d = ImageDraw.Draw(q); V = {z: (G[k]['povo'][z]['barras'][2], G[k]['povo'][z]['barras'][1]) for z in (za, zb)}; a1, a2, a3 = sv((t - .6) / 1.2), sv((t - 2.6) / 1.), sv((t - 4.2) / 1.); peso = {z: V[z][0] * a1 + V[z][1] * a2 * (1 - .5 * a3) for z in V}; ang = max(-9, min(9, (peso[zb] - peso[za]) * 1.9)); cx, cy = 960, 836
    d.text((960, 62), 'A CONTA DE CONVERTER', font=fo(BOLD, 50), fill=TXT, anchor='mt'); r = math.radians(ang); P = {za: (cx - 520 * math.cos(r), cy - 520 * math.sin(r)), zb: (cx + 520 * math.cos(r), cy + 520 * math.sin(r))}
    d.polygon([(cx, cy + 4), (cx - 74, cy + 150), (cx + 74, cy + 150)], fill=(60, 76, 88)); d.line((*P[za], *P[zb]), fill=(190, 200, 206), width=16); d.ellipse((cx - 20, cy - 20, cx + 20, cy + 20), fill=TXT)
    for z in V:
        px, py = P[z]; un, it = V[z]; d.line((px, py, px, py - 44), fill=(190, 200, 206), width=16); d.ellipse((px - 13, py - 13, px + 13, py + 13), fill=TXT); py -= 52; d.rounded_rectangle((px - 330, py - 6, px + 330, py + 12), 9, fill=(190, 200, 206)); h = 34
        for lado, (v, nome, ap, cz) in enumerate(((un, 'UNIÃO', a1, 1.), (it * (1 - .5 * a3), 'INTELIGÊNCIA' if a3 < .5 else 'METADE DA INTELIGÊNCIA', a2, .62))):
            bx = px - 235 + lado * 250; c = tuple(int(x * cz + 20 * (1 - cz)) for x in COR[z])
            for s in range(math.ceil(v * ap - .01)): ch = min(1, v * ap - s); y1 = py - 10 - s * h; d.rounded_rectangle((bx, y1 - (h - 5) * ch, bx + 220, y1), 6, fill=c)
            if ap > .1:
                for j, pal in enumerate(reversed(nome.replace(' DA ', ' DA|').split('|'))): d.text((bx + 110, py - 24 - v * ap * h - j * 32), pal, font=fo(BOLD, 28), fill=TXT, anchor='ms')
        poe(q, sil(z, 120, COR[z]), px, 180, False); d.text((px, 250), NOME[z], font=fo(BOLD, 36), fill=TXT, anchor='mt'); s = f'{peso[z]:.1f}'.replace('.0', '').replace('.', ','); d.text((px, 1012), s, font=fo(BOLD, 96), fill=COR[z], anchor='mm')
    if t > 5.4: d.text((960, 1012), 'mais um dado de 1 a 6' if not chance else f'chance de {chance}%', font=fo(SEMI, 38), fill=CZ if not chance else TXT, anchor='mm')
    return q.convert('RGB')
if __name__ == '__main__':
    os.makedirs(f'{D}/telas', exist_ok=True); J = lambda im, n: im.save(f'{D}/telas/{n}.jpg', quality=92)
    J(painel(0, 9), 'painel_inicio'); J(painel(0, 9, dict(claude=(1,), gemini=(2,), gpt=())), 'painel_duas_barras'); J(mapa(0, 9), 'mapa_000'); J(mapa(4, 99), 'mapa_400'); J(mapa(5, 2.2), 'mapa_500_lava'); J(mapa(10, 99), 'mapa_1000'); J(balanca('claude', 'gemini', 7, 9), 'balanca_700')
    for k in (4,):
        T = linha(k)[2]; p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 30 -i - -crf 17 -pix_fmt yuv420p {D}/telas/mapa_{k * 100}.mp4'.split(), stdin=subprocess.PIPE)
        for f in range(int((T + 1.5) * 30)): p.stdin.write(mapa(k, f / 30).tobytes())
        p.stdin.close(); print('filme', k, p.wait(), round(T, 1), 's')
