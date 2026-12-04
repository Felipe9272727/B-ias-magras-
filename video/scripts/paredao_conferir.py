#!/usr/bin/env python3
"""PAREDAO DAS IAS (Temporada 1): validador canonico (R2) de video/roteiro/roteiro_paredao.py.

Confere todas as regras do canal e do contrato canonico contra:
- paredao/gravacoes/temporada_01/temporada_final.json
- video/remotion/public/gifs/catalog.json
- video/remotion/public/music/music.json
- video/remotion/public/sfx/ (+ sfx_jogo/)

Regras validadas (R2):
1. Schema canonico de CENAS, itens e props de visual por cenario.
2. 100% verbatim: toda fala, pensa e var conferida em temporada_final.json
   (eventos, dm_historico, confessionario_historico, juri_acareacoes,
   final_discursos, juri_votos, var_dossie), aceitando cortes '...'/'…'.
3. ZERO emojis, ZERO sussurro ([whispers]/sussurr), ZERO 3a pessoa ("o Felipe").
4. ZERO memes repetidos, ZERO MEMES_RUINS (incl. 'coffin-dance' e GIFs
   corrompidos 'AVENGERS, ASSEMBLE!!' / Kfc-OaQOP4oAAAAC), todos presentes
   no catalog.json.
5. Todas as musicas em music.json + MP3 presente em disco; todos os SFX em disco.
6. Regra visual: nunca > 2 cenas seguidas com o mesmo visual['tipo'].
7. Ritmo e duracao:
   - ['var', ...] nao infla duracao falada e exige fala/narracao na mesma cena.
   - Duracao alvo: 17.0 a 24.0 min (a1_* <= 12.0s; b2_* <= 20.0s).
   - Gap maximo sem efeito visual (selo/meme/numero/var): ERRO se > 28.0s, AVISO se > 22.0s.

Uso:
    python3 video/scripts/paredao_conferir.py
    python3 video/scripts/paredao_conferir.py --roteiro caminho/para/roteiro.py
    python3 video/scripts/paredao_conferir.py 'trecho para buscar no log'
"""
import argparse
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOG_PATH = ROOT / 'paredao' / 'gravacoes' / 'temporada_01' / 'temporada_final.json'
ROTEIRO_PADRAO = ROOT / 'video' / 'roteiro' / 'roteiro_paredao.py'
PUB = ROOT / 'video' / 'remotion' / 'public'

VALID_IAS = {
    'qwen', 'minimax', 'inkling', 'deepseek', 'glm',
    'hydrogen', 'haiku', 'mimo', 'luna',
}

VALID_VISUAIS = {
    'casa', 'confessionario', 'arena', 'palco',
    'juri', 'elenco', 'comentarios', 'premios',
}

VALID_COMODOS = {'Sala', 'Jardim', 'Quarto VIP', 'Xepa', 'Confessionario'}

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

EMOJI_RE = re.compile(
    '['
    '\U0001F1E0-\U0001F1FF'
    '\U0001F300-\U0001F5FF'
    '\U0001F600-\U0001F64F'
    '\U0001F680-\U0001F6FF'
    '\U0001F700-\U0001F77F'
    '\U0001F780-\U0001F7FF'
    '\U0001F800-\U0001F8FF'
    '\U0001F900-\U0001F9FF'
    '\U0001FA00-\U0001FA6F'
    '\U0001FA70-\U0001FAFF'
    '\U00002600-\U000027BF'
    '\U0000FE0E-\U0000FE0F'
    '\U0000200D'
    '\U00002B50\U00002B55\U0000231A\U0000231B\U000023E9-\U000023FA\U000025AA\U000025AB\U000025FE\U000025FD'
    ']+'
)

SUSSURRO_RE = re.compile(r'\[whispers?\]|sussurr', re.IGNORECASE)
TERCEIRA_PESSOA_RE = re.compile(r'\b(?:o|do|pro|ao|pelo|com\s+o)\s+Felipe\b', re.IGNORECASE)

PALAVRAS_POR_SEG = 2.55
MAX_GAP_ERRO = 28.0
MAX_GAP_AVISO = 22.0
DUR_MIN_ALVO = 17.0
DUR_MAX_ALVO = 24.0
MAX_ABERTURA_SEG = 12.0
MAX_REGRAS_SEG = 20.0


def norm(t):
    """Normaliza espacos e aspas tipograficas para comparacao verbatim."""
    return re.sub(
        r'\s+',
        ' ',
        (t or '')
        .replace('’', "'")
        .replace('‘', "'")
        .replace('“', '"')
        .replace('”', '"'),
    ).strip()


