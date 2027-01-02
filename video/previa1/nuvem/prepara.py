# Junta tudo o que o filme pede e deixa pronto para render e som.
# Uso: python3 nuvem/prepara.py pedido.json pasta_de_saida      (roda dentro de video/previa1, com GH_TOKEN)
# Procura cada arquivo nos releases: primeiro solto, com o nome exato; depois dentro dos zips (o mais novo ganha).
import hashlib, json, os, re, shutil, subprocess, sys, time, zipfile
REPO = os.environ.get('GITHUB_REPOSITORY', 'Felipe9272727/B-ias-magras-'); CASA = 'previa1-insumos'
EXTRAS = {'especies-insumos': ['voz.zip'], 'etapa1-insumos': ['som_biblioteca_v2.zip']}      # voz antiga e biblioteca de sons com crédito
ped = json.load(open(sys.argv[1])); S = sys.argv[2]; T0 = time.time(); B = 'baixados'; os.makedirs(B, exist_ok=True); avisos, faltam = [], []
for d in ('imagens', 'videos', 'prof', 'mapa', 'voz', 'sons', 'musica'): os.makedirs(f'{S}/{d}', exist_ok=True)
diz = lambda *a: print(f'[{time.time()-T0:5.1f}s]', *a, flush=True)

def roda(c, **k): return subprocess.run(c, capture_output=True, text=True, **k)
def lista(tag):
    r = roda(['gh', 'release', 'view', tag, '-R', REPO, '--json', 'assets'])
    return {a['name']: a for a in json.loads(r.stdout)['assets']} if r.returncode == 0 else {}
def baixa(tag, nome):
    d = f'{B}/{tag}'; os.makedirs(d, exist_ok=True); p = f'{d}/{nome}'
    if not os.path.exists(p):
        r = roda(['gh', 'release', 'download', tag, '-R', REPO, '-p', nome, '-D', d, '--clobber'])
        if r.returncode: avisos.append(f'não baixei {tag}/{nome}: {r.stderr.strip()[:120]}'); return None
    return p
ATIVOS = {CASA: lista(CASA), **{t: lista(t) for t in EXTRAS}}; ZIPS = None
def zips():
    global ZIPS
    if ZIPS is None:
        ZIPS = []; L = [(CASA, a) for a in sorted(ATIVOS[CASA].values(), key=lambda a: a['updatedAt'], reverse=True) if a['name'].endswith('.zip') and not re.match(r'(mapa|prof)_', a['name'])]
        L += [(t, ATIVOS[t][n]) for t, ns in EXTRAS.items() for n in ns if n in ATIVOS[t]]
        for t, a in L:
            p = baixa(t, a['name'])
            if p:
                z = zipfile.ZipFile(p); ZIPS.append((a['name'], z, {os.path.basename(n): n for n in z.namelist() if not n.endswith('/')}))
        diz('zips:', [z[0] for z in ZIPS])
    return ZIPS
def pega(nome, pasta, outros=()):
    destino = f'{S}/{pasta}/{nome}'
    if os.path.exists(destino): return destino
    base = os.path.splitext(nome)[0]; tenta = [nome] + [base + e for e in outros]
    for n in tenta:
        if n in ATIVOS[CASA]:
            p = baixa(CASA, n)
            if p: shutil.copy(p, f'{S}/{pasta}/{n}'); return f'{S}/{pasta}/{n}'
    for n in tenta:
        for zn, z, idx in zips():
            if n in idx: open(f'{S}/{pasta}/{n}', 'wb').write(z.read(idx[n])); return f'{S}/{pasta}/{n}'
    return None
def dur(p): return float(roda(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).stdout.strip() or 0)

filme = json.load(open(ped['filme'])); caps = ped.get('capitulos') or 'todos'; caps = caps if isinstance(caps, str) else ','.join(map(str, caps))
if ped.get('ate_plano'):                                                 # trecho solto: o último capítulo pedido para depois deste plano
    c = [c for c in filme['capitulos'] if caps == 'todos' or c['id'] in caps.split(',')][-1]; i = [p.get('chave') for p in c['planos']].index(ped['ate_plano']); c['planos'] = c['planos'][:i + 1]; filme['fim'] = ped.get('fim') or filme.get('fim')
    ped['filme'] = f'{S}/filme_cortado.json'; json.dump(filme, open(ped['filme'], 'w'), ensure_ascii=False)
def linha(durj=''):
    r = roda(['node', 'nuvem/linha.mjs', ped['filme'], f'{S}/linha.json', caps, durj, str(ped.get('altura') or ''), str(ped.get('fps') or '')])
    if r.returncode: sys.exit('linha.mjs: ' + r.stderr[-1500:])
    return json.load(open(f'{S}/linha.json')), r.stdout
L, _ = linha()
# voz primeiro: as durações mandam no tempo do filme
ds = {}
for a in L['arquivos']['voz']:
    p = pega(a, 'voz')
    if p: ds[a] = round(dur(p), 4)
    else: faltam.append(('voz', a))
