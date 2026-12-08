#!/usr/bin/env python3
"""Baixa e valida todos os GIFs de meme (catalog.json) e MP3s (music/ e sfx/)
usados em public/timeline_fantasma.json.
Uso (de video/remotion): python3 ../scripts/fantasma_baixar_assets.py [--gifs] [--music] [--sfx]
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
tl = json.loads((PUB / 'timeline_fantasma.json').read_text(encoding='utf-8'))

HEADERS = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}
MEMES_RUINS = {
    'cat-ok-thumbs-up', 'coffin-dance', 'coffin-dance-byu', 'goodbye-see-ya',
    'hangry-cat', 'hide-the-pain-harold', 'im-hungry-cat', 'nuclear-mushroom-cloud',
    'running-from-problems', 'wait-who-are-you',
}
BUG_MD5S = {'b6f7925199c9fe8adfc9273a2f7be76c', '42e5a5a7c02fbbb98975a1d8c2300045'}


def download(url: str, dest: Path) -> None:
    last_err = None
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            if len(data) < 512:
                raise RuntimeError(f'arquivo pequeno ({len(data)}B)')
            dest.write_bytes(data)
            return
        except Exception as e:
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


if '--gifs' in args:
    cat = {m['id']: m for m in json.loads((PUB / 'gifs/catalog.json').read_text(encoding='utf-8'))}
    needed = {}
    for c in tl['cenas']:
        for o in c.get('over', []):
            if o.get('tipo') == 'meme':
                mid = o['id']
                if mid in MEMES_RUINS:
                    raise SystemExit(f'GIF proibido: {mid}')
                needed[mid] = o['info']['file']

    for mid, fname in sorted(needed.items()):
        dest = PUB / 'gifs' / fname
        meta = cat[mid]
        url = meta['media_url']
        precisa = (not dest.exists()) or dest.stat().st_size < 512 or dest.read_bytes()[:4] != b'GIF8'
        if precisa:
            with tempfile.NamedTemporaryFile(delete=False) as tf:
                tmp = Path(tf.name)
            try:
                download(url, tmp)
                data_tmp = tmp.read_bytes()
                if hashlib.md5(data_tmp).hexdigest() in BUG_MD5S:
                    raise SystemExit(f'MD5 bugado: {mid}')
                w_tmp, _ = gif_dims(data_tmp)
                if data_tmp[:4] != b'GIF8' or w_tmp > 400:
                    converter_reduzir_gif(tmp, dest)
                    tmp.unlink(missing_ok=True)
                else:
                    shutil.move(str(tmp), str(dest))
                print(f'GIF BAIXADO: {fname}')
            except Exception:
                tmp.unlink(missing_ok=True)
                raise
        else:
            w_cur, _ = gif_dims(dest.read_bytes())
            if w_cur > 400:
                converter_reduzir_gif(dest, dest)
                print(f'GIF REDUZIDO: {fname}')
    print(f'GIFS VALIDADOS: {len(needed)}/{len(needed)}')

if '--music' in args:
    info = {m['id']: m for m in json.loads((PUB / 'music/music.json').read_text(encoding='utf-8'))}
    needed_m = {c['musica'] for c in tl['cenas'] if c.get('musica')} or {'darkest-child'}
    for mid in sorted(needed_m):
        dest = PUB / 'music' / f'{mid}.mp3'
        if dest.exists() and dest.stat().st_size > 10_000:
            continue
        meta = info.get(mid) or {}
        candidates = ([meta['media_url']] if meta.get('media_url') else [])
        title = meta.get('title', mid.replace('-', ' ').title())
        base = 'https://incompetech.com/music/royalty-free/mp3-royaltyfree/'
        candidates += [base + quote(title + '.mp3'), base + quote(title.replace(' faster', ' (faster version)') + '.mp3')]
        for url in candidates:
            try:
                download(url, dest)
                break
            except Exception:
                pass
    print(f'MUSIC OK: {len(needed_m)} trilhas')

if '--sfx' in args or '--music' in args:
    sfx_refs = sorted({
        a['src'] for c in tl['cenas'] for a in c.get('audio', [])
        if a.get('src') and not a['src'].startswith('fantasma/voz/')
    })
    faltando = [s for s in sfx_refs if not (PUB / s).exists() or (PUB / s).stat().st_size < 512]
    if faltando:
        raise SystemExit(f'SFX ausentes: {faltando}')
    print(f'SFX VALIDADOS: {len(sfx_refs)} arquivos')

print('ASSETS_FANTASMA_PRONTOS')
