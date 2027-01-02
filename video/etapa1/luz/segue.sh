# segue.sh <pasta> <sessão já aberta> <hora de início em segundos> <minutos no máximo> <saldo mínimo> [minutos de fila vazia, 12]: acompanha a fila.py de uma placa já ligada, baixa cada parte assim que fica pronta e desliga no fim da fila, no tempo, no saldo ou com a fila vazia
D=$1; N=$2; I=$3; MAX=$4; SALDO=$5; VAZIA=${6:-12}; K=${COLAB:-bash $HOME/colab/colab.sh}; G=$PREFIX/bin/grep; mkdir -p "$D/partes"; cd "$D" || exit 1; v=0; n=0; q=0; PARADA=${7:-10}; visto=; quando=$(date +%s)
cat > olha_fila.py <<'F'
import glob, os, subprocess
print(subprocess.run(r"tail -n 12 /content/fila.log; for f in /content/placa.log /content/f*.log /content/mel*.log; do echo == $f; grep 'RITMO\|ERRO\|AVISO\|ESPIRAL\|QUADRO\|MEMORIA\|pronto\|Traceback' $f | tail -n 4 | cut -c1-240; done; for d in /content/saida/demo_* /content/f*/saida/demo_* /content/mel*/saida/demo_*; do [ -d $d ] && echo $d $(grep -h 'QUADRO ' $d/log*.txt 2>/dev/null | tail -n 1 | cut -c1-90); done; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader; free -g | sed -n 2p", shell=True, capture_output=True, text=True, executable='/bin/bash').stdout)
for f in sorted(glob.glob('/content/partes/[!_]*') + glob.glob('/content/mel*/partes/*.zip')): print('PRONTO', f, os.path.getsize(f))
F
para() { for k in 1 2 3; do timeout 60 $K stop -s "$N" && break; sleep 5; done; timeout 60 $K sessions | tail -2; timeout 60 $K usage | tail -3; }
trap para EXIT; trap 'exit 130' INT TERM
baixa() { $G '^PRONTO ' log.txt | while read -r _ f t; do case "$f" in */mel*) s=partes/$(echo "$f" | $G -o 'mel[0-9]*')_${f##*/};; *) s=partes/${f##*/};; esac; [ "$(stat -c %s "$s" 2>/dev/null)" = "$t" ] || { timeout 300 $K download -s "$N" "$f" "$s.tmp" < /dev/null > /dev/null 2>&1; [ "$(stat -c %s "$s.tmp" 2>/dev/null)" = "$t" ] && mv "$s.tmp" "$s" && echo "$(date -u +%T) BAIXOU $s"; }; done; }
while [ $(( $(date +%s) - I )) -lt $(( MAX * 60 )) ]; do
  if timeout 60 $K exec -s "$N" --timeout 45 -f olha_fila.py > log.tmp 2>&1 && $G -q . log.tmp; then cp log.tmp log.txt; q=0; else q=$((q+1)); [ $q -ge 12 ] && { echo "sessão sem resposta"; break; }; fi; baixa
  w=$($G 'QUADRO ' log.txt | cksum); [ "$w" != "$visto" ] && { visto=$w; quando=$(date +%s); }          # trava: nenhum quadro novo em nenhum processo por PARADA minutos, fecha
  [ $(( $(date +%s) - quando )) -ge $(( PARADA * 60 )) ] && { echo "$(date -u +%T) $PARADA min sem quadro novo"; break; }
  $G -q 'FIM DA FILA' log.txt && break; if $G 'COMEÇA\|ACABOU\|FILA VAZIA' log.txt | tail -1 | $G -q VAZIA; then v=$((v+1)); [ $v -ge "$VAZIA" ] && { echo "fila vazia"; break; }; else v=0; fi
  n=$((n+1)); [ $((n % 8)) = 0 ] && { s=$(timeout 60 $K usage 2>/dev/null | $G -o 'balance: [0-9]*' | $G -o '[0-9]*$'); echo "$(date -u +%T) saldo $s"; [ -n "$s" ] && [ "$s" -lt "$SALDO" ] && { echo "saldo no limite"; break; }; }
  sleep 40
done
timeout 60 $K exec -s "$N" --timeout 45 -f olha_fila.py > log.tmp 2>&1 && cp log.tmp log.txt; baixa; echo "durou $(( ($(date +%s) - I) / 60 )) min"
