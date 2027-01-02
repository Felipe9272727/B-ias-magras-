# corpo_real.sh: o mesmo que roda.sh, com o corpo articulado do bloco CORPO.  uso: CORPO e ESQ na frente, ou os v1
export ESQ=${ESQ:-corpo_esqueleto_v1.json}; C=${CORPO:-corpo_krav_v1.blend}; bash "$(dirname "$0")/roda.sh" "$@" corpo=$C
