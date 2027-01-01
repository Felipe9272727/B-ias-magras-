import glob,os,subprocess
for d in sorted(glob.glob('/content/saida/*')):
    f=sorted(glob.glob(d+'/*.jpg')); t=[os.path.getmtime(x) for x in f]
    print(os.path.basename(d),len(f),[round(b-a,1) for a,b in zip(t,t[1:])])
print(subprocess.run("grep -h 'TEMPO\\|COSTURA\\|GPU\\|Error' /content/saida/*/log.txt; tail -4 /content/rende.log; nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; nproc; ls -la /content/saida.zip",shell=True,capture_output=True,text=True).stdout)
