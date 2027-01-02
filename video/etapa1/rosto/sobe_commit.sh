# sobe_commit.sh <nome> <commit>: constrói o rosto com o código de um commit já visto em foto, sobe para o release e testa o arquivo baixado de volta do release. nunca troca arquivo que já existe
set -e; V=$1; C=$2; D=$PH/fonte; git fetch -q --depth 1 origin $C; git worktree add -f $D $C > /dev/null; B=$D/video/etapa1/rosto
bash $B/publica.sh $V -
cp $SAIDA/rosto_esqueleto.json $PH/rosto_esqueleto_$V.json; gh release upload etapa1-insumos $PH/rosto_esqueleto_$V.json
rm -f $PH/rosto_$V.blend; gh release download etapa1-insumos -p rosto_$V.blend -D $SAIDA; sha256sum $SAIDA/rosto_$V.blend
CORPO=${CORPO:-v8} bash $B/encaixe_teste.sh $V; gh release view etapa1-insumos --json assets -q '.assets[]|select(.name|startswith("rosto_"))|[.name,.size]|@tsv'; rm -f $SAIDA/rosto_$V.blend
