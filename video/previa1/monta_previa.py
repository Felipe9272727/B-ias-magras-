#!/usr/bin/env python3
"""Prévia curta (abertura + Taru): lê o roteiro v6 e escreve o filme.json. Roda no celular em segundos.
python3 -B monta_previa.py <pasta do roteiro> <pasta dos clipes> <saida filme.json> [tabela de cortes.json] [voz.zip]
Corte = a mesma conta do planos_duracao.py (voz gravada + pausas). O movimento já está no clipe: aqui não entra zoom nem deriva."""
import glob, json, os, re, subprocess, sys, unicodedata, zipfile
sys.dont_write_bytecode = True; ROT, CLI, SAI = sys.argv[1:4]; TAB = sys.argv[4] if len(sys.argv) > 4 else None; ZVOZ = sys.argv[5] if len(sys.argv) > 5 else None; sys.path.insert(0, ROT)
import base, conta
for m in ('c00_03', 'c04_07', 'c08_10', 'c11_13'): __import__(m)
FPS, SOBRA = 30, 12
ESCOLHA = [('00', None, None), ('01', None, None), ('02', 'Taru', 3), ('03', 'o Taru guarda', None)]                                    # capítulo, sequência (None = todas), até que item (sem ele)
CENA_A = [('3D_cena_A_P1', 0.), ('3D_cena_A_P2', 4.), ('3D_cena_A_P3', 7.4), ('3D_cena_A_P4', 10.8)]; D2 = 19.0                         # a cena pronta em quatro clipes; D2 entra em 19,0 (a fusão já está no clipe)
ENTRA = {'k3_pedra_chegam': 'escuro:2.0', 'x1_mundo_cima': 'palpebra:0.8', 'TELA mapa': 'fusao:0.4', 'k0_de_cima': 'fusao:0.4', 'TELA titulo': 'fusao:0.4', '3D_a_praia': 'escuro:0.8', '3D_cena_A_P1': 'escuro:0.8'}
DE = {'caranguejo': 'gpt', 'pinguim': 'gemini', 'polvo': 'claude'}; NOME = {'gpt': 'CHATGPT', 'gemini': 'GEMINI', 'claude': 'CLAUDE'}; FAZ = {'F': 'FALA', 'M': 'FALA', 'E': 'ENSINA', 'P': 'PENSA', 'S': 'PENSA'}
sem = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
D, VOZ = {}, {}
_d = json.load(open(f'{ROT}/mapa_seculos.json'))['seculos'][0]['dono']; CASAS = [next(l * 7 + c for l in range(5) for c in range(7) if _d[l][c] == b) for b in ('caranguejo', 'pinguim', 'polvo')]   # onde cada povo começa de verdade (ano 0 da partida)
def dur(x):
    if not isinstance(x, dict): return float(x)
    p = str(conta.arq(x))
    if p not in D: D[p] = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True, check=True).stdout); VOZ[os.path.basename(p)] = p
    return D[p]
