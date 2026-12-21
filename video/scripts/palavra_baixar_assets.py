#!/usr/bin/env python3
"""Baixa e valida todos os GIFs de meme (catalog.json) e MP3s (music/ e sfx/)
usados em public/timeline_palavra.json.

Regras:
- Se converter MP4/WebP ou se GIF > 400px de largura, reduz para fps=15,scale=360:-1:flags=lanczos via ffmpeg.
- Verifica que NENHUM GIF tem magic errado (!= GIF8) nem MD5 do bug AVENGERS, ASSEMBLE!! / Kfc-OaQOP4oAAAAC.
- Verifica 100% dos MP3s de music/ e sfx/ referenciados em timeline_palavra.json.

Uso (de video/remotion): python3 ../scripts/palavra_baixar_assets.py [--gifs] [--music] [--sfx]
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import quote

PUB = Path('public')
args = set(sys.argv[1:]) or {'--gifs', '--music', '--sfx'}
import os
tl = json.loads((PUB / os.environ.get('PALAVRA_TL', 'timeline_palavra.json')).read_text(encoding='utf-8'))

HEADERS = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}
MEMES_RUINS = {
    'cat-ok-thumbs-up',
    'coffin-dance',
    'coffin-dance-byu',
    'goodbye-see-ya',
    'hangry-cat',
    'hide-the-pain-harold',
    'im-hungry-cat',
    'nuclear-mushroom-cloud',
    'running-from-problems',
    'wait-who-are-you',
}
CORRUPTED_URL_FRAG = 'Kfc-OaQOP4oAAAAC'
CORRUPTED_TEXT_FRAG = 'AVENGERS, ASSEMBLE'
# MD5 conhecidos dos assets corrompidos (avengers-assemble / coffin-dance bugados)
BUG_MD5S = {
    'b6f7925199c9fe8adfc9273a2f7be76c',
    '42e5a5a7c02fbbb98975a1d8c2300045',
}


def download(url: str, dest: Path) -> None:
    last_err = None
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            if len(data) < 512:
                raise RuntimeError(f'arquivo muito pequeno ({len(data)} bytes)')
            dest.write_bytes(data)
            return
        except Exception as e:  # noqa: BLE001
            last_err = e
    raise RuntimeError(f'falha ao baixar {url}: {last_err}')


def gif_dims(data: bytes) -> tuple[int, int]:
    if len(data) < 10 or data[:4] != b'GIF8':
        return (0, 0)
    return int.from_bytes(data[6:8], 'little'), int.from_bytes(data[8:10], 'little')


def converter_reduzir_gif(src: Path, dest: Path) -> None:
    with tempfile.NamedTemporaryFile(suffix='.gif', delete=False) as tf:
        tmp_out = Path(tf.name)
    try:
        subprocess.run(
            [
                'ffmpeg', '-v', 'error', '-y', '-i', str(src),
                '-vf', 'fps=15,scale=360:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse',
                str(tmp_out),
            ],
            check=True,
        )
        shutil.move(str(tmp_out), str(dest))
    except Exception:
        tmp_out.unlink(missing_ok=True)
        raise


def validar_gif(mid: str, dest: Path) -> tuple[int, int, str]:
    if not dest.exists():
        raise SystemExit(f'GIF ausente em disco: {dest}')
    data = dest.read_bytes()
    if len(data) < 512:
        raise SystemExit(f'GIF corrompido (muito pequeno {len(data)}B): {mid} ({dest})')
    if data[:4] != b'GIF8':
        raise SystemExit(f'GIF com magic invalido ({data[:8]!r}): {mid} ({dest})')
    md5 = hashlib.md5(data).hexdigest()
    if md5 in BUG_MD5S:
        raise SystemExit(f'GIF com MD5 do bug AVENGERS/coffin-dance ({md5}): {mid} ({dest})')
    w, h = gif_dims(data)
    if w <= 0 or h <= 0:
        raise SystemExit(f'GIF com dimensoes invalidas ({w}x{h}): {mid}')
    return w, h, md5


if '--gifs' in args:
    cat = {m['id']: m for m in json.loads((PUB / 'gifs/catalog.json').read_text(encoding='utf-8'))}
    needed = {}
    for c in tl['cenas']:
        for o in c.get('over', []):
            if o.get('tipo') == 'meme':
                mid = o['id']
                if mid in MEMES_RUINS:
                    raise SystemExit(f'GIF proibido (MEMES_RUINS) na timeline: {mid}')
                meta = cat.get(mid)
                if not meta or not meta.get('media_url'):
                    raise SystemExit(f'GIF sem media_url no catalog.json: {mid}')
                url = meta.get('media_url') or ''
                burned = (meta.get('burned_text') or '').upper()
                if CORRUPTED_URL_FRAG in url or (mid != 'avengers-assemble' and CORRUPTED_TEXT_FRAG in burned):
                    raise SystemExit(f'GIF corrompido no catalog.json ({CORRUPTED_URL_FRAG}): {mid}')
                needed[mid] = o['info']['file']

    for mid, fname in sorted(needed.items()):
        dest = PUB / 'gifs' / fname
        meta = cat[mid]
        url = meta['media_url']

        # Baixa se nao existir ou se magic nao for GIF8
        precisa_baixar = (not dest.exists()) or dest.stat().st_size < 512 or dest.read_bytes()[:4] != b'GIF8'
        if precisa_baixar:
            with tempfile.NamedTemporaryFile(delete=False) as tf:
                tmp = Path(tf.name)
            try:
                download(url, tmp)
                data_tmp = tmp.read_bytes()
                if hashlib.md5(data_tmp).hexdigest() in BUG_MD5S:
                    raise SystemExit(f'Download retornou MD5 do bug AVENGERS_ASSEMBLE: {mid} ({url})')
                magic = data_tmp[:4]
                w_tmp, _ = gif_dims(data_tmp)
                if magic != b'GIF8' or w_tmp > 400:
                    converter_reduzir_gif(tmp, dest)
                    tmp.unlink(missing_ok=True)
                else:
                    shutil.move(str(tmp), str(dest))
                print(f'GIF BAIXADO: {fname} ({dest.stat().st_size // 1024} KB)')
            except Exception:
                tmp.unlink(missing_ok=True)
                raise
        else:
            w_cur, _ = gif_dims(dest.read_bytes())
            if w_cur > 400:
                converter_reduzir_gif(dest, dest)
                print(f'GIF REDUZIDO (>{400}px -> 360px): {fname} ({dest.stat().st_size // 1024} KB)')

    # Validacao final de todos os GIFs da timeline
    validos = 0
    for mid, fname in sorted(needed.items()):
        dest = PUB / 'gifs' / fname
        w, h, _ = validar_gif(mid, dest)
        if w > 400:
            raise SystemExit(f'GIF acima de 400px apos processamento: {mid} ({w}x{h})')
        validos += 1
    print(f'GIFS VALIDADOS: {validos}/{len(needed)} GIFs validos (0 magic errado, 0 MD5 bug, <= 400px)')

if '--music' in args:
    info = {m['id']: m for m in json.loads((PUB / 'music/music.json').read_text(encoding='utf-8'))}
    needed_m = set()
    for c in tl['cenas']:
        if c.get('musica'):
            needed_m.add(c['musica'])
    if not needed_m:
        needed_m.add('darkest-child')
    for mid in sorted(needed_m):
        dest = PUB / 'music' / f'{mid}.mp3'
        if dest.exists() and dest.stat().st_size > 10_000:
            continue
        meta = info.get(mid) or {}
        candidates = []
        if meta.get('media_url'):
            candidates.append(meta['media_url'])
        title = meta.get('title', mid.replace('-', ' ').title())
        base = 'https://incompetech.com/music/royalty-free/mp3-royaltyfree/'
        candidates.extend([
            base + quote(title + '.mp3'),
            base + quote(title.replace(' faster', ' (faster version)') + '.mp3'),
            base + quote(title + ' A.mp3'),
        ])
        ok = False
        last_e = None
        for url in candidates:
            try:
                download(url, dest)
                ok = True
                break
            except Exception as e:  # noqa: BLE001
                last_e = e
        if not ok:
            raise SystemExit(f'Falha ao baixar musica {mid}: {last_e}')
        print(f'MUSIC OK: {mid}.mp3 ({dest.stat().st_size // 1024} KB)')
    print(f'MUSIC VALIDADAS: {len(needed_m)}/{len(needed_m)} MP3s em disco')

if '--sfx' in args or '--music' in args:
    sfx_refs = sorted({
        a['src']
        for c in tl['cenas']
        for a in c.get('audio', [])
        if a.get('src') and not a['src'].startswith('palavra/voz/')
    })
    faltando_sfx = [s for s in sfx_refs if not (PUB / s).exists() or (PUB / s).stat().st_size < 512]
    if faltando_sfx:
        raise SystemExit(f'SFX ausentes/corrompidos em disco: {faltando_sfx}')
    print(f'SFX VALIDADOS: {len(sfx_refs)}/{len(sfx_refs)} MP3s em disco')

print('ASSETS_PAREDAO_PRONTOS')
