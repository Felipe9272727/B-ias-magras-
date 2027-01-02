# sessao.sh <pasta> <commit de 40 letras> <minutos no máximo> "VAR=valor VAR='a b'" <tarefas do placa.py>      quem roda é o integrador, no celular, com a placa do Colab
# PLACA=L4|G4|T4 (padrão T4; a T4 vai com --high-mem, 8 processadores e 51 GB), TENTA=20 insiste a cada minuto quando não há vaga. Liga a placa, roda o placa.py no commit, baixa para <pasta>/partes cada vídeo de 30 quadros assim que fica pronto, e desliga a placa no fim, na queda e no tempo máximo.   exemplo da cena: SO='P1 P2' ... demo
PLACA=${PLACA:-T4}; D=$1; C=$2; MAX=$3; V=$4; T=$5; K=${COLAB:-bash $HOME/colab/colab.sh}; N=luz$(date +%H%M); I=$(date +%s); mkdir -p "$D/partes" "$D/zips"; cd "$D" || exit 1
[[ $C =~ ^[0-9a-f]{40}$ ]] && [ -n "$T" ] || { echo "uso: sessao.sh <pasta> <commit> <minutos> \"VAR=valor\" <tarefas>"; exit 1; }
cat > liga.py <<F
import subprocess
subprocess.run('curl -fsSL https://raw.githubusercontent.com/Felipe9272727/B-ias-magras-/$C/video/etapa1/luz/placa.py -o /content/placa.py', shell=True, check=True)
subprocess.Popen("""cd /content; (export COMMIT=$C $V; python3 -u placa.py $T; echo SAIU \$?) > /content/placa.log 2>&1""", shell=True, start_new_session=True, executable='/bin/bash')
print('LIGOU')
F
cat > olha.py <<'F'
import glob, os
print(open('/content/placa.log').read()[-6000:])
for f in sorted(glob.glob('/content/partes/[!_]*.mp4')) + sorted(glob.glob('/content/partes/[!_]*_png.zip') + glob.glob('/content/luz_medida*.zip') + glob.glob('/content/luz_pacote.zip')): print('PRONTO', f, os.path.getsize(f))
F
para() { for k in 1 2 3; do timeout 60 $K stop -s "$N" && break; sleep 5; done; timeout 60 $K usage | tail -3; }
trap para EXIT; trap 'exit 130' INT TERM
baixa() { $PREFIX/bin/grep '^PRONTO ' log.txt | while read -r _ f t; do case "$f" in */partes/*) s=partes/${f##*/};; *) s=zips/${f##*/};; esac; [ "$(stat -c %s "$s" 2>/dev/null)" = "$t" ] || { timeout 200 $K download -s "$N" "$f" "$s.tmp" < /dev/null > /dev/null 2>&1; [ "$(stat -c %s "$s.tmp" 2>/dev/null)" = "$t" ] && mv "$s.tmp" "$s" && echo "BAIXOU $s"; }; done; }
M=; [ "$PLACA" = T4 ] && M=--high-mem; for k in $(seq "${TENTA:-1}"); do timeout 300 $K new -s "$N" --gpu "$PLACA" $M && break; timeout 60 $K stop -s "$N" > /dev/null 2>&1; [ "$k" = "${TENTA:-1}" ] && { echo "SEM PLACA $PLACA"; exit 1; }; sleep 60; done; I=$(date +%s)
timeout 120 $K exec -s "$N" --timeout 90 -f liga.py || exit 1
while [ $(( $(date +%s) - I )) -lt $(( MAX * 60 )) ]; do sleep 45; timeout 60 $K exec -s "$N" --timeout 45 -f olha.py > log.tmp 2>&1 && cp log.tmp log.txt; baixa; $PREFIX/bin/grep -q '^SAIU' log.txt 2>/dev/null && break; done
timeout 60 $K exec -s "$N" --timeout 45 -f olha.py > log.tmp 2>&1 && cp log.tmp log.txt; baixa; timeout 90 $K download -s "$N" /content/placa.log placa_inteiro.log < /dev/null > /dev/null 2>&1; echo "durou $(( ($(date +%s) - I) / 60 )) min"