T = 0.; CORTES, FALAS, SOBRE, SILENCIO, SONS, MUSICA = [], [], [], [], [], []
for cid, so, ate in ESCOLHA:
    c = next(c for c in base.CAPS if c['id'] == cid)
    for s in c['seqs']:
        if so and s['nome'] != so: continue
        I = s['itens'][:ate]; d = [dur(x) for x in I]; t0 = [T + sum(d[:k]) for k in range(len(d) + 1)]; fim = t0[-1]; at = lambda em: t0[int(em)] + (em - int(em)) * d[int(em)]
        def dita(p, k): tx = sem(I[k]['t']); return t0[k] + d[k] * tx.index(sem(p)) / len(tx)
        canto = None if not c['canto'] else {'texto': f"ANO {s['ano']}" if s['ano'] is not None else f"SÉCULO {c['seculo']}" if c['seculo'] else f"ANO {c['ano_de']}", 'olhos': {q: c['olhos'].get(q, 'aberto') == 'aberto' for q in NOME}}
        for g in s['imgs']:
            if g['em'] >= len(I): continue
            K = {'cap': cid, 'seq': s['nome'], 'canto': canto, 'g': g}
            if g.get('chave') == '3D_cena_A': CORTES += [{**K, 'chave': k, 'ini': T + x} for k, x in CENA_A]
            else: CORTES.append({**K, 'chave': g.get('chave') or 'TELA ' + g['tela'], 'ini': T + D2 if g.get('chave') == '3D_d2_sobe' else at(g['em'])})
        for k, x in enumerate(I):
            if not isinstance(x, dict): continue
            et = None
            if x['k'] == 'V': et = {'de': {v: b for b, v in DE.items()}[x['q']] if x['q'] in DE.values() else x['q'], 'nome': '', 'faz': 'O POVO ENTENDEU', 'tipo': 'V'}
            elif x['k'] != 'N': et = {'de': x['q'], 'nome': 'A DEUSA' if cid == '00' else NOME[x['q']], 'faz': FAZ[x['k']], 'tipo': x['k']}   # no 00 o nome é a revelação do fim: "Essa deusa é o ChatGPT"
            FALAS.append((t0[k], {'arq': os.path.basename(str(conta.arq(x))), 'quem': x['v'], 'dur': round(d[k], 4), **({'eco': True} if x['k'] in 'PS' else {}), **({'etiqueta': et} if et else {})}))
        O = [o for o in s['sobre'] if o['em'] < len(I)]; dup = [o for o in O if o['tipo'] == 'dupla']; grande = [o for o in O if o['tipo'] == 'olho' and o.get('grande')]; pq = [o for o in O if o['tipo'] == 'olho' and not o.get('grande')]
        if grande:
            i0 = at(grande[0]['em']) - .2; u = at(grande[-1]['em']); corte = min([at(g['em']) for g in s['imgs'] if at(g['em']) > u + .8] + [fim])
            SOBRE.append((i0, {'tipo': 'olho', 'grande': True, 'deusa': grande[0]['deusa'], 'antes': False, 'estados': [[round(at(o['em']) - i0, 2), o.get('para', o.get('estado')) == 'aberto'] for o in grande], 'dur': round(min(u + 2.6, corte - .05) - i0, 2), 'exato': True}))
        if pq:
            i0 = at(pq[0]['em']) - .55; u = at(pq[-1]['em']); SOBRE.append((i0, {'tipo': 'olho', 'deusa': pq[0]['deusa'], 'antes': pq[0].get('de', pq[0].get('estado')) == 'aberto', 'estados': [[round(at(o['em']) - i0, 2), o.get('para', o.get('estado')) == 'aberto'] for o in pq], 'fica': round(min(u + (1.5 if cid == '00' else 3.6), fim - .1) - i0, 2), **({'nome': 'A DEUSA'} if cid == '00' else {})}))
        for o in O:
            t, tp = at(o['em']), o['tipo']
            if tp == 'frase':                                            # regra: a frase escrita nunca entra junto com a voz que a diz
                k, v = int(o['em']), int(o['vira_em']); calou = t0[v] + d[v]                                                            # enquanto a deusa ensina: só voz, imagem e etiqueta
                volta = max(at(g['em']) for g in s['imgs'] if at(g['em']) < t0[v] - 2.2) + .25; tv = calou + .1                     # volta inteira e quieta no plano em que o narrador conta; entorta depois que a voz se cala
                outra = min([dita('chatgpt', 10) - .15 if cid == '00' else fim] + [fim - .1])
                SOBRE.append((volta, {'tipo': 'frase', 'deusa': I[k]['q'], 'antes': o['antes'], 'virou': o['virou'], 'vira': round(tv - volta + .25, 3), 'vel': 1.9, 'mudo': True, 'preso': True, 'rotulo': 'A DEUSA ENSINOU' if cid == '00' else f"{NOME[I[k]['q']]} ENSINOU", 'rotulo_virou': '', 'dur': round(outra - volta, 2), 'exato': True}))
                SILENCIO.append((calou + .1, t0[v + 1] + d[v + 1] - .1, 'tudo'))
            elif tp == 'dupla': n = dup.index(o); SOBRE.append((t, {'tipo': 'dupla', 'deusa': o['deusa'], 'vaga': n, 'dur': round(at(dup[-1]['em']) + 2.9 - t, 2), 'preso': True}))
            elif tp == 'preto': SOBRE.append((t, {'tipo': 'preto', 'seg': o['seg']}))
            elif tp == 'nome' and cid == '03': pass                     # só nesta prévia: a placa do Taru acabou de aparecer
            elif tp == 'nome': SOBRE.append((t, {'tipo': 'nome', 'nome': o['nome'].capitalize(), 'bicho': o['bicho'], 'papel': 'o primeiro caranguejo' if cid == '02' else None, 'dur': 3.8 if cid == '02' else 3.4, 'preso': True}))
        if cid == '00' and s['nome'] == 'a frase': SOBRE.append((dita('chatgpt', 10) - .1, {'tipo': 'dupla', 'deusa': 'gpt', 'vaga': 1, 'fechado': True, 'dur': round(fim - dita('chatgpt', 10) - .25, 2), 'preso': True}))
        for o in O:
            if o['tipo'] == 'numero': CORTES[-1]['conta'] = round(dita('trinta e cinco', 0) - T, 2)
        if cid == '01' and s['nome'] == 'três deusas': MUSICA.append({'arq': 'lightless_dawn.mp3', 'vol_db': -14, '_t': T + .4})
        if s['nome'] == 'título': SOBRE.append((T + .15, {'tipo': 'titulo', 'grande': True, 'texto': s['imgs'][0]['texto'], 'dur': 4.3, 'preso': True})); MUSICA[-1]['_f'] = fim
        T = fim
