# publica.sh: constrói o rosto e sobe rosto_<versão>.blend e rosto_recorte_<versão>.npz para o release. nunca troca arquivo que já existe. uso: bash rosto/publica.sh <versão> [vistas separadas por +] [fotos...]
set -e; A=$(dirname $0); V=$1; W=${2:--}; shift; [ $# -gt 0 ] && shift
if gh release view etapa1-insumos --json assets -q '.assets[].name' | grep -qx "rosto_$V.blend"; then echo "rosto_$V.blend já existe no release: use outra versão"; exit 3; fi
cp $A/tudo.sh $PH/tudo_pub.sh; sed -i "s#^mv .*#gh release upload etapa1-insumos \$SAIDA/rosto_\$V.blend \$SAIDA/rosto_recorte_\$V.npz; mv \$SAIDA/rosto_\$V.blend \$PH/#; s#A=\$(dirname \$0)#A=$A#" $PH/tudo_pub.sh
bash $PH/tudo_pub.sh $V "$W" "$@"
