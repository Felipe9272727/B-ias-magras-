"""Vozes do CHURRASCO (sempre eleven_v4, as mesmas vozes do canal). O áudio cru fica guardado por hash: nada é pago duas vezes.
Rota única: conta direta do ElevenLabs (cota já paga); nada do crédito do OpenRouter.
Uso: churrasco_voz.py [--contar] [--gerar] [--so N]      Chaves só de apis.txt, nunca impressas."""
import hashlib, json, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / 'video/youtube/churrasco'))
BASE = R.parent / 'churrasco_voz'; CRU = BASE / 'cru'; CRU.mkdir(parents=True, exist_ok=True)
VOZES = json.loads((R / 'churrasco/vozes.json').read_text(encoding='utf-8')); AJ = {'stability': 0.5, 'similarity_boost': 0.75}
_a = Path('/storage/emulated/0/claudeopus/apis.txt'); _t = _a.read_text(encoding='utf-8', errors='ignore') if _a.exists() else ''  # na nuvem não tem chave: só monta o tempo
OR = (re.findall(r'openrouter new\s*:\s*(\S+)', _t, re.I) or ['sem-chave'])[0]; EL = [m.group(1) for m in re.finditer(r'^\s*eleven\s*labs[^:]*:\s*(\S+)', _t, re.I | re.M)]


def pede(url, body, cab, t=150):
    return urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers={'Content-Type': 'application/json', **cab}), timeout=t).read()


def saldo_or():
    d = json.loads(pede('https://openrouter.ai/api/v1/credits', None, {'Authorization': 'Bearer ' + OR}))['data']; return round(d['total_credits'] - d['total_usage'], 4)


_dir, _trava = None, Lock()
def direta():
    """(chave, letras que restam) da conta do ElevenLabs em dia."""
    global _dir
    with _trava:
        if _dir is not None: return max(_dir, key=lambda c: c[1]) if _dir else [None, 0]
        _dir = []
        for k in EL:
            try:
                d = json.loads(pede('https://api.elevenlabs.io/v1/user/subscription', None, {'xi-api-key': k}))
                if d.get('status') not in ('past_due', 'unpaid', 'incomplete'): _dir.append([k, d['character_limit'] - d['character_count']])
            except Exception as e: print('conta não respondeu', type(e).__name__)
    return max(_dir, key=lambda c: c[1]) if _dir else [None, 0]


def nome(q, texto): return hashlib.sha1(json.dumps([texto, VOZES[q], 'eleven_v4', AJ, 'pt']).encode()).hexdigest()[:16]
def rota(q): return 'direta'


def gera(par):
    q, texto = par; arq = CRU / f'{nome(q, texto)}.mp3'
    if arq.exists(): return 0, q
    for tent in range(5):
        try:
            if rota(q) == 'direta':
                c = direta()
                if c[1] < len(texto) + 5: raise SystemExit('sem cota na conta direta')
                c[1] -= len(texto)
                d = pede(f'https://api.elevenlabs.io/v1/text-to-speech/{VOZES[q]}?output_format=mp3_44100_128', dict(text=texto, model_id='eleven_v4', voice_settings=AJ, language_code='pt'), {'xi-api-key': c[0]})
            else:
                d = pede('https://openrouter.ai/api/v1/audio/speech', dict(model='elevenlabs/eleven-v4', input=texto, voice=VOZES[q], response_format='mp3', provider=dict(options=dict(elevenlabs=dict(language_code='pt', voice_settings=AJ)))), {'Authorization': 'Bearer ' + OR})
            if len(d) < 2000: raise ValueError('áudio vazio')
            arq.write_bytes(d); (CRU / f'{arq.stem}.json').write_text(json.dumps(dict(q=q, tx=texto), ensure_ascii=False)); return len(texto), q
        except urllib.error.HTTPError as e:
            m = e.read().decode('utf-8', 'replace').replace(OR, '***')[:240]
            if e.code in (401, 402, 403): return -1, f'{q}: {e.code} {m}'
            time.sleep(2 + tent * 3)
        except Exception as e: time.sleep(2 + tent * 3); m = str(e)[:120]
    return -1, f'{q}: {m}'


def dito(x):
    """texto que a voz lê: a fala com a marcação de atuação (o v4 interpreta, não lê em voz alta)."""
    return (f"[{x['tom']}] " if x.get('tom') else '') + (x.get('fala') or x['tx'])


def plano(it):
    """desfaz as listas dentro da cena (selo devolve dois itens)."""
    for x in it:
        if isinstance(x, list): yield from plano(x)
        else: yield x


def falas():
    from roteiro_churrasco import CENAS
    out = {}
    for _, it in CENAS:
        for x in plano(it):
            if x['k'] == 'N': out[('narrador', x.get('fala') or x['tx'])] = 1
            elif x['k'] in 'FP': out[(x.get('voz') or x['q'], dito(x))] = 1
    return list(out)


if __name__ == '__main__':
    L = falas(); novo = [p for p in L if not (CRU / f'{nome(*p)}.mp3').exists()]
    if '--so' in sys.argv: novo = novo[:int(sys.argv[sys.argv.index('--so') + 1])]
    n = {r: sum(len(t) for q, t in novo if rota(q) == r) for r in ('direta', 'openrouter')}
    print(f'{len(L)} falas, {len(novo)} por gerar | letras {n["direta"]} (conta direta tem {direta()[1]})')
    if '--gerar' in sys.argv:
        with ThreadPoolExecutor(1 if len(novo) < 20 else 4) as p: res = list(p.map(gera, novo))
        ruim = [r[1] for r in res if r[0] < 0]; print('geradas', sum(r[0] > 0 for r in res), 'letras', sum(max(0, r[0]) for r in res), '| falhas', len(ruim), ruim[:4])
