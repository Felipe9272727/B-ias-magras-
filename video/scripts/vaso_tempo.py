"""Monta a linha do tempo do VASO DA MÃE: roteiro + vozes -> vaso/timeline.json (o filme lê) e mixagem.json (o áudio lê).

Tempo em segundos. Cada voz é cortada nas pontas, igualada em -16 LUFS e, nos pensamentos, ganha eco (nunca sussurro).
A boca dos bonecos usa a amplitude da própria voz (30 por segundo, 0 a 9 num texto só, para o arquivo ficar pequeno).
Uso: vaso_tempo.py            (sem a voz gerada, estima a duração)"""
import array, json, math, re, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / 'video/youtube/vaso'), str(R / 'video/scripts')]
from roteiro_vaso import CENAS  # noqa: E402
import vaso_voz as V  # noqa: E402
LOG = {}; PRONTA = V.BASE / 'pronta'; PRONTA.mkdir(exist_ok=True); SAI = R / 'video/remotion/public/vaso'; SAI.mkdir(parents=True, exist_ok=True)
# crianças: só acelera a fita (tom e velocidade juntos), sem processamento que deixe a voz metálica
TOM = dict(haiku=1.03, glm=1.05, deepseek=1.05, qwen=1.05, mimo=1.05, luna=1.09)
ECO = 'aecho=0.8:0.7:90|180:0.35|0.2,apad=pad_dur=0.35'; CURTO = 'aecho=0.9:0.75:11|23:0.42|0.25'; RESP = {'N': 0.16, 'F': 0.14, 'P': 0.0}
CORTE = 'silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.09,areverse'


def pronta(par):
    """áudio pronto (wav 44.1 mono), duração e boca."""
    q, texto, eco = par; FT = f"asetrate={int(44100 * TOM.get(q, 1))},aresample=44100,"; cru = V.CRU / f'{V.nome(q, texto)}.mp3'; w = PRONTA / f'{cru.stem}{"_eco" if eco == 1 else "_curto" if eco == 2 else ""}.wav'
    if not cru.exists(): d = max(0.7, len(re.sub(r'\[[^\]]*\] ?', '', texto)) / 14.5); return None, d, ''.join(str(int(4 + 4 * abs(math.sin(i * 0.9)))) for i in range(int(d * 30)))
    if not w.exists():
        m = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(cru), '-af', FT + CORTE + ',loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
        i = float(re.search(r'"input_i"\s*:\s*"(-?[\d.]+|-inf)"', m).group(1)); tp = float(re.search(r'"input_tp"\s*:\s*"(-?[\d.]+|-inf)"', m).group(1)); g = min(-16 - i, 6 - tp)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(cru), '-af', f'{FT}{CORTE},volume={g:.2f}dB,alimiter=limit=0.84:level=disabled' + (',' + (CURTO if eco == 2 else ECO) if eco else ''), '-ar', '44100', '-ac', '1', str(w)], check=True)
    with wave.open(str(w)) as f: a = array.array('h', f.readframes(f.getnframes())); sr = f.getframerate()
    n = sr // 30; rms = [math.sqrt(sum(x * x for x in a[k:k + n:4]) / max(1, len(a[k:k + n:4]))) for k in range(0, len(a), n)]; pico = sorted(rms)[int(len(rms) * 0.95)] or 1
    return w.name, len(a) / sr, ''.join(str(min(9, int(max(0.0, (r / pico - 0.08) / 0.92) ** 0.75 * 9.5))) for r in rms)


