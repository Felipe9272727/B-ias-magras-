# baixa do Poly Haven (CC0): python3 esp_baixa.py <pasta> hdri:nome tex:nome mod:nome ...
import json, os, sys, urllib.request as u
P = sys.argv[1]; UA = {'User-Agent': 'Mozilla/5.0'}
def pega(url, dest): os.makedirs(os.path.dirname(dest), exist_ok=True); os.path.exists(dest) or open(dest, 'wb').write(u.urlopen(u.Request(url, headers=UA), timeout=120).read())
for a in sys.argv[2:]:
    t, n = a.split(':'); f = json.load(u.urlopen(u.Request('https://api.polyhaven.com/files/' + n, headers=UA), timeout=60))
    if t == 'hdri': pega(f['hdri']['2k']['hdr']['url'], f'{P}/{n}.hdr')
    if t == 'tex':
        for k, s in (('Diffuse', 'cor'), ('nor_gl', 'rel'), ('Rough', 'asp'), ('Displacement', 'alt')): pega(f[k]['2k']['jpg']['url'], f'{P}/{n}_{s}.jpg')
    if t == 'mod':
        g = f['gltf']['1k']['gltf']; pega(g['url'], f'{P}/{n}/{n}.gltf')
        for k, v in g['include'].items(): pega(v['url'], f'{P}/{n}/{k}')
    print('ok', a, flush=True)
