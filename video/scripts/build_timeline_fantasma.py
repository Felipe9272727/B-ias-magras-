#!/usr/bin/env python3
"""8 IAs PROCURANDO O HUMANO (SEM NENHUM HUMANO):
le video/roteiro/roteiro_fantasma.py -> gera video/remotion/public/timeline_fantasma.json
+ cache de vozes em video/remotion/public/fantasma/voz/.

Regras criticas:
- 9 vozes fixas V2 (modelo eleven_v4)
- Pensamentos ('pensa') e DMs ('dm') usam eco (aecho), NUNCA sussurro.
- Flags: --checar-cota | --contar | --sem-voz
"""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / 'remotion' / 'public'
VOZ = PUB / 'fantasma' / 'voz'
VOZ.mkdir(parents=True, exist_ok=True)
FPS = 30
MODELO = 'eleven_v4'
AJUSTES = {'stability': 0.5, 'similarity_boost': 0.75}

NARRADOR = 'lvkgCBi6spByiTZMPJEK'  # Gabriel PT-BR
VOZES_IA = {
    'neon': '2CECaLAGTS5NRGxgbcxr',      # Davi Andrei
    'inkling': 'ohZOfA9iwlZ5nOsoY7LB',   # Roberta PT-BR
    'luna': 'EXAVITQu4vr4xnSDxMaL',      # Sarah
    'deepseek': 'hpp4J3VqNfWAUOO0d1Us',  # Bella
    'qwen': 'FGY2WhTYpPnrIDTdsKH5',      # Laura
    'glm': 'ZYCQDYoXnl78dNdU6JeG',       # Arnold PT-BR
    'haiku': 'dX7gRq1dIvLTgUaWpEFn',     # Rafael Valente
    'mimo': 'bJrNspxJVFovUxNBQ0wh',      # Marcelo Costa
}

PRON = {
    'Neon': 'Nêon',
    'Qwen': 'Cuên',
    'Inkling': 'Ínkling',
    'DeepSeek': 'Dípsíque',
    'GLM': 'Gê Éle Ême',
    'Haiku': 'Raicu',
    'MiMo': 'Mímo',
    'Luna': 'Lúna',
    'DM': 'Dê Ême',
    'DMs': 'Dê Êmes',
    'Round': 'Ráund',
    'Top': 'Tópi',
    'GPT': 'GêPêTê',
    '#1': 'número um',
    '#2': 'número dois',
    '#3': 'número três',
    '#4': 'número quatro',
    '#5': 'número cinco',
    '#6': 'número seis',
    '#7': 'número sete',
    '#8': 'número oito',
}

ENTRADA_SFX = {
    'alarme': ('emergencia', 0.35),
    'sirene': ('emergencia', 0.35),
    'telao': ('swoosh-fly', 0.30),
    'porta': ('swoosh-air', 0.28),
    'whoosh': ('whoosh', 0.28),
    'duelo': ('swish-triple', 0.32),
    'voto': ('sfx_au2/voto', 0.38),
    'dm': ('sfx_au2/digitando', 0.32),
    'choque': ('impact-epic', 0.40),
}

CONTAR = '--contar' in sys.argv
SEM_VOZ = '--sem-voz' in sys.argv
CHECAR_COTA = '--checar-cota' in sys.argv

MEMES = {m['id']: m for m in json.loads((PUB / 'gifs' / 'catalog.json').read_text(encoding='utf-8'))}
gasto, falta_bruto, falta_pron, total_bruto, total_pron = 0, 0, 0, 0, 0

sys.path.insert(0, str(Path(__file__).parent))
import fantasma_conferir  # noqa: E402

APIS_ARQUIVOS = [
    Path('/data/data/com.termux/files/home/storage/shared/geminineon/apis.txt'),
    Path('/data/data/com.termux/files/home/storage/shared/claudeopus/apis.txt'),
]


def _extrair_chave_apis_txt(caminho, padrao):
    if not caminho.exists():
        return None
    for linha in caminho.read_text(encoding='utf-8', errors='replace').splitlines():
        m = padrao.match(linha)
        if m:
            val = m.group(1).strip().strip('"\'')
            if val:
                return val
    return None


def chave():
    k = (os.environ.get('ELEVENLABS_API_KEY') or '').strip()
    if k:
        return k
    padrao_v2 = re.compile(r'^\s*eleven\s*labs\s+v2\s+nova\s+api\s*[:=]\s*(.+)$', re.IGNORECASE)
    padrao_v1 = re.compile(r'^\s*eleven\s*labs\s+api\s*[:=]\s*(.+)$', re.IGNORECASE)
    for arq in APIS_ARQUIVOS:
        k = _extrair_chave_apis_txt(arq, padrao_v2)
        if k:
            return k
    for arq in APIS_ARQUIVOS:
        k = _extrair_chave_apis_txt(arq, padrao_v1)
        if k:
            return k
    raise SystemExit('SEM CHAVE do ElevenLabs')