json.dump(ds, open(f'{S}/duracoes.json', 'w')); L, txt = linha(f'{S}/duracoes.json'); diz(txt.strip())
for a in L['arquivos']['imagens']:
    p = pega(a, 'imagens', ('.jpg', '.png', '.webp', '.jpeg'))
    if not p: faltam.append(('imagens', a))
    elif os.path.basename(p) != a: shutil.copy(p, f'{S}/imagens/{a}')
for a in L['arquivos']['videos']:
    if not pega(a, 'videos'): faltam.append(('videos', a))
CAT = json.load(open('dados/catalogo_som.json')) if os.path.exists('dados/catalogo_som.json') else {}
def web(a, pasta):                                                       # som e música com endereço público anotado no catálogo (com autor e licença)
    c = CAT.get(a) or CAT.get(os.path.splitext(a)[0])
    if not c or not c.get('url'): return None
    d = f'{S}/{pasta}/{a}'; r = roda(['curl', '-sfL', '--retry', '4', '--retry-delay', '3', '-A', 'Mozilla/5.0', '-o', d, c['url']])
    return d if r.returncode == 0 and os.path.getsize(d) > 5000 else (avisos.append(f'não baixei {a} do endereço do catálogo') or None)
for pasta, L_ in (('sons', L['arquivos']['sons']), ('musica', L['arquivos']['musica'])):
    for a in L_:
        b = os.path.splitext(a)[0]
        if pega(a, pasta, ('.wav', '.mp3', '.ogg', '.flac', '.m4a')): continue
        e, d = pega(b + '_E.wav', pasta), pega(b + '_D.wav', pasta)      # gravação em estéreo guardada em dois arquivos
        if not (e and d) and not web(a, pasta): faltam.append((pasta, a))
diz('arquivos:', {k: len(v) for k, v in L['arquivos'].items()}, 'faltam:', faltam)

# imagem que falta: no rascunho entra um cartão com o nome; na entrega o processo para
if faltam:
    from PIL import Image, ImageDraw
    for pasta, a in faltam:
        if pasta == 'imagens':
            im = Image.new('RGB', (1672, 941), (38, 44, 48)); d = ImageDraw.Draw(im)
            for x in range(-941, 1672, 46): d.line([(x, 941), (x + 941, 0)], fill=(46, 53, 58), width=10)
            d.text((60, 60), f'FALTA A IMAGEM {a}', fill=(235, 225, 205), font_size=46); im.save(f'{S}/imagens/{a}', 'JPEG' if a.lower().endswith(('jpg', 'jpeg')) else None)
    if ped.get('estrito'): json.dump({'faltam': faltam, 'avisos': avisos + L['avisos']}, open(f'{S}/relatorio.json', 'w'), ensure_ascii=False, indent=1); sys.exit(f'faltam arquivos: {faltam}')
# plano de vídeo sem o arquivo: vira cartão também
semv = {a for p, a in faltam if p == 'videos'}
for p in L['planos']:
    if p['fonte']['tipo'] == 'video' and p['fonte']['arq'] in semv:       # só para conferir o tempo: quadro preto com o nome da chave
        v = f"{S}/videos/{p['fonte']['arq']}"                              # é vídeo de verdade, com o número do quadro: confere também o caminho dos clipes
        if not os.path.exists(v):
            os.makedirs(f'{S}/videos', exist_ok=True); t = f"drawtext=text='{os.path.splitext(p['fonte']['arq'])[0]}   %{{n}}':fontcolor=0x999999:fontsize=40:x=(w-tw)/2:y=(h-th)/2"
            r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=black:s=1280x720:r=30:d=18', '-vf', t, '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', v], capture_output=True, text=True)
            if r.returncode: sys.exit('não fiz o quadro preto: ' + r.stderr[:400])
