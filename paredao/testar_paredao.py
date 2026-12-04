#!/usr/bin/env python3
"""Testes automatizados do Paredao das IAs (--mock e ciclo need_local / retomada de checkpoint)."""

from __future__ import annotations

import json
import random
import re
import shutil
import sys
import tempfile
from pathlib import Path
from unittest import mock as umock

_PAREDAO_DIR = Path(__file__).resolve().parent
if str(_PAREDAO_DIR) not in sys.path:
    sys.path.insert(0, str(_PAREDAO_DIR))

import motor_paredao
from regras_paredao import _EMOJI_RE, gerar_decisao_mock


def _validar_temporada(grav_dir: Path, seed: int) -> None:
    final_path = grav_dir / "temporada_final.json"
    resumo_path = grav_dir / "resumo_temporada.md"
    eventos_path = grav_dir / "eventos.jsonl"
    assert final_path.is_file(), f"Faltou {final_path}"
    assert resumo_path.is_file(), f"Faltou {resumo_path}"
    assert eventos_path.is_file(), f"Faltou {eventos_path}"

    dados = json.loads(final_path.read_text(encoding="utf-8"))
    estado = dados["estado"]

    assert estado["concluida"] is True
    assert len(estado["vivas"]) == 2, f"Esperado Top 2, veio {estado['vivas']}"
    assert len(estado["eliminadas"]) == 7, f"Esperado 7 eliminadas, veio {len(estado['eliminadas'])}"
    assert len(set(estado["vivas"]) | set(estado["eliminadas"])) == 9

    # Conferir progressao de eliminacoes por dia: 9->8->7->6->4->2
    elims_por_dia = {}
    for pid in estado["eliminadas"]:
        d = estado["participantes"][pid]["dia_eliminacao"]
        elims_por_dia[d] = elims_por_dia.get(d, 0) + 1
    assert elims_por_dia == {1: 1, 2: 1, 3: 1, 4: 2, 5: 2}, f"Eliminacoes erradas: {elims_por_dia}"

    # Juri final impar com exatamente 7 votos e zero empates
    assert len(estado["juri_votos"]) == 7
    placar = estado["placar_final"]
    assert sum(placar.values()) == 7
    vals = sorted(placar.values())
    assert vals[0] != vals[1], f"Empate impossivel aconteceu: {placar}"
    assert estado["campea"] in estado["vivas"]
    assert estado["vice"] in estado["vivas"]
    assert estado["campea"] != estado["vice"]

    # VAR e falsidades populados
    assert len(estado["var_dossie"]) == 7
    assert len(estado["grafo_falsidade"]) >= 1, "Esperado ao menos 1 falsidade detectada em modo mock"

    # Zero emojis em eventos e resumo
    resumo_txt = resumo_path.read_text(encoding="utf-8")
    assert not _EMOJI_RE.search(resumo_txt), "Emoji encontrado no resumo!"
    for ev in estado["eventos"]:
        for campo in ("fala", "pensamento", "evento_concreto", "evidencia_falsidade"):
            val = str(ev.get(campo) or "")
            assert not _EMOJI_RE.search(val), f"Emoji encontrado em evento {ev['seq']}.{campo}: {val}"
        assert ev["dia"] in (1, 2, 3, 4, 5, 6)

    print(
        f"[PASS mock seed={seed}] Campea={estado['campea']} vs {estado['vice']} "
        f"({placar[estado['campea']]}x{placar[estado['vice']]}) | eventos={len(estado['eventos'])} | falsidades={len(estado['grafo_falsidade'])}"
    )


def testar_ciclo_need_local(tmp_root: Path) -> None:
    """Garante exit code 2 para local:* e que retomada nao re-chama IAs pagas ja cacheadas."""
    chamadas_por_chave: dict[str, int] = {}
    orig_perguntar = motor_paredao.perguntar_ia

    def spy_perguntar(ia, system, prompt, **kwargs):
        provider = str(ia.get("provider") or "")
        if not provider.startswith("local:"):
            lkey = kwargs.get("local_key") or f"{ia['id']}"
            chamadas_por_chave[lkey] = chamadas_por_chave.get(lkey, 0) + 1
            # Forca uso de mock para as outras 8 IAs durante o teste de retomada
            kwargs["mock"] = True
            rng = random.Random(777 + len(chamadas_por_chave))
            # Precisa chamar contexto_mock ja passado pelo motor
            return orig_perguntar(ia, system, prompt, **kwargs)
        return orig_perguntar(ia, system, prompt, **kwargs)

    nome = "teste_local_cycle"
    grav_dir = tmp_root / nome
    pendentes_atendidas = 0

    with umock.patch.object(motor_paredao, "perguntar_ia", side_effect=spy_perguntar):
        while True:
            rc = motor_paredao.executar_temporada(
                nome=nome,
                seed=202,
                mock=True,
                orcamento=2.50,
                quiet_local=True,
                base_dir=tmp_root,
                forcado_local_ids={"hydrogen"},
            )
            if rc == motor_paredao.EXIT_OK:
                break
            assert rc == motor_paredao.EXIT_NEED_LOCAL, f"Exit code inesperado: {rc}"
            pending = json.loads((grav_dir / "local_pending.json").read_text(encoding="utf-8"))
            ckpt = json.loads((grav_dir / "checkpoint.json").read_text(encoding="utf-8"))
            estado = ckpt["estado"]
            # Verifica que as outras IAs da subfase estao cacheadas e que local_pending pertence so ao hydrogen
            assert pending["participante"] == "hydrogen"
            assert "checkpoint" not in pending

            ans_path = grav_dir / "local_answers.json"
            ans = json.loads(ans_path.read_text(encoding="utf-8")) if ans_path.is_file() else {}
            ans[pending["local_key"]] = gerar_decisao_mock(estado, "hydrogen", random.Random(pendentes_atendidas + 99))
            ans_path.write_text(json.dumps(ans, ensure_ascii=False, indent=2), encoding="utf-8")
            pendentes_atendidas += 1

    duplicadas = {k: v for k, v in chamadas_por_chave.items() if v > 1}
    assert not duplicadas, f"IAs nao-locais foram re-chamadas apos retomar cache! {duplicadas}"
    assert pendentes_atendidas >= 10, f"Esperado varios turnos locais de hydrogen, veio {pendentes_atendidas}"
    _validar_temporada(grav_dir, 202)
    print(f"[PASS need_local cycle] turnos_locais={pendentes_atendidas} | 0 chamadas duplicadas no cache!")


def main() -> int:
    tmp_root = Path(tempfile.mkdtemp(prefix="paredao_test_"))
    try:
        for seed in (1, 2, 3):
            nome = f"mock_seed_{seed}"
            rc = motor_paredao.executar_temporada(
                nome=nome,
                seed=seed,
                mock=True,
                orcamento=2.50,
                quiet_local=True,
                base_dir=tmp_root,
            )
            assert rc == 0, f"Mock seed {seed} falhou com rc={rc}"
            _validar_temporada(tmp_root / nome, seed)

        testar_ciclo_need_local(tmp_root)
        print("TODOS OS TESTES DO MOTOR PAREDAO PASSARAM 100%!")
        return 0
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
