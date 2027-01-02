# pesos_teste.py: quao picado e o mapa da textura, e como fica a pele quando a malha emagrece
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
from malha import pares
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from PIL import Image, ImageDraw
z = np.load(PH + '/corpo_base_v0.npz'); V, F, U, M = z['V'].astype(float), z['F'].astype(int), z['U'].astype(float), z['M'].astype(int)
a, b, f1, f2, _, _ = pares(F)
def canto(f, v): return U[f, np.argmax(F[f] == v[:, None], 1)]
d = np.maximum(np.abs(canto(f1, a) - canto(f2, a)).max(1), np.abs(canto(f1, b) - canto(f2, b)).max(1)); cont = (d < 2e-5) & (M[f1] == M[f2])
n, lab = connected_components(coo_matrix((np.ones(cont.sum()), (f1[cont], f2[cont])), (len(F), len(F))), directed=False)
ar = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) / 2 * 1e6; A = np.sort(np.bincount(lab, ar))[::-1]; N = np.bincount(lab)
L = np.linalg.norm(V[a] - V[b], axis=1) * 1000
print('RETALHOS da textura', n, 'area total mm2', round(ar.sum(), 1), 'maiores mm2', A[:12].round(0), '| quantos cobrem 90% da area', int(np.searchsorted(np.cumsum(A), .9 * A.sum())) + 1)
print('EMENDA comprimento mm', round(L[~cont].sum()), 'arestas de emenda', int((~cont).sum()), 'de', len(a), 'pontos na emenda', len(np.unique(np.r_[a[~cont], b[~cont]])), 'de', len(V), '| retalhos com ate 10 faces', int((N <= 10).sum()))
base = bpy.data.objects['krav_base']; c = bpy.context.scene; c.render.engine = 'CYCLES'; c.cycles.device = 'CPU'; luzes()
em = np.zeros(len(V)); em[np.unique(np.r_[a[~cont], b[~cont]])] = 1
def magra(alvo, protege):
    o = base.copy(); o.data = base.data.copy(); c.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = alvo / len(F)
    if protege:
        g = o.vertex_groups.new(name='solto'); g.add(np.flatnonzero(em == 0).tolist(), 1., 'REPLACE'); g.add(np.flatnonzero(em == 1).tolist(), .0, 'REPLACE'); m.vertex_group = 'solto'; m.vertex_group_factor = protege
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); r = bpy.data.objects.new('m', me); c.collection.objects.link(r); r.hide_render = True
    print('MAGRA pedido', alvo, 'protege', protege, 'saiu', len(me.polygons)); return r
lista = [('original 710 mil', base), ('240 mil', magra(240000, 0)), ('240 mil, emenda protegida', magra(240000, 1.)), ('40 mil', magra(40000, 0)), ('8 mil', magra(8000, 0))]; diz('malhas magras prontas')
vistas = [('casco', (-.012, -.008, .0), (-.3, -.5, 1), .030), ('rosto', (.012, -.03, .0), (.1, -1, .15), .034), ('pinca', (.062, -.005, -.02), (.9, -.5, .1), .036), ('pata', (-.055, .04, .0), (-.4, .2, 1), .030)]
for nome, cen, olho, tam in vistas:
    ims = []
    for leg, o in lista:
        for _, x in lista: x.hide_render = x is not o
        camera_orto(cen, olho, (0, 0, 1), tam, (900, 700), 1.); im = Image.open(fotografa('p', 24)).convert('RGB'); ImageDraw.Draw(im).text((8, 6), nome + ': ' + leg, fill=(255, 255, 0), font=fonte(22), stroke_width=2, stroke_fill=(0, 0, 0)); ims.append(im)
    folha(ims, 3, 'peso_' + nome, 2000, 90); diz(nome)
