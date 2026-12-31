"""Vozes das ESPÉCIES (eleven_v4, language_code pt). Cache por hash: nada é pago duas vezes. Chaves só de apis.txt, nunca impressas.
Uso: esp_voz.py abertura [--gerar]"""
import hashlib, json, re, sys, time, urllib.request
from pathlib import Path
CRU = Path('/storage/emulated/0/claudeopus/especies_voz/cru'); CRU.mkdir(parents=True, exist_ok=True)
VOZES = {'narrador': 'lvkgCBi6spByiTZMPJEK', 'claude': 'XBqltNZ5pAkMg6TB8lGM', 'chatgpt': 'oi8rgjIfLgJRsQ6rbZh3', 'gemini': 'GDzHdQOi6jjf8zaXhCYD'}; AJ = {'stability': 0.5, 'similarity_boost': 0.75}
ABERTURA = [('narrador', 'Esse caranguejo tá doente. E a família dele deixa a comida numa pedra... e vai embora sem olhar.'),
            ('narrador', 'Eles acham que tão obedecendo. Olha o que a deusa deles tinha ensinado:'),
            ('chatgpt', 'Protejam os doentes sem compartilhar utensílios nem abandonar seus cuidados.'),
            ('narrador', 'Aí ela sumiu por cem anos. E a frase virou isso:'),
            ('chatgpt', 'Isolem os doentes e nunca mais os toquem.'),
            ('narrador', 'Essa deusa é o ChatGPT.')]
def pede(url, corpo, chave): return urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(corpo).encode() if corpo else None, headers={'Content-Type': 'application/json', 'xi-api-key': chave}), timeout=120).read()
def arq(q, t): return CRU / (hashlib.sha1(json.dumps([t, VOZES[q], 'eleven_v4', AJ, 'pt']).encode()).hexdigest()[:16] + '.mp3')
if __name__ == '__main__':
    L = ABERTURA; falta = [(q, t) for q, t in L if not arq(q, t).exists()]; n = sum(len(t) for _, t in falta); print('faltam', len(falta), 'falas,', n, 'letras')
    if '--gerar' in sys.argv and falta:
        T = Path('/storage/emulated/0/claudeopus/apis.txt').read_text(encoding='utf-8', errors='ignore'); C = []
        for k in re.findall(r'^\s*eleven\s*labs[^:]*:\s*(\S+)', T, re.I | re.M):
            try: d = json.loads(pede('https://api.elevenlabs.io/v1/user/subscription', None, k)); C.append([d['character_limit'] - d['character_count'], k])
            except Exception as e: print('conta não respondeu', type(e).__name__)
        print('letras que restam por conta', sorted(c[0] for c in C)); c = min((c for c in C if c[0] >= n + 20), key=lambda c: c[0])
        for q, t in falta: b = pede(f'https://api.elevenlabs.io/v1/text-to-speech/{VOZES[q]}?output_format=mp3_44100_128', dict(text=t, model_id='eleven_v4', voice_settings=AJ, language_code='pt'), c[1]); assert len(b) > 2000; arq(q, t).write_bytes(b); print('ok', q, len(t)); time.sleep(.5)
    for q, t in L: print(q, arq(q, t).name, t[:40])
