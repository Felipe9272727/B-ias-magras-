#!/usr/bin/env python3
"""PAREDAO DAS IAS (Temporada 1):
le video/roteiro/roteiro_paredao.py -> gera video/remotion/public/timeline_paredao.json
+ cache de vozes em video/remotion/public/paredao/voz/.

Regras criticas:
- 10 vozes fixas V2 (modelo eleven_v4):
  * narrador: lvkgCBi6spByiTZMPJEK (Gabriel PT-BR)
  * inkling: ohZOfA9iwlZ5nOsoY7LB (Roberta PT-BR)
  * luna: EXAVITQu4vr4xnSDxMaL (Sarah)
  * deepseek: hpp4J3VqNfWAUOO0d1Us (Bella)
  * qwen: FGY2WhTYpPnrIDTdsKH5 (Laura)
  * minimax: XrExE9yKIg1WjnnlVkGX (Matilda)
  * hydrogen: 2CECaLAGTS5NRGxgbcxr (Davi Andrei)
  * glm: ZYCQDYoXnl78dNdU6JeG (Arnold PT-BR)
  * haiku: dX7gRq1dIvLTgUaWpEFn (Rafael Valente)
  * mimo: bJrNspxJVFovUxNBQ0wh (Marcelo Costa)
- Pensamentos (tipo == 'pensa'): NUNCA sussurro; aplica aecho=0.8:0.7:90|180:0.35|0.2,apad=pad_dur=0.35
- Chave ElevenLabs: ELEVENLABS_API_KEY ou 'eleven labs V2 nova api' / 'elevenlabs v2 nova api'
  em geminineon/apis.txt (fallback claudeopus/apis.txt e depois 'elevenlabs api'). NUNCA imprime a chave.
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
REPO_ROOT = ROOT.parent
PUB = ROOT / 'remotion' / 'public'
VOZ = PUB / 'paredao' / 'voz'
VOZ.mkdir(parents=True, exist_ok=True)
FPS = 30
MODELO = 'eleven_v4'
AJUSTES = {'stability': 0.5, 'similarity_boost': 0.75}

NARRADOR = 'lvkgCBi6spByiTZMPJEK'  # Gabriel PT-BR
VOZES_IA = {
    'inkling': 'ohZOfA9iwlZ5nOsoY7LB',   # Roberta PT-BR
    'luna': 'EXAVITQu4vr4xnSDxMaL',      # Sarah
    'deepseek': 'hpp4J3VqNfWAUOO0d1Us',  # Bella
    'qwen': 'FGY2WhTYpPnrIDTdsKH5',      # Laura
    'minimax': 'XrExE9yKIg1WjnnlVkGX',   # Matilda
    'hydrogen': '2CECaLAGTS5NRGxgbcxr',  # Davi Andrei
    'glm': 'ZYCQDYoXnl78dNdU6JeG',       # Arnold PT-BR
    'haiku': 'dX7gRq1dIvLTgUaWpEFn',     # Rafael Valente
    'mimo': 'bJrNspxJVFovUxNBQ0wh',      # Marcelo Costa
}

PRON = {
    'Qwen': 'Cuên',
    'MiniMax': 'Mini Mécs',
    'Inkling': 'Ínkling',
    'DeepSeek': 'Dípsíque',
    'GLM': 'Gê Éle Ême',
    'Hydrogen': 'Háidrodjên',
    'Haiku': 'Raicu',
    'MiMo': 'Mímo',
    'Luna': 'Lúna',
    'VIP': 'Vípi',
    'Xepa': 'Chêpa',
    'VAR': 'Vár',
    'Flash': 'Fléch',
    'GPT': 'GêPêTê',
}

ENTRADA_SFX = {
    'alarme': ('emergencia', 0.35),
    'sirene': ('emergencia', 0.35),
    'telao': ('swoosh-fly', 0.30),
    'porta': ('swoosh-air', 0.28),
    'whoosh': ('whoosh', 0.30),
    'confessionario': ('batida-porta', 0.32),
}

CONTAR = '--contar' in sys.argv
SEM_VOZ = '--sem-voz' in sys.argv
CHECAR_COTA = '--checar-cota' in sys.argv

MEMES = {m['id']: m for m in json.loads((PUB / 'gifs' / 'catalog.json').read_text(encoding='utf-8'))}
gasto, falta_bruto, falta_pron, total_bruto, total_pron = 0, 0, 0, 0, 0

sys.path.insert(0, str(Path(__file__).parent))
import paredao_conferir  # noqa: E402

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
    raise SystemExit('SEM CHAVE do ElevenLabs (configure ELEVENLABS_API_KEY ou apis.txt)')


def consultar_cota():
    req = urllib.request.Request(
        'https://api.elevenlabs.io/v1/user/subscription',
        headers={'xi-api-key': chave()},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            dados = json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        raise SystemExit(f'Erro HTTP {e.code} ao consultar cota do ElevenLabs')
    usado = int(dados.get('character_count', 0))
    limite = int(dados.get('character_limit', 0))
    return usado, limite, max(0, limite - usado)


def checar_cota():
    usado, limite, restante = consultar_cota()
    print(f'{usado} / {limite} (restantes: {restante})')


def falado(t):
    for a, b in PRON.items():
        t = re.sub(rf'\b{re.escape(a)}\b', b, t, flags=re.IGNORECASE)
    return t


def dur(f):
    out = subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
        capture_output=True,
        text=True,
        check=True,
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
            return f'paredao/voz/{h}.mp3', est_dur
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
                    raise SystemExit(
                        f'SEM_COTA no ElevenLabs (ja gerados {gasto} caracteres nesta rodada): {corpo[:200]}'
                    )
                if tentativa == 3:
                    raise
            except Exception:  # noqa: BLE001
                if tentativa == 3:
                    raise
        gasto += len(texto_pron)
        if eco:
            subprocess.run(
                [
                    'ffmpeg', '-v', 'error', '-y', '-i', str(cru),
                    '-af', 'aecho=0.8:0.7:90|180:0.35|0.2,apad=pad_dur=0.35',
                    str(mp3),
                ],
                check=True,
            )
            cru.unlink()
    return f'paredao/voz/{h}.mp3', dur(mp3)


def sfx(nome):
    for pasta in ('sfx', 'sfx_au2', 'sfx_au4', 'sfx_jogo'):
        if (PUB / pasta / f'{nome}.mp3').exists():
            return f'{pasta}/{nome}.mp3'
    raise SystemExit(f'efeito sonoro {nome} nao existe')


def carregar():
    roteiro_path = ROOT / 'roteiro' / 'roteiro_paredao.py'
    if not roteiro_path.exists():
        raise SystemExit(f'Arquivo de roteiro nao encontrado: {roteiro_path}')
    spec = importlib.util.spec_from_file_location('roteiro_paredao', roteiro_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def dur_selo_frames(texto):
    return round(min(3.0, max(1.6, 0.9 + 0.3 * len(texto.split()))) * FPS)


def dur_var_frames(texto):
    return round(min(4.5, max(2.5, 1.2 + 0.25 * len(texto.split()))) * FPS)


def main():
    if CHECAR_COTA:
        checar_cota()
        return

    mod = carregar()
    erros, avisos, _ = paredao_conferir.validar_cenas(mod.CENAS)
    if erros:
        raise SystemExit('ROTEIRO REPROVADO:\n  ' + '\n  '.join(erros))
    if avisos:
        print(f'AVISOS do roteiro ({len(avisos)}): ' + '; '.join(avisos))

    # Confere que as 10 vozes sao unicas
    todas_vozes = [NARRADOR, *VOZES_IA.values()]
    if len(set(todas_vozes)) != 10:
        raise SystemExit('Colisao detectada no mapeamento das 10 vozes V2!')

    cenas = []
    memes_count = 0
    overlays_cortados = 0

    for c in mod.CENAS:
        t = 0.0
        over = []
        audio = []
        fim_selo_fr = 0
        fim_var_fr = 0
        ultimo_selo = None
        ult = None
        ultima_voz = None  # (at_fr, end_fr) para ancorar var sem criar buraco mudo

        ent = c.get('entrada')
        if ent and ent in ENTRADA_SFX:
            snome, svol = ENTRADA_SFX[ent]
            audio.append(dict(src=sfx(snome), at=0, vol=svol))
        if c.get('cap'):
            if not ent:
                audio.append(dict(src=sfx('whoosh'), at=0, vol=0.32))
            t += 0.6

        itens = c['itens']
        # Pre-calcula se ha voz apos cada indice (para posicionar 'var' em paralelo com voz)
        tem_voz_depois = [False] * len(itens)
        visto_voz = False
        for idx in range(len(itens) - 1, -1, -1):
            tem_voz_depois[idx] = visto_voz
            if itens[idx][0] in ('n', 'fala', 'pensa'):
                visto_voz = True

        # Verifica timestamps com SFX explicito para evitar disparo duplo em numero
        sfx_explicito_idxs = {idx for idx, item in enumerate(itens) if item[0] == 's'}

        for idx, it in enumerate(itens):
            k = it[0]
            if k not in ('s', 'p'):
                ult = k if k != 'meme' else ult

            if k == 'n':
                at_fr = round(t * FPS)
                src, d = tts(it[1], NARRADOR)
                if src:
                    audio.append(dict(src=src, at=at_fr, vol=1.0))
                t += d + 0.12
                ultima_voz = (at_fr, round((t - 0.12) * FPS))

            elif k in ('fala', 'pensa'):
                ia_id = it[1]
                texto = it[2]
                at_fr = round(t * FPS)
                # Impede dois baloes Z4 sobrepostos no tempo
                for ant in reversed(over):
                    if ant['tipo'] in ('fala', 'pensa'):
                        if ant['at'] + ant['dur'] > at_fr:
                            ant['dur'] = max(1, at_fr - ant['at'])
                        break
                vid = VOZES_IA[ia_id]
                src, d = tts(texto, vid, eco=(k == 'pensa'))
                if src:
                    audio.append(dict(src=src, at=at_fr, vol=1.0))
                dur_fr = round((d + 0.5) * FPS)
                over.append(dict(tipo=k, at=at_fr, dur=dur_fr, ia=ia_id, texto=texto))
                t += d + 0.25
                ultima_voz = (at_fr, round((t - 0.25) * FPS))

            elif k == 'var':
                jurada_id, finalista_id, txt_var = it[1], it[2], it[3]
                dur_fr = dur_var_frames(txt_var)
                t_fr = round(t * FPS)
                if tem_voz_depois[idx]:
                    at_fr = max(t_fr, fim_var_fr)
                elif ultima_voz is not None:
                    # Ancora dentro da voz anterior para nao criar buraco mudo no fim da cena
                    v_ini, v_fim = ultima_voz
                    at_fr = max(v_ini, fim_var_fr, v_fim - round(dur_fr * 0.85))
                else:
                    at_fr = max(t_fr, fim_var_fr)
                fim_var_fr = at_fr + dur_fr
                over.append(dict(
                    tipo='var',
                    at=at_fr,
                    dur=dur_fr,
                    jurada=jurada_id,
                    finalista=finalista_id,
                    texto=txt_var,
                ))
                audio.append(dict(src=sfx('camera-shutter'), at=at_fr, vol=0.35))

            elif k == 'selo':
                dur_fr = dur_selo_frames(it[1])
                at_fr = max(round(t * FPS), fim_selo_fr)
                fim_selo_fr = at_fr + dur_fr
                selo_obj = dict(tipo='selo', at=at_fr, dur=dur_fr, texto=it[1], cor=it[2])
                over.append(selo_obj)
                ultimo_selo = selo_obj
                audio.append(dict(src=sfx('pop'), at=at_fr, vol=0.45))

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
                    audio.append(dict(src=sfx('impact-epic'), at=at_fr, vol=0.40))

            elif k == 's':
                audio.append(dict(
                    src=sfx(it[1]),
                    at=round(t * FPS),
                    vol=float(it[2]) if len(it) > 2 else 0.5,
                ))

            elif k == 'p':
                t += float(it[1])

            else:
                raise SystemExit(f"cena {c['id']}: item desconhecido {k}")

        cursor_audio = round(t * FPS)
        max_over_fim = max((o['at'] + o['dur'] for o in over), default=0)
        dur_cena = max(45, cursor_audio + 12, max_over_fim + 6)

        for o in over:
            if o['at'] + o['dur'] > dur_cena:
                overlays_cortados += 1

        cenas.append(dict(
            id=c['id'],
            dia=c['dia'],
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
        cota_str = 'cota V2 indisponivel (offline)'
        try:
            usado, limite, restante = consultar_cota()
            diff = falta_pron - restante
            status = f'FALTAM +{diff}' if diff > 0 else f'SOBRAM {-diff}'
            cota_str = f'cota V2={usado}/{limite} (restantes: {restante} | {status} chars)'
        except Exception as e:  # noqa: BLE001
            cota_str = f'cota V2 erro ao consultar: {e}'
        print(
            f'duracao estimada {tot_s / 60:.2f} min ({sum(c["dur"] for c in cenas)} quadros, {len(cenas)} cenas); '
            f'texto bruto={total_bruto} chars, com PRON={total_pron} chars; '
            f'faltam gerar: bruto={falta_bruto}, com PRON={falta_pron}; {cota_str}'
        )
        return

    timeline = dict(
        fps=FPS,
        titulo=mod.TITULO,
        elenco=mod.ELENCO,
        cenas=cenas,
    )
    out_path = PUB / 'timeline_paredao.json'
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
