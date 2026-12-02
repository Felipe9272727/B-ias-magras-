#!/usr/bin/env python3
"""AMONG US: HUMANO VS IAS (au_humano): confere que o roteiro (video/roteiro/roteiro_au_humano.py)
cumpre todas as regras do canal contra os 5 logs canonicos em amongus/logs_humano/:
- Toda fala, pensamento e chat de IA (e toda fala de reuniao do Roxo) foi COPIADA do log
  (aceita cortes com '...' / '...', cada pedaco na mesma ordem no mesmo texto; e textoOriginal como fallback).
- {'inferido': True} e permitido APENAS em ['pensa', 'Roxo', texto, {'inferido': True}]
  (nunca em IAs, nunca em 'fala' do Roxo, nunca em 'chat').
- ZERO emojis em qualquer texto do roteiro.
- ZERO memes repetidos, inexistentes no catalog.json ou pertencentes a MEMES_RUINS.

Uso: python3 video/scripts/au_humano_conferir.py
     python3 video/scripts/au_humano_conferir.py 'trecho'   (procura um trecho nos 5 logs)
"""
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOGS = ROOT / 'amongus' / 'logs_humano'
PUB = ROOT / 'video' / 'remotion' / 'public'

PARTIDAS = {
    1: 'partida_20261202_175455_996379267.json',
    2: 'partida_20261202_201203_751123942.json',
    3: 'partida_20261202_204152_828097321.json',
    4: 'partida_20261202_205930_994510346.json',
    5: 'partida_20261202_211924_267291363.json',
}

MEMES_RUINS = {
    'cat-ok-thumbs-up',
    'coffin-dance-byu',
    'goodbye-see-ya',
    'hangry-cat',
    'hide-the-pain-harold',
    'im-hungry-cat',
    'nuclear-mushroom-cloud',
    'running-from-problems',
    'wait-who-are-you',
}

EMOJI_RE = re.compile(
    '['
    '\U0001F1E0-\U0001F1FF'  # bandeiras
    '\U0001F300-\U0001F5FF'  # simbolos e pictogramas
    '\U0001F600-\U0001F64F'  # emoticons
    '\U0001F680-\U0001F6FF'  # transporte e mapa
    '\U0001F700-\U0001F77F'
    '\U0001F780-\U0001F7FF'
    '\U0001F800-\U0001F8FF'
    '\U0001F900-\U0001F9FF'  # suplemento
    '\U0001FA00-\U0001FA6F'
    '\U0001FA70-\U0001FAFF'
    '\U00002600-\U000027BF'  # misc symbols & dingbats
    '\U0000FE0E-\U0000FE0F'  # variation selectors
    '\U0000200D'             # ZWJ
    '\U00002B50\U00002B55\U0000231A\U0000231B\U000023E9-\U000023FA\U000025AA\U000025AB\U000025FE\U000025FD'
    ']+'
)


def norm(t):
    return re.sub(r'\s+', ' ', (t or '').replace('’', "'").replace('“', '"').replace('”', '"')).strip()


def tem_emoji(texto):
    if not isinstance(texto, str):
        return []
    return EMOJI_RE.findall(texto)


def extrair_strings(obj, caminho=''):
    """Percorre recursivamente dicts/listas de uma cena e devolve (caminho, str)."""
    if isinstance(obj, str):
        yield caminho, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from extrair_strings(v, f'{caminho}.{k}' if caminho else str(k))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            yield from extrair_strings(v, f'{caminho}[{i}]')


def fontes(n):
    """(cor, onde, texto) de tudo que foi dito ou pensado na partida n."""
    if n not in PARTIDAS:
        return []
    p = json.loads((LOGS / PARTIDAS[n]).read_text(encoding='utf-8'))
    out = []
    for i, r in enumerate(p.get('reunioes', [])):
        for f in r.get('falas', []):
            out.append((f['cor'], f'reuniao {i} (t{r["tique"]}) fala r{f.get("rodada")}', f.get('texto')))
            if f.get('textoOriginal'):
                out.append((f['cor'], f'reuniao {i} (t{r["tique"]}) fala original r{f.get("rodada")}', f.get('textoOriginal')))
            out.append((f['cor'], f'reuniao {i} (t{r["tique"]}) pensamento da fala r{f.get("rodada")}', f.get('pensamento')))
        for c, t in (r.get('pensamentosVoto') or {}).items():
            out.append((c, f'reuniao {i} (t{r["tique"]}) pensamento do voto', t))
    for tq in p.get('tiques', []):
        for d in tq.get('decisoes', []):
            out.append((d['cor'], f't{tq["tique"]} pensamento da jogada', d.get('pensamento')))
            if d.get('chat'):
                out.append((d['cor'], f't{tq["tique"]} chat da jogada', d.get('chat')))
    for c in p.get('chatImpostores', []):
        out.append((c['cor'], f't{c["tique"]} chat dos impostores', c.get('texto')))
    return [(c, o, norm(t)) for c, o, t in out if t and norm(t)]