def tem_emoji(texto):
    """Retorna lista de emojis proibidos encontrados em texto."""
    if not isinstance(texto, str):
        return []
    return EMOJI_RE.findall(texto)


def extrair_strings(obj, caminho=''):
    """Percorre recursivamente dicts/listas e devolve (caminho, str)."""
    if isinstance(obj, str):
        yield caminho, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from extrair_strings(v, f'{caminho}.{k}' if caminho else str(k))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            yield from extrair_strings(v, f'{caminho}[{i}]')


def eh_meme_corrompido(meme_id, meta):
    """Detecta GIFs corrompidos que apontam para o mesmo asset de avengers-assemble."""
    if meme_id in MEMES_RUINS:
        return True
    if meme_id == 'avengers-assemble' or not isinstance(meta, dict):
        return False
    burned = (meta.get('burned_text') or '').upper()
    url = meta.get('media_url') or ''
    return CORRUPTED_TEXT_FRAG in burned or CORRUPTED_URL_FRAG in url


def _musica_em_disco(meta):
    """Confere se o arquivo MP3 da musica existe em public/music/."""
    f = meta.get('file') if isinstance(meta, dict) else None
    if not f:
        return False
    p1 = PUB / f
    p2 = PUB / 'music' / Path(f).name
    return p1.exists() or p2.exists()


def carregar_catalogos():
    """Carrega catalogos de memes, musicas e SFX disponiveis em disco."""
    meme_paths = [PUB / 'memes' / 'catalog.json', PUB / 'gifs' / 'catalog.json']
    memes = {}
    for p in meme_paths:
        if p.exists():
            for m in json.loads(p.read_text(encoding='utf-8')):
                memes[m['id']] = m

    music_path = PUB / 'music' / 'music.json'
    musicas = {}
    if music_path.exists():
        for m in json.loads(music_path.read_text(encoding='utf-8')):
            musicas[m['id']] = m

    sfx_disponiveis = set()
    for pasta in ('sfx', 'sfx_jogo'):
        d = PUB / pasta
        if d.exists():
            for fp in d.iterdir():
                if fp.is_file() and fp.suffix.lower() in ('.mp3', '.wav', '.ogg'):
                    sfx_disponiveis.add(fp.stem)

    sfx_json = PUB / 'sfx' / 'sfx.json'
    if sfx_json.exists():
        for entry in json.loads(sfx_json.read_text(encoding='utf-8')):
            sid = entry.get('id')
            sfile = entry.get('file')
            if sid and sfile and (PUB / 'sfx' / sfile).exists():
                sfx_disponiveis.add(sid)

    return memes, musicas, sfx_disponiveis


