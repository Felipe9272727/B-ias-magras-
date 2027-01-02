# credita.py <indice.json> <fichas.json> <escolha.json> <creditos.md>: lista de creditos a partir do que entrou de verdade na biblioteca
import sys, json, collections
ix, fi, es, sai = sys.argv[1:5]; I = json.load(open(ix))['sons']; F = json.load(open(fi)); E = json.load(open(es)); U = collections.OrderedDict()
for a in I: U.setdefault(a['origem'], collections.Counter())[a['familia']] += 1
LIC = {'CC0': ('CC0 1.0', 'https://creativecommons.org/publicdomain/zero/1.0/'), 'CC BY 4.0': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'), 'CC BY 3.0': ('CC BY 3.0', 'https://creativecommons.org/licenses/by/3.0/')}
pag = lambda i: F[i].get('pagina') or f'https://freesound.org/people/{F[i]["autor"]}/sounds/{i}/'; tit = lambda i: F[i]['titulo'].strip().rstrip('.'); li = lambda i: '[{}]({})'.format(*LIC[F[i]['licenca']])
L = ['# Créditos do som da Etapa 1', '', E['intro'], '', '## O que entrou na biblioteca', '', '| Número | Som | Autor | Licença | Usado em (arquivos) | De onde baixei |', '|---|---|---|---|---|---|']
for i, c in U.items(): L.append(f'| {i} | [{tit(i)}]({pag(i)}) | {F[i]["autor"]} | {li(i)} | {", ".join(f"{k} ({n})" for k, n in c.items())} | {"prévia pública em MP3" if "cdn.freesound" in F[i].get("arquivo", "") else "cópia sem perda"} |')
L += ['', '## Texto pronto para a descrição do vídeo', '', 'Obrigatório (CC BY pede crédito). Todos foram cortados, limpos e tiveram o volume ajustado:', '']
L += [f'- "{tit(i)}", de {F[i]["autor"]} (freesound.org/s/{i}), {F[i]["licenca"]} ({LIC[F[i]["licenca"]][1][8:]})' for i in U if F[i]['licenca'] != 'CC0'] or ['- nenhum']
L += ['', 'Opcional, por educação (CC0 não exige): ' + ', '.join(dict.fromkeys(F[i]['autor'] for i in U if F[i]['licenca'] == 'CC0')) + ' (freesound.org).', '', '## Candidatos por tipo e por que o escolhido ganhou', '', E['como'], '']
for t in E['tipos']:
    L += [f'### {t["nome"]}', '', '| Número | Som | Licença | O que medi | Decisão |', '|---|---|---|---|---|'] + [f'| {i} | [{tit(i)}]({pag(i)}), {F[i]["autor"]} | {F[i]["licenca"]} | {m} | {d} |' for i, m, d in t['c']] + ['', t.get('nota', ''), '']
open(sai, 'w').write('\n'.join(L).rstrip() + '\n'); print('creditos:', len(U), 'sons,', sum(F[i]['licenca'] != 'CC0' for i in U), 'com credito obrigatorio')
