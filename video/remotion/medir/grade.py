import glob,sys,os
from PIL import Image,ImageDraw
d,out=sys.argv[1],sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 3; por=int(sys.argv[4]) if len(sys.argv)>4 else 12
F=sorted(glob.glob(d+'/**/t*.jpg',recursive=True),key=lambda p:os.path.basename(p))
W=1920//cols; H=W*9//16
for k in range(0,len(F),por):
    L=F[k:k+por]; im=Image.new('RGB',(W*cols,H*((len(L)+cols-1)//cols)))
    for i,p in enumerate(L):
        a=Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS); ImageDraw.Draw(a).text((6,6),os.path.basename(p)[1:-4],fill='yellow'); im.paste(a,((i%cols)*W,(i//cols)*H))
    im.save(f'{out}_{k//por}.jpg',quality=88)
print(len(F))