def carregar_fontes(log_path=LOG_PATH):
    """Extrai todas as entradas textuais indexadas de temporada_final.json."""
    data = json.loads(Path(log_path).read_text(encoding='utf-8'))
    est = data.get('estado', data)
    out = []

    def add(kind, ia, alvo, onde, txt):
        t = norm(txt)
        if t:
            out.append({
                'kind': kind,
                'ia': ia,
                'alvo': alvo,
                'onde': onde,
                'texto': txt,
                'texto_norm': t,
            })

    for ev in est.get('eventos', []):
        seq = ev.get('seq')
        dia = ev.get('dia')
        tipo = ev.get('tipo')
        ator = ev.get('ator')
        alvo = ev.get('alvo')
        if ev.get('fala'):
            add('fala', ator, alvo, f'eventos[seq={seq}] D{dia} {tipo} fala', ev['fala'])
        if ev.get('pensamento'):
            add('pensa', ator, alvo, f'eventos[seq={seq}] D{dia} {tipo} pensamento', ev['pensamento'])
        if ev.get('evento_concreto'):
            add('evento_concreto', ator, alvo, f'eventos[seq={seq}] D{dia} {tipo} evento_concreto', ev['evento_concreto'])
        meta = ev.get('metadata') or {}
        if isinstance(meta, dict) and meta.get('texto_telao'):
            add('fala', meta.get('autor') or ator, meta.get('vitima') or alvo,
                f'eventos[seq={seq}] D{dia} {tipo} texto_telao', meta['texto_telao'])

    for i, dm in enumerate(est.get('dm_historico', [])):
        autor = dm.get('autor')
        rec = dm.get('receptor')
        dia = dm.get('dia')
        comodo = dm.get('comodo')
        if dm.get('mensagem'):
            add('fala', autor, rec, f'dm_historico[{i}] D{dia} {comodo} mensagem', dm['mensagem'])
        if dm.get('pensamento'):
            add('pensa', autor, rec, f'dm_historico[{i}] D{dia} {comodo} pensamento', dm['pensamento'])
        if dm.get('evidencia'):
            add('evidencia', autor, rec, f'dm_historico[{i}] D{dia} {comodo} evidencia', dm['evidencia'])

    for i, cf in enumerate(est.get('confessionario_historico', [])):
        autor = cf.get('autor')
        alvo = cf.get('alvo')
        dia = cf.get('dia')
        tipo = cf.get('tipo')
        if cf.get('evento_concreto'):
            add('evento_concreto', autor, alvo, f'confessionario_historico[{i}] D{dia} {tipo}', cf['evento_concreto'])

    for i, ac in enumerate(est.get('juri_acareacoes', [])):
        jurada = ac.get('jurada')
        alvo = ac.get('direcionado_a')
        if ac.get('pergunta'):
            add('fala', jurada, alvo, f'juri_acareacoes[{i}] {jurada}->{alvo}', ac['pergunta'])

    for ia_id, txt in (est.get('final_discursos') or {}).items():
        add('fala', ia_id, None, f'final_discursos[{ia_id}]', txt)

    for i, jv in enumerate(est.get('juri_votos', [])):
        jurada = jv.get('jurada')
        voto = jv.get('voto')
        if jv.get('frase'):
            add('fala', jurada, voto, f'juri_votos[{i}] {jurada}->{voto}', jv['frase'])

    for jurada, items in (est.get('var_dossie') or {}).items():
        for i, it in enumerate(items or []):
            fin = it.get('finalista')
            if it.get('detalhe'):
                add('var_dossie', fin, jurada, f'var_dossie[{jurada}][{i}] finalista={fin}', it['detalhe'])

    return out


def _casa_pedacos(texto_norm_alvo, pedacos):
    """Confere se todos os pedacos aparecem na ordem exata dentro de texto_norm_alvo."""
    pos = 0
    for pd in pedacos:
        pos = texto_norm_alvo.find(pd, pos)
        if pos < 0:
            return False
        pos += len(pd)
    return True


def achar_verbatim(fontes, tipo_item, ia_id, texto, alvo_id=None):
    """Busca citacao verbatim em temporada_final.json."""
    pedacos = [norm(x) for x in re.split(r'\.\.\.|…', texto) if norm(x)]
    literal_ret = norm(texto) in ('...', '…')

    def match(txt_norm):
        if not pedacos:
            return literal_ret and txt_norm in ('...', '…')
        return _casa_pedacos(txt_norm, pedacos)

    achados = []
    for f in fontes:
        kind = f['kind']
        if tipo_item == 'fala':
            if kind not in ('fala', 'evento_concreto') or f['ia'] != ia_id:
                continue
        elif tipo_item == 'pensa':
            if kind != 'pensa' or f['ia'] != ia_id:
                continue
        elif tipo_item == 'var':
            eh_dossie = (kind == 'var_dossie' and f['ia'] == alvo_id and f['alvo'] == ia_id)
            eh_finalista = (kind in ('fala', 'pensa', 'evento_concreto', 'evidencia') and f['ia'] == alvo_id)
            eh_jurada_sobre = (
                (f['onde'].startswith('juri_acareacoes') or f['onde'].startswith('juri_votos'))
                and f['ia'] == ia_id and f['alvo'] == alvo_id
            )
            if not (eh_dossie or eh_finalista or eh_jurada_sobre):
                continue
        else:
            continue

        if match(f['texto_norm']):
            achados.append(f['onde'])

    return achados


