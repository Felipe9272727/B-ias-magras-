import json, re, sys, collections
sys.path.insert(0, '/storage/emulated/0/claudeopus/B-ias-magras-/video/youtube/humano/scripts')
from cenas import CENAS
RAIZ = '/storage/emulated/0/claudeopus/B-ias-magras-/'
L = {i: json.load(open(f'{RAIZ}humano/logs/partida{i}.json')) for i in range(1, 6)}
CAT = {g['id']: g for g in json.load(open(RAIZ + 'video/remotion/public/gifs/catalog.json'))}
RUINS = {'cat-ok-thumbs-up', 'coffin-dance-byu', 'goodbye-see-ya', 'hangry-cat', 'hide-the-pain-harold', 'im-hungry-cat',
         'nuclear-mushroom-cloud', 'running-from-problems', 'wait-who-are-you', 'coffin-dance'}
SFX_OK = {'whoosh', 'ding', 'erro', 'tambor', 'boom', 'vitória', 'risada'}
EMOJI = re.compile('[\U0001F000-\U0001FAFF☀-➿️‍]')

def mapa(p, r):
    d = L[p]
    rr = d['rodadas'][r - 1]
    if rr.get('mapa'): return {int(k): v for k, v in rr['mapa'].items()}
    return {j['n']: j['nome'] for j in d['jogadores']}

def textos_da_ia(p, r, nome, tipo):
    """todos os textos daquela IA naquela rodada (e na votação final, se tipo voto/pensamento)"""
    d = L[p]; out = []
    rr = d['rodadas'][r - 1]; mp = mapa(p, r)
    inv = {v: k for k, v in mp.items()}
    n = inv.get(nome)
    if tipo == 'resposta': out.append(rr['respostas'].get(str(n), ''))
    if tipo == 'fala': out += [f['texto'] for f in rr['falas'] if f['n'] == n]
    if tipo in ('pensamento', 'voto'):
        for pp in rr['pensamentos']:
            if pp.get('nome') == nome:
                out.append(pp.get('pensamento') or ''); out.append(pp.get('motivo') or '')
        if 'votacaoFinal' in d:
            for pp in d['votacaoFinal']['pensamentos']:
                if pp.get('nome') == nome:
                    out.append(pp.get('pensamento') or ''); out.append(pp.get('motivo') or '')
    return n, [t for t in out if t]

def confere_ia(p, r, it):
    n, tx = textos_da_ia(p, r, it['ia'], it['tipo'])
    erros = []
    if n != it['n']: erros.append(f"numero errado: {it['ia']} era J{n} na P{p} R{r}, roteiro diz J{it['n']}")
    t = it['texto']
    if t == '...':
        if '...' not in tx: erros.append('"..." não está no log')
        return erros
    pedacos = [x.strip() for x in t.split('...') if x.strip()]
    ok = False
    for fonte in tx:
        pos = 0; bom = True
        for pd in pedacos:
            k = fonte.find(pd, pos)
            if k < 0: bom = False; break
            pos = k + len(pd)
        if bom: ok = True; break
    if not ok: erros.append(f"citação não encontrada: {it['ia']} {it['tipo']}: {t[:90]}")
    return erros

def confere_felipe(p, r, it):
    d = L[p]; rr = d['rodadas'][r - 1]; mp = mapa(p, r)
    fn = [k for k, v in mp.items() if v == 'Felipe'][0]
    meus = [rr['respostas'].get(str(fn), '')] + [f['texto'] for f in rr['falas'] if f['n'] == fn]
    pub = it['publicado']; dig = it['felipe_digita']
    erros = []
    limpo = [EMOJI.sub('', m).strip() for m in meus]
    if pub not in meus and pub not in limpo: erros.append(f'publicado não bate com o log: {pub[:80]}')
    if p == 1:
        if dig != pub: erros.append('P1 não tinha revisor: digitei deve = publicado')
    else:
        cs = d.get('correcoes', [])
        if not any(c['antes'] == dig and c['depois'] == pub for c in cs):
            if not (dig == pub and pub in limpo):
                erros.append(f'par digitei/publicado não está em correcoes: {dig[:60]}')
    return fn, erros