def palavras(nome, tx, d):
    """início de cada palavra da legenda, casando o texto com o que o Scribe ouviu (o que não casa é interpolado)."""
    import difflib, unicodedata
    n = lambda s: re.sub(r'[^a-z0-9]', '', ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn'))  # noqa: E731
    P = tx.split(); arq = V.BASE / 'ouvido' / f'{nome}.json'; out = [None] * len(P)
    if arq.exists():
        w = json.loads(arq.read_text())['w']
        for a, b, q in difflib.SequenceMatcher(None, [n(x) for x in P], [n(x[0]) for x in w], autojunk=False).get_matching_blocks():
            for i in range(q): out[a + i] = w[b + i][1]
    pos = [sum(len(x) + 1 for x in P[:i]) for i in range(len(P))]; tot = sum(len(x) + 1 for x in P); ancora = [(-1, 0.0, 0)] + [(i, v, pos[i]) for i, v in enumerate(out) if v is not None] + [(len(P), d, tot)]
    for i in range(len(P)):
        if out[i] is None:
            a = max(x for x in ancora if x[0] < i); b = min(x for x in ancora if x[0] > i); out[i] = a[1] + (b[1] - a[1]) * (pos[i] - a[2]) / max(1, b[2] - a[2])
    for i in range(1, len(P)): out[i] = max(out[i], out[i - 1])
    return [round(x, 2) for x in out]


def monta():
    pedidos = {}
    for _, it in CENAS:
        for x in V.plano(it):
            if x['k'] in 'NFP': pedidos[id(x)] = ('narrador' if x['k'] == 'N' else x.get('voz') or x['q'], (x.get('fala') or x['tx']) if x['k'] == 'N' else V.dito(x), 1 if x['k'] == 'P' else 2 if x.get('curto') else 0)
    with ThreadPoolExecutor(2) as p: feito = dict(zip(pedidos, p.map(pronta, pedidos.values())))
    t = 0.0; cenas, falas, marcas, telas, estados, sons, musicas = [], [], {}, [], [], [], []; atual = {}
    for nome, it in CENAS:
        ini = t
        for x in V.plano(it):
            k = x['k']; te = t
            if 'na' in x:  # preso a uma palavra da última fala
                f = falas[-1]; i = f['tx'].index(x['na']); te = f['t'] + f['pal'][len(f['tx'][:i].split())]
            if k in 'NFP':
                w, d, boca = feito[id(x)]; e = dict(t=round(t, 3), d=round(d, 3), k=k, tx=x.get('legenda') or x['tx'], boca=boca, cena=nome)
                e['pal'] = palavras((w or '').replace('.wav', ''), e['tx'], d - (0.35 if k == 'P' else 0))
                for c in ('q', 'alvo', 'cara', 'gesto', 'curto', 'de', 'carta', 'lado'):
                    if c in x: e[c] = x[c]
                falas.append(e)
                if w: sons.append(dict(arq=w, t=round(t, 3), vol=1.0, tipo='voz', q='narrador' if k == 'N' else x['q'], d=round(d, 3)))
                t += d + RESP[k]
            elif k == 'W': t += x['s']
            elif k == 'M': assert f"{nome}.{x['n']}" not in marcas, (nome, x['n']); marcas[f"{nome}.{x['n']}"] = round(te + x['dt'], 3)
            elif k == 'S': sons.append(dict(arq=x['som'], t=round(te + x['dt'], 3), vol=x['vol'], tipo='sfx', **({'ate': x['ate']} if 'ate' in x else {})))
            elif k == 'MUS': musicas.append(dict(id=x['id'], t=round(te + x['dt'], 3), vol=x['vol']))
            elif k == 'O':
                if x['tipo'] in ('voto', 'quantas') and 'quem' not in x: v = LOG[x.get('log', 1)]['rodadas'][x['rod'] - 1]; x = {**x, 'quem': {a: b['voto' if x['tipo'] == 'voto' else 'quantas'] for a, b in v['votos'].items()}, 'caiu': v['caiu'] if isinstance(v['caiu'], list) else [v['caiu']]}
                telas.append({**{c: v for c, v in x.items() if c not in ('k', 'dt', 'na')}, 't': round(te + x['dt'], 3), 'cena': nome})
            elif k == 'E':
                atual = {**atual, **{c: v for c, v in x.items() if c not in ('k', 'dt', 'na')}}; estados.append(dict(t=round(te + (x['dt'] if 'na' in x else 0), 3), **json.loads(json.dumps(atual))))
        cenas.append(dict(nome=nome, t0=round(ini, 3), t1=round(t, 3)))
    # dur 0: 'zap' dura a próxima fala; 'conta' vai até o fim da cena
    for o in telas:
        if not o['dur']: o['dur'] = round(next(f['d'] + 0.35 for f in falas if f['t'] >= o['t'] - 0.01 and f.get('q') == o['q']) if o['tipo'] in ('zap', 'pensa', 'cochicho') else next(c['t1'] for c in cenas if c['nome'] == o['cena']) - o['t'], 3)
    tl = dict(fps=60, dur=round(t, 3), cenas=cenas, falas=falas, marcas=marcas, telas=telas, estados=estados, sons=[[s['t'], s['arq'].split('/')[-1][:-4]] for s in sons if s['tipo'] == 'sfx'])
    (SAI / 'timeline.json').write_text(json.dumps(tl, ensure_ascii=False, separators=(',', ':'))); (V.BASE / 'mixagem.json').write_text(json.dumps(dict(dur=round(t, 3), sons=sons, musicas=musicas, cenas=cenas, marcas=marcas), ensure_ascii=False))
    return tl, sum(1 for f in feito.values() if f[0] is None)


if __name__ == '__main__':
    tl, sem = monta(); print(f"duração {int(tl['dur'] // 60)}:{tl['dur'] % 60:04.1f} | falas {len(tl['falas'])} | sem voz ainda {sem}")
    for c in tl['cenas']: print(f"  {c['nome']:10s} {c['t0']:7.1f} -> {c['t1']:7.1f}  ({c['t1'] - c['t0']:5.1f} s)")
