# baixa.py <indice.tsv.gz> <pasta> <lista.txt>: traz do espelho publico o FLAC de cada id da lista e grava fichas.json
import sys, gzip, json, time, os, requests, concurrent.futures as cf
import pyarrow.parquet as pq
from indice import Remoto, DS
ind, pasta, lista = sys.argv[1:4]; os.makedirs(pasta, exist_ok=True)
quer = {}
for l in open(lista):
    p = l.split('#')[0].split()
    for i in p[1:]: quer[i] = p[0]
ficha = {}
for l in gzip.open(ind, 'rt'):
    r = l.rstrip('\n').split('\t')
    if r[0] in quer and r[0] not in ficha: ficha[r[0]] = dict(id=r[0], familia=quer[r[0]], licenca=r[1], arquivo=r[2], grupo=int(r[3]), linha=int(r[4]), autor=r[5], titulo=r[6], etiquetas=r[7], descricao=r[8], pagina=f'https://freesound.org/people/{r[5]}/sounds/{r[0]}/')
arq = []; u = f'https://huggingface.co/api/datasets/{DS}/tree/main/data?limit=1000'
while u:
    r = requests.get(u, timeout=60); r.raise_for_status(); arq += [(x['path'], x['size']) for x in r.json()]; u = r.links.get('next', {}).get('url')
arq.sort(); usa = {f['arquivo'].split('-')[0] for f in ficha.values()}
def linhas(a): m = pq.ParquetFile(Remoto(*a)).metadata; return a[0][5:-8], [m.row_group(g).num_rows for g in range(m.num_row_groups)]
with cf.ThreadPoolExecutor(40) as ex: G = dict(ex.map(linhas, [a for a in arq if a[0][5:].split('-')[0] in usa]))
ini, soma = {}, {}
for n in sorted(G): p = n.split('-')[0]; ini[n] = soma.get(p, 0); soma[p] = ini[n] + sum(G[n])
print('linhas', soma, flush=True)
def um(f):
    s = f'{pasta}/{f["id"]}.flac'
    if os.path.exists(s): return f['id'], 'ja tinha'
    o = ini[f['arquivo']] + sum(G[f['arquivo']][:f['grupo']]) + f['linha']; er = ''
    for k in range(8):
        try:
            r = requests.get('https://datasets-server.huggingface.co/rows', params=dict(dataset=DS, config='default', split=f['arquivo'].split('-')[0], offset=o, length=1), timeout=90)
            if r.ok:
                x = r.json()['rows'][0]['row']
                if str(x['freesound_id']) != f['id']: return f['id'], f'LINHA ERRADA veio {x["freesound_id"]}'
                d = requests.get(x['audio'][0]['src'], timeout=180); d.raise_for_status(); open(s, 'wb').write(d.content); return f['id'], f'{len(d.content) / 1e6:.1f} MB'
            er = f'{r.status_code} {r.text[:80]}'
        except Exception as e: er = repr(e)[:90]
        time.sleep(4 + 6 * k)
    return f['id'], 'FALHOU ' + er
with cf.ThreadPoolExecutor(6) as ex:
    for i, r in ex.map(um, ficha.values()): print(i, quer[i], r, flush=True)
json.dump(ficha, open(f'{pasta}/fichas.json', 'w'), ensure_ascii=False, indent=1)
