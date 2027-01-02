# ouvinte7.sh <saida.txt> <arquivo[@ini-fim]>...: ouvinte maior (Qwen2.5-Omni-7B, Apache 2.0, no llama.cpp oficial), as cegas: o nome do arquivo nunca entra no pedido
S=$1; shift; L=$PH/llama; export -n GH_TOKEN GH_REPO
if [ ! -d $L ]; then mkdir -p $L
  V=$(curl -fsSL 'https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=9' | python3 -c "import json,sys; print([a['browser_download_url'] for r in json.load(sys.stdin) for a in r['assets'] if a['name'].endswith('bin-ubuntu-x64.tar.gz') and a['name'].startswith('llama-')][0])"); echo "$V"; curl -fsSL "$V" | tar xz -C $L
  for f in Qwen2.5-Omni-7B-Q4_K_M.gguf mmproj-Qwen2.5-Omni-7B-Q8_0.gguf; do curl -fsSL -o $L/$f https://huggingface.co/ggml-org/Qwen2.5-Omni-7B-GGUF/resolve/main/$f; done; fi
B=$(find $L -name llama-mtmd-cli -o -name llama-cli | sort -r | head -1); [ -z "$B" ] && { find $L -type f | head -60; exit 1; }; export LD_LIBRARY_PATH=$(dirname $B); X=""; [ $(basename $B) = llama-cli ] && X="--single-turn --no-display-prompt"; echo "$B $X"
for a in "$@"; do f=${a%@*}; t=${a#*@}; c=""; [ "$t" != "$a" ] && c="-ss ${t%-*} -to ${t#*-}"
  ffmpeg -v error -y -i $f $c -ac 1 -ar 16000 -f f32le $PH/o7.raw < /dev/null; python3 -c "
import numpy as np, wave; x = np.fromfile('$PH/o7.raw', np.float32)[:480000]; w = wave.open('$PH/o7.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes((x / max(1e-5, np.abs(x).max()) * 22000).astype(np.int16).tobytes())"
  echo; echo "## $(basename $f) $c"
  for q in "Describe exactly what you hear in this recording. What is producing the sound, on what surface or material, and how big does it seem? If you are not sure, say so. Answer in at most 3 sentences." "Is there any human voice, animal call, engine, aircraft or music in this recording? Name it, or answer: none."; do
    echo "- $(timeout 400 $B -m $L/Qwen2.5-Omni-7B-Q4_K_M.gguf --mmproj $L/mmproj-Qwen2.5-Omni-7B-Q8_0.gguf --audio $PH/o7.wav -p "$q" --temp 0.1 --seed 3 -n 130 -t 4 $X 2>> $PH/o7.log < /dev/null | tr '\n' ' ' | tail -c 800)"; done
done | tee -a $S; tail -3 $PH/o7.log
