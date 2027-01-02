"""encaixa.py: põe o rosto no corpo articulado. Serve para todos os blocos.
    import krav, encaixa
    obj, esq = encaixa.bicho('corpo_krav_v1.blend', 'corpo_esqueleto_v1.json', 'rosto_v1.blend', 'rosto_esqueleto.json', peso='perto')
    krav.posa(obj, krav.mundo(esq, {**esq['poses']['descanso'], **vida.rosto(t, eventos)}, M_corpo), esq)
    encaixa.prepara(obj, esq); pele.krav_casca(encaixa.com_foto(obj), ...)     só as peças com foto: a pele trocaria córnea e cerda por couro
    NUNCA pele.prepara com corpo e rosto juntos: o alisamento dela conta passos pela aresta mediana, o rosto é 5 vezes mais fino e o dorso do corpo afunda milímetros
obj = {peça: objeto} do bicho inteiro; esq = um esqueleto só (olhos do corpo saem, entram os do rosto)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recorte

def junta_esqueletos(corpo, rosto):
    """corpo e rosto: dicionário ou caminho. devolve um dicionário só (passar por krav.le_esqueleto)"""
    c, r = (json.load(open(x)) if isinstance(x, str) else json.loads(json.dumps({k: v for k, v in x.items() if k != 'ordem'})) for x in (corpo, rosto)); fora = lambda n: n.startswith(('olho_', 'dobra_olho_')); c['pecas'] = {k: v for k, v in c['pecas'].items() if not fora(k)}; c['pecas'].update(r['pecas']); c['poses'] = {p: {k: v for k, v in a.items() if not fora(k)} for p, a in c['poses'].items()}; [c['poses'].setdefault(p, a) for p, a in r['poses'].items()]; return c

def com_foto(obj):
    """tudo o que a pele veste: o corpo inteiro e as peças do rosto que têm foto"""
    return {n: o for n, o in obj.items() if not n.startswith(('cornea_', 'cerda_', 'antena_', 'antenula_'))}

def prepara(obj, esq):
    """preparo da pele, com o bicho na pose do escaneamento: corpo e rosto em separado (malhas de finura diferente)"""
    import pele, bruto as B
    P = com_foto(obj); r = {n: o for n, o in P.items() if n.startswith(('rosto_', 'boca_', 'palpo_', 'miolo_', 'olho_'))}; c = {n: o for n, o in P.items() if n not in r}; cima = B.gira((0, .45, .89)); z = lambda o: np.array([v.co[2] for v in o.data.vertices]); a = z(obj['corpo']); pele.prepara(c, None, pele.pontas_do_esqueleto(esq), cima=cima, palma=B.PALMA); d = z(obj['corpo']) - a; print('DORSO depois do preparo: mexeu no máximo', round(float(np.abs(d).max() * 1000), 2), 'mm; p99', round(float(np.percentile(np.abs(d), 99) * 1000), 2), flush=True); pele.prepara(r, None, [], cima=cima); return P

def bicho(corpo_blend, corpo_json, rosto_blend, rosto_json, peso='perto', colecao=None):
    import krav
    esq = krav.le_esqueleto(junta_esqueletos(corpo_json, rosto_json)); obj = krav.carrega(corpo_blend, peso, colecao); n = krav.tira_rosto(obj, lambda X: recorte.apaga(X, recorte.FOLGA[peso])); print('TIRA_ROSTO', peso, n, 'faces do corpo saíram', flush=True); obj.update(krav.carrega(rosto_blend, peso, colecao)); falta = [k for k in obj if k not in esq['pecas']]; assert not falta, falta; return obj, esq

def emenda(obj):
    """mede a emenda: distância (mm) de cada ponto da beira cortada do corpo até o rosto parado; positivo = o rosto passa por cima"""
    import bmesh
    from mathutils.bvhtree import BVHTree
    c, r = obj['corpo'].data, obj['rosto_fixo'].data; ro = np.array(obj['rosto_fixo'].matrix_world)[:3, 3]; co = np.array(obj['corpo'].matrix_world)[:3, 3]; b = bmesh.new(); b.from_mesh(r); t = BVHTree.FromBMesh(b); b.free(); b = bmesh.new(); b.from_mesh(c); q = np.array([v.co[:] for e in b.edges if len(e.link_faces) == 1 for v in e.verts]); b.free(); q = np.unique(q, axis=0) + co; reg = recorte.regiao(recorte.no_arquivo(q), .05); q = q[reg]; D = []
    for p in q - ro:
        x = t.find_nearest(p.tolist()); D.append(-np.dot(p - np.array(x[0]), np.array(x[1])) * 1000 if x[0] is not None and x[3] < .004 else np.nan)
    D = np.array(D); return q, D