Q = [round(x['ini'] * FPS) for x in CORTES] + [round(T * FPS)]
# reserva de som até a trilha chegar: só gravações da natureza, as mesmas do teste aprovado
def cama(x): c = x['chave']; return ('cama_vento_01.wav', -15) if x['cap'] == '00' or c in ('x1_mundo_cima', 'm_floresta') else ('cama_mar_01.wav', -20) if c in ('o0_olho', 'm_recife') else None if c.startswith('TELA') else ('cama_mar_perto_01.wav', -15)
toque = {'k3_pedra_larga': [('casca_bate_02.wav', .9, -5)], 'k3_pedra_costas': [(f'pata_areia_{i:02d}.wav', .2 + i * .33, -12 - i) for i in range(1, 9)], '3D_b_chao': [(f'pata_areia_{i:02d}.wav', .1 + i * .3, -10) for i in range(1, 11)], '3D_cena_A_P1': [(f'pata_areia_{i:02d}.wav', .3 + i * .35, -11) for i in range(1, 9)], '3D_cena_A_P2': [('areia_baque_02.wav', .8, -8)], '3D_cena_A_P3': [('areia_puxa_03.wav', .6, -8), ('areia_puxa_06.wav', 1.9, -9)], '3D_cena_A_P4': [(f'areia_puxa_{i:02d}.wav', -1 + i * 1.5, -9) for i in range(1, 6)]}
caps, falta, tabela, usos = {}, [], [], {}
MAT = json.load(open(f'{CLI}/matriz.json')) if os.path.exists(f'{CLI}/matriz.json') else {}   # cor medida contra a foto do primeiro quadro (a etiqueta do arquivo pode mentir)
for n, x in enumerate(CORTES):
    a, b, ch = Q[n], Q[n + 1], x['chave']; usos[ch] = usos.get(ch, 0) + 1; ini, cam = 0, None; arq = ch; rec = x['g'].get('rec')
    p = {'id': f"{x['cap']}_{len(caps.get(x['cap'], [])) + 1:02d}", 'chave': ch, 'dur': (b - a) / FPS, 'estado': 'pronto', 'passagem': ENTRA.pop(ch, 'corte'), 'canto': {**x['canto'], 'sombra': .42} if x['canto'] and ch == '3D_a_praia' else x['canto']}
    if ch == 'TELA mapa': p['fonte'] = {'tipo': 'tela', 'tela': 'mapa', 'seculo': 0, 'dono': '.' * 35, 'grade': max(.3, x['conta'] - .15), 'contagem': False, 'regioes': {'valor': 35, 'rotulo': 'REGIÕES', 'ini': x['conta']}, 'inclina_de': .64, 'inclina_ate': .50, 'reta': True, 'casas': {'ini': round(x['conta'] + 2.1, 2), 'onde': CASAS}, 'nuvem': 1.5, 'nuvem_ate': .45}; p['camera'] = {'de': [.5, .5, 1.08], 'ate': [.5, .5, .86]}
    else:
        if ch == 'TELA titulo': arq, ini = ('x1_mundo_cima_b', 0) if os.path.exists(f'{CLI}/x1_mundo_cima_b.mp4') else ('x1_mundo_cima', 2.2)                                                                         # o título entra sobre o voo, escurecido
        elif usos[ch] > 1:
            if os.path.exists(f'{CLI}/{ch}_b.mp4'): arq = ch + '_b'
            else: cam = {'de': rec, 'ate': rec} if rec else None; ini = 3.5 if ch == 'k0_de_cima' else 0                                       # segunda vez: outro enquadramento (rec do roteiro), parado
        p['fonte'] = {'tipo': 'video', 'arq': arq + '.mp4', **({'cor': 'cor_final_06.cube'} if arq.startswith(('3D_', 'k3_', 'k0_')) else {}), **({'matriz': MAT[arq + '.mp4']} if arq + '.mp4' in MAT else {}), **({'ini': ini} if ini else {})}
        if cam: p['camera'] = cam
        if not os.path.exists(f'{CLI}/{arq}.mp4') and arq not in falta: falta.append(arq)
    if cama(x): p['sons'] = [{'arq': cama(x)[0], 'vol_db': cama(x)[1]}]
    p['sons'] = p.get('sons', []) + [{'arq': s, 'ini': round(t, 2), 'vol_db': v, 'laco': False} for s, t, v in toque.get(ch, [])]
    for nome, L in (('falas', FALAS), ('sobre', SOBRE)):
        for t, o in L:
            if a / FPS - 1e-6 <= t < b / FPS - 1e-6: p.setdefault(nome, []).append({**o, 'ini': round(t - a / FPS, 3)})
    for t, f, so in SILENCIO:
        if a / FPS <= t < b / FPS: p['silencio'] = {'ini': round(t - a / FPS, 3), 'dur': round(f - t, 3), 'so': so}
    caps.setdefault(x['cap'], []).append(p); tabela.append({'n': n + 1, 'cap': x['cap'], 'seq': x['seq'], 'chave': ch, 'arquivo': arq + '.mp4' if p['fonte']['tipo'] == 'video' else None, 'usa_de_s': ini, 'ini': round(a / FPS, 3), 'dur': round((b - a) / FPS, 3), 'quadro_ini': a, 'quadros': b - a, 'quadros_minimos_do_clipe': round(ini * FPS) + b - a + SOBRA if p['fonte']['tipo'] == 'video' else None, 'entra': p['passagem']})