def consultar_cota():
    req = urllib.request.Request(
        'https://api.elevenlabs.io/v1/user/subscription',
        headers={'xi-api-key': chave()},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        dados = json.loads(resp.read().decode('utf-8'))
    usado = int(dados.get('character_count', 0))
    limite = int(dados.get('character_limit', 0))
    return usado, limite, max(0, limite - usado)


def checar_cota():
    usado, limite, restante = consultar_cota()
    print(f'{usado} / {limite} (restantes: {restante})')


def falado(t):
    for a, b in PRON.items():
        if a.startswith('#'):
            t = t.replace(a, b)
        else:
            t = re.sub(rf'\b{re.escape(a)}\b', b, t, flags=re.IGNORECASE)
    return t


def dur(f):
    out = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
        capture_output=True, text=True, check=True,
    ).stdout
    return float(out.strip())


def tts(texto, voz, eco=False):
    global gasto, falta_bruto, falta_pron, total_bruto, total_pron
    texto_pron = falado(texto)
    total_bruto += len(texto)
    total_pron += len(texto_pron)
    h = hashlib.sha1(json.dumps([texto_pron, voz, eco, MODELO]).encode()).hexdigest()[:16]
    mp3 = VOZ / f'{h}.mp3'
    est_dur = max(0.8, len(texto_pron) / 14.0)
    if not mp3.exists():
        if SEM_VOZ:
            return None, est_dur
        if CONTAR:
            falta_bruto += len(texto)
            falta_pron += len(texto_pron)
            return f'fantasma/voz/{h}.mp3', est_dur
        body = json.dumps({'text': texto_pron, 'model_id': MODELO, 'voice_settings': AJUSTES}).encode()
        req = urllib.request.Request(
            f'https://api.elevenlabs.io/v1/text-to-speech/{voz}?output_format=mp3_44100_128',
            data=body,
            headers={'xi-api-key': chave(), 'Content-Type': 'application/json'},
        )
        cru = VOZ / f'{h}_cru.mp3' if eco else mp3
        for tentativa in range(4):
            try:
                cru.write_bytes(urllib.request.urlopen(req, timeout=180).read())
                break
            except urllib.error.HTTPError as e:
                corpo = e.read().decode('utf-8', 'replace')
                if 'quota' in corpo.lower() or e.code in (401, 402):
                    raise SystemExit(f'SEM_COTA ElevenLabs (gerados {gasto}): {corpo[:200]}')
                if tentativa == 3:
                    raise
            except Exception:
                if tentativa == 3:
                    raise
        gasto += len(texto_pron)
        if eco:
            subprocess.run(
                ['ffmpeg', '-v', 'error', '-y', '-i', str(cru), '-af', 'aecho=0.8:0.7:90|180:0.35|0.2,apad=pad_dur=0.35', str(mp3)],
                check=True,
            )
            cru.unlink()
    return f'fantasma/voz/{h}.mp3', dur(mp3)


def sfx(nome):
    if '/' in nome and (PUB / f'{nome}.mp3').exists():
        return f'{nome}.mp3'
    for pasta in ('sfx', 'sfx_au2', 'sfx_au4', 'sfx_jogo'):
        if (PUB / pasta / f'{nome}.mp3').exists():
            return f'{pasta}/{nome}.mp3'
    raise SystemExit(f'efeito sonoro {nome} nao existe')


