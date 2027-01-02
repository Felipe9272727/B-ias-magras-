# plano_d.sh taru|costa  ancora|projeta|normal  QUADROS  SAIDA  [chave=valor do render.py]     roda em cima do codigo travado dos blocos LUZ e PRAIA
D=$(cd "$(dirname "$0")" && pwd); Q=$1; export MODO=$2; F=$3; Z=$4; shift 4; mkdir -p "$Z"; export PYTHONDONTWRITEBYTECODE=1
if [ "$Q" = taru ]; then
  L=$E1_LUZ/luz; A=$L/ab; export PLANO=k0_taru_perto CENA_BASE=$A/cena_ab.py; B=$PH/blocos/video/etapa1; C=$(awk '$1=="taru"{print $2}' "$L/blocos.txt")
  if [ ! -f "$PH/d_taru" ]; then cat "$D/extra_planos.py" >> "$A/planos_ab.py"; cat "$D/extra_cameras.py" >> "$A/cameras_ab.py"; bash "$L/traz.sh" cenaA 30 > "$PH/traz.log" 2>&1 || { tail -5 "$PH/traz.log"; exit 3; }; bash "$L/traz_taru.sh" "$C" || exit 3
    curl -fsSL --retry 4 -o "$PH/andar_praia_v5.npz" https://github.com/Felipe9272727/B-ias-magras-/releases/download/etapa1-insumos/andar_praia_v5.npz || exit 4; python3 "$B/andar/ab_mov.py" "$PLANO" "$A" "$B" "$PH/krav_esqueleto.json" "$PH/andar_praia_v5.npz" "$PH" || exit 4; touch "$PH/d_taru"; fi
  "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- cena="$D/proj.py" cameras="$A/cameras_ab.py" mov="$PH/ab_0.npz" corpo="$C" quadros="$F" saida="$Z" formato=png "$@"
else
  P=$E1_PRAIA/praia; export PLANO=m_costa CENA_BASE=$P/abertura/cena.py PRAIA_AB=$P/abertura; B=$PH/blocos; U=https://github.com/Felipe9272727/B-ias-magras-.git; mkdir -p "$B/video/etapa1"
  while read -r b v _; do case "$b" in luz|chao) ;; *) continue;; esac; [ -f "$B/.c-$b-$v" ] && continue; G=$PH/_c_$b; git clone -q --depth 40 --filter=blob:none --no-checkout -b "etapa1-$b" "$U" "$G" && (cd "$G" && git sparse-checkout set --no-cone "/video/etapa1/$b/" && { git cat-file -e "$v^{commit}" 2>/dev/null || git fetch -q --depth 300 --filter=blob:none origin "etapa1-$b"; } && git checkout -q -f "$v") || exit 3; cp -r "$G/video/etapa1/$b" "$B/video/etapa1/"; touch "$B/.c-$b-$v"; done < "$P/blocos.txt"
  "$BLENDER" -b --python-exit-code 7 -P "$B/video/etapa1/luz/render.py" -- cena="$D/proj.py" cameras="$D/cam_costa.py" mov= quadros="$F" saida="$Z" formato=png "$@"
fi
