"""recorte.py: o que o corpo tem de tirar da malha dele para o rosto entrar. Só numpy; serve para qualquer malha, no referencial do contrato (m, pose do escaneamento).
    fora = apaga(P)      P (n,3) = meio de cada face, em metros no contrato; devolve True onde a face sai
O rosto novo passa 0,6 mm por cima da beira do corte, então não precisa costurar."""
import numpy as np
U = .02782608695652174; MEIO = .017
T = np.array([[0.02781905362347347, 0.0005982701989194766, 0.0001828758466881555, 0.00013673104012909004], [-0.0004589023749364054, 0.025043474345390143, -0.012120433846771859, 0.017947826086956522], [-0.0004251816276543316, 0.012114354328348663, 0.025047010901555394, -0.01182608695652174]])
OLHO = {'E': ((.6254, -1.1804, 1.2062), (.929, -1.3118, 1.6038)), 'D': ((-.5801, -1.2084, 1.2173), (-.8509, -1.357, 1.6381))}

def no_arquivo(P): return (np.asarray(P, float) - T[:, 3]) @ np.linalg.inv(T[:, :3]).T
def no_contrato(q): return np.asarray(q, float) @ T[:, :3].T + T[:, 3]

def regiao(p, folga=0.):
    """rosto parado, na unidade do arquivo. folga > 0 cresce"""
    x = np.abs(p[:, 0] - MEIO); y, z = p[:, 1], p[:, 2]; f = folga
    topo = (z > 1.28) & (y < np.where(x < .17 + f, -.16 + f, -.72 + f)) & (x < 1.47 + f)
    xg = np.interp(z, [.10, .15, .40, .70, .95, 1.10, 1.28], [1.10, 1.16, 1.27, 1.37, 1.43, 1.45, 1.44]); zb = np.interp(x, [0, .06, .12, .22, .42, .50, .54, .60, 1.05, 1.2], [.022, .018, 0., -.04, -.06, -.02, .03, .020, .020, .10]); tras = np.interp(x, [.53, .65, .80, .95, 1.10, 1.24], [-.80, -.775, -.775, -.70, -.64, -.60]) + .040; coxa = (x > .50) & (z < .150 + f) & (y > tras + f)   # o que fica atrás do sulco é coxa da pinça: não é rosto
    return topo | ((z <= 1.28) & (x < xg + f) & (z > zb - f) & (y < np.where(z > 1.0 + f, -.72, -.25) + f) & ~coxa)   # atrás do primeiro dente a dobra do flanco fica com o corpo

def haste(p, raio=.135):
    """as duas hastes dos olhos: cápsulas"""
    r = np.zeros(len(p), bool)
    for a, b in OLHO.values(): a, b = np.array(a), np.array(b); t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1.25); r |= np.linalg.norm(p - a - t[:, None] * (b - a), axis=1) < raio
    return r

FOLGA = dict(perto=-.022, medio=-.035, multidao=-.075)      # quanto o corpo fica por baixo do rosto; malha rala pede mais
def apaga(P, folga=-.022): p = no_arquivo(P); return regiao(p, folga) | haste(p)
