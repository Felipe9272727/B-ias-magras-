"""Junta roteiro + vozes: escreve roteiro.json (o que o diretor 3D e os letreiros leem) e mixagem.json (o que o áudio lê).
Uso: pousada_tempo.py [--base pasta_das_vozes] [--so prefixo,prefixo] [--saida pasta]      Sem a voz gerada, estima a duração."""
import array, json, math, re, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / 'video/youtube/pousada'), str(R / 'video/scripts')]
import pousada_voz as V  # noqa: E402
from roteiro_pousada import CENAS  # noqa: E402
arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d  # noqa: E731
SAI = Path(arg('--saida', str(R / 'video/remotion/src/pousada'))); SO = arg('--so'); PRONTA = V.BASE / 'pronta'; PRONTA.mkdir(exist_ok=True); SR = 44100
RESP = {'N': 0.16, 'F': 0.15, 'P': 0.1}; FIM = 0.0; LIGEIRO = {'narrador': 1.05}
ECO = 'aecho=0.8:0.7:90|180:0.35|0.2,apad=pad_dur=0.35'
LOG = {s: json.load(open(R / f'pousada/logs/{s}.json')) for s in ('s1', 's8', 's10')}


def pronta(par):
    """corta o silêncio das pontas, iguala o volume e devolve arquivo, duração, boca (20 por segundo) e quanto foi cortado do começo."""
    q, texto, eco = par; h = V.nome(q, texto); cru = V.CRU / f'{h}.mp3'; v = LIGEIRO.get(q, 1.0); w = PRONTA / f'{h}{"_eco" if eco else ""}{"" if v == 1 else f"_v{int(v * 100)}"}.wav'
    if not cru.exists(): d = max(0.7, len(re.sub(r'\[[^\]]*\] ?', '', texto)) / 15.5) / v; return None, d, ''.join(str(int(3 + 5 * abs(math.sin(i * 1.3)))) for i in range(int(d * 20))), 0.0, None
    a = array.array('h', subprocess.run(['ffmpeg', '-v', 'error', '-i', str(cru), '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout); n = SR // 100
    e = [math.sqrt(sum(x * x for x in a[k:k + n:3]) / (n / 3)) for k in range(0, len(a) - n, n)]; top = sorted(e)[int(len(e) * 0.9)]; viva = [i for i, x in enumerate(e) if x > top * 0.035]
    i0 = max(0, viva[0] - 3) / 100; i1 = min(len(e), viva[-1] + 10) / 100; d = i1 - i0
    if not w.exists():
        s = subprocess.run(['ffmpeg', '-hide_banner', '-ss', f'{i0}', '-t', f'{d}', '-i', str(cru), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
        g = -16 - float(re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"', s)[1]); f = f'volume={g:.2f}dB,alimiter=limit=0.84:level=disabled,afade=t=in:d=0.012,afade=t=out:st={max(0, d / v - 0.05):.3f}:d=0.05'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{i0}', '-t', f'{d}', '-i', str(cru), '-af', ('' if v == 1 else f'atempo={v},').join(['', f]) + (',' + ECO if eco else ''), '-ar', '48000', '-ac', '1', str(w)], check=True)
    j = json.loads((V.CRU / f'{h}.json').read_text()); j['t'], j['f'] = ([(x - i0) / v for x in j[z]] for z in ('t', 'f')); d /= v
    b = [max(e[int((i0 + k * v / 20) * 100):int((i0 + k * v / 20) * 100) + 5] or [0]) for k in range(int(d * 20) + 1)]; p = sorted(b)[int(len(b) * 0.93)] or 1
    return w.name, d, ''.join(str(min(9, int(max(0.0, (x / p - 0.1) / 0.9) ** 0.8 * 9.5))) for x in b), 0.0, j


def palavras(texto, pos, d, i0, al):
    if al and len(al['t']) >= len(texto): r = [al['t'][min(p, len(al['t']) - 1)] - i0 for p in pos]
    elif al and al['t']: k = len(al['t']) / len(texto); r = [al['t'][min(int(p * k), len(al['t']) - 1)] - i0 for p in pos]
    else: k = max(1, len(texto)); r = [d * p / k for p in pos]
    out = []
    for x in r: out.append(round(max(0.0, min(d, x), out[-1] if out else 0.0), 2))
    return out


FORMA = {**dict.fromkeys('mbp', 'M'), **dict.fromkeys('fv', 'F'), 'a': 'A', 'e': 'E', 'i': 'I', 'y': 'I', 'o': 'O', 'u': 'U', 'w': 'U'}
def visemas(texto, d, i0, al):
    """forma da boca 25 vezes por segundo, tirada da hora de cada letra na voz (M = lábio fechado, F = dente no lábio, _ = pausa)"""
    if al and al.get('t'): L = list(zip(al['c'], al['t'], al['f']))
    else: k = d / max(1, len(texto)); L = [(c, i * k, (i + 1) * k) for i, c in enumerate(texto)]; i0 = 0.0
    n = int(d * 25) + 1; out = ['_'] * n; forca = [0] * n; dentro = False; ant = ''
    for c, a, b in L:
        if c == '[': dentro = True
        if c == ']': dentro = False; continue
        if dentro: continue
        z = unicodedata.normalize('NFD', c.lower())[0]; m = FORMA.get(z, 'L' if z.isalpha() else '_')
        if z == 'h' or (z == 'u' and ant in 'qg'): m = 'L'
        ant = z; p = {'M': 4, 'F': 3, '_': 0, 'L': 1}.get(m, 2)
        for k in range(max(0, int((a - i0) * 25)), min(n, max(int((a - i0) * 25) + 1, int(math.ceil((b - i0) * 25))))):
            if p >= forca[k] or out[k] == '_': out[k] = m; forca[k] = p
    return ''.join(out)


def monta():
    C = [c for c in CENAS if not SO or c[1].get('oculta') or any(c[0].startswith(p) for p in SO.split(','))]; ped = {}
    for _, _, it in C:
        for x in V.plano(it):
            if x['k'] in 'NFPR': ped[id(x)] = ('narrador' if x['k'] == 'N' else x['q'], V.dito(x)[0], x['k'] == 'P')
    with ThreadPoolExecutor(4) as p: feito = dict(zip(ped, p.map(pronta, ped.values())))
    T = 0.0; extras = []; cenas, sons, mus, lad = [], [], [], 1; vez = 0; faltam = sum(f[0] is None for f in feito.values())
    for nome, opt, it in C:
        t = 0.0; ns, nm = len(sons), len(mus); falas, marcas, cams, ov, raios, luz = [], {}, [], [], [], {}; reac = []; ult = None; ordem = 0; nuvem = {}
        def quando(x):
            if 'na' in x:
                P = ult['txt'].split(); i = ult['txt'].find(x['na']); assert i >= 0, (nome, x['na'], ult['txt']); return ult['t'] + ult['pal'][min(len(P) - 1, len(ult['txt'][:i].split()) if i == 0 or ult['txt'][i - 1] == ' ' else len(ult['txt'][:i].split()) - 1)] + x['dt']
            return t + x['dt']
        for x in V.plano(it):
            k = x['k']
            if k in 'NFP':
                w, d, env, i0, al = feito[id(x)]; tx, pos = V.dito(x); q = 'narrador' if k == 'N' else x['q']; ult = dict(q=q, t=round(t, 3), d=round(d, 3), env=env, txt=x['tx'], pal=palavras(tx, pos, d, i0, al))
                if k == 'P': ult['pensa'] = True
                elif k == 'F': ult['vis'] = visemas(tx, d, i0, al)
                if x.get('alvo') in opt['gente']: ult['alvo'] = x['alvo']
                if x.get('tom') == 'shouting': ult['grito'] = True
                if x.get('semcam'): ult['fora'] = True
                if x.get('sb'): ult['sb'] = 1
                if x.get('lug'): ult['lug'] = x['lug']
                falas.append(ult)
                if w: sons.append(dict(arq=w, t=round(T + t, 3), d=round(d, 3), tipo='voz', q=q, eco=k == 'P'))
                if k != 'N':
                    if x.get('cara'): marcas.setdefault(q, []).append((t - 0.1, ordem, dict(t=t - 0.1, cara=x['cara'])))
                    jt = [c for c in cams if abs(c['t'] - t) < 0.06 and c.get('q') == q]
                    if q in opt['gente'] and not x.get('semcam'):
                        if jt: lad = jt[-1].get('lado', lad)
                        else: lad = -lad; vez += 1; cams.append(dict(t=round(t, 3), k='medio' if k == 'F' and vez % 2 else 'close', q=q, lado=lad))
                        ult['lado'] = lad
                        if x.get('rea') and d > 2.6 and x.get('alvo') in opt['gente']: cams.append(dict(t=round(t + max(1.5, d * 0.56), 3), k='close', q=x['alvo'], lado=lad))
                t += d + RESP[k]
            elif k == 'R':
                w, d, env, i0, al = feito[id(x)]; a = max(0, quando(x)); reac.append(dict(q=x['q'], t=round(a, 3), d=round(d, 3), env=env, txt='', pal=[0.0], reac=1))
                if w: sons.append(dict(arq=w, t=round(T + a, 3), d=round(d, 3), tipo='voz', q=x['q'], eco=False, vol=x['vol']))
            elif k == 'W': t += x['s']
            elif k == 'S': sons.append(dict(arq=x['som'], t=round(T + quando(x), 3), vol=x['vol'], tipo='sfx'))
            elif k == 'NV': nuvem.update({x['lado']: round(max(0, quando(x)), 3), **x.get('o', {})})
            elif k == 'MUS': mus.append(dict(id=x['id'], t=round(T + quando(x), 3), vol=x['vol']))
            elif k == 'L':
                q = quando(x); raios.append(round(q, 3)) if x['tipo'] == 'raio' else luz.__setitem__(x['tipo'], round(q, 3))
                if x['tipo'] != 'raio': sons.append(dict(arq='LUZ_' + x['tipo'], t=round(T + q, 3), vol=1, tipo='luz'))
            elif k == 'C': cams.append({**{a: b for a, b in x.items() if a not in ('k', 'dt', 'na', 'c') and b is not None}, 't': round(max(0, quando(x)), 3), 'k': x['c'], 'ex': 1})
            elif k == 'O':
                o = {**{a: b for a, b in x.items() if a not in ('k', 'dt', 'na')}, 't': round(max(0, quando(x)), 3)}
                if x['tipo'] == 'sorteio': o['gira'] = x['gira']; o['dur'] = round(x['gira'] + x['dur'], 3)
                if x['tipo'] == 'voto3': o['vt'] = {a: round((quando(dict(na=b[0], dt=b[1])) - o['t']) if isinstance(b, (list, tuple)) else b, 3) for a, b in x['vt'].items()}; o.update({a: round(quando(dict(na=x[a][0], dt=x[a][1])) - o['t'], 3) for a in ('falta', 'some', 'tfora') if isinstance(x.get(a), (list, tuple))})
                if x['tipo'] in ('votos', 'duelo', 'voto3'): L = next(r for r in LOG[x['log']]['reunioes'] if r['n'] == x['rod']); o['votos'] = [[a, b['voto']] for a, b in L['votos'].items()]; o['acusado'] = L['acusado']
                if x['tipo'] == 'pagina':
                    o['qs'] = [{**z, **({'cam': {**z['cam'], 't': 0 if z.get('cena') else o['t']}} if 'cam' in z else {})} for z in o['qs']]
                    if x.get('log'):
                        L = next(r for r in LOG[x['log']]['reunioes'] if r['n'] == x['rod']); VT = {a: b['voto'] for a, b in L['votos'].items()}; assert set(VT) == {z['q'] for z in o['qs']}, (nome, set(VT)); k = 0
                        for z in o['qs']: z['voto'] = VT[z['q']]; z['certo'] = int(VT[z['q']] == {'s1': 'luna', 's8': 'mimo', 's10': 'gemma'}[x['log']]); z['vt'] = round(0.45 + 0.2 * k, 2); k += 1
                ov.append(o)
            elif k == 'A':
                q = quando(x); m = {a: b for a, b in x.items() if a not in ('k', 'dt', 'na', 'q', 'chega')}; assert x['q'] in opt['gente'], (nome, x['q'])
                if 'chega' in x: m['chega'] = round(q + x['chega'], 3); q2 = q - 1e-3
                else: m['t'] = round(q, 3); q2 = q
                marcas.setdefault(x['q'], []).append((q2, ordem, m))
            ordem += 1
        d = round(math.ceil((t + FIM) * 60) / 60, 4)
        for o in ov:
            if o['tipo'] == 'pagina':
                o['dur'] = round(min(o['dur'], d - o['t'] + 0.05), 3)
                junto = o.pop('junto', 0)
                for j, z in enumerate(o['qs']):  # quadro que entra junto com uma fala: (qual fala, em que parte dela, atraso); com `junto`, todos já estão lá e só a etiqueta espera
                    if 'ini' in z:
                        i, fr, de = z.pop('ini'); v = round(max(0, falas[i]['t'] + fr * falas[i]['d'] + de - o['t']), 3)
                        if junto: z['dt'] = round(0.06 * j, 3); z['tdt'] = v; z['fdt'] = v
                        else: z['dt'] = v
                    if 'tini' in z: i, fr, de = z.pop('tini'); z['tdt'] = round(max(0, falas[i]['t'] + fr * falas[i]['d'] + de - o['t']), 3)
                A2 = o['qs']  # página de dois quadros: o primeiro ocupa a tela toda até o segundo chegar (nunca papel em branco)
                if len(A2) == 2 and not junto and A2[1]['dt'] - A2[0]['dt'] > 0.5: A2[0]['abre'] = round(A2[1]['dt'] - A2[0]['dt'] - 0.02, 3); A2[0].pop('cheio', None)
        # duas câmeras muito coladas: fica a que foi pedida (ou a última); e a primeira câmera começa no zero
        cams.sort(key=lambda c: c['t']); L = []
        for c in cams:
            if L and c['t'] - L[-1]['t'] < 0.45:
                if c.get('ex') or not L[-1].get('ex'): c = {**c, 't': L[-1]['t']}; L[-1] = c
                continue
            L.append(c)
        if L: L[0]['t'] = 0
        L = [c for c in L if c['t'] < d - 0.3 or c is L[0]]; L = [{a: b for a, b in c.items() if a != 'ex'} for c in L] or [dict(t=0, k='geral', q2='FORA')]
        for o in ov:
            if o['tipo'] != 'pagina': continue
            if o.pop('ate', 0): o['dur'] = round(next((c['t'] for c in L if c['t'] > o['t'] + 0.3), d + 0.05) - o['t'], 3)
            em = next((c for c in reversed(L) if c['t'] <= o['t'] + 0.05), L[0]); z = o['qs'][0]
            if 'fx' in z and not z.get('cena') and not z.get('cam') and em['k'] in ('close', 'medio') and not em.get('meio'): z['fx'] = 0.67 if em.get('lado', 1) < 0 else 0.33
        PGS = [o for o in ov if o['tipo'] == 'pagina']
        for a, b in zip(PGS, PGS[1:]): a['dur'] = round(min(a['dur'], b['t'] - a['t']), 3)
        for o in ov:  # letreiro já lido sai junto com o corte, para não cair em cima de quem vem depois
            m = {'hora': 1.2, 'selo': 1.3, 'titulo': 1.8, 'som': 0.75, 'parede': 0.8, 'numero': 1.1, 'pista': 2.2, 'poco': 0.2, 'contador': 2.4}.get(o['tipo'])
            if m:
                for c in L:
                    if o['t'] + m <= c['t'] < o['t'] + o['dur']: o['dur'] = round(c['t'] - o['t'], 3); break
        D2 = [o for o in ov if o['tipo'] in ('duelo', 'sorteio')]
        for a, b in zip(D2, D2[1:]): a['dur'] = round(min(a['dur'], b['t'] - a['t']), 3)
        for o in ov:  # cartão de um lado, gente do outro, mesmo quando a câmera troca com ele na tela
            if o['tipo'] in ('mapa', 'votos', 'segredo', 'pista', 'premio', 'numero', 'viu', 'aviso'):
                em = next(c for c in reversed(L) if c['t'] <= o['t'] + 0.06 or c is L[0]); lateral = lambda c: c['k'] in ('close', 'medio') and not c.get('meio'); s = 1 if o['tipo'] in ('mapa', 'votos') or not lateral(em) else em.get('lado', 1)
                for i, c in enumerate(L):
                    f = L[i + 1]['t'] if i + 1 < len(L) else d
                    if c['t'] < o['t'] + o['dur'] - 0.2 and f > o['t'] + 0.05:
                        if lateral(c) or c['k'] == 'segue': c['lado'] = s
                        else: c['desv'] = s
        for f in falas:  # reação no meio da fala: o balão continua do mesmo lado, então quem reage também
            if f['q'] == 'narrador': continue
            em = next((c for c in reversed(L) if c['t'] <= f['t'] + 0.05), L[0])
            if em['k'] in ('close', 'medio') and not em.get('meio'):
                for c in L:
                    if f['t'] + 0.05 < c['t'] < f['t'] + f['d'] and c['k'] in ('close', 'medio') and not c.get('meio'): c['lado'] = em.get('lado', 1)
        if nuvem: opt = {**opt, 'nuvem': {'ate': d + 1, **nuvem}}
        for o in opt.get('coisas', []):  # louça que pula quando alguém cai: (quem, o quê, atraso)
            if 'apos' in o: opt = {**opt, 'coisas': [({**{a: b for a, b in z.items() if a != 'apos'}, 'voa': round(next(m['t'] for _, _, m in marcas[z['apos'][0]] if m.get('faz') == z['apos'][1]) + z['apos'][2], 3)} if 'apos' in z else z) for z in opt['coisas']]}; break
        if any('surge' in o for o in opt.get('coisas', [])): opt = {**opt, 'coisas': [({**{a: b for a, b in z.items() if a != 'surge'}, 'de': round(next(m['t'] for _, _, m in marcas[z['surge'][0]] if m.get(z['surge'][1]) == z['surge'][2]) + z['surge'][3], 3)} if 'surge' in z else z) for z in opt['coisas']]}
        if any('some' in o for o in opt.get('coisas', [])): opt = {**opt, 'coisas': [({**{a: b for a, b in z.items() if a != 'some'}, 'ate': round(next(m['t'] for _, _, m in marcas[z['some'][0]] if m.get(z['some'][1]) == z['some'][2]) + z['some'][3], 3)} if 'some' in z else z) for z in opt['coisas']]}
        gente = []
        for q, (em, m0) in opt['gente'].items(): M = [m for _, _, m in sorted(marcas.get(q, []), key=lambda z: (z[0], z[1]))]; gente.append(dict(q=q, em=em, m=m0 + M))
        oculta = opt.get('oculta'); (extras if oculta else cenas).append({**dict(id=nome, t=round(T, 4), d=d, gente=gente, falas=falas + reac, cams=L, ov=ov, raios=raios), **({'luz': opt['luz']} if 'luz' in opt else {}), **({'coisas': opt['coisas']} if 'coisas' in opt else {}), **({'seco': 1} if opt.get('seco') else {}), **{z: opt[z] for z in ('breu', 'quebra', 'vel', 'lampiao', 'nuvem') if z in opt}, **luz})
        if oculta: del sons[ns:]; del mus[nm:]
        else: T = round(T + d, 4)
    SAI.mkdir(parents=True, exist_ok=True); (SAI / 'roteiro.json').write_text(json.dumps(dict(cenas=cenas, extras=extras), ensure_ascii=False, separators=(',', ':'))); (SAI / 'mixagem.json').write_text(json.dumps(dict(dur=T, sons=sorted(sons, key=lambda s: s['t']), musicas=mus), ensure_ascii=False))
    print(f'{len(cenas)} cenas, {T / 60:.2f} min, {len(ped)} falas ({faltam} sem voz), {sum(len(c["cams"]) for c in cenas)} câmeras, {sum(len(c["ov"]) for c in cenas)} letreiros')
    for c in cenas:
        for i, m in enumerate(c['cams']):
            f = c['cams'][i + 1]['t'] if i + 1 < len(c['cams']) else c['d']
            if f - m['t'] > 9: print(f"câmera parada {f - m['t']:.1f} s em {c['id']} {m['t']} ({m['k']})")
        for f in c['falas']:
            if f['q'] != 'narrador' and f['d'] > 14: print('fala longa', c['id'], f['q'], f['d'])


if __name__ == '__main__': monta()
