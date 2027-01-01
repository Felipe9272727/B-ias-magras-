import glob,re,subprocess
L=open(sorted(glob.glob('/content/saida/*/log.txt'))[0]).read().splitlines()
k=[i for i,l in enumerate(L) if l.startswith('Fra:644')]; 
if k:
    ult=None
    for l in L[k[0]:k[-1]+4]:
        m=re.search(r'Time:(\d+):([\d.]+)',l); t=int(m[1])*60+float(m[2]) if m else None
        if t is not None and (ult is None or t-ult>.12 or 'Sample' in l and 'Sample 0' in l): print(round(t,2), l.split('|')[-1].strip()[:90] , '|', l.split('|')[-2].strip()[:60])
        if t is not None: ult=t
        elif l.strip(): print('   ',l[:120])
print(subprocess.run("grep -n 'denois' /content/r/video/scripts/esp_base.py | cut -c1-60; tail -3 /content/rende.log; top -b -n1 | head -10 | tail -4",shell=True,capture_output=True,text=True).stdout)
