#!/usr/bin/env python3
"""AMONG US: HUMANO VS IAS (au_humano, The Skeld, 10 jogadores, 5 partidas):
converte os 5 logs canonicos (amongus/logs_humano/*.json, fonte de verdade)
para o formato leve lido pelo Remotion (video/remotion/public/au_humano/partidaN.json).

Diferencas para o au8_dados.py:
- logs_humano nao tem "ponto": sintetiza [x, y] deterministico e continuo via amongus/pontos3.json
  com ancora por sala, ida unica a console em tarefa, anti-sobreposicao (>= 95 px) e duto exato;
- morto permanece congelado na sala onde morreu (ou foi ejetado); corpo morto fica com distancia
  >= 130 px de outros corpos na mesma sala e some do mapa quando removido de estado.corpos apos reuniao;
- mapeia tarefasFeitas -> tarefas, preenche papel/time/ehHumano a partir de jogadores[],
  normaliza eventos 'Reator'/'Luzes'/'O2' para 'sabotagem'/'conserto' com subtipo e gera cfg valido.
Uso: python3 video/scripts/au_humano_dados.py
"""
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOGS = ROOT / 'amongus' / 'logs_humano'
PONTOS_PATH = ROOT / 'amongus' / 'pontos3.json'
SAI = ROOT / 'video' / 'remotion' / 'public' / 'au_humano'
FORA = {'tarefa', 'tarefa_etapa', 'fantasma_funcao'}

PARTIDAS = {
    1: 'partida_20261202_175455_996379267.json',
    2: 'partida_20261202_201203_751123942.json',
    3: 'partida_20261202_204152_828097321.json',
    4: 'partida_20261202_205930_994510346.json',
    5: 'partida_20261202_211924_267291363.json',
}

MIN_DIST_VIVO = 95.0
MIN_DIST_CORPO = 130.0


def carregar_salas():
    return json.loads(PONTOS_PATH.read_text(encoding='utf-8'))['salas']


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def centroide_sala(sala_info):
    r = sala_info['rect']
    return [round(r['x'] + r['w'] / 2), round(r['y'] + r['h'] / 2)]


def clampar_rect(pt, rect, margem=56):
    x0 = rect['x'] + margem
    x1 = rect['x'] + rect['w'] - margem
    y0 = rect['y'] + margem
    y1 = rect['y'] + rect['h'] - margem
    if x0 > x1:
        x0 = x1 = rect['x'] + rect['w'] / 2
    if y0 > y1:
        y0 = y1 = rect['y'] + rect['h'] / 2
    return [round(max(x0, min(x1, pt[0]))), round(max(y0, min(y1, pt[1])))]


def escolher_ponto_livre(sala_info, ocupados, min_dist, idx_hint=0):
    """Escolhe um ponto livre na sala respeitando distancia minima de pontos ja ocupados."""
    spots = [[round(s['x']), round(s['y'])] for s in sala_info.get('spots', [])]
    rect = sala_info['rect']
    c = centroide_sala(sala_info)

    # 1. Tenta os spots pre-validados da sala (com rotacao deterministica pelo idx_hint)
    if spots:
        for off in range(len(spots)):
            cand = spots[(idx_hint + off) % len(spots)]
            if all(dist(cand, o) >= min_dist for o in ocupados):
                return cand, (idx_hint + off) % len(spots)

    # 2. Candidatos em anel/espiral ao redor do centroide (para salas cheias como Refeitorio no t0/t1)
    melhor = None
    melhor_d = -1.0
    k0 = max(0, idx_hint - len(spots))
    for volta in range(1, 7):
        rx = 96.0 * volta
        ry = 64.0 * volta
        passos = 8 * volta
        for step in range(passos):
            ang = (k0 + step) * (math.pi / 2.0) / volta + 0.45
            cand = clampar_rect([c[0] + rx * math.cos(ang), c[1] + ry * math.sin(ang)], rect)
            d_min = min((dist(cand, o) for o in ocupados), default=1e9)
            if d_min >= min_dist:
                return cand, None
            if d_min > melhor_d:
                melhor_d = d_min
                melhor = cand

    return (melhor if melhor is not None else c), None


