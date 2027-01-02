# corpo_real.sh: o mesmo que roda.sh, com o corpo articulado do bloco CORPO.  corpo e esqueleto: os de blocos.txt, ou CORPO e ESQ na frente
L=$(dirname "$0"); C=${CORPO:-$(awk '$1=="boneco"{print $2}' "$L/blocos.txt")}; bash "$L/roda.sh" "$@" corpo=$C
