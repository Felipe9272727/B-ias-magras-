"""cor_final.py: a correção de cor única do filme, aplicada depois do render (ffmpeg lut3d). Tira o excesso de magenta só dos tons médios pouco coloridos (a areia).
Não mexe no céu (azul), na pinça (clara), no casco (colorido) nem no brilho de nenhum ponto.
    python3 cor_final.py <força 0 a 1> <saida.cube>        depois: ffmpeg -i filme.mp4 -vf lut3d=saida.cube ..."""
import sys
import numpy as np
LUM = np.array((.2126, .7152, .0722))
def _sobe(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


def corrige(c, forca):
    """c: cores de 0 a 1, como estão no vídeo (última dimensão = vermelho, verde, azul)"""
    c = np.asarray(c, float); alto, baixo = c.max(-1), c.min(-1); y = c @ LUM; viva = (alto - baixo) / np.maximum(alto, 1e-4)
    m = np.maximum((c[..., 0] + c[..., 2]) / 2 - c[..., 1], 0)                                            # quanto sobra de magenta
    w = forca * m * _sobe(y, .06, .22) * (1 - _sobe(y, .66, .84)) * (1 - _sobe(viva, .17, .30)); d = np.stack([-.55 * w, .62 * w, -.95 * w], -1); d -= (d @ LUM)[..., None]
    return np.clip(c + d, 0, 1)


if __name__ == '__main__':
    n = 65; g = np.linspace(0, 1, n); B, G, R = np.meshgrid(g, g, g, indexing='ij'); C = corrige(np.stack([R, G, B], -1).reshape(-1, 3), float(sys.argv[1]))
    open(sys.argv[2], 'w').write(f'TITLE "cor final, forca {sys.argv[1]}"\nLUT_3D_SIZE {n}\n' + '\n'.join('%.6f %.6f %.6f' % tuple(v) for v in C) + '\n')