def frase(t, alvo, lim=150):
    """Trecho copiado do pensamento de voto: a frase que cita o alvo (ou a primeira), cortada em fim de frase."""
    fs = [x.strip() for x in re.split(r'(?<=[.!?])\s+', t) if x.strip()]
    if not fs:
        return None
    f = next((x for x in fs if alvo in x), fs[0])
    if len(f) > lim:
        f = f[:lim].rsplit(' ', 1)[0].rstrip(',;:') + '...'
    return f


def motivos(r):
    """Por que a mesa votou assim: ate 2 pensamentos de voto (copiados do log) de quem votou no mais votado."""
    pv = r.get('pensamentosVoto') or {}
    cont = {}
    for a in r['votos'].values():
        if a != 'pular':
            cont[a] = cont.get(a, 0) + 1
    if not cont:
        return []
    alvo = r['expulso'] or max(cont, key=cont.get)
    out = []
    eleitores = [e for e, a in r['votos'].items() if a == alvo and pv.get(e)]
    eleitores.sort(key=lambda e: (alvo not in pv[e], len(pv[e])))
    for e in eleitores[:2]:
        f = frase(pv[e], alvo)
        if f:
            out.append(dict(cor=e, alvo=alvo, texto=f))
    return out


def normalizar_evento(e):
    d = {k: v for k, v in e.items() if k != 'ponto'}
    if d['tipo'] in ('Luzes', 'Reator', 'O2'):
        subtipo = d['tipo']
        if 'por' in d:
            return dict(tique=d['tique'], tipo='conserto', subtipo=subtipo, por=d['por'])
        return dict(tique=d['tique'], tipo='sabotagem', subtipo=subtipo, cor=d.get('cor'))
    return d


