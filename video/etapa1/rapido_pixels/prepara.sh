# prepara.sh: (chamado com ".") junta os artefatos de render numa pasta so e monta o ambiente das redes. Depois dele nenhuma chave fica no ambiente: as redes sao codigo de fora
# uso: . prepara.sh <nome da sequencia> <rodada:artefato,rodada:artefato,...>
SEQ=$1; D=$PH/d/$SEQ; mkdir -p "$D" "$PH/pesos"; R=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); i=0
for x in $(echo "$2" | tr , ' '); do i=$((i+1)); t=$PH/baixado/$SEQ-$i; r=${x%%:*}; a=${x#*:}; [ "$r" = aqui ] && r=$GITHUB_RUN_ID      # "aqui" = artefato de outra máquina desta mesma rodada: espera ela acabar
  for k in $(seq ${ESPERA:-70}); do mkdir -p "$t"; gh run download "$r" -n "$a" -D "$t" 2> /dev/null && break; sleep 15; done; echo "BAIXEI $a de $r: $(ls "$t" | tr '\n' ' ')"
  for y in "$t"/*/; do [ -d "$y" ] || continue; y=${y%/}; if [ "$(basename "$y")" = "$SEQ" ]; then cp -rn "$y/." "$D/"; cat "$y/tempos.jsonl" >> "$D/todos_tempos.jsonl" 2>/dev/null; else cp -rn "$y" "$D/"; for z in "$y"/*/; do [ -d "$z" ] && cp -rn "${z%/}" "$D/"; done; fi; done; cp -n "$t"/*.npz "$D/" 2>/dev/null; done
unset GH_TOKEN GITHUB_TOKEN ACTIONS_RUNTIME_TOKEN ACTIONS_ID_TOKEN_REQUEST_TOKEN; rm -rf "$D/tempos.jsonl"; mkdir -p "$D/nativo"; mv "$D"/q*.png "$D/nativo/"; [ -n "$NQ" ] && for y in "$D"/*/; do ls "$y"q*.png 2> /dev/null | tail -n +$((NQ+1)) | xargs -r rm -f; done      # NQ=25: so os primeiros 25 quadros, para sair logo
touch "$D/todos_tempos.jsonl"; echo "SEQUENCIA $SEQ: $(ls "$D/nativo" | wc -l) nativos, pastas: $(ls -d "$D"/*/ | xargs -n1 basename | tr '\n' ' ')"
python3 "$R/confere_vetor.py" "$D"
python3 -m venv "$PH/v"; PY="$PH/v/bin/python"; "$PH/v/bin/pip" -q install numpy pillow > /dev/null 2>&1; "$PH/v/bin/pip" -q install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cpu > /dev/null 2>&1; "$PH/v/bin/pip" -q install spandrel lpips > /dev/null 2>&1; $PY -c "import torch, torchvision, spandrel; print('torch', torch.__version__, 'spandrel', spandrel.__version__)"
peso() { [ -f "$PH/pesos/$1" ] || curl -fsSL --retry 4 -o "$PH/pesos/$1" "$2" || echo "ERRO ao baixar $1"; sha256sum "$PH/pesos/$1" | cut -c1-16 | sed "s|^|PESO $1 |"; }
H=https://github.com/OpenModelDB/model-hub/releases/download; X=https://github.com/xinntao/Real-ESRGAN/releases/download
pesos_amplia() { peso span.safetensors $H/span/2x-spanx2_ch48.safetensors; peso hat_s.safetensors $H/hat/2x-HAT-S_SR.safetensors; peso swinir.pth https://github.com/JingyunLiang/SwinIR/releases/download/v0.0/001_classicalSR_DF2K_s64w8_SwinIR-M_x2.pth; peso compacta.pth $X/v0.2.5.0/realesr-general-x4v3.pth; peso esrgan.pth $X/v0.2.1/RealESRGAN_x2plus.pth; }
pesos_interpola() { export RIFE=$PH/rife FILM=$PH/pesos/film.pt; git clone -q --depth 1 https://github.com/hzwer/Practical-RIFE.git "$RIFE"; curl -fsSL --retry 4 -o "$RIFE/p.zip" https://huggingface.co/hzwer/RIFE/resolve/main/RIFEv4.26_0921.zip; sha256sum "$RIFE/p.zip" | cut -c1-16; (cd "$RIFE" && python3 -c "
import zipfile,os
z=zipfile.ZipFile('p.zip'); os.makedirs('train_log',exist_ok=True)
for n in z.namelist():
    if n.endswith(('.py','.pkl')) and '__MACOSX' not in n: open('train_log/'+os.path.basename(n),'wb').write(z.read(n))"); peso film.pt https://github.com/dajes/frame-interpolation-pytorch/releases/download/v1.0.2/film_net_fp32.pt; }
amplia() { $PY "$R/amplia.py" "$D/$1" "$D/$1_$2" ${LARG:-768} "${@:3}" 2>&1 | grep -v Warning; }
interpola() { $PY "$R/interpola.py" "$D/$1" "$D/$2" "$3" "$D/guia" 2>&1 | grep -v "Warning\|^vetor"; }
