# junta_bib.py <biblioteca nova> <biblioteca velha> <saida>: uma pasta so, um indice so (familia repetida: vale a da nova)
import sys, json, os, shutil
n, v, s = sys.argv[1:4]; A, B = (json.load(open(f'{p}/indice.json')) for p in (n, v)); F = {x['familia'] for x in A['sons']}; L = []
for p, I in ((n, A['sons']), (v, [x for x in B['sons'] if x['familia'] not in F])):
    for x in I: os.makedirs(os.path.dirname(f'{s}/{x["arquivo"]}'), exist_ok=True); shutil.copy(f'{p}/{x["arquivo"]}', f'{s}/{x["arquivo"]}'); L.append(x)
json.dump({**B, 'sons': L}, open(f'{s}/indice.json', 'w'), ensure_ascii=False, indent=1); print('biblioteca junta:', len(L), 'arquivos,', len({x['familia'] for x in L}), 'familias')
