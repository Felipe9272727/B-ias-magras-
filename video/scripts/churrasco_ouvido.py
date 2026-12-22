"""Ouve as falas de o CHURRASCO: transcreve cada áudio pronto (Scribe), guarda o tempo de cada palavra e aponta o que saiu diferente ou sussurrado.
Uso: churrasco_ouvido.py ouvir [parte de n]   |   churrasco_ouvido.py conferir"""
import array, difflib, json, math, re, sys, unicodedata, urllib.request, uuid, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / 'video/youtube/churrasco'), str(R / 'video/scripts')]
import churrasco_voz as V  # noqa: E402
from roteiro_churrasco import CENAS  # noqa: E402
OUV = V.BASE / 'ouvido'; OUV.mkdir(exist_ok=True); PR = V.BASE / 'pronta'
nz = lambda s: re.sub(r'[^a-z0-9 ]+', '', ''.join(c for c in unicodedata.normalize('NFD', re.sub(r'[\[(][^\])]*[\])]', ' ', s).lower().replace('-', ' ')) if unicodedata.category(c) != 'Mn')).split()  # noqa: E731


def itens():
    for cena, it in CENAS:
        for x in V.plano(it):
            if x['k'] in 'NFP':
                q, tx = ('narrador', x.get('fala') or x['tx']) if x['k'] == 'N' else (x.get('voz') or x['q'], V.dito(x)); yield cena, q, tx, x['k'], f"{V.nome(q, tx)}{'_eco' if x['k'] == 'P' else '_curto' if x.get('curto') else ''}"


def ouve(n):
    s = OUV / f'{n}.json'
    if s.exists(): return 0
    b = '----' + uuid.uuid4().hex; campo = lambda k, v: f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()  # noqa: E731
    corpo = campo('model_id', 'scribe_v2') + campo('language_code', 'por') + campo('tag_audio_events', 'true') + campo('timestamps_granularity', 'word') + f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode() + (PR / f'{n}.wav').read_bytes() + f'\r\n--{b}--\r\n'.encode()
    for _ in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io/v1/speech-to-text', data=corpo, headers={'xi-api-key': V.direta()[0], 'Content-Type': 'multipart/form-data; boundary=' + b}), timeout=90))
            s.write_text(json.dumps(dict(tx=d['text'], w=[[w['text'], round(w['start'], 2), round(w['end'], 2)] for w in d['words'] if w['type'] == 'word'], ev=[w['text'] for w in d['words'] if w['type'] == 'audio_event']), ensure_ascii=False)); return 1
        except Exception as e: err = type(e).__name__ + str(getattr(e, 'code', ''))
    return err


def voz_de_verdade(n):
    """fração dos trechos fortes com corda vocal vibrando (sussurro não tem): pico da autocorrelação entre 70 e 400 Hz."""
    with wave.open(str(PR / f'{n}.wav')) as f: a = array.array('h', f.readframes(f.getnframes()))[::4]; sr = 11025
    J = 440; bons = tot = 0; picos = [max(abs(x) for x in a[k:k + J]) for k in range(0, len(a) - J, J * 3)]; lim = max(picos) * 0.25
    for i, k in enumerate(range(0, len(a) - J, J * 3)):
        if picos[i] < lim: continue
        s = a[k:k + J]; e = sum(x * x for x in s) or 1; tot += 1; bons += max(sum(s[j] * s[j + L] for j in range(0, J - L, 2)) * 2 * J / (J - L) for L in range(28, 158, 3)) / e > 0.42
    return bons / max(1, tot)


if __name__ == '__main__':
    L = list(itens())
    if sys.argv[1] == 'ouvir':
        k, m = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 1); V.direta()
        with ThreadPoolExecutor(4) as p: r = list(p.map(ouve, sorted({x[4] for x in L})[k::m]))
        print('novas', r.count(1), 'erros', [x for x in r if isinstance(x, str)][:5], 'conta', V.direta()[1])
    else:
        for cena, q, tx, k, n in L:
            d = json.loads((OUV / f'{n}.json').read_text()); a, b = nz(tx.replace('iás', 'ias')), nz(d['tx'])
            s = difflib.SequenceMatcher(None, ''.join(a), ''.join(b)).ratio(); v = voz_de_verdade(n)
            if s < 0.93 or v < 0.4 or d['ev']: print(f"{s:.2f} voz {v:.2f} {cena:9s} {q:9s} | {tx[:120]} || {d['tx'][:120]} {d['ev'] or ''}")
