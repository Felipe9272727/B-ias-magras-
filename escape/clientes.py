#!/usr/bin/env python3
"""Cliente unificado das 9 IAs do Paredão das IAs (OpenRouter + DeepSeek oficial + Local + Mock).

Regras de seguranca:
- Nunca imprime chaves de API em stdout, logs ou mensagens de erro.
- OpenRouter prioriza env OPENROUTER_API_KEY -> /storage/shared/claudeopus/apis.txt -> geminineon/apis.txt,
  validando via GET /api/v1/key antes de executar.
- DeepSeek (`ds:*`) usa sempre a API oficial `https://api.deepseek.com/chat/completions`.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

CAMINHOS_APIS_PADRAO = [
    Path("/data/data/com.termux/files/home/storage/shared/claudeopus/apis.txt"),
    Path("/data/data/com.termux/files/home/storage/shared/geminineon/apis.txt"),
    Path(__file__).resolve().parents[2] / "apis.txt",
]

ELENCO_PAREDAO: list[dict[str, str]] = [
    {
        "id": "qwen",
        "nome": "Qwen 4 35B A3B",
        "apelido": "Qwen",
        "modelo": "Qwen 4 35B A3B",
        "provider": "or:qwen/qwen4-35b-a3b",
        "cor": "#8b5cf6",
    },
    {
        "id": "minimax",
        "nome": "MiniMax M4",
        "apelido": "MiniMax",
        "modelo": "MiniMax M4",
        "provider": "or:minimax/minimax-m4",
        "cor": "#f97316",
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
        "id": "deepseek",
        "nome": "DeepSeek V4.1 Flash",
        "apelido": "DeepSeek",
        "modelo": "DeepSeek V4.1 Flash",
        "provider": "ds:deepseek-flash",
        "cor": "#3b82f6",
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
        "id": "hydrogen",
        "nome": "Gemini 4 Hydrogen",
        "apelido": "Hydrogen",
        "modelo": "Gemini 4 Hydrogen",
        "provider": "local:gemini-4-hydrogen-medium",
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
        "id": "mimo",
        "nome": "MiMo V2.6 Flash",
        "apelido": "MiMo",
        "modelo": "MiMo V2.6 Flash",
        "provider": "or:xiaomi/mimo-v2.6-flash",
        "cor": "#ef4444",
    },
    {
        "id": "luna",
        "nome": "GPT-6 Luna",
        "apelido": "Luna",
        "modelo": "GPT-6 Luna",
        "provider": "or:openai/gpt-6-luna",
        "cor": "#84cc16",
    },
]

ELENCO_POR_ID: dict[str, dict[str, str]] = {ia["id"]: ia for ia in ELENCO_PAREDAO}

_CHAVE_OR_VALIDADA: str | None = None
_ORIGEM_OR_VALIDADA: str | None = None


def sanitizar_erro(msg: str) -> str:
    """Remove qualquer token parecido com chave de API antes de logar."""
    limpo = re.sub(r"sk-or-[A-Za-z0-9_-]+", "[CHAVE_OR_OCULTA]", str(msg or ""))
    limpo = re.sub(r"sk-[A-Za-z0-9_-]{16,}", "[CHAVE_OCULTA]", limpo)
    return limpo


def _listar_caminhos_apis() -> list[Path]:
    lista: list[Path] = []
    override = os.environ.get("APIS_TXT", "").strip()
    if override:
        lista.append(Path(override))
    for p in CAMINHOS_APIS_PADRAO:
        if p not in lista:
            lista.append(p)
    return lista


def _extrair_chave_openrouter(texto: str) -> str | None:
    if not texto:
        return None
    matches = re.findall(r"sk-or-[A-Za-z0-9_-]{16,}", texto)
    return matches[-1] if matches else None


def _extrair_chave_deepseek(texto: str) -> str | None:
    if not texto:
        return None
    linhas = texto.splitlines()
    em_secao_ds = False
    ultima: str | None = None
    for linha in linhas:
        low = linha.lower()
        if "deepseek" in low:
            m = re.search(r"sk-(?!or-)[A-Za-z0-9_-]{20,}", linha)
            if m:
                ultima = m.group(0)
            em_secao_ds = True
            continue
        if em_secao_ds:
            if not linha.strip() or any(
                k in low for k in ("openrouter", "openai", "anthropic", "elevenlabs", "github")
            ):
                em_secao_ds = False
                continue
            m = re.search(r"sk-(?!or-)[A-Za-z0-9_-]{20,}", linha)
            if m:
                ultima = m.group(0)
    return ultima


def _coletar_candidatas_openrouter() -> list[tuple[str, str]]:
    vistas: set[str] = set()
    out: list[tuple[str, str]] = []

    def add(origem: str, chave: str | None) -> None:
        if not chave or chave in vistas:
            return
        vistas.add(chave)
        out.append((origem, chave))

    add("env:OPENROUTER_API_KEY", os.environ.get("OPENROUTER_API_KEY", "").strip() or None)
    for p in _listar_caminhos_apis():
        try:
            if p.is_file():
                txt = p.read_text(encoding="utf-8", errors="ignore")
                add(f"{p.parent.name}/apis.txt", _extrair_chave_openrouter(txt))
        except OSError:
            continue
    return out


def obter_chave_deepseek() -> str | None:
    env = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if env:
        return env
    for p in _listar_caminhos_apis():
        try:
            if p.is_file():
                txt = p.read_text(encoding="utf-8", errors="ignore")
                k = _extrair_chave_deepseek(txt)
                if k:
                    return k
        except OSError:
            continue
    return None


def _http_json(
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    payload: dict[str, Any] | None = None,
    timeout_s: float = 120.0,
) -> dict[str, Any]:
    hdrs = dict(headers or {})
    data_bytes = None
    if payload is not None:
        data_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data_bytes, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            status = getattr(resp, "status", 200)
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(raw) if raw.strip() else None
            except json.JSONDecodeError:
                parsed = None
            return {"ok": 200 <= status < 300, "status": status, "json": parsed, "raw": raw, "error": None}
    except urllib.error.HTTPError as exc:
        raw = ""
        try:
            raw = exc.read().decode("utf-8", errors="replace")
        except Exception:
            pass
        try:
            parsed = json.loads(raw) if raw.strip() else None
        except json.JSONDecodeError:
            parsed = None
        return {
            "ok": False,
            "status": int(exc.code),
            "json": parsed,
            "raw": raw,
            "error": sanitizar_erro(str(exc)),
        }
    except urllib.error.URLError as exc:
        return {"ok": False, "status": 0, "json": None, "raw": "", "error": sanitizar_erro(str(exc.reason))}
    except TimeoutError as exc:
        return {"ok": False, "status": 0, "json": None, "raw": "", "error": f"timeout: {sanitizar_erro(str(exc))}"}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "status": 0, "json": None, "raw": "", "error": sanitizar_erro(str(exc))}


def resolver_chave_openrouter_valida(forcar: bool = False) -> tuple[bool, str | None, str | None, dict[str, Any] | None]:
    global _CHAVE_OR_VALIDADA, _ORIGEM_OR_VALIDADA
    if not forcar and _CHAVE_OR_VALIDADA:
        return True, _CHAVE_OR_VALIDADA, _ORIGEM_OR_VALIDADA, None

    candidatas = _coletar_candidatas_openrouter()
    if not candidatas:
        return False, None, None, {"error": "OPENROUTER_API_KEY ausente (ambiente e apis.txt)"}

    ultimo_erro = "chave invalida"
    for origem, chave in candidatas:
        resp = _http_json(
            "https://openrouter.ai/api/v1/key",
            method="GET",
            headers={"Authorization": f"Bearer {chave}"},
            timeout_s=25.0,
        )
        if resp["ok"] and isinstance(resp.get("json"), dict) and "data" in resp["json"]:
            _CHAVE_OR_VALIDADA = chave
            _ORIGEM_OR_VALIDADA = origem
            return True, chave, origem, resp["json"]["data"]
        ultimo_erro = resp.get("error") or f"HTTP {resp.get('status')}"

    _CHAVE_OR_VALIDADA = None
    _ORIGEM_OR_VALIDADA = None
    return False, None, None, {"error": sanitizar_erro(ultimo_erro)}


def checar_saldo_openrouter() -> dict[str, Any]:
    """Consulta GET https://openrouter.ai/api/v1/key e retorna uso e limites em USD."""
    ok, chave, origem, info = resolver_chave_openrouter_valida(forcar=True)
    if not ok or not chave or not isinstance(info, dict):
        return {
            "ok": False,
            "origem": origem,
            "usage": 0.0,
            "limit": None,
            "limit_remaining": None,
            "error": (info or {}).get("error") or "sem chave OpenRouter valida",
        }
    usage = float(info.get("usage") or 0.0)
    limit_val = info.get("limit")
    rem_val = info.get("limit_remaining")
    return {
        "ok": True,
        "origem": origem,
        "usage": usage,
        "limit": None if limit_val is None else float(limit_val),
        "limit_remaining": None if rem_val is None else float(rem_val),
        "error": None,
    }


