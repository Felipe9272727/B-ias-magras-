#!/bin/bash
# busca_e_roda.sh <nome> <andar.npz> opções...: procura o lugar da areia cavada e já simula o que achou
set -e; AQUI="$(cd "$(dirname "$0")" && pwd)"; N="$1"; A="$2"; shift 2
bash "$AQUI/busca_montes.sh" "$A" nome="$N" "$@" | tee "$SAIDA/busca_$N.txt"
bash "$AQUI/buraco_teste.sh" 19.0 .75 "$N" "$A" "$(sed -n 's/^TROCA //p' "$SAIDA/busca_$N.txt")" guarda