def _is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _validar_visual_props(cid, vis, ias_na_cena, erros, avisos):
    """Valida props especificas por tipo de cenario para alinhar contrato com Remotion."""
    vtipo = vis.get('tipo')
    if vtipo == 'casa':
        comodo = vis.get('comodo')
        if comodo is not None and comodo not in VALID_COMODOS:
            erros.append(f'cena {cid}: visual["comodo"]="{comodo}" invalido; validos={sorted(VALID_COMODOS)}')
        if vis.get('grafo_vivo'):
            fals = vis.get('falsidades')
            if not isinstance(fals, list) or not fals:
                erros.append(f'cena {cid}: casa com grafo_vivo=True exige lista nao-vazia visual["falsidades"]')
            else:
                for fi, fitem in enumerate(fals):
                    if isinstance(fitem, dict):
                        a, r, ar = fitem.get('autor'), fitem.get('receptor'), fitem.get('alvo_real')
                    elif isinstance(fitem, (list, tuple)) and len(fitem) == 3:
                        a, r, ar = fitem
                    else:
                        erros.append(f'cena {cid}: falsidades[{fi}] deve ser (autor, receptor, alvo_real) ou dict')
                        continue
                    if a not in VALID_IAS or r not in VALID_IAS or ar not in VALID_IAS:
                        erros.append(f'cena {cid}: falsidades[{fi}] contem ia_id invalido ({a}, {r}, {ar})')

    elif vtipo == 'confessionario':
        ia_poltrona = vis.get('ia')
        if ia_poltrona not in VALID_IAS:
            erros.append(f'cena {cid}: confessionario exige visual["ia"] valido (recebeu {ia_poltrona!r})')
        ias_distintas = set(ias_na_cena)
        if len(ias_distintas) > 1 and not vis.get('troca_ia'):
            erros.append(
                f'cena {cid}: confessionario tem multiplas IAs ({sorted(ias_distintas)}) sem visual["troca_ia"]=True'
            )
        if 'alvo' in vis and vis['alvo'] is not None and vis['alvo'] not in VALID_IAS:
            erros.append(f'cena {cid}: confessionario visual["alvo"]="{vis["alvo"]}" invalido')

    elif vtipo == 'arena':
        sub = vis.get('subtipo')
        if sub not in ('prova', 'telao', 'resta_um'):
            erros.append(f'cena {cid}: arena exige visual["subtipo"] in {{prova, telao, resta_um}}')
        dados = vis.get('dados')
        if not isinstance(dados, (dict, list)) or not dados:
            erros.append(f'cena {cid}: arena ({sub}) exige visual["dados"] nao-vazio')

    elif vtipo == 'palco':
        sub = vis.get('subtipo')
        if sub not in ('paredao', 'eliminacao', 'dupla', 'semifinal', 'coroacao'):
            erros.append(
                f'cena {cid}: palco exige visual["subtipo"] in {{paredao, eliminacao, dupla, semifinal, coroacao}}'
            )

    elif vtipo == 'juri':
        if vis.get('jurada') is not None and vis.get('jurada') not in VALID_IAS:
            erros.append(f'cena {cid}: juri visual["jurada"] invalido ({vis.get("jurada")!r})')
        if vis.get('finalista') is not None and vis.get('finalista') not in ('luna', 'deepseek'):
            erros.append(f'cena {cid}: juri visual["finalista"] deve ser "luna" ou "deepseek"')
        if not isinstance(vis.get('placar_final'), dict):
            erros.append(f'cena {cid}: juri exige visual["placar_final"] dict')
        if not isinstance(vis.get('var_ativo'), bool):
            erros.append(f'cena {cid}: juri exige visual["var_ativo"] bool')

    elif vtipo == 'premios':
        linhas = vis.get('linhas')
        if not isinstance(linhas, list) or not linhas:
            erros.append(f'cena {cid}: premios exige visual["linhas"] lista nao-vazia')


