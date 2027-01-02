# prepara os insumos, sobe no release (versao nova, sem apagar nada) e monta a folha de conferencia
set -e
cd "$(dirname "$0")"; $BLENDER -b --python-exit-code 7 -P prepara.py 2>&1 | grep -v -e '^Time:' -e INFO -e '^Saved' -e '^Info' -e 'not available' | tee "$SAIDA/log.txt"
python3 folha.py "$SAIDA/pecas.jpg" 6 320 $PH/soltas/f_*.jpg
cp "$PH/renda.npy" "$PH/praia_renda_v1.npy"; gh release upload etapa1-insumos "$PH/praia_insumos_v3.blend" "$PH/praia_renda_v1.npy" --clobber && echo subiu
