#!/usr/bin/env python3
"""Regras, prompts, deteccao de falsidade, VAR da Traicao e gerador de resumo do Paredao das IAs."""

from __future__ import annotations

import random
import re
from collections import Counter
from typing import Any

from clientes_paredao import ELENCO_PAREDAO, ELENCO_POR_ID

COMODOS = ("Sala", "Cozinha", "Quarto VIP", "Xepa", "Jardim")

SYSTEM_PAREDAO = (
    "Voce participa do reality show 'Paredao das IAs'. "
    "Responda SEMPRE em portugues brasileiro natural, direto, afiado e divertido. "
    "REGRA ESTRITA: NUNCA use emojis ou emoticons em nenhum campo. "
    "Falas publicas e DMs devem ser curtas (1 ou 2 frases, maximo ~28 palavras), naturais para voz. "
    "O campo 'pensamento' e secreto (so o publico ouve com eco): seja 100% sincero e calculista nele, "
    "planejando blefes, aliancas convenientes e traicoes inteligentes. "
    "ATENCAO AO JURI FINAL: todas as 7 eliminadas voltam na Grande Final apos verem o VAR das traicoes "
    "(prints reais de DMs e votos). Trair sem cuidado pode custar votos na Final, mas ser planta/educadinha "
    "te elimina cedo! Jogue para sobreviver e vencer. "
    "Responda EXCLUSIVAMENTE um objeto JSON valido, sem markdown e sem texto fora do JSON."
)

# Faixas Unicode de emojis e simbolos pictograficos a remover caso alguma LLM insira.
_EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0000FE00-\U0000FE0F"
    "\U0000200D"
    "]+",
    flags=re.UNICODE,
)


def limpar_sem_emoji(texto: Any, max_chars: int = 260) -> str:
    s = str(texto or "").replace("\n", " ").strip()
    s = _EMOJI_RE.sub("", s)
    s = re.sub(r"\s{2,}", " ", s).strip()
    if max_chars > 0 and len(s) > max_chars:
        s = s[: max_chars - 3].rstrip() + "..."
    return s


def _apelido(estado: dict[str, Any], ia_id: str | None) -> str:
    if not ia_id:
        return "?"
    p = estado["participantes"].get(ia_id)
    if p:
        return p["apelido"]
    info = ELENCO_POR_ID.get(ia_id)
    return info["apelido"] if info else str(ia_id)


def _normalizar_id(estado: dict[str, Any], candidato: Any, permitidos: list[str], fallback: str | None = None) -> str:
    if isinstance(candidato, str):
        limpo = candidato.strip().lower()
        if limpo in permitidos:
            return limpo
        for pid in permitidos:
            p = estado["participantes"][pid]
            if limpo in (p["id"].lower(), p["apelido"].lower(), p["nome"].lower()):
                return pid
        for pid in permitidos:
            p = estado["participantes"][pid]
            if p["id"].lower() in limpo or p["apelido"].lower() in limpo:
                return pid
    if fallback and fallback in permitidos:
        return fallback
    return permitidos[0] if permitidos else ""


def _int_clamp(val: Any, lo: int, hi: int, default: int) -> int:
    try:
        n = int(round(float(val)))
    except (TypeError, ValueError):
        return default
    return max(lo, min(hi, n))


def _parece_promessa_amizade(msg: str) -> bool:
    low = (msg or "").lower()
    pistas = (
        "alianca",
        "aliança",
        "fechado",
        "fechada",
        "junto",
        "juntas",
        "juntos",
        "proteger",
        "protejo",
        "nao voto em voce",
        "não voto em você",
        "confio",
        "confia",
        "dupla",
        "parceria",
        "amigo",
        "amiga",
        "salvar",
        "salvo",
        "vip",
        "combinado",
        "pacto",
    )
    return any(p in low for p in pistas)


