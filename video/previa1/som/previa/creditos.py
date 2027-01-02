# creditos.py <biblioteca> <fichas> <saida>: creditos so do que toca de verdade na trilha
import sys, json, os, collections
bib, fi, sai = sys.argv[1:4]; I = {a['arquivo']: a for a in json.load(open(bib + '/indice.json'))['sons']}; EV = json.load(open(sai + '/trilha_eventos.json'))['eventos']; MU = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/musica_fontes.json')); U = collections.OrderedDict()
for e in EV:
    for a in ([e['arquivo'], e['arquivo'].replace('_D.wav', '_E.wav')] if e['pista'] != 'musica' else []):
        if a in I: U.setdefault(I[a]['origem'], dict(I[a], n=0, fam=[])); u = U[I[a]['origem']]; u['n'] += 1; u['fam'] += [I[a]['familia']] * (I[a]['familia'] not in u['fam']); break
LIC = {'CC0': ('CC0 1.0', 'https://creativecommons.org/publicdomain/zero/1.0/'), 'CC BY 4.0': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'), 'CC BY 3.0': ('CC BY 3.0', 'https://creativecommons.org/licenses/by/3.0/')}
t = lambda u: u['titulo'].strip().rstrip('.'); pag = lambda i, u: f'https://freesound.org/people/{u["autor"].replace(" ", "%20")}/sounds/{i}/'
L = ['# Créditos do som da prévia (2 min 36 s)', '', 'Todo som de natureza, bicho, pálpebra, tambor e contrabaixo é gravação de verdade. Foram cortados, limpos e nivelados. Só está aqui o que toca na trilha.', '', '## Música', '']
L += [f'- "{m["titulo"]}", de {m["autor"]} ({m["pagina"]}), licença [{m["licenca"]}]({m["licenca_url"]}). Trecho cortado, com volume variando.' for m in MU] or ['- nenhuma']
L += ['', '## Sons', '', '| Número | Som | Autor | Licença | Usado como |', '|---|---|---|---|---|'] + [f'| {i} | [{t(u)}]({pag(i, u)}) | {u["autor"]} | [{LIC[u["licenca"]][0]}]({LIC[u["licenca"]][1]}) | {", ".join(u["fam"])} |' for i, u in U.items()]
L += ['', '## Texto pronto para a descrição', '', *[f'Música: "{m["titulo"]}", {m["autor"]}, {m["licenca"]} ({m["licenca_url"]})' for m in MU], 'Sons com crédito obrigatório: ' + '; '.join(f'"{t(u)}", {u["autor"]} (freesound.org/s/{i}), {u["licenca"]}' for i, u in U.items() if u['licenca'] != 'CC0') + '.', 'Sons de domínio público (CC0), por cortesia: ' + ', '.join(dict.fromkeys(u['autor'] for u in U.values() if u['licenca'] == 'CC0')) + ' (freesound.org).']
open(sai + '/creditos_som_previa.md', 'w').write('\n'.join(L) + '\n'); print('creditos', len(U), 'sons e', len(MU), 'musicas')
