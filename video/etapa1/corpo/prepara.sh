# prepara.sh: material que os scripts do corpo usam dentro da nuvem (scipy, pillow e o escaneamento)
# uso: bash corpo/prepara.sh [glb] [insumo...]   glb = baixa o escaneamento original; o resto vem do release
set -e
P=$(command ls -d $HOME/blender/4.2/python/bin/python3.* | grep -v config | head -1)
$P -m ensurepip > /dev/null 2>&1 || true
$P -m pip install -q --no-deps --target $PH/pip scipy==1.14.1 pillow==10.4.0 2>&1 | tail -1 || true
for a in "$@"; do
  if [ "$a" = glb ]; then
    curl -fsSL --retry 5 -o $PH/convexus.glb https://huggingface.co/datasets/YiboZhang2001/TexVerse/resolve/main/glbs/glbs_4k/000-023/18274b2d31cb4c58aba07c5f9c6fa950_4096.glb
  else
    gh release download etapa1-insumos -p "$a" -D $PH --clobber
  fi
done
ls -la $PH
