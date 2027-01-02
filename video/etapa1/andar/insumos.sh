# insumos.sh: traz para $PH o que é dos outros blocos (chão, corpo, relógio, câmeras). Usar com ". insumos.sh"
git fetch -q --depth 1 origin etapa1-chao && git archive FETCH_HEAD video/etapa1/chao | tar x -C $PH
git fetch -q --depth 1 origin etapa1-corpo && git archive FETCH_HEAD video/etapa1/corpo | tar x
git fetch -q --depth 1 origin etapa1-luz && git archive FETCH_HEAD video/etapa1/luz | tar x -C $PH; echo luz $(git rev-parse --short FETCH_HEAD)
git fetch -q --depth 1 origin etapa1 && git archive FETCH_HEAD video/etapa1/cena_a | tar x -C $PH
C=$PH/video/etapa1/chao; E=$A/esqueleto_krav.json
