# simula a areia do buraco (python comum + gcc), guarda o resultado no release e deixa a folha e o mapa de altura no artefato
# uso: buraco.sh [tempo final] [grão médio em mm] [nome do ensaio] [commit do bloco andar | andar_xxx.npz do release]      com o .npz, as patas e as duas pinças de verdade entram na conta
# o insumo sai como chao_reacao_<nome>.npz; nome novo a cada ensaio, para nunca trocar o que outro bloco já usa
set -e
aqui=$(cd "$(dirname "$0")" && pwd); nproc; A=""
if [[ "$4" == *.npz ]]; then A=$PH/$4; gh release download etapa1-insumos -p "$4" -D $PH --clobber; export MAOS=1          # movimento pronto do ANDAR: patas e pinças de verdade
elif [ -n "$4" ]; then
  U=https://github.com/Felipe9272727/B-ias-magras-.git
  for b in "andar $4" "corpo ${CORPO:-HEAD}"; do set -- $b "$@"; n=$1; v=$2; shift 2; git clone -q --depth 40 --filter=blob:none --no-checkout -b etapa1-$n $U $PH/_$n; (cd $PH/_$n && git sparse-checkout set --no-cone "/video/etapa1/$n/" && git checkout -q $v); done
  E=$PH/_corpo/video/etapa1/corpo/krav_esqueleto.json; [ -f "$E" ] || E=$PH/_andar/video/etapa1/andar/esqueleto_prov.json
  A=$PH/andar.npz; python3 $aqui/patas.py $PH/_andar/video/etapa1/andar $E $A
fi
python3 $aqui/buraco.py $SAIDA "$1" "$2" "$3" $A
if [ -z "$SEM_RELEASE" ]; then gh release upload etapa1-insumos $SAIDA/chao_reacao_$3.npz --clobber; fi
mv $SAIDA/chao_reacao_$3.npz /tmp/; ls -l /tmp/chao_reacao_$3.npz $SAIDA
