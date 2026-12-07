#!/usr/bin/env python3
"""O PORÃO: lê video/roteiro/roteiro_porao.py -> video/remotion/public/timeline_porao.json
+ vozes em video/remotion/public/porao/voz/ (cache por hash).

- Vozes só brasileiras (ElevenLabs eleven_v4, language_code 'pt'), cada arquivo normalizado para -16 LUFS.
- Pensamento ('pensa'): NUNCA sussurro; eco com aecho mantendo a voz normal.
- Rádio da espiã ('radio'): voz do MiniMax com filtro de rádio.
- Chave do ElevenLabs lida de apis.txt sem imprimir.
Flags: --contar (estima caracteres e duração sem gerar) | --sem-voz (duração estimada) | --checar-cota
"""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
PUB = ROOT / 'remotion' / 'public'
VOZ = PUB / 'porao' / 'voz'
VOZ.mkdir(parents=True, exist_ok=True)
FPS = 30
MODELO = 'eleven_v4'
AJUSTES = {'stability': 0.5, 'similarity_boost': 0.75}

NARRADOR = 'lvkgCBi6spByiTZMPJEK'  # Gabriel (voz do canal)
VOZES = {
    'sonnet': 'fs3nd19KF2GO2hLTzkBm',    # Lucinda - senhora rouca (a dona)
    'minimax': '7u8qsX4HQsSHJ0f8xsQZ',   # João Pedro - tímido/nervoso
    'mimo': 'x3mAOLD9WzlmrFCwA1S3',      # Evelin Perdomo - suave
    'qwen': 'GM2UA3fbsIaLHcswCDX9',      # Nina M. (mesma voz do Paredão)
    'luna': '33B4UnXyTNbgLmdEDh5P',      # Keren (mesma voz do Paredão)
    'glm': 'ZYCQDYoXnl78dNdU6JeG',       # Arnold (mesma voz do Paredão)
    'deepseek': 'IKpiSijWzlhOL6uX83EH',  # Will - calmo e confiante
}
ECO = 'aecho=0.8:0.7:90|180:0.35|0.2,apad=pad_dur=0.35'
RADIO = 'highpass=f=350,lowpass=f=3200,acompressor=threshold=0.1:ratio=6,volume=1.6,apad=pad_dur=0.2'
EFEITO_SFX = {
    'tranca': ('batida-porta', 0.55), 'apaga': ('luzes', 0.5), 'armadilha': ('boom', 0.5), 'bilhete': ('pagina', 0.5),
    'alarme': ('emergencia', 0.4), 'porta_abre': ('alcapao', 0.55), 'tremor': ('bomba-distante', 0.5),
}
ENTRADA_SFX = {'whoosh': ('whoosh', 0.3), 'porta': ('batida-porta', 0.32), 'alarme': ('emergencia', 0.35), 'radio': ('radio-chiado', 0.35)}

CONTAR = '--contar' in sys.argv
SEM_VOZ = '--sem-voz' in sys.argv
MEMES = {m['id']: m for m in json.loads((PUB / 'gifs' / 'catalog.json').read_text(encoding='utf-8'))}
gasto = falta = total = 0


def chave():
    k = (os.environ.get('ELEVENLABS_API_KEY') or '').strip()
    if k:
        return k
    for arq in (Path('/storage/emulated/0/geminineon/apis.txt'), Path('/storage/emulated/0/claudeopus/apis.txt')):
        if not arq.exists():
            continue
        for pad in (r'^\s*eleven\s*labs\s+v2\s+nova\s+api\s*[:=]\s*(.+)$', r'^\s*eleven\s*labs\s+api\s*[:=]\s*(.+)$'):
            for linha in arq.read_text(encoding='utf-8', errors='replace').splitlines():
                m = re.match(pad, linha, re.I)
                if m and m.group(1).strip():
                    return m.group(1).strip().strip('"\'')
    raise SystemExit('SEM CHAVE do ElevenLabs')


def cota():
    r = urllib.request.Request('https://api.elevenlabs.io/v1/user/subscription', headers={'xi-api-key': chave()})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    return int(d['character_count']), int(d['character_limit'])