def confere_votos(p, it):
    d = L[p]
    v = d['votacaoFinal']['votos'] if 'votacaoFinal' in d else d['rodadas'][0]['votos']
    log = {k: x for k, x in v.items() if x is not None}
    erros = []
    if {k: int(x) for k, x in it['votos'].items()} != {k: int(x) for k, x in log.items()}:
        erros.append(f'votos diferentes do log P{p}: {log}')
    if it.get('humano') and it['humano'] != int(d['humano']) and not (p == 4 and it['humano'] == 1):
        erros.append('humano errado')
    return erros

def falado(it):
    if 'narr' in it: return it['narr']
    if 'felipe_pensa' in it: return it['felipe_pensa']
    if 'publicado' in it: return it['publicado'] if it.get('ler') else ''
    if 'ia' in it:
        t = it.get('voz') or it['texto']
        return '' if t.strip() == '...' else t
    return ''

CPS = 15.0
def dur_item(it):
    f = falado(it)
    if f: return len(f) / CPS + 0.35
    if 'felipe_digita' in it: return 1.6   # cartão sem voz: tempo extra de leitura
    if 'ia' in it: return 1.2           # balão "..." mudo
    if 'pausa' in it: return it['pausa']
    if 'votos' in it: return 2.2
    if 'numero' in it: return 0.9
    if 'selo' in it: return 0.35
    return 0

def selo_dur(t):
    return min(3.0, max(1.6, 0.9 + 0.3 * len(t.split())))