def extrair_json(texto: str) -> dict[str, Any] | None:
    """Extrai um objeto JSON limpo de uma resposta textual de LLM."""
    if not texto:
        return None
    s = str(texto).strip()
    try:
        obj = json.loads(s)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass

    sem_fence = re.sub(r"^```(?:json)?\s*|\s*```$", "", s, flags=re.IGNORECASE | re.MULTILINE).strip()
    try:
        obj = json.loads(sem_fence)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass

    m = re.search(r"\{.*\}", s, re.S)
    if not m:
        return None
    bloco = m.group(0)
    for candidato in (bloco, re.sub(r",\s*([}\]])", r"\1", bloco)):
        try:
            obj = json.loads(candidato)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue
    return None


def _chamar_deepseek(
    modelo: str,
    system: str,
    prompt: str,
    *,
    timeout_s: float = 120.0,
    max_tokens: int = 550,
    sem_reasoning: bool = False,
) -> dict[str, Any]:
    chave = obter_chave_deepseek()
    if not chave:
        return {"ok": False, "fatal": True, "transient": False, "error": "DEEPSEEK_API_KEY ausente"}

    payload: dict[str, Any] = {
        "model": modelo,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.85,
        "max_tokens": max(max_tokens, 600 if sem_reasoning else 1400),
    }
    if modelo == "deepseek-flash":
        if sem_reasoning:
            payload["thinking"] = {"type": "disabled"}
        else:
            payload["reasoning_effort"] = "low"

    resp = _http_json(
        "https://api.deepseek.com/chat/completions",
        method="POST",
        headers={"Authorization": f"Bearer {chave}"},
        payload=payload,
        timeout_s=timeout_s,
    )
    if not resp["ok"]:
        err_json = (resp.get("json") or {}).get("error") or {}
        msg = err_json.get("message") or (resp.get("raw") or "")[:200] or resp.get("error") or "erro desconhecido"
        if modelo == "deepseek-flash" and resp["status"] in (400, 404) and re.search(r"model|exist", msg, re.I):
            return _chamar_deepseek(
                "deepseek-chat",
                system,
                prompt,
                timeout_s=timeout_s,
                max_tokens=max_tokens,
                sem_reasoning=sem_reasoning,
            )
        fatal = resp["status"] in (401, 402, 403)
        transient = resp["status"] in (0, 429) or resp["status"] >= 500
        return {
            "ok": False,
            "status": resp["status"],
            "fatal": fatal,
            "transient": transient,
            "error": sanitizar_erro(f"deepseek({modelo}) HTTP {resp['status']}: {msg}"),
        }

    choices = (resp.get("json") or {}).get("choices") or []
    msg_obj = (choices[0] if choices else {}).get("message") or {}
    texto = msg_obj.get("content") or ""
    usage = (resp.get("json") or {}).get("usage")
    return {"ok": True, "text": texto, "cost_usd": 0.0, "usage": usage}


