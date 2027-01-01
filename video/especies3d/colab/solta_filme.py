import subprocess, os
subprocess.run("pkill -f '[c]ontent/rende.py'; pkill -x blender", shell=True)
if subprocess.run('pgrep -f "[c]ontent/filme.py"', shell=True, capture_output=True).stdout: print('ja esta rodando')
else: subprocess.Popen('nohup python3 -u /content/filme.py >> /content/filme.log 2>&1', shell=True, start_new_session=True); print('solto')
