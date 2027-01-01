"""Todas as telas 2D do filme, em 1080p60. python3 esp_telas.py <pasta do mapa> <fontes> <saida> <planos.json> [id,id,... | foto]
planos.json = [{id, onde, cena, falas: [[tipo, quem, texto, ini, fim]], dur}] com os tempos reais das falas dentro do plano. Cada tela é TELA['id'](t, m, T): m[i] = início da fala i."""
import json, math, os, subprocess, sys
AQ = os.path.dirname(os.path.abspath(__file__)); MAPA, FONTES, SAI, PJ = sys.argv[1:5]; QUAIS = sys.argv[5] if len(sys.argv) > 5 else ''; sys.path.insert(0, AQ)
sys.argv = ['x', SAI, FONTES]; import esp_ceu as C
sys.argv = ['x', MAPA]; import esp_painel as M
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
fo, BOLD, SEMI, SER, sv, COR, TXT, CZ, FUNDO, ORD, NOME, DEUSA, G = C.fo, C.BOLD, C.SEMI, C.SER, C.sv, C.COR, C.TXT, M.CZ, M.FUNDO, M.ORD, M.NOME, M.DEUSA, M.G
VERM = (255, 120, 96); CAIXA = (24, 35, 44); LIN = (52, 68, 79); W, H = 1920, 1080
ap = lambda t, t0, d=.45: sv((t - t0) / d)
CENA_FUNDO = {1: 'praia', 2: 'praia', 3: 'areia', 4: 'areia', 5: 'poca', 6: 'neve', 7: 'cinza', 8: 'canal', 9: 'forja', 10: 'neve', 11: 'canal', 12: 'noite', 13: 'poca', 14: 'areia'}; AGORA = dict(cena=2, t=0, T=10); _fu = {}
def fundo_vivo():
    """cena do próprio filme, bem desfocada e escura, passando devagar atrás dos cartões"""
    n = CENA_FUNDO.get(AGORA['cena'], 'praia')
    if n not in _fu: a = np.asarray(Image.open(f'{AQ}/../especies3d/fundos/{n}.jpg').resize((2120, 1192), Image.BICUBIC).filter(ImageFilter.GaussianBlur(16))).astype(np.float32) / 255; l = a.mean(-1, keepdims=True); a = np.clip((l + (a - l) * 1.5), 0, 1); a = a / max(.25, float(np.percentile(a, 95))) * .36; yy = np.linspace(-1, 1, 1192)[:, None, None]; a = a * (1 - .30 * yy ** 2); _fu[n] = Image.fromarray((np.clip(a * .82 + np.array(FUNDO) / 255 * .42, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    k = AGORA['t'] / max(.1, AGORA['T']); return _fu[n].transform((W, H), Image.AFFINE, (1, 0, 190 * k, 0, 1, 56), Image.BILINEAR)
M.FUNDO_IM = fundo_vivo
def tela(): im = fundo_vivo(); return im, ImageDraw.Draw(im)
def camada(im, f, a, dy=18):
    """desenha f(draw, camada) por cima com transparência a, subindo um pouco"""
    if a <= .01: return
    c = Image.new('RGBA', (W, H)); f(ImageDraw.Draw(c), c)
    if a < 1: c.putalpha(c.split()[3].point(lambda v: int(v * a)))
    im.alpha_composite(c, (0, max(0, round(dy * (1 - a)))))
def cx(d, x0, y0, x1, y1, cor=LIN, larg=3, fill=(20, 30, 38), r=24): d.rounded_rectangle((x0, y0, x1, y1), r, fill=fill, outline=cor, width=larg)
def bicho(im, z, t_, x, y, cor=None): M.poe(im, M.sil(z, t_, cor or COR[z]), x, y, False)
def titulo(d, s, y=70, t=56, cor=TXT): d.text((960, y), s, font=fo(BOLD, t), fill=cor, anchor='mt')
def dado(d, x, y, l, cor, t=None, v=None):
    """dado de seis lados; sem valor, fica girando os pontos (não sabemos o número que saiu)"""
    d.rounded_rectangle((x - l / 2, y - l / 2, x + l / 2, y + l / 2), l * .18, fill=TXT, outline=cor, width=max(3, int(l * .05))); v = v or (1 + int(t * 9) * 5 % 6); p = {1: [4], 2: [0, 8], 3: [0, 4, 8], 4: [0, 2, 6, 8], 5: [0, 2, 4, 6, 8], 6: [0, 2, 3, 5, 6, 8]}[v]
    for i in p: a, b = x + (i % 3 - 1) * l * .27, y + (i // 3 - 1) * l * .27; d.ellipse((a - l * .085, b - l * .085, a + l * .085, b + l * .085), fill=FUNDO)
def barras(d, x, y, v, cor, larg=35, esp=6, alt=34, n=10):
    for s in range(n): a = x + s * (larg + esp); d.rounded_rectangle((a, y, a + larg, y + alt), 7, fill=(40, 53, 63)); k = max(0, min(1, v - s)); k > .03 and d.rounded_rectangle((a, y, a + larg * k, y + alt), min(7, int(larg * k / 2)), fill=cor)
# ---------- mapas
def mapa(k, **q): return lambda t, m, T: M.mapa(k, t, **{a: (b(m) if callable(b) else b) for a, b in q.items()}).convert('RGBA')
def conta_9_14(t, m, T):
    im = M.mapa(4, 99).convert('RGBA'); d = ImageDraw.Draw(im); L = (('Começou com', '9', TXT), ('Terra vazia', '+4', COR['gemini']), ('Dos caranguejos', '+1', COR['gpt']), ('Agora', '14', TXT)); a = ap(t, m[0] + .2) * (1 - ap(t, m[1] - .2))
    def f(d, c):
        cx(d, 190, 250, 1240, 800, COR['gemini'], 5, (13, 21, 28, 236)); bicho(c, 'gemini', 120, 290, 350); d.text((380, 320), 'PINGUIM', font=fo(BOLD, 54), fill=TXT)
        for i, (n, v, co) in enumerate(L):
            k = ap(t, m[0] + .3 + i * 1.5)
            if k > 0: y = 430 + i * 86; i == 3 and d.line((250, y - 4, 1180, y - 4), fill=LIN, width=4); d.text((260, y + 8), n, font=fo(SEMI, 48), fill=tuple(int(u * k + 20 * (1 - k)) for u in TXT)); d.text((1170, y + 4), v, font=fo(BOLD, 60), fill=co, anchor='ra')
    camada(im, f, a)
    def g(d, c): cx(d, 250, 400, 1180, 690, VERM, 6, (13, 21, 28, 240)); d.text((715, 425), '35 de 35', font=fo(BOLD, 150), fill=TXT, anchor='mt'); d.text((715, 606), 'ACABOU A TERRA VAZIA', font=fo(BOLD, 50), fill=VERM, anchor='mt')
    camada(im, g, ap(t, m[1] + (T - m[1]) * .62)); return im
def comercio(t, m, T):
    im = M.mapa(3, 99).convert('RGBA'); d = ImageDraw.Draw(im); (a, b), (c, e) = [(80 + M.CEN[i][0], 90 + M.CEN[i][1]) for i in min(((a, b) for a in range(35) for b in range(35) if sum(G[3]['mapa'], [])[a] == 'claude' and sum(G[3]['mapa'], [])[b] == 'gemini'), key=lambda p: abs(math.dist(M.CEN[p[0]], M.CEN[p[1]]) - 400) + 2 * abs(M.CEN[p[0]][1] - M.CEN[p[1]][1]))]; k = ap(t, .4, 1.)
    for s, z in ((-1, 'claude'), (1, 'gemini')):
        x0, x1 = (a, c) if s < 0 else (c, a); y = (b + e) / 2 + s * 44; xf = x0 + (x1 - x0) * k; g = 1 if x1 > x0 else -1; d.line((x0, y, xf, y), fill=(13, 21, 28), width=34); d.line((x0, y, xf, y), fill=COR[z], width=20); d.polygon([(xf + 46 * g, y), (xf, y - 32), (xf, y + 32)], fill=COR[z], outline=(13, 21, 28))
    def f(d, c_):
        cx(d, 190, 640, 1240, 960, LIN, 4, (13, 21, 28, 238))
        for i, (z, v0, v1) in enumerate((('claude', 9, 10), ('gemini', 3, 4))): y = 680 + i * 130; bicho(c_, z, 100, 270, y + 50); d.text((350, y), 'INTELIGÊNCIA', font=fo(SEMI, 34), fill=CZ); v = v0 + (v1 - v0) * ap(t, m[0] + 3.2, .8); barras(d, 350, y + 48, v, COR[z], 58, 8, 42); d.text((1200, y + 68), str(round(v)), font=fo(BOLD, 72), fill=TXT, anchor='rm')
    camada(im, f, ap(t, m[0] + 2.4)); return im
def hipotese(t, m, T):
    im = M.mapa(9, 99).convert('RGBA'); k = ap(t, T * .55, .8)
    def f(d, c):
        cx(d, 190, 280, 1240, 800, LIN, 4, (13, 21, 28, 240)); d.text((715, 312), 'SE O PINGUIM PERDER UMA', font=fo(BOLD, 46), fill=CZ, anchor='mt')
        for x, z, v0, v1 in ((450, 'gemini', 13, 12), (980, 'claude', 11, 12)): bicho(c, z, 170, x, 490); v = v1 if k > .5 else v0; d.text((x, 590), str(v), font=fo(BOLD, 170), fill=COR[z] if k > .5 else TXT, anchor='mt')
        if k > .5: d.text((715, 620), '=', font=fo(BOLD, 130), fill=TXT, anchor='mt')
    camada(im, f, ap(t, T * .25)); return im
def m800(t, m, T):   # 13, 10, 13
    a = m[0] + 1.6; return M.mapa(8, t, tp=a, tn=m[0] + (T - m[0]) * .66).convert('RGBA')
# ---------- painéis
def ficar_sumir(t, m, T):
    im, d = tela(); titulo(d, 'A CADA CEM ANOS, UMA ESCOLHA')
    for i, (tt, L, z) in enumerate((('FICAR', ('conserta uma frase', 'melhora uma barra', 'conversa com um deles', 'ocupa menos terra'), 'gpt'), ('SUMIR', ('ocupa mais terra', 'a frase pode entortar', 'ninguém corrige', ''), 'claude'))):
        def f(d, c, i=i, tt=tt, L=L, z=z):
            x = 130 + i * 860; cx(d, x, 200, x + 800, 960, COR[z], 5); d.text((x + 400, 240), tt, font=fo(BOLD, 92), fill=COR[z], anchor='mt')
            for j, s in enumerate(L):
                if not s: continue
                y = 420 + j * 125; bom = (i == 0 and j < 3) or (i == 1 and j == 0); c_ = TXT if bom else VERM; d.line((x + 70, y + 30, x + 110, y + 30), fill=c_, width=9); bom and d.line((x + 90, y + 10, x + 90, y + 50), fill=c_, width=9); d.text((x + 145, y), s, font=fo(SEMI, 50), fill=TXT)
        camada(im, f, ap(t, .1 + i * T * .42))
    return im
def tres(t, m, T):   # nomes dos povos, depois as quatro barras, depois acendem duas
    im, d = tela(); tn = [m[0] + 2.6, m[0] + 4.4, m[0] + 6.0]; tb = m[1] + .3; tl = m[1] + (T - m[1]) * .40; p0 = G[0]['povo']
    for i, z in enumerate(ORD):
        x = 80 + i * 600
        def f(d, c, i=i, z=z, x=x):
            cx(d, x, 90, x + 560, 990, COR[z], 4, (22, 33, 42)); bicho(c, z, 200, x + 130, 230); d.text((x + 250, 140), NOME[z].capitalize(), font=fo(BOLD, 46), fill=TXT); d.text((x + 250, 202), DEUSA[z], font=fo(SEMI, 36), fill=COR[z])
            if t > tn[i]: d.text((x + 250, 256), M.POVO[z].capitalize(), font=fo(BOLD, 52), fill=TXT)
            for b, v in enumerate(p0[z]['barras']):
                k = ap(t, tb + b * .9); 
                if k <= 0: continue
                on = t < tl or b in (1, 2); cr = COR[z] if on else tuple(int(a * .3 + e * .7) for a, e in zip(COR[z], (22, 33, 42))); tx = TXT if on else (92, 104, 112); yb = 380 + b * 150; d.text((x + 34, yb), M.BAR[b], font=fo(BOLD, 38), fill=tx); barras(d, x + 34, yb + 56, v * k, cr); d.text((x + 530, yb + 70), str(round(v * k)), font=fo(BOLD, 72), fill=tx, anchor='rm')
        camada(im, f, ap(t, .05 + i * .25))
    return im
def corpo(t, m, T):   # quatro mudanças; o corpo decide onde mora
    im, d = tela(); titulo(d, 'QUATRO MUDANÇAS DE CORPO EM MIL ANOS'); N = dict(gpt='carapaça clara', gemini='asa comprida', claude='pele que guarda água')
    for i, z in enumerate(ORD):
        y = 210 + i * 275; cx(d, 130, y, 1790, y + 245, COR[z], 4); bicho(im, z, 190, 270, y + 122); d.text((410, y + 34), NOME[z], font=fo(BOLD, 48), fill=TXT); k = ap(t, T * .35 + i * .5)
        for s in range(4): x = 440 + s * 104; d.ellipse((x - 32, y + 122, x + 42, y + 196), outline=COR[z], width=5, fill=tuple(int(a * k + b * (1 - k)) for a, b in zip(COR[z], CAIXA)) if s == 0 else None)
        if k > 0: d.text((940, y + 128), N[z], font=fo(SEMI, 56), fill=tuple(int(a * k + b * (1 - k)) for a, b in zip(TXT, CAIXA)))
    return im
def ficar(t, m, T):
    im, d = tela(); titulo(d, 'QUANDO A DEUSA FICA'); L = (('CONSERTA', 'uma frase torta'), ('+1', 'na barra que ela quiser'), ('CONVERSA', 'com um deles'), ('CRESCE MENOS', 'ocupa menos terra')); u = (T - m[0]); tt = (m[0] + u * .24, m[0] + u * .36, m[0] + u * .48, m[0] + u * .08)
    for i, (a, b) in enumerate(L):
        x, y = 130 + i % 2 * 850, 210 + i // 2 * 400; c = VERM if i == 3 else COR['gpt']
        def f(d, _, a=a, b=b, x=x, y=y, c=c): cx(d, x, y, x + 810, y + 350, c, 5); d.text((x + 405, y + 90), a, font=fo(BOLD, 86 if len(a) < 10 else 76), fill=c, anchor='mt'); d.text((x + 405, y + 220), b, font=fo(SEMI, 50), fill=TXT, anchor='mt')
        camada(im, f, ap(t, tt[i]))
    return im
NV = ['bando', 'tribo', 'cidade', 'império']
def degraus(t, m, T):
    im, d = tela(); titulo(d, 'QUANTO MAIS ORGANIZADO, MAIS RÁPIDO OCUPA TERRA VAZIA', 60, 46); u = m[1] - m[0]
    for i, n in enumerate(NV):
        def f(d, c, i=i, n=n): x = 110 + i * 430; y = 760 - i * 135; d.rounded_rectangle((x, y, x + 420, 900), 14, fill=(32 + 7 * i, 46 + 8 * i, 56 + 9 * i), outline=LIN, width=3); d.text((x + 210, y + 26), n.upper(), font=fo(BOLD, 56), fill=TXT, anchor='mt')
        camada(im, f, ap(t, m[0] + .1 + u * (.06, .42, .52, .60)[i]))
    for i, z in enumerate(ORD): k = ap(t, m[1] + .5 + i * .3, .7) if z != 'gemini' else 0; x = 110 + 90 + i * 120 + 430 * k; y = 760 - 135 * k - 64 - 50 * math.sin(math.pi * k); bicho(im, z, 110, x, y)
    for i, (z, v) in enumerate((('gpt', 8), ('gemini', 6), ('claude', 8))):
        if t > m[1] + 1.5: bicho(im, z, 74, 520 + i * 330, 980); d.text((575 + i * 330, 980), str(v), font=fo(BOLD, 74), fill=COR[z], anchor='lm')
    return im
def queda(t, m, T):   # inteligência cai, tribo vira bando
    im, d = tela(); z = 'gpt'; k = ap(t, T * .45, .9); bicho(im, z, 330, 380, 500); d.text((380, 720), 'CARANGUEJO', font=fo(BOLD, 56), fill=TXT, anchor='mt'); d.text((380, 800), f'{9 if t > .9 else 8} regiões', font=fo(BOLD, 60), fill=COR[z], anchor='mt'); d.text((760, 250), 'INTELIGÊNCIA', font=fo(BOLD, 52), fill=TXT); barras(d, 760, 340, 3 - k, COR[z], 74, 10, 66); d.text((1800, 300), str(round(3 - k)), font=fo(BOLD, 150), fill=VERM if k > .5 else TXT, anchor='rm'); a = ap(t, T * .62)
    d.text((760, 560), 'TRIBO', font=fo(BOLD, 120), fill=CZ if a > 0 else TXT); a > 0 and d.line((750, 640, 750 + 420 * a, 640), fill=VERM, width=12)
    camada(im, lambda d, c: d.text((760, 720), 'BANDO', font=fo(BOLD, 120), fill=VERM), a); return im
def fila(t, m, T):
    im, d = tela(); titulo(d, 'QUEM TEM MENOS TERRA OCUPA PRIMEIRO', 64, 56); L = (('gpt', 9, 1), ('gemini', 14, 3), ('claude', 12, 0)); u = T - m[0]
    for i in range(4): x = 560 + i * 210; d.rounded_rectangle((x, 180, x + 180, 340), 20, outline=CZ, width=5); d.text((x + 90, 260), 'VAGA', font=fo(BOLD, 40), fill=CZ, anchor='mm')
    for i, (z, a, p) in enumerate(L):
        def f(d, c, i=i, z=z, a=a, p=p):
            y = 400 + i * 210; cx(d, 160, y, 1760, y + 185, COR[z], 5); d.text((230, y + 92), f'{i + 1}º', font=fo(BOLD, 84), fill=TXT, anchor='lm'); bicho(c, z, 150, 460, y + 92); d.text((570, y + 92), NOME[z], font=fo(BOLD, 52), fill=TXT, anchor='lm'); d.text((1290, y + 92), f'{a} - {p}' if p else str(a), font=fo(SEMI, 60), fill=CZ, anchor='mm'); d.text((1700, y + 92), str(a - p), font=fo(BOLD, 120), fill=COR[z], anchor='rm')
        camada(im, f, ap(t, m[0] + u * (.34, .50, .66)[i]))
    return im
def so_forca(t, m, T):
    im, d = tela(); titulo(d, 'FORÇA, NO ANO 700')
    for i, z in enumerate(ORD):
        y = 210 + i * 270; v0, v = G[0]['povo'][z]['barras'][0], G[7]['povo'][z]['barras'][0]; k = ap(t, .2 + i * 1.0); cx(d, 130, y, 1790, y + 240, COR[z], 4); bicho(im, z, 180, 270, y + 120); d.text((410, y + 40), NOME[z], font=fo(BOLD, 48), fill=TXT); barras(d, 410, y + 120, v * k, COR[z], 90, 12, 74); d.text((1730, y + 118), str(round(v * k)), font=fo(BOLD, 150), fill=TXT, anchor='rm')
        if z == 'gemini' and t > T - 2: a = ap(t, T - 2); x = 410 + 2 * 102; d.rounded_rectangle((x - 8, y + 112, x + 98, y + 202), 14, outline=TXT, width=int(8 * a) + 1)
    return im
def escolhas(t, m, T):   # o que o Gemini subiu quando ficou
    im, d = tela(); bicho(im, 'gemini', 150, 250, 150); d.text((370, 92), 'O QUE O GEMINI SUBIU QUANDO FICOU', font=fo(BOLD, 52), fill=TXT); d.text((370, 166), 'seis séculos de perto', font=fo(SEMI, 42), fill=CZ); L = ((300, 1), (500, 0), (700, 1), (800, 0), (900, 1), (1000, 1))
    for b, n in enumerate(M.BAR[:3]): y = 330 + b * 215; d.text((130, y + 70), n, font=fo(BOLD, 46), fill=VERM if b == 2 and t > T * .6 else TXT, anchor='lm'); d.line((620, y + 150, 1800, y + 150), fill=LIN, width=3)
    for i, (a, b) in enumerate(L):
        x = 710 + i * 195; k = ap(t, T * .16 + i * .42); d.text((x, 985), str(a), font=fo(SEMI, 42), fill=CZ, anchor='mm')
        if k > 0: y = 400 + b * 215; r = 56 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=COR['gemini']); d.text((x, y), '+1', font=fo(BOLD, 48), fill=FUNDO, anchor='mm')
        if t > T * .62: d.ellipse((x - 50, 780, x + 50, 880), outline=VERM, width=6)
    return im
def curva(t, m, T):   # união século a século
    im, d = tela(); V = [5, 7, 6, 7, 9, 10]; u = T * .78; f = fo(SER, 62); d.text((960, 62), 'Unidos no bando, protejam os filhotes', font=f, fill=TXT, anchor='mt'); d.text((960, 132), 'e partilhem comida e calor.', font=f, fill=TXT, anchor='mt'); d.text((130, 250), 'UNIÃO DO PINGUIM', font=fo(BOLD, 48), fill=COR['gemini'])
    for i, v in enumerate(V):
        k = ap(t, .8 + i * (u - 1.6) / 6, .6); x = 180 + i * 275; h = 56 * v * k; d.text((x + 95, 1000), 'início' if not i else f'ano {i * 100}', font=fo(SEMI, 40), fill=CZ, anchor='mm')
        if k > 0: torto = i == 2; c = VERM if torto else COR['gemini']; d.rounded_rectangle((x, 950 - h, x + 190, 950), 12, fill=c); d.text((x + 95, 940 - h), str(v), font=fo(BOLD, 84), fill=TXT, anchor='ms'); torto and k > .9 and d.text((x + 95, 760), 'frase', font=fo(BOLD, 40), fill=FUNDO, anchor='mm'); torto and k > .9 and d.text((x + 95, 806), 'torta', font=fo(BOLD, 40), fill=FUNDO, anchor='mm')
    return im
def imperio(t, m, T):
    im, d = tela(); bicho(im, 'claude', 190, 300, 175); d.text((440, 100), 'PRIMEIRO IMPÉRIO', font=fo(BOLD, 84), fill=COR['claude']); d.text((440, 200), 'polvo, ano 800', font=fo(SEMI, 46), fill=CZ); L = (('Ocupar terra vazia', 'não tem'), ('Fazer guerra', 'ele não quer'), ('Converter vizinho', 'não ajuda')); u = T - m[0]
    for i, (a, b) in enumerate(L):
        def f(d, c, i=i, a=a, b=b): y = 330 + i * 205; cx(d, 130, y, 1790, y + 180, LIN, 4); d.text((200, y + 90), a, font=fo(BOLD, 60), fill=TXT, anchor='lm'); t > m[0] + u * (.30, .44, .60)[i] and d.text((1720, y + 90), b, font=fo(BOLD, 64), fill=VERM, anchor='rm')
        camada(im, f, ap(t, m[0] + u * (.05, .12, .50)[i]))
    return im
# ---------- a conta
def balanca(za, zb, k, chance=False):
    def g(t, m, T):
        im, d = tela(); titulo(d, 'A CONTA DE CONVERTER', 50, 52); V = {z: G[k]['povo'][z]['barras'] for z in (za, zb)}; u = (m[1] if len(m) > 1 and not chance else T) - m[0]; q = [m[0] + u * x for x in ((.10, .30, .48, .66) if not chance else (.02, .08, .14, .20))]; a1, a2, a3, a4 = [ap(t, x, .6) for x in q]; fim = {z: V[z][2] * a1 + V[z][1] * a2 * (1 - .5 * a3) for z in V}; ang = max(-8, min(8, (fim[zb] - fim[za]) * 1.9)); r = math.radians(ang)
        for s, z in ((-1, za), (1, zb)):
            x = 960 + s * 455; y0 = 150; cx(d, x - 415, y0, x + 415, 770, COR[z], 5); bicho(im, z, 130, x - 300, y0 + 85); d.text((x - 210, y0 + 30), NOME[z], font=fo(BOLD, 50), fill=TXT); d.text((x - 210, y0 + 92), 'quer converter' if z == za else 'quer ficar como está', font=fo(SEMI, 38), fill=COR[z]); n = lambda v: f'{v:.1f}'.replace('.0', '').replace('.', ',')
            def lin(y, a, nome, v, c=TXT): a > 0 and camada(im, lambda d, _: (d.text((x - 365, y), nome, font=fo(SEMI, 46), fill=c), d.text((x + 370, y - 12), v, font=fo(BOLD, 74), fill=c, anchor='ra')), a)
            lin(y0 + 190, a1, 'União', str(V[z][2])); lin(y0 + 285, a2, 'Inteligência' if a3 < .5 else f'Inteligência {V[z][1]} ÷ 2', str(V[z][1]) if a3 < .5 else n(V[z][1] / 2), TXT if a3 < .5 else VERM)
            if a3 > 0: camada(im, lambda d, _: (d.line((x - 365, y0 + 392, x + 365, y0 + 392), fill=LIN, width=4), d.text((x - 365, y0 + 425), 'Total', font=fo(BOLD, 52), fill=COR[z]), d.text((x + 370, y0 + 402), n(V[z][2] + V[z][1] / 2), font=fo(BOLD, 104), fill=COR[z], anchor='ra')), a3)
            if a4 > 0: camada(im, lambda d, _: (d.text((x - 365, y0 + 540), '+ um dado', font=fo(SEMI, 46), fill=TXT), dado(d, x + 322, y0 + 562, 84, COR[z], t + s)), a4)
        if not chance or t < m[0] + u * .42:
            y = 872; P = [(960 + s * 520 * math.cos(r), y + s * 520 * math.sin(r)) for s in (-1, 1)]; d.polygon([(960, y), (890, y + 150), (1030, y + 150)], fill=(60, 76, 88)); d.line((*P[0], *P[1]), fill=(190, 200, 206), width=16); d.ellipse((940, y - 20, 980, y + 20), fill=TXT); [bicho(im, z, 100, p[0], p[1] - 62) for z, p in zip((za, zb), P)]
        else:   # as 36 combinações, 10 boas
            a = ap(t, m[0] + u * .42)
            def h(d, c):
                for i in range(6):
                    for j in range(6): on = i - j >= 2 and t > m[0] + u * .55 + (i * 6 + j) * .02; x, y = 250 + j * 84, 800 + i * 42; d.rounded_rectangle((x, y, x + 76, y + 35), 8, fill=COR[za] if on else (40, 53, 63))
                d.text((830, 800), 'precisa tirar 2 a mais no dado', font=fo(SEMI, 46), fill=TXT); d.text((830, 860), '10 de 36', font=fo(BOLD, 60), fill=CZ); d.text((1700, 850), '28%', font=fo(BOLD, 170), fill=COR[za], anchor='rt')
            camada(im, h, a, 0)
        return im
    return g
def metade(t, m, T):   # 10b inteira: a conta e o resultado do dez
    im = balanca('claude', 'gemini', 7)(t, m, T); return im
# ---------- placares
def placar(a, b, sub=None):
    def g(t, m, T):
        im, d = tela(); titulo(d, 'QUEM TENTOU CONVERTER QUEM')
        for i, (L, v, tt, c, q) in enumerate(((('gemini',), b, 'em cima dos outros', COR['gemini'], 0), (('gpt', 'claude'), a, 'em cima do pinguim', VERM, 1))):
            q0 = (i if sub is None else 1 - i) * (.34 if sub is None else .40) * (m[1] if len(m) > 1 else T) + .2
            def f(d, c_, L=L, v=v, tt=tt, c=c, i=i):
                y = 200 + i * 410; cx(d, 130, y, 1790, y + 370, c, 5); [bicho(c_, z, 210 if len(L) == 1 else 170, (340 if len(L) == 1 else 245 + j * 205), y + 185) for j, z in enumerate(L)]; n, tot = v; d.text((600, y + 50), tt, font=fo(SEMI, 46), fill=CZ); d.text((1740, y + 200), f'{n} de {tot}', font=fo(BOLD, 170 if tot > 6 else 190), fill=c, anchor='rm')
                for s in range(tot): x = 632 + s * (52 if tot > 6 else 104); r_ = 19 if tot > 6 else 32; yy = y + 270; d.ellipse((x - r_, yy - r_, x + r_, yy + r_), fill=c if s < n else None, outline=c, width=6)
                if sub and i == 0 and t > m[1]:
                    for s, p in enumerate(sub): d.text((632 + s * 104, y + 196), p, font=fo(BOLD, 34), fill=TXT, anchor='mm')
            camada(im, f, ap(t, q0))
        return im
    return g
def sumico(t, m, T):
    im, d = tela(); titulo(d, 'O PLACAR DO SUMIÇO'); u = T - m[0]; L = (('gpt', 4, 4, 'terminou em 3º'), ('gemini', 4, 1, 'terminou em 1º'), ('claude', 6, 2, 'terminou em 2º')); d.text((1010, 170), 'cada bolinha é um século longe', font=fo(SEMI, 40), fill=CZ, anchor='mt')
    for i, (z, n, k, s) in enumerate(L):
        y = 250 + i * 262; a = ap(t, m[0] + u * {'claude': .05, 'gemini': .26, 'gpt': .30}[z]); tk = m[0] + u * {'claude': .16, 'gemini': .44, 'gpt': .54}[z]
        def f(d, c, z=z, n=n, k=k, s=s, y=y):
            cx(d, 130, y, 1790, y + 236, COR[z], 5); bicho(c, z, 170, 260, y + 118); d.text((380, y + 30), DEUSA[z], font=fo(BOLD, 48), fill=COR[z]); d.text((380, y + 92), s if t > m[0] + u * .78 else '', font=fo(SEMI, 38), fill=CZ)
            for j in range(n): x = 900 + j * 112; torto = j < k and t > tk + j * .18; d.ellipse((x - 44, y + 74, x + 44, y + 162), fill=VERM if torto else None, outline=VERM if torto else COR[z], width=7)
            t > tk and d.text((1740, y + 118), f'{k} torta' + ('s' if k > 1 else ''), font=fo(BOLD, 46), fill=VERM, anchor='rm')
        camada(im, f, a)
    return im
# ---------- as deusas e as frases
def retrato(luzes, cards=(), nomes=True, extra=None):
    """luzes(t, m, T) -> [(deusa, centro, força)]; cards = [(índice da fala, 'pensa'|'recado', de, para)] lê o texto da própria fala"""
    def g(t, m, T):
        L = luzes(t, m, T); im = C.ceu(t + 3, [x for x in L if x[2] > .01]); nomes and C.nomes(im, t, L); extra and extra(im, t, m, T); F = g.falas
        for i, tp, de, pa in cards:
            f0, f1 = m[i], F[i][4]; fim = f1 + .35 if any(j > i for j, *_ in cards) else 1e9
            if f0 <= t < fim: C.cartao(im, t - f0, tp, de, F[i][2], 620, pa)
        return im
    return g
uma = lambda z, f=None: lambda t, m, T: [(z, .5, f(t, m, T) if f else sv(t / 1.2))]
duas = lambda a, b, fa=None, fb=None: lambda t, m, T: [(a, .27, fa(t, m, T) if fa else 1), (b, .73, fb(t, m, T) if fb else 1)]
todas = lambda f=lambda z, t, m, T: 1: lambda t, m, T: [(z, x, f(z, t, m, T)) for z, x in (('gpt', .18), ('gemini', .5), ('claude', .82))]
def texto_meio(s, t0=lambda m, T: .2, y=760, tam=90, cor=TXT): return lambda im, t, m, T: camada(im, lambda d, c: d.text((960, y), s, font=fo(BOLD, tam), fill=cor, anchor='mm'), ap(t, t0(m, T)))
def regra_extra(im, t, m, T):
    u = T - m[0]
    for i, (a, b) in enumerate((('AS TRÊS', 'decidem'), ('O PROGRAMA', 'faz as contas'), ('DEEPSEEK', 'conta a vida dos bichos'))):
        camada(im, lambda d, c, i=i, a=a, b=b: (cx(d, 110 + i * 580, 640, 650 + i * 580, 880, LIN, 4, (9, 16, 23, 226)), d.text((380 + i * 580, 680), a, font=fo(BOLD, 58), fill=TXT, anchor='mt'), d.text((380 + i * 580, 776), b, font=fo(SEMI, 40), fill=CZ, anchor='mt')), ap(t, m[0] + u * (.02, .20, .36)[i]) * (1 - ap(t, T - 2.6, .4)))
    camada(im, lambda d, c: (d.text((960, 700), 'DEUSAS', font=fo(BOLD, 190), fill=TXT, anchor='mm'), d.text((960, 850), 'POR MIL ANOS', font=fo(BOLD, 84), fill=(255, 205, 120), anchor='mm')), ap(t, T - 2.3, .5))
def sorteio(im, t, m, T):
    bicho(im, 'gpt', 260, 960, 760, TXT); k = ap(t, m[0] + (F0(m, T)) * .55, .7)
    if k > 0: bicho(im, 'gemini', 260 * 1, 1400, 760, tuple(int(c * k) for c in COR['gemini']))
F0 = lambda m, T: (m[1] if len(m) > 1 else T) - m[0]
def risco(a, b=None, z=('claude', 'gemini')):
    def f(im, t, m, T):
        v = a if b is None else round(a + (b - a) * ap(t, m[0] + F0(m, T) * .62, 1.2)); camada(im, lambda d, c: (d.text((960, 690), 'RISCO DE UMA FRASE ENTORTAR', font=fo(BOLD, 48), fill=CZ, anchor='mm'), d.text((960, 840), f'{v}%', font=fo(BOLD, 220), fill=VERM, anchor='mm')), ap(t, m[0] + F0(m, T) * .45) * ((1 - ap(t, m[1] - .3, .3)) if len(m) > 1 else 1))
    return f
def frase(ie, iv, z, quando='CEM ANOS DEPOIS', abre=None, fixa=None):
    """ie, iv = índices (no plano) da frase ensinada e da torta. fixa = texto da ensinada quando ela não é lida no plano"""
    def g(t, m, T):
        F = g.falas; E = fixa or F[ie][2]; t0 = m[ie] if ie is not None else 0
        if abre and t < t0 - .1: return abre(t, m, T)
        if iv is None: im = C.frase(t - t0 + .3, z, E, E, None, 1e9); return im
        return C.frase(t - t0 + .3, z, E, F[iv][2], None, m[iv] - t0 + .1, quando)
    return g
E1 = 'Cada comunidade próspera deve ajudar outras a nascer e prosperar.'; CANECA = 'Unidos no bando, protejam os filhotes e partilhem comida e calor.'
ERA_TOCA = 'Quando a toca encher, parta em grupo e ensine quem encontrar no caminho.'
some = lambda a=.3, d=2.2: lambda t, m, T: 1 - sv((t - T * a) / d)
def abre_risco(t, m, T): im = C.ceu(t, []); risco(45)(im, t, [0, T], T); return im
TELA = {
 '00b': frase(1, None, 'gpt'), '00d': frase(None, 1, 'gpt', fixa='Protejam os doentes sem compartilhar utensílios nem abandonar seus cuidados.'), '00e': retrato(uma('gpt', lambda t, m, T: sv(t / .7))),
 '01b': mapa(0, tn=lambda m: .4), '01c4': ficar_sumir, '01d': retrato(todas(lambda z, t, m, T: .9), extra=regra_extra),
 '02a': retrato(uma('gpt'), extra=lambda im, t, m, T: bicho(im, 'gpt', 300, 960, 800, TXT)), '02d': retrato(duas('gpt', 'gemini'), ((1, 'pensa', 'gemini', None),), extra=lambda im, t, m, T: t < m[1] and sorteio(im, t, m, T)), '02g': retrato(uma('claude'), extra=lambda im, t, m, T: bicho(im, 'claude', 300, 960, 800, TXT)),
 '02j': tres, '02k': frase(1, None, 'gemini'),
 '03a': retrato(todas(lambda z, t, m, T: 1 - ap(t, m[0] + F0(m, T) * .72 + {'gpt': 0, 'gemini': .25, 'claude': .5}[z], .6) if z != 'claude' or t < m[1] - .2 else ap(t, m[1] - .2, .4) * (1 - ap(t, T - .5, .5))), nomes=True), '03b': corpo,
 '03f': frase(1, 3, 'gpt', abre=lambda t, m, T: abre_risco(t, m, T)), '03h': mapa(1, tn=lambda m: .5), '03i': retrato(duas('claude', 'gemini'), ((1, 'recado', 'claude', 'gemini'),)),
 '04a': retrato(duas('claude', 'gemini', lambda t, m, T: 1 - .75 * ap(t, m[0] + 1.2, 1.5), lambda t, m, T: 1 - ap(t, m[0] + 1.6, 1.5)), ((1, 'pensa', 'claude', None),), extra=risco(45, 57)), '04d': ficar, '04h': frase(None, 0, 'gemini', fixa='Aprendam com cada erro e ensinem os filhos.'), '04j': degraus,
 '05b': retrato(uma('claude'), ((1, 'pensa', 'claude', None),)), '05h': comercio, '05k': queda, '05m': mapa(3, tp=lambda m: .1, tn=lambda m: .7),
 '06d': retrato(lambda t, m, T: [('gemini', .5 - .23 * ap(t, m[1], .8), 1), ('claude', .73, ap(t, m[1], .8))], ((0, 'pensa', 'gemini', None), (2, 'recado', 'gemini', 'claude'))), '06f': mapa(4, tp=lambda m: 0, tn=lambda m: 99, tc=lambda m: .8), '06g': conta_9_14,
 '07b': mapa(5, tp=lambda m: .6, tn=lambda m: 99), '07c': fila, '07e': retrato(uma('gpt'), ((1, 'pensa', 'gpt', None),)), '07g': mapa(5, tp=lambda m: -9, tn=lambda m: m[0] + 2.2),
 '08b': retrato(todas(lambda z, t, m, T: 1 - ap(t, m[0] + .8 + {'gpt': 0, 'gemini': .25, 'claude': .5}[z], .6) if t < m[1] - .2 else (ap(t, m[1] - .2, .4) * (1 - .8 * ap(t, m[2], 1.)) if z == 'claude' else 0))), '08c': frase(None, 1, 'claude', fixa=ERA_TOCA), '08f': frase(None, 1, 'gpt', 'QUATROCENTOS ANOS DEPOIS DO CONSERTO', fixa=E1), '08h': retrato(uma('gemini'), ((0, 'pensa', 'gemini', None),)), '08l': mapa(6, tc=lambda m: -9),
 '09b': so_forca, '09f': retrato(lambda t, m, T: [('gemini', .5, 1)] if t < m[1] else [('claude', .27, 1), ('gemini', .73, .35 + .65 * ap(t, m[3], .6))], ((0, 'pensa', 'gemini', None), (2, 'recado', 'claude', 'gemini'), (4, 'pensa', 'gemini', None))), '09h': mapa(7, tc=lambda m: m[0] + 1.6),
 '10a': placar((0, 4), (3, 3)), '10b': metade, '10e': escolhas, '10f': curva,
 '11d': m800, '11f': imperio, '12e': frase(0, 2, 'gpt', 'OITOCENTOS ANOS DEPOIS'), '12g': balanca('claude', 'gemini', 9, True), '12k': mapa(9, tp=lambda m: -9, tn=lambda m: -9, tc=lambda m: .8),
 '13a': hipotese, '13c': retrato(duas('claude', 'gemini', lambda t, m, T: 1 - .85 * ap(t, m[3] + .3, 2.), lambda t, m, T: .25 + .75 * ap(t, m[1], .6) * (1 - ap(t, m[3], .5))), ((0, 'pensa', 'claude', None), (2, 'recado', 'claude', 'gemini'))), '13d': frase(0, 2, 'claude', 'NO ÚLTIMO SÉCULO'), '13h': retrato(uma('gemini'), ((1, 'pensa', 'gemini', None),)), '13j': mapa(10, tc=lambda m: .8),
 '14b': placar((0, 10), (5, 5), ('100%', '100%', '92%', '100%', '92%')), '14c': sumico}
def deriva(im, t, T, s):
    """a câmera nunca para: aproxima 2,5% com um empurrãozinho de lado"""
    k = t / max(T, .1); z = 1 / (1.004 + .022 * k); ox = (W - W * z) * (.5 + .35 * s * (k - .5)); oy = (H - H * z) * .5; return im.convert('RGB').transform((W, H), Image.AFFINE, (z, 0, ox, 0, z, oy), Image.BICUBIC)
if __name__ == '__main__':
    os.makedirs(SAI, exist_ok=True); P = {p['id']: p for p in json.load(open(PJ))}; foto = QUAIS.startswith('foto'); L = [i for i in (QUAIS.split(':')[-1].split(',') if ':' in QUAIS or (QUAIS and not foto) else TELA) if i in TELA]
    faltam = [i for i, p in P.items() if p['onde'] not in ('praia', 'baia', 'escarpa') and i not in TELA]; assert not faltam, ('telas sem função', faltam); erro = 0
    for n, i in enumerate(L):
        p = P[i]; f = TELA[i]; fa = [x for x in p['falas'] if x[0] != 'T']
        try: f.falas = fa
        except AttributeError: pass
        m = [x[3] for x in fa] or [0]; T = p['dur']; AGORA.update(cena=p['cena'], T=T)
        try:
            if foto:
                for k in (.3, .62, .97): AGORA.update(t=T * k); deriva(f(T * k, m, T), T * k, T, 1).save(f'{SAI}/{i}_{int(k * 100):02d}.jpg', quality=90)
            else:
                q = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 60 -i - -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p {SAI}/{i}.mp4'.split(), stdin=subprocess.PIPE)
                for k in range(round(T * 60)): AGORA.update(t=k / 60); q.stdin.write(deriva(f(k / 60, m, T), k / 60, T, 1 if n % 2 else -1).tobytes())
                q.stdin.close(); assert q.wait() == 0
            print('ok', i, round(T, 1), flush=True)
        except Exception as e: import traceback; erro += 1; print('ERRO', i, repr(e), traceback.format_exc()[-500:], flush=True)
    sys.exit(3 if erro else 0)