def validar_cenas(
    cenas,
    fontes=None,
    catalog_memes=None,
    catalog_musicas=None,
    sfx_disponiveis=None,
    check_duracao=True,
    check_gaps=True,
):
    """Valida todas as cenas de roteiro_paredao.py. Retorna (erros, avisos, metricas)."""
    if fontes is None:
        fontes = carregar_fontes()
    if catalog_memes is None or catalog_musicas is None or sfx_disponiveis is None:
        m_cat, mu_cat, sfx_cat = carregar_catalogos()
        if catalog_memes is None:
            catalog_memes = m_cat
        if catalog_musicas is None:
            catalog_musicas = mu_cat
        if sfx_disponiveis is None:
            sfx_disponiveis = sfx_cat

    erros = []
    avisos = []

    if not isinstance(cenas, list) or not cenas:
        return ['CENAS deve ser uma lista nao-vazia'], [], {}

    ids_vistos = set()
    memes_usados = Counter()
    dist_visual = Counter()
    verbatim_ok = Counter()

    palavras_totais = 0
    pausas_totais = 0.0
    selos_totais = 0
    numeros_totais = 0
    falas_longas = []
    visuais_seq = []

    t_atual = 0.0
    abertura_seg = 0.0
    regras_seg = 0.0
    efeitos_t = []  # (timestamp_seg, label)

    for idx_cena, c in enumerate(cenas):
        if not isinstance(c, dict):
            erros.append(f'cena[{idx_cena}]: deve ser dict, recebeu {type(c).__name__}')
            continue

        cid = c.get('id')
        if not isinstance(cid, str) or not cid.strip():
            erros.append(f'cena[{idx_cena}]: campo "id" obrigatorio (str nao vazia)')
            cid = f'idx_{idx_cena}'
        elif cid in ids_vistos:
            erros.append(f'cena {cid}: id duplicado')
        ids_vistos.add(cid)

        dia = c.get('dia')
        if not isinstance(dia, int) or isinstance(dia, bool) or dia < 0 or dia > 6:
            erros.append(f'cena {cid}: campo "dia" deve ser int entre 0 e 6 (recebeu {dia!r})')

        if 'cap' in c and c['cap'] is not None and (not isinstance(c['cap'], str) or not c['cap'].strip()):
            erros.append(f'cena {cid}: "cap" deve ser str nao vazia quando definido')

        if 'entrada' in c and c['entrada'] is not None and not isinstance(c['entrada'], str):
            erros.append(f'cena {cid}: "entrada" deve ser str')

        musica = c.get('musica')
        if musica is not None:
            if not isinstance(musica, str) or not musica.strip():
                erros.append(f'cena {cid}: "musica" deve ser str nao vazia')
            elif catalog_musicas and musica not in catalog_musicas:
                erros.append(f'cena {cid}: musica "{musica}" inexistente em music.json')
            elif catalog_musicas and not _musica_em_disco(catalog_musicas[musica]):
                erros.append(f'cena {cid}: arquivo mp3 da musica "{musica}" ausente em public/music/')

        # Zero emojis e zero sussurro recursivamente
        for cam_str, txt in extrair_strings(c, f'cena {cid}'):
            ems = tem_emoji(txt)
            if ems:
                erros.append(f'{cam_str}: emoji proibido encontrado ({ems}) em "{txt[:60]}"')
            if SUSSURRO_RE.search(txt):
                erros.append(f'{cam_str}: referencia a sussurro proibida em "{txt[:60]}"')

        itens = c.get('itens')
        if not isinstance(itens, list) or not itens:
            erros.append(f'cena {cid}: campo "itens" obrigatorio (lista nao vazia)')
            continue

        ias_na_cena = []
        tem_var_na_cena = False
        tem_voz_na_cena = False
        dur_cena = 0.0

        for idx_it, it in enumerate(itens):
            if not isinstance(it, (list, tuple)) or not it:
                erros.append(f'cena {cid} item[{idx_it}]: deve ser lista nao vazia')
                continue

            k = it[0]

            if k == 'n':
                if len(it) != 2 or not isinstance(it[1], str) or not it[1].strip():
                    erros.append(f'cena {cid} item[{idx_it}]: ["n", txt] invalido')
                    continue
                if TERCEIRA_PESSOA_RE.search(it[1]):
                    erros.append(f'cena {cid} item[{idx_it}]: narrador deve falar em 1a pessoa (proibido "o/do Felipe")')
                n_pal = len(it[1].split())
                palavras_totais += n_pal
                dt = n_pal / PALAVRAS_POR_SEG
                dur_cena += dt
                t_atual += dt
                tem_voz_na_cena = True

            elif k in ('fala', 'pensa'):
                if len(it) != 3 or it[1] not in VALID_IAS or not isinstance(it[2], str) or not it[2].strip():
                    erros.append(
                        f'cena {cid} item[{idx_it}]: ["{k}", ia_id, txt] invalido '
                        f'(ia_id={it[1] if len(it) > 1 else None!r})'
                    )
                    continue
                ia_id, txt = it[1], it[2]
                ias_na_cena.append(ia_id)
                n_pal = len(txt.split())
                palavras_totais += n_pal
                dt = n_pal / PALAVRAS_POR_SEG
                dur_cena += dt
                t_atual += dt
                tem_voz_na_cena = True
                if dt > 15.5:
                    falas_longas.append((cid, k, ia_id, round(dt, 1)))
                ach = achar_verbatim(fontes, k, ia_id, txt)
                if ach:
                    verbatim_ok[k] += 1
                else:
                    erros.append(f'cena {cid} item[{idx_it}]: {k} de {ia_id} nao encontrada verbatim no log: "{txt[:90]}"')

            elif k == 'var':
                if (
                    len(it) != 4
                    or it[1] not in VALID_IAS
                    or it[2] not in VALID_IAS
                    or not isinstance(it[3], str)
                    or not it[3].strip()
                ):
                    erros.append(f'cena {cid} item[{idx_it}]: ["var", jurada_id, finalista_id, txt_log] invalido')
                    continue
                jurada_id, finalista_id, txt_log = it[1], it[2], it[3]
                tem_var_na_cena = True
                efeitos_t.append((t_atual, f'{cid}[{idx_it}]:var'))
                ach = achar_verbatim(fontes, 'var', jurada_id, txt_log, alvo_id=finalista_id)
                if ach:
                    verbatim_ok['var'] += 1
                else:
                    erros.append(
                        f'cena {cid} item[{idx_it}]: var ({jurada_id} vs {finalista_id}) '
                        f'nao encontrado verbatim no log: "{txt_log[:90]}"'
                    )

            elif k == 'selo':
                if len(it) != 3 or not isinstance(it[1], str) or not it[1].strip() or not isinstance(it[2], str) or not it[2].strip():
                    erros.append(f'cena {cid} item[{idx_it}]: ["selo", txt, cor] invalido')
                    continue
                selos_totais += 1
                efeitos_t.append((t_atual, f'{cid}[{idx_it}]:selo'))

            elif k == 'meme':
                if len(it) != 2 or not isinstance(it[1], str) or not it[1].strip():
                    erros.append(f'cena {cid} item[{idx_it}]: ["meme", meme_id] invalido')
                    continue
                memes_usados[it[1]] += 1
                efeitos_t.append((t_atual, f'{cid}[{idx_it}]:meme'))

            elif k == 'numero':
                if len(it) != 3 or not isinstance(it[1], str) or not it[1].strip() or (it[2] is not None and not isinstance(it[2], str)):
                    erros.append(f'cena {cid} item[{idx_it}]: ["numero", big, sub] invalido')
                    continue
                numeros_totais += 1
                efeitos_t.append((t_atual, f'{cid}[{idx_it}]:numero'))

            elif k == 'p':
                if len(it) != 2 or not _is_num(it[1]) or it[1] <= 0:
                    erros.append(f'cena {cid} item[{idx_it}]: ["p", segs] invalido')
                    continue
                dt = float(it[1])
                pausas_totais += dt
                dur_cena += dt
                t_atual += dt

            elif k == 's':
                if len(it) != 3 or not isinstance(it[1], str) or not it[1].strip() or not _is_num(it[2]) or it[2] <= 0:
                    erros.append(f'cena {cid} item[{idx_it}]: ["s", sfx, vol] invalido')
                    continue
                if sfx_disponiveis and it[1] not in sfx_disponiveis:
                    erros.append(f'cena {cid} item[{idx_it}]: sfx "{it[1]}" ausente em public/sfx/ ou public/sfx_jogo/')

            else:
                erros.append(f'cena {cid} item[{idx_it}]: tipo de item desconhecido "{k}"')

        if tem_var_na_cena and not tem_voz_na_cena:
            erros.append(f'cena {cid}: contem ["var", ...] sem fala ou narracao na mesma cena (risco de buraco mudo)')

        if cid.startswith('a1'):
            abertura_seg += dur_cena
        if cid.startswith('b2'):
            regras_seg += dur_cena

        vis = c.get('visual')
        if not isinstance(vis, dict):
            erros.append(f'cena {cid}: campo "visual" obrigatorio (dict)')
        else:
            vtipo = vis.get('tipo')
            if vtipo not in VALID_VISUAIS:
                erros.append(f'cena {cid}: visual["tipo"]="{vtipo}" invalido; validos={sorted(VALID_VISUAIS)}')
            else:
                dist_visual[vtipo] += 1
                visuais_seq.append((cid, vtipo))
                _validar_visual_props(cid, vis, ias_na_cena, erros, avisos)

    # Regra: nunca > 2 cenas seguidas com o mesmo visual['tipo']
    run_tipo = None
    run_ids = []
    for cid, vtipo in visuais_seq:
        if vtipo == run_tipo:
            run_ids.append(cid)
            if len(run_ids) == 3:
                erros.append(
                    f'regra visual violada: >2 cenas seguidas com visual["tipo"]="{vtipo}" ({", ".join(run_ids)})'
                )
        else:
            run_tipo = vtipo
            run_ids = [cid]

    # Regra cronologica (Dias 2-4): DMs (casa com grafo_vivo) devem ocorrer antes do confessionario do mesmo dia
    conf_visto_dia = {}
    for c in cenas:
        if not isinstance(c, dict):
            continue
        dia = c.get('dia')
        vis = c.get('visual') if isinstance(c.get('visual'), dict) else {}
        vtipo = vis.get('tipo')
        if dia in (2, 3, 4):
            if vtipo == 'confessionario' and dia not in conf_visto_dia:
                conf_visto_dia[dia] = c.get('id', '?')
            elif vtipo == 'casa' and vis.get('grafo_vivo') and dia in conf_visto_dia:
                erros.append(
                    f'cronologia Dia {dia}: cena {c.get("id")} (casa/grafo_vivo) aparece apos '
                    f'confessionario ({conf_visto_dia[dia]})'
                )

    # Memes: zero repetidos, zero MEMES_RUINS, zero corrompidos, todos no catalog.json
    for m, n_vezes in memes_usados.items():
        if n_vezes > 1:
            erros.append(f'meme repetido: "{m}" ({n_vezes}x)')
        meta_m = catalog_memes.get(m) if catalog_memes else None
        if m in MEMES_RUINS:
            erros.append(f'meme proibido (MEMES_RUINS): "{m}"')
        elif catalog_memes and m not in catalog_memes:
            erros.append(f'meme inexistente no catalog.json: "{m}"')
        elif eh_meme_corrompido(m, meta_m):
            erros.append(f'meme corrompido no catalog.json (burned_text/URL invalida): "{m}"')

    # Duracao total, abertura e regras
    dur_seg = t_atual
    dur_min = dur_seg / 60.0 if dur_seg > 0 else 0.0
    memes_totais = sum(memes_usados.values())

    if check_duracao:
        if dur_min < DUR_MIN_ALVO or dur_min > DUR_MAX_ALVO:
            erros.append(
                f'duracao estimada ({dur_min:.2f} min) fora da faixa alvo [{DUR_MIN_ALVO:.1f}, {DUR_MAX_ALVO:.1f}] min'
            )
        if abertura_seg > MAX_ABERTURA_SEG:
            erros.append(f'abertura (a1_*) com {abertura_seg:.1f}s excede teto de {MAX_ABERTURA_SEG:.1f}s')
        if regras_seg > MAX_REGRAS_SEG:
            erros.append(f'regras (b2_*) com {regras_seg:.1f}s excede teto de {MAX_REGRAS_SEG:.1f}s')

    # Gaps sem efeito visual (selo/meme/numero/var)
    pontos = [(0.0, 'INICIO')] + efeitos_t + [(dur_seg, 'FIM')]
    gaps = []
    for i in range(1, len(pontos)):
        g = round(pontos[i][0] - pontos[i - 1][0], 2)
        gaps.append((g, pontos[i - 1][1], pontos[i][1]))
    maior_gap = max(gaps, key=lambda x: x[0]) if gaps else (0.0, '-', '-')
    gaps_22 = [g for g in gaps if g[0] > MAX_GAP_AVISO]
    gaps_18 = [g for g in gaps if g[0] > 18.0]

    if check_gaps:
        for g, de_l, ate_l in gaps:
            if g > MAX_GAP_ERRO:
                erros.append(f'gap sem efeito visual de {g:.1f}s (> {MAX_GAP_ERRO:.0f}s): {de_l} -> {ate_l}')
            elif g > MAX_GAP_AVISO:
                avisos.append(f'gap sem efeito visual de {g:.1f}s (> {MAX_GAP_AVISO:.0f}s): {de_l} -> {ate_l}')

    for cid, k, ia_id, seg in falas_longas:
        avisos.append(f'cena {cid}: {k} de {ia_id} estimada em {seg}s (> 15s recomendados em CLAUDE.md)')

    metricas = {
        'total_cenas': len(cenas),
        'palavras_totais': palavras_totais,
        'pausas_totais_seg': round(pausas_totais, 2),
        'duracao_estimada_seg': round(dur_seg, 1),
        'duracao_estimada_min': round(dur_min, 2),
        'abertura_seg': round(abertura_seg, 1),
        'regras_seg': round(regras_seg, 1),
        'memes_totais': memes_totais,
        'memes_por_min': round(memes_totais / dur_min, 2) if dur_min > 0 else 0.0,
        'selos_totais': selos_totais,
        'numeros_totais': numeros_totais,
        'verbatim_fala': verbatim_ok['fala'],
        'verbatim_pensa': verbatim_ok['pensa'],
        'verbatim_var': verbatim_ok['var'],
        'verbatim_total': sum(verbatim_ok.values()),
        'maior_gap_seg': maior_gap[0],
        'maior_gap_trecho': f'{maior_gap[1]} -> {maior_gap[2]}',
        'gaps_gt_22': len(gaps_22),
        'gaps_gt_18': len(gaps_18),
        'distribuicao_visual': dict(dist_visual),
    }

    return erros, avisos, metricas


