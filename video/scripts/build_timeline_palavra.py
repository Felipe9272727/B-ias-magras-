#!/usr/bin/env python3
"""Monta public/timeline_palavra.json a partir de video/youtube/palavra/roteiro_palavra.py (CENAS).

Economia de voz (sem perder qualidade; sempre eleven_v4):
- o áudio CRU do ElevenLabs fica em palavra/voz_cru (hash de texto+voz+modelo+ajustes): mudar eco/volume não paga de novo;
- a conta que zera ANTES é gasta primeiro; se ela não tiver saldo para a fala, passa para a outra;
- voz só com --voz (roteiro fechado); sem a flag, estima as durações e grava a timeline muda;
- a conferência de pronúncia (--conferir) transcreve o áudio que já existe.
Uso: build_timeline_palavra.py [--contar] [--voz] [--conferir]
"""
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PUB = REPO / 'video' / 'remotion' / 'public'
VOZ, CRU = PUB / 'palavra' / 'voz', REPO / 'palavra' / 'voz_cru'
VOZ.mkdir(parents=True, exist_ok=True)
CRU.mkdir(parents=True, exist_ok=True)
FPS, MODELO, AJUSTES = 30, 'eleven_v4', {'stability': 0.5, 'similarity_boost': 0.75}
VOZES = {k: v for k, v in json.loads((REPO / 'jogos' / 'vozes.json').read_text(encoding='utf-8')).items() if not k.startswith('_')}
ECO = 'aecho=0.8:0.7:90|180:0.35|0.2,apad=pad_dur=0.35'
MEMES = {m['id']: m for m in json.loads((PUB / 'gifs' / 'catalog.json').read_text(encoding='utf-8'))}
COM_VOZ, CONTAR = '--voz' in sys.argv, '--contar' in sys.argv
APIS = Path('/storage/emulated/0/claudeopus/apis.txt')


def api(url, chave, body=None, cab=None, timeout=180):
    h = {'xi-api-key': chave, **(cab or {})}
    return urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h), timeout=timeout).read()


_contas = None


def contas():
    """[(reset, chave, restam)] da que zera antes para a que zera depois."""
    global _contas
    if _contas is None:
        lista = []
        for m in re.finditer(r'^\s*eleven\s*labs[^:]*:\s*(\S+)', APIS.read_text(errors='ignore'), re.I | re.M):
            d = json.loads(api('https://api.elevenlabs.io/v1/user/subscription', m.group(1)))
            if d.get('status') in ('past_due', 'unpaid', 'incomplete'):
                print('conta com pagamento pendente: pulada')
                continue
            lista.append([d['next_character_count_reset_unix'], m.group(1), d['character_limit'] - d['character_count']])
        _contas = sorted(lista, key=lambda c: c[0])
    return _contas


def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True, check=True).stdout)


def h_cru(texto, voz):
    return hashlib.sha1(json.dumps([texto, voz, MODELO, AJUSTES, 'pt']).encode()).hexdigest()[:16]


def gera_cru(par):
    texto, voz = par
    contas()
    arq = CRU / f'{h_cru(texto, voz)}.mp3'
    if arq.exists():
        return 0
    body = json.dumps({'text': texto, 'model_id': MODELO, 'voice_settings': AJUSTES, 'language_code': 'pt'}).encode()
    for tent in range(8):
        conta = next((c for c in contas() if c[2] >= len(texto) + 5), None)
        if not conta:
            raise SystemExit('SEM COTA nas duas contas')
        try:
            conta[2] -= len(texto)
            dados = api(f'https://api.elevenlabs.io/v1/text-to-speech/{voz}?output_format=mp3_44100_128', conta[1], body, {'Content-Type': 'application/json'})
            arq.write_bytes(dados)
            return len(texto)
        except urllib.error.HTTPError as e:
            corpo = e.read().decode('utf-8', 'replace')
            conta[2] += len(texto)
            if 'quota' in corpo.lower() or e.code in (401, 402):
                conta[2] = 0
            elif 'voice' in corpo.lower() and e.code in (400, 404):
                print('voz indisponível nesta conta:', voz, corpo[:120])
                conta[2] = 0
            time.sleep(2 + tent * 2)
        except Exception:  # noqa: BLE001
            conta[2] += len(texto)
            time.sleep(3 + tent * 3)
    raise SystemExit(f'falhou: {texto[:60]}')


