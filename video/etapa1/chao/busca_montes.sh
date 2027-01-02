#!/bin/bash
# busca_montes.sh <andar.npz> opções...: procura o lugar da areia cavada com a conta rápida
set -e; AQUI="$(cd "$(dirname "$0")" && pwd)"; A="$1"; shift
[ -f "$PH/$A" ] || gh release download etapa1-insumos -p "$A" -D "$PH"
python3 "$AQUI/busca_montes.py" "$PH/$A" "$SAIDA" "$@"