def imprimir_metricas(m):
    """Imprime resumo de metricas estimadas no stdout."""
    seg_int = int(round(m['duracao_estimada_seg']))
    mm, ss = divmod(seg_int, 60)
    print('--- METRICAS ESTIMADAS (PAREDAO T1 - R2) ---')
    print(f"Total de cenas:        {m['total_cenas']}")
    print(
        f"Duracao estimada:      {mm:02d}:{ss:02d} "
        f"({m['duracao_estimada_seg']:.1f}s | {m['palavras_totais']} pal faladas @ {PALAVRAS_POR_SEG} pal/s + {m['pausas_totais_seg']}s pausas)"
    )
    print(f"Abertura / Regras:     a1={m['abertura_seg']}s (<=12s) | b2={m['regras_seg']}s (<=20s)")
    print(f"Memes totais:          {m['memes_totais']} ({m['memes_por_min']:.2f} memes/min)")
    print(f"Selos totais:          {m['selos_totais']} (Numeros grandes: {m['numeros_totais']})")
    print(
        f"Maior gap sem efeito:  {m['maior_gap_seg']:.1f}s ({m['maior_gap_trecho']}) "
        f"| >22s: {m['gaps_gt_22']} | >18s: {m['gaps_gt_18']}"
    )
    print(
        f"Verbatim conferidas:   {m['verbatim_total']} "
        f"(fala={m['verbatim_fala']}, pensa={m['verbatim_pensa']}, var={m['verbatim_var']})"
    )
    print('Distribuicao visual:')
    total = max(1, m['total_cenas'])
    for k, v in sorted(m['distribuicao_visual'].items(), key=lambda x: (-x[1], x[0])):
        print(f'  - {k:15s}: {v:3d} ({100.0 * v / total:4.1f}%)')


