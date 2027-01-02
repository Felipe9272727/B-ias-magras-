# v0.sh: escaneamento cru -> corpo_base_v0.blend no release
bash video/etapa1/corpo/prepara.sh glb && $BLENDER -b --python-exit-code 7 -P video/etapa1/corpo/v0.py && ls -la $PH/*.blend && { [ "$1" = prova ] || gh release upload etapa1-insumos $PH/corpo_base_v0.blend $PH/corpo_base_v0.npz --clobber; }