def tts(texto, quem, eco=False):
    """(src, duração). Sem voz gerada: duração estimada."""
    voz = VOZES[quem]
    cru = CRU / f'{h_cru(texto, voz)}.mp3'
    if not cru.exists():
        return None, max(0.75, len(texto) / 14.2) + (0.35 if eco else 0)
    nome = cru.stem + ('_eco' if eco else '')
    mp3 = VOZ / f'{nome}.mp3'
    if not mp3.exists():
        # corta silêncio das pontas e põe todo mundo em -16 LUFS; palavras soltas são curtas demais para o loudnorm medir bem
        af = 'silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-48dB:start_silence=0.12,areverse'
        af += (',' + ECO if eco else '') + ',loudnorm=I=-16:TP=-1.5:LRA=11'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(cru), '-af', af, '-ar', '44100', '-b:a', '128k', str(mp3)], check=True)
    return f'palavra/voz/{nome}.mp3', dur(mp3)


SFX_OK = None


def sfx(nome):
    for pasta in ('sfx', 'sfx_au2', 'sfx_au4', 'sfx_jogo'):
        if f'{pasta}/{nome}.mp3' in SFX_OK:
            return f'{pasta}/{nome}.mp3'
    raise SystemExit(f'efeito sonoro {nome} não existe')


def dur_selo(tx, mi=2.2, ma=3.4):
    return round(min(ma, max(mi, 0.9 + 0.3 * len(tx.split()))) * FPS)


def falas(cenas):
    """Todas as vozes do roteiro, sem repetição: (texto falado, id da voz)."""
    out = {}
    for c in cenas:
        for it in c['itens']:
            if it[0] == 'n':
                out[(it[1], VOZES['narrador'])] = 1
            elif it[0] in ('fala', 'pensa'):
                out[(it[3] if len(it) > 3 and it[3] else it[2], VOZES[it[1]])] = 1
            elif it[0] == 'dica':
                out[(voz_dica(it), VOZES[it[1]])] = 1
    return list(out)


def voz_dica(it):
    op = it[3] if len(it) > 3 else {}
    return op.get('voz') or it[2].strip('.') + '.'


