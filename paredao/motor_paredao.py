#!/usr/bin/env python3
"""Motor principal do Paredao das IAs (execucao por subfases com checkpoint, OpenRouter, DeepSeek e local:*)."""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

_PAREDAO_DIR = Path(__file__).resolve().parent
if str(_PAREDAO_DIR) not in sys.path:
    sys.path.insert(0, str(_PAREDAO_DIR))

from clientes_paredao import checar_saldo_openrouter, perguntar_ia
from regras_paredao import (
    SYSTEM_PAREDAO,
    criar_estado_inicial,
    gerar_decisao_mock,
    gerar_resumo_temporada_md,
    listar_atores_subfase,
    montar_prompt_subfase,
    resolver_subfase,
)

EXIT_OK = 0
EXIT_ERRO = 1
EXIT_NEED_LOCAL = 2
EXIT_ORCAMENTO = 3


def salvar_json_atomico(caminho: Path, obj: Any) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    tmp = caminho.with_suffix(caminho.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, caminho)


def _reescrever_jsonl(caminho: Path, eventos: list[dict[str, Any]]) -> None:
    tmp = caminho.with_suffix(caminho.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as fh:
        for ev in eventos:
            fh.write(json.dumps(ev, ensure_ascii=False) + "\n")
    os.replace(tmp, caminho)


def _carregar_json_seguro(caminho: Path) -> dict[str, Any] | None:
    if not caminho.is_file():
        return None
    try:
        obj = json.loads(caminho.read_text(encoding="utf-8"))
        return obj if isinstance(obj, dict) else None
    except Exception:
        return None


def _chave_cache_passo(estado: dict[str, Any], pid: str) -> str:
    sf = estado["subfase"]
    extra = ""
    if sf == "d3_resta_um_passo" and estado.get("resta_um_estado"):
        extra = f"_p{len(estado['resta_um_estado']['salvas'])}"
    return f"d{estado['dia']}_{sf}{extra}_{pid}"


def _consultar_ator(
    estado: dict[str, Any],
    pid: str,
    *,
    mock: bool,
    local_answers: dict[str, Any],
    forcado_local_ids: set[str] | None = None,
) -> dict[str, Any]:
    part = dict(estado["participantes"][pid])
    eh_local_forcado = bool(forcado_local_ids and pid in forcado_local_ids)
    if eh_local_forcado:
        part["provider"] = "local:test"
    lkey = _chave_cache_passo(estado, pid)
    prompt = montar_prompt_subfase(estado, pid)
    rng = random.Random(estado["seed"] * 1009 + estado["dia"] * 79 + len(estado["eventos"]) * 13 + hash(pid) % 997)

    # Em modo mock, todos usam mock a menos que forcado_local_ids peca ciclo local real.
    usar_mock = mock and not eh_local_forcado
    res = perguntar_ia(
        part,
        SYSTEM_PAREDAO,
        prompt,
        timeout_s=120.0,
        max_tokens=1200,
        mock=usar_mock,
        rng=rng,
        contexto_mock=(lambda _ia, r: gerar_decisao_mock(estado, pid, r)) if usar_mock else None,
        local_answers=local_answers,
        local_key=lkey,
    )
    if res.get("need_local"):
        return {
            "pid": pid,
            "need_local": True,
            "local_req": {
                "local_key": lkey,
                "dia": estado["dia"],
                "fase": estado["subfase"],
                "participante": pid,
                "apelido": part["apelido"],
                "system": SYSTEM_PAREDAO,
                "prompt": prompt,
                "schema_dica": "Responda apenas JSON valido conforme instrucoes no final do prompt, sem markdown e sem emojis.",
            },
            "cost_usd": 0.0,
        }
    if res.get("ok") and isinstance(res.get("dados"), dict):
        return {"pid": pid, "ok": True, "dados": res["dados"], "cost_usd": float(res.get("cost_usd") or 0.0)}

    # Fallback deterministico caso uma IA falhe apos retries para nao travar a temporada.
    fallback = gerar_decisao_mock(estado, pid, rng)
    return {
        "pid": pid,
        "ok": False,
        "fallback": True,
        "erro": res.get("error") or "falha desconhecida",
        "dados": fallback,
        "cost_usd": float(res.get("cost_usd") or 0.0),
    }


def executar_temporada(
    *,
    nome: str,
    seed: int = 101,
    mock: bool = False,
    orcamento: float = 2.50,
    quiet_local: bool = False,
    base_dir: Path | None = None,
    forcado_local_ids: set[str] | None = None,
) -> int:
    raiz = base_dir or (_PAREDAO_DIR / "gravacoes")
    grav_dir = raiz / nome
    grav_dir.mkdir(parents=True, exist_ok=True)

    ckpt_path = grav_dir / "checkpoint.json"
    eventos_path = grav_dir / "eventos.jsonl"
    final_path = grav_dir / "temporada_final.json"
    resumo_path = grav_dir / "resumo_temporada.md"
    local_answers_path = grav_dir / "local_answers.json"
    local_pending_path = grav_dir / "local_pending.json"

    ckpt = _carregar_json_seguro(ckpt_path)
    if ckpt and isinstance(ckpt.get("estado"), dict):
        estado = ckpt["estado"]
        meta_custo = ckpt.get("meta_custo") or {}
    else:
        estado = criar_estado_inicial(seed=seed)
        meta_custo = {
            "usage_inicial_or": None,
            "custo_motor_usd": 0.0,
            "chamadas_totais": 0,
            "fallbacks": 0,
        }

    if not mock:
        saldo0 = checar_saldo_openrouter()
        if not saldo0["ok"]:
            print(f"ERRO OpenRouter: {saldo0['error']}", file=sys.stderr)
            return EXIT_ERRO
        if meta_custo.get("usage_inicial_or") is None:
            meta_custo["usage_inicial_or"] = float(saldo0["usage"])
        gasto_real = float(saldo0["usage"]) - float(meta_custo["usage_inicial_or"])
        if orcamento > 0 and gasto_real >= orcamento:
            print(f"ORCAMENTO atingido no inicio: ${gasto_real:.4f} >= ${orcamento:.2f}")
            salvar_json_atomico(ckpt_path, {"estado": estado, "meta_custo": meta_custo})
            return EXIT_ORCAMENTO
        if not quiet_local:
            print(
                f"Saldo OR ({saldo0['origem']}): restante ${saldo0['limit_remaining']:.4f} | "
                f"gasto nesta temporada: ${gasto_real:.4f} / ${orcamento:.2f}"
            )

    local_answers = _carregar_json_seguro(local_answers_path) or {}
    ultimo_dia_checado = estado["dia"]

    while not estado.get("concluida"):
        if not mock and estado["dia"] != ultimo_dia_checado:
            ultimo_dia_checado = estado["dia"]
            saldo_dia = checar_saldo_openrouter()
            if saldo_dia["ok"]:
                gasto_real = float(saldo_dia["usage"]) - float(meta_custo["usage_inicial_or"])
                if not quiet_local:
                    print(f"[Dia {estado['dia']}] Gasto real OR ate agora: ${gasto_real:.4f} / ${orcamento:.2f}")
                if orcamento > 0 and gasto_real >= orcamento:
                    salvar_json_atomico(ckpt_path, {"estado": estado, "meta_custo": meta_custo})
                    print(f"ORCAMENTO atingido no Dia {estado['dia']}: ${gasto_real:.4f} >= ${orcamento:.2f}")
                    return EXIT_ORCAMENTO

        sf = estado["subfase"]
        atores = listar_atores_subfase(estado)
        cache = estado.setdefault("respostas_cache", {})
        faltantes = [pid for pid in atores if pid not in cache]

        if not quiet_local:
            print(f"Dia {estado['dia']} | {sf} | atores={len(atores)} | em_cache={len(atores) - len(faltantes)}")

        if faltantes:
            # Recarrega local_answers antes de consultar caso tenha sido atualizado externamente.
            local_answers = _carregar_json_seguro(local_answers_path) or {}
            resultados: list[dict[str, Any]] = []
            with ThreadPoolExecutor(max_workers=min(8, max(1, len(faltantes)))) as pool:
                futs = [
                    pool.submit(
                        _consultar_ator,
                        estado,
                        pid,
                        mock=mock,
                        local_answers=local_answers,
                        forcado_local_ids=forcado_local_ids,
                    )
                    for pid in faltantes
                ]
                for fut in futs:
                    resultados.append(fut.result())

            local_reqs = []
            for r in resultados:
                if r.get("need_local"):
                    local_reqs.append(r["local_req"])
                else:
                    cache[r["pid"]] = r["dados"]
                    meta_custo["chamadas_totais"] = int(meta_custo.get("chamadas_totais", 0)) + 1
                    meta_custo["custo_motor_usd"] = round(
                        float(meta_custo.get("custo_motor_usd", 0.0)) + float(r.get("cost_usd", 0.0)),
                        6,
                    )
                    if r.get("fallback"):
                        meta_custo["fallbacks"] = int(meta_custo.get("fallbacks", 0)) + 1
                        if not quiet_local:
                            print(f"  AVISO fallback em {r['pid']} ({sf}): {r.get('erro')}")

            if local_reqs:
                # Salva cache das IAs ja respondidas no checkpoint e escreve local_pending.json limpo.
                salvar_json_atomico(ckpt_path, {"estado": estado, "meta_custo": meta_custo})
                salvar_json_atomico(local_pending_path, local_reqs[0])
                print(f"NEED_LOCAL {local_reqs[0]['local_key']} ({sf})")
                return EXIT_NEED_LOCAL

        respostas_subfase = {pid: cache[pid] for pid in atores}
        estado["respostas_cache"] = {}
        resolver_subfase(estado, respostas_subfase)

        if local_pending_path.is_file():
            try:
                local_pending_path.unlink()
            except OSError:
                pass

        salvar_json_atomico(ckpt_path, {"estado": estado, "meta_custo": meta_custo})
        _reescrever_jsonl(eventos_path, estado["eventos"])

    delta_or = 0.0
    if not mock:
        saldo_fim = checar_saldo_openrouter()
        if saldo_fim["ok"] and meta_custo.get("usage_inicial_or") is not None:
            delta_or = round(float(saldo_fim["usage"]) - float(meta_custo["usage_inicial_or"]), 6)

    custo_info = {
        "delta_openrouter_usd": delta_or,
        "custo_motor_usd": round(float(meta_custo.get("custo_motor_usd", 0.0)), 6),
        "chamadas_totais": int(meta_custo.get("chamadas_totais", 0)),
        "fallbacks": int(meta_custo.get("fallbacks", 0)),
    }
    salvar_json_atomico(final_path, {"estado": estado, "custo_info": custo_info})
    resumo_md = gerar_resumo_temporada_md(estado, custo_info)
    resumo_path.write_text(resumo_md, encoding="utf-8")
    salvar_json_atomico(ckpt_path, {"estado": estado, "meta_custo": meta_custo})

    print(
        f"TEMPORADA CONCLUIDA ({nome}): Campea={estado['campea']} | Vice={estado['vice']} | "
        f"Placar={estado['placar_final']} | Custo delta OR=${delta_or:.4f}"
    )
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Motor do Paredao das IAs")
    parser.add_argument("--nome", default="temporada_01", help="Nome da pasta em paredao/gravacoes/")
    parser.add_argument("--seed", type=int, default=101, help="Seed deterministica")
    parser.add_argument("--mock", action="store_true", help="Roda em modo mock local sem gastar API")
    parser.add_argument("--orcamento", type=float, default=2.50, help="Teto de gasto real OpenRouter em USD")
    parser.add_argument("--quiet-local", action="store_true", help="Oculta logs detalhados para proteger segredos durante execucao com IA local")
    args = parser.parse_args(argv)

    return executar_temporada(
        nome=args.nome,
        seed=args.seed,
        mock=args.mock,
        orcamento=args.orcamento,
        quiet_local=args.quiet_local,
    )


if __name__ == "__main__":
    raise SystemExit(main())