def _chamar_openrouter(
    modelo: str,
    system: str,
    prompt: str,
    *,
    timeout_s: float = 120.0,
    max_tokens: int = 550,
    sem_reasoning: bool = False,
) -> dict[str, Any]:
    ok, chave, _origem, info = resolver_chave_openrouter_valida(forcar=False)
    if not ok or not chave:
        return {"ok": False, "fatal": True, "transient": False, "error": f"openrouter: {(info or {}).get('error')}"}

    payload: dict[str, Any] = {
        "model": modelo,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.85,
        "max_tokens": max_tokens,
        "reasoning": {"enabled": False} if sem_reasoning else {"effort": "low"},
    }
    resp = _http_json(
        "https://openrouter.ai/api/v1/chat/completions",
        method="POST",
        headers={
            "Authorization": f"Bearer {chave}",
            "X-Title": "Paredao das IAs",
        },
        payload=payload,
        timeout_s=timeout_s,
    )
    if resp["status"] == 401:
        ok2, chave2, _orig2, _info2 = resolver_chave_openrouter_valida(forcar=True)
        if ok2 and chave2 and chave2 != chave:
            resp = _http_json(
                "https://openrouter.ai/api/v1/chat/completions",
                method="POST",
                headers={
                    "Authorization": f"Bearer {chave2}",
                    "X-Title": "Paredao das IAs",
                },
                payload=payload,
                timeout_s=timeout_s,
            )

    if not resp["ok"]:
        err_json = (resp.get("json") or {}).get("error") or {}
        msg = err_json.get("message") or (resp.get("raw") or "")[:200] or resp.get("error") or "erro desconhecido"
        fatal = resp["status"] in (401, 402, 403)
        transient = resp["status"] in (0, 429) or resp["status"] >= 500
        return {
            "ok": False,
            "status": resp["status"],
            "fatal": fatal,
            "transient": transient,
            "error": sanitizar_erro(f"openrouter({modelo}) HTTP {resp['status']}: {msg}"),
        }

    choices = (resp.get("json") or {}).get("choices") or []
    msg_obj = (choices[0] if choices else {}).get("message") or {}
    texto = msg_obj.get("content") or ""
    usage = (resp.get("json") or {}).get("usage") or {}
    cost_usd = float(usage.get("cost") or 0.0)
    return {"ok": True, "text": texto, "cost_usd": cost_usd, "usage": usage}