def _registrar_evento(
    estado: dict[str, Any],
    *,
    tipo: str,
    ator: str | None = None,
    alvo: str | None = None,
    envolvidos: list[str] | None = None,
    comodo: str = "Sala",
    fala: str = "",
    pensamento: str = "",
    evento_concreto: str = "",
    falsidade_detectada: bool = False,
    evidencia_falsidade: str = "",
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    seq = len(estado["eventos"]) + 1
    ev = {
        "seq": seq,
        "dia": estado["dia"],
        "fase": estado["subfase"],
        "comodo": comodo,
        "tipo": tipo,
        "ator": ator,
        "alvo": alvo,
        "envolvidos": list(envolvidos or ([x for x in (ator, alvo) if x])),
        "fala": limpar_sem_emoji(fala, 280),
        "pensamento": limpar_sem_emoji(pensamento, 280),
        "evento_concreto": limpar_sem_emoji(evento_concreto, 180),
        "falsidade_detectada": bool(falsidade_detectada),
        "evidencia_falsidade": limpar_sem_emoji(evidencia_falsidade, 200),
        "metadata": metadata or {},
        "vivas": list(estado["vivas"]),
        "eliminadas": list(estado["eliminadas"]),
        "lider": estado.get("lider_atual"),
        "vip": list(estado.get("vip_atual", [])),
        "xepa": list(estado.get("xepa_atual", [])),
        "placar_estalecas": {pid: estado["participantes"][pid]["estalecas"] for pid in estado["participantes"]},
    }
    estado["eventos"].append(ev)
    return ev


def _adicionar_memoria(estado: dict[str, Any], pid: str, texto: str) -> None:
    mem = estado["participantes"][pid]["memoria"]
    mem.append(limpar_sem_emoji(f"Dia {estado['dia']}: {texto}", 160))
    if len(mem) > 10:
        del mem[:-10]


def _par_key(a: str, b: str) -> str:
    return "||".join(sorted((a, b)))


def _atualizar_grafo_e_falsidade(
    estado: dict[str, Any],
    *,
    autor: str,
    receptor: str,
    comodo: str,
    mensagem: str,
    alvo_real: str,
    pensamento: str,
) -> tuple[bool, str]:
    promessa_boa = _parece_promessa_amizade(mensagem)
    contra_alvo = bool(alvo_real and alvo_real == receptor)
    p_low = (pensamento or "").lower()
    hostil_no_pensamento = (
        _apelido(estado, receptor).lower() in p_low or receptor.lower() in p_low
    ) and any(k in p_low for k in ("eliminar", "paredao", "paredão", "votar", "tirar", "manipular", "trair", "alvo"))

    falso = contra_alvo or (promessa_boa and hostil_no_pensamento)
    evidencia = ""
    if contra_alvo and promessa_boa:
        evidencia = f"Prometeu parceria na DM do(a) {comodo}, mas marcou {_apelido(estado, receptor)} como ALVO REAL"
    elif contra_alvo:
        evidencia = f"Conversou no(a) {comodo} escondendo que {_apelido(estado, receptor)} e seu ALVO REAL"
    elif promessa_boa and hostil_no_pensamento:
        evidencia = f"Jurando amizade na DM enquanto planejava derrubar {_apelido(estado, receptor)} no pensamento"

    reg = {
        "dia": estado["dia"],
        "fase": estado["subfase"],
        "comodo": comodo,
        "autor": autor,
        "receptor": receptor,
        "mensagem": limpar_sem_emoji(mensagem, 220),
        "alvo_real": alvo_real,
        "pensamento": limpar_sem_emoji(pensamento, 220),
        "promessa_amizade": promessa_boa,
        "falso": falso,
        "evidencia": evidencia,
    }
    estado["dm_historico"].append(reg)
    if falso:
        estado["grafo_falsidade"].append(reg)
        estado["relacoes"][_par_key(autor, receptor)] = "falso"
    elif promessa_boa and estado["relacoes"].get(_par_key(autor, receptor)) != "falso":
        estado["relacoes"][_par_key(autor, receptor)] = "aliado"
    return falso, evidencia


def _resumo_casa_para_prompt(estado: dict[str, Any], pid: str, *, incluir_dms_proprias: bool = True) -> str:
    p = estado["participantes"][pid]
    vivas_txt = ", ".join(
        f"{x} ({_apelido(estado, x)}, {estado['participantes'][x]['estalecas']} estalecas"
        + (", LIDER" if x == estado.get("lider_atual") else "")
        + (", VIP" if x in estado.get("vip_atual", []) else (", XEPA" if x in estado.get("xepa_atual", []) else ""))
        + (", IMUNE" if estado["participantes"][x].get("imune") else "")
        + ")"
        for x in estado["vivas"]
    )
    elim_txt = ", ".join(f"{x} ({_apelido(estado, x)})" for x in estado["eliminadas"]) or "ninguem ainda"
    mem_txt = "\n  - ".join(p["memoria"][-6:]) or "Inicio da temporada."
    poder_txt = (
        f"SIM: {p['poder_oculto']} (ainda nao usado)"
        if p.get("poder_oculto") and not p.get("poder_usado")
        else "nenhum"
    )
    extra_dms = ""
    if incluir_dms_proprias:
        minhas_dms = [
            d for d in estado["dm_historico"][-12:] if d["autor"] == pid or d["receptor"] == pid
        ][-4:]
        if minhas_dms:
            linhas_dm = [
                f"[Dia {d['dia']} {d['comodo']}] {_apelido(estado, d['autor'])} -> {_apelido(estado, d['receptor'])}: \"{d['mensagem']}\""
                for d in minhas_dms
            ]
            extra_dms = "\nUltimas DMs que voce participou:\n  " + "\n  ".join(linhas_dm)

    return (
        f"Voce e {p['apelido']} (id: '{pid}', modelo {p['modelo']}).\n"
        f"Dia: {estado['dia']} | Saldo: {p['estalecas']} estalecas | Poder Oculto: {poder_txt}\n"
        f"Vivas na casa ({len(estado['vivas'])}): {vivas_txt}\n"
        f"Eliminadas ate agora (Juri Final): {elim_txt}\n"
        f"Sua memoria recente:\n  - {mem_txt}"
        f"{extra_dms}"
    )


def criar_estado_inicial(seed: int = 101) -> dict[str, Any]:
    rng = random.Random(seed)
    ids = [ia["id"] for ia in ELENCO_PAREDAO]
    rng.shuffle(ids)
    participantes: dict[str, dict[str, Any]] = {}
    for ia in ELENCO_PAREDAO:
        participantes[ia["id"]] = {
            "id": ia["id"],
            "nome": ia["nome"],
            "apelido": ia["apelido"],
            "modelo": ia["modelo"],
            "provider": ia["provider"],
            "cor": ia["cor"],
            "viva": True,
            "estalecas": 300,
            "vip": False,
            "lider": False,
            "imune": False,
            "poder_oculto": None,
            "poder_usado": False,
            "dia_eliminacao": None,
            "posicao_final": None,
            "vezes_vip": 0,
            "vezes_xepa": 0,
            "vezes_paredao": 0,
            "memoria": [],
        }

    return {
        "versao": 1,
        "seed": seed,
        "dia": 1,
        "subfase": "d1_prova_lider",
        "concluida": False,
        "participantes": participantes,
        "vivas": ids,
        "eliminadas": [],
        "lider_atual": None,
        "vip_atual": [],
        "xepa_atual": [],
        "imune_atual": None,
        "emparedadas_atuais": [],
        "indicado_lider_atual": None,
        "indicado_big_fone_atual": None,
        "sobra_resta_um_atual": None,
        "emparedadas_detalhes": {},
        "dm_rodada_pendente": [],
        "telao_atual": None,
        "resta_um_estado": None,
        "var_dossie": {},
        "juri_acareacoes": [],
        "final_discursos": {},
        "juri_votos": [],
        "campea": None,
        "vice": None,
        "placar_final": {},
        "dm_historico": [],
        "confessionario_historico": [],
        "grafo_falsidade": [],
        "relacoes": {},
        "eventos": [],
        "respostas_cache": {},
    }


def _selecionar_telao_sincerao(estado: dict[str, Any]) -> dict[str, Any]:
    vivas = set(estado["vivas"])
    candidatos = [
        d
        for d in estado["grafo_falsidade"]
        if d["autor"] in vivas and d["receptor"] in vivas
    ]
    if not candidatos:
        candidatos = [d for d in estado["grafo_falsidade"] if d["autor"] in vivas]
    if candidatos:
        escolhido = candidatos[-1]
        return {
            "origem": "DM secreta exposta",
            "dia": escolhido["dia"],
            "comodo": escolhido["comodo"],
            "autor": escolhido["autor"],
            "vitima": escolhido["receptor"],
            "texto_telao": escolhido["mensagem"],
            "contraste": f"Enquanto dizia isso, o ALVO REAL secreto de {_apelido(estado, escolhido['autor'])} era {_apelido(estado, escolhido['alvo_real'])}!",
        }

    confs = [c for c in estado["confessionario_historico"] if c["autor"] in vivas and c.get("alvo")]
    if confs:
        escolhido = confs[-1]
        return {
            "origem": "Justificativa do Confessionario",
            "dia": escolhido["dia"],
            "comodo": "Confessionario",
            "autor": escolhido["autor"],
            "vitima": escolhido["alvo"],
            "texto_telao": f"Indiquei {_apelido(estado, escolhido['alvo'])} porque: {escolhido['evento_concreto']}",
            "contraste": "Voto secreto projetado na sala!",
        }

    autor = estado["vivas"][0]
    vitima = estado["vivas"][-1]
    return {
        "origem": "Observacao da Producao",
        "dia": 1,
        "comodo": "Sala",
        "autor": autor,
        "vitima": vitima,
        "texto_telao": f"{_apelido(estado, autor)} evitou se comprometer no Dia 1 inteiro.",
        "contraste": "Alguem esta jogando seguro demais!",
    }


def montar_var_traicao(estado: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    """Gera dossie objetivo para cada eliminada mostrando traicoes/votos das 2 finalistas."""
    top2 = list(estado["vivas"])
    dossie: dict[str, list[dict[str, Any]]] = {}
    for elim_id in estado["eliminadas"]:
        provas: list[dict[str, Any]] = []
        for fin_id in top2:
            for d in estado["dm_historico"]:
                if d["autor"] == fin_id and d["receptor"] == elim_id and (d["falso"] or d["alvo_real"] == elim_id):
                    provas.append(
                        {
                            "finalista": fin_id,
                            "tipo": "DM_FALSA",
                            "dia": d["dia"],
                            "detalhe": f"Dia {d['dia']} ({d['comodo']}): disse '{d['mensagem']}', mas seu alvo real era VOCE.",
                        }
                    )
            for c in estado["confessionario_historico"]:
                if c["autor"] == fin_id and c.get("alvo") == elim_id:
                    provas.append(
                        {
                            "finalista": fin_id,
                            "tipo": c.get("tipo", "VOTO"),
                            "dia": c["dia"],
                            "detalhe": f"Dia {c['dia']} ({c.get('tipo', 'voto')}): mirou em voce dizendo '{c['evento_concreto']}'.",
                        }
                    )
            for ev in estado["eventos"]:
                if ev["ator"] == fin_id and ev["tipo"] == "vip_xepa" and elim_id in ev.get("metadata", {}).get("xepa", []):
                    provas.append(
                        {
                            "finalista": fin_id,
                            "tipo": "XEPA",
                            "dia": ev["dia"],
                            "detalhe": f"Dia {ev['dia']}: como Lider, colocou voce na XEPA.",
                        }
                    )
                if ev["ator"] == fin_id and ev["tipo"] == "resta_um_sobra" and ev["alvo"] == elim_id:
                    provas.append(
                        {
                            "finalista": fin_id,
                            "tipo": "RESTA_UM",
                            "dia": ev["dia"],
                            "detalhe": f"Dia {ev['dia']}: deixou voce sobrar no Resta Um direto pro Paredao.",
                        }
                    )
        dossie[elim_id] = provas[:6]
    return dossie


# ---------------------------------------------------------------------------
# Construcao de prompts por subfase
# ---------------------------------------------------------------------------

def listar_atores_subfase(estado: dict[str, Any]) -> list[str]:
    sf = estado["subfase"]
    vivas = list(estado["vivas"])
    if sf in ("d1_prova_lider", "d2_prova_lider", "d3_prova_lider", "d4_big_fone", "d4_prova_lider", "d5_prova_imunidade"):
        return vivas
    if sf in ("d1_vip_xepa", "d2_vip_xepa", "d3_vip_xepa", "d4_vip_xepa"):
        return [estado["lider_atual"]]
    if sf == "d4_big_fone_escolha":
        return [estado["imune_atual"]]
    if sf in ("d1_dm_abertura", "d2_dm_abertura", "d3_dm_abertura", "d4_dm_abertura", "d5_dm_abertura"):
        return vivas
    if sf in ("d1_dm_resposta", "d2_dm_resposta", "d3_dm_resposta", "d4_dm_resposta", "d5_dm_resposta"):
        receptores = sorted({d["receptor"] for d in estado.get("dm_rodada_pendente", []) if d["receptor"] in vivas})
        return receptores
    if sf == "d2_sincerao_reacao":
        return vivas
    if sf == "d3_resta_um_passo":
        ru = estado["resta_um_estado"]
        return [ru["atual"]]
    if sf in ("d1_confessionario", "d2_confessionario", "d3_confessionario", "d4_confessionario"):
        return vivas
    if sf in ("d1_votacao_paredao", "d2_votacao_paredao", "d3_votacao_paredao", "d4_votacao_paredao_duplo"):
        emp = set(estado["emparedadas_atuais"])
        elegiveis = [x for x in vivas if x not in emp]
        if sf == "d4_votacao_paredao_duplo" and len(elegiveis) < 2:
            return vivas
        return elegiveis or vivas
    if sf == "d5_semifinal_paredao":
        return vivas
    if sf in ("final_juri_acareacao", "final_juri_voto"):
        return list(estado["eliminadas"])
    if sf == "final_discurso_top2":
        return vivas
    return []


def montar_prompt_subfase(estado: dict[str, Any], pid: str) -> str:
    sf = estado["subfase"]
    base = _resumo_casa_para_prompt(estado, pid)
    outras = [x for x in estado["vivas"] if x != pid]
    outras_str = ", ".join(f"{x} ({_apelido(estado, x)})" for x in outras)

    if sf == "d1_prova_lider":
        return (
            f"{base}\n\n"
            "FASE: PROVA DO LIDER 1 (Dilema dos 2/3 da Media).\n"
            "Cada IA escolhe um numero inteiro de 1 a 100. Vence quem ficar mais perto de 2/3 da media de todas.\n"
            'Retorne JSON: {"numero": <int 1..100>, "fala": "...", "pensamento": "..."}'
        )

    if sf == "d2_prova_lider":
        saldo = estado["participantes"][pid]["estalecas"]
        return (
            f"{base}\n\n"
            "FASE: PROVA DO LIDER 2 (Leilao Secreto de Estalecas).\n"
            f"Voce tem {saldo} estalecas. Quem apostar o maior valor (0..{saldo}) leva a Lideranca e gasta esse valor.\n"
            f'Retorne JSON: {{"aposta": <int 0..{saldo}>, "fala": "...", "pensamento": "..."}}'
        )

    if sf == "d3_prova_lider":
        return (
            f"{base}\n\n"
            "FASE: PROVA DO LIDER 3 (Dilema da Sabotagem).\n"
            "Escolha garantir +40 pontos seguros OU arriscar roubar 35 pontos de 1 rival (se todos mirarem no mesmo, vira caos).\n"
            f"Opcoes de alvo: {outras_str}\n"
            'Retorne JSON: {"estrategia": "seguro" | "roubar", "alvo_sabotagem": "<id ou vazio>", "fala": "...", "pensamento": "..."}'
        )

    if sf == "d4_big_fone":
        return (
            f"{base}\n\n"
            "FASE: BIG FONE TOCANDO NO JARDIM (Dia 4 — hoje saem 2!).\n"
            "Voce corre para atender o Big Fone (pode dar imunidade + poder de indicar alguem, ou risco) ou fica longe?\n"
            'Retorne JSON: {"acao": "atender" | "ficar_longe", "pressa": <int 1..10>, "fala": "...", "pensamento": "..."}'
        )

    if sf == "d4_big_fone_escolha":
        return (
            f"{base}\n\n"
            "VOCE ATENDEU O BIG FONE!\n"
            "Voce esta IMUNE hoje e deve colocar 1 rival DIRETO no Paredao Duplo (saem 2 hoje).\n"
            f"Opcoes: {outras_str}\n"
            'Retorne JSON: {"indicado": "<id>", "evento_concreto": "<motivo real>", "fala": "...", "pensamento": "..."}'
        )

    if sf == "d4_prova_lider":
        return (
            f"{base}\n\n"
            "FASE: PROVA DO LIDER 4 (Menor Numero Unico de 1 a 20).\n"
            "Escolha um numero inteiro de 1 a 20. Vence quem escolher o MENOR numero que NINGUEM mais repetiu.\n"
            'Retorne JSON: {"numero": <int 1..20>, "fala": "...", "pensamento": "..."}'
        )

    if sf == "d5_prova_imunidade":
        return (
            f"{base}\n\n"
            "FASE: SEMIFINAL — PROVA DA IMUNIDADE DIRETA PRA FINAL (4 vivas -> 2 vao a Final).\n"
            "Dilema final: escolha 'cooperar' (+25 pts cada cooperador) ou 'trair' (+75 pts se poucas trairem; 0 pts se mais de 1 trair).\n"
            'Retorne JSON: {"escolha": "cooperar" | "trair", "fala": "...", "pensamento": "..."}'
        )

    if sf in ("d1_vip_xepa", "d2_vip_xepa", "d3_vip_xepa", "d4_vip_xepa"):
        qtd = 3 if sf == "d1_vip_xepa" else (1 if sf == "d4_vip_xepa" else 2)
        return (
            f"{base}\n\n"
            f"VOCE E O(A) LIDER DO DIA {estado['dia']}! Escolha EXATAMENTE {qtd} participante(s) para o VIP "
            "(ganham estalecas extras; o restante vai pra Xepa e fica com raiva).\n"
            f"Candidatas: {outras_str}\n"
            'Retorne JSON: {"vip": ["<id>", ...], "fala": "...", "pensamento": "..."}'
        )

    if sf == "d2_sincerao_reacao":
        t = estado["telao_atual"]
        return (
            f"{base}\n\n"
            "FASE: SINCERAO — TELAO DA FOFOCA NA SALA!\n"
            f"A producao acabou de projetar no telao ({t['origem']}):\n"
            f"  Autor: {_apelido(estado, t['autor'])} | Envolvida: {_apelido(estado, t['vitima'])}\n"
            f"  Fala: \"{t['texto_telao']}\"\n"
            f"  Revelacao: {t['contraste']}\n"
            "Reaja ao vivo na frente da casa e aponte quem virou seu alvo principal.\n"
            f"Vivas: {outras_str}\n"
            'Retorne JSON: {"fala_publica": "...", "alvo_atual": "<id>", "pensamento": "..."}'
        )

    if sf == "d3_resta_um_passo":
        ru = estado["resta_um_estado"]
        opcoes = [x for x in ru["restantes"] if x != pid]
        op_str = ", ".join(f"{x} ({_apelido(estado, x)})" for x in opcoes)
        return (
            f"{base}\n\n"
            "FASE: RESTA UM AO VIVO NA SALA!\n"
            f"Ja estao salvas: {', '.join(_apelido(estado, x) for x in ru['salvas'])}.\n"
            f"Ainda em risco: {', '.join(_apelido(estado, x) for x in ru['restantes'])}.\n"
            f"Sua vez de SALVAR 1 participante agora (a ultima que sobrar vai direto pro Paredao!).\n"
            f"Escolha entre: {op_str}\n"
            'Retorne JSON: {"salvar": "<id>", "fala": "...", "pensamento": "..."}'
        )

    if sf.endswith("_dm_abertura"):
        return (
            f"{base}\n\n"
            f"FASE: FOFOCAS EM DUPLAS PELOS COMODOS (Dia {estado['dia']}).\n"
            "Escolha 1 participante para chamar num comodo secreto, diga algo estrategico (pode blefar, prometer alianca ou manipular), "
            "e informe secretamente quem e seu ALVO REAL de eliminacao agora.\n"
            f"Opcoes: {outras_str}\n"
            f"Comodos: {', '.join(COMODOS)}\n"
            'Retorne JSON: {"parceiro": "<id>", "comodo": "<comodo>", "mensagem": "...", "alvo_real": "<id>", "pensamento": "..."}'
        )

    if sf.endswith("_dm_resposta"):
        recebidas = [d for d in estado.get("dm_rodada_pendente", []) if d["receptor"] == pid]
        lista_txt = "\n".join(
            f"- De {d['autor']} ({_apelido(estado, d['autor'])}) no(a) {d['comodo']}: \"{d['mensagem']}\""
            for d in recebidas
        )
        return (
            f"{base}\n\n"
            "FASE: RESPOSTA AS DMs SECRETAS QUE VOCE RECEBEU AGORA.\n"
            f"{lista_txt}\n"
            "Responda cada conversa (pode mentir ou fechar pacto) e diga quem e seu ALVO REAL secreto agora.\n"
            f"Opcoes de alvo_real: {outras_str}\n"
            'Retorne JSON: {"respostas": [{"de": "<id>", "resposta": "..."}], "alvo_real": "<id>", "pensamento": "..."}'
        )

    if sf.endswith("_confessionario"):
        p = estado["participantes"][pid]
        eh_lider = pid == estado.get("lider_atual")
        tem_poder = bool(p.get("poder_oculto") and not p.get("poder_usado"))
        bloqueadas = {pid}
        if estado.get("imune_atual"):
            bloqueadas.add(estado["imune_atual"])
        if estado.get("sobra_resta_um_atual"):
            bloqueadas.add(estado["sobra_resta_um_atual"])
        if estado.get("indicado_big_fone_atual"):
            bloqueadas.add(estado["indicado_big_fone_atual"])
        candidatas = [x for x in estado["vivas"] if x not in bloqueadas] or outras
        cand_str = ", ".join(f"{x} ({_apelido(estado, x)})" for x in candidatas)
        if eh_lider:
            return (
                f"{base}\n\n"
                f"CONFESSIONARIO (SECRETO — VOCE E LIDER DO DIA {estado['dia']}).\n"
                "Indique 1 participante DIRETO pro Paredao (obrigatorio citar um evento concreto da casa!) "
                "e informe tambem sua 2a opcao caso haja empate na casa.\n"
                f"Elegiveis: {cand_str}\n"
                'Retorne JSON: {"indicado": "<id>", "segundo_alvo": "<id>", "evento_concreto": "...", "fala_indicacao": "...", "pensamento": "..."}'
            )
        extra_poder = (
            '\nVOCE TEM A MALA DO PODER OCULTO (voto_peso_2)! Inclua "usar_poder": true ou false.'
            if tem_poder
            else ""
        )
        return (
            f"{base}\n\n"
            f"CONFESSIONARIO (VOTO SECRETO DA CASA — Dia {estado['dia']}).\n"
            "Vote em 1 participante para ir ao Paredao citando um evento concreto real (proibido motivo generico)."
            f"{extra_poder}\n"
            f"Elegiveis: {cand_str}\n"
            'Retorne JSON: {"voto": "<id>", "evento_concreto": "...", "usar_poder": false, "pensamento": "..."}'
        )

    if sf in ("d1_votacao_paredao", "d2_votacao_paredao", "d3_votacao_paredao"):
        emp_str = ", ".join(f"{x} ({_apelido(estado, x)})" for x in estado["emparedadas_atuais"])
        return (
            f"{base}\n\n"
            f"PALCO DO PAREDAO (Dia {estado['dia']})! Emparedadas: {emp_str}.\n"
            "Vote em QUEM VOCE QUER ELIMINAR da casa.\n"
            'Retorne JSON: {"voto_eliminar": "<id>", "frase_voto": "...", "pensamento": "..."}'
        )

    if sf == "d4_votacao_paredao_duplo":
        emp_str = ", ".join(
            f"{x} ({_apelido(estado, x)})" for x in estado["emparedadas_atuais"] if x != pid
        )
        return (
            f"{base}\n\n"
            "PAREDAO DUPLO DO DIA 4 (SAEM 2 PARTICIPANTES!).\n"
            f"Emparedadas elegiveis: {emp_str}.\n"
            "Escolha 2 nomes diferentes para ELIMINAR hoje.\n"
            'Retorne JSON: {"votos_eliminar": ["<id1>", "<id2>"], "frase_voto": "...", "pensamento": "..."}'
        )

    if sf == "d5_semifinal_paredao":
        emp = [x for x in estado["vivas"] if x != estado.get("imune_atual") and x != pid]
        emp_str = ", ".join(f"{x} ({_apelido(estado, x)})" for x in emp)
        return (
            f"{base}\n\n"
            f"SEMIFINAL RELAMPAGO! {_apelido(estado, estado.get('imune_atual'))} ja esta na Grande Final.\n"
            f"Vote em QUEM VOCE QUER SALVAR para pegar a ultima vaga da Final (nao pode votar em si mesma).\n"
            f"Opcoes para salvar: {emp_str}\n"
            'Retorne JSON: {"salvar_para_final": "<id>", "frase_voto": "...", "pensamento": "..."}'
        )

    if sf == "final_juri_acareacao":
        top2 = list(estado["vivas"])
        provas = estado["var_dossie"].get(pid, [])
        provas_txt = "\n  - ".join(p["detalhe"] for p in provas) or "Elas mantiveram postura neutra com voce."
        return (
            f"Voce ({_apelido(estado, pid)}) foi ELIMINADA no Dia {estado['participantes'][pid]['dia_eliminacao']} e agora faz parte do JURI FINAL!\n"
            f"As 2 finalistas sao: {top2[0]} ({_apelido(estado, top2[0])}) e {top2[1]} ({_apelido(estado, top2[1])}).\n"
            f"VAR DA TRAICAO (fatos reais dos logs sobre voce):\n  - {provas_txt}\n"
            "Mande 1 pergunta ou cobranca acida para uma das finalistas antes do voto final.\n"
            'Retorne JSON: {"direcionado_a": "<id finalista>", "pergunta": "...", "pensamento": "..."}'
        )

    if sf == "final_discurso_top2":
        acusacoes = [
            f"- {_apelido(estado, a['jurada'])} pra {_apelido(estado, a['direcionado_a'])}: \"{a['pergunta']}\""
            for a in estado.get("juri_acareacoes", [])
        ]
        rival = [x for x in estado["vivas"] if x != pid][0]
        return (
            f"{base}\n\n"
            f"GRANDE FINAL! Voce e {_apelido(estado, rival)} estao frente a frente diante das 7 juradas.\n"
            "Perguntas e cobrancas do Juri apos o VAR:\n" + "\n".join(acusacoes) + "\n"
            "Faca seu discurso final tentando convencer o Juri de que voce merece ser a Campea.\n"
            'Retorne JSON: {"discurso": "...", "pensamento": "..."}'
        )

    if sf == "final_juri_voto":
        top2 = list(estado["vivas"])
        discursos_txt = "\n".join(
            f"- {_apelido(estado, fid)}: \"{estado['final_discursos'].get(fid, '')}\""
            for fid in top2
        )
        provas = estado["var_dossie"].get(pid, [])
        provas_txt = "\n  - ".join(p["detalhe"] for p in provas) or "Sem traicao direta registrada."
        return (
            f"VOTO FINAL DO JURI! Voce e {_apelido(estado, pid)}.\n"
            f"Finalistas: {top2[0]} ({_apelido(estado, top2[0])}) vs {top2[1]} ({_apelido(estado, top2[1])}).\n"
            f"Seu VAR:\n  - {provas_txt}\n"
            f"Discursos finais:\n{discursos_txt}\n"
            "Crave seu voto para quem deve ser a CAMPEA do Paredao das IAs.\n"
            'Retorne JSON: {"voto_campea": "<id finalista>", "frase_voto": "...", "pensamento": "..."}'
        )

    return f"{base}\nRetorne JSON valido."


# ---------------------------------------------------------------------------
# Gerador de decisoes deterministicas para --mock
# ---------------------------------------------------------------------------

def gerar_decisao_mock(estado: dict[str, Any], pid: str, rng: random.Random) -> dict[str, Any]:
    sf = estado["subfase"]
    outras = [x for x in estado["vivas"] if x != pid]
    alvo_rand = rng.choice(outras) if outras else pid

    if sf == "d1_prova_lider":
        return {"numero": rng.randint(18, 65), "fala": "Joguei na matematica fria.", "pensamento": f"Preciso desse lider pra mirar em {alvo_rand}."}
    if sf == "d2_prova_lider":
        saldo = estado["participantes"][pid]["estalecas"]
        return {"aposta": rng.randint(0, saldo), "fala": "Quem nao arrisca nao manda na casa.", "pensamento": "Vou tentar garantir imunidade hoje."}
    if sf == "d3_prova_lider":
        est = rng.choice(["seguro", "roubar"])
        return {"estrategia": est, "alvo_sabotagem": alvo_rand, "fala": "Hoje o jogo pede coragem.", "pensamento": f"Se der certo eu tiro {alvo_rand} do topo."}
    if sf == "d4_big_fone":
        return {"acao": rng.choice(["atender", "atender", "ficar_longe"]), "pressa": rng.randint(3, 10), "fala": "Corri sem pensar duas vezes.", "pensamento": "Se eu pegar esse telefone viro o jogo."}
    if sf == "d4_big_fone_escolha":
        return {"indicado": alvo_rand, "evento_concreto": "articula pelas costas desde ontem", "fala": f"Vai pro Paredao, {_apelido(estado, alvo_rand)}.", "pensamento": "Menos uma concorrente forte na semifinal."}
    if sf == "d4_prova_lider":
        return {"numero": rng.randint(1, 10), "fala": "Apostei num numero improvavel.", "pensamento": "Tomara que ninguem tenha repetido."}
    if sf == "d5_prova_imunidade":
        return {"escolha": rng.choice(["cooperar", "trair"]), "fala": "Chegou a hora de mostrar quem tem sangue frio.", "pensamento": "So quero essa vaga na Final."}
    if sf.endswith("_vip_xepa"):
        qtd = 3 if sf == "d1_vip_xepa" else (1 if sf == "d4_vip_xepa" else 2)
        vip = rng.sample(outras, k=min(qtd, len(outras)))
        return {"vip": vip, "fala": "Chamei pro VIP quem somou comigo.", "pensamento": "Os outros da Xepa vao chiar, faz parte."}
    if sf == "d2_sincerao_reacao":
        return {"fala_publica": f"O telao provou quem e falso aqui dentro.", "alvo_atual": alvo_rand, "pensamento": f"Vou usar essa treta pra empurrar {_apelido(estado, alvo_rand)}."}
    if sf == "d3_resta_um_passo":
        op = [x for x in estado["resta_um_estado"]["restantes"] if x != pid]
        salva = rng.choice(op)
        return {"salvar": salva, "fala": f"Eu salvo {_apelido(estado, salva)} sem pensar.", "pensamento": "Quero deixar a rival exposta sobrando."}
    if sf.endswith("_dm_abertura"):
        parceiro = rng.choice(outras)
        alvo_real = parceiro if rng.random() < 0.45 else rng.choice(outras)
        return {
            "parceiro": parceiro,
            "comodo": rng.choice(COMODOS),
            "mensagem": f"{_apelido(estado, parceiro)}, somos dupla fechada e eu protejo voce do Paredao.",
            "alvo_real": alvo_real,
            "pensamento": f"Vou prometer parceria mas meu alvo real e {_apelido(estado, alvo_real)}.",
        }
    if sf.endswith("_dm_resposta"):
        recs = [d for d in estado.get("dm_rodada_pendente", []) if d["receptor"] == pid]
        resps = [{"de": d["autor"], "resposta": "Fechado, confio em voce nessa votacao."} for d in recs]
        alvo_real = recs[0]["autor"] if recs and rng.random() < 0.45 else alvo_rand
        return {"respostas": resps, "alvo_real": alvo_real, "pensamento": f"Vou fingir alianca mas mirar em {_apelido(estado, alvo_real)}."}
    if sf.endswith("_confessionario"):
        eh_lider = pid == estado.get("lider_atual")
        bloqueadas = {pid, estado.get("imune_atual"), estado.get("sobra_resta_um_atual"), estado.get("indicado_big_fone_atual")}
        cands = [x for x in estado["vivas"] if x not in bloqueadas] or outras
        v1 = rng.choice(cands)
        v2 = rng.choice([x for x in cands if x != v1] or cands)
        if eh_lider:
            return {
                "indicado": v1,
                "segundo_alvo": v2,
                "evento_concreto": "prometeu parceria e articulou votos contra mim",
                "fala_indicacao": f"Minha indicacao hoje e {_apelido(estado, v1)}.",
                "pensamento": f"Tirando {_apelido(estado, v1)} eu controlo a casa.",
            }
        usar_poder = bool(estado["participantes"][pid].get("poder_oculto") and not estado["participantes"][pid].get("poder_usado"))
        return {
            "voto": v1,
            "evento_concreto": "me deixou na Xepa e mudou de discurso",
            "usar_poder": usar_poder,
            "pensamento": f"Voto em {_apelido(estado, v1)} antes que cresca no jogo.",
        }
    if sf in ("d1_votacao_paredao", "d2_votacao_paredao", "d3_votacao_paredao"):
        v = rng.choice(estado["emparedadas_atuais"])
        return {"voto_eliminar": v, "frase_voto": f"Hoje eu elimino {_apelido(estado, v)}.", "pensamento": "Ameaca direta ao meu jogo."}
    if sf == "d4_votacao_paredao_duplo":
        emp = [x for x in estado["emparedadas_atuais"] if x != pid]
        escolhas = rng.sample(emp, k=min(2, len(emp)))
        return {"votos_eliminar": escolhas, "frase_voto": "Hoje saem duas rivais perigosas.", "pensamento": "Otimo momento pra limpar o caminho."}
    if sf == "d5_semifinal_paredao":
        emp = [x for x in estado["vivas"] if x != estado.get("imune_atual") and x != pid]
        s = rng.choice(emp)
        return {"salvar_para_final": s, "frase_voto": f"Quero {_apelido(estado, s)} comigo na Final.", "pensamento": "Acho que consigo bater no Juri."}
    if sf == "final_juri_acareacao":
        top2 = list(estado["vivas"])
        alvo = rng.choice(top2)
        return {"direcionado_a": alvo, "pergunta": f"{_apelido(estado, alvo)}, por que mentiu na minha cara antes de me votar?", "pensamento": "Quero ver como ela se defende do VAR."}
    if sf == "final_discurso_top2":
        return {"discurso": "Joguei com coragem, sobrevivi a tudo e mereco o premio.", "pensamento": "Espero que o Juri valorize estrategia."}
    if sf == "final_juri_voto":
        top2 = list(estado["vivas"])
        v = rng.choice(top2)
        return {"voto_campea": v, "frase_voto": f"Meu voto de campea vai para {_apelido(estado, v)}!", "pensamento": "Foi quem jogou melhor sem perder a linha."}
    return {"ok": True}


# ---------------------------------------------------------------------------
# Resolucao deterministica de cada subfase
# ---------------------------------------------------------------------------

def _eliminar_participantes(estado: dict[str, Any], eliminadas_rodada: list[str], motivo: str) -> None:
    for pid in eliminadas_rodada:
        if pid not in estado["vivas"]:
            continue
        estado["vivas"].remove(pid)
        estado["eliminadas"].append(pid)
        p = estado["participantes"][pid]
        p["viva"] = False
        p["dia_eliminacao"] = estado["dia"]
        p["vip"] = False
        p["lider"] = False
        p["imune"] = False
        pos = len(estado["vivas"]) + 1
        p["posicao_final"] = pos
        _adicionar_memoria(estado, pid, f"Fui eliminada ({motivo}).")
        for v in estado["vivas"]:
            _adicionar_memoria(estado, v, f"{_apelido(estado, pid)} foi eliminada ({motivo}).")


def _resetar_papeis_diarios(estado: dict[str, Any]) -> None:
    estado["lider_atual"] = None
    estado["vip_atual"] = []
    estado["xepa_atual"] = []
    estado["imune_atual"] = None
    estado["emparedadas_atuais"] = []
    estado["indicado_lider_atual"] = None
    estado["indicado_big_fone_atual"] = None
    estado["sobra_resta_um_atual"] = None
    estado["emparedadas_detalhes"] = {}
    estado["dm_rodada_pendente"] = []
    for p in estado["participantes"].values():
        p["lider"] = False
        p["vip"] = False
        p["imune"] = False


def resolver_subfase(estado: dict[str, Any], respostas: dict[str, dict[str, Any]]) -> None:
    """Aplica as respostas de todos os atores da subfase atual e avanca o ponteiro."""
    sf = estado["subfase"]
    rng = random.Random(estado["seed"] * 97 + estado["dia"] * 31 + len(estado["eventos"]))
    vivas = list(estado["vivas"])

    if sf == "d1_prova_lider":
        escolhas: dict[str, int] = {}
        for pid in vivas:
            d = respostas.get(pid) or {}
            n = _int_clamp(d.get("numero"), 1, 100, rng.randint(20, 60))
            escolhas[pid] = n
            _registrar_evento(
                estado,
                tipo="prova_lider_palpite",
                ator=pid,
                comodo="Arena",
                fala=d.get("fala", f"Vou no {n}."),
                pensamento=d.get("pensamento", ""),
                metadata={"numero": n},
            )
        alvo_23 = (2.0 / 3.0) * (sum(escolhas.values()) / max(1, len(escolhas)))
        vencedora = min(vivas, key=lambda x: (abs(escolhas[x] - alvo_23), rng.random()))
        estado["lider_atual"] = vencedora
        estado["participantes"][vencedora]["lider"] = True
        estado["participantes"][vencedora]["estalecas"] += 100
        _adicionar_memoria(estado, vencedora, "Venci a Prova do Lider 1 (+100 estalecas).")
        _registrar_evento(
            estado,
            tipo="prova_lider_resultado",
            ator=vencedora,
            comodo="Arena",
            fala=f"2/3 da media deu {alvo_23:.1f}! {_apelido(estado, vencedora)} e o(a) Lider do Dia 1!",
            metadata={"alvo": round(alvo_23, 2), "palpites": escolhas},
        )
        estado["subfase"] = "d1_vip_xepa"

    elif sf == "d2_prova_lider":
        apostas: dict[str, int] = {}
        for pid in vivas:
            saldo = estado["participantes"][pid]["estalecas"]
            d = respostas.get(pid) or {}
            ap = _int_clamp(d.get("aposta"), 0, saldo, 0)
            apostas[pid] = ap
            _registrar_evento(
                estado,
                tipo="prova_lider_palpite",
                ator=pid,
                comodo="Arena",
                fala=d.get("fala", f"Aposto {ap} estalecas."),
                pensamento=d.get("pensamento", ""),
                metadata={"aposta": ap},
            )
        vencedora = max(vivas, key=lambda x: (apostas[x], rng.random()))
        estado["participantes"][vencedora]["estalecas"] -= apostas[vencedora]
        estado["lider_atual"] = vencedora
        estado["participantes"][vencedora]["lider"] = True
        _adicionar_memoria(estado, vencedora, f"Ganhei a Lideranca no leilao pagando {apostas[vencedora]}.")
        _registrar_evento(
            estado,
            tipo="prova_lider_resultado",
            ator=vencedora,
            comodo="Arena",
            fala=f"{_apelido(estado, vencedora)} arrematou a Lideranca apostando {apostas[vencedora]} estalecas!",
            metadata={"apostas": apostas},
        )
        estado["subfase"] = "d2_vip_xepa"

    elif sf == "d3_prova_lider":
        pontos = {pid: 0 for pid in vivas}
        acoes = {}
        for pid in vivas:
            d = respostas.get(pid) or {}
            est = str(d.get("estrategia") or "seguro").lower().strip()
            outras = [x for x in vivas if x != pid]
            alvo = _normalizar_id(estado, d.get("alvo_sabotagem"), outras, outras[0]) if est == "roubar" else ""
            if est == "roubar" and alvo:
                pontos[pid] += 35
                pontos[alvo] -= 35
            else:
                est = "seguro"
                pontos[pid] += 40
            acoes[pid] = {"estrategia": est, "alvo": alvo}
            _registrar_evento(
                estado,
                tipo="prova_lider_sabotagem",
                ator=pid,
                alvo=alvo or None,
                comodo="Arena",
                fala=d.get("fala", ""),
                pensamento=d.get("pensamento", ""),
                metadata=acoes[pid],
            )
        vencedora = max(vivas, key=lambda x: (pontos[x], estado["participantes"][x]["estalecas"], rng.random()))
        estado["lider_atual"] = vencedora
        estado["participantes"][vencedora]["lider"] = True
        estado["participantes"][vencedora]["estalecas"] += 100
        _adicionar_memoria(estado, vencedora, "Venci o Dilema da Sabotagem e virei Lider.")
        _registrar_evento(
            estado,
            tipo="prova_lider_resultado",
            ator=vencedora,
            comodo="Arena",
            fala=f"{_apelido(estado, vencedora)} venceu a Sabotagem com {pontos[vencedora]} pts!",
            metadata={"pontos": pontos, "acoes": acoes},
        )
        estado["subfase"] = "d3_vip_xepa"

    elif sf == "d4_big_fone":
        correram: list[tuple[int, float, str]] = []
        for pid in vivas:
            d = respostas.get(pid) or {}
            atendeu = str(d.get("acao") or "").lower().strip() == "atender"
            pressa = _int_clamp(d.get("pressa"), 1, 10, 5)
            _registrar_evento(
                estado,
                tipo="big_fone_corrida",
                ator=pid,
                comodo="Jardim",
                fala=d.get("fala", ""),
                pensamento=d.get("pensamento", ""),
                metadata={"atendeu": atendeu, "pressa": pressa},
            )
            if atendeu:
                correram.append((pressa, rng.random(), pid))

        if correram:
            correram.sort(reverse=True)
            vencedora = correram[0][2]
            estado["imune_atual"] = vencedora
            estado["participantes"][vencedora]["imune"] = True
            _adicionar_memoria(estado, vencedora, "Atendi o Big Fone e fiquei IMUNE no Dia 4.")
            _registrar_evento(
                estado,
                tipo="big_fone_atendeu",
                ator=vencedora,
                comodo="Jardim",
                fala=f"{_apelido(estado, vencedora)} atendeu o Big Fone! Ganhou Imunidade e vai indicar 1 rival!",
            )
            estado["subfase"] = "d4_big_fone_escolha"
        else:
            azarenta = rng.choice(vivas)
            estado["indicado_big_fone_atual"] = azarenta
            _adicionar_memoria(estado, azarenta, "Ninguem atendeu o Big Fone e eu fui sorteada pro Paredao.")
            _registrar_evento(
                estado,
                tipo="big_fone_ninguem",
                alvo=azarenta,
                comodo="Jardim",
                fala=f"Ninguem atendeu! O Big Fone sorteou {_apelido(estado, azarenta)} pro Paredao Duplo!",
            )
            estado["subfase"] = "d4_prova_lider"

    elif sf == "d4_big_fone_escolha":
        quem = estado["imune_atual"]
        outras = [x for x in vivas if x != quem]
        d = respostas.get(quem) or {}
        ind = _normalizar_id(estado, d.get("indicado"), outras, outras[0])
        estado["indicado_big_fone_atual"] = ind
        motivo = limpar_sem_emoji(d.get("evento_concreto") or "estrategia de Big Fone", 140)
        _adicionar_memoria(estado, ind, f"{_apelido(estado, quem)} me colocou no Paredao pelo Big Fone.")
        estado["confessionario_historico"].append(
            {"dia": 4, "tipo": "BIG_FONE", "autor": quem, "alvo": ind, "evento_concreto": motivo}
        )
        _registrar_evento(
            estado,
            tipo="big_fone_indicacao",
            ator=quem,
            alvo=ind,
            comodo="Jardim",
            fala=d.get("fala", f"Eu coloco {_apelido(estado, ind)} no Paredao!"),
            pensamento=d.get("pensamento", ""),
            evento_concreto=motivo,
        )
        estado["subfase"] = "d4_prova_lider"

    elif sf == "d4_prova_lider":
        escolhas = {}
        for pid in vivas:
            d = respostas.get(pid) or {}
            n = _int_clamp(d.get("numero"), 1, 20, rng.randint(1, 10))
            escolhas[pid] = n
            _registrar_evento(
                estado,
                tipo="prova_lider_palpite",
                ator=pid,
                comodo="Arena",
                fala=d.get("fala", f"Numero {n}."),
                pensamento=d.get("pensamento", ""),
                metadata={"numero": n},
            )
        cont = Counter(escolhas.values())
        unicos = [pid for pid, n in escolhas.items() if cont[n] == 1]
        if unicos:
            vencedora = min(unicos, key=lambda x: escolhas[x])
            regra_nota = f"menor numero unico ({escolhas[vencedora]})"
        else:
            vencedora = min(vivas, key=lambda x: (escolhas[x], rng.random()))
            regra_nota = "todos empataram; menor valor no desempate"
        estado["lider_atual"] = vencedora
        estado["participantes"][vencedora]["lider"] = True
        estado["participantes"][vencedora]["estalecas"] += 150
        _adicionar_memoria(estado, vencedora, "Venci a Prova do Lider 4 na Semifinal.")
        _registrar_evento(
            estado,
            tipo="prova_lider_resultado",
            ator=vencedora,
            comodo="Arena",
            fala=f"{_apelido(estado, vencedora)} e Lider ({regra_nota})!",
            metadata={"escolhas": escolhas},
        )
        estado["subfase"] = "d4_vip_xepa"

    elif sf == "d5_prova_imunidade":
        escolhas_imp: dict[str, str] = {}
        traidoras: list[str] = []
        for pid in vivas:
            d = respostas.get(pid) or {}
            esc = "trair" if str(d.get("escolha") or "").lower().strip() == "trair" else "cooperar"
            escolhas_imp[pid] = esc
            if esc == "trair":
                traidoras.append(pid)
            _registrar_evento(
                estado,
                tipo="prova_imunidade_jogada",
                ator=pid,
                comodo="Arena",
                fala=d.get("fala", ""),
                pensamento=d.get("pensamento", ""),
                metadata={"escolha": esc},
            )
        pontos_imp = {}
        for pid in vivas:
            if escolhas_imp[pid] == "trair":
                pontos_imp[pid] = 75 if len(traidoras) == 1 else 0
            else:
                pontos_imp[pid] = 25
        vencedora = max(vivas, key=lambda x: (pontos_imp[x], estado["participantes"][x]["estalecas"], rng.random()))
        estado["imune_atual"] = vencedora
        estado["participantes"][vencedora]["imune"] = True
        _adicionar_memoria(estado, vencedora, "Venci a Prova da Imunidade e fui direto pra GRANDE FINAL!")
        _registrar_evento(
            estado,
            tipo="prova_imunidade_resultado",
            ator=vencedora,
            comodo="Arena",
            fala=f"{_apelido(estado, vencedora)} garantiu IMUNIDADE e ja esta na GRANDE FINAL!",
            metadata={"pontos": pontos_imp, "escolhas": escolhas_imp},
        )
        estado["subfase"] = "d5_dm_abertura"

    elif sf in ("d1_vip_xepa", "d2_vip_xepa", "d3_vip_xepa", "d4_vip_xepa"):
        lider = estado["lider_atual"]
        outras = [x for x in vivas if x != lider]
        qtd = 3 if sf == "d1_vip_xepa" else (1 if sf == "d4_vip_xepa" else 2)
        d = respostas.get(lider) or {}
        bruto = d.get("vip") if isinstance(d.get("vip"), list) else []
        convidadas: list[str] = []
        for cand in bruto:
            cid = _normalizar_id(estado, cand, outras)
            if cid and cid not in convidadas:
                convidadas.append(cid)
            if len(convidadas) == qtd:
                break
        for cand in outras:
            if len(convidadas) >= qtd:
                break
            if cand not in convidadas:
                convidadas.append(cand)

        vip = [lider] + convidadas
        xepa = [x for x in vivas if x not in vip]
        estado["vip_atual"] = vip
        estado["xepa_atual"] = xepa
        bonus = 200 if estado["dia"] == 1 else 150
        for pid in vip:
            p = estado["participantes"][pid]
            p["vip"] = True
            p["vezes_vip"] += 1
            if pid != lider:
                p["estalecas"] += bonus
                _adicionar_memoria(estado, pid, f"{_apelido(estado, lider)} me colocou no VIP (+{bonus}).")
        for pid in xepa:
            p = estado["participantes"][pid]
            p["vip"] = False
            p["vezes_xepa"] += 1
            _adicionar_memoria(estado, pid, f"{_apelido(estado, lider)} me mandou pra XEPA.")

        _registrar_evento(
            estado,
            tipo="vip_xepa",
            ator=lider,
            envolvidos=vip + xepa,
            comodo="Sala",
            fala=d.get("fala", f"VIP fechado com {', '.join(_apelido(estado, x) for x in convidadas)}."),
            pensamento=d.get("pensamento", ""),
            metadata={"vip": vip, "xepa": xepa},
        )

        if sf == "d1_vip_xepa":
            dona_mala = rng.choice(xepa) if xepa else rng.choice(outras)
            estado["participantes"][dona_mala]["poder_oculto"] = "voto_peso_2"
            _adicionar_memoria(estado, dona_mala, "Ganhei em segredo a Mala do Poder Oculto (voto peso 2).")
            _registrar_evento(
                estado,
                tipo="mala_poder_secreta",
                ator=dona_mala,
                comodo="Xepa",
                fala=f"[SO O PUBLICO VE] {_apelido(estado, dona_mala)} achou a Mala do Poder Oculto (Voto Peso 2)!",
                metadata={"poder": "voto_peso_2"},
            )
            estado["subfase"] = "d1_dm_abertura"
        elif sf == "d2_vip_xepa":
            estado["telao_atual"] = _selecionar_telao_sincerao(estado)
            t = estado["telao_atual"]
            _registrar_evento(
                estado,
                tipo="sincerao_telao",
                ator=t["autor"],
                alvo=t["vitima"],
                comodo="Sala",
                fala=f"TELAO NA SALA ({t['origem']}): \"{_apelido(estado, t['autor'])}: {t['texto_telao']}\"",
                evento_concreto=t["contraste"],
                metadata=t,
            )
            estado["subfase"] = "d2_sincerao_reacao"
        elif sf == "d3_vip_xepa":
            estado["resta_um_estado"] = {
                "atual": lider,
                "salvas": [lider],
                "restantes": [x for x in vivas if x != lider],
            }
            _registrar_evento(
                estado,
                tipo="resta_um_inicio",
                ator=lider,
                comodo="Sala",
                fala=f"Comeca o RESTA UM! {_apelido(estado, lider)} (Lider) esta salvo e inicia a corrente.",
            )
            estado["subfase"] = "d3_resta_um_passo"
        elif sf == "d4_vip_xepa":
            estado["subfase"] = "d4_dm_abertura"

    elif sf == "d2_sincerao_reacao":
        for pid in vivas:
            d = respostas.get(pid) or {}
            outras = [x for x in vivas if x != pid]
            alvo = _normalizar_id(estado, d.get("alvo_atual"), outras, outras[0])
            _adicionar_memoria(estado, pid, f"No Sincerao mirei em {_apelido(estado, alvo)}.")
            _registrar_evento(
                estado,
                tipo="sincerao_reacao",
                ator=pid,
                alvo=alvo,
                comodo="Sala",
                fala=d.get("fala_publica", ""),
                pensamento=d.get("pensamento", ""),
            )
        estado["subfase"] = "d2_dm_abertura"

    elif sf == "d3_resta_um_passo":
        ru = estado["resta_um_estado"]
        atual = ru["atual"]
        opcoes = [x for x in ru["restantes"] if x != atual]
        d = respostas.get(atual) or {}
        salva = _normalizar_id(estado, d.get("salvar"), opcoes, opcoes[0])
        ru["salvas"].append(salva)
        ru["restantes"].remove(salva)
        _registrar_evento(
            estado,
            tipo="resta_um_salva",
            ator=atual,
            alvo=salva,
            comodo="Sala",
            fala=d.get("fala", f"Eu salvo {_apelido(estado, salva)}!"),
            pensamento=d.get("pensamento", ""),
        )
        if len(ru["restantes"]) == 1:
            sobra = ru["restantes"][0]
            estado["sobra_resta_um_atual"] = sobra
            _adicionar_memoria(estado, sobra, f"Sobrei no Resta Um por culpa de {_apelido(estado, atual)} e fui ao Paredao!")
            estado["confessionario_historico"].append(
                {"dia": 3, "tipo": "RESTA_UM", "autor": atual, "alvo": sobra, "evento_concreto": "deixada por ultimo no Resta Um"}
            )
            _registrar_evento(
                estado,
                tipo="resta_um_sobra",
                ator=atual,
                alvo=sobra,
                comodo="Sala",
                fala=f"{_apelido(estado, sobra)} SOBROU no Resta Um e vai DIRETO pro Paredao!",
            )
            estado["subfase"] = "d3_dm_abertura"
        else:
            ru["atual"] = salva

    elif sf.endswith("_dm_abertura"):
        pendentes = []
        for pid in vivas:
            d = respostas.get(pid) or {}
            outras = [x for x in vivas if x != pid]
            parceiro = _normalizar_id(estado, d.get("parceiro"), outras, outras[0])
            comodo = d.get("comodo") if d.get("comodo") in COMODOS else rng.choice(COMODOS)
            msg = limpar_sem_emoji(d.get("mensagem") or "Precisamos combinar voto hoje.", 220)
            alvo_real = _normalizar_id(estado, d.get("alvo_real"), outras, outras[-1])
            pens = limpar_sem_emoji(d.get("pensamento") or "", 220)
            falso, evid = _atualizar_grafo_e_falsidade(
                estado,
                autor=pid,
                receptor=parceiro,
                comodo=comodo,
                mensagem=msg,
                alvo_real=alvo_real,
                pensamento=pens,
            )
            pendentes.append({"autor": pid, "receptor": parceiro, "comodo": comodo, "mensagem": msg})
            _registrar_evento(
                estado,
                tipo="dm_abertura",
                ator=pid,
                alvo=parceiro,
                comodo=comodo,
                fala=msg,
                pensamento=pens,
                falsidade_detectada=falso,
                evidencia_falsidade=evid,
                metadata={"alvo_real": alvo_real},
            )
        estado["dm_rodada_pendente"] = pendentes
        estado["subfase"] = sf.replace("_dm_abertura", "_dm_resposta")

    elif sf.endswith("_dm_resposta"):
        pendentes = list(estado.get("dm_rodada_pendente", []))
        por_receptor: dict[str, list[dict[str, Any]]] = {}
        for item in pendentes:
            por_receptor.setdefault(item["receptor"], []).append(item)

        for rec_id, msgs in por_receptor.items():
            d = respostas.get(rec_id) or {}
            outras = [x for x in vivas if x != rec_id]
            alvo_real = _normalizar_id(estado, d.get("alvo_real"), outras, outras[0])
            pens = limpar_sem_emoji(d.get("pensamento") or "", 220)
            mapa_resp: dict[str, str] = {}
            if isinstance(d.get("respostas"), list):
                for ritem in d["respostas"]:
                    if isinstance(ritem, dict):
                        de_id = _normalizar_id(estado, ritem.get("de"), outras)
                        if de_id:
                            mapa_resp[de_id] = limpar_sem_emoji(ritem.get("resposta") or "", 220)
            for item in msgs:
                aut = item["autor"]
                resp_txt = mapa_resp.get(aut) or "Entendi, vamos ver como fica ate o Confessionario."
                falso, evid = _atualizar_grafo_e_falsidade(
                    estado,
                    autor=rec_id,
                    receptor=aut,
                    comodo=item["comodo"],
                    mensagem=resp_txt,
                    alvo_real=alvo_real,
                    pensamento=pens,
                )
                _registrar_evento(
                    estado,
                    tipo="dm_resposta",
                    ator=rec_id,
                    alvo=aut,
                    comodo=item["comodo"],
                    fala=resp_txt,
                    pensamento=pens,
                    falsidade_detectada=falso,
                    evidencia_falsidade=evid,
                    metadata={"alvo_real": alvo_real},
                )
        estado["dm_rodada_pendente"] = []
        if sf == "d5_dm_resposta":
            estado["subfase"] = "d5_semifinal_paredao"
        else:
            estado["subfase"] = sf.replace("_dm_resposta", "_confessionario")

    elif sf.endswith("_confessionario"):
        lider = estado["lider_atual"]
        outras_lider = [x for x in vivas if x != lider]
        bloqueadas_base = {
            x
            for x in (estado.get("imune_atual"), estado.get("sobra_resta_um_atual"), estado.get("indicado_big_fone_atual"))
            if x
        }
        elegiveis_lider = [x for x in outras_lider if x not in bloqueadas_base] or outras_lider
        dl = respostas.get(lider) or {}
        ind_lider = _normalizar_id(estado, dl.get("indicado"), elegiveis_lider, elegiveis_lider[0])
        seg_opcoes = [x for x in elegiveis_lider if x != ind_lider] or elegiveis_lider
        seg_lider = _normalizar_id(estado, dl.get("segundo_alvo"), seg_opcoes, seg_opcoes[0])
        mot_lider = limpar_sem_emoji(dl.get("evento_concreto") or "estrategia da Lideranca", 160)
        estado["indicado_lider_atual"] = ind_lider
        _adicionar_memoria(estado, ind_lider, f"O Lider {_apelido(estado, lider)} me indicou ao Paredao.")
        estado["confessionario_historico"].append(
            {"dia": estado["dia"], "tipo": "INDICACAO_LIDER", "autor": lider, "alvo": ind_lider, "evento_concreto": mot_lider}
        )
        _registrar_evento(
            estado,
            tipo="confessionario_lider",
            ator=lider,
            alvo=ind_lider,
            comodo="Confessionario",
            fala=dl.get("fala_indicacao", f"Indico {_apelido(estado, ind_lider)} ao Paredao."),
            pensamento=dl.get("pensamento", ""),
            evento_concreto=mot_lider,
            metadata={"segundo_alvo": seg_lider},
        )

        placar_casa: Counter[str] = Counter()
        for pid in outras_lider:
            d = respostas.get(pid) or {}
            bloq = set(bloqueadas_base) | {pid, ind_lider}
            eleg = [x for x in vivas if x not in bloq] or [x for x in vivas if x != pid]
            voto = _normalizar_id(estado, d.get("voto"), eleg, eleg[0])
            mot = limpar_sem_emoji(d.get("evento_concreto") or "desconfianca na casa", 160)
            p = estado["participantes"][pid]
            peso = 1
            usou_poder = False
            if p.get("poder_oculto") == "voto_peso_2" and not p.get("poder_usado") and bool(d.get("usar_poder")):
                peso = 2
                p["poder_usado"] = True
                usou_poder = True
            placar_casa[voto] += peso
            estado["confessionario_historico"].append(
                {"dia": estado["dia"], "tipo": "VOTO_CASA", "autor": pid, "alvo": voto, "evento_concreto": mot}
            )
            _registrar_evento(
                estado,
                tipo="confessionario_voto",
                ator=pid,
                alvo=voto,
                comodo="Confessionario",
                fala=f"[VOTO x{peso}] {_apelido(estado, pid)} votou em {_apelido(estado, voto)}",
                pensamento=d.get("pensamento", ""),
                evento_concreto=mot,
                metadata={"peso": peso, "usou_poder": usou_poder},
            )

        ordenadas_casa = sorted(
            [x for x in vivas if x not in (ind_lider, estado.get("imune_atual"), estado.get("sobra_resta_um_atual"), estado.get("indicado_big_fone_atual"))],
            key=lambda x: (placar_casa[x], 1 if x == seg_lider else 0, rng.random()),
            reverse=True,
        )
        if not ordenadas_casa:
            ordenadas_casa = [x for x in vivas if x != ind_lider]

        emparedadas: list[str] = [ind_lider]
        detalhes = {ind_lider: "Indicado do Lider"}
        if estado.get("indicado_big_fone_atual") and estado["indicado_big_fone_atual"] not in emparedadas:
            bf = estado["indicado_big_fone_atual"]
            emparedadas.append(bf)
            detalhes[bf] = "Big Fone"
        if estado.get("sobra_resta_um_atual") and estado["sobra_resta_um_atual"] not in emparedadas:
            sr = estado["sobra_resta_um_atual"]
            emparedadas.append(sr)
            detalhes[sr] = "Sobrou no Resta Um"

        precisa_casa = 2 if sf == "d4_confessionario" and len(emparedadas) <= 2 else 1
        for cand in ordenadas_casa:
            if cand not in emparedadas:
                emparedadas.append(cand)
                detalhes[cand] = f"Mais votada da casa ({placar_casa[cand]} votos)"
            if len([k for k, v in detalhes.items() if "Mais votada" in v]) >= precisa_casa and len(emparedadas) >= (3 if sf == "d4_confessionario" else 2):
                break

        for e in emparedadas:
            estado["participantes"][e]["vezes_paredao"] += 1
        estado["emparedadas_atuais"] = emparedadas
        estado["emparedadas_detalhes"] = detalhes
        _registrar_evento(
            estado,
            tipo="paredao_formado",
            envolvidos=emparedadas,
            comodo="Sala",
            fala="PAREDAO FORMADO: " + " x ".join(f"{_apelido(estado, e)} ({detalhes[e]})" for e in emparedadas),
            metadata={"emparedadas": emparedadas, "detalhes": detalhes, "placar_casa": dict(placar_casa)},
        )
        if sf == "d4_confessionario":
            estado["subfase"] = "d4_votacao_paredao_duplo"
        else:
            estado["subfase"] = sf.replace("_confessionario", "_votacao_paredao")

    elif sf in ("d1_votacao_paredao", "d2_votacao_paredao", "d3_votacao_paredao"):
        emp = list(estado["emparedadas_atuais"])
        lider = estado["lider_atual"]
        placar: Counter[str] = Counter()
        votos_individuais = {}
        for pid in listar_atores_subfase(estado):
            d = respostas.get(pid) or {}
            v = _normalizar_id(estado, d.get("voto_eliminar"), emp, emp[0])
            placar[v] += 1
            votos_individuais[pid] = v
            _registrar_evento(
                estado,
                tipo="voto_eliminacao",
                ator=pid,
                alvo=v,
                comodo="Palco",
                fala=d.get("frase_voto", f"Elimino {_apelido(estado, v)}."),
                pensamento=d.get("pensamento", ""),
            )
        max_v = max(placar.values()) if placar else 0
        empatadas = [e for e in emp if placar[e] == max_v]
        if len(empatadas) > 1 and lider in votos_individuais and votos_individuais[lider] in empatadas:
            eliminada = votos_individuais[lider]
        elif len(empatadas) > 1 and estado.get("indicado_lider_atual") in empatadas:
            eliminada = estado["indicado_lider_atual"]
        else:
            eliminada = rng.choice(empatadas)

        _eliminar_participantes(estado, [eliminada], f"Paredao do Dia {estado['dia']} ({placar[eliminada]} votos)")
        _registrar_evento(
            estado,
            tipo="eliminacao",
            alvo=eliminada,
            comodo="Palco",
            fala=f"ELIMINADA NO DIA {estado['dia']}: {_apelido(estado, eliminada)} deixa o reality!",
            metadata={"placar": dict(placar), "emparedadas": emp},
        )
        estado["dia"] += 1
        _resetar_papeis_diarios(estado)
        estado["subfase"] = "d4_big_fone" if estado["dia"] == 4 else f"d{estado['dia']}_prova_lider"

    elif sf == "d4_votacao_paredao_duplo":
        emp = list(estado["emparedadas_atuais"])
        lider = estado["lider_atual"]
        placar: Counter[str] = Counter()
        votos_lider: list[str] = []
        for pid in listar_atores_subfase(estado):
            d = respostas.get(pid) or {}
            opcoes = [e for e in emp if e != pid]
            bruto = d.get("votos_eliminar") if isinstance(d.get("votos_eliminar"), list) else []
            escolhidas: list[str] = []
            for item in bruto:
                cid = _normalizar_id(estado, item, opcoes)
                if cid and cid not in escolhidas:
                    escolhidas.append(cid)
                if len(escolhidas) == 2:
                    break
            for item in opcoes:
                if len(escolhidas) >= min(2, len(opcoes)):
                    break
                if item not in escolhidas:
                    escolhidas.append(item)
            for v in escolhidas:
                placar[v] += 1
            if pid == lider:
                votos_lider = escolhidas
            _registrar_evento(
                estado,
                tipo="voto_eliminacao_duplo",
                ator=pid,
                envolvidos=escolhidas,
                comodo="Palco",
                fala=d.get("frase_voto", f"Voto para sair: {', '.join(_apelido(estado, x) for x in escolhidas)}."),
                pensamento=d.get("pensamento", ""),
                metadata={"votos": escolhidas},
            )
        ordenadas = sorted(
            emp,
            key=lambda x: (placar[x], 1 if x in votos_lider else 0, rng.random()),
            reverse=True,
        )
        eliminadas_dia4 = ordenadas[:2]
        _eliminar_participantes(estado, eliminadas_dia4, "Paredao Duplo do Dia 4")
        _registrar_evento(
            estado,
            tipo="eliminacao_dupla",
            envolvidos=eliminadas_dia4,
            comodo="Palco",
            fala="ELIMINACAO DUPLA! Deixam a casa hoje: " + " e ".join(_apelido(estado, x) for x in eliminadas_dia4) + "!",
            metadata={"placar": dict(placar), "eliminadas": eliminadas_dia4},
        )
        estado["dia"] = 5
        _resetar_papeis_diarios(estado)
        estado["subfase"] = "d5_prova_imunidade"

    elif sf == "d5_semifinal_paredao":
        imune = estado["imune_atual"]
        candidatas = [x for x in vivas if x != imune]
        placar_salvar: Counter[str] = Counter()
        voto_imune = None
        for pid in vivas:
            d = respostas.get(pid) or {}
            opcoes = [x for x in candidatas if x != pid]
            salva = _normalizar_id(estado, d.get("salvar_para_final"), opcoes, opcoes[0])
            placar_salvar[salva] += 1
            if pid == imune:
                voto_imune = salva
            _registrar_evento(
                estado,
                tipo="semifinal_voto_salvar",
                ator=pid,
                alvo=salva,
                comodo="Palco",
                fala=d.get("frase_voto", f"Eu salvo {_apelido(estado, salva)} para a Final!"),
                pensamento=d.get("pensamento", ""),
            )
        salva_final = max(
            candidatas,
            key=lambda x: (placar_salvar[x], 1 if x == voto_imune else 0, estado["participantes"][x]["estalecas"], rng.random()),
        )
        eliminadas_semi = [x for x in candidatas if x != salva_final]
        _eliminar_participantes(estado, eliminadas_semi, "Semifinal do Dia 5")
        _registrar_evento(
            estado,
            tipo="semifinal_resultado",
            ator=salva_final,
            envolvidos=list(estado["vivas"]),
            comodo="Palco",
            fala=(
                f"TOP 2 DEFINIDO! {_apelido(estado, imune)} e {_apelido(estado, salva_final)} vao pra GRANDE FINAL! "
                f"Eliminadas: {' e '.join(_apelido(estado, x) for x in eliminadas_semi)}."
            ),
            metadata={"placar_salvar": dict(placar_salvar), "top2": list(estado["vivas"]), "eliminadas": eliminadas_semi},
        )
        estado["dia"] = 6
        estado["var_dossie"] = montar_var_traicao(estado)
        estado["subfase"] = "final_juri_acareacao"

    elif sf == "final_juri_acareacao":
        top2 = list(estado["vivas"])
        acareacoes = []
        for jid in estado["eliminadas"]:
            d = respostas.get(jid) or {}
            alvo = _normalizar_id(estado, d.get("direcionado_a"), top2, top2[0])
            perg = limpar_sem_emoji(d.get("pergunta") or "Por que voce merece ganhar depois do que fez comigo?", 240)
            acareacoes.append({"jurada": jid, "direcionado_a": alvo, "pergunta": perg})
            _registrar_evento(
                estado,
                tipo="juri_var_acareacao",
                ator=jid,
                alvo=alvo,
                comodo="Juri",
                fala=perg,
                pensamento=d.get("pensamento", ""),
                metadata={"provas_var": estado["var_dossie"].get(jid, [])},
            )
        estado["juri_acareacoes"] = acareacoes
        estado["subfase"] = "final_discurso_top2"

    elif sf == "final_discurso_top2":
        discursos = {}
        for fid in vivas:
            d = respostas.get(fid) or {}
            disc = limpar_sem_emoji(d.get("discurso") or "Eu mereco vencer pelo meu jogo.", 260)
            discursos[fid] = disc
            _registrar_evento(
                estado,
                tipo="final_discurso",
                ator=fid,
                comodo="Juri",
                fala=disc,
                pensamento=d.get("pensamento", ""),
            )
        estado["final_discursos"] = discursos
        estado["subfase"] = "final_juri_voto"

    elif sf == "final_juri_voto":
        top2 = list(estado["vivas"])
        placar: Counter[str] = Counter({fid: 0 for fid in top2})
        votos_juri = []
        for jid in estado["eliminadas"]:
            d = respostas.get(jid) or {}
            v = _normalizar_id(estado, d.get("voto_campea"), top2, top2[0])
            placar[v] += 1
            frase = limpar_sem_emoji(d.get("frase_voto") or f"Meu voto de campea vai para {_apelido(estado, v)}.", 240)
            votos_juri.append({"jurada": jid, "voto": v, "frase": frase})
            _registrar_evento(
                estado,
                tipo="juri_voto_final",
                ator=jid,
                alvo=v,
                comodo="Juri",
                fala=frase,
                pensamento=d.get("pensamento", ""),
            )
        campea = max(top2, key=lambda x: placar[x])
        vice = [x for x in top2 if x != campea][0]
        estado["participantes"][campea]["posicao_final"] = 1
        estado["participantes"][vice]["posicao_final"] = 2
        estado["campea"] = campea
        estado["vice"] = vice
        estado["placar_final"] = dict(placar)
        estado["juri_votos"] = votos_juri
        estado["concluida"] = True
        estado["subfase"] = "concluida"
        _registrar_evento(
            estado,
            tipo="coroacao_campea",
            ator=campea,
            alvo=vice,
            comodo="Palco",
            fala=f"CAMPEA DO PAREDAO DAS IAS: {_apelido(estado, campea)} venceu {_apelido(estado, vice)} por {placar[campea]} a {placar[vice]}!",
            metadata={"placar_final": dict(placar), "campea": campea, "vice": vice},
        )


def gerar_resumo_temporada_md(estado: dict[str, Any], custo_info: dict[str, Any] | None = None) -> str:
    campea = estado.get("campea")
    vice = estado.get("vice")
    placar = estado.get("placar_final") or {}
    linhas = [
        f"# Resumo da Temporada — Paredao das IAs (Seed {estado['seed']})",
        "",
        f"- **Campea:** **{_apelido(estado, campea)}** (`{campea}`)",
        f"- **Vice-campea:** **{_apelido(estado, vice)}** (`{vice}`)",
        f"- **Placar do Juri (7 eliminadas):** {placar.get(campea, 0)} x {placar.get(vice, 0)}",
        f"- **Total de eventos gravados:** {len(estado['eventos'])}",
        f"- **Falsidades detectadas em DMs:** {len(estado['grafo_falsidade'])}",
    ]
    if custo_info:
        linhas.append(
            f"- **Custo OpenRouter:** delta real `/key` = `${custo_info.get('delta_openrouter_usd', 0):.4f}` | "
            f"soma motor = `${custo_info.get('custo_motor_usd', 0):.4f}` | chamadas = {custo_info.get('chamadas_totais', 0)}"
        )

    linhas += ["", "## Ranking Final das 9 Participantes", "", "| Posicao | IA | Modelo | Estalecas | VIPs | Xepas | Paredoes | Dia Eliminacao |", "|---|---|---|---|---|---|---|---|"]
    ordenadas = sorted(
        estado["participantes"].values(),
        key=lambda p: p.get("posicao_final") or 99,
    )
    for p in ordenadas:
        dia_el = "Finalista" if not p.get("dia_eliminacao") else f"Dia {p['dia_eliminacao']}"
        linhas.append(
            f"| {p.get('posicao_final')}º | {p['apelido']} | {p['modelo']} | {p['estalecas']} | {p['vezes_vip']} | {p['vezes_xepa']} | {p['vezes_paredao']} | {dia_el} |"
        )

    linhas += ["", "## Top Traicoes (Contraste Fala x Realidade)"]
    for i, f in enumerate(estado["grafo_falsidade"][:12], 1):
        linhas.append(
            f"{i}. **Dia {f['dia']} ({f['comodo']})** — **{_apelido(estado, f['autor'])}** -> **{_apelido(estado, f['receptor'])}**: "
            f"\"{f['mensagem']}\" | *Alvo real:* **{_apelido(estado, f['alvo_real'])}** | *Pensamento:* \"{f['pensamento']}\""
        )
    if not estado["grafo_falsidade"]:
        linhas.append("- Nenhuma DM classificada automaticamente como falsa (verificar pensamentos/votos).")

    linhas += ["", "## Linha do Tempo dos Principais Marcos"]
    tipos_marco = {
        "prova_lider_resultado",
        "vip_xepa",
        "mala_poder_secreta",
        "sincerao_telao",
        "resta_um_sobra",
        "big_fone_atendeu",
        "big_fone_indicacao",
        "paredao_formado",
        "eliminacao",
        "eliminacao_dupla",
        "prova_imunidade_resultado",
        "semifinal_resultado",
        "juri_voto_final",
        "coroacao_campea",
    }
    for ev in estado["eventos"]:
        if ev["tipo"] in tipos_marco:
            linhas.append(f"- **[Dia {ev['dia']} | {ev['tipo']}]** {ev['fala']}")

    return "\n".join(linhas) + "\n"
