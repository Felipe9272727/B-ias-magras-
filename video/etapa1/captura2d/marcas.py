"""Le as marcas feitas a mao (marcas/<trecho>.txt) e sabe quais pontos cada parte do corpo tem.

Linhas do arquivo:
  video bodufinolhu | t0 147.0 | t1 151.0 | frente E | nota ...      cabecalho
  @ 147.20                                                           quadro-chave
  pata_E1 x,y x,y x,y x,y x,y                                        na ordem de PARTES; '-' = a imagem nao mostra; x,y? = mostra mal
"""
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
PATAS = [f'pata_{l}{n}' for l in 'ED' for n in '1234']
PARTES = {'casco': ['casco_fe', 'casco_fd', 'casco_te', 'casco_td', 'casco_meio_frente']}
for l in 'ED':
    PARTES[f'olho_{l}'] = [f'olho_{l}_base', f'olho_{l}_ponta']
for p in PATAS:
    PARTES[p] = [f'{p}_{j}' for j in ('anca', 'joelho', 'tornozelo', 'garra', 'ponta')]
for l in 'ED':
    PARTES[f'pinca_{l}'] = [f'pinca_{l}_{j}' for j in ('cotovelo', 'punho', 'base_dedo', 'ponta_fixa', 'ponta_movel')]
NOMES = [n for v in PARTES.values() for n in v]
# ossos desenhados no video de conferencia
OSSOS = [('casco_fe', 'casco_fd'), ('casco_fd', 'casco_td'), ('casco_td', 'casco_te'), ('casco_te', 'casco_fe')]
for l in 'ED':
    OSSOS += [(f'olho_{l}_base', f'olho_{l}_ponta')]
    p = f'pinca_{l}'
    OSSOS += [(f'{p}_cotovelo', f'{p}_punho'), (f'{p}_punho', f'{p}_ponta_fixa'), (f'{p}_punho', f'{p}_base_dedo'), (f'{p}_base_dedo', f'{p}_ponta_movel')]
for p in PATAS:
    v = PARTES[p]
    OSSOS += list(zip(v[:-1], v[1:]))


def le(trecho):
    """devolve cabecalho e {ponto: {tempo: (x, y, certeza) ou None}}"""
    cab, M, t = {}, {n: {} for n in NOMES}, None
    for n, l in enumerate(open(f'{AQUI}/marcas/{trecho}.txt', encoding='utf-8'), 1):
        l = l.split('#')[0].strip()
        if not l:
            continue
        c = l.split()
        if c[0] == '@':
            t = round(float(c[1]), 4)
        elif t is None:
            cab[c[0]] = l.split(None, 1)[1]
        else:
            assert c[0] in PARTES, f'linha {n}: {l}'
            nomes = PARTES[c[0]]
            assert len(c) - 1 == len(nomes), f'linha {n}: esperava {len(nomes)} pontos: {l}'
            for nome, v in zip(nomes, c[1:]):
                if v == '-':
                    M[nome][t] = None
                elif v != '.':          # '.' = nao marquei neste quadro, o rastreador resolve
                    m = re.fullmatch(r'(-?[\d.]+),(-?[\d.]+)(\??)', v)
                    assert m, f'linha {n}: {v}'
                    M[nome][t] = (float(m[1]), float(m[2]), 0.5 if m[3] else 1.0)
    return cab, M


if __name__ == '__main__':
    import sys
    for a in sys.argv[1:]:
        cab, M = le(a)
        ts = sorted({t for v in M.values() for t in v})
        print(a, cab, len(ts), 'quadros-chave', sum(x is not None for v in M.values() for x in v.values()), 'marcas')
