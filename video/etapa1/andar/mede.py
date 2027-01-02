"""Mede um .npz do andar: escorregão, apoio, marcha, balanço, ponta no chão, peça que atravessa peça, parado de verdade.
    python3 mede.py <andar.npz> <esqueleto.json> <pasta do chao.py> <saida sem extensão>   -> imprime e grava <saida>.jpg com as curvas"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import passos
from passos import PATAS, PARTES

RAIO = dict(coxa=.0040, mero=.0036, carpo=.0032, propodo=.0028, dactilo=.0012, base=.0045, palma=.0080, dedo=.0030)     # meia espessura de lado, que é o que conta entre vizinhas


def janelas(b):
    """trechos seguidos de verdadeiro: lista de (início, fim exclusivo)"""
    d = np.flatnonzero(np.diff(np.r_[0, b.astype(int), 0]))
    return list(zip(d[::2], d[1::2]))


def seg_seg(a, b, c, d):
    """distância entre os segmentos ab e cd, quadro a quadro (N x 3 cada)"""
    u, v, w = b - a, d - c, a - c
    A, B, C, D, E = (u * u).sum(1) + 1e-12, (u * v).sum(1), (v * v).sum(1) + 1e-12, (u * w).sum(1), (v * w).sum(1)
    den = np.maximum(A * C - B * B, 1e-14)
    s = np.clip((B * E - C * D) / den, 0, 1)
    t = np.clip((B * s + E) / C, 0, 1)
    s = np.clip((B * t - D) / A, 0, 1)
    return np.linalg.norm(w + s[:, None] * u - t[:, None] * v, axis=1)


def ossos(z, esq):
    """{peça: (começo N x 3, fim N x 3, raio)} no mundo"""
    nomes, M, r = [str(n) for n in z['pecas']], z['mundo'].astype(float), {}
    def leva(n, p):
        W = M[:, nomes.index(n)]
        return W[:, :3, :3] @ (np.asarray(p, float) - np.asarray(esq.p[n]['pivo'], float)) + W[:, :3, 3]
    for p in PATAS:
        c = [f'pata_{p}_{q}' for q in PARTES]
        for a, b in zip(c, c[1:] + [None]):
            r[a] = (leva(a, esq.p[a]['pivo']), leva(a, esq.p[b]['pivo'] if b else esq.p[a]['ponta']), RAIO[a.split('_')[-1]])
    for l in 'ED':
        c = [f'pinca_{l}_{q}' for q in ('base', 'mero', 'carpo', 'palma', 'dedo')]
        for a, b in zip(c[:3], c[1:4]):
            r[a] = (leva(a, esq.p[a]['pivo']), leva(a, esq.p[b]['pivo']), dict(base=.0045, mero=.0055, carpo=.0070)[a.split('_')[-1]])
        pg = passos.pega(esq, l)
        pt = np.array(esq.p[c[4]]['ponta'], float)
        r[c[3]] = (leva(c[3], esq.p[c[3]]['pivo']), leva(c[3], 2 * pg - pt), .0080)
        r[c[4]] = (leva(c[4], esq.p[c[4]]['pivo']), leva(c[4], pt), .0030)
    return r


def mede(arq, esq, chao, saida=None):
    z = np.load(arq, allow_pickle=False)
    qps, P, ap, C, inf = float(z['qps']), z['ponta'].astype(float), z['apoio'], z['corpo'].astype(float), json.loads(str(z['info']))
    n, t, L = len(P), np.arange(len(P)) / qps, esq.L
    R = {}
    # ---- pata apoiada não sai do lugar
    desl, t_ap, t_ar, passo_ = [], [], [], []
    for i in range(8):
        J = janelas(ap[:, i])
        for a, b in J:
            if b - a > 2:
                q = P[a + 1:b, i, :2]
                e = 1000 * np.linalg.norm(q - np.median(q, 0), axis=1)
                desl.append((float(e.max()), PATAS[i], round((a + 1 + int(e.argmax())) / qps, 3)))
            if a > 0 and b < n:
                t_ap.append((b - a) / qps)
        for (a, b), (c, d) in zip(J, J[1:]):
            if 1 < c - b < .45 * qps:
                t_ar.append((c - b) / qps)
                passo_.append(1000 * np.linalg.norm(P[c, i, :2] - P[b - 1, i, :2]))
    R['escorregao_mm_pior (pata, hora)'], R['escorregao_mm_media'] = max(desl), round(float(np.mean([d[0] for d in desl])), 4)
    v = np.linalg.norm(np.gradient(C[:, :2], axis=0), axis=1) * qps / L
    anda = passos.np.convolve(v, np.ones(7) / 7, 'same') > .15
    f = lambda x: 'sem dado' if len(x) == 0 else '%.2f (%.2f a %.2f)' % (np.mean(x), min(x), max(x))
    R['apoio_s'], R['no_ar_s'], R['salto_da_ponta_mm'] = f(t_ap), f(t_ar), f(passo_)
    if anda.sum() > 10:
        R['velocidade_L_por_s'] = 'media %.2f, de %.2f a %.2f' % (v[anda].mean(), np.percentile(v[anda], 3), np.percentile(v[anda], 97))
        R['patas_no_chao_andando'] = '%.2f (min %d)' % (ap[anda].sum(1).mean(), ap[anda].sum(1).min())
        R['3_ou_mais_no_chao_em_um_lado_% (real 75 a 79)'] = round(100 * float(np.mean([(ap[anda][:, :4].sum(1) >= 3).mean(), (ap[anda][:, 4:].sum(1) >= 3).mean()])))
        for j in inf['janelas']:
            R['marcha'] = 'ciclo %.2f s, passada %.2f L, no ar %.0f%%' % (1 / j['f'], j['lam'] / L, 100 * j['no_ar'])
    # ---- corpo
    larg = int(.6 * qps) | 1
    if n > larg * 1.5:
        liso = np.stack([np.convolve(np.pad(c, larg // 2, 'edge'), np.ones(larg) / larg, 'valid') for c in C.T], 1)
        osc = (C - liso)[anda] if anda.sum() > 20 else (C - liso)
        R['balanco_mm_alto_a_baixo'] = round(1000 * float(np.percentile(osc[:, 2], 98) - np.percentile(osc[:, 2], 2)), 2)
        R['rola_arfa_gira_graus'] = [round(float(np.percentile(osc[:, k], 98) - np.percentile(osc[:, k], 2)), 1) for k in (3, 4, 5)]
    R['altura_mm'] = '%.1f a %.1f' % (1000 * C[:, 2].min(), 1000 * C[:, 2].max())
    # ---- ponta e chão
    g = np.stack([chao.altura(P[:, i, 0], P[:, i, 1]) for i in range(8)], 1)
    alt = 1000 * (P[:, :, 2] - g)
    R['ponta_apoiada_mm'] = '%.1f a %.1f (negativo = dentro da areia)' % (alt[ap].min(), alt[ap].max())
    voa = ~ap
    R['ponta_no_ar_mais_funda_mm'] = round(float(alt[voa].min()), 2) if voa.any() else 0
    # ---- peças
    O, ch = ossos(z, esq), []
    for a, (p0, p1, r) in O.items():
        if 'dactilo' in a or 'dedo' in a or 'palma' in a:
            continue
        for u in (.0, .5, 1.):
            q = p0 + (p1 - p0) * u
            ch.append((float((1000 * (q[:, 2] - r - chao.altura(q[:, 0], q[:, 1]))).min()), a))
    R['peca_mais_perto_do_chao_mm'] = ['%.1f %s' % c for c in sorted(ch)[:3]]
    nomes, bate = list(O), []
    grupo = lambda a: '_'.join(a.split('_')[:2])
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            if grupo(a) == grupo(b) or ('coxa' in a and 'coxa' in b) or ('base' in a + b and 'coxa' in a + b):
                continue
            d = 1000 * (seg_seg(*O[a][:2], *O[b][:2]) - O[a][2] - O[b][2])
            k = int(d.argmin())
            bate.append((round(float(d[k]), 1), a, b, round(k / qps, 2), round(100 * float((d < 0).mean()))))
    R['pecas_que_se_atravessam_(mm, a, b, hora, % do tempo)'] = [b for b in sorted(bate) if b[0] < 0][:12]
    # ---- parado
    dM = np.linalg.norm(np.diff(z['mundo'].astype(float)[:, :, :3, 3], axis=0), axis=2).max(1) * 1000
    dR = np.abs(np.diff(z['mundo'].astype(float)[:, :, :3, :3], axis=0)).max((1, 2, 3))
    q = (dM < .004) & (dR < .0004)
    R['parado_de_verdade_s'] = [(round(a / qps, 2), round(b / qps, 2)) for a, b in janelas(q) if b - a > .15 * qps]
    nomes_ = [str(x) for x in z['pecas']]
    Rr = z['mundo'].astype(float)[:, :, :3, :3]
    gq = np.degrees(np.arccos(np.clip((np.einsum('nkij,nkij->nk', Rr[1:], Rr[:-1]) - 1) / 2, -1, 1)))
    m = np.unravel_index(gq.argmax(), gq.shape)
    R['maior_giro_por_quadro_graus'] = '%.1f %s em %.3f s; 99%% dos quadros abaixo de %.1f' % (gq[m], nomes_[m[1]], m[0] / qps, np.percentile(gq.max(1), 99))
    # a pata é uma alavanca num plano só: quanto esse plano tomba e quanto o tornozelo sai dele
    tomba, sai = [], []
    for p in PATAS:
        an, jo, to, po = O[f'pata_{p}_mero'][0], O[f'pata_{p}_carpo'][0], O[f'pata_{p}_dactilo'][0], O[f'pata_{p}_dactilo'][1]
        nn = np.cross(jo - an, po - an)
        nn /= np.linalg.norm(nn, axis=1)[:, None]
        q, w = np.degrees(np.arcsin(np.abs(nn[:, 2]))), 1000 * np.abs(((to - an) * nn).sum(1))
        tomba.append((round(float(q.max()), 1), p, round(int(q.argmax()) / qps, 2)))
        sai.append((round(float(w.max()), 1), p, round(int(w.argmax()) / qps, 2)))
    R['plano_da_pata_tomba_graus'], R['tornozelo_fora_do_plano_mm'] = sorted(tomba)[::-1][:4], sorted(sai)[::-1][:3]
    R['pior_erro_junta_mm'] = {k: round(v['pior_mm'], 3) for k, v in {**inf['pata'], **inf['pinca']}.items()}
    faixa = json.loads(str(z['faixa'])) if 'faixa' in z.files else {}
    R['estica'] = {k: round(v['estica'], 2) for k, v in inf['pata'].items()}
    R['no_limite'] = {k: round(v['no_limite'], 2) for k, v in inf['pata'].items() if v['no_limite'] > 0}
    for k, x in R.items():
        print('%-44s' % k, x)
    for k, x in inf['pata'].items():
        print('pose', k, 'joelho %.0f mm acima da anca, fora do plano %.1f mm (andando: joelho e tornozelo %s), graus' % (x['joelho_mm'], x['fora_mm'], x['joelho_fora_mm']), x['graus'])
    for k, x in inf['pinca'].items():
        print('pinca', k, x)
    for o, d in inf['objetos'].items():                                      # os dedos fecham atravessados no rolo? (0 = certo)
        if d['solta'] < 90:
            k, c, W = int(d['solta'] * qps), O[f"pinca_{d['pinca']}_dedo"][1] - O[f"pinca_{d['pinca']}_palma"][1], z['mundo'].astype(float)[:, [str(x) for x in z['pecas']].index(o)]
            a, b = passos.unit(c[k]), passos.unit(W[k, :3, :3] @ np.array(d['bolas']).mean(0))
            print('trouxa: dedos e raio do rolo formam', round(float(np.degrees(np.arccos(min(1, abs(a @ b)))))), 'graus; vao entre os dedos %.1f mm' % (1000 * np.linalg.norm(c[k])))
    for e in inf['eventos']:
        print('evento', e)
    for k, x in faixa.items():
        print('faixa usada', k, x)
    # tabela como a 9.1 A do estudo: uma casa = 0,04 s
    passo_t = np.arange(0, min(t[-1], 2.4), .04)
    k = np.clip(np.round(passo_t * qps).astype(int), 0, n - 1)
    for i, p in enumerate(PATAS):
        print('apoio', p, ''.join('#' if x else '.' for x in ap[k, i]))
    if saida:
        curva(z, v, alt, t, saida + '.jpg', str(inf.get('plano')))
    return R


def curva(z, v, alt, t, arq, nome):
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    except OSError:
        f = ImageFont.load_default()
    W, H, T = 1500, 1120, max(t[-1], .1)
    im = Image.new('RGB', (W, H), (250, 250, 250))
    d = ImageDraw.Draw(im)
    X = lambda q: 130 + (W - 150) * q / T
    for s in np.arange(0, T + .01, .5 if T < 8 else 1):
        d.line([X(s), 0, X(s), H], fill=(225, 225, 225))
        d.text((X(s) + 2, H - 18), '%.1f' % s, fill=(90, 90, 90), font=f)
    for i, p in enumerate(PATAS):
        y = 30 + 26 * i
        d.text((8, y - 3), p + (' apoio' if i == 0 else ''), fill=(0, 0, 0), font=f)
        for a, b in janelas(z['apoio'][:, i]):
            d.rectangle([X(t[a]), y, X(t[min(b, len(t) - 1)]), y + 16], fill=(60, 60, 60))
    C = z['corpo']
    faixas = [('velocidade L/s', v, 0, None), ('altura mm', 1000 * C[:, 2], None, None), ('rola graus', C[:, 3], None, None), ('arfa graus', C[:, 4], None, None), ('gira graus', C[:, 5], None, None)]
    for j, (n, y, lo, hi) in enumerate(faixas):
        lo, hi = y.min() if lo is None else lo, y.max() if hi is None else hi
        hi = max(hi, lo + 1e-3)
        b = 400 + 142 * j
        d.text((8, b - 120), n, fill=(0, 0, 0), font=f)
        d.text((8, b - 100), '%.2f' % hi, fill=(120, 60, 0), font=f)
        d.text((8, b - 20), '%.2f' % lo, fill=(120, 60, 0), font=f)
        d.line([(X(a), b - 120 * (c - lo) / (hi - lo)) for a, c in zip(t, y)], fill=(190, 60, 20), width=2)
    d.text((130, 4), nome, fill=(0, 0, 0), font=f)
    im.save(arq, quality=88)


if __name__ == '__main__':
    arq, esq, chao_dir, saida = sys.argv[1:5]
    sys.path.insert(0, chao_dir)
    import chao
    chao.usa(json.loads(str(np.load(arq)['info']))['chao'] or 'plano')
    mede(arq, passos.Esqueleto(esq), chao, saida)
