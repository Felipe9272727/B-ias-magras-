import urllib.request, urllib.parse, json, time, os, subprocess
from PIL import Image, ImageDraw
S = os.environ['SAIDA']; PH = os.environ['PH']; UA = {'User-Agent': 'estudo-praia/1.0 (python urllib)'}
def api(q):
    for k in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q), headers=UA), timeout=40))
        except Exception as e: time.sleep(6 * (k + 1))
    return {}
def lista(d):
    for p in d.get('query', {}).get('pages', {}).values():
        if 'videoinfo' not in p: continue
        v = p['videoinfo'][0]; m = v.get('extmetadata', {}); yield p['title'][5:], v.get('width'), v.get('height'), round(v.get('duration', 0), 1), round(v.get('size', 0) / 1e6, 1), m.get('LicenseShortName', {}).get('value'), m.get('Artist', {}).get('value', '')[:80], v['url']
base = {'action': 'query', 'format': 'json', 'prop': 'videoinfo', 'viprop': 'url|size|extmetadata'}; vis = {}
for q in ['swash beach', 'waves sand foam', 'sea foam beach', 'black sand beach waves', 'wave shoreline sand close', 'surf beach waves slow', 'Brandung Strand Welle', 'olas playa', 'ondas praia', 'ocean wave washing sand']:
    for x in lista(api(dict(base, generator='search', gsrsearch=q + ' filetype:video', gsrnamespace=6, gsrlimit=40))):
        if x[0] not in vis: vis[x[0]] = x
    time.sleep(3)
print(len(vis), 'videos'); [print(x[:6]) for x in vis.values()]
fixos = ['File:Sunrise Glow Over Surf Beach with Pink Horizon and Vibrant Sand Tones.webm', 'File:Waves waving at Apollo Beach (Canaveral National Seashore, Florida, GEDC7077).webm', "File:Plage d'Isola Rossa - 2017 - vagues.webm", 'File:Seaside Beach - October 2022 - Sarah Stierch 05.webm', 'File:Seaside Beach - October 2022 - Sarah Stierch 04.webm', 'File:Ocean waves at Lækjavik beach, Iceland.webm']
E = {x[0]: x for x in lista(api(dict(base, titles='|'.join(fixos))))}
ruim = ('waterfall', 'wikipedia', 'nasa', 'turtle', 'bird', 'drone', 'aerial', 'penguin', 'dog', 'ship', 'submarine', 'surfing', 'people')
E.update({k: v for k, v in vis.items() if v[4] < 90 and v[3] > 5 and v[3] < 400 and not any(r in k.lower() for r in ruim)})
paineis = []
for k, v in list(E.items())[:34]:
    f = PH + '/v.bin'
    try: subprocess.run(['curl', '-fsSL', '--retry', '2', '-A', UA['User-Agent'], '-o', f, v[7]], check=True, timeout=240)
    except Exception as e: print('nao baixou', k); continue
    im = []
    for n, t in enumerate((.15, .5, .85)):
        q = f'{PH}/q{len(paineis)}_{n}.png'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(v[3] * t), '-i', f, '-frames:v', '1', '-vf', 'scale=300:-2', q])
        if os.path.exists(q): im.append(Image.open(q).convert('RGB'))
    if im: paineis.append((k, v, im))
    time.sleep(1.5)
H = 200; F = Image.new('RGB', (1840, H * -(-len(paineis) // 2)), (15, 15, 15)); d = ImageDraw.Draw(F)
for i, (k, v, im) in enumerate(paineis):
    x, y = i % 2 * 920, i // 2 * H
    for a, q in enumerate(im): q.thumbnail((300, H - 16)); F.paste(q, (x + a * 304, y + 15))
    d.text((x + 2, y + 1), f'{i}: {k[:95]} {v[3]}s {v[5]}', fill=(255, 225, 60))
F.save(S + '/videos.jpg', quality=86); json.dump({i: p[1] for i, p in enumerate(paineis)}, open(S + '/videos.json', 'w'), ensure_ascii=False, indent=0)
