# prepara os insumos, sobe no release (versao nova, sem apagar nada) e monta a folha de conferencia
set -e
cd "$(dirname "$0")"; $BLENDER -b --python-exit-code 7 -P prepara.py | grep -v -e '^Time:' -e INFO -e '^Saved' -e '^Info'
python3 folha.py "$SAIDA/pecas.jpg" 6 1980 $PH/soltas/f_*.jpg
gh release upload etapa1-insumos "$PH/praia_insumos_v1.blend" --clobber && echo subiu
