import glob, subprocess
print(subprocess.run("tail -9 /content/filme.log; ls /content/filme/*.mp4; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; free -g | sed -n 2p", shell=True, capture_output=True, text=True).stdout); print({d.split('/')[-2]: len(glob.glob(d + '*.jpg')) for d in sorted(glob.glob('/content/filme/*/'))})