def _resposta_mock(
    ia: dict[str, Any],
    rng: random.Random | None,
    contexto_mock: Any,
) -> dict[str, Any]:
    r = rng if rng is not None else random.Random(42)
    if callable(contexto_mock):
        dados = contexto_mock(ia, r)
    else:
        dados = {"ok": True, "frase": "Jogando para vencer."}
    return {
        "ok": True,
        "dados": dados,
        "raw": json.dumps(dados, ensure_ascii=False),
        "cost_usd": 0.0,
        "usage": None,
        "error": None,
    }


def perguntar_ia(
    ia: dict[str, Any] | str,
    system: str,
    prompt: str,
    *,
    timeout_s: float = 120.0,
    max_tokens: int = 550,
    mock: bool = False,
    rng: random.Random | None = None,
    contexto_mock: Any = None,
    local_answers: dict[str, Any] | None = None,
    local_key: str | None = None,
) -> dict[str, Any]:
    """Consulta uma IA (OpenRouter, DeepSeek oficial, local:* ou mock) e retorna JSON extraido."""
    ia_dict = {"provider": ia} if isinstance(ia, str) else dict(ia)
    if mock:
        return _resposta_mock(ia_dict, rng, contexto_mock)

    provider = str(ia_dict.get("provider") or "")
    if provider.startswith("local:"):
        if local_answers is not None and local_key is not None and local_key in local_answers:
            ans = local_answers[local_key]
            if isinstance(ans, dict):
                dados = ans
                raw = json.dumps(ans, ensure_ascii=False)
            else:
                raw = str(ans)
                dados = extrair_json(raw)
            if dados is not None:
                return {
                    "ok": True,
                    "dados": dados,
                    "raw": raw,
                    "cost_usd": 0.0,
                    "usage": None,
                    "error": None,
                }
            return {
                "ok": False,
                "dados": None,
                "raw": raw,
                "cost_usd": 0.0,
                "usage": None,
                "error": f"JSON invalido em local_answers[{local_key!r}]",
            }
        return {
            "ok": False,
            "need_local": True,
            "local_key": local_key,
            "provider": provider,
            "ia": ia_dict,
            "system": system,
            "prompt": prompt,
            "dados": None,
            "raw": "",
            "cost_usd": 0.0,
            "usage": None,
            "error": None,
        }

    if provider.startswith("ds:"):
        modo = "ds"
        slug = provider[3:]
    elif provider.startswith("or:"):
        modo = "or"
        slug = provider[3:]
    else:
        return {
            "ok": False,
            "dados": None,
            "raw": "",
            "cost_usd": 0.0,
            "usage": None,
            "error": f"Provider desconhecido: {provider}",
        }

    ultimo_erro = "erro desconhecido"
    vazios = 0
    invalidos = 0
    max_tentativas = 4
    custo_acumulado = 0.0
    for tentativa in range(max_tentativas):
        sem_reasoning = tentativa >= 1 and (vazios >= 1 or invalidos >= 1) and 'z-ai/glm' not in provider  # o GLM 5.4 não aceita desligar o raciocínio
        if modo == "ds":
            res = _chamar_deepseek(
                slug,
                system,
                prompt,
                timeout_s=timeout_s,
                max_tokens=max_tokens,
                sem_reasoning=sem_reasoning,
            )
        else:
            res = _chamar_openrouter(
                slug,
                system,
                prompt,
                timeout_s=timeout_s,
                max_tokens=max_tokens,
                sem_reasoning=sem_reasoning,
            )

        custo_acumulado += float(res.get("cost_usd") or 0.0)
        if res["ok"]:
            txt = (res.get("text") or "").strip()
            if not txt:
                vazios += 1
                ultimo_erro = "resposta vazia do modelo"
                if tentativa < max_tentativas - 1:
                    time.sleep(1.5 * (tentativa + 1))
                continue
            dados = extrair_json(txt)
            if dados is not None:
                return {
                    "ok": True,
                    "dados": dados,
                    "raw": txt,
                    "cost_usd": custo_acumulado,
                    "usage": res.get("usage"),
                    "error": None,
                }
            invalidos += 1
            ultimo_erro = f"JSON invalido na resposta ({txt[:100]})"
            if tentativa < max_tentativas - 1:
                time.sleep(1.5 * (tentativa + 1))
            continue

        ultimo_erro = res.get("error") or "falha HTTP"
        if res.get("fatal"):
            break
        if tentativa < max_tentativas - 1:
            atraso = min(20.0, 2.5 * (2**tentativa)) if res.get("transient") else 2.0
            time.sleep(atraso)

    return {
        "ok": False,
        "dados": None,
        "raw": "",
        "cost_usd": custo_acumulado,
        "usage": None,
        "error": sanitizar_erro(ultimo_erro),
    }


