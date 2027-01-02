# Junta os pedaços, põe o som e confere tudo. Uso: python3 junta.py linha.json pasta_dos_pedacos som.wav som_rel.json pasta_de_saida nome
import glob, json, os, re, subprocess, sys
L = json.load(open(sys.argv[1])); PED, SOM, SREL, OUT, NOME = sys.argv[2:7]; fps = L['fps']; os.makedirs(OUT, exist_ok=True); erros, R = [], {}
def roda(c): return subprocess.run(c, capture_output=True, text=True)
partes = sorted(glob.glob(f'{PED}/**/parte_*.mp4', recursive=True)); info = [json.load(open(p + '.json')) for p in partes]; esperado = 0
for p, i in zip(partes, info):
    if i['a'] != esperado: erros.append(f'buraco antes de {os.path.basename(p)}: esperava o quadro {esperado}, começa em {i["a"]}')
    n = int(roda(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p]).stdout.strip().strip(',') or 0)
    if n != i['b'] - i['a'] + 1: erros.append(f'{os.path.basename(p)} tem {n} quadros, devia ter {i["b"] - i["a"] + 1}')
    esperado = i['b'] + 1
if esperado != L['total']: erros.append(f'faltam quadros: {esperado} de {L["total"]}')
open('lista.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\nduration {(i['b'] - i['a'] + 1) / fps:.6f}\n" for p, i in zip(partes, info))); filme = f'{OUT}/{NOME}.mp4'
r = roda(['ffmpeg', '-v', 'warning', '-y', '-f', 'concat', '-safe', '0', '-i', 'lista.txt', '-i', SOM, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-movflags', '+faststart', filme])
if r.returncode or not os.path.exists(filme): sys.exit('não juntou: ' + r.stderr[-800:])
if r.stderr.strip(): R['ffmpeg'] = r.stderr.strip()[-400:]
T = [float(x) for x in re.findall(r'[\d.]+', roda(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', filme]).stdout)]; passos = [b - a for a, b in zip(T, T[1:])]; ruim = [i for i, d in enumerate(passos) if abs(d - 1 / fps) > .0015]
R['quadros'] = [len(T), L['total']]; R['quadros_fora_de_hora'] = len(ruim)
if len(T) != L['total']: erros.append(f'o filme tem {len(T)} quadros, devia ter {L["total"]}')
if ruim: erros.append(f'{len(ruim)} quadros fora de hora, o primeiro em {T[ruim[0]]:.2f} s')
D = json.loads(roda(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,duration,width,height,color_space,color_range,bit_rate:format=duration,size', '-of', 'json', filme]).stdout); dv, da = [float(s['duration']) for s in D['streams']]; R['duracao'] = {'video': dv, 'audio': da, 'esperada': L['dur']}; R['tamanho_mb'] = round(int(D['format']['size']) / 1e6, 1); R['video'] = D['streams'][0]
if abs(dv - da) > .06: erros.append(f'imagem com {dv:.2f} s e som com {da:.2f} s')
e = roda(['ffmpeg', '-hide_banner', '-nostats', '-i', filme, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr; m = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); pk = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e); R['lufs'], R['pico_real_dbtp'] = float(m[-1]), float(pk[-1]) if pk else None
if abs(R['lufs'] + 14) > .8: (L['avisos'] if L.get('ganho') is not None else erros).append(f"volume do filme em {R['lufs']} LUFS")
if R['pico_real_dbtp'] is not None and R['pico_real_dbtp'] > -.5: erros.append(f"pico em {R['pico_real_dbtp']} dBTP")
e = roda(['ffmpeg', '-hide_banner', '-nostats', '-i', filme, '-vn', '-af', 'silencedetect=noise=-62dB:d=0.35', '-f', 'null', '-']).stderr; A = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', e)]; B = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]; mudo = [(a, b) for a, b in zip(A, B + [dv]) if not any(x - .6 <= a and b <= y + 1.2 for x, y, _ in L['silencios']) and a < dv - .7]; R['silencios_nao_pedidos'] = mudo
if mudo: erros.append(f'som sumiu sem o roteiro pedir em {mudo[:4]}')
e = roda(['ffmpeg', '-hide_banner', '-nostats', '-i', filme, '-an', '-vf', 'scale=480:-2,blackdetect=d=0.5:pix_th=0.05', '-f', 'null', '-']).stderr; R['preto'] = re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', e)
pede = [(p['ini'] - .2, p['ini'] + p['passagem']['seg'] + .2) for p in L['planos'] if p['passagem']['tipo'] in ('escuro', 'palpebra')] + [(o['t'] - .3, o['t'] + o['dur'] + .3) for o in L['sobre'] if o['tipo'] == 'preto'] + ([(L['dur'] - L['fim'] - .3, L['dur'] + 1)] if L.get('fim') else [])      # preto que o roteiro pediu não é erro
R['preto_pedido'] = [q for q in R['preto'] if any(x <= float(q[0]) and float(q[1]) <= y for x, y in pede)]; R['preto'] = [q for q in R['preto'] if q not in R['preto_pedido']]
if R['preto']: erros.append(f'tela preta em {R["preto"][:4]}')
R['render'] = {'pedacos': len(info), 'pior_seg': max(i['seg'] for i in info), 'soma_seg': round(sum(i['seg'] for i in info)), 'quadros_por_segundo_por_maquina': round(sum(i['b'] - i['a'] + 1 for i in info) / sum(i['seg'] for i in info), 2)}; R['som'] = {k: v for k, v in json.load(open(SREL)).items() if k != 'voz'}; R['avisos'] = L['avisos'] + R['som'].pop('avisos', []); R['erros'] = erros
# folha de quadros: um a cada N segundos
os.makedirs('quadros', exist_ok=True); passo = max(1.0, dv / 48); n = int(dv / passo)
for i in range(n): t = (i + .5) * passo; roda(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', filme, '-frames:v', '1', '-vf', 'scale=640:-2', '-q:v', '3', f'quadros/{t:07.2f}s.jpg'])
json.dump(R, open(f'{OUT}/{NOME}_conferencia.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(R, ensure_ascii=False, indent=1)); print('CONFERENCIA:', 'TUDO CERTO' if not erros else erros); sys.exit(4 if erros else 0)
