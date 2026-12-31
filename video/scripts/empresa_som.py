"""Vozes, tempo e conferência do vídeo das empresas (usa os scripts do Vaso com outro roteiro).
Uso: empresa_som.py contar | gerar | tempo | ouvir | conferir | pacote      TRECHO=tudo para o filme inteiro (padrão: cena de teste)"""
import json, shutil, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / 'video/youtube/empresa'), str(R / 'video/scripts')]
import roteiro_empresa as RE
sys.modules['roteiro_vaso'] = RE
import vaso_voz as V
V.VOZES = RE.VOZES; V.BASE = R.parent / 'empresa_voz'; V.CRU = V.BASE / 'cru'; V.CRU.mkdir(parents=True, exist_ok=True)
import os
if os.environ.get('ROTA'): V.rota = lambda q: os.environ['ROTA']   # ROTA=openrouter usa o crédito que já existe lá, com as mesmas vozes
import vaso_tempo as T
T.SAI = R / 'video/remotion/public/empresa'; (T.SAI / 'som').mkdir(parents=True, exist_ok=True); T.TOM = {}
def pronta_fala(c):
    L = V.falas(); novo = [p for p in L if not (V.CRU / f'{V.nome(*p)}.mp3').exists()]; print(len(L), 'falas,', len(novo), 'novas, letras', sum(len(t) for _, t in novo), '| conta', V.direta()[1])
    if c == 'gerar':
        r = [V.gera(p) for p in novo]; print('letras', sum(max(0, x[0]) for x in r), 'falhas', [x for x in r if x[0] < 0])
c = sys.argv[1]
if c in ('contar', 'gerar'): pronta_fala(c)
elif c == 'tempo':
    tl, sem = T.monta(); print(f"duração {tl['dur']:.1f}s, sem voz {sem}"); [print(' ', x['nome'], x['t0'], x['t1']) for x in tl['cenas']]; print(tl['marcas'])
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
            n = s['arq'][:-4]; f = T.SAI / 'som' / f'{n}.flac'
            if not f.exists(): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(T.PRONTA / s['arq']), str(f)], check=True)
    shutil.copy(V.BASE / 'mixagem.json', T.SAI / 'som/mixagem.json'); print(len(list((T.SAI / 'som').iterdir())), 'arquivos')
