import subprocess,time
subprocess.run("pkill -f '[c]ontent/rende.py'; pkill -x blender; sleep 1; rm -rf /content/saida /content/saida.zip",shell=True)
subprocess.Popen("nohup python3 /content/rende.py > /content/rende.log 2>&1 &",shell=True); print('recomecou')