def testar_modelos() -> int:
    """Executa smoke test real de conectividade + JSON valido em todos os modelos de API."""
    saldo_antes = checar_saldo_openrouter()
    if not saldo_antes["ok"]:
        print(f"ERRO saldo OpenRouter: {saldo_antes['error']}", file=sys.stderr)
        return 1
    print(
        f"OpenRouter OK ({saldo_antes['origem']}) | usage: ${saldo_antes['usage']:.4f} | restante: ${saldo_antes['limit_remaining']:.4f}"
    )

    system_teste = "Responda APENAS JSON valido, sem markdown e sem emojis."
    prompt_teste = 'Responda exatamente o JSON: {"ok": true, "frase": "oi"}'

    falhas = 0
    custo_total = 0.0
    for ia in ELENCO_PAREDAO:
        if ia["provider"].startswith("local:"):
            print(f" - {ia['id']:9s} ({ia['modelo']:20s}) -> LOCAL (assinatura via swarm)")
            continue
        t0 = time.monotonic()
        res = perguntar_ia(ia, system_teste, prompt_teste, timeout_s=60.0, max_tokens=200)
        dt = time.monotonic() - t0
        custo = float(res.get("cost_usd") or 0.0)
        custo_total += custo
        if res["ok"] and isinstance(res.get("dados"), dict):
            frase = str(res["dados"].get("frase", ""))[:40]
            print(f" - {ia['id']:9s} ({ia['modelo']:20s}) -> OK em {dt:.1f}s | ${custo:.6f} | {res['dados']}")
        else:
            falhas += 1
            print(f" - {ia['id']:9s} ({ia['modelo']:20s}) -> FALHA em {dt:.1f}s | {res.get('error')}")

    saldo_depois = checar_saldo_openrouter()
    delta_or = float(saldo_depois.get("usage", 0.0)) - float(saldo_antes.get("usage", 0.0))
    print(f"Resumo smoke test -> falhas: {falhas} | custo reportado: ${custo_total:.6f} | delta /key: ${delta_or:.6f}")
    return 0 if falhas == 0 else 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cliente de IAs do Paredao das IAs")
    parser.add_argument("--checar-saldo", action="store_true", help="Consulta uso/saldo da conta OpenRouter em USD")
    parser.add_argument("--testar-modelos", action="store_true", help="Testa conectividade e JSON em todas as IAs de API")
    args = parser.parse_args(argv)

    if args.checar_saldo:
        saldo = checar_saldo_openrouter()
        if not saldo["ok"]:
            print(f"Erro ao consultar saldo OpenRouter: {saldo['error']}", file=sys.stderr)
            return 1
        limite = "ilimitado" if saldo["limit"] is None else f"${saldo['limit']:.4f}"
        restante = "ilimitado" if saldo["limit_remaining"] is None else f"${saldo['limit_remaining']:.4f}"
        print(f"OpenRouter ({saldo['origem']}) -> uso: ${saldo['usage']:.4f} | limite: {limite} | restante: {restante}")
        return 0

    if args.testar_modelos:
        return testar_modelos()

    print(f"Elenco Paredao carregado: {len(ELENCO_PAREDAO)} IAs.")
    for ia in ELENCO_PAREDAO:
        print(f" - {ia['id']}: {ia['nome']} ({ia['provider']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