def buscar_trecho(termo, fontes):
    """Busca substring normalizada em todas as fontes de temporada_final.json."""
    q = norm(termo).lower()
    achados = 0
    for f in fontes:
        if q in f['texto_norm'].lower():
            print(f"[{f['kind']}] ia={f['ia']} alvo={f['alvo']} | {f['onde']} -> {f['texto_norm'][:140]}")
            achados += 1
    print(f'Total encontrados: {achados}')


def main():
    parser = argparse.ArgumentParser(description='Validador canonico R2 do roteiro Paredao das IAs T1')
    parser.add_argument('busca', nargs='?', help='Trecho opcional para pesquisar em temporada_final.json')
    parser.add_argument('--roteiro', type=Path, default=ROTEIRO_PADRAO, help='Caminho para roteiro_paredao.py')
    parser.add_argument('--sem-teto-dur', action='store_true', help='Desativa checagem de duracao alvo [17, 24] min')
    args = parser.parse_args()

    fontes = carregar_fontes()

    if args.busca:
        buscar_trecho(args.busca, fontes)
        return

    roteiro_path = args.roteiro.resolve()
    if not roteiro_path.exists():
        raise SystemExit(f'Arquivo de roteiro nao encontrado: {roteiro_path}')

    spec = importlib.util.spec_from_file_location('roteiro_paredao', roteiro_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    if not hasattr(mod, 'CENAS'):
        raise SystemExit(f'Modulo {roteiro_path} nao define lista CENAS')

    erros, avisos, metricas = validar_cenas(
        mod.CENAS,
        fontes=fontes,
        check_duracao=not args.sem_teto_dur,
    )
    imprimir_metricas(metricas)

    if avisos:
        print(f'\nAVISOS ({len(avisos)}):')
        for a in avisos:
            print(f'  ! {a}')

    if erros:
        print(f'\nROTEIRO REPROVADO ({len(erros)} erro(s)):')
        for e in erros:
            print(f'  - {e}')
        sys.exit(1)

    print(
        f"\nOK: {metricas['verbatim_total']} citacoes verbatim conferidas, "
        f"0 emojis, 0 erros de meme/musica/sfx, maior gap={metricas['maior_gap_seg']:.1f}s, ritmo visual aprovado."
    )


if __name__ == '__main__':
    main()
