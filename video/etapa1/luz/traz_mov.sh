# traz_mov.sh: só o movimento, leve (30 por segundo), para rascunhar câmeras no celular
L=$(cd "$(dirname "$0")" && pwd); bash "$L/traz.sh" cenaA 30 && cp "$PH/cenaA.npz" "$SAIDA/cenaA_30.npz" && cp "$PH/krav_esqueleto.json" "$SAIDA/" && ls -la "$SAIDA"
