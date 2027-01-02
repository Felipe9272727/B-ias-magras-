"""m_sol_nasce: a mesma praia, rente a areia molhada, olhando para o mar aberto. O sol sobe do horizonte; a luz rasante vem do lugar exato do disco."""
import math
import numpy as np, bpy
import costa as C, onda as O, praia
from lugar_costa import com_vento, PRETA
from pincel import Mat
T = {}; ONDAS = ((-13.0, 3.9, 41), (-6.6, 4.15, 42), (-.7, 4.45, 43), (5.6, 4.1, 44), (11.8, 4.2, 45)); GIRA = -64.


def monta(cena, op, plano):
    C.usa('agua'); C.altura_sl = com_vento; lad = O.lad; O.lad = lambda n: (lambda x, y: .35 * lad(n)(x, y)) if n == 'rolo' else lad(n); O.usa(list(ONDAS)); praia.Praia.MAR_AZ = (-175, 45, 700); praia.Praia.PRETA = PRETA; T['praia'] = praia.Praia(cena, float(op.get('detalhe', 1))); me = bpy.data.objects['teide'].data; v = praia.co(me); a = np.degrees(np.arctan2(v[:, 0], v[:, 1])); v[:, 2] -= 260 * (1 - O.sobe(-46., -36., a)); me.vertices.foreach_set('co', v.ravel()); me.update()      # aqui o mar e aberto ate o horizonte
def plano(cena, nome, quadros):
    P = T['praia']; P.foca(quadros, s=4.5, l=.5, janela=(2., 3.7, -2.2, 5.), com_graos=(1, 2), bolhas=(1.9, -1.8, 3.2), rala=1., atras=16., mar_de=-16.); u = T['u'] = 2. ** -cena.view_settings.exposure; s = bpy.data.objects['SOL'].data; s.energy = 4.2 * u; s.color = (1., .56, .24); s.angle = math.radians(.6)
    m = Mat('disco'); d = m.sep(m.attr('borda', 'Vector'))[0]; mat = m.sai(m.emite(m.cor((1., .74, .34), (1., .42, .12), d ** 3.), 26. * u)); m.mat.cycles.emission_sampling = 'NONE'; n = 64; a = np.arange(n) / n * 2 * math.pi; R = np.linspace(0, 1, 9)[:, None]; r = 10300. * math.tan(math.radians(.36)); V = np.stack([R * np.cos(a) * r, R * np.sin(a) * r, 0 * R * a], -1).reshape(-1, 3); i = np.arange(8)[:, None] * n + np.arange(n)[None]; j = np.arange(8)[:, None] * n + (np.arange(n)[None] + 1) % n
    me = praia.malha_faces('disco', V, np.stack([i, j, j + n, i + n], -1).reshape(-1, 4)); praia.atributo(me, 'borda', np.repeat(R, n, 1).reshape(-1, 1) * np.ones(3)); me.materials.append(mat); o = T['disco'] = bpy.data.objects.new('disco', me); cena.collection.objects.link(o); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
def atualiza(cena, t):
    P = T['praia']; P.atualiza(t); alto = -.05 + .112 * t; d = lambda e: praia.Vector((math.sin(math.radians(GIRA)) * math.cos(e), math.cos(math.radians(GIRA)) * math.cos(e), math.sin(e))); e = math.radians(alto)
    T['disco'].matrix_world = praia.Matrix.Translation(praia.Vector(P.olho) + d(e) * 10300.) @ d(e).to_track_quat('Z', 'Y').to_matrix().to_4x4(); l = bpy.data.objects['SOL']; l.rotation_quaternion = d(math.radians(max(alto, 0.) + .75)).to_track_quat('Z', 'Y'); l.data.energy = 4.2 * T['u'] * (.35 + .65 * min(1., max(0., alto + .2) / .6)); print('PREPARA t=%.2f %.1f s, %d bolhas' % (t, P.seg, getattr(P, 'n_bolhas', 0)), flush=True)
