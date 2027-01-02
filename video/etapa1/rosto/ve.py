"""ve.py: olhada rápida nas peças montadas em cima do corpo (barro e cor crua). argumentos: versão, e as vistas que quiser (sem nada = todas)"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from blend import *
import contornos as K
A = sys.argv[sys.argv.index('--') + 1:]; VER = A[0]; QUAIS = A[1:]
sys.path.insert(0, PH)
import krav
onde = lambda n: f'{SAIDA}/{n}' if os.path.exists(f'{SAIDA}/{n}') else f'{PH}/{n}'

def corpo_sem_rosto():
    import bmesh
    sc, kb = abre_base(); z = np.load(onde(f'rosto_recorte_{VER}.npz')); fora = z['apaga'].astype(bool); pelo = np.zeros(len(kb.data.polygons), np.int32); kb.data.attributes['pelo'].data.foreach_get('value', pelo); tira = fora | (pelo != 0); bm = bmesh.new(); bm.from_mesh(kb.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(tira)], context='FACES'); bm.to_mesh(kb.data); bm.free(); return sc, kb

def main():
    sc, kb = corpo_sem_rosto(); motor(20); estudio(); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; esq = krav.le_esqueleto(onde('rosto_esqueleto.json')); ob = krav.carrega(onde(f'rosto_{VER}.blend'), 'perto'); MV = np.array(VIVO); kb.matrix_world = VIVO
    barro = simples('barro', (.42, .40, .38), .55)
    def pose(nome, pecas=None): krav.posa(ob, krav.mundo(esq, esq['poses'][nome] if isinstance(nome, str) else nome, MV), esq); bpy.context.view_layer.update()
    m = K.MEIO; V = [('frente_barro', 'neutro', (m, -1.3, .72), (0, -1, 0), 74, (1600, 950), 1), ('boca_barro', 'neutro', (m, -1.35, .50), (0, -1, 0), 34, (1600, 1400), 1), ('frente_cor', 'neutro', (m, -1.3, .72), (0, -1, 0), 74, (1600, 950), 0), ('boca_cor', 'neutro', (m, -1.35, .50), (0, -1, 0), 34, (1600, 1400), 0), ('quartoE_cor', 'neutro', (.25, -1.2, .75), (.75, -1, .25), 62, (1600, 1100), 0), ('quartoD_cor', 'neutro', (-.25, -1.2, .75), (-.75, -1, .25), 62, (1600, 1100), 0), ('quartoE_barro', 'neutro', (.25, -1.2, .75), (.75, -1, .25), 62, (1600, 1100), 1),
         ('aberta_cor', 'boca_abre', (m, -1.35, .50), (0, -1, 0), 40, (1600, 1400), 0), ('aberta_quarto', 'boca_abre', (.1, -1.35, .50), (.6, -1, .1), 40, (1600, 1400), 0), ('olhoE_cor', 'neutro', (.80, -1.25, 1.42), (.35, -1, .12), 20, (1400, 1100), 0), ('olhoD_cor', 'neutro', (-.72, -1.25, 1.42), (-.35, -1, .12), 20, (1400, 1100), 0), ('recolhe_cor', 'olho_recolhe', (m, -1.3, .95), (0, -1, .25), 70, (1600, 900), 0), ('baixo_cor', 'neutro', (m, -1.35, .45), (0, -1, -.8), 44, (1600, 1200), 0), ('olhoE_barro', 'neutro', (.72, -1.20, 1.30), (.35, -1, .20), 26, (1400, 1100), 1), ('olhoD_barro', 'neutro', (-.66, -1.20, 1.30), (-.35, -1, .20), 26, (1400, 1100), 1), ('recolhe_barro', 'olho_recolhe', (m, -1.3, .95), (0, -1, .25), 70, (1600, 900), 1), ('aberta_barro', 'boca_abre', (m, -1.35, .50), (0, -1, 0), 40, (1600, 1400), 1), ('cima_cor', 'neutro', (m, -1.25, 1.15), (0, -1, .55), 66, (1600, 1000), 0)]
    for n, p, alvo, de, larg, res, cl in V:
        if QUAIS and n not in QUAIS: continue
        pose(p); bpy.context.view_layer.material_override = barro if cl else None; foto(n, alvo, de, larg, res, am=14 if cl else 20)

main()
