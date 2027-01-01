import glob,subprocess
f=sorted(glob.glob('/content/filme/02h/*.jpg')); q=[int(x[-9:-4]) for x in f]; L=[]; 
B=[]; 
for a in q:
    if B and a==B[-1][-1]+2: B[-1].append(a)
    else: B.append([a])
print([(b[0],b[-1],len(b)) for b in B]); b=max(B,key=len)
open('/content/l.txt','w').write(''.join(f"file '/content/filme/02h/{a:05d}.jpg'\nduration 0.033333\n" for a in b))
print(subprocess.run("ffmpeg -v error -y -f concat -safe 0 -i /content/l.txt -vf fps=30,scale=1280:-2:flags=lanczos -c:v libx264 -crf 19 -pix_fmt yuv420p /content/clipe.mp4; ls -la /content/clipe.mp4",shell=True,capture_output=True,text=True)); print(open('/content/fotos.log').read()[-900:])