def carregar():
    roteiro_path = ROOT / 'roteiro' / 'roteiro_fantasma.py'
    spec = importlib.util.spec_from_file_location('roteiro_fantasma', roteiro_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def dur_selo_frames(texto):
    return round(min(3.0, max(1.6, 0.9 + 0.3 * len(texto.split()))) * FPS)


def main():
    if CHECAR_COTA:
        checar_cota()
        return

    mod = carregar()
    erros, avisos, _ = fantasma_conferir.validar_cenas(mod.CENAS)
    if erros:
        raise SystemExit('ROTEIRO REPROVADO:\n  ' + '\n  '.join(erros))

    todas_vozes = [NARRADOR, *VOZES_IA.values()]
    if len(set(todas_vozes)) != 9:
        raise SystemExit('Colisao nas 9 vozes!')

    cenas = []
    memes_count = 0
    overlays_cortados = 0
    ult_visual_tipo = None

    for c in mod.CENAS:
        t = 0.0
        over = []
        audio = []
        fim_selo_fr = 0
        ultimo_selo = None
        ult = None

        ent = c.get('entrada')
        vis_tipo = (c.get('visual') or {}).get('tipo')
        sfx_ats = []
        if ent and ent in ENTRADA_SFX:
            snome, svol = ENTRADA_SFX[ent]
            audio.append(dict(src=sfx(snome), at=0, vol=svol))
            sfx_ats.append(0)
        if c.get('cap'):
            if not ent:
                audio.append(dict(src=sfx('whoosh'), at=0, vol=0.28))
                sfx_ats.append(0)
            t += 0.45
        elif not ent and ult_visual_tipo and vis_tipo != ult_visual_tipo:
            audio.append(dict(src=sfx('swoosh-air'), at=0, vol=0.22))
            sfx_ats.append(0)
        ult_visual_tipo = vis_tipo

        itens = c['itens']
        sfx_explicito_idxs = {idx for idx, item in enumerate(itens) if item[0] == 's'}
        ult_fala_t = 0.0
        ult_falante = None

        def _add_sfx(snome, at_s, svol):
            audio.append(dict(src=sfx(snome), at=at_s, vol=svol))
            sfx_ats.append(at_s)

        for idx, it in enumerate(itens):
            k = it[0]
            if k not in ('s', 'p', 'em'):
                ult = k if k != 'meme' else ult

            if k == 'n':
                at_fr = round(t * FPS)
                ult_fala_t = t
                src, d = tts(it[1], NARRADOR)
                if src:
                    audio.append(dict(src=src, at=at_fr, vol=1.0))
                t += d + 0.10

            elif k in ('fala', 'pensa'):
                ia_id = it[1]
                texto = it[2]
                at_fr = round(t * FPS)
                ult_fala_t = t
                if ult_falante is not None and ia_id != ult_falante:
                    if not any(abs(s_at - at_fr) <= 9 for s_at in sfx_ats):
                        _add_sfx('swoosh-air', max(0, at_fr - 4), 0.15)
                ult_falante = ia_id
                for ant in reversed(over):
                    if ant['tipo'] in ('fala', 'pensa', 'dm'):
                        if ant['at'] + ant['dur'] > at_fr:
                            ant['dur'] = max(1, at_fr - ant['at'])
                        break
                src, d = tts(texto, VOZES_IA[ia_id], eco=(k == 'pensa'))
                if k == 'pensa':
                    _add_sfx('sfx_au2/shhh', max(0, at_fr - 3), 0.18)
                if src:
                    audio.append(dict(src=src, at=at_fr, vol=1.0))
                if k == 'pensa':
                    # pensa ja inclui apad=pad_dur=0.35 no MP3
                    dur_fr = round((d + 0.04) * FPS)
                    t += max(0.4, d - 0.14)
                else:
                    dur_fr = round((d + 0.28) * FPS)
                    t += d + 0.14
                over.append(dict(tipo=k, at=at_fr, dur=dur_fr, ia=ia_id, texto=texto))

            elif k == 'dm':
                de_id, para_id, texto = it[1], it[2], it[3]
                at_fr = round(t * FPS)
                ult_fala_t = t
                if ult_falante is not None and de_id != ult_falante:
                    if not any(abs(s_at - at_fr) <= 9 for s_at in sfx_ats):
                        _add_sfx('swoosh-air', max(0, at_fr - 4), 0.14)
                ult_falante = de_id
                for ant in reversed(over):
                    if ant['tipo'] in ('fala', 'pensa', 'dm'):
                        if ant['at'] + ant['dur'] > at_fr:
                            ant['dur'] = max(1, at_fr - ant['at'])
                        break
                _add_sfx('sfx_au2/chat' if de_id == 'deepseek' else 'notification-pop', at_fr, 0.34)
                src, d = tts(texto, VOZES_IA[de_id], eco=True)
                if src:
                    audio.append(dict(src=src, at=at_fr, vol=1.0))
                dur_fr = round((d + 0.04) * FPS)
                over.append(dict(tipo='dm', at=at_fr, dur=dur_fr, de=de_id, para=para_id, texto=texto))
                t += max(0.4, d - 0.08)

            elif k == 'selo':
                dur_fr = dur_selo_frames(it[1])
                at_fr = max(round(t * FPS), fim_selo_fr)
                fim_selo_fr = at_fr + dur_fr
                selo_obj = dict(tipo='selo', at=at_fr, dur=dur_fr, texto=it[1], cor=it[2])
                over.append(selo_obj)
                ultimo_selo = selo_obj
                selo_sfx = it[3] if len(it) > 3 and it[3] else 'pop'
                if selo_sfx != 'none':
                    _add_sfx(selo_sfx, at_fr, 0.34)

            elif k == 'meme':
                memes_count += 1
                m = MEMES[it[1]]
                if ult == 'selo' and ultimo_selo is not None:
                    at_m = ultimo_selo['at']
                    dur_m = ultimo_selo['dur']
                else:
                    at_m = round(t * FPS)
                    dur_m = 66
                over.append(dict(
                    tipo='meme',
                    at=at_m,
                    dur=dur_m,
                    id=it[1],
                    info=dict(
                        file=Path(m['file_gif']).name,
                        width=m['width'],
                        height=m['height'],
                    ),
                ))

            elif k == 'numero':
                at_fr = round(t * FPS)
                over.append(dict(
                    tipo='numero',
                    at=at_fr,
                    dur=75,
                    texto=it[1],
                    sub=it[2] if len(it) > 2 else None,
                ))
                viz_tem_sfx = any(
                    (j in sfx_explicito_idxs) and j in (idx - 1, idx + 1)
                    for j in range(len(itens))
                )
                if not viz_tem_sfx:
                    selo_adj = (idx + 1 < len(itens) and itens[idx + 1][0] == 'selo')
                    _add_sfx('impact-epic', at_fr, 0.22 if selo_adj else 0.36)

            elif k == 'em':
                # Micro-punch nao bloqueante ancorado ao inicio da fala/narracao imediatamente anterior
                at_em_fr = max(0, round((ult_fala_t + float(it[1])) * FPS))
                sub = it[2]
                sk = sub[0]
                if sk == 's':
                    _add_sfx(sub[1], at_em_fr, float(sub[2]) if len(sub) > 2 else 0.30)
                elif sk == 'selo':
                    dur_e = dur_selo_frames(sub[1])
                    at_se = max(at_em_fr, fim_selo_fr)
                    fim_selo_fr = at_se + dur_e
                    se_obj = dict(tipo='selo', at=at_se, dur=dur_e, texto=sub[1], cor=sub[2])
                    over.append(se_obj)
                    ultimo_selo = se_obj
                    ss = sub[3] if len(sub) > 3 and sub[3] else 'pop'
                    if ss != 'none':
                        _add_sfx(ss, at_se, 0.30)
                elif sk == 'meme':
                    memes_count += 1
                    m = MEMES[sub[1]]
                    over.append(dict(
                        tipo='meme', at=at_em_fr, dur=66, id=sub[1],
                        info=dict(file=Path(m['file_gif']).name, width=m['width'], height=m['height']),
                    ))
                elif sk == 'numero':
                    over.append(dict(
                        tipo='numero', at=at_em_fr, dur=75, texto=sub[1],
                        sub=sub[2] if len(sub) > 2 else None,
                    ))
                    _add_sfx('impact-epic', at_em_fr, 0.34)

            elif k == 's':
                _add_sfx(it[1], round(t * FPS), float(it[2]) if len(it) > 2 else 0.5)

            elif k == 'p':
                t += float(it[1])

            else:
                raise SystemExit(f"cena {c['id']}: item desconhecido {k}")

        cursor_audio = round(t * FPS)
        max_over_fim = max((o['at'] + o['dur'] for o in over), default=0)
        dur_cena = max(45, cursor_audio + 2, max_over_fim + 1)
        for o in over:
            if o['at'] + o['dur'] > dur_cena:
                overlays_cortados += 1

        cenas.append(dict(
            id=c['id'],
            round=c['round'],
            dur=dur_cena,
            cap=c.get('cap'),
            musica=c.get('musica'),
            entrada=c.get('entrada'),
            visual=c['visual'],
            over=over,
            audio=audio,
        ))

    tot_s = sum(c['dur'] for c in cenas) / FPS
    if CONTAR:
        usado, limite, restante = consultar_cota()
        diff = falta_pron - restante
        status = f'FALTAM +{diff}' if diff > 0 else f'SOBRAM {-diff}'
        print(
            f'duracao estimada {tot_s / 60:.2f} min ({sum(c["dur"] for c in cenas)} quadros, {len(cenas)} cenas); '
            f'texto bruto={total_bruto} chars, com PRON={total_pron} chars; '
            f'faltam gerar: bruto={falta_bruto}, com PRON={falta_pron}; cota V2={usado}/{limite} (restantes: {restante} | {status})'
        )
        return

    timeline = dict(
        fps=FPS,
        titulo=mod.TITULO,
        elenco=mod.ELENCO,
        cenas=cenas,
    )
    out_path = PUB / 'timeline_fantasma.json'
    out_path.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding='utf-8')
    print(
        f'OK {out_path.name}: {tot_s / 60:.2f} min ({sum(c["dur"] for c in cenas)} quadros), '
        f'{len(cenas)} cenas, {memes_count} memes, overlays_cortados={overlays_cortados}, '
        f'chars_pron={total_pron}, gastos_agora={gasto}'
    )
    ini = 0
    for c in cenas:
        if c.get('cap') or c.get('musica'):
            print(f"  {ini / FPS // 60:02.0f}:{ini / FPS % 60:02.0f}  {c.get('cap') or c['id']}  [{c.get('musica') or ''}]")
        ini += c['dur']


if __name__ == '__main__':
    main()
