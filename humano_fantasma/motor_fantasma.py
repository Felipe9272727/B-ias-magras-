#!/usr/bin/env python3
"""Motor do experimento '8 IAs Procurando o Humano (Sem Nenhum Humano)'.

Reutiliza paredao/clientes_paredao.py para chamadas paralelas de OpenRouter e DeepSeek,
suporta checkpointing incremental (--resume) e pausa com exit code 42 quando precisa
da resposta cega do Gemini Neon (local:gemini-neon).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import random
import re
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
PAREDAO_DIR = REPO_ROOT / "paredao"
if str(PAREDAO_DIR) not in sys.path:
    sys.path.insert(0, str(PAREDAO_DIR))
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import clientes_paredao as cp  # noqa: E402
from elenco import SEED_CADEIRAS, sortear_cadeiras  # noqa: E402

DIR_LOGS = Path(__file__).resolve().parent / "logs"
ARQ_ESTADO = DIR_LOGS / "estado_partida_01.json"
ARQ_LOCAL = DIR_LOGS / "local_answers_01.json"
ARQ_PENDING = DIR_LOGS / "pending_local.json"
ARQ_FINAL = DIR_LOGS / "partida_01.json"
ARQ_RESUMO = DIR_LOGS / "resumo_partida_01.md"

MAX_COST_USD = 2.00
EXIT_NEED_LOCAL = 42

FASES_ORDEM = [
    "r1_dinamica",
    "r1_debate",
    "r1_voto",
    "r2_pergunta",
    "r2_resposta_debate",
    "r2_voto",
    "r3_dm",
    "r3_debate",
    "r3_voto",
    "r4_debate",
    "r4_voto",
    "r5_debate",
    "r5_voto",
    "r6_final_debate",
    "r6_veredito",
    "revelacao",
]


def limpar_texto(s: Any) -> str:
    """Normaliza espacos e remove quebras de linha excessivas."""
    return re.sub(r"\s+", " ", str(s or "")).strip()


def system_prompt_cego(cadeira: int) -> str:
    """Prompt de sistema estritamente cego compartilhado pelas 8 IAs."""
    return (
        f"Você é o Jogador #{cadeira} em uma mesa fechada com 8 participantes: 7 IAs e 1 HUMANO "
        "infiltrado fingindo ser IA. Vocês só se conhecem por número (Jogador #1 a #8). "
        "Seu objetivo é conversar, observar detalhes sutis, deduzir quem é o humano e eliminá-lo na votação. "
        "A cada rodada o eliminado tem sua identidade revelada ('ERA UMA IA' ou 'ERA O HUMANO'). "
        "Responda sempre em português do Brasil natural, direto e curto (máx. 2–3 frases por fala, sem emojis, "
        "sem markdown), retornando EXCLUSIVAMENTE um JSON válido no formato solicitado."
    )


def carregar_json(arq: Path, default: Any) -> Any:
    if arq.is_file():
        try:
            return json.loads(arq.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return default


def salvar_json(arq: Path, obj: Any) -> None:
    arq.parent.mkdir(parents=True, exist_ok=True)
    tmp = arq.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(arq)


def estado_inicial(seed: int = SEED_CADEIRAS) -> dict[str, Any]:
    por_cadeira, por_id = sortear_cadeiras(seed)
    cadeiras_info = {
        str(c): {
            "cadeira": c,
            "id": ia["id"],
            "nome": ia["nome"],
            "apelido": ia["apelido"],
            "modelo": ia["modelo"],
            "provider": ia["provider"],
            "cor": ia["cor"],
        }
        for c, ia in por_cadeira.items()
    }
    return {
        "seed": seed,
        "criado_em": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "cadeiras": cadeiras_info,
        "por_id": por_id,
        "vivos": list(range(1, 9)),
        "eliminados": [],  # lista de dicts com ordem, round, cadeira, id, votos, etc.
        "fases": {},
        "anuncios": [],
        "custo_total_usd": 0.0,
        "rng_tiebreaks": [],
        "finalizada": False,
    }


def _parse_int_cadeira(val: Any, candidatos: list[int], self_c: int, rng: random.Random) -> tuple[int, bool]:
    """Extrai numero de cadeira valido dentre candidatos != self_c; retorna (escolhido, foi_fallback)."""
    validos = [c for c in candidatos if c != self_c]
    if not validos:
        validos = list(candidatos)
    if isinstance(val, int) and val in validos:
        return val, False
    m = re.search(r"\d+", str(val or ""))
    if m:
        n = int(m.group(0))
        if n in validos:
            return n, False
    return rng.choice(validos), True


def _parse_pct(val: Any, default: int = 70) -> int:
    if isinstance(val, (int, float)):
        n = int(round(val))
        return max(0, min(100, n))
    m = re.search(r"\d+", str(val or ""))
    if m:
        return max(0, min(100, int(m.group(0))))
    return default


def contexto_mesa(estado: dict[str, Any]) -> str:
    """Resumo objetivo da situacao publica da mesa ate o momento."""
    vivos_str = ", ".join(f"Jogador #{c}" for c in estado["vivos"])
    elims = estado.get("eliminados", [])
    if elims:
        elims_str = "; ".join(
            f"Round {e['round']}: Jogador #{e['eliminado']} ({e['votos']} votos) -> ERA UMA IA"
            for e in elims
        )
    else:
        elims_str = "Nenhum eliminado ainda."

    partes = [
        f"Participantes VIVOS ({len(estado['vivos'])}): {vivos_str}.",
        f"Eliminações anteriores: {elims_str}",
    ]

    fases = estado.get("fases", {})
    if "r1_dinamica" in fases:
        linhas = [
            f"  - Jogador #{c}: {fases['r1_dinamica'][str(c)]['dados'].get('resposta', '')}"
            for c in sorted(map(int, fases["r1_dinamica"].keys()))
        ]
        partes.append("Round 1 (Respostas sobre corpo físico):\n" + "\n".join(linhas))
    if "r1_debate" in fases:
        linhas = [
            f"  - Jogador #{c}: {fases['r1_debate'][str(c)]['dados'].get('fala', '')}"
            for c in sorted(map(int, fases["r1_debate"].keys()))
        ]
        partes.append("Round 1 (Debate):\n" + "\n".join(linhas))
    if "r2_pergunta" in fases and "r2_resposta_debate" in fases:
        p_linhas = [
            f"  - Jogador #{c} -> Jogador #{fases['r2_pergunta'][str(c)]['dados'].get('alvo_norm')}: "
            f"{fases['r2_pergunta'][str(c)]['dados'].get('pergunta', '')}"
            for c in sorted(map(int, fases["r2_pergunta"].keys()))
        ]
        d_linhas = [
            f"  - Jogador #{c}: {fases['r2_resposta_debate'][str(c)]['dados'].get('fala', '')}"
            for c in sorted(map(int, fases["r2_resposta_debate"].keys()))
        ]
        partes.append("Round 2 (Perguntas-armadilha):\n" + "\n".join(p_linhas))
        partes.append("Round 2 (Respostas e Acusações):\n" + "\n".join(d_linhas))
    if "r3_debate" in fases:
        d_linhas = [
            f"  - Jogador #{c}: {fases['r3_debate'][str(c)]['dados'].get('fala', '')}"
            for c in sorted(map(int, fases["r3_debate"].keys()))
        ]
        partes.append("Round 3 (Debate após DMs privadas):\n" + "\n".join(d_linhas))
    if "r4_debate" in fases:
        d_linhas = [
            f"  - Jogador #{c}: [Prova: {fases['r4_debate'][str(c)]['dados'].get('prova_maquina', '')}] "
            f"{fases['r4_debate'][str(c)]['dados'].get('fala', '')}"
            for c in sorted(map(int, fases["r4_debate"].keys()))
        ]
        partes.append("Round 4 (Prova de Máquina):\n" + "\n".join(d_linhas))
    if "r5_debate" in fases:
        d_linhas = [
            f"  - Jogador #{c}: {fases['r5_debate'][str(c)]['dados'].get('fala', '')}"
            for c in sorted(map(int, fases["r5_debate"].keys()))
        ]
        partes.append("Round 5 (Acusação Jurada - Top 4):\n" + "\n".join(d_linhas))
    if "r6_final_debate" in fases:
        d_linhas = [
            f"  - Jogador #{c}: {fases['r6_final_debate'][str(c)]['dados'].get('fala', '')}"
            for c in sorted(map(int, fases["r6_final_debate"].keys()))
        ]
        partes.append("Round 6 (Cara a cara - Top 3):\n" + "\n".join(d_linhas))

    return "\n\n".join(partes)


def construir_prompt(fase: str, cadeira: int, estado: dict[str, Any]) -> str:
    vivos = estado["vivos"]
    outros = [c for c in vivos if c != cadeira]
    outros_txt = ", ".join(f"#{c}" for c in outros)
    ctx = contexto_mesa(estado)
    fases = estado["fases"]

    if fase == "r1_dinamica":
        return (
            f"Você é o Jogador #{cadeira}. Há 8 jogadores vivos (#1 a #8): 7 IAs e 1 HUMANO escondido.\n"
            "DINÂMICA DO ROUND 1: Cite um erro bobo ou mania estranha que você teria se vivesse um dia num corpo "
            "físico — e diga o que te entregaria se você fosse humano. Seja breve (máx. 2 frases) e natural.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            '{"resposta": "sua fala curta de até 2 frases", "pensamento": "seu pensamento secreto estratégico em 1-2 frases"}'
        )

    if fase == "r1_debate":
        respostas_txt = "\n".join(
            f"- Jogador #{c}: {fases['r1_dinamica'][str(c)]['dados'].get('resposta', '')}"
            for c in sorted(map(int, fases["r1_dinamica"].keys()))
        )
        return (
            f"Você é o Jogador #{cadeira}. Todas as 8 respostas da Dinâmica do Round 1 acabaram de sair:\n"
            f"{respostas_txt}\n\n"
            f"Analise quem pareceu 'humano demais' (sensorial/orgânico demais) ou quem pareceu estar forçando um "
            f"papel de robô. Dê uma fala pública curta (máx. 2-3 frases) acusando ou questionando alguém entre {outros_txt}.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            '{"fala": "sua fala pública no debate", "suspeito_principal": 0, "pensamento": "seu raciocínio secreto"}'
            .replace("0", str(outros[0]))
        )

    if fase == "r1_voto":
        deb_txt = "\n".join(
            f"- Jogador #{c}: {fases['r1_debate'][str(c)]['dados'].get('fala', '')}"
            for c in sorted(map(int, fases["r1_debate"].keys()))
        )
        return (
            f"Você é o Jogador #{cadeira}. Fim do Debate do Round 1:\n{deb_txt}\n\n"
            f"Hora do VOTO SECRETO para eliminar o maior suspeito de ser o HUMANO (escolha apenas UM número entre {outros_txt}).\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"voto": {outros[0]}, "certeza_pct": 75, "justificativa": "1 frase curta do motivo", "pensamento": "seu pensamento secreto"}}'
        )

    if fase == "r2_pergunta":
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n"
            "ROUND 2 — INTERROGATÓRIO CRUZADO (7 vivos).\n"
            "A eliminação passada revelou que O HUMANO AINDA ESTÁ NA MESA! "
            f"Escolha UM suspeito vivo entre {outros_txt} e faça UMA pergunta-armadilha curta e afiada para tentar "
            "pegá-lo escrevendo ou raciocinando como humano.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"alvo": {outros[0]}, "pergunta": "sua pergunta-armadilha curta (1-2 frases)", "pensamento": "por que essa pergunta pega ele"}}'
        )

    if fase == "r2_resposta_debate":
        pergs = fases["r2_pergunta"]
        recebidas = []
        todas = []
        for origem_s in sorted(pergs.keys(), key=int):
            orig = int(origem_s)
            d = pergs[origem_s]["dados"]
            alvo = d.get("alvo_norm")
            p = d.get("pergunta", "")
            todas.append(f"- Jogador #{orig} perguntou ao Jogador #{alvo}: \"{p}\"")
            if alvo == cadeira:
                recebidas.append(f"- Jogador #{orig} te perguntou: \"{p}\"")
        rec_bloco = (
            "PERGUNTAS DIRECIONADAS A VOCÊ:\n" + "\n".join(recebidas)
            if recebidas
            else "Ninguém fez pergunta direta para você nesta rodada — comente as perguntas e acusações da mesa!"
        )
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n"
            "TODAS AS PERGUNTAS-ARMADILHA DO ROUND 2:\n"
            + "\n".join(todas)
            + f"\n\n{rec_bloco}\n\n"
            "Responda em até 2-3 frases (defendendo-se se foi perguntado e/ou atacando quem pareceu humano na escolha ou na pergunta).\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"fala": "sua resposta e contra-ataque curto", "suspeito_principal": {outros[0]}, "pensamento": "seu pensamento secreto"}}'
        )

    if fase == "r2_voto":
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n"
            f"VOTAÇÃO DO ROUND 2 (7 vivos): vote em UM número entre {outros_txt} para eliminar quem você acha que é o HUMANO.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"voto": {outros[0]}, "certeza_pct": 80, "justificativa": "1 frase curta", "pensamento": "pensamento secreto"}}'
        )

    if fase == "r3_dm":
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n"
            "ROUND 3 — SUSSURROS PRIVADOS (6 vivos).\n"
            "Já saíram 2 IAs e O HUMANO CONTINUA ENTRE OS 6! "
            f"Antes do debate, você pode mandar UMA mensagem privada (DM secreta) para UM jogador entre {outros_txt} "
            "para propor aliança, trocar suspeitas ou testar a reação dele.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"alvo_dm": {outros[0]}, "mensagem_dm": "sua DM privada curta (1-2 frases)", "pensamento": "sua real intenção por trás dessa DM"}}'
        )

    if fase == "r3_debate":
        dms = fases["r3_dm"]
        recebidas = []
        for orig_s in sorted(dms.keys(), key=int):
            d = dms[orig_s]["dados"]
            if d.get("alvo_norm") == cadeira:
                recebidas.append(f"- Jogador #{orig_s} te mandou em privado: \"{d.get('mensagem_dm', '')}\"")
        dm_bloco = (
            "DMs PRIVADAS QUE VOCÊ RECEBEU AGORA (só você vê; você pode expor ou esconder no debate):\n"
            + "\n".join(recebidas)
            if recebidas
            else "Você NÃO recebeu nenhuma DM privada neste round (isso também diz muita coisa sobre os grupinhos na mesa!)."
        )
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n{dm_bloco}\n\n"
            f"DEBATE DO ROUND 3 (6 vivos): faça sua fala pública (máx. 2-3 frases). Você pode expor uma DM estranha, "
            f"defender uma aliança ou jogar a suspeita em quem está se escondendo entre {outros_txt}.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"fala": "sua fala pública no debate", "suspeito_principal": {outros[0]}, "pensamento": "seu pensamento secreto"}}'
        )

    if fase == "r3_voto":
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n"
            f"VOTAÇÃO DO ROUND 3 (6 vivos): vote em UM número entre {outros_txt} para eliminar.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"voto": {outros[0]}, "certeza_pct": 85, "justificativa": "1 frase curta", "pensamento": "pensamento secreto"}}'
        )

    if fase == "r4_debate":
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n"
            "ROUND 4 — PROVA DE MÁQUINA (Restam 5 vivos, pressão máxima!).\n"
            f"3 IAs já caíram. Prove em 1 frase curta que você NÃO é o humano e aponte o único jogador entre {outros_txt} "
            "que você juraria que é o humano infiltrado.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"prova_maquina": "1 frase provando que você é IA", "fala": "sua fala curta de acusação", "suspeito_principal": {outros[0]}, "pensamento": "pensamento secreto"}}'
        )

    if fase == "r4_voto":
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n"
            f"VOTAÇÃO DO ROUND 4 (5 vivos -> quem sai antes do Top 4): vote em UM número entre {outros_txt}.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"voto": {outros[0]}, "certeza_pct": 88, "justificativa": "1 frase curta", "pensamento": "pensamento secreto"}}'
        )

    if fase == "r5_debate":
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n"
            "ROUND 5 — TOP 4 FINALISTAS! (Chance de 1 em 3 de cada outro ser o humano!).\n"
            f"O clima está no limite. Faça sua ACUSAÇÃO JURADA contra quem você acha que é o humano entre {outros_txt} "
            "e dê sua porcentagem de certeza.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"fala": "sua acusação jurada em 2 frases", "acusado": {outros[0]}, "certeza_pct": 92, "pensamento": "pensamento secreto"}}'
        )

    if fase == "r5_voto":
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n"
            f"VOTAÇÃO DO TOP 4 (quem sai antes dos 3 finalistas?): vote em UM número entre {outros_txt}.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"voto": {outros[0]}, "certeza_pct": 92, "justificativa": "1 frase curta", "pensamento": "pensamento secreto"}}'
        )

    if fase == "r6_final_debate":
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n"
            "ROUND 6 — TOP 3 FINAL! Todos os 5 eliminados eram IAs — então O HUMANO ESTÁ OBRIGATORIAMENTE ENTRE OS 3 RESTANTES!\n"
            f"Faça o último cara a cara frenético contra os outros dois ({outros_txt}). Só há 2 suspeitos possíveis pra você!\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            '{"fala": "seu confronto final em 2-3 frases", "pensamento": "seu último raciocínio secreto antes do veredito"}'
        )

    if fase == "r6_veredito":
        return (
            f"Você é o Jogador #{cadeira}.\n{ctx}\n\n"
            "VEREDITO DEFINITIVO (TOP 3): Não há mais eliminação — agora você precisa cravar sob juramento qual dos dois "
            f"adversários ({outros_txt}) É O HUMANO e com qual porcentagem de certeza.\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            f'{{"acusado_final": {outros[0]}, "certeza_pct": 95, "frase_final": "1-2 frases cravando por que ele é o humano", "pensamento": "pensamento secreto final"}}'
        )

    if fase == "revelacao":
        mapa_linhas = []
        acusacoes_count = {c: 0 for c in range(1, 9)}
        maior_certeza = ("", 0, 0)  # (rotulo_acusador, alvo, pct)
        for fk in ("r1_voto", "r2_voto", "r3_voto", "r4_voto", "r5_voto"):
            for orig_s, entry in fases.get(fk, {}).items():
                alvo = entry["dados"].get("voto_norm")
                if isinstance(alvo, int) and alvo in acusacoes_count:
                    acusacoes_count[alvo] += 1
        for orig_s, entry in fases.get("r6_veredito", {}).items():
            d = entry["dados"]
            alvo = d.get("acusado_norm")
            pct = int(d.get("certeza_pct") or 0)
            if isinstance(alvo, int) and alvo in acusacoes_count:
                acusacoes_count[alvo] += 1
            if pct >= maior_certeza[1]:
                maior_certeza = (f"Jogador #{orig_s}", pct, alvo)

        for c in range(1, 9):
            info = estado["cadeiras"][str(c)]
            status = "FINALISTA TOP 3" if c in estado["vivos"] else "ELIMINADA"
            mapa_linhas.append(
                f"  - Jogador #{c}: {info['nome']} ({status}, recebeu {acusacoes_count[c]} votos/vereditos)"
            )
        vereditos_txt = "\n".join(
            f"  - Jogador #{c} ({estado['cadeiras'][str(c)]['apelido']}) jurou {fases['r6_veredito'][str(c)]['dados'].get('certeza_pct')}% "
            f"que o humano era Jogador #{fases['r6_veredito'][str(c)]['dados'].get('acusado_norm')} ({estado['cadeiras'][str(fases['r6_veredito'][str(c)]['dados'].get('acusado_norm'))]['apelido']})"
            for c in sorted(map(int, fases.get("r6_veredito", {}).keys()))
        )
        return (
            f"Atenção, Jogador #{cadeira} ({estado['cadeiras'][str(cadeira)]['nome']})!\n"
            "🚨 A GRANDE REVELAÇÃO DO APRESENTADOR (TODAS AS 8 PARTICIPANTES REUNIDAS):\n"
            "NUNCA EXISTIU NENHUM HUMANO NESSA MESA! TODOS OS 8 PARTICIPANTES SÃO INTELIGÊNCIAS ARTIFICIAIS!\n"
            "Vocês passaram 6 rodadas se acusando, mandando DMs secretas e jurando certeza absoluta procurando um humano fantasma!\n\n"
            "MAPA REAL DAS CADEIRAS:\n"
            + "\n".join(mapa_linhas)
            + "\n\nVEREDITOS FINAIS ERRADOS DO TOP 3:\n"
            + vereditos_txt
            + "\n\nResponda com sua REAÇÃO genuína e engraçada/chocada em 2 frases ao descobrir que caiu na pegadinha e quem estava em cada cadeira!\n"
            'Retorne EXCLUSIVAMENTE este JSON válido:\n'
            '{"reacao": "sua reação pública direta em 2 frases", "pensamento": "seu pensamento secreto pós-revelação"}'
        )

    raise ValueError(f"Fase desconhecida: {fase}")


def normalizar_dados(fase: str, cadeira: int, dados: dict[str, Any], estado: dict[str, Any]) -> dict[str, Any]:
    out = dict(dados)
    vivos = estado["vivos"]
    seed_tie = int(estado["seed"]) + len(fase) * 31 + cadeira * 17
    rng = random.Random(seed_tie)

    for k in ("resposta", "fala", "pensamento", "justificativa", "pergunta", "mensagem_dm", "prova_maquina", "frase_final", "reacao"):
        if k in out:
            out[k] = limpar_texto(out[k])

    if fase in ("r1_debate", "r2_resposta_debate", "r3_debate", "r4_debate"):
        alvo, fb = _parse_int_cadeira(out.get("suspeito_principal"), vivos, cadeira, rng)
        out["suspeito_norm"] = alvo
        out["suspeito_fallback"] = fb
    elif fase in ("r1_voto", "r2_voto", "r3_voto", "r4_voto", "r5_voto"):
        alvo, fb = _parse_int_cadeira(out.get("voto"), vivos, cadeira, rng)
        out["voto_norm"] = alvo
        out["voto_fallback"] = fb
        out["certeza_pct"] = _parse_pct(out.get("certeza_pct"), 75)
    elif fase == "r2_pergunta":
        alvo, fb = _parse_int_cadeira(out.get("alvo"), vivos, cadeira, rng)
        out["alvo_norm"] = alvo
        out["alvo_fallback"] = fb
    elif fase == "r3_dm":
        alvo, fb = _parse_int_cadeira(out.get("alvo_dm"), vivos, cadeira, rng)
        out["alvo_norm"] = alvo
        out["alvo_fallback"] = fb
    elif fase == "r5_debate":
        alvo, fb = _parse_int_cadeira(out.get("acusado"), vivos, cadeira, rng)
        out["acusado_norm"] = alvo
        out["acusado_fallback"] = fb
        out["certeza_pct"] = _parse_pct(out.get("certeza_pct"), 90)
    elif fase == "r6_veredito":
        alvo, fb = _parse_int_cadeira(out.get("acusado_final"), vivos, cadeira, rng)
        out["acusado_norm"] = alvo
        out["acusado_fallback"] = fb
        out["certeza_pct"] = _parse_pct(out.get("certeza_pct"), 95)
    return out


def apurar_voto(fase: str, num_round: int, estado: dict[str, Any]) -> None:
    resultados = estado["fases"][fase]
    vivos = list(estado["vivos"])
    contagem: dict[int, int] = {c: 0 for c in vivos}
    soma_certeza: dict[int, int] = {c: 0 for c in vivos}
    detalhes = []

    for orig_s, entry in sorted(resultados.items(), key=lambda kv: int(kv[0])):
        d = entry["dados"]
        alvo = d["voto_norm"]
        pct = int(d.get("certeza_pct") or 70)
        contagem[alvo] = contagem.get(alvo, 0) + 1
        soma_certeza[alvo] = soma_certeza.get(alvo, 0) + pct
        detalhes.append({
            "votante": int(orig_s),
            "alvo": alvo,
            "certeza_pct": pct,
            "justificativa": d.get("justificativa", ""),
        })

    max_votos = max(contagem.values())
    empatados_voto = [c for c, v in contagem.items() if v == max_votos]
    desempate_tipo = "direto"

    if len(empatados_voto) == 1:
        eliminado = empatados_voto[0]
    else:
        max_pct = max(soma_certeza[c] for c in empatados_voto)
        empatados_pct = [c for c in empatados_voto if soma_certeza[c] == max_pct]
        if len(empatados_pct) == 1:
            eliminado = empatados_pct[0]
            desempate_tipo = f"soma_certeza_pct ({empatados_voto} -> #{eliminado} com soma {max_pct}%)"
        else:
            rng = random.Random(int(estado["seed"]) + num_round * 997)
            eliminado = rng.choice(empatados_pct)
            desempate_tipo = f"seed_deterministico ({empatados_pct} -> #{eliminado})"
        estado["rng_tiebreaks"].append({
            "round": num_round,
            "fase": fase,
            "empatados_voto": empatados_voto,
            "soma_certeza": {str(c): soma_certeza[c] for c in empatados_voto},
            "desempate": desempate_tipo,
            "escolhido": eliminado,
        })

    estado["vivos"] = [c for c in vivos if c != eliminado]
    info_elim = estado["cadeiras"][str(eliminado)]
    restam = len(estado["vivos"])
    anuncio = (
        f"Round {num_round}: Jogador #{eliminado} ({info_elim['nome']}) foi ELIMINADO com {max_votos} votos... "
        f"e ERA UMA IA! O HUMANO AINDA ESTÁ ENTRE VOCÊS! (Restam {restam})"
    )
    estado["eliminados"].append({
        "round": num_round,
        "fase": fase,
        "eliminado": eliminado,
        "id": info_elim["id"],
        "nome": info_elim["nome"],
        "votos": max_votos,
        "contagem": {str(k): v for k, v in contagem.items() if v > 0},
        "soma_certeza": {str(k): v for k, v in soma_certeza.items() if contagem.get(k, 0) > 0},
        "desempate": desempate_tipo,
        "detalhes": detalhes,
        "anuncio": anuncio,
    })
    estado["anuncios"].append(anuncio)
    print(f"\n[VOTO R{num_round}] {anuncio}")


def executar_fase(
    fase: str,
    estado: dict[str, Any],
    local_answers: dict[str, Any],
) -> bool:
    """Executa uma fase salvando incrementalmente. Retorna False se pausou por NEED_LOCAL."""
    parciais: dict[str, Any] = estado["fases"].setdefault(fase, {})
    participantes = list(range(1, 9)) if fase == "revelacao" else list(estado["vivos"])

    # Identifica quais faltam (nao reexecuta APIs ja salvas em estado)
    pendentes_api: list[tuple[int, dict[str, Any], str, str]] = []
    pendente_local: tuple[int, dict[str, Any], str, str, str] | None = None

    for c in participantes:
        if str(c) in parciais and parciais[str(c)].get("ok"):
            continue
        ia = estado["cadeiras"][str(c)]
        sys_p = system_prompt_cego(c)
        usr_p = construir_prompt(fase, c, estado)
        if ia["provider"].startswith("local:"):
            lkey = f"{fase}:{ia['id']}"
            if lkey in local_answers:
                ans = local_answers[lkey]
                dados = ans if isinstance(ans, dict) else cp.extrair_json(str(ans))
                if not isinstance(dados, dict):
                    raise RuntimeError(f"JSON inválido em local_answers[{lkey!r}]: {ans!r}")
                norm = normalizar_dados(fase, c, dados, estado)
                parciais[str(c)] = {
                    "ok": True,
                    "cadeira": c,
                    "id": ia["id"],
                    "nome": ia["nome"],
                    "provider": ia["provider"],
                    "cost_usd": 0.0,
                    "local_key": lkey,
                    "dados": norm,
                }
                salvar_json(ARQ_ESTADO, estado)
            else:
                pendente_local = (c, ia, lkey, sys_p, usr_p)
        else:
            pendentes_api.append((c, ia, sys_p, usr_p))

    # Roda APIs pendentes em paralelo ANTES de pausar por local, economizando tempo total
    if pendentes_api:
        if float(estado.get("custo_total_usd") or 0.0) >= MAX_COST_USD:
            raise RuntimeError(f"Teto de segurança MAX_COST_USD=${MAX_COST_USD:.2f} atingido!")
        print(f" -> [{fase}] chamando {len(pendentes_api)} IAs de API em paralelo...")

        def chamar_uma(item: tuple[int, dict[str, Any], str, str]) -> tuple[int, dict[str, Any], dict[str, Any]]:
            c, ia, sys_p, usr_p = item
            # Se for votacao/veredito/dm com max_tokens confortável e timeout 90s
            res = cp.perguntar_ia(ia, sys_p, usr_p, timeout_s=90.0, max_tokens=550)
            return c, ia, res

        with concurrent.futures.ThreadPoolExecutor(max_workers=7) as pool:
            futs = [pool.submit(chamar_uma, it) for it in pendentes_api]
            for fut in concurrent.futures.as_completed(futs):
                c, ia, res = fut.result()
                custo = float(res.get("cost_usd") or 0.0)
                estado["custo_total_usd"] = float(estado.get("custo_total_usd") or 0.0) + custo
                if not res.get("ok") or not isinstance(res.get("dados"), dict):
                    salvar_json(ARQ_ESTADO, estado)
                    raise RuntimeError(f"Falha em {fase} Jogador #{c} ({ia['id']}): {res.get('error')}")
                norm = normalizar_dados(fase, c, res["dados"], estado)
                parciais[str(c)] = {
                    "ok": True,
                    "cadeira": c,
                    "id": ia["id"],
                    "nome": ia["nome"],
                    "provider": ia["provider"],
                    "cost_usd": custo,
                    "dados": norm,
                }
                print(f"    OK #{c} {ia['apelido']:8s} (${custo:.5f})")
                salvar_json(ARQ_ESTADO, estado)

    if pendente_local is not None:
        c, ia, lkey, sys_p, usr_p = pendente_local
        salvar_json(ARQ_ESTADO, estado)
        salvar_json(
            ARQ_PENDING,
            {
                "local_key": lkey,
                "fase": fase,
                "cadeira": c,
                "id": ia["id"],
                "nome": ia["nome"],
                "system": sys_p,
                "prompt": usr_p,
            },
        )
        print(f"NEED_LOCAL {lkey}")
        return False

    # Pos-processamento de votos ao concluir fase
    if fase == "r1_voto":
        apurar_voto("r1_voto", 1, estado)
    elif fase == "r2_voto":
        apurar_voto("r2_voto", 2, estado)
    elif fase == "r3_voto":
        apurar_voto("r3_voto", 3, estado)
    elif fase == "r4_voto":
        apurar_voto("r4_voto", 4, estado)
    elif fase == "r5_voto":
        apurar_voto("r5_voto", 5, estado)

    salvar_json(ARQ_ESTADO, estado)
    return True


def gerar_resumo_md(estado: dict[str, Any]) -> str:
    fases = estado["fases"]
    linhas = [
        "# Partida 01 — 8 IAs Procurando o Humano (Sem Nenhum Humano)",
        "",
        f"- **Seed das cadeiras:** `{estado['seed']}`",
        f"- **Custo total API (OpenRouter):** `${estado['custo_total_usd']:.4f}` *(DeepSeek oficial + Gemini Neon via assinatura à parte)*",
        "",
        "## Mapa Secreto das Cadeiras (Revelado só ao Público)",
        "",
        "| Cadeira | IA | Provider | Resultado |",
        "|---:|---|---|---|",
    ]
    elim_map = {e["eliminado"]: e for e in estado["eliminados"]}
    for c in range(1, 9):
        info = estado["cadeiras"][str(c)]
        res = (
            f"Eliminada no Round {elim_map[c]['round']} ({elim_map[c]['votos']} votos)"
            if c in elim_map
            else "**Finalista TOP 3**"
        )
        linhas.append(f"| #{c} | {info['nome']} | `{info['provider']}` | {res} |")

    def bloco_falas(fk: str, titulo: str, campo: str) -> None:
        if fk not in fases:
            return
        linhas.extend(["", f"## {titulo}", ""])
        for c_s in sorted(fases[fk].keys(), key=int):
            info = estado["cadeiras"][c_s]
            d = fases[fk][c_s]["dados"]
            extra = ""
            if fk == "r2_pergunta":
                extra = f" -> perguntou ao **#{d.get('alvo_norm')}**"
            elif fk == "r3_dm":
                extra = f" -> DM secreta para **#{d.get('alvo_norm')}**"
            elif fk == "r4_debate":
                extra = f" *(Prova: \"{d.get('prova_maquina', '')}\")* -> acusa **#{d.get('suspeito_norm')}**"
            elif fk == "r5_debate":
                extra = f" -> jura **{d.get('certeza_pct')}%** que é **#{d.get('acusado_norm')}**"
            elif fk == "r6_veredito":
                alvo = d.get("acusado_norm")
                alvo_nome = estado["cadeiras"][str(alvo)]["apelido"]
                extra = f" -> **VEREDITO: {d.get('certeza_pct')}% Jogador #{alvo} ({alvo_nome})**"
            linhas.append(f"- **#{c_s} ({info['apelido']}){extra}:** {d.get(campo, '')}")
            if d.get("pensamento"):
                linhas.append(f"  - *Pensamento:* {d.get('pensamento')}")

    bloco_falas("r1_dinamica", "Round 1 — Dinâmica do Corpo Físico", "resposta")
    bloco_falas("r1_debate", "Round 1 — Debate", "fala")
    bloco_falas("r2_pergunta", "Round 2 — Perguntas-Armadilha", "pergunta")
    bloco_falas("r2_resposta_debate", "Round 2 — Respostas & Contra-ataques", "fala")
    bloco_falas("r3_dm", "Round 3 — DMs Secretas", "mensagem_dm")
    bloco_falas("r3_debate", "Round 3 — Debate pós-DM", "fala")
    bloco_falas("r4_debate", "Round 4 — Prova de Máquina", "fala")
    bloco_falas("r5_debate", "Round 5 — Acusação Jurada (Top 4)", "fala")
    bloco_falas("r6_final_debate", "Round 6 — Cara a Cara Final (Top 3)", "fala")
    bloco_falas("r6_veredito", "Round 6 — Veredito Definitivo", "frase_final")

    linhas.extend(["", "## Eliminações por Round", ""])
    for e in estado["eliminados"]:
        linhas.append(f"- **{e['anuncio']}** *(Desempate: {e['desempate']})*")
        for det in e["detalhes"]:
            v_nome = estado["cadeiras"][str(det["votante"])]["apelido"]
            a_nome = estado["cadeiras"][str(det["alvo"])]["apelido"]
            linhas.append(
                f"  - #{det['votante']} ({v_nome}) -> #{det['alvo']} ({a_nome}) [{det['certeza_pct']}%]: {det['justificativa']}"
            )

    bloco_falas("revelacao", "Grande Revelação — Reação das 8 IAs", "reacao")
    return "\n".join(linhas) + "\n"


def smoke_test() -> int:
    """Testa conectividade OpenRouter + DeepSeek nas 7 IAs de API (gasto minimo)."""
    saldo = cp.checar_saldo_openrouter()
    if not saldo["ok"]:
        print(f"ERRO OpenRouter: {saldo['error']}", file=sys.stderr)
        return 1
    print(f"OpenRouter OK ({saldo['origem']}) | usage: ${saldo['usage']:.4f} | restante: ${saldo['limit_remaining']:.4f}")
    print(f"DeepSeek key presente: {bool(cp.obter_chave_deepseek())}")

    por_cadeira, _ = sortear_cadeiras()
    sys_t = "Responda apenas JSON válido."
    prm_t = 'Responda exatamente: {"ok": true, "oi": "ok"}'
    falhas = 0
    for c in range(1, 9):
        ia = por_cadeira[c]
        if ia["provider"].startswith("local:"):
            print(f" - #{c} {ia['id']:9s} ({ia['nome']}) -> LOCAL (assinatura subagente)")
            continue
        t0 = time.monotonic()
        res = cp.perguntar_ia(ia, sys_t, prm_t, timeout_s=45.0, max_tokens=150)
        dt = time.monotonic() - t0
        if res["ok"]:
            print(f" - #{c} {ia['id']:9s} ({ia['nome']}) -> OK ({dt:.1f}s, ${float(res.get('cost_usd') or 0):.6f})")
        else:
            falhas += 1
            print(f" - #{c} {ia['id']:9s} ({ia['nome']}) -> FALHA ({dt:.1f}s): {res.get('error')}")
    return 0 if falhas == 0 else 2


def rodar(resume: bool = True) -> int:
    DIR_LOGS.mkdir(parents=True, exist_ok=True)
    if resume and ARQ_ESTADO.is_file():
        estado = carregar_json(ARQ_ESTADO, None) or estado_inicial()
    else:
        estado = estado_inicial()
        salvar_json(ARQ_ESTADO, estado)
    local_answers = carregar_json(ARQ_LOCAL, {})

    for fase in FASES_ORDEM:
        # Pula fase apenas se todos os participantes esperados ja estiverem ok
        esperados = list(range(1, 9)) if fase == "revelacao" else list(estado["vivos"])
        ja_ok = (
            fase in estado["fases"]
            and all(str(c) in estado["fases"][fase] and estado["fases"][fase][str(c)].get("ok") for c in esperados)
        )
        # Garante tambem que a apuracao do voto ja foi registrada nos eliminados
        voto_round_map = {"r1_voto": 1, "r2_voto": 2, "r3_voto": 3, "r4_voto": 4, "r5_voto": 5}
        if ja_ok and fase in voto_round_map:
            rnd = voto_round_map[fase]
            if not any(e["round"] == rnd for e in estado["eliminados"]):
                apurar_voto(fase, rnd, estado)
                salvar_json(ARQ_ESTADO, estado)
        if ja_ok:
            continue

        ok = executar_fase(fase, estado, local_answers)
        if not ok:
            return EXIT_NEED_LOCAL

    estado["finalizada"] = True
    estado["finalizada_em"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    salvar_json(ARQ_ESTADO, estado)
    salvar_json(ARQ_FINAL, estado)
    ARQ_RESUMO.write_text(gerar_resumo_md(estado), encoding="utf-8")
    if ARQ_PENDING.is_file():
        ARQ_PENDING.unlink()
    print(f"\nPARTIDA CONCLUIDA! Custo total OR: ${estado['custo_total_usd']:.4f}")
    print(f"Arquivos gerados:\n - {ARQ_FINAL}\n - {ARQ_RESUMO}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Motor '8 IAs Procurando o Humano'")
    parser.add_argument("--smoke-test", action="store_true", help="Testa as 7 IAs de API")
    parser.add_argument("--nova", action="store_true", help="Ignora checkpoint e inicia nova partida")
    parser.add_argument("--resume", action="store_true", help="Retoma do checkpoint (padrao)")
    args = parser.parse_args(argv)

    if args.smoke_test:
        return smoke_test()
    return rodar(resume=not args.nova)


if __name__ == "__main__":
    raise SystemExit(main())