assert sum(len(p.get('falas', [])) for P in caps.values() for p in P) == len(FALAS) and sum(len(p.get('sobre', [])) for P in caps.values() for p in P) == len(SOBRE) and not ENTRA, ENTRA
filme = {'fps': FPS, 'largura': 1920, 'altura': 1080, 'fim': 'escuro:1.6', 'trilha': {'arq': 'trilha_som_v9.wav', 'vol_db': 0, 'abaixa_db': 0}, 'capitulos': []}
for cid, P in caps.items():
    c = next(c for c in base.CAPS if c['id'] == cid); k0 = next(x['ini'] for x in CORTES if x['cap'] == cid); C = {'id': cid, 'titulo': c['titulo'], 'ano_de': c['ano_de'], 'ano_ate': c['ano_ate'], 'planos': P}
    if cid == '01': C['musica'] = [{'arq': m['arq'], 'vol_db': m['vol_db'], 'ini': round(m['_t'] - k0, 2), 'fim': round(m['_f'] - k0, 2)} for m in MUSICA]
    filme['capitulos'].append(C)
json.dump(filme, open(SAI, 'w'), ensure_ascii=False, separators=(',', ':'))
if TAB: json.dump({'fps': FPS, 'total_s': Q[-1] / FPS, 'total_quadros': Q[-1], 'sobra_quadros': SOBRA, 'cortes': tabela, 'falas': [{'ini': round(t, 3), 'fim': round(t + o['dur'], 3), 'quem': o['quem'], 'arq': o['arq']} for t, o in FALAS], 'telas': [{'ini': round(t, 3), 'tipo': o['tipo'], 'o_que': o.get('texto') or o.get('virou') or o.get('antes') or o.get('nome') or o.get('deusa') or '', 'vira_em': round(t + o['vira'] - .25, 3) if o.get('vira') else None} for t, o in sorted(SOBRE, key=lambda z: z[0])], 'silencios': [[round(a, 2), round(b, 2)] for a, b, _ in SILENCIO]}, open(TAB, 'w'), ensure_ascii=False, indent=1)
if ZVOZ:
    with zipfile.ZipFile(ZVOZ, 'w', zipfile.ZIP_STORED) as z: [z.write(p, n) for n, p in sorted(VOZ.items())]
for x in tabela: print(f"{x['n']:2d} {x['cap']} {x['ini']:8.3f} {x['dur']:7.3f} {x['quadros']:4d}q  {x['chave']:<20} {x['entra']}")
print(f'total {Q[-1] / FPS:.3f} s, {Q[-1]} quadros, {len(FALAS)} falas; faltam {len(falta)} clipes:', ' '.join(falta))
