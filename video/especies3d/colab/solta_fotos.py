import subprocess
open('/content/ramo_fotos.txt', 'w').write('especies-lote-dir3')
subprocess.run('pkill -9 -f "[c]ontent/fotos.py"', shell=True)
subprocess.Popen('nohup python3 -u /content/fotos.py > /content/fotos.log 2>&1', shell=True, start_new_session=True); print('solto')
