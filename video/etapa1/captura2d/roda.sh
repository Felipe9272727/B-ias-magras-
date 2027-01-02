# roda.sh <leve|torch> <script.py> <argumentos...>   prepara o python e roda
set -e
python3 -m venv --system-site-packages ~/v
~/v/bin/pip -q install opencv-python-headless matplotlib
if [ "$1" = torch ]; then
  ~/v/bin/pip -q install torch --index-url https://download.pytorch.org/whl/cpu
  ~/v/bin/pip -q install einshape dm-tree
  ~/v/bin/pip -q install --no-deps "tapnet @ git+https://github.com/google-deepmind/tapnet.git"
  curl -fsSL --retry 4 -o $PH/bootstapir.pt https://huggingface.co/google/tapnet/resolve/main/bootstapir_checkpoint_v2.pt
fi
shift
p=video/etapa1/captura2d/$1
shift
~/v/bin/python $p "$@"