def dur(f):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def tts(texto, voz, filtro=None):
    """Gera (ou reaproveita) a voz; devolve (caminho relativo ao public, duração em s)."""
    global gasto, falta, total
    total += len(texto)
    h = hashlib.sha1(json.dumps([texto, voz, filtro, MODELO, 'pt', 'lufs16']).encode()).hexdigest()[:16]
    mp3 = VOZ / f'{h}.mp3'
    est = max(0.8, len(texto) / 14.5)
    if not mp3.exists():
        if SEM_VOZ:
            return None, est
        if CONTAR:
            falta += len(texto)
            return None, est
        body = json.dumps({'text': texto, 'model_id': MODELO, 'voice_settings': AJUSTES, 'language_code': 'pt'}).encode()
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{voz}?output_format=mp3_44100_128',
                                     data=body, headers={'xi-api-key': chave(), 'Content-Type': 'application/json'})
        cru = VOZ / f'{h}_cru.mp3'
        for tent in range(12):
            try:
                cru.write_bytes(urllib.request.urlopen(req, timeout=180).read())
                break
            except urllib.error.HTTPError as e:
                corpo = e.read().decode('utf-8', 'replace')
                if 'quota' in corpo.lower() or e.code in (401, 402):
                    raise SystemExit(f'SEM_COTA no ElevenLabs (gerados {gasto} nesta rodada): {corpo[:160]}')
                if tent == 11:
                    raise
                time.sleep(5)
            except Exception:  # noqa: BLE001  (rede instável: tenta de novo)
                if tent == 11:
                    raise
                time.sleep(10)
        gasto += len(texto)
        af = 'loudnorm=I=-16:TP=-1.5:LRA=11'
        if filtro:
            af = filtro + ',' + af
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(cru), '-af', af, '-ar', '44100', '-b:a', '128k', str(mp3)], check=True)
        cru.unlink()
        print(f'  voz {h} ({len(texto)} chars) {texto[:60]}', flush=True)
    return f'porao/voz/{h}.mp3', dur(mp3)


def sfx(nome):
    for pasta in ('sfx', 'sfx_au2', 'sfx_au4', 'sfx_jogo'):
        if (PUB / pasta / f'{nome}.mp3').exists():
            return f'{pasta}/{nome}.mp3'
    raise SystemExit(f'efeito sonoro {nome} não existe')


def dur_selo(texto, minimo=1.6, maximo=3.0):
    return round(min(maximo, max(minimo, 0.9 + 0.3 * len(texto.split()))) * FPS)


def hud_partida():
    """Dígitos descobertos pelo grupo ao longo do tempo (do log), para o HUD."""
    log = json.loads((REPO / 'escape' / 'logs' / 'partida_oficial.json').read_text(encoding='utf-8'))
    codigo = ''.join(str(x) for x in log['codigo'])
    pos = {'adega': 0, 'deposito': 1, 'caldeira': 2, 'lavanderia': 3}
    achados = []  # (dia, rodada, posicao)
    radios = []  # (dia, rodada) de cada rádio do espião
    for e in log['eventos']:
        if e['tipo'] == 'radio':
            radios.append((e['dia'], e['rodada']))
        if e['tipo'] == 'busca':
            for a in e.get('achou') or []:
                if not a.get('falso') and e['area'] in pos:
                    achados.append((e['dia'], e['rodada'], pos[e['area']]))
    return codigo, achados, radios


