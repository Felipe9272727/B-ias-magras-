"""m_sol_nasce: a mesma praia, rente a areia molhada, olhando para o mar aberto. O sol sobe do horizonte; a luz rasante vem do lugar exato do disco."""
import math
import numpy as np, bpy
import costa as C, onda as O, praia
from lugar_costa import prepara, PRETA
from pincel import Mat
T = {}; ONDAS = ((-13.0, 3.9, 41), (-6.6, 4.15, 42), (-.7, 4.45, 43), (5.6, 4.1, 44), (11.8, 4.2, 45)); GIRA = -64.


def monta(cena, op, plano):
    prepara(); lad = O.lad; O.lad = lambda n: (lambda x, y: .35 * lad(n)(x, y)) if n == 'rolo' else lad(n); O.usa(list(ONDAS)); praia.Praia.MAR_AZ = (-175, 45, 700); praia.Praia.PRETA = PRETA; T['praia'] = praia.Praia(cena, float(op.get('detalhe', 1))); me = bpy.data.objects['teide'].data; v = praia.co(me); a = np.degrees(np.arctan2(v[:, 0], v[:, 1])); v[:, 2] -= 260 * (1 - O.sobe(-30., -22., a)); me.vertices.foreach_set('co', v.ravel()); me.update()      # aqui o mar e aberto ate o horizonte
def molha(M):
    """o mar acabou de descer: a areia toda do quadro ainda tem agua por cima, sem mancha seca"""
    f = M.faz
    def faz(t): a = np.array(f(t)); a[..., :2] = np.maximum(a[..., :2], .95); a[..., 2] = np.maximum(a[..., 2], .85); return a
    M.faz = faz
def aquece(cena, P):
    """perto do horizonte o ceu da foto e quase branco: puxa para o laranja, e o mar, que so devolve o ceu, vai junto"""
    w = cena.world.node_tree; fundo = next(n for n in w.nodes if n.type == 'BACKGROUND'); de = fundo.inputs[0].links[0].from_socket; c, z, r, v = (w.nodes.new(k) for k in ('ShaderNodeTexCoord', 'ShaderNodeSeparateXYZ', 'ShaderNodeValToRGB', 'ShaderNodeVectorMath')); e = r.color_ramp.elements; e.new(.09); e.new(.20)
    for q, (x, k) in zip(r.color_ramp.elements, ((0., (.95, .56, .27)), (.09, (1., .70, .40)), (.20, (.95, .80, .62)), (.60, (.75, .85, 1.)))): q.position = x; q.color = k + (1.,)
    v.operation = 'MULTIPLY'; w.links.new(c.outputs['Generated'], z.inputs[0]); w.links.new(z.outputs[2], r.inputs[0]); w.links.new(de, v.inputs[0]); w.links.new(r.outputs[0], v.inputs[1]); w.links.new(v.outputs[0], fundo.inputs[0])
    im = P.no_ar.image; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4); a[:, :3] *= (.60, .36, .19); im.pixels.foreach_set(a.ravel()); im.update()
def plano(cena, nome, quadros):
    P = T['praia']; P.foca(quadros, s=4.5, l=.5, janela=(2., 3.7, -2.2, 5.), com_graos=(1, 2), bolhas=(1.9, -1.8, 3.2), rala=1., atras=16., mar_de=-16.); molha(P.m_perto); molha(P.m_largo); aquece(cena, P); u = T['u'] = 2. ** -cena.view_settings.exposure; s = bpy.data.objects['SOL'].data; s.energy = 4.2 * u; s.color = (1., .56, .24); s.angle = math.radians(.6)
    m = Mat('disco'); d = m.sep(m.attr('borda', 'Vector'))[0]; mat = m.sai(m.emite(m.cor((1., .62, .20), (1., .34, .07), d ** 3.), 5.5 * u)); m.mat.cycles.emission_sampling = 'NONE'; n = 64; a = np.arange(n) / n * 2 * math.pi; R = np.linspace(0, 1, 9)[:, None]; r = 10300. * math.tan(math.radians(.36)); V = np.stack([R * np.cos(a) * r, R * np.sin(a) * r, 0 * R * a], -1).reshape(-1, 3); i = np.arange(8)[:, None] * n + np.arange(n)[None]; j = np.arange(8)[:, None] * n + (np.arange(n)[None] + 1) % n
    me = praia.malha_faces('disco', V, np.stack([i, j, j + n, i + n], -1).reshape(-1, 4)); praia.atributo(me, 'borda', np.repeat(R, n, 1).reshape(-1, 1) * np.ones(3)); me.materials.append(mat); o = T['disco'] = bpy.data.objects.new('disco', me); cena.collection.objects.link(o); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
def atualiza(cena, t):
    P = T['praia']; P.atualiza(t); alto = -.05 + .112 * t; d = lambda e: praia.Vector((math.sin(math.radians(GIRA)) * math.cos(e), math.cos(math.radians(GIRA)) * math.cos(e), math.sin(e))); e = math.radians(alto)
    T['disco'].matrix_world = praia.Matrix.Translation(praia.Vector(P.olho) + d(e) * 10300.) @ d(e).to_track_quat('Z', 'Y').to_matrix().to_4x4(); l = bpy.data.objects['SOL']; l.rotation_quaternion = d(math.radians(max(alto, 0.) + 3.3)).to_track_quat('Z', 'Y'); l.data.energy = 4.2 * T['u'] * (.35 + .65 * min(1., max(0., alto + .2) / .6)); print('PREPARA t=%.2f %.1f s, %d bolhas' % (t, P.seg, getattr(P, 'n_bolhas', 0)), flush=True)
