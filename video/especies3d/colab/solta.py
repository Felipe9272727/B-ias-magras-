import subprocess, os
if subprocess.run('pgrep -f "[c]ontent/rende.py"', shell=True, capture_output=True).stdout: print('ja esta rodando')
else: subprocess.Popen('nohup python3 -u /content/rende.py > /content/rende.log 2>&1', shell=True, start_new_session=True, env=dict(os.environ)); print('solto')
