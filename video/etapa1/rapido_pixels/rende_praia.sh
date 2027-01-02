# rende_praia.sh <nome> demo|d2 <quadros> chave=valor...     os planos da praia (bloco PRAIA, na versao travada abaixo) com a janela e as variantes do rende.py. Nada do outro bloco e mudado: so o caminho do render.py e trocado na hora de chamar o Blender
N=$1; Q=$2; F=$3; shift 3; R=$(cd "$(dirname "$0")" && pwd); D=$SAIDA/$N; mkdir -p "$D"; V=${PRAIA:-76573b6e698494d68e7e34a28ac02a8511ee9af3}; T=$PH/_praia
git clone -q --depth 30 --filter=blob:none --no-checkout -b etapa1-praia https://github.com/Felipe9272727/B-ias-magras-.git "$T" && (cd "$T" && git sparse-checkout set --no-cone "/video/etapa1/praia/" && git checkout -q -f "$V") || { echo "ERRO ao trazer praia $V"; exit 3; }; echo "PRAIA $V"
cat > "$PH/troca.sh" <<'F'
#!/bin/bash
a=(); for x in "$@"; do case "$x" in */luz/render.py) d=$(dirname "$(dirname "$x")"); mkdir -p "$d/rapido_pixels"; cp "$RP"/*.py "$d/rapido_pixels/"; x=$d/rapido_pixels/rende.py;; esac; a+=("$x"); done; exec "$BL" "${a[@]}"
F
chmod +x "$PH/troca.sh"; export BL=$BLENDER RP=$R; X="formato=png res=1920x1080 amostras=64 nome=$N"
case $Q in demo) BLENDER=$PH/troca.sh SAIDA=$D bash "$T/video/etapa1/praia/demo.sh" 1/1 "$F" $X "$@";; d2) BLENDER=$PH/troca.sh SAIDA=$D bash "$T/video/etapa1/praia/d2.sh" "$F" chao=d91bc5f $X "$@";; esac 2>&1 | grep -v "^Fra:\|^Saved\|^ Time\|^Time\|^$\|^Info"; S=${PIPESTATUS[0]}
[ -d "$D/guia" ] && { python3 -m venv $PH/v && $PH/v/bin/pip -q install numpy OpenEXR > /dev/null 2>&1; $PH/v/bin/python -I "$R/guia.py" "$D/guia" || S=8; }
exit "$S"