def analisar(verbose=True):
    erros = []; memes = []; total_chars = collections.Counter(); t = 0.0; linha = []
    efeitos = []
    for c in CENAS:
        ini = t
        if c.get('regra'): t += 1.2   # o cartão entra antes da voz
        if c.get('cap'): t += 0.8
        p, r = c['partida'], c['rodada']
        ult_selo_fim = t
        if c.get('regra') or c.get('cap'): efeitos.append(ini)
        for it in c['itens']:
            if 'ia' in it:
                erros += [f"{c['id']}: {e}" for e in confere_ia(p, r, it)]
                if it.get('voz'):
                    # voz só pode diferir em trecho não latino/pronúncia
                    pass
            if 'felipe_digita' in it:
                fn, e = confere_felipe(p, r, it); erros += [f"{c['id']}: {x}" for x in e]
                if c.get('felipe') != fn: erros.append(f"{c['id']}: felipe={c.get('felipe')} mas log diz J{fn}")
            if 'votos' in it: erros += [f"{c['id']}: {e}" for e in confere_votos(p, it)]
            if 'meme' in it:
                memes.append(it['meme'])
                if it['meme'] not in CAT: erros.append(f"{c['id']}: meme fora do catálogo {it['meme']}")
                if it['meme'] in RUINS: erros.append(f"{c['id']}: meme com media_url errado {it['meme']}")
            if 'sfx' in it and it['sfx'] not in SFX_OK: erros.append(f"{c['id']}: sfx {it['sfx']}")
            for k, v in it.items():
                if isinstance(v, str) and EMOJI.search(v): erros.append(f"{c['id']}: EMOJI em {k}")
            f = falado(it)
            if f:
                tipo = 'narr' if 'narr' in it else 'felipe_pensa' if 'felipe_pensa' in it else 'publicado' if 'publicado' in it else 'ia'
                total_chars[tipo] += len(f)
                if 'ia' in it and len(f) / CPS > 15: erros.append(f"{c['id']}: fala de IA > 15 s ({len(f)/CPS:.1f})")
            if any(k in it for k in ('selo', 'meme', 'numero', 'sfx', 'votos')): efeitos.append(t)
            if 'selo' in it: ult_selo_fim = max(ult_selo_fim, t + selo_dur(it['selo']))
            t += dur_item(it)
        t = max(t, ult_selo_fim) + 0.3
        linha.append((c['id'], ini, t))
        if c['cam'] and not re.fullmatch(r'(geral|orbita|cima|baixo|(close|meio|ombro):(10|[1-9]))', c['cam']):
            erros.append(f"{c['id']}: cam inválida {c['cam']}")
        if c.get('felipe') and c['cam'].startswith('ombro:') and any('felipe_pensa' in i for i in c['itens']) and c['cam'] != f"ombro:{c['felipe']}":
            pass
    # câmera: mais de 2 cenas seguidas com a mesma
    cams = [c['cam'] for c in CENAS]
    for i in range(2, len(cams)):
        if cams[i] == cams[i - 1] == cams[i - 2]: erros.append(f'3 cenas seguidas com cam {cams[i]} em {CENAS[i]["id"]}')
    # sfx: nunca o mesmo som duas vezes seguidas no vídeo; no máximo 1 sfx por item de evento (nada de sfx colado em sfx)
    ult = None
    for c in CENAS:
        its = c['itens']
        for i, it in enumerate(its):
            if 'sfx' not in it: continue
            if it['sfx'] == ult: erros.append(f"{c['id']}: sfx '{it['sfx']}' repetido em sequência")
            ult = it['sfx']
            if i > 0 and 'sfx' in its[i - 1]: erros.append(f"{c['id']}: dois sfx colados")
    # a primeira cena de cada (partida, rodada) mostra a pergunta e um narr apresenta antes de qualquer resposta/fala
    # (a abertura é o flash-forward da votação da P4 e fica fora da regra)
    vistos = set()
    for c in CENAS:
        p, r = c['partida'], c['rodada']
        if not p or not r or c['id'].startswith('abertura') or (p, r) in vistos: continue
        vistos.add((p, r))
        if not c.get('pergunta'): erros.append(f"{c['id']}: primeira cena da P{p} R{r} sem pergunta")
        primeiro = next((k for k, it in enumerate(c['itens']) if 'ia' in it or 'felipe_digita' in it), len(c['itens']))
        if not any('narr' in it for it in c['itens'][:primeiro]):
            erros.append(f"{c['id']}: primeira cena da P{p} R{r} sem narr apresentando a pergunta antes das respostas")
    # todas as respostas e falas do Felipe são lidas
    for c in CENAS:
        for it in c['itens']:
            if 'felipe_digita' in it and not it.get('ler'): erros.append(f"{c['id']}: felipe_digita sem ler")
    rep = [m for m, k in collections.Counter(memes).items() if k > 1]
    if rep: erros.append(f'memes repetidos: {rep}')
    # maior intervalo sem efeito
    efeitos.sort(); gaps = []
    for a, b in zip(efeitos, efeitos[1:]): gaps.append((b - a, a))
    gaps.sort(reverse=True)
    return erros, memes, total_chars, t, linha, gaps, efeitos

if __name__ == '__main__':
    erros, memes, tc, t, linha, gaps, ef = analisar()
    print('ERROS:', len(erros)); [print(' -', e) for e in erros]
    print('memes', len(memes), 'por min', round(len(memes) / (t / 60), 2))
    print('caracteres falados', dict(tc), 'TOTAL', sum(tc.values()))
    print(f'duração estimada {int(t//60)}:{int(t%60):02d}')
    print('maiores intervalos sem efeito:', [(round(g, 1), f'{int(a//60)}:{int(a%60):02d}') for g, a in gaps[:6]])
    blocos = collections.OrderedDict()
    for id, a, b in linha:
        k = id.split('_')[0]
        blocos.setdefault(k, [a, b]); blocos[k][1] = b
    for k, (a, b) in blocos.items(): print(f'  {k}: {int(a//60)}:{int(a%60):02d}–{int(b//60)}:{int(b%60):02d} ({b-a:.0f} s)')
