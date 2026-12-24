"""Vozes da POUSADA (eleven_v4, vozes brasileiras). O áudio cru e o tempo de cada letra ficam guardados por hash: nada é pago duas vezes.
Uso: pousada_voz.py [--gerar] [--so N]      Chaves só de apis.txt, nunca impressas. Usa só a cota já paga do ElevenLabs."""
import base64, hashlib, json, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'video/youtube/pousada'))
BASE = R.parent / 'pousada_voz' if '--base' not in sys.argv else Path(sys.argv[sys.argv.index('--base') + 1]); CRU = BASE / 'cru'; CRU.mkdir(parents=True, exist_ok=True)
VOZES = json.loads((R / 'pousada/vozes.json').read_text(encoding='utf-8'))
AJ = {'stability': 0.5, 'similarity_boost': 0.75}
HORA = {'22': 'dez', '23': 'onze', '00': 'meia-noite'}; MIN = {'00': '', '10': ' e dez', '20': ' e vinte', '30': ' e meia', '40': ' e quarenta', '45': ' e quarenta e cinco', '50': ' e cinquenta'}
FALA = {'glm': 'Gê Éle Ême', 'qwen': 'Cuên', 'mimo': 'Mímo', 'haiku': 'Raicu', 'sonnet': 'Sônet', 'gemma': 'Gema', 'ias': 'iás', 'ia': 'iá'}


def palavra(p):
    """como a voz lê uma palavra da tela (hora por extenso, nome das IAs do jeito que se fala)."""
    m = re.match(r'^(\W*)(.*?)(\W*)$', p, re.S); a, c, b = m.groups(); h = re.fullmatch(r'(22|23|00)(?::|h)(\d\d)?', c)
    if h: return a + HORA[h[1]] + MIN[h[2] or '00'] + b
    if c.lower() in ('ia', 'ias') and not c.startswith('IA'): return p  # o verbo "ia" não é a sigla
    return a + FALA.get(c.lower(), c) + b


def dito(x):
    """texto da voz e, para cada palavra da tela, em que letra ela começa."""
    s = f"[{x['tom']}] " if x.get('tom') else ''; pos = []
    for p in (x.get('fala') or x['tx']).split(): pos.append(len(s)); s += palavra(p) + ' '
    return s.strip(), pos


def nome(q, texto): return hashlib.sha1(json.dumps([texto, VOZES[q], 'eleven_v4', AJ, 'pt']).encode()).hexdigest()[:16]


def plano(it):
    for x in it:
        if isinstance(x, list): yield from plano(x)
        else: yield x


def falas():
    from roteiro_pousada import CENAS
    return list(dict.fromkeys(('narrador' if x['k'] == 'N' else x['q'], dito(x)[0]) for _, _, it in CENAS for x in plano(it) if x['k'] in 'NFPR'))


def conta():
    t = Path('/storage/emulated/0/claudeopus/apis.txt').read_text(encoding='utf-8', errors='ignore'); boa = [None, 0]
    for m in re.finditer(r'^\s*eleven\s*labs[^:]*:\s*(\S+)', t, re.I | re.M):
        try: d = json.loads(urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io/v1/user/subscription', headers={'xi-api-key': m[1]}), timeout=40).read())
        except Exception: continue
        if d['status'] == 'active' and d['character_limit'] - d['character_count'] > boa[1]: boa = [m[1], d['character_limit'] - d['character_count']]
    return boa


def gera(q, texto, chave):
    arq = CRU / f'{nome(q, texto)}.mp3'
    if arq.exists(): return 0, q
    m = ''
    for tent in range(4):
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{VOZES[q]}/with-timestamps?output_format=mp3_44100_128', data=json.dumps(dict(text=texto, model_id='eleven_v4', voice_settings=AJ, language_code='pt')).encode(), headers={'Content-Type': 'application/json', 'xi-api-key': chave}), timeout=150).read())
            a = base64.b64decode(d['audio_base64']); al = d.get('alignment') or {}
            if len(a) < 2000: raise ValueError('áudio vazio')
            (CRU / f'{arq.stem}.json').write_text(json.dumps(dict(q=q, tx=texto, c=''.join(al.get('characters', [])), t=al.get('character_start_times_seconds', []), f=al.get('character_end_times_seconds', [])), ensure_ascii=False)); arq.write_bytes(a); return len(texto), q
        except urllib.error.HTTPError as e:
            m = e.read().decode('utf-8', 'replace')[:240]
            if e.code in (400, 401, 402, 403, 404, 422): return -1, f'{q}: {e.code} {m}'
            time.sleep(3 + tent * 4)
        except Exception as e: m = str(e)[:120]; time.sleep(3 + tent * 4)
    return -1, f'{q}: {m}'


if __name__ == '__main__':
    L = falas(); novo = [p for p in L if not (CRU / f'{nome(*p)}.mp3').exists()]; c = conta(); n = sum(len(t) for _, t in novo)
    if '--so' in sys.argv: novo = novo[:int(sys.argv[sys.argv.index('--so') + 1])]
    print(f'{len(L)} falas, {len(novo)} por gerar, {n} letras; a cota tem {c[1]}')
    if '--gerar' in sys.argv:
        if n > c[1] - 300: raise SystemExit('não cabe na cota')
        with ThreadPoolExecutor(4) as p: res = list(p.map(lambda x: gera(*x, c[0]), novo))
        ruim = [r[1] for r in res if r[0] < 0]; print('geradas', sum(r[0] > 0 for r in res), 'letras', sum(max(0, r[0]) for r in res), '| falhas', len(ruim), ruim[:3])
