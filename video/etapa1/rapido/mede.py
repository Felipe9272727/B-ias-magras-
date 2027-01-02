"""mede.py <pasta> [outra pasta com r1 e r2] [x,y da janela dentro dela]: compara cada prova com a referência (média de r1 e r2, sem limpeza de ruído). Tudo na escala de 0 a 255 da imagem final.
erro  = desvio médio já descontado o ruído que sobra na referência          pior = o mesmo no pior quadrado de 32 pontos (e onde)          p99 = no quadrado que só 1% passa
ssim / ssim1 = semelhança média e a do 1% pior dos quadrados                 detalhe = quanto do desenho fino da referência sobrou (1,00 = tudo; menor = borrou)          luz = diferença média de brilho
pisca = diferença entre duas sementes da mesma receita (aNN e bNN), ponto a ponto; mancha = a mesma depois de borrar 3 pontos, que é o que o olho vê piscar"""
import glob, json, os, sys
import numpy as np
from PIL import Image
LUM = np.array((.2126, .7152, .0722), np.float32)
def le(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def borra(a, s):
    r = int(np.ceil(3 * s)); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum()
    for e in (0, 1):
        p = np.pad(a, [(r, r) if i == e else (0, 0) for i in range(a.ndim)], mode='reflect'); n = a.shape[e]; a = sum(w * np.take(p, np.arange(j, j + n), axis=e) for j, w in enumerate(k))
    return a
def casas(a, n=32): h, l = (v // n * n for v in a.shape[:2]); return a[:h, :l].reshape(h // n, n, l // n, n, -1).mean((1, 3, 4))
def ssim(x, y):
    mx, my = borra(x, 1.5), borra(y, 1.5); xx, yy, xy = borra(x * x, 1.5) - mx * mx, borra(y * y, 1.5) - my * my, borra(x * y, 1.5) - mx * my; c1, c2 = 6.5025, 58.5225; return (2 * mx * my + c1) * (2 * xy + c2) / ((mx * mx + my * my + c1) * (xx + yy + c2))
def mede(pasta, refs=None, mostra=True, janela=None):
    """janela: (x, y) de onde o recorte destas provas começa dentro do recorte da referência"""
    refs = refs or pasta; R = []; T = {(d['nome'], d['quadro']): d for d in json.load(open(pasta + '/tempos.json'))} if os.path.exists(pasta + '/tempos.json') else {}
    for q in sorted({f[-9:-4] for f in glob.glob(pasta + '/*_0????.png')}):
        rs = [f'{refs}/r{k}_{q}.png' for k in (1, 2) if os.path.exists(f'{refs}/r{k}_{q}.png')]
        if not rs: continue
        r1, r2 = le(rs[0]), le(rs[-1])
        if janela: k = le(next(iter(glob.glob(f'{pasta}/*_{q}.png')))).shape; r1, r2 = (r[janela[1]:janela[1] + k[0], janela[0]:janela[0] + k[1]] for r in (r1, r2))
        ref = (r1 + r2) / 2; var = (r1 - r2) ** 2 / 4; l1, l2, lr = r1 @ LUM, r2 @ LUM, ref @ LUM; f1, f2 = l1 - borra(l1, 1.5), l2 - borra(l2, 1.5); energia = float((f1 * f2).sum()) if len(rs) > 1 else float((f1 * f1).sum()); V = casas(var); im = {}
        for p in sorted(glob.glob(f'{pasta}/*_{q}.png')):
            n = os.path.basename(p)[:-10]
            if n in ('r1', 'r2'): continue
            a = im[n] = le(p); e2 = (a - ref) ** 2; c = np.sqrt(np.maximum(casas(e2) - V, 0)); la = a @ LUM; s = ssim(la, lr); cs = casas(s[..., None]); fa = la - borra(la, 1.5); j = np.unravel_index(c.argmax(), c.shape); t = T.get((n, int(q)), {})
            R.append(dict(nome=n, quadro=int(q), raios=t.get('raios'), amostras=(t.get('contagem') or [None])[0], erro=float(np.sqrt(max(e2.mean() - var.mean(), 0))), pior=float(c.max()), onde=(int(j[1]) * 32, int(j[0]) * 32), p99=float(np.percentile(c, 99)), ssim=float(s.mean()), ssim1=float(np.percentile(cs, 1)), detalhe=float((fa * (f1 + f2) / 2).sum() / energia), luz=float((la - lr).mean()), muda=t.get('muda')))
        for n in im:
            if n[0] == 'a' and 'b' + n[1:] in im:
                d = im[n] - im['b' + n[1:]]; g = borra(d, 3.); [x.update(pisca=float(np.sqrt((d ** 2).mean() / 2)), mancha=float(np.sqrt((g ** 2).mean() / 2)), mancha_pior=float(np.sqrt(casas(g ** 2).max() / 2))) for x in R if x['quadro'] == int(q) and x['nome'] in (n, 'b' + n[1:])]
        if mostra: print('quadro', q, 'ruído que sobra na referência %.2f' % np.sqrt(var.mean()))
    f = lambda v, k: '-' if v is None else k % v
    if mostra:
        print('%-10s %6s %7s %8s %6s %6s %11s %6s %6s %6s %7s %6s %6s %6s %6s' % ('prova', 'quadro', 'raios s', 'amostras', 'erro', 'pior', 'onde', 'p99', 'ssim', 'ssim1', 'detalhe', 'luz', 'pisca', 'mancha', 'm.pior'))
        for x in R: print('%-10s %6d %7s %8s %6.2f %6.2f %11s %6.2f %6.4f %6.4f %7.3f %6.2f %6s %6s %6s  %s' % (x['nome'], x['quadro'], f(x['raios'], '%.1f'), f(x['amostras'], '%.3g'), x['erro'], x['pior'], '%d,%d' % x['onde'], x['p99'], x['ssim'], x['ssim1'], x['detalhe'], x['luz'], f(x.get('pisca'), '%.2f'), f(x.get('mancha'), '%.3f'), f(x.get('mancha_pior'), '%.2f'), ' '.join('%s=%s' % k for k in (x['muda'] or {}).items())))
    return R
if __name__ == '__main__': json.dump(mede(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, janela=tuple(int(v) for v in sys.argv[3].split(',')) if len(sys.argv) > 3 else None), open(sys.argv[1] + '/medidas.json', 'w'), indent=0)
