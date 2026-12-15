from director import *
from PIL import Image,ImageDraw,ImageFont
import sys,subprocess as sp
blocks=read('timeline.json')
def frame(b,k):
 for r in b['shots']:
  if r['first']<=k<r['last']:break
 e=k/30
 u=(k-r['first'])/r['n']
 clock=(b['lo']+k)/30
 t=lerp(r['a'],r['b'],u)
 if b['id']=='dobro':
  t=(286.1833333+((e-1.11)/2.95))
 i=r['who'];which=r['cam']
 sig=-10.
 if b['id']=='luzes':sig=e-4.31
 return t,i,which,u,r['n']/30,clock,sig
def S(r,xx,yy,zz):
 v=r.vp@np.array([xx,yy,zz,1.]);return (640+640*v[0]/v[3],360-360*v[1]/v[3],v[3]) if v[3]>.03 else (-1000,-1000,-1)
def sample(r,stage,b,k):
 t,i,which,u,d,clock,sig=frame(b,k)
 stage.compose(t,i,which,u,d,clock,sig)
 im=Image.frombytes('RGBA',(r.w,r.h),r.render(),'raw','RGBA',0,-1).convert('RGB')
 return im
def allpics():
 r=Renderer(448,252,560);stage=Stage(r)
 jobs=[];p=Path('tmp/qa/film');p.mkdir(exist_ok=True);nt=0
 for j,b in enumerate(blocks):
  for h,s in enumerate(b['shots']):
   jobs.append([j,h,b,s])
 for k in range(0,len(jobs),12):
  sheet=Image.new('RGB',(320*4,199*12),(20,22,45));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('mono.ttf',14)
  for q,(j,h,b,s)in enumerate(jobs[k:k+12]):
   draw.text((4,q*199),f"{k+q}  {timecode((b['lo']+s['first'])/30)}  {j}.{h}   {b['id']}    {names[s['who']]}   {s['cam']}   {s['a']:.2f} a {s['b']:.2f}",font=font)
   for idx,f in enumerate((.033,.371,.641,.965)):
    fr=int(s['first']+f*s['n'])
    im=sample(r,stage,b,fr);im.save(p/f"{k+q:03}_{idx}.jpg",quality=92)
    sheet.paste(im.resize((320,180)),(idx*320,q*199+19))
  sheet.save('tmp/qa/look%02d.jpg'%(k//12),quality=91);print('done',k,flush=True)
if __name__=='__main__':allpics()
