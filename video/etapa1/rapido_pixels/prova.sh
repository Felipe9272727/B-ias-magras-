# prova.sh <nome> <sequencia> <rodada:artefato,...> <tarefa+tarefa> [CHAVE=valor ...]      tarefas: amplia (720 e 540 linhas) | pesadas | interpola | limiar (depois de interpola, com contornos.npz) | fundo | amplia810 | acumula (SOMA=n16,n28) | compara (PASTAS=a,b)
# chaves: LUPA=x,y,l,a  QLUPA=quadros  LINHA=y da fatia  FAIXA=x0,x1  CADA=4_8_16 (fundo: um quadro inteiro a cada tantos)  GUARDA=quantos quadros de cada técnica vão no artefato, para comparar depois
N=$1; T=$4; for a in "${@:5}"; do case $a in [A-Z]*=*) export "$a";; esac; done; . "$(dirname "$0")/prepara.sh" "$2" "$3"; S=$SAIDA/$N; mkdir -p "$S"; cp "$D/todos_tempos.jsonl" "$S/"; P=$PH/pesos; n=$D/nativo; python3 "$R/custo.py" "$D/todos_tempos.jsonl"; LUPA=${LUPA:-360,100,280,230}; export PY R D S n
mede() { export BASE=$PH/base_$SEQ.npz; [ -f "$BASE" ] || $PY -W ignore "$R/mede.py" "$n" "$D/guia" "$S/m_nativo.json"; printf '%s\n' "$@" | FIOS=1 OMP_NUM_THREADS=1 xargs -P 4 -I{} sh -c 'x="{}"; $PY -W ignore "$R/mede.py" "$n" "$D/guia" "$S/m_${x%%=*}.json" "$x" 2>&1 | grep -v "^NATIVO"'; }      # uma técnica por processo
clipe() { $PY "$R/clipe.py" "$S/$1.mp4" "${@:2}"; }
lupa() { $PY "$R/lupa.py" "$S/$1.png" 2 "$LUPA" "${@:2}"; }
fatia() { $PY "$R/fatia.py" "$S/$1.png" "${LINHA:-300}" ${FAIXA:-200,760} 6 "${@:2}"; }
guarda() { for m in "$@"; do mkdir -p "$S/$m"; ls "$D/$m"/q*.png | head -${GUARDA:-12} | xargs -I{} cp {} "$S/$m/"; cp "$D/$m/tempo.json" "$S/$m/" 2>/dev/null; done; }
hora() { echo "HORA $1 $(date -u +%T)"; }
CADA=$(echo ${CADA:-4_8_16} | tr _ " ")
for t in $(echo $T | tr + " "); do hora "$t"; case $t in
amplia) pesos_amplia; hora redes; TAM=$(echo ${TAM:-p720_p540} | tr _ " "); for e in $TAM; do amplia $e lanczos lanczos; amplia $e nitido nitido; amplia $e span rede $P/span.safetensors; amplia $e compacta rede $P/compacta.pth; amplia $e esrgan rede $P/esrgan.pth 9; done; hora contas
  mede $(for e in $TAM; do for m in lanczos nitido span compacta esrgan; do echo ${e}_$m=$D/${e}_$m; done; done); hora clipes
  for e in $TAM; do clipe amplia_$e 2 nativo_1080=$n ${e}_lanczos=$D/${e}_lanczos ${e}_lanczos+nitidez=$D/${e}_nitido ${e}_rede_SPAN=$D/${e}_span; lupa lupa_$e ${QLUPA:-122,127} nativo=$n lanczos=$D/${e}_lanczos nitido=$D/${e}_nitido SPAN=$D/${e}_span compacta=$D/${e}_compacta ESRGAN=$D/${e}_esrgan; fatia fatia_$e nativo=$n ${e}_lanczos=$D/${e}_lanczos ${e}_SPAN=$D/${e}_span; guarda ${e}_lanczos ${e}_nitido ${e}_span ${e}_compacta ${e}_esrgan; done;;
pesadas) pesos_amplia; amplia p720 swinir rede $P/swinir.pth 3; amplia p720 hat rede $P/hat_s.safetensors 2; mede p720_swinir=$D/p720_swinir p720_hat=$D/p720_hat; guarda p720_swinir p720_hat;;
interpola) pesos_interpola; hora redes; for m in mistura rife rife05 rifel; do interpola nativo i_$m $m; done; export RESERVA=$D/i_rifel; interpola nativo i_vetor vetor; interpola nativo i_misto misto; interpola nativo i_film film; hora contas
  mede $(for m in mistura rife rife05 rifel film vetor misto; do echo i_$m=$D/i_$m; done); hora clipes
  clipe interpola 2 nativo_30=$n RIFE_de_15=$D/i_rife FILM_de_15=$D/i_film vetor_mais_RIFE=$D/i_misto; lupa lupa_interpola ${QLUPA:-122,124,132} nativo=$n RIFE=$D/i_rife RIFE_05=$D/i_rife05 RIFE_Lanczos=$D/i_rifel FILM=$D/i_film vetor=$D/i_vetor misto=$D/i_misto; fatia fatia_interpola nativo=$n RIFE=$D/i_rife RIFE_Lanczos=$D/i_rifel FILM=$D/i_film misto=$D/i_misto; guarda i_rife i_rifel i_film i_vetor i_misto;;
limiar) for m in rife rifel film misto; do [ -d $D/i_$m ] && X="$X i_$m=$D/i_$m"; done; $PY -W ignore "$R/limiar.py" "$D" "$D/contornos.npz" "$S/limiar.json" $(echo "$X" | tr " " "\n" | grep "^i_");;
fundo) for k in $CADA; do $PY "$R/fundo.py" "$D" "$D/contornos.npz" "$D/fundo$k" $k 2>&1 | grep -v Warn; done; mede $(for k in $CADA; do echo fundo$k=$D/fundo$k; done); clipe fundo 2 nativo=$n $(for k in $CADA; do echo fundo_de_$k=$D/fundo$k; done); lupa lupa_fundo ${QLUPA:-122,124,132} nativo=$n $(for k in $CADA; do echo de_$k=$D/fundo$k; done); fatia fatia_fundo nativo=$n $(for k in $CADA; do echo fundo$k=$D/fundo$k; done);;
amplia810) pesos_amplia; amplia p810 lanczos lanczos; amplia p810 span rede $P/span.safetensors;;
acumula) for e in $(echo ${SOMA:-n16,n28} | tr , ' '); do $PY -W ignore "$R/acumula.py" "$D" "$D/$e" "$D/ac_$e" ${RAIO:-3}; done;;
compara) X=$(echo "$PASTAS" | tr , ' '); mede $(for m in $X; do echo $m=$D/$m; done); lupa lupa_$N ${QLUPA:-122,127} nativo=$n $(for m in $X; do echo $m=$D/$m; done); fatia fatia_$N nativo=$n $(for m in $X; do echo $m=$D/$m; done);;
esac; done; hora fim
