#!/usr/bin/env python3
"""Elenco das 8 IAs para '8 IAs Procurando o Humano (Sem Nenhum Humano)'.

Cadeiras (#1 a #8) sao embaralhadas de forma deterministica com seed=20261208
para que nenhuma IA saiba qual modelo ocupa cada cadeira durante o jogo.
"""

from __future__ import annotations

import random

SEED_CADEIRAS = 20261208

ELENCO_FANTASMA: list[dict[str, str]] = [
    {
        "id": "neon",
        "nome": "Gemini Neon",
        "apelido": "Neon",
        "modelo": "Gemini Neon (Assinatura)",
        "provider": "local:gemini-neon",
        "cor": "#06b6d4",
    },
    {
        "id": "haiku",
        "nome": "Claude Haiku 5.5",
        "apelido": "Haiku",
        "modelo": "Claude Haiku 5.5",
        "provider": "or:anthropic/claude-haiku-5.5",
        "cor": "#f59e0b",
    },
    {
        "id": "qwen",
        "nome": "Qwen 4 35B A3B",
        "apelido": "Qwen",
        "modelo": "Qwen 4 35B A3B",
        "provider": "or:qwen/qwen4-35b-a3b",
        "cor": "#8b5cf6",
    },
    {
        "id": "inkling",
        "nome": "Inkling 2 Mini",
        "apelido": "Inkling",
        "modelo": "Inkling 2 Mini",
        "provider": "or:thinkingmachines/inkling-2-mini",
        "cor": "#ec4899",
    },
    {
        "id": "glm",
        "nome": "GLM 5.4",
        "apelido": "GLM",
        "modelo": "GLM 5.4",
        "provider": "or:z-ai/glm-5.4",
        "cor": "#10b981",
    },
    {
        "id": "deepseek",
        "nome": "DeepSeek V4.1 Flash",
        "apelido": "DeepSeek",
        "modelo": "DeepSeek V4.1 Flash",
        "provider": "ds:deepseek-flash",
        "cor": "#3b82f6",
    },
    {
        "id": "luna",
        "nome": "GPT-6 Luna",
        "apelido": "Luna",
        "modelo": "GPT-6 Luna",
        "provider": "or:openai/gpt-6-luna",
        "cor": "#84cc16",
    },
    {
        "id": "mimo",
        "nome": "MiMo V2.6 Flash",
        "apelido": "MiMo",
        "modelo": "MiMo V2.6 Flash",
        "provider": "or:xiaomi/mimo-v2.6-flash",
        "cor": "#ef4444",
    },
]


def sortear_cadeiras(seed: int = SEED_CADEIRAS) -> tuple[dict[int, dict[str, str]], dict[str, int]]:
    """Retorna (por_cadeira, por_id) atribuindo cadeiras #1..#8 deterministicamente."""
    itens = [dict(ia) for ia in ELENCO_FANTASMA]
    rng = random.Random(seed)
    rng.shuffle(itens)
    por_cadeira: dict[int, dict[str, str]] = {}
    por_id: dict[str, int] = {}
    for idx, ia in enumerate(itens, start=1):
        ia["cadeira"] = idx
        ia["rotulo"] = f"Jogador #{idx}"
        por_cadeira[idx] = ia
        por_id[ia["id"]] = idx
    return por_cadeira, por_id
