"""prova.py: o rosto pronto, vestido com a pele do bloco PELE, na luz de praia. cada argumento é uma foto: nome:chave=valor,chave=valor
chaves: vista, luz (baixo meiodia sombra dourado), az, pose, molhado, areia, clareza, gota, am, res, larg, f, lente, inclina; o primeiro argumento é a versão do rosto"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from blend import *
sys.path.insert(0, PH)
import krav, pele, cena, bruto as B
import contornos as K
import ve_corpo
A = sys.argv[sys.argv.index('--') + 1:]; VER = A[0]; FOTOS = []
for a in A[1:]: n, _, r = a.partition(':'); FOTOS.append((n, dict(x.split('=') for x in r.split(',') if x)))
m = K.MEIO
# alvo (unidade do arquivo), de onde se olha, largura em mm, abertura
VISTAS = dict(frente=((m, -1.2, .80), (0, -1, .02), 66, 22), quartoE=((.22, -1.15, .80), (.72, -1, .10), 62, 22), quartoD=((-.20, -1.15, .80), (-.72, -1, .10), 62, 22), boca=((m, -1.35, .52), (0, -1, -.05), 34, 32), bocaE=((.10, -1.35, .52), (.55, -1, .0), 34, 32), olhoE=((.80, -1.28, 1.42), (.30, -1, .08), 19, 40), olhoD=((-.74, -1.30, 1.42), (-.30, -1, .08), 19, 40), meio=((m, -1.2, .50), (.15, -1, .12), 150, 16))

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; motor(48); c = sc.cycles; c.sample_clamp_indirect = 4; c.max_bounces = 7; c.caustics_reflective = c.caustics_refractive = False; r.image_settings.quality = 95
    kb = ve_corpo.corpo(VER); esq = krav.le_esqueleto(ve_corpo.onde('rosto_esqueleto.json')); ob = krav.carrega(ve_corpo.onde(f'rosto_{VER}.blend'), 'perto'); krav.posa(ob, krav.mundo(esq, {}, np.eye(4)), esq); bpy.context.view_layer.update(); com_foto = [o for o in ob.values() if any(pele.imagem_do(x) for x in o.data.materials)]; P = [kb] + com_foto; diz('com foto', [o['peca'] for o in com_foto]); pts = []
    pele.prepara(P, B.regiao, lambda s: pts.extend(B.pontas(s)) or pts, cima=B.gira((0, .45, .89)), palma=B.PALMA); diz('preparo'); limpa = {o.name: list(o.data.materials) for o in P}; raiz = B.raizes(kb); feitos = []; luz_de = None; MV0 = np.array(VIVO)
    for nome, k in FOTOS:
        for x in feitos: bpy.data.objects.remove(x)
        W, H_ = (int(v) for v in k.get('res', '1920x1080').split('x')); inc = float(k.get('inclina', 0)); G = np.eye(4); G[:3, :3] = krav.gira((1, 0, 0), inc); MV = G @ MV0; kb.matrix_world = Matrix(MV.tolist()); pz = min((MV[:3, :3] @ np.array(p) + MV[:3, 3])[2] for p, _ in pts)
        if 'chao' not in bpy.data.objects: cena.areia(pz + .0008)
        ang = esq['poses'][k.get('pose', 'neutro')]; krav.posa(ob, krav.mundo(esq, ang, MV), esq); chave = (k.get('luz', 'baixo'), float(k.get('az', -25)))
        if chave != luz_de:
            for x in ('sol', 'parede'):
                if x in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[x])
            cena.luz(*chave); luz_de = chave
        alvo, de, larg, f = VISTAS[k.get('vista', 'frente')]; d = np.array(de, float)
        if 'de' in k: d = np.array([float(x) for x in k['de'].split('/')])
        if 'alvo' in k: alvo = [float(x) for x in k['alvo'].split('/')]
        p = G[:3, :3] @ (np.array(alvo) * U / 1000); cena.camera(Vector(p), Vector(d), float(k.get('larg', larg)) / 1000, float(k.get('lente', 100)), float(k.get('f', f))); r.resolution_x, r.resolution_y = W, H_; pele.lente(sc)
        for o in P:
            for i, x in enumerate(limpa[o.name]): o.data.materials[i] = x
        feitos = pele.krav_casca(P, 0, float(k.get('clareza', 0)), float(k.get('molhado', .45)), float(k.get('areia', .35)), 1., raizes=raiz, gota=float(k['gota']) if 'gota' in k else None); c.samples = int(k.get('am', 48)); bpy.context.view_layer.update(); r.filepath = f'{SAIDA}/{nome}.jpg'; t = time.time(); bpy.ops.render.render(write_still=True); diz('PROVA', nome, k, round(time.time() - t, 1), 's')

main()