_F = {}


def achar(n, cor, texto):
    """Lista de lugares do log da partida n onde a cor disse/pensou o texto (com cortes em '...')."""
    if n not in _F:
        _F[n] = fontes(n)
    pedacos = [norm(x) for x in re.split(r'\.\.\.|…', texto) if norm(x)]
    if not pedacos:  # "..." literal: o texto inteiro do log tem que ser so isso
        return [onde for c, onde, t in _F[n] if (not cor or c == cor) and t in ('...', '…')]
    achados = []
    for c, onde, t in _F[n]:
        if cor and c != cor:
            continue
        pos = 0
        for pd in pedacos:
            pos = t.find(pd, pos)
            if pos < 0:
                break
            pos += len(pd)
        else:
            achados.append(onde)
    return achados


def validar_cenas(cenas, catalog_memes=None):
    """Valida todas as cenas do roteiro_au_humano. Retorna (ok_falas, erros)."""
    if catalog_memes is None:
        cat_path = PUB / 'gifs' / 'catalog.json'
        catalog_memes = {m['id']: m for m in json.loads(cat_path.read_text(encoding='utf-8'))} if cat_path.exists() else {}

    erros = []
    ok = 0
    memes_usados = Counter()

    for c in cenas:
        cid = c.get('id', '?')
        partida = c.get('partida')

        # 1. Zero emojis em qualquer campo textual da cena
        for cam_str, txt in extrair_strings(c, f'cena {cid}'):
            ems = tem_emoji(txt)
            if ems:
                erros.append(f'{cam_str}: emoji proibido encontrado ({ems}) em "{txt[:60]}"')

        # 2. Validacao item a item
        for idx, it in enumerate(c.get('itens', [])):
            if not it:
                continue
            k = it[0]
            opc = it[-1] if isinstance(it[-1], dict) else {}
            base = it[:-1] if opc else it

            if opc.get('inferido'):
                if not (k == 'pensa' and len(base) >= 3 and base[1] == 'Roxo'):
                    erros.append(f"cena {cid} item {idx}: {{'inferido': True}} so e permitido em ['pensa', 'Roxo', texto]")
                    continue
                ok += 1
                continue

            if k in ('fala', 'pensa', 'chat'):
                cor = base[1]
                texto = base[2]
                if not isinstance(texto, str) or not texto.strip():
                    erros.append(f'cena {cid} item {idx}: texto vazio em {k} de {cor}')
                    continue
                if achar(partida, cor, texto):
                    ok += 1
                else:
                    erros.append(f'cena {cid}: P{partida} {cor} ({k}) nao tem origem no log: {texto[:90]}')
            elif k == 'meme':
                memes_usados[base[1]] += 1

    # 3. Validacao de memes (sem repeticao, sem MEMES_RUINS, existente no catalog.json)
    for m, n_vezes in memes_usados.items():
        if n_vezes > 1:
            erros.append(f'meme repetido: {m} ({n_vezes}x)')
        if m in MEMES_RUINS:
            erros.append(f'meme proibido (MEMES_RUINS): {m}')
        elif catalog_memes and m not in catalog_memes:
            erros.append(f'meme inexistente no catalog.json: {m}')

    return ok, erros


def main():
    if len(sys.argv) > 1:
        termo = norm(sys.argv[1])
        for n in sorted(PARTIDAS):
            if n not in _F:
                _F[n] = fontes(n)
            for c, onde, t in _F[n]:
                if termo in t:
                    print(f'P{n} {c}: {onde} -> {t[:120]}')
        return

    roteiro_path = ROOT / 'video' / 'roteiro' / 'roteiro_au_humano.py'
    if not roteiro_path.exists():
        raise SystemExit(f'Arquivo de roteiro nao encontrado: {roteiro_path}')

    spec = importlib.util.spec_from_file_location('roteiro_au_humano', roteiro_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    ok, erros = validar_cenas(mod.CENAS)
    if erros:
        print(f'ROTEIRO REPROVADO ({len(erros)} erro(s)):')
        for e in erros:
            print(f'  - {e}')
        sys.exit(1)
    print(f'OK: {ok} falas/pensamentos conferidos nos 5 logs, 0 emojis, 0 erros de meme')


if __name__ == '__main__':
    main()
