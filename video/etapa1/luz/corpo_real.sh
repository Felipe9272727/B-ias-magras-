# corpo_real.sh: o mesmo que roda.sh, com o corpo articulado do bloco CORPO.  uso: CORPO e ESQ na frente, ou os do teste t2
export ESQ=${ESQ:-corpo_esqueleto_t2.json}; C=${CORPO:-corpo_krav_t2.blend}; bash "$(dirname "$0")/roda.sh" "$@" corpo=$C
