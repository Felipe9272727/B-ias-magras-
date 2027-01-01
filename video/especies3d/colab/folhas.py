import glob
from PIL import Image, ImageDraw
D=sorted(glob.glob('/content/fotos/*/')); n=0
for k in range(0,len(D),5):
    im=Image.new('RGB',(4*560,5*315)); d=ImageDraw.Draw(im)
    for r,p in enumerate(D[k:k+5]):
        for c,f in enumerate(sorted(glob.glob(p+'*.jpg'))[:4]): im.paste(Image.open(f).resize((560,315)),(c*560,r*315)); d.text((c*560+6,r*315+4),f[15:-4],fill=(255,255,0))
    im.save(f'/content/folhas_{k//5}.jpg',quality=86); n+=1
print('FOLHAS',n)