def monta(cenas):
    out, memes = [], []
    for c in cenas:
        t, over, audio = 0.0, [], []
        vis = json.loads(json.dumps(c['visual']))
        selo = None
        ult = None
        t += 1.35 if vis.get('abre') else 0.35
        if vis.get('abre'):
            audio.append(dict(src=sfx('swoosh-air'), at=6, vol=0.45))
        n_voto, voto_fim = 0, 0.0
        for it in c['itens']:
            k = it[0]
            if vis['tipo'] == 'duelo' and k in ('fala', 'pensa'):  # no duelo o meme fica no meio: espera sair para abrir o balão
                t = max([t] + [(o['at'] + o['dur']) / FPS for o in over if o['tipo'] == 'meme'])
            at = round(t * FPS)
            op = it[-1] if isinstance(it[-1], dict) else {}
            if k == 'n':
                src, d = tts(it[1], 'narrador')
                if src:
                    audio.append(dict(src=src, at=at, vol=1.0))
                over.append(dict(tipo='narra', at=at, dur=round(d * FPS)))
                t += d + 0.42
            elif k in ('fala', 'pensa'):
                src, d = tts(it[3] if len(it) > 3 and it[3] else it[2], it[1], k == 'pensa')
                if src:
                    audio.append(dict(src=src, at=at + 6, vol=1.0))
                rap = op.get('rapida')
                over.append(dict(tipo=k, at=at, dur=round((d + (0.4 if rap else 0.7)) * FPS), ia=it[1], texto=it[2]))
                t += d + (0.4 if rap else 0.95)
            elif k == 'dica':
                src, d = tts(voz_dica(it), it[1])
                seg = max(1.75 if op.get('palpite') else 1.2, d + 0.55)
                if src:
                    audio.append(dict(src=src, at=at + 5, vol=1.0))
                audio.append(dict(src=sfx('pop'), at=at + 8, vol=0.3))
                over.append(dict(tipo='dica', at=at, dur=round(seg * FPS), ia=it[1], texto=it[2], rodada=op.get('rodada', 1), palpite=op.get('palpite')))
                t += seg
            elif k == 'selo':
                d = dur_selo(it[1])
                a = max(at, selo['at'] + selo['dur'] if selo else 0)
                selo = dict(tipo='selo', at=a, dur=d, texto=it[1], cor=it[2] if len(it) > 2 else '#e0483e')
                over.append(selo)
                audio.append(dict(src=sfx('voto'), at=a, vol=0.5))
                t = max(t, a / FPS) + 0.55
            elif k == 'meme':
                m = MEMES[it[1]]
                memes.append(it[1])
                a, d = (selo['at'], selo['dur']) if ult == 'selo' and selo else (at, 78)
                over.append(dict(tipo='meme', at=a, dur=d, id=it[1], lado=it[2] if len(it) > 2 else 'dir', info=dict(file=Path(m['file_gif']).name, width=m['width'], height=m['height'])))
                if ult != 'selo':
                    t += 0.3
            elif k == 'numero':
                bal = next((o for o in reversed(over) if o['tipo'] in ('fala', 'pensa', 'dica', 'selo')), None)
                if bal:
                    at = max(at, bal['at'] + bal['dur'])
                over.append(dict(tipo='numero', at=at, dur=66, texto=it[1], sub=it[2] if len(it) > 2 else None))
                audio.append(dict(src=sfx('impact-epic'), at=at, vol=0.45))
                t = at / FPS + 2.3
            elif k == 'comentario':
                d = 112
                over.append(dict(tipo='comentario', at=at, dur=d, nome=it[1], texto=it[2]))
                audio.append(dict(src=sfx('notification-pop'), at=at, vol=0.5))
                t += 0.4
            elif k == 'acao':
                over.append(dict(tipo='acao', at=at, dur=0, ia=it[1], estado=it[2]))
            elif k == 'foco':
                over.append(dict(tipo='foco', at=at, dur=round(it[2] * FPS), ia=it[1]))
            elif k == 'votos':  # todas as cédulas restantes (ou n), uma a cada `passo` s
                tot = len(vis['votos'])
                q = it[1] if len(it) > 1 and it[1] else tot - n_voto
                passo = it[2] if len(it) > 2 and not isinstance(it[2], dict) else 0.5
                t = max(t, voto_fim)
                for j in range(q):
                    a = round((t + j * passo) * FPS)
                    over.append(dict(tipo='voto', at=a, dur=0, k=n_voto))
                    audio.append(dict(src=sfx('pagina'), at=a, vol=0.4))
                    audio.append(dict(src=sfx('largar-item'), at=a + 14, vol=0.4))
                    n_voto += 1
                voto_fim = t + q * passo + 0.2
                t += 0.45 if op.get('solto') else q * passo + 0.45  # solto: a voz entra enquanto as cédulas caem
            elif k in ('palpite', 'vira', 'premio', 'passo'):
                over.append(dict(tipo=k, at=at, dur=0, k=it[1]))
                som = {'palpite': ('pop', 0.45), 'vira': ('pagina', 0.7), 'premio': ('tada' if it[1] == 99 else 'swish-triple', 0.4), 'passo': ('swoosh-fly', 0.4)}[k]
                audio.append(dict(src=sfx(som[0]), at=at, vol=som[1]))
                t += it[2] if len(it) > 2 and not isinstance(it[2], dict) else 0.35
            elif k == 's':
                audio.append(dict(src=sfx(it[1]), at=at, vol=it[2] if len(it) > 2 else 0.5))
            elif k == 'p':
                t += it[1]
            else:
                raise SystemExit(f"{c['id']}: item desconhecido {k}")
            ult = k
        fim = max([o['at'] + o['dur'] for o in over], default=0)
        d = max(50, round(t * FPS) + 8, fim + 6, round(voto_fim * FPS) + 20) + (24 if vis.get('fecha') else 0)
        for o in over:
            if o['dur'] == 0:
                o['dur'] = d - o['at'] + 20
        out.append(dict(id=c['id'], dur=d, musica=c.get('musica'), visual=vis, over=over, audio=audio))
    return out, memes


