# d2.sh <quadros> [chave=valor do render.py ...]     a camera D2 do bloco LUZ (versao LUZ_D2), com os blocos que ele trava e a praia desta pasta
P=$(cd "$(dirname "$0")" && pwd); V=${LUZ_D2:-116666c}; B=$PH/blocos/video/etapa1; U=https://github.com/Felipe9272727/B-ias-magras-.git; Q=$1; shift; mkdir -p "$B"; D=$PH/_luz_d2
[ -d "$D/.git" ] || git clone -q --depth 60 --filter=blob:none --no-checkout -b etapa1-luz "$U" "$D" || exit 3
(cd "$D" && git sparse-checkout set --no-cone "/video/etapa1/luz/" "/video/etapa1/cena_a/" && { git cat-file -e "$V^{commit}" 2>/dev/null || git fetch -q --depth 400 --filter=blob:none origin etapa1-luz; } && git checkout -q -f "$V") || { echo "ERRO ao trazer luz $V"; exit 3; }
cp -r "$D/video/etapa1/luz" "$D/video/etapa1/cena_a" "$P" "$B/"; sed -i '/^praia /d' "$B/luz/blocos.txt"; for a in "$@"; do case "$a" in chao=*) sed -i "s/^chao .*/chao ${a#chao=}/" "$B/luz/blocos.txt"; export CHAO_REACAO=v5;; esac; done; echo "LUZ $V"; cat "$B/luz/blocos.txt"
export ESQ=${ESQ:-corpo_esqueleto_v1.json}; bash "$B/luz/traz.sh" || exit 3
"$BLENDER" -b --python-exit-code 7 -P "$B/luz/render.py" -- cena=praia/cena_d2.py cameras=luz/cameras_demo.py mov=cenaA.npz corpo=nenhum quadros="$Q" saida="$SAIDA" formato=jpg "$@"
