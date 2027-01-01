import glob,re,os
L=open(max(glob.glob('/content/saida/*/log.txt'),key=os.path.getmtime)).read().splitlines()
s=[i for i,l in enumerate(L) if l.startswith('Saved')]; ult=0; an=''
for l in L[s[-2]:s[-1]+1]:
    m=re.search(r'Time:(\d+):([\d.]+) \|',l)
    if not m: continue
    t=int(m[1])*60+float(m[2])
    if t-ult>.25: print(round(t-ult,2),'s depois de:',an[-120:])
    ult=t; an=l