def confere(cenas):
    """Transcreve (Scribe) o áudio que já existe e lista o que saiu diferente do texto."""
    nm = lambda s: re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()).split()

    def um(par):
        arq = CRU / f'{h_cru(*par)}.mp3'
        cache = arq.with_suffix('.txt')
        if not cache.exists():
            bd = uuid.uuid4().hex
            corpo = (f'--{bd}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\nscribe_v1\r\n--{bd}\r\nContent-Disposition: form-data; name="language_code"\r\n\r\npor\r\n'
                     f'--{bd}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n').encode() + arq.read_bytes() + f'\r\n--{bd}--\r\n'.encode()
            cache.write_text(json.loads(api('https://api.elevenlabs.io/v1/speech-to-text', contas()[0][1], corpo, {'Content-Type': f'multipart/form-data; boundary={bd}'}))['text'])
        return par[0], cache.read_text()
    with ThreadPoolExecutor(6) as ex:
        for tx, ouvido in ex.map(um, falas(cenas)):
            a, b = nm(tx), nm(ouvido)
            dif = len(set(a) ^ set(b))
            if dif > max(1, len(a) * 0.25) or (len(a) <= 2 and a != b):
                print(f'  TEXTO: {tx}\n  OUVIU: {ouvido}\n')


def main():
    global SFX_OK
    SFX_OK = set((REPO / 'video' / 'scripts' / 'palavra_sfx.txt').read_text().split())
    spec = importlib.util.spec_from_file_location('rp', REPO / 'video' / 'youtube' / 'palavra' / 'roteiro_palavra.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    fs = falas(m.CENAS)
    falta = [f for f in fs if not (CRU / f'{h_cru(*f)}.mp3').exists()]
    print(f'vozes: {len(fs)} ({sum(len(a) for a, _ in fs)} caracteres); faltam {len(falta)} ({sum(len(a) for a, _ in falta)} caracteres)')
    if CONTAR or COM_VOZ:
        print('contas (restam):', [(time.strftime('%d/%m', time.gmtime(c[0])), c[2]) for c in contas()])
    if COM_VOZ and falta:
        with ThreadPoolExecutor(3) as ex:
            print('gastos:', sum(ex.map(gera_cru, falta)), 'caracteres')
    if '--conferir' in sys.argv:
        return confere(m.CENAS)
    cenas, memes = monta(m.CENAS)
    tot = sum(c['dur'] for c in cenas) / FPS
    print(f'{len(cenas)} cenas, {int(tot // 60)}:{int(tot % 60):02d}; memes {len(memes)}; repetidos: {sorted({x for x in memes if memes.count(x) > 1}) or "nenhum"}')
    ini = 0
    for c in cenas:
        if '--lista' in sys.argv:
            print(f"  {int(ini / 30 // 60)}:{int(ini / 30 % 60):02d}  {c['id']:28s} {c['visual']['tipo']:7s} {c['dur'] / 30:5.1f}s")
        ini += c['dur']
    (PUB / 'timeline_palavra.json').write_text(json.dumps(dict(fps=FPS, cenas=cenas), ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main()
