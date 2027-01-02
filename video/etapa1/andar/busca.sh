# busca.sh <qual> <de quantas>: as linhas de busca.txt que cabem a esta máquina, quatro por vez. Linha = nome | graus somados ao jeito | passadas | começo fim voltas lados. Nome que começa com v vai ao release como andar_maos_<nome>.npz
set -e
A=video/etapa1/andar; export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 PH=${PH:-$HOME/ph}; . $A/insumos.sh; rm -f $C/reacao_altura.npz; export PYTHONPATH=$PWD/$A:$C
n=0
while IFS='|' read -r nome jeito passadas resto; do
  n=$((n+1)); [ $(( (n-1) % $2 )) = $1 ] || continue
  ( JEITO_MAIS="$jeito" PASSADAS="$passadas" python3 $A/maos.py $E $C $SAIDA/$nome.npz $resto $PH/video/etapa1/luz/cameras_a.py > $SAIDA/$nome.txt 2>&1; echo "$nome |$jeito|$passadas" >> $SAIDA/$nome.txt
    case $nome in v*) cp $SAIDA/$nome.npz $SAIDA/andar_maos_$nome.npz; gh release upload etapa1-insumos $SAIDA/andar_maos_$nome.npz;; esac ) &
  [ $(jobs -r | wc -l) -ge 4 ] && wait -n || true
done < <(grep -v '^#\|^$' $A/busca.txt)
wait; ls $SAIDA