def main():
    if '--checar-cota' in sys.argv:
        u, l = cota()
        print(f'{u} / {l} (restam {l - u})')
        return
    spec = importlib.util.spec_from_file_location('roteiro_porao', ROOT / 'roteiro' / 'roteiro_porao.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    codigo, achados, radios = hud_partida()
    memes_usados = []
    cenas = []
    cortados = 0
    for c in mod.CENAS:
        t = 0.0
        over, audio = [], []
        narras = []  # (encenação) início, duração e texto de cada narração: a composição sincroniza a animação com a fala
        fim_selo = 0
        ultimo_selo = None
        ult = None
        ent = c.get('entrada')
        if ent in ENTRADA_SFX:
            n, v = ENTRADA_SFX[ent]
            audio.append(dict(src=sfx(n), at=0, vol=v))
        if c.get('cap'):
            if not ent:
                audio.append(dict(src=sfx('whoosh'), at=0, vol=0.32))
            t += 0.6
        for it in c['itens']:
            k = it[0]
            if k not in ('s', 'p', 'meme'):
                ult = k
            at = round(t * FPS)
            if k == 'n':
                src, d = tts(it[1], NARRADOR)
                if src:
                    audio.append(dict(src=src, at=at, vol=1.0))
                over.append(dict(tipo='narra', at=at, dur=round(d * FPS)))
                narras.append(dict(at=at, dur=round(d * FPS), texto=it[1]))
                t += d + 0.12
            elif k in ('fala', 'pensa', 'radio', 'dona'):
                if k in ('fala', 'pensa'):
                    ia, texto = it[1], it[2]
                elif k == 'radio':
                    ia, texto = 'minimax', it[1]
                else:
                    ia, texto = 'sonnet', it[1]
                for ant in reversed(over):  # dois balões nunca sobrepostos
                    if ant['tipo'] in ('fala', 'pensa', 'radio', 'dona'):
                        if ant['at'] + ant['dur'] > at:
                            ant['dur'] = max(1, at - ant['at'])
                        break
                filtro = ECO if k == 'pensa' else (RADIO if k == 'radio' else None)
                src, d = tts(texto, VOZES[ia], filtro)
                if src:
                    audio.append(dict(src=src, at=at, vol=1.0))
                    if k == 'radio':
                        audio.append(dict(src=sfx('radio-chiado'), at=max(0, at - 6), vol=0.25))
                o = dict(tipo=k, at=at, dur=round((d + 0.5) * FPS), texto=texto)
                if k in ('fala', 'pensa'):
                    o['ia'] = ia
                over.append(o)
                t += d + 0.25
            elif k == 'selo':
                d = dur_selo(it[1])
                a = max(at, fim_selo)
                fim_selo = a + d
                ultimo_selo = dict(tipo='selo', at=a, dur=d, texto=it[1], cor=it[2] if len(it) > 2 else '#ef4444')
                over.append(ultimo_selo)
                audio.append(dict(src=sfx('pop'), at=a, vol=0.45))
            elif k == 'meme':
                m = MEMES[it[1]]
                memes_usados.append(it[1])
                if ult == 'selo' and ultimo_selo is not None:
                    a, d = ultimo_selo['at'], ultimo_selo['dur']
                else:
                    a, d = at, 66
                over.append(dict(tipo='meme', at=a, dur=d, id=it[1],
                                 info=dict(file=Path(m['file_gif']).name, width=m['width'], height=m['height'])))
            elif k == 'numero':
                over.append(dict(tipo='numero', at=at, dur=75, texto=it[1], sub=it[2] if len(it) > 2 else None))
                audio.append(dict(src=sfx('impact-epic'), at=at, vol=0.4))
            elif k == 'segredo':
                d = dur_selo(it[1], 2.4, 4.0)
                over.append(dict(tipo='segredo', at=at, dur=d, texto=it[1]))
                audio.append(dict(src=sfx('shhh'), at=at, vol=0.4))
            elif k == 'pista':
                over.append(dict(tipo='pista', at=at, dur=dur_selo(it[2], 2.4, 3.6), area=it[1], texto=it[2],
                                 falsa=bool(it[3]) if len(it) > 3 else False, quem=it[4] if len(it) > 4 else None))
                audio.append(dict(src=sfx('pagina'), at=at, vol=0.5))
            elif k == 'acao':
                over.append(dict(tipo='acao', at=at, dur=1, ia=it[1], estado=it[2]))
            elif k == 'anda':
                over.append(dict(tipo='anda', at=at, dur=45, ia=it[1], area=it[2]))
                audio.append(dict(src=sfx('passos'), at=at, vol=0.35))
            elif k == 'efeito':
                over.append(dict(tipo='efeito', at=at, dur=36, nome=it[1]))
                if it[1] in EFEITO_SFX:
                    n, v = EFEITO_SFX[it[1]]
                    audio.append(dict(src=sfx(n), at=at, vol=v))
            elif k == 's':
                audio.append(dict(src=sfx(it[1]), at=at, vol=float(it[2]) if len(it) > 2 else 0.5))
            elif k == 'p':
                t += float(it[1])
            else:
                raise SystemExit(f"cena {c['id']}: item desconhecido {k}")
        cur = round(t * FPS)
        fim_over = max((o['at'] + o['dur'] for o in over if o['tipo'] not in ('acao',)), default=0)
        dur_c = max(45, cur + 12, fim_over + 6)
        for o in over:
            if o['tipo'] == 'acao':
                o['dur'] = dur_c - o['at']
            if o['at'] + o['dur'] > dur_c:
                cortados += 1
        dia, rod = c.get('dia', 0), c.get('rodada', 0)
        desc = {p for (d, r, p) in achados if (d, r) <= (dia, rod)}
        digitos = ''.join(codigo[i] if i in desc else '_' for i in range(4))
        hud = dict(dia=dia, rodada=rod, digitos=digitos, lider='qwen' if dia >= 3 else None,
                   vivos=['minimax', 'qwen', 'luna', 'mimo', 'glm', 'deepseek'], esconder=bool(c.get('sem_hud')),
                   radios=sum(1 for x in radios if x <= (dia, rod)))
        visual = dict(c['visual'], narras=narras) if c['visual'].get('tipo') == 'encenacao' else c['visual']
        cenas.append(dict(id=c['id'], dia=dia, rodada=rod, dur=dur_c, cap=c.get('cap'), musica=c.get('musica'),
                          entrada=ent, visual=visual, over=over, audio=audio, hud=hud))
    tot = sum(c['dur'] for c in cenas) / FPS
    rep = [m for m in set(memes_usados) if memes_usados.count(m) > 1]
    print(f'{len(cenas)} cenas, {tot / 60:.2f} min; texto {total} chars; falta gerar {falta}; memes {len(memes_usados)} '
          f'(repetidos: {rep or "nenhum"}); overlays cortados: {cortados}')
    if CONTAR:
        u, l = cota()
        print(f'cota ElevenLabs: usados {u}/{l} (restam {l - u})')
        return
    (PUB / 'timeline_porao.json').write_text(json.dumps(dict(fps=FPS, cenas=cenas, hud=dict(codigo=codigo)), ensure_ascii=False), encoding='utf-8')
    print('gravado', PUB / 'timeline_porao.json', '| gasto nesta rodada:', gasto)


if __name__ == '__main__':
    main()
