"""recorte_json.py: escreve recorte.json (centro, eixo e limites de cada recorte, no referencial do contrato, em metros). uso: python3 recorte_json.py"""
import json, os
import numpy as np
import recorte as R
U = R.U; a3 = lambda v: [round(float(x), 6) for x in v]
def caixa(lo, hi):
    """caixa na unidade do arquivo -> centro, eixos e meios lados no contrato"""
    lo, hi = np.array(lo), np.array(hi); M = R.T[:, :3] / U; return dict(centro=a3(R.no_contrato((lo + hi) / 2)), eixos=[a3(M[:, k]) for k in range(3)], limites=[[round(float(-(hi - lo)[k] / 2 * U), 6), round(float((hi - lo)[k] / 2 * U), 6)] for k in range(3)])
J = dict(unidade='m', referencial='contrato, pose do escaneamento (o mesmo do corpo_base_v0)', como_usar='a forma exata do recorte nao e uma caixa: use rosto/recorte.py, apaga(P) com P = meio de cada face (n,3) em metros; devolve True onde a face sai. Para a malha corpo_base_v0 inteira a mascara por face ja esta pronta em rosto_recorte_<versao>.npz (release etapa1-insumos, chave apaga). O rosto novo passa 0,6 mm por cima da beira do corte: nao precisa costurar. Nas pecas ja decimadas passe a folga do peso: apaga(P, recorte.FOLGA[peso]); encaixa.bicho faz isso sozinho.', folga_por_peso_mm={k: round(v * U * 1000, 2) for k, v in R.FOLGA.items()}, recortes={})
for l in 'ED':
    b, p = (np.array(x) for x in R.OLHO[l]); B, P = R.no_contrato(b), R.no_contrato(p); d = P - B; J['recortes']['olho_' + l] = dict(forma='capsula', centro=a3((B + P) / 2), eixo=a3(d / np.linalg.norm(d)), de=a3(B), ate=a3(B + d * 1.25), raio=round(.135 * U, 6))
J['recortes']['boca'] = dict(forma='caixa em volta das portinhas (informativo)', **caixa((-.52, -1.50, .05), (.555, -.95, 1.00)))
J['recortes']['rosto'] = dict(forma='caixa em volta de tudo que rosto_fixo substitui (informativo; a beira certa vem de apaga)', **caixa((-1.45, -1.55, -.06), (1.48, -.25, 1.52)))
J['cobre_por_cima'] = 0.0006
json.dump(J, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recorte.json'), 'w'), indent=1, ensure_ascii=False); print(json.dumps(J['recortes'], indent=0)[:1500])
