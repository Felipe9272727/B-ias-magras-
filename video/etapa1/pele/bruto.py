"""Ponte enquanto o corpo não vem em peças: abre o corpo_base_v0 (uma malha só, em metros e no eixo do contrato) e diz por posição o que é pinça, pata, dorso, ponta e palma."""
import bpy, os, json
import numpy as np
PH = os.environ.get('PH', '/tmp'); AQUI = os.path.dirname(os.path.abspath(__file__))
# do arquivo escaneado para o contrato (corpo/base.json)
T = np.array([[0.02781905362347347, 0.0005982701989194766, 0.0001828758466881555, 0.00013673104012909004], [-0.0004589023749364054, 0.025043474345390143, -0.012120433846771859, 0.017947826086956522], [-0.0004251816276543316, 0.012114354328348663, 0.025047010901555394, -0.01182608695652174], [0, 0, 0, 1]]); ESC = 0.02782608695652174
leva = lambda q: np.asarray(q, float) @ T[:3, :3].T + T[:3, 3]
volta = lambda p: (np.asarray(p, float) - T[:3, 3]) @ np.linalg.inv(T[:3, :3]).T
gira = lambda v: np.asarray(v, float) @ T[:3, :3].T / ESC
INCLINA = -23.                  # graus em X: frente levantada, como o bicho anda vivo
# pontas das patas lidas nas vistas com régua (unidade do arquivo)
PONTAS = dict(E4=(.40, 2.30, -.93), E3=(.55, 2.62, -1.40), E2=(1.40, 2.0, -2.33), E1=(.90, .30, -1.85), D4=(-.33, 2.25, -.76), D3=(-.88, 2.75, -1.46), D2=(-.80, 1.43, -2.28), D1=(-1.5, .35, -2.77))
PALMA = (leva((2.84, -.74, .25)), gira((1, 0, 0)), gira((0, 0, 1)), .0118)


def regiao(s):
    """pinça, pata e tronco pelo lugar, na unidade do arquivo"""
    q = volta(s.p); x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; pin = ((x > 1.42) & (((z > -.25) & (y < .05)) | ((z <= -.25) & (y < -.55)))) | ((z < -.35) & (y < -.55)); tro = ~pin & (x < 1.46) & (y < .75) & (z > -.36); pat = ~pin & ~tro
    return dict(pinca=pin.astype(float), pata=pat.astype(float), corpo=tro.astype(float), memb=np.zeros(len(x)))


def pontas(s, comp=.0105):
    r = []
    for n, a in PONTAS.items():
        a = leva(a); d = np.linalg.norm(s.p - a, axis=1); m = np.flatnonzero(d < .0075)
        if not len(m): print('PONTA não achada', n, round(float(d.min() * 1000), 1), 'mm'); continue
        c = s.p[d < .022].mean(0); i = m[np.argmax(np.linalg.norm(s.p[m] - c, axis=1))]; r.append((s.p[i], comp)); print('PONTA', n, s.p[i].round(4), 'a', round(float(d[i] * 1000), 1), 'mm do palpite')
    return r


def carrega():
    with bpy.data.libraries.load(f'{PH}/corpo_base_v0.blend') as (a, b): b.objects = ['krav_base']
    o = b.objects[0]; bpy.context.scene.collection.objects.link(o); me = o.data; f = np.zeros(len(me.polygons), np.int32); me.attributes['pelo'].data.foreach_get('value', f)
    if f.any():   # o pelo escaneado é retalho preto: sai, as cerdas entram no lugar
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(f)], context='FACES'); bm.to_mesh(me); bm.free()
    me.attributes.remove(me.attributes['pelo']); return dict(krav=o)


def raizes(o):
    """onde o escaneamento mostra pelo: posição, direção e comprimento, no referencial do corpo"""
    a = AQUI + '/cerdas_raiz.json'
    if not os.path.exists(a): return None
    J = np.array(json.load(open(a)), float); return {o: (J[:, :3], J[:, 3:6], J[:, 6])} if len(J) else None
