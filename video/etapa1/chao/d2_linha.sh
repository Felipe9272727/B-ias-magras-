# a prova da linha da D2 em cima de um commit antigo do chão: d2_linha.sh <commit>
set -e
git fetch -q --depth 1 origin $1; git worktree add -q --detach /tmp/antigo $1; cp video/etapa1/chao/prova_d2.py video/etapa1/chao/areia.py video/etapa1/chao/graos.py /tmp/antigo/video/etapa1/chao/; cd /tmp/antigo; $BLENDER -b --python-exit-code 7 -P video/etapa1/chao/prova_d2.py -- mancha=0 coisas=1 linha=so $2
