#!/usr/bin/env python3
"""OS JOGOS DA INFÂNCIA: lê video/youtube/jogos/roteiro_jogos.py -> video/remotion/public/timeline_jogos.json
+ vozes em video/remotion/public/jogos/voz/ (cache por sha1). Contrato: video/youtube/jogos/ESQUEMA.md.

Base: build_timeline_porao.py (mesmas regras de tempo).
- Vozes de jogos/vozes.json, todas brasileiras (ElevenLabs eleven_v4, language_code 'pt'), cada arquivo a -16 LUFS.
- Pensamento ('pensa'): NUNCA sussurro; ECO com aecho mantendo a voz normal (o mesmo filtro do Porão).
- Fala/pensa: a TELA mostra o texto do log; a VOZ lê a versão com acentos e números por extenso (4º campo do item).
- HUD: o estado no começo de cada cena sai das eliminações já vistas (cada `elimina` soma 1.000 no prêmio).
Flags: --contar (caracteres e duração, sem gerar) | --sem-voz (grava a timeline com duração estimada) | --checar-cota
       --scribe "texto" voz  (gera uma amostra e transcreve no Scribe, para conferir pronúncia)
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
VOZ = PUB / 'jogos' / 'voz'
VOZ.mkdir(parents=True, exist_ok=True)
FPS = 30
MODELO = 'eleven_v4'
AJUSTES = {'stability': 0.5, 'similarity_boost': 0.75}
VOZES = {k: v for k, v in json.loads((REPO / 'jogos' / 'vozes.json').read_text(encoding='utf-8')).items() if not k.startswith('_')}
NARRADOR = VOZES['narrador']
ECO = 'aecho=0.8:0.7:90|180:0.35|0.2,apad=pad_dur=0.35'
MOEDAS = 1000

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
    est = max(0.8, len(texto) / 14.5) + (0.35 if filtro else 0)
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
    return f'jogos/voz/{h}.mp3', dur(mp3)


def sfx(nome):
    for pasta in ('jogos/sfx', 'sfx', 'sfx_au2', 'sfx_au4', 'sfx_jogo'):
        if (PUB / pasta / f'{nome}.mp3').exists():
            return f'{pasta}/{nome}.mp3'
    raise SystemExit(f'efeito sonoro {nome} não existe')


# R5 (ritmo): respiro entre vozes e segurada depois de virada/eliminação
RESPIRO = 0.6
SEGURA = 1.8


def dur_selo(texto, minimo=2.5, maximo=3.4):  # R5: selo fica o tempo de ler (>= 2,5 s)
    return round(min(maximo, max(minimo, 0.9 + 0.3 * len(texto.split()))) * FPS)


def scribe(texto, voz):
    """amostra de pronúncia: gera a voz e transcreve no Scribe (gasta len(texto) caracteres)."""
    import uuid
    body = json.dumps({'text': texto, 'model_id': MODELO, 'voice_settings': AJUSTES, 'language_code': 'pt'}).encode()
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{voz}?output_format=mp3_44100_128',
                                 data=body, headers={'xi-api-key': chave(), 'Content-Type': 'application/json'})
    audio = urllib.request.urlopen(req, timeout=120).read()
    (VOZ / '_scribe.mp3').write_bytes(audio)
    bd = uuid.uuid4().hex
    corpo = (f'--{bd}\r\nContent-Disposition: form-data; name="model_id"\r\n\r\nscribe_v1\r\n--{bd}\r\nContent-Disposition: form-data; '
             f'name="language_code"\r\n\r\npor\r\n--{bd}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\n'
             f'Content-Type: audio/mpeg\r\n\r\n').encode() + audio + f'\r\n--{bd}--\r\n'.encode()
    r = urllib.request.Request('https://api.elevenlabs.io/v1/speech-to-text', data=corpo,
                               headers={'xi-api-key': chave(), 'Content-Type': f'multipart/form-data; boundary={bd}'})
    print('TEXTO :', texto)
    print('SCRIBE:', json.load(urllib.request.urlopen(r, timeout=180))['text'])


def main():
    if '--checar-cota' in sys.argv:
        u, l = cota()
        print(f'{u} / {l} (restam {l - u})')
        return
    if '--scribe' in sys.argv:
        i = sys.argv.index('--scribe')
        scribe(sys.argv[i + 1], VOZES.get(sys.argv[i + 2], sys.argv[i + 2]) if len(sys.argv) > i + 2 else NARRADOR)
        return
    spec = importlib.util.spec_from_file_location('roteiro_jogos', REPO / 'video' / 'youtube' / 'jogos' / 'roteiro_jogos.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    memes_usados = []
    cenas = []
    cortados = 0
    eliminadas = []  # ao longo do vídeo (ordem em que o vídeo mostra)
    for c in mod.CENAS:
        t = 0.0
        over, audio = [], []
        fim_selo = 0
        ultimo_selo = None
        ult = None
        pend_elim = False
        visual = json.loads(json.dumps(c['visual']))
        hud_ini = dict(jogo=c['jogo'], vivas=12 - len(eliminadas), valor=MOEDAS * len(eliminadas), eliminadas=list(eliminadas))
        hud_ini.update(c.get('hud') or {})
        if c.get('cap'):
            audio.append(dict(src=sfx('whoosh'), at=0, vol=0.32))
            t += 1.0
        for it in c['itens']:
            k = it[0]
            if k not in ('s', 'p', 'meme'):
                ult = k
            at = round(t * FPS)
            if pend_elim and k in ('n', 'fala', 'pensa', 'voz'):  # R5: depois da eliminação, 1,2 s sem voz (placa, som, reação)
                t += SEGURA - 0.3
                at = round(t * FPS)
                pend_elim = False
            if k == 'n':
                src, d = tts(it[1], NARRADOR)
                if src:
                    audio.append(dict(src=src, at=at, vol=1.0))
                over.append(dict(tipo='narra', at=at, dur=round(d * FPS)))
                t += d + RESPIRO
            elif k in ('fala', 'pensa'):
                ia, texto, falado = it[1], it[2], it[3]
                num = next((o for o in reversed(over) if o['tipo'] == 'numero'), None)
                if num and not num.get('fica') and num['at'] + num['dur'] > at:  # o número grande cobre o meio da tela: o balão espera 1,5 s dele
                    fim = num['at'] + 66
                    if at < fim:
                        t, at = fim / FPS, fim
                    num['dur'] = max(1, at - num['at'])
                for ant in reversed(over):  # dois balões nunca sobrepostos
                    if ant['tipo'] in ('fala', 'pensa'):
                        if ant['at'] + ant['dur'] > at:
                            ant['dur'] = max(1, at - ant['at'])
                        break
                src, d = tts(falado, VOZES[ia], ECO if k == 'pensa' else None)
                if src:
                    audio.append(dict(src=src, at=at, vol=1.0))
                over.append(dict(tipo=k, at=at, dur=round((d + 0.5) * FPS), ia=ia, texto=texto))
                t += d + RESPIRO + 0.1
            elif k == 'voz':  # só voz (ex.: a técnica escrita do biscoito, que já está na tela)
                src, d = tts(it[2], VOZES[it[1]])
                if src:
                    audio.append(dict(src=src, at=at, vol=1.0))
                over.append(dict(tipo='acao', at=at, dur=round(d * FPS), ia=it[1], estado='falando'))
                t += d + RESPIRO
            elif k == 'selo':
                d = dur_selo(it[1])
                a = max(at, fim_selo)
                fim_selo = a + d
                ultimo_selo = dict(tipo='selo', at=a, dur=d, texto=it[1], cor=it[2] if len(it) > 2 else '#ef4444')
                if len(it) > 3:
                    ultimo_selo['pos'] = it[3]  # 'baixo': selo embaixo (quando o canto de cima tem coisa do cenário)
                over.append(ultimo_selo)
                audio.append(dict(src=sfx('pop'), at=a, vol=0.45))
                t += 0.4
            elif k == 'inscrito':
                d = dur_selo(it[1] + ' ' + (it[2] or ''), 2.2, 3.4)
                a = max(at, fim_selo)
                fim_selo = a + d
                ultimo_selo = dict(tipo='inscrito', at=a, dur=d, nome=it[1], texto=it[2] or None)
                over.append(ultimo_selo)
                audio.append(dict(src=sfx('notification-pop'), at=a, vol=0.5))
                t += 0.5
            elif k == 'meme':
                m = MEMES[it[1]]
                memes_usados.append(it[1])
                num_ativo = next((o for o in reversed(over) if o['tipo'] == 'numero' and o['at'] + o['dur'] > at), None)
                if ult in ('selo', 'inscrito') and ultimo_selo is not None:
                    a, d = ultimo_selo['at'], ultimo_selo['dur']
                else:
                    a, d = at, 80  # R5: >= 2,5 s
                if num_ativo and not num_ativo.get('fica'):  # R5: meme nunca em cima do número grande: entra quando ele sai
                    a = max(a, num_ativo['at'] + num_ativo['dur'] - 6)
                over.append(dict(tipo='meme', at=a, dur=d, id=it[1],
                                 info=dict(file=Path(m['file_gif']).name, width=m['width'], height=m['height'])))
            elif k == 'numero':
                bal = next((o for o in reversed(over) if o['tipo'] in ('fala', 'pensa')), None)
                if bal:  # nunca em cima de um balão: entra quando o balão anterior sai
                    at = max(at, bal['at'] + bal['dur'])
                pl = next((o for o in reversed(over) if o['tipo'] == 'elimina'), None)
                if pl:  # nem em cima da placa do Inspetor
                    at = max(at, pl['at'] + 84)
                op = it[3] if len(it) > 3 and isinstance(it[3], dict) else {}
                over.append(dict(tipo='numero', at=at, dur=75, texto=it[1], sub=it[2] if len(it) > 2 else None))
                if op.get('grande'):
                    over[-1]['grande'] = True  # no gude: número grande mesmo sendo um placar
                if op.get('fica'):
                    over[-1]['fica'] = True  # fica até o fim da cena
                audio.append(dict(src=sfx('impact-epic'), at=at, vol=0.4))
                t = max(t, at / FPS) + SEGURA  # R5: a virada respira antes da próxima voz
            elif k == 'segredo':
                d = dur_selo(it[1], 2.4, 4.0)
                over.append(dict(tipo='segredo', at=at, dur=d, texto=it[1]))
                audio.append(dict(src=sfx('shhh'), at=at, vol=0.4))
                t += 0.5
            elif k == 'contador':
                over.append(dict(tipo='contador', at=at, dur=1, texto=it[1], valor=it[2]))
                if len(it) > 3:
                    over[-1]['de'] = it[3]  # conta de 'de' até 'valor' acompanhando o 'anda' da ponte
                audio.append(dict(src=sfx('mouse-click'), at=at + 10, vol=0.4))
                t += 0.3
            elif k == 'elimina':
                over.append(dict(tipo='elimina', at=at, dur=90, ia=it[1], motivo=it[2]))
                audio.append(dict(src=sfx('coin'), at=at + 36, vol=0.45))
                if it[1] not in eliminadas:
                    eliminadas.append(it[1])
                t += 0.3
                pend_elim = True
            elif k == 'efeito':
                if it[1] == 'revela':  # a mão abre: o balão anterior sai antes (nada translúcido por cima do número)
                    for ant in reversed(over):
                        if ant['tipo'] in ('fala', 'pensa'):
                            if ant['at'] + ant['dur'] > at:
                                ant['dur'] = max(1, at - ant['at'])
                            break
                over.append(dict(tipo='efeito', at=at, dur=36, nome=it[1]))
                if it[1] == 'vira':
                    audio.append(dict(src=sfx('record-scratch'), at=at, vol=0.35))
                elif it[1] == 'revela':
                    audio.append(dict(src=sfx('swish-triple'), at=at, vol=0.4))
                elif it[1] == 'tremor':
                    audio.append(dict(src=sfx('bomba-distante'), at=at, vol=0.4))
            elif k == 'ataque':  # o balão d'água k do visual `final` sai agora (chega 14 quadros depois)
                visual['ataques'][it[1]]['at'] = at
                audio.append(dict(src=sfx('swoosh-fly'), at=at, vol=0.35))
                t += 0.5
            elif k == 'premio':  # cartão k do placar entra agora
                visual['premios'][it[1]]['at'] = at
                audio.append(dict(src=sfx('pop'), at=at, vol=0.45))
                audio.append(dict(src=sfx('whoosh'), at=max(0, at - 8), vol=0.3))
                audio.append(dict(src=sfx('impact-epic'), at=at + 6, vol=0.25))
                t += 0.5
            elif k == 'fio':  # o "fio" k (quem escolheu quem) do close aparece agora
                visual['fios'][it[1]]['at'] = at
                audio.append(dict(src=sfx('whoosh'), at=at, vol=0.3))
                t += 0.5
            elif k == 'contagem':  # 3-2-1 grande no meio, um número a cada 30 quadros
                de = it[1] if len(it) > 1 else 3
                over.append(dict(tipo='contagem', at=at, dur=de * 30, de=de))
                for i in range(de):
                    audio.append(dict(src=sfx('mouse-click'), at=at + i * 30, vol=0.7))
                t += de * 30 / FPS
            elif k == 'quadros':  # tirinha de 3 quadros (fica 'seg' segundos, por cima da narração que vier)
                over.append(dict(tipo='quadros', at=at, dur=round(float(it[2]) * FPS), quadros=it[1]))
                audio.append(dict(src=sfx('swish-triple'), at=at, vol=0.35))
                t += 0.3
            elif k == 'frase':  # frase k do cartão de regra entra agora
                visual.setdefault('tfrases', [])
                while len(visual['tfrases']) <= it[1]:
                    visual['tfrases'].append(None)
                visual['tfrases'][it[1]] = at
            elif k == 'alcance':  # o alcance do estilingue (2 casas) desenhado no tabuleiro agora
                visual['alcance'] = dict(at=at, quem=it[1] if len(it) > 1 else 'Luna', casas=it[2] if len(it) > 2 else 2)
                audio.append(dict(src=sfx('whoosh'), at=at, vol=0.3))
                t += 0.3
            elif k == 'seta':  # a seta grande do tabuleiro aparece agora
                visual['seta']['at'] = at
                audio.append(dict(src=sfx('whoosh'), at=at, vol=0.35))
                t += 0.3
            elif k == 's':
                audio.append(dict(src=sfx(it[1]), at=at, vol=float(it[2]) if len(it) > 2 else 0.5))
            elif k == 'p':
                t += float(it[1])
            else:
                raise SystemExit(f"cena {c['id']}: item desconhecido {k}")
        if pend_elim:
            t += SEGURA - 0.3
        cur = round(t * FPS)
        fim_over = max((o['at'] + o['dur'] for o in over if o['tipo'] not in ('acao', 'contador')), default=0)
        dur_c = max(45, cur + 22, fim_over + 8)  # R5: respiro no fim de cada cena
        for o in over:
            if o.get('fica'):
                o['dur'] = dur_c - o['at']
        for o in over:
            if o['tipo'] in ('acao', 'contador') and o['dur'] == 1:
                o['dur'] = dur_c - o['at']
            if o['at'] + o['dur'] > dur_c:
                cortados += 1
        cenas.append(dict(id=c['id'], jogo=c['jogo'], dur=dur_c, cap=c.get('cap'), musica=c.get('musica'), entrada=c.get('entrada'),
                          visual=visual, over=over, audio=audio, hud=hud_ini))
    tot = sum(c['dur'] for c in cenas) / FPS
    rep = sorted(m for m in set(memes_usados) if memes_usados.count(m) > 1)
    # R4: também não repete a mesma pessoa/personagem com gifs diferentes (ex.: dois DiCaprio)
    PESSOA = {'nazare-confusa': 'nazare', 'math-lady': 'nazare', 'shocked-patrick': 'patrick', 'big-brain-patrick': 'patrick',
              'monkey-side-eye': 'macaco', 'monkey-puppet-awkward': 'macaco', 'michael-scott-no': 'michael-scott', 'michael-jackson-popcorn': 'michael-jackson'}
    def pessoa(m):
        if m in PESSOA:
            return PESSOA[m]
        for pre in ('dicaprio', 'gordon-ramsay', 'drake', 'silvio-santos', 'chaves', 'homer', 'sad-', 'spongebob', 'hacker'):
            if m.startswith(pre):
                return pre
        return m
    pes = [pessoa(m) for m in memes_usados]
    rep += sorted({f'{p}*' for p in pes if pes.count(p) > 1})
    print(f'{len(cenas)} cenas, {int(tot // 60)}:{int(tot % 60):02d} ({tot:.0f} s); texto {total} chars; falta gerar {falta}; '
          f'memes {len(memes_usados)} (repetidos: {rep or "nenhum"}); overlays cortados: {cortados}; eliminadas {len(eliminadas)}')
    if CONTAR:
        u, l = cota()
        print(f'cota ElevenLabs: usados {u}/{l} (restam {l - u})')
        return
    (PUB / 'timeline_jogos.json').write_text(json.dumps(dict(fps=FPS, cenas=cenas), ensure_ascii=False), encoding='utf-8')
    print('gravado', PUB / 'timeline_jogos.json', '| gasto nesta rodada:', gasto)


if __name__ == '__main__':
    main()
