# tenta de 3 em 3 minutos, por no maximo 12 minutos. uso: insiste.sh COMMIT LISTA MINUTOS "opcoes" PLACA...
cd "$(dirname "$0")" || exit 1
F=$(( $(date +%s) + 720 )); n=0
while :; do n=$((n+1)); date -u +"tentativa $n %H:%M:%S"
  bash sessao.sh "$@" > saida_sessao.txt 2>&1; r=$?
  if ! $PREFIX/bin/grep -q '^SEM PLACA' saida_sessao.txt; then echo "SESSAO TERMINOU $r"; tail -40 saida_sessao.txt; exit 0; fi
  $PREFIX/bin/grep -E 'TENTANDO|HTTP|capacity' saida_sessao.txt | cut -c1-160
  [ $(( $(date +%s) + 180 )) -gt $F ] && { echo "SEM VAGA"; exit 3; }
  sleep 180
done
