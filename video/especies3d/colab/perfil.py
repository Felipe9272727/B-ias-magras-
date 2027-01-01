import glob,re,subprocess,os
L=open(max(glob.glob('/content/saida/*/log.txt'),key=os.path.getmtime)).read().splitlines()
s=[i for i,l in enumerate(L) if l.startswith('Saved')]; print('salvos',len(s))
if len(s)>1:
    ult=0; a,b=s[-2],s[-1]
    for l in L[a:b+3]:
        m=re.search(r'Time:(\d+):([\d.]+)',l); t=int(m[1])*60+float(m[2]) if m else None
        if t is None: print('   ',l[:150]); continue
        if t-ult>.35: print(round(ult,2),'->',round(t,2), l[-110:])
        ult=t
print(subprocess.run("grep -i 'warn\\|fail\\|denois' $(ls -t /content/saida/*/log.txt | head -1) | sort | uniq -c | sort -rn | cut -c1-200 | head -5",shell=True,capture_output=True,text=True).stdout)
