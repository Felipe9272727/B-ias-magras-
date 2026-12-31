"""Vozes, tempo e conferência do especial da virada (usa os scripts do Vaso com outro roteiro).
Uso: virada_som.py contar | gerar | tempo | ouvir | conferir | pacote      ROTA=openrouter usa o crédito que já existe lá"""
import json, os, shutil, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / 'video/youtube/virada'), str(R / 'video/scripts')]
import roteiro_virada as RV
sys.modules['roteiro_vaso'] = RV
import vaso_voz as V
V.VOZES = RV.VOZES; V.BASE = R.parent / 'virada_voz'; V.CRU = V.BASE / 'cru'; V.CRU.mkdir(parents=True, exist_ok=True)
if os.environ.get('ROTA'): V.rota = lambda q: os.environ['ROTA']
import vaso_tempo as T
T.SAI = R / 'video/remotion/public/virada'; (T.SAI / 'som').mkdir(parents=True, exist_ok=True); T.TOM = {}
c = sys.argv[1]
if c in ('contar', 'gerar'):
    from concurrent.futures import ThreadPoolExecutor
    L = [x for x in V.falas() if len(sys.argv) < 3 or (sys.argv[2] == 'ias' and x[0] != 'narrador') or (sys.argv[2] == 'narrador' and x[0] == 'narrador')]; novo = [p for p in L if not (V.CRU / f'{V.nome(*p)}.mp3').exists()]; print(len(L), 'falas,', len(novo), 'novas, letras', sum(len(t) for _, t in novo), 'do roteiro inteiro', sum(len(t) for _, t in L))
    if c == 'gerar':
        with ThreadPoolExecutor(4) as p: r = list(p.map(V.gera, novo))
        print('letras', sum(max(0, x[0]) for x in r), 'falhas', [x for x in r if x[0] < 0])
elif c == 'tempo':
    tl, sem = T.monta(); tl['caloteiro'] = RV.CALOTEIRO; (T.SAI / 'timeline.json').write_text(json.dumps(tl, ensure_ascii=False, separators=(',', ':'))); print(f"duração {int(tl['dur'] // 60)}:{tl['dur'] % 60:04.1f}, sem voz {sem}"); [print(' ', x['nome'], x['t0'], x['t1']) for x in tl['cenas']]
elif c in ('ouvir', 'conferir'):
    import vaso_ouvido as U
    L = sorted({x[4] for x in U.itens()})
    if c == 'ouvir': print([U.ouve(n) for n in L])
    else:
        for cena, q, tx, k, n in U.itens(): d = json.loads((U.OUV / f'{n}.json').read_text()); print(cena, q, '|', tx, '||', d['tx'], d['ev'] or '')
elif c == 'pacote':
    m = json.loads((V.BASE / 'mixagem.json').read_text())
    for s in m['sons']:
        if s['tipo'] == 'voz':
            f = T.SAI / 'som' / f"{s['arq'][:-4]}.flac"
            if not f.exists(): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(T.PRONTA / s['arq']), str(f)], check=True)
    shutil.copy(V.BASE / 'mixagem.json', T.SAI / 'som/mixagem.json'); print(len(list((T.SAI / 'som').iterdir())), 'arquivos')
