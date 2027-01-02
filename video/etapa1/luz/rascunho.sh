# rascunho.sh: movimento leve + rascunho das câmeras da Cena A e da demo + a pinça atravessa o olho? Tudo em cinza, sem Blender
L=$(cd "$(dirname "$0")" && pwd); bash "$L/traz.sh" cenaA 30 || exit 3; B=$PH/blocos/video/etapa1; export ANDAR=$B/andar; cp "$PH/cenaA.npz" "$SAIDA/cenaA_30.npz"; cp "$PH/krav_esqueleto.json" "$SAIDA/"
python3 "$L/rascunho.py" "$PH/cenaA.npz" "$PH/krav_esqueleto.json" "$B/chao" "$L/cameras_a.py" "$SAIDA/rasc_a.jpg" ${1:-1,46,119,121,165,190,250,290,301,319,340,370,390,450,520,599} 4 || exit 5
python3 "$L/rascunho.py" "$PH/cenaA.npz" "$PH/krav_esqueleto.json" "$B/chao" "$L/cameras_demo.py" "$SAIDA/rasc_demo.jpg" 1,75,145,601,690,750,780,810,840,880,889,899 4
