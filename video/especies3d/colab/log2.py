import subprocess; print(subprocess.run("cat /content/fotos.log; free -g | sed -n 2p; ps aux | grep -c [b]lender/blender", shell=True, capture_output=True, text=True).stdout)