def converter(n, salas_info):
    p = json.loads((LOGS / PARTIDAS[n]).read_text(encoding='utf-8'))
    ev = p['eventos']
    info_jogadores = {j['cor']: j for j in p['jogadores']}
    cor_humano = (p.get('humano') or {}).get('cor', 'Roxo')

    saltos = {}
    for e in ev:
        if e['tipo'] == 'duto':
            saltos.setdefault(e['tique'], {})[e['cor']] = 'duto'

    # Estado persistente ao longo dos tiques:
    # pos_atual[cor] = (sala, [x, y], slot_idx, em_console)
    pos_atual = {}
    # morte_pos[cor] = (sala, [x, y])
    morte_pos = {}
    tiques = []

    for tq in p['tiques']:
        t = tq['tique']
        est = tq['estado']
        decs = {d['cor']: d for d in tq.get('decisoes', [])}
        corpos_lista = est.get('corpos') or []
        corpos = {c['cor']: c for c in corpos_lista}

        # Se t == 0, apenas inicializa posicoes no Refeitorio para continuidade no t1
        if t == 0:
            por_sala = {}
            for j in est['jogadores']:
                por_sala.setdefault(j['sala'], []).append(j)
            for sala, grupo in por_sala.items():
                s_info = salas_info[sala]
                ocup = []
                for idx, j in enumerate(sorted(grupo, key=lambda x: x['cor'])):
                    pt, slot = escolher_ponto_livre(s_info, ocup, MIN_DIST_VIVO, idx_hint=idx)
                    ocup.append(pt)
                    pos_atual[j['cor']] = (sala, pt, slot, False)
            continue

        # 1. Processa mortos e ejetados primeiro para congelar corpos e nao colidirem entre si
        mortos_por_sala = {}
        for cor, (msala, mpt) in morte_pos.items():
            mortos_por_sala.setdefault(msala, []).append(mpt)

        for j in est['jogadores']:
            cor = j['cor']
            if j['vivo']:
                continue
            if cor not in morte_pos:
                if not j.get('ejetado') and cor in corpos:
                    sala_morte = corpos[cor]['sala']
                else:
                    sala_morte = j['sala']
                ocup_corpos = mortos_por_sala.setdefault(sala_morte, [])
                ant = pos_atual.get(cor)
                if ant and ant[0] == sala_morte and all(dist(ant[1], o) >= MIN_DIST_CORPO for o in ocup_corpos):
                    pt_morte = list(ant[1])
                else:
                    pt_morte, _ = escolher_ponto_livre(salas_info[sala_morte], ocup_corpos, MIN_DIST_CORPO)
                ocup_corpos.append(pt_morte)
                morte_pos[cor] = (sala_morte, pt_morte)

        # 2. Processa vivos por sala (ordem deterministica: dutos -> quem ja estava na sala -> recem-chegados)
        vivos_por_sala = {}
        for j in est['jogadores']:
            if j['vivo']:
                vivos_por_sala.setdefault(j['sala'], []).append(j)

        novas_pos = {}
        for sala, grupo in vivos_por_sala.items():
            s_info = salas_info[sala]
            ocupados = []
            duto_grupo = []
            ficaram_grupo = []
            chegaram_grupo = []

            for j in grupo:
                cor = j['cor']
                if saltos.get(t, {}).get(cor) == 'duto':
                    duto_grupo.append(j)
                elif cor in pos_atual and pos_atual[cor][0] == sala:
                    ficaram_grupo.append(j)
                else:
                    chegaram_grupo.append(j)

            # 2a. Quem usou duto cai exatamente na grade do duto da sala destino (com offset se 2+ usarem o mesmo duto no mesmo tique)
            for j in sorted(duto_grupo, key=lambda x: x['cor']):
                cor = j['cor']
                duto_pt = s_info.get('duto')
                base_pt = [round(duto_pt['x']), round(duto_pt['y'])] if duto_pt else centroide_sala(s_info)
                if all(dist(base_pt, o) >= MIN_DIST_VIVO for o in ocupados):
                    pt = base_pt
                else:
                    pt, _ = escolher_ponto_livre(s_info, ocupados, MIN_DIST_VIVO, idx_hint=len(ocupados))
                ocupados.append(pt)
                novas_pos[cor] = (sala, pt, None, False)

            # 2b. Quem ja estava na sala mantem a coordenada (ou vai 1x a um console se iniciou tarefa)
            # Ordena colocando quem ja tinha slot valido antes
            ficaram_grupo.sort(key=lambda x: (pos_atual[x['cor']][2] is None, x['cor']))
            for j in ficaram_grupo:
                cor = j['cor']
                _, pt_ant, slot_ant, em_console = pos_atual[cor]
                acao = (decs.get(cor) or {}).get('acao', '')
                pt = list(pt_ant)
                slot = slot_ant
                novo_em_console = em_console

                if not em_console and 'fazer tarefa' in acao.lower() and s_info.get('consoles'):
                    # Move uma unica vez para o console mais livre se estiver distante de outros na sala
                    melhor_c = None
                    melhor_dc = -1.0
                    for c_pt in s_info['consoles']:
                        cand = [round(c_pt['x']), round(c_pt['y'])]
                        d_min = min((dist(cand, o) for o in ocupados), default=1e9)
                        if d_min >= MIN_DIST_VIVO and d_min > melhor_dc:
                            melhor_dc = d_min
                            melhor_c = cand
                    if melhor_c is not None:
                        pt = melhor_c
                        slot = None
                        novo_em_console = True

                # Se alguem de duto caiu exatamente em cima, evita sobreposicao apenas se muito colado (< 45px)
                if any(dist(pt, o) < 45.0 for o in ocupados):
                    pt, slot = escolher_ponto_livre(s_info, ocupados, MIN_DIST_VIVO, idx_hint=0)
                    novo_em_console = False

                ocupados.append(pt)
                novas_pos[cor] = (sala, pt, slot, novo_em_console)

            # 2c. Quem chegou andando na sala pega um spot/anel livre
            for idx, j in enumerate(sorted(chegaram_grupo, key=lambda x: x['cor'])):
                cor = j['cor']
                pt, slot = escolher_ponto_livre(s_info, ocupados, MIN_DIST_VIVO, idx_hint=idx)
                ocupados.append(pt)
                novas_pos[cor] = (sala, pt, slot, False)

        pos_atual.update(novas_pos)

        # 3. Monta lista de estados na ordem exata de est['jogadores']
        estados = []
        for j in est['jogadores']:
            cor = j['cor']
            info_j = info_jogadores[cor]
            eh_hum = bool(info_j.get('ehHumano') or cor == cor_humano)
            if j['vivo']:
                sala, pt, _, _ = novas_pos[cor]
            else:
                sala, pt = morte_pos[cor]
            d = dict(
                cor=cor,
                sala=sala,
                p=[round(pt[0]), round(pt[1])],
                vivo=bool(j['vivo']),
                corpo=cor in corpos,
                papel=info_j['papel'],
                time=info_j['time'],
            )
            if eh_hum:
                d['ehHumano'] = True
            if j.get('ejetado'):
                d['ejetado'] = True
            if j['vivo'] and saltos.get(t, {}).get(cor):
                d['salto'] = saltos[t][cor]
            estados.append(d)

        sab = est.get('sabotagem')
        sab_tipo = sab.get('tipo') if isinstance(sab, dict) else sab
        tiques.append(dict(
            tique=t,
            tarefas=est['tarefasFeitas'],
            total=est['totalTarefas'],
            sab=sab_tipo,
            portas=[],
            estados=estados,
        ))

    reunioes = []
    for r in p['reunioes']:
        reunioes.append(dict(
            tique=r['tique'],
            tipo=r['tipo'],
            chamador=r['chamador'],
            corpo=r.get('corpo'),
            sala=r['sala'],
            votos=r['votos'],
            expulso=r['expulso'],
            empate=r['empate'],
            eraImpostor=r.get('eraImpostor'),
            papelExpulso=r.get('papelExpulso'),
            motivos=motivos(r),
        ))

    eventos = [normalizar_evento(e) for e in ev if e['tipo'] not in FORA]
    cfg = p.get('cfg') or {}
    hum_raw = p.get('humano') or {}
    jogadores_out = [
        dict(
            cor=j['cor'],
            modelo=j['modelo'],
            papel=j['papel'],
            time=j['time'],
            ehHumano=bool(j.get('ehHumano') or j['cor'] == cor_humano),
        )
        for j in p['jogadores']
    ]
    out = dict(
        partida=n,
        humano=dict(
            cor=hum_raw.get('cor', cor_humano),
            nome=hum_raw.get('nome', cor_humano),
            papel=hum_raw.get('papel', info_jogadores[cor_humano]['papel']),
            time=hum_raw.get('time', info_jogadores[cor_humano]['time']),
        ),
        jogadores=jogadores_out,
        tiques=tiques,
        eventos=eventos,
        reunioes=reunioes,
        resultado=p['resultado'],
        cfg=dict(
            limite=tiques[-1]['tique'] if tiques else 1,
            revelarExpulso=cfg.get('revelarExpulso', True),
            nImpostores=cfg.get('nImpostores', 2),
        ),
    )
    (SAI / f'partida{n}.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(
        f'partida{n}: {len(jogadores_out)} jogadores (humano={cor_humano}), '
        f'{len(tiques)} tiques, {len(eventos)} eventos, {len(reunioes)} reunioes, cfg {out["cfg"]}'
    )


if __name__ == '__main__':
    SAI.mkdir(parents=True, exist_ok=True)
    salas = carregar_salas()
    for n in sorted(PARTIDAS):
        converter(n, salas)
