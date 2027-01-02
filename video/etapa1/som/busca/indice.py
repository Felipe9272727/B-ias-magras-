# Monta a lista de texto (sem audio) dos sons livres do Freesound que existem no espelho publico benjamin-paine/freesound-laion-640k.
# So entram CC0 e CC BY. Saida: indice.tsv.gz  id licenca arquivo grupo linha autor titulo tags descricao
import sys, io, json, gzip, time, threading, requests, concurrent.futures as cf
import pyarrow.parquet as pq
DS = 'benjamin-paine/freesound-laion-640k'
LIC = ['CC0', 'CC BY 4.0', 'CC BY 3.0', 'NC3', 'NC4', 'S+']
loc = threading.local()

def sessao():
    if not hasattr(loc, 's'): loc.s = requests.Session()
    return loc.s

class Remoto(io.RawIOBase):
    "arquivo lido por pedacos, com folga para juntar leituras vizinhas"
    def __init__(s, nome, tam):
        s.url = f'https://huggingface.co/datasets/{DS}/resolve/main/{nome}'; s.tam = tam; s.p = 0; s.bl = []
    def seekable(s): return True
    def readable(s): return True
    def seek(s, o, w=0): s.p = o if w == 0 else s.p + o if w == 1 else s.tam + o; return s.p
    def tell(s): return s.p
    def size(s): return s.tam
    def pega(s, a, n):
        for i, d in s.bl:
            if i <= a and a + n <= i + len(d): return d[a - i:a - i + n]
        b = min(s.tam, a + max(n, 400_000)); a0 = a
        if a > s.tam - 400_000: a0 = max(0, s.tam - 400_000); b = s.tam
        for k in range(6):
            try:
                r = sessao().get(s.url, headers={'Range': f'bytes={a0}-{b-1}'}, timeout=60)
                if r.status_code == 206: s.url = r.url if 'huggingface.co/datasets' not in r.url else s.url; break
            except requests.RequestException: pass
            time.sleep(3 * (k + 1))
        else: raise IOError('sem resposta')
        s.bl = s.bl[-3:] + [(a0, r.content)]
        return r.content[a - a0:a - a0 + n]
    def read(s, n=-1):
        if n < 0: n = s.tam - s.p
        d = s.pega(s.p, n); s.p += len(d); return d
    def readinto(s, b): d = s.read(len(b)); b[:len(d)] = d; return len(d)

def um(f):
    nome, tam = f; fora = []
    p = pq.ParquetFile(Remoto(nome, tam))
    for g in range(p.num_row_groups):
        t = p.read_row_group(g, columns=['title', 'description', 'tags', 'username', 'freesound_id', 'license']).to_pylist()
        for i, r in enumerate(t):
            if r['license'] in (0, 1, 2):
                l = lambda x: ' '.join((x or '').split())
                fora.append('\t'.join([str(r['freesound_id']), LIC[r['license']], nome[5:-8], str(g), str(i), l(r['username']), l(r['title'])[:120], ','.join(r['tags'] or [])[:200], l(r['description'])[:400]]))
    return fora

def tudo():
    arq = []; u = f'https://huggingface.co/api/datasets/{DS}/tree/main/data?limit=1000'
    while u:
        r = requests.get(u, timeout=60); r.raise_for_status(); arq += [(x['path'], x['size']) for x in r.json()]; u = r.links.get('next', {}).get('url')
    print(len(arq), 'arquivos', flush=True); t0 = time.time(); falha = []; n = 0
    with gzip.open(sys.argv[1], 'wt') as s, cf.ThreadPoolExecutor(40) as ex:
        fu = {ex.submit(um, a): a for a in arq}
        for k, x in enumerate(cf.as_completed(fu)):
            try: L = x.result(); s.write('\n'.join(L) + '\n'); n += len(L)
            except Exception as e: falha.append((fu[x][0], repr(e)[:120]))
            if k % 200 == 0: print(k, n, int(time.time() - t0), 's', flush=True)
    print('total', n, 'falhas', len(falha), falha[:5])

if __name__ == '__main__': tudo()
