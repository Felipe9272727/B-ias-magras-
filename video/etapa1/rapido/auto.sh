# auto.sh <plano:quadros> ...  [chave=valor...]: máquina limpa, sem nenhum bloco nem insumo: o render acha a marca em luz/prontos.txt, baixa a cena pronta do release e desenha. É o que a placa vai fazer. DOIS processos do mesmo plano entram juntos: só um baixa
P=$(cd "$(dirname "$0")" && pwd); L=$P/../luz; R=(); S=(); for a in "$@"; do case "$a" in *=*) R+=("$a");; *) S+=("$a");; esac; done; cat "$L/prontos.txt"; ls "$PH" | head -3; lscpu | grep 'Model name'
for s in "${S[@]}"; do N=${s%%:*}; Q=${s#*:}; X=(); case $N in D*) X+=(cameras=luz/cameras_demo.py);; esac; [ $N = D2 ] && X+=(corpo=nenhum); mkdir -p "$SAIDA/$N"; t=$(date +%s)
  for i in 1 2; do "$BLENDER" -b --python-exit-code 7 -P "$L/render.py" -- nome=$N plano=$N quadros=$Q passo=$i/2 cena=luz/cena_a.py mov=cenaA.npz "${X[@]}" res=1920x1080 amostras=4 formato=png refaz=1 saida="$SAIDA/$N" pronto=auto "${R[@]}" > "$PH/$N$i.txt" 2>&1 & done; wait
  echo "=== $N em $(( $(date +%s) - t )) s"; for i in 1 2; do grep "MARCAS\|AVISO\|PRONTO\|CENA PRONTA\|QUADRO\|MEDIDA\|Error\|ERRO" "$PH/$N$i.txt" | cut -c1-400; python3 "$L/etapas.py" "$PH/$N$i.txt"; done; rm -rf "$PH"/pronto_$N*
done
