"""prova da onda sem Blender: vista de cima em varios instantes e kimografo (uma linha de praia contra o tempo).
uso: python3 prova_onda.py <saida.jpg> [resolucao em m] [renda.npy]"""
import sys, os, time
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import onda as O, espuma_tex as E


def junta(s, l, t, P, lado):
    """cor vista de cima (so para conferir o desenho): areia, molhado, agua, espuma. Mesma conta que o material do Blender faz."""
    i = O.onda_nova(t, 1.5); z = O.fundo(s); eta, Dm, qm, _ = O.mar_perto(s, l, t); esc, esp = O.molhado(s, l, t); n = len(P)
    def le(q, k): u = np.floor(q / lado * n).astype(int) % n; v = (np.floor(l / lado * n).astype(int) + k * 397) % n; return P[v, u]
    cor = np.array([.36, .33, .31]) * np.ones(s.shape + (3,)); cor *= (1 - .55 * esc)[..., None]; cor += (esp * .10)[..., None] * np.array([.7, .85, 1.]); h = eta - z; Mb = np.zeros(s.shape); hh = np.full(s.shape, -1., np.float32); mist = O.sobe(-.9, .2, s)
    for k in (i - 2, i - 1, i):
        o = O.Onda(k, s, l, t); D, q, preso = o.espuma(); cobre = (o.dist > 0) & (o.tp > -1.2); ca, cb, w = o.fases(q); x = (1 - w) * le(ca, k) + w * le(cb, k + 1); M = np.clip((x - O.limiar(D, w)) / .03 + .5, 0, 1) * (D > 0)
        Mb = np.where(cobre, M, np.where(preso, np.maximum(Mb, M), Mb)); hh = np.where(cobre & (o.tp > 0), o.lamina(), hh)
    Mm = np.clip((le(qm, 3) - (1 - Dm)) / .03 + .5, 0, 1) * (Dm > 0); agua = np.maximum(hh, h); cor = np.where((agua > 0)[..., None], np.array([.16, .22, .26]) * (1 - .35 * np.exp(-np.maximum(agua, 0) / .03))[..., None], cor); M = (1 - mist) * Mm + mist * Mb
    return cor * (1 - M)[..., None] + np.array([.95, .96, .97]) * M[..., None]


if __name__ == '__main__':
    dx = float(sys.argv[2]) if len(sys.argv) > 2 else .02; t0 = time.time(); lado = 2.4; P = np.load(sys.argv[3]) if len(sys.argv) > 3 else E.renda(1024, lado); print('renda', round(time.time() - t0, 1), 's')
    S, L = np.meshgrid(np.arange(-5.5, 5.2, dx), np.arange(0, 3.4, dx)); S = S.astype(np.float32); L = L.astype(np.float32); Q = []
    for t in (-.6, .4, 1.0, 1.7, 2.5, 3.4, 4.3, 5.2, 6.1, 7.0, 7.9, 8.8): Q.append((t, junta(S, L, t, P, lado)))
    print('12 quadros', round(time.time() - t0, 1), 's', S.size, 'pontos'); h, w = S.shape; F = Image.new('RGB', (2 * w + 8, 6 * (h + 14))); d = ImageDraw.Draw(F)
    for k, (t, c) in enumerate(Q): x, y = k % 2 * (w + 8), k // 2 * (h + 14); F.paste(Image.fromarray((np.clip(c, 0, 1) ** .8 * 255).astype(np.uint8)), (x, y + 13)); d.text((x + 2, y + 1), f't = {t:.1f} s', fill=(255, 230, 60))
    F.save(sys.argv[1], quality=88); tt = np.arange(-1, 15, .04); s = np.arange(-7, 5.4, .02); K = np.stack([junta(s[None, :].astype(np.float32), np.full((1, len(s)), 2., np.float32), t, P, lado)[0] for t in tt]); Image.fromarray((np.clip(K, 0, 1) ** .8 * 255).astype(np.uint8)).resize((len(s) * 1, len(tt) * 2)).save(sys.argv[1].replace('.jpg', '_kimo.jpg'), quality=88); print('fim', round(time.time() - t0, 1), 's')
