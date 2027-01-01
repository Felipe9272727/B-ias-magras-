import subprocess,glob,os
for d in sorted(glob.glob('/content/filme/*/')):
    t=sorted(os.path.getmtime(f) for f in glob.glob(d+'*.jpg')); 
    if len(t)>6: print(d[15:-1],len(t),'ultimos 10 min:',sum(x>t[-1]-600 for x in t),'s/quadro',round((t[-1]-t[-21 if len(t)>21 else 0])/min(20,len(t)-1),2))
print(subprocess.run("f=$(ls -t /content/filme/log_*.txt | head -1); grep '^Fra' $f | tail -400 | awk -F'Time:' '{split($2,a,\" \"); print a[1], $0}' | cut -c1-9,60-210 | awk '{split($1,t,\":\"); s=t[1]*60+t[2]; if (s-p>.4) print p\" -> \"s, l; p=s; l=$0}' | tail -14; uptime",shell=True,capture_output=True,text=True).stdout)
