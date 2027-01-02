# simula a areia do buraco (python comum + gcc), guarda o resultado no release e deixa a folha no artefato
set -e
aqui=$(cd "$(dirname "$0")" && pwd); nproc
python3 $aqui/buraco.py $SAIDA "$@"
if [ -z "$SEM_RELEASE" ]; then gh release upload etapa1-insumos $SAIDA/chao_reacao_v1.npz --clobber; fi
mv $SAIDA/chao_reacao_v1.npz /tmp/; ls -l /tmp/chao_reacao_v1.npz
