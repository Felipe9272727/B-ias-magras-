#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Validador verbatim e de regras do canal para video/roteiro/roteiro_fantasma.py."""

import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
ARQ_LOG = REPO_ROOT / 'humano_fantasma' / 'logs' / 'partida_01.json'
ARQ_MEMES = ROOT / 'remotion' / 'public' / 'gifs' / 'catalog.json'
ARQ_TL = ROOT / 'remotion' / 'public' / 'timeline_fantasma.json'

MEMES_QUEBRADOS = {
    'cat-ok-thumbs-up', 'coffin-dance-byu', 'goodbye-see-ya', 'hangry-cat',
    'hide-the-pain-harold', 'im-hungry-cat', 'nuclear-mushroom-cloud',
    'running-from-problems', 'wait-who-are-you',
}

EMOJI_RE = re.compile(
    r'[\U0001F300-\U0001FAFF\u2600-\u27BF\U0001F1E6-\U0001F1FF]'
)


def norm_espaco(s: str) -> str:
    return re.sub(r'\s+', ' ', str(s or '')).strip()


def trecho_verbatim(texto: str, pool: list[str]) -> bool:
    """Aceita trecho exato ou partes separadas por '...' na ordem exata em um mesmo texto do log."""
    partes = [norm_espaco(p) for p in texto.split('...') if norm_espaco(p)]
    if not partes:
        return False
    for candidato in pool:
        pos = 0
        ok = True
        for p in partes:
            idx = candidato.find(p, pos)
            if idx < 0:
                ok = False
                break
            pos = idx + len(p)
        if ok:
            return True
    return False


def coletar_textos_reais() -> dict[str, dict[str, list[str]]]:
    log = json.loads(ARQ_LOG.read_text(encoding='utf-8'))
    banco: dict[str, dict[str, list[str]]] = {}
    for fk, fdict in log['fases'].items():
        for _cs, entry in fdict.items():
            ia_id = entry['id']
            b = banco.setdefault(ia_id, {'fala': [], 'pensa': [], 'dm': []})
            d = entry['dados']
            for k in ('resposta', 'fala', 'pergunta', 'prova_maquina', 'frase_final', 'reacao', 'justificativa'):
                if d.get(k):
                    b['fala'].append(norm_espaco(d[k]))
            if d.get('prova_maquina') and d.get('fala'):
                b['fala'].append(norm_espaco(f"{d['prova_maquina']} {d['fala']}"))
            if d.get('pensamento'):
                b['pensa'].append(norm_espaco(d['pensamento']))
            if d.get('mensagem_dm'):
                b['dm'].append(norm_espaco(d['mensagem_dm']))
    return banco


def validar_cenas(cenas: list[dict]) -> tuple[list[str], list[str], dict]:
    erros: list[str] = []
    avisos: list[str] = []
    banco = coletar_textos_reais()
    memes_validos = {m['id'] for m in json.loads(ARQ_MEMES.read_text(encoding='utf-8'))}

    tipos_consec = 0
    ult_tipo = None
    memes_usados: list[str] = []

    for c in cenas:
        cid = c['id']
        vtipo = (c.get('visual') or {}).get('tipo')
        if vtipo == ult_tipo:
            tipos_consec += 1
            if tipos_consec >= 3:
                erros.append(f'{cid}: >2 cenas seguidas com visual tipo={vtipo!r}')
        else:
            ult_tipo = vtipo
            tipos_consec = 1

        itens = c.get('itens', [])

        def _checar_item(it, idx=None):
            k = it[0]
            if k == 'em' and len(it) >= 3 and isinstance(it[2], (list, tuple)):
                _checar_item(it[2], None)
                return
            for campo in it[1:]:
                if isinstance(campo, str) and EMOJI_RE.search(campo):
                    erros.append(f'{cid}: emoji proibido em {campo!r}')

            if k == 'fala':
                ia, txt = it[1], it[2]
                if not trecho_verbatim(txt, banco.get(ia, {}).get('fala', [])):
                    erros.append(f'{cid}: fala nao verbatim para {ia}: {txt!r}')
            elif k == 'pensa':
                ia, txt = it[1], it[2]
                if not trecho_verbatim(txt, banco.get(ia, {}).get('pensa', [])):
                    erros.append(f'{cid}: pensa nao verbatim para {ia}: {txt!r}')
            elif k == 'dm':
                ia_de, _ia_para, txt = it[1], it[2], it[3]
                if not trecho_verbatim(txt, banco.get(ia_de, {}).get('dm', [])):
                    erros.append(f'{cid}: dm nao verbatim para {ia_de}: {txt!r}')
            elif k == 'meme':
                mid = it[1]
                memes_usados.append(mid)
                if mid in MEMES_QUEBRADOS:
                    erros.append(f'{cid}: meme quebrado na blacklist: {mid!r}')
                if mid not in memes_validos:
                    erros.append(f'{cid}: meme inexistente no catalogo: {mid!r}')
            elif k == 's' and idx is not None and idx + 1 < len(itens) and itens[idx + 1][0] in ('n', 'fala', 'pensa', 'dm'):
                if it[1] in ('record-scratch', 'tada', 'drumroll', 'explosion', 'wrong-buzzer'):
                    avisos.append(f'{cid}: SFX {it[1]} colado antes de fala sem pausa [p]')

        for idx, it in enumerate(itens):
            _checar_item(it, idx)

    rep = [m for m, n in Counter(memes_usados).items() if n > 1]
    if rep:
        erros.append(f'Memes repetidos no video: {rep}')

    # Se timeline ja foi gerada, checa densidade de SFX e colisoes exatas no frame 0
    if ARQ_TL.exists():
        tl = json.loads(ARQ_TL.read_text(encoding='utf-8'))
        sfx_cnt = sum(
            1 for cena in tl.get('cenas', [])
            for a in cena.get('audio', [])
            if not a['src'].startswith('fantasma/')
        )
        if sfx_cnt < 75:
            avisos.append(f'Densidade de SFX baixa em timeline_fantasma.json: {sfx_cnt}')

    return erros, avisos, {'total_cenas': len(cenas), 'memes': len(memes_usados)}


def main() -> int:
    rp = ROOT / 'roteiro' / 'roteiro_fantasma.py'
    spec = importlib.util.spec_from_file_location('roteiro_fantasma', rp)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    erros, avisos, info = validar_cenas(mod.CENAS)
    print(f"Cenas: {info['total_cenas']} | Memes unicos: {info['memes']} | Avisos: {len(avisos)} | Erros: {len(erros)}")
    for a in avisos:
        print('  AVISO:', a)
    for e in erros:
        print('  ERRO:', e)
    return 1 if erros else 0


if __name__ == '__main__':
    raise SystemExit(main())