# clipes de 540p ou 720p: já saem daqui no tamanho do filme, ampliados com Lanczos
# clipes: lê com a matriz de cor em que foram gravados (sem etiqueta = bt601, o padrão do ffmpeg), aplica a tabela de cor do filme e grava em bt709 com etiqueta
import gzip
feitos = {}; larg, alt = L['largura'], L['altura']
for p in L['planos']:
    f = p['fonte']
    if f['tipo'] != 'video' or f['arq'] in semv or f['arq'] in feitos: continue
    v = f"{S}/videos/{f['arq']}"; tem = json.loads(roda(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=color_space,color_range,nb_read_packets', '-of', 'json', v]).stdout)['streams'][0]
    mat = f.get('matriz') or ('bt709' if tem.get('color_space') == 'bt709' else 'bt601'); faixa = 'pc' if tem.get('color_range') == 'pc' else 'tv'; cor = f.get('cor'); lut = ''
    if cor:
        if not os.path.exists(f'{B}/{cor}'): open(f'{B}/{cor}', 'wb').write(gzip.open(f'dados/{cor}.gz').read())
        lut = f'lut3d=file={B}/{cor}:interp=tetrahedral,'
    r = roda(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', v, '-an', '-vf', f'scale=in_color_matrix={mat}:in_range={faixa}:flags=lanczos+accurate_rnd+full_chroma_int,format=gbrp16le,{lut}scale=w={larg}:h={alt}:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '8', '-g', '15', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', v + '.n.mp4'])
    if r.returncode: sys.exit(f"não tratei o clipe {f['arq']}: {r.stderr[:400]}")
    n = json.loads(roda(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'json', v + '.n.mp4']).stdout)['streams'][0]['nb_read_packets']
    if n != tem['nb_read_packets']: sys.exit(f"o clipe {f['arq']} mudou de {tem['nb_read_packets']} para {n} quadros no tratamento")
    os.replace(v + '.n.mp4', v); feitos[f['arq']] = (mat, cor, n)
diz('clipes tratados (matriz, cor, quadros):', feitos)
if L.get('trilha') and not pega(L['trilha']['arq'], 'sons'): avisos.append('a trilha do SOM ainda não chegou: usei os sons de reserva'); L['trilha'] = None

# mapa em relevo
if any(p['fonte']['tipo'] == 'tela' and p['fonte'].get('tela') == 'mapa' for p in L['planos']):
    z = baixa(CASA, 'mapa_v1.zip')
    if not z: sys.exit('o filme usa o mapa, mas mapa_v1.zip não está no release')
    zipfile.ZipFile(z).extractall(f'{S}/mapa'); ix = json.load(open(f'{S}/mapa/indice.json')); L['mapas'] = ix if isinstance(ix, list) else [ix[str(k)] if str(k) in ix else ix[k] for k in sorted(ix, key=int)]

# profundidade e recorte do bicho, só das fotos que a câmera atravessa; o que já foi calculado vem do zip
usa = sorted({p['fonte']['arq'] for p in L['planos'] if p['fonte']['tipo'] == 'imagem' and p['profundidade'] > 0} | set(L['arquivos'].get('corpos', []))); prof = {}
if usa and ped.get('profundidade', True):
    cache, zp = {}, baixa(CASA, 'prof_v1.zip') if 'prof_v1.zip' in ATIVOS[CASA] else None; os.makedirs('prof_cache', exist_ok=True)
    if zp: zipfile.ZipFile(zp).extractall('prof_cache')
    if os.path.exists('prof_cache/prof.json'): cache = json.load(open('prof_cache/prof.json'))
    novos = []
    for a in usa:
        h = hashlib.sha1(open(f'{S}/imagens/{a}', 'rb').read()).hexdigest()[:16]; prof[a] = h
        if h not in cache or not os.path.exists(f'prof_cache/{h}.png'): novos.append((a, h))
    diz(f'profundidade: {len(usa)} fotos, {len(novos)} novas')
    if novos:
        json.dump(novos, open('novos.json', 'w')); r = subprocess.run([sys.executable, 'nuvem/profundidade.py', f'{S}/imagens', 'prof_cache', 'novos.json'])
        if r.returncode: avisos.append('a profundidade falhou: as fotos andam sem separação de planos')
        cache = json.load(open('prof_cache/prof.json')) if os.path.exists('prof_cache/prof.json') else cache
        with zipfile.ZipFile('prof_v1.zip', 'w', zipfile.ZIP_STORED) as z:
            for f in sorted(os.listdir('prof_cache')): z.write(f'prof_cache/{f}', f)
        r = roda(['gh', 'release', 'upload', CASA, 'prof_v1.zip', '-R', REPO, '--clobber']); diz('guardei o cache de profundidade', r.stderr.strip()[:100])
    prof = {a: {**cache[h]} for a, h in prof.items() if h in cache and (shutil.copy(f'prof_cache/{h}.png', f'{S}/prof/{os.path.splitext(a)[0]}.png') or True)}
L['ganho'] = ped.get('ganho'); L['prof'] = prof; L['avisos'] += avisos + [f'falta {p}: {a}' for p, a in faltam]; json.dump(L, open(f'{S}/linha.json', 'w'), ensure_ascii=False)
json.dump({'faltam': faltam, 'avisos': L['avisos'], 'dur': L['dur'], 'total': L['total'], 'falado': L['falado']}, open(f'{S}/relatorio.json', 'w'), ensure_ascii=False, indent=1)

# divide em pedaços: no máximo 8 máquinas, e nenhuma com menos de ~20 s de filme
n = max(1, min(int(ped.get('maquinas', 8)), 8, max(1, round(L['total'] / (L['fps'] * float(ped.get('seg_por_maquina', 14))))))); cortes = [round(L['total'] * i / n) for i in range(n + 1)]
partes = [{'n': f'{i:02d}', 'a': cortes[i], 'b': cortes[i + 1] - 1} for i in range(n)]
if os.environ.get('GITHUB_OUTPUT'):
    with open(os.environ['GITHUB_OUTPUT'], 'a') as f: f.write(f"partes={json.dumps(partes)}\nmodo={ped.get('modo', 'video')}\n")
diz('pedaços:', partes, '\navisos:', *(['\n  ' + a for a in L['avisos']] or ['nenhum']))
