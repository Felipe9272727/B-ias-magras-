# abertura.sh <plano> <pedaco, ex 1/6> <quadros, ex 1,80,165 ou o nome do plano> [chave=valor do render.py ...]     planos sem bicho da abertura; o mesmo comando vale na placa
P=$(cd "$(dirname "$0")" && pwd); B=$PH/blocos; U=https://github.com/Felipe9272727/B-ias-magras-.git; mkdir -p "$B/video/etapa1"; export PLANO=$1; K=$2; Q=$3; shift 3
while read -r b v _; do
  case "$b" in luz|chao) ;; *) continue;; esac; [ -f "$B/.$b-$v" ] && continue; D=$PH/_$b
  [ -d "$D/.git" ] || git clone -q --depth 40 --filter=blob:none --no-checkout -b "etapa1-$b" "$U" "$D" || exit 3
  (cd "$D" && git sparse-checkout set --no-cone "/video/etapa1/$b/" && { git cat-file -e "$v^{commit}" 2>/dev/null || git fetch -q --depth 300 --filter=blob:none origin "etapa1-$b"; } && git checkout -q -f "$v") || { echo "ERRO ao trazer $b $v"; exit 3; }
  cp -r "$D/video/etapa1/$b" "$B/video/etapa1/"; touch "$B/.$b-$v"; echo "BLOCO $b $v"
done < "$P/blocos.txt"
if case "$PLANO" in x1_mundo_cima|m_junco) true;; *) false;; esac && [ ! -f "$PH/mundo.npz" ]; then mkdir -p "$PH/islandia"; for w in 020 019 018; do n=Copernicus_DSM_COG_10_N63_00_W${w}_00_DEM; curl -fsSL --retry 4 -A estudo-3d/1.0 -o "$PH/islandia/$w.tif" "https://copernicus-dem-30m.s3.amazonaws.com/$n/$n.tif" || exit 3; done; python3 "$P/abertura/mundo_dados.py" "$PH/islandia" "$PH/mundo.npz" || exit 3; fi
"$BLENDER" -b --python-exit-code 7 -P "$B/video/etapa1/luz/render.py" -- cena="$P/abertura/cena.py" cameras="$P/abertura/cameras.py" mov= quadros="$Q" pedaco="$K" saida="$SAIDA" formato=jpg res=1280x720 amostras=32 "$@"
