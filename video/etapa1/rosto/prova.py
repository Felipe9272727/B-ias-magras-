"""prova.py: o rosto pronto, vestido com a pele do bloco PELE, na luz de praia. cada argumento é uma foto: nome:chave=valor,chave=valor
chaves: vista, luz (baixo meiodia sombra dourado), az, pose, molhado, areia, clareza, gota, am, res, larg, f, lente, inclina, de, alvo; o primeiro argumento é a versão do rosto
tira: nome:tira=abre|mastiga|varre|cospe|olho,quadros=12,cols=4,ate=1.1 monta uma folha de quadros com o gesto de vida.py
filme: nome:filme=come,ate=4,fps=30 grava um mp4 curto"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from blend import *
sys.path.insert(0, PH)
import subprocess, krav, pele, cena, vida, bruto as B
import contornos as K
import ve_corpo
m = K.MEIO
# alvo (unidade do arquivo), de onde se olha, largura em mm, abertura
VISTAS = dict(frente=((m, -1.2, .93), (0, -1, .02), 84, 22), quartoE=((.20, -1.15, .93), (.72, -1, .10), 80, 22), quartoD=((-.17, -1.15, .93), (-.72, -1, .10), 80, 22), boca=((m, -1.35, .52), (0, -1, -.05), 34, 32), bocaE=((.10, -1.35, .52), (.55, -1, .0), 34, 32), olhoE=((.80, -1.28, 1.44), (.30, -1, .08), 25, 40), olhoD=((-.74, -1.30, 1.46), (-.30, -1, .08), 25, 40), meio=((m, -1.2, .50), (.15, -1, .12), 150, 16), olhos=((m, -1.2, 1.22), (.25, -1, .18), 66, 22))

class Cena:
    """rosto + corpo vestidos, prontos para fotografar"""
    def __init__(s, ver):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = sc = bpy.context.scene; r = sc.render; motor(48); c = sc.cycles; c.sample_clamp_indirect = 4; c.max_bounces = 7; c.caustics_reflective = c.caustics_refractive = False; r.image_settings.quality = 95
        s.kb = ve_corpo.corpo(ver); s.esq = krav.le_esqueleto(ve_corpo.onde('rosto_esqueleto.json')); s.ob = krav.carrega(ve_corpo.onde(f'rosto_{ver}.blend'), 'perto'); krav.posa(s.ob, krav.mundo(s.esq, {}, np.eye(4)), s.esq); bpy.context.view_layer.update(); com_foto = [o for o in s.ob.values() if any(pele.imagem_do(x) for x in o.data.materials)]; s.P = [s.kb] + com_foto; s.pts = []
        pele.prepara(s.P, B.regiao, lambda q: s.pts.extend(B.pontas(q)) or s.pts, cima=B.gira((0, .45, .89)), palma=B.PALMA); diz('preparo'); s.limpa = {o.name: list(o.data.materials) for o in s.P}; s.raiz = B.raizes(s.kb); s.feitos = []; s.luz = None; s.veste = None
    def pose(s, ang): krav.posa(s.ob, krav.mundo(s.esq, ang, s.MV), s.esq); bpy.context.view_layer.update()
    def arruma(s, k):
        W, H_ = (int(v) for v in k.get('res', '1920x1080').split('x')); inc = float(k.get('inclina', 0)); G = np.eye(4); G[:3, :3] = krav.gira((1, 0, 0), inc); s.MV = MV = G @ np.array(VIVO); s.kb.matrix_world = Matrix(MV.tolist()); pz = min((MV[:3, :3] @ np.array(p) + MV[:3, 3])[2] for p, _ in s.pts)
        if 'chao' not in bpy.data.objects: cena.areia(pz + .0008)
        s.pose(s.esq['poses'][k.get('pose', 'neutro')]); chave = (k.get('luz', 'baixo'), float(k.get('az', -25)))
        if chave != s.luz:
            for x in ('sol', 'parede'):
                if x in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[x])
            cena.luz(*chave); s.luz = chave
        alvo, de, larg, f = VISTAS[k.get('vista', 'frente')]; d = np.array(de, float)
        if 'de' in k: d = np.array([float(x) for x in k['de'].split('/')])
        if 'alvo' in k: alvo = [float(x) for x in k['alvo'].split('/')]
        p = G[:3, :3] @ (np.array(alvo) * U / 1000); cena.camera(Vector(p), Vector(d), float(k.get('larg', larg)) / 1000, float(k.get('lente', 100)), float(k.get('f', f))); r = s.sc.render; r.resolution_x, r.resolution_y = W, H_; pele.lente(s.sc); s.sc.cycles.samples = int(k.get('am', 48))
        v = (float(k.get('clareza', 0)), float(k.get('molhado', .45)), float(k.get('areia', .35)), k.get('gota'))
        if v != s.veste:
            for x in s.feitos: bpy.data.objects.remove(x)
            for o in s.P:
                for i, x in enumerate(s.limpa[o.name]): o.data.materials[i] = x
            s.feitos = pele.krav_casca(s.P, 0, v[0], v[1], v[2], 1., raizes=s.raiz, gota=float(v[3]) if v[3] else None); s.veste = v
        bpy.context.view_layer.update()
    def bate(s, arq): s.sc.render.filepath = arq; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t

def eventos(nome, k):
    """lista de gestos para vida.rosto"""
    return {'abre': [(.10, 'abre', None)], 'mastiga': [(.10, 'mastiga', 'E')], 'varre': [(.10, 'varre', 'E'), (.45, 'varre', 'D')], 'cospe': [(.10, 'cospe', 'D')], 'olho': [(.10, 'olho', 'ED')], 'come': [(.15, 'varre', 'E'), (.55, 'varre', 'D'), (1.0, 'abre', None), (2.0, 'mastiga', 'E'), (3.1, 'olho', 'ED')]}[nome]

def main():
    A = sys.argv[sys.argv.index('--') + 1:]; C = Cena(A[0])
    for a in A[1:]:
        nome, _, r = a.partition(':'); k = dict(x.split('=') for x in r.split(',') if x)
        if 'tira' in k or 'filme' in k:
            g = k.get('tira') or k['filme']; ate = float(k.get('ate', 1.1)); k.setdefault('res', '960x720' if 'tira' in k else '960x540'); C.arruma(k); n = int(k.get('quadros', 12)) if 'tira' in k else int(round(ate * float(k.get('fps', 30)))); pasta = f'{PH}/q_{nome}'; os.makedirs(pasta, exist_ok=True); ts = np.linspace(0, ate, n) if 'tira' in k else np.arange(n) / float(k.get('fps', 30)); rec = tuple(C.esq['pecas']['olho_' + l]['deita_graus'] for l in 'ED'); soma = 0
            for i, t in enumerate(ts): C.pose(vida.rosto(float(t), eventos(g, k), 1, recolhe=rec, tremor=0. if 'tira' in k else 1.)); soma += C.bate(f'{pasta}/{i:04d}.jpg')
            if 'tira' in k:
                from PIL import Image, ImageDraw, ImageFont
                co = int(k.get('cols', 4)); ims = [Image.open(f'{pasta}/{i:04d}.jpg') for i in range(n)]; w = int(k.get('celula', 1980 // co)); h = int(w * ims[0].height / ims[0].width); S = Image.new('RGB', (co * w, -(-n // co) * h)); ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
                for i, im in enumerate(ims): S.paste(im.resize((w, h), Image.LANCZOS), (i % co * w, i // co * h)); ImageDraw.Draw(S).text((i % co * w + 8, i // co * h + 6), f'{ts[i]:.2f} s', fill=(255, 255, 255), font=ft, stroke_width=2, stroke_fill=(0, 0, 0))
                S.save(f'{SAIDA}/{nome}.jpg', quality=88)
            else: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', k.get('fps', '30'), '-i', f'{pasta}/%04d.jpg', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', f'{SAIDA}/{nome}.mp4'], check=True)
            diz('PROVA', nome, k, n, 'quadros', round(soma / n, 1), 's por quadro')
        else: C.arruma(k); diz('PROVA', nome, k, round(C.bate(f'{SAIDA}/{nome}.jpg'), 1), 's')

if __name__ == '__main__': main()
