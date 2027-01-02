"""Cenas dos planos sem bicho da abertura, para o renderizador do bloco LUZ (luz/render.py). Quem chama e o abertura.sh, com PLANO no ambiente; cada lugar tem o seu arquivo."""
import importlib, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.environ.get('PH', '.') + '/blocos/video/etapa1'; os.environ['CHAO_SEM_REACAO'] = '1'
sys.path += [p for p in (AQUI, os.path.dirname(AQUI), B + '/luz', B + '/chao') if p not in sys.path]
PLANO = os.environ['PLANO']; LUGAR = dict(m_costa='lugar_costa', x1_mundo_cima='lugar_mundo', x1_mundo_cima_b='lugar_mundo', m_recife='lugar_recife', n0_olho='lugar_pinguim', o0_olho='lugar_polvo', m_floresta='lugar_floresta', m_junco='lugar_junco', m_sol_nasce='lugar_sol')[PLANO]; L = importlib.import_module(LUGAR)
def monta(cena, op): return L.monta(cena, op, PLANO) or dict(nevoa=[])
def plano(cena, nome, quadros, percurso): cena.view_settings.look = 'AgX - High Contrast'; L.plano(cena, nome, quadros)
def atualiza(cena, t): L.atualiza(cena, t)
