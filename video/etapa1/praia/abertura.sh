# abertura.sh <plano> <pedaco, ex 1/6> <quadros, ex 1,80,165 ou o nome do plano> [chave=valor do render.py ...]     planos sem bicho da abertura; o mesmo comando vale na placa
P=$(cd "$(dirname "$0")" && pwd); B=$PH/blocos; U=https://github.com/Felipe9272727/B-ias-magras-.git; mkdir -p "$B/video/etapa1"; export PLANO=$1; K=$2; Q=$3; shift 3
while read -r b v _; do
  case "$b" in luz|chao) ;; *) continue;; esac; [ -f "$B/.$b-$v" ] && continue; D=$PH/_$b
  [ -d "$D/.git" ] || git clone -q --depth 40 --filter=blob:none --no-checkout -b "etapa1-$b" "$U" "$D" || exit 3
  (cd "$D" && git sparse-checkout set --no-cone "/video/etapa1/$b/" && { git cat-file -e "$v^{commit}" 2>/dev/null || git fetch -q --depth 300 --filter=blob:none origin "etapa1-$b"; } && git checkout -q -f "$v") || { echo "ERRO ao trazer $b $v"; exit 3; }
  cp -r "$D/video/etapa1/$b" "$B/video/etapa1/"; touch "$B/.$b-$v"; echo "BLOCO $b $v"
done < "$P/blocos.txt"
"$BLENDER" -b --python-exit-code 7 -P "$B/video/etapa1/luz/render.py" -- cena="$P/abertura/cena.py" cameras="$P/abertura/cameras.py" mov= quadros="$Q" pedaco="$K" saida="$SAIDA" formato=jpg res=1280x720 amostras=32 "$@"
