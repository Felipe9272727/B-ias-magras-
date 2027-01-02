import subprocess
print(subprocess.run("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader; nproc; free -g | sed -n 2p; df -h /content | tail -1; python3 -c 'import torch;print(torch.__version__, torch.cuda.is_available())'", shell=True, capture_output=True, text=True).stdout)
