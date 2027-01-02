# corpo_real.sh: o mesmo que roda.sh, com o corpo articulado do bloco CORPO.  uso: CORPO e ESQ na frente, ou os v1
export ESQ=${ESQ:-corpo_esqueleto_v1.json}; L=$(dirname "$0"); C=${CORPO:-$(awk '$1=="boneco"{print $2}' "$L/blocos.txt")}; bash "$L/roda.sh" "$@" corpo=$C
