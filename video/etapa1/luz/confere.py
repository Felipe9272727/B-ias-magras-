# confere.py: compara as fichas de duas máquinas (mesma pose, mesma luz, mesmas pedras, mesma imagem). Só Python puro: roda até no celular.
# uso: python3 confere.py pastaA pastaB     sai com código 1 se algo passar do limite
import glob, json, math, os, sys
A, B = sys.argv[1:3]; LIM = dict(pose_mm=.02, camera_mm=.02, luz=1e-3, pedras_mm=.05, chao_mm=.02, tela=1.5); pior = dict.fromkeys(LIM, 0.0); ruim = []; n = 0
plano = lambda v: [x for y in v for x in (plano(y) if isinstance(y, list) else [y])]
def dif(a, b): a, b = plano(a), plano(b); return max((abs(x - y) for x, y in zip(a, b)), default=0) if len(a) == len(b) else 9e9
for p in sorted(glob.glob(A + '/**/ficha_*.json', recursive=True)):
    q = glob.glob(B + '/**/' + os.path.basename(p), recursive=True)
    if not q: continue
    a, b = json.load(open(p)), json.load(open(q[0])); n += 1; f = a['quadro']
    if a['marcas'] != b['marcas']: ruim.append(f'quadro {f}: arquivos diferentes: ' + str({k: (v, b["marcas"].get(k)) for k, v in a['marcas'].items() if b['marcas'].get(k) != v}))
    for nome in ('insumos', 'blocos'):
        x, y = a.get(nome, {}), b.get(nome, {})
        if isinstance(x, list): x, y = (dict(l.split()[:2] for l in z) for z in (x, y or []))
        if [k for k in x if k in y and x[k] != y[k]]: ruim.append(f'quadro {f}: {nome} com versão diferente: ' + str({k: (x[k], y[k]) for k in x if k in y and x[k] != y[k]}))
    v = dict(pose_mm=1000 * max((dif(a['pecas'][k], b['pecas'].get(k, [])) for k in a['pecas']), default=0), camera_mm=1000 * dif(a['camera']['matriz'], b['camera']['matriz']),
             luz=max(abs(a['luz'][k] - b['luz'][k]) for k in ('azimute', 'altura', 'forca', 'exposicao', 'luz_do_ceu')), pedras_mm=1000 * dif(a['pedras']['amostra'], b['pedras']['amostra']) if a['pedras']['total'] == b['pedras']['total'] else 9e9, chao_mm=1000 * dif(a.get('chao', []), b.get('chao', [])))
    t = [abs(x - y) for x, y in zip(plano(a.get('tela', [])), plano(b.get('tela', [])))]; v['tela'] = max(t, default=0); media = sum(t) / max(len(t), 1)
    for k in v: pior[k] = max(pior[k], v[k])
    print('quadro', f, '|', a['placa'] or a['maquina'], 'x', b['placa'] or b['maquina'], '|', ' '.join('%s %.5f' % (k, x) for k, x in v.items()), '| tela média %.3f de 255' % media, '| pedras', a['pedras']['total'], b['pedras']['total'], '| segundos', a['segundos'], b['segundos'])
for k in LIM:
    if pior[k] > LIM[k]: ruim.append('%s passou do limite: %.5f > %g' % (k, pior[k], LIM[k]))
print('CONFERENCIA', n, 'quadros:', 'IGUAIS' if not ruim and n else 'DIFERENTES', *ruim, sep='\n  ' if ruim else ' '); sys.exit(bool(ruim) or not n)
