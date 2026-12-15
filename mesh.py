"""Meshes of GP do Pastel. World is in metres. Local cars face forward along +Z."""
from math import *
from functools import lru_cache
from contextlib import contextmanager
from pathlib import Path
import numpy as np
from grid import *
import arte as art
from arte import box,txt,push,pop,poly,line,ell,lin
ink='111631';steel='323755';white='fff8dc';gold='ffdb28';teal='44f9de';red='ff3453'
class Atlas:
 def __init__(self,size=2048):
  self.s=size;art.setup(size,size);self.x=4;self.y=4;self.row=0;self.uv={}
 def begin(self,key,w,h):
  if self.x+w+6>self.s:self.y+=self.row+6;self.x=4;self.row=0
  assert self.y+h<self.s,(key,self.y+h)
  self.uv[key]=[(self.x+1.)/self.s,(self.y+1.)/self.s,(self.x+w-1.)/self.s,(self.y+h-1.)/self.s]
  push(self.x,self.y)
  art.c.clipRect(art.s.Rect.MakeXYWH(0,0,w,h))
  self.x+=w+6;self.row=max(h,self.row)
 def end(self):pop()
 def sign(self,key,msg,bg,col,w=460,h=107,angle=0,accent=None,f=0):
  self.begin(key,w,h)
  box(0,0,w,h,bg)
  if accent:
   for j in range(-3,5):
    x=w-60+j*27;poly([(x,0),(x+13,0),(x-45,h),(x-58,h)],accent)
   box(0,0,w,6,col);box(0,h-6,w,6,col)
  push(w*.5-(36 if accent else 0),h*.5,1,angle)
  txt(msg,0,h*.28,h*.845 if f==0 else h*.73,col,f,.5,w-(178 if accent else 15));pop()
  self.end()
 def generate(self):
  for i,n in enumerate(names):
   cl=colors[i];self.sign('id'+str(i),n.upper(),ink,cl,244,68,0,None,1)
   self.begin('num'+str(i),100,100)
   ell(50,50,49,49,ink);ell(50,50,46,46,'fff9dc');ell(50,50,40,40,cl,5)
   txt(str(numbers[i]),49,72,66,ink,0,.5,69);self.end()
  for msg,key,bg,col,w in [
    ('GP DO PASTEL','gp',ink,gold,784),('FELIPEX007','felipe',gold,ink,524),('TURBO','turbo','253066','56faff',366),('PASTELARIA','feira',red,white,540),
    ('AQUI TEM CALDO DE CANA','caldo','15905d',white,624),('R$ 5','cinco',gold,ink,205),('BOX','box',white,ink,260),('PATO GAMER','pato','006f99',gold,512),('SALTO','salto','963cb0',white,341),
    ('PÉ NA TÁBUA','pe','f43b49',white,490),('PNEUS','pneu','293569',white,391),('FEIRA','market','50df9d',ink,335),('100','100',white,ink,186),('50','50',white,ink,160),('200','200',white,ink,186),
    ('MORRO DO VENTO','serra','106987',white,575),('Ó O MURO','wall',gold,ink,453),('SÓ MAIS UMA VOLTA','volta','f34565',white,700),('MARÉ ALTA','praia','079eab',white,466),('SEGURA O PASTEL','segura',ink,white,706)]:
   self.sign(key,msg,bg,col,w,115,0,None if w<250 else '500a1446')
  for key in ['left','right','boost','checker','mark','start','fence']:
   self.begin(key,256,104)
   if key in ('left','right','boost'):
    box(0,0,256,104,'18cfec' if key=='boost' else ink)
    for j in range(-1,5):
     x=64*j+3
     xy=[(x,6),(x+30,6),(x+61,52),(x+30,98),(x,98),(x+30,52)]
     if key=='left':xy=[(256-a,b)for a,b in xy]
     poly(xy,white if key=='boost' else gold)
   if key=='checker':
    for i in range(10):
     for k in range(4):box(i*25.6,k*26,26.6,27,white if (i+k)%2 else ink)
   if key=='mark':
    box(0,0,256,104,'3b4056');box(0,7,256,9,'f2f3e9');box(0,88,256,9,'f2f3e9');box(6,6,9,92,'f2f3e9')
   if key=='start':box(0,0,256,104,red);txt('LARGADA',127,80,87,white)
   if key=='fence':
    for i in range(-8,12):
     line(i*26,0,i*26+104,104,'304668',2)
     line(i*26,104,i*26+104,0,'304668',2)
   self.end()
  self.begin('flag',196,134);box(0,0,196,134,'009b51')
  poly([(11,67),(98,12),(185,67),(98,122)],'ffdd35');ell(98,67,33,33,'194488')
  poly([(67,60),(94,59,126,78)],white,8,False)
  self.end()
  self.begin('driver',134,130)
  ell(67,65,63,63,ink);ell(67,65,52,52,'374567');ell(67,65,43,43,ink)
  txt('FX',65,85,59,gold);self.end()
  self.pixels=art.buf.copy()
  art.setup()
atlas=Atlas();atlas.generate()
def normalize(v):
 x,y,z=v;g=sqrt(x*x+y*y+z*z)
 if g<1.e-8:return (0.,1.,0.)
 return (x/g,y/g,z/g)
def cross(a,b):
 x,y,z=a;u,v,w=b;return (y*w-z*v,z*u-x*w,x*v-y*u)
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def normal(a,b,c):return normalize(cross(sub(b,a),sub(c,a)))
def unit(a):return a/max(1e-10,np.linalg.norm(a))
@lru_cache(maxsize=2048)
def color(h):
 if isinstance(h,tuple):return h
 return tuple(int(h[k:k+2],16)/255 for k in (0,2,4))
def tint(h,k):return tuple(min(1.,k*x)for x in color(h))
def mat(x=0,y=0,z=0,ry=0,rx=0,rz=0,k=1):
 c,s=cos(ry),sin(ry);d,f=cos(rx),sin(rx);a,b=cos(rz),sin(rz)
 m=np.array([[c*a+s*f*b,-c*b+s*f*a,s*d,x],[d*b,d*a,-f,y],[-s*a+c*f*b,s*b+c*f*a,c*d,z],[0,0,0,1]],'f')
 if k!=1:m[:3,:3]*=k
 return m
def axes(p,right,up,front):
 return np.array([(*right,0),(*up,0),(*front,0),(*p,1)],'f').T
def plane(p,theta,pitch=0,roll=0):
 u=cos(theta);v=sin(theta)
 return axes(p,(-v,0,u),(0,1,0),(u,0,v))@mat(rx=-pitch,rz=roll)
class Geo:
 def __init__(self):self.v=[];self.stack=[None]
 @contextmanager
 def move(self,*args,tf=None,**kw):
  z=mat(*args,**kw) if tf is None else tf
  prev=self.stack[-1]
  self.stack.append(z if prev is None else prev@z)
  yield
  self.stack.pop()
 def add(self,vs,h,m=0,n=None,key=None):
  pos=self.stack[-1]
  if n is None:n=normal(*vs[:3])
  if pos is not None:
   f=pos.ravel().tolist();aa,ab,ac,ad,ba,bb,bc,bd,ca,cb,cc,cd=f[:12]
   vs=[(x*aa+y*ab+z*ac+ad,x*ba+y*bb+z*bc+bd,x*ca+y*cb+z*cc+cd)for x,y,z in vs]
   if n is not None:
    x,y,z=n;n=normalize((x*aa+y*ab+z*ac,x*ba+y*bb+z*bc,x*ca+y*cb+z*cc))
  co=color(h);c=(*n,*co,m)
  us=[(-1.,-1.)]*4
  if key:
   u,v,w,t=atlas.uv[key];us=[(u,t),(w,t),(w,v),(u,v)]
  rows=[(*p,*c,*uv)for p,uv in zip(vs,us)]
  self.v.extend(rows[:3])
  if len(vs)==4:self.v.extend((rows[0],rows[2],rows[3]))
 def cube(self,x,y,z,w,a,d,h,m=0,top=None):
  u,v=w/2,a/2;t=d/2
  lo=x-u;hi=x+u;dn=y-v;up=y+v;near=z-t;far=z+t
  p=[(lo,dn,near),(hi,dn,near),(hi,dn,far),(lo,dn,far),(lo,up,near),(hi,up,near),(hi,up,far),(lo,up,far)]
  for inds,n in [((0,1,2,3),(0,-1,0)),((4,7,6,5),(0,1,0)),((0,4,5,1),(0,0,-1)),((2,6,7,3),(0,0,1)),((0,3,7,4),(-1,0,0)),((1,5,6,2),(1,0,0))]:
   self.add([p[i]for i in inds],top if top and n[1]>0 else h,m,n)
 def card(self,x,y,z,w,h,key,side=-1,m=1):
  d=w*.5;v=h*.5
  self.add([(x+side*d,y-v,z),(x-side*d,y-v,z),(x-side*d,y+v,z),(x+side*d,y+v,z)],'ffffff',m,(0,0,side),key)
 def rings(self,rows,h,m=0,face=False):
  for j,(a,b) in enumerate(zip(rows,rows[1:])):
   co=h[j] if isinstance(h,list) else h
   for i in range(len(a)):
    k=(i+1)%len(a);quad=[a[i],a[k],b[k],b[i]]
    if face:quad.reverse()
    if quad[0]==quad[1]:quad.pop(0)
    if quad[-1]==quad[-2]:quad.pop()
    if len(quad)<3:continue
    self.add(quad,co,m)
 def cyl(self,x,y,z,r,H,h,m=0,up=None,count=10,cap=True):
  top=r if up is None else up
  rows=[[(x+rr*cos(a),yy,z-rr*sin(a))for a in angles(count)]for rr,yy in [(r,y-H/2),(top,y+H/2)]]
  self.rings(rows,h,m)
  if cap:
   for i,j in [(0,-1),(1,1)]:
    if i==1 and top==0:break
    rr=rows[i]
    for a,b in zip(rr[1:],rr[2:]):self.add([rr[0],a,b],h,m,(0,j,0))
 def ball(self,x,y,z,w,H,d,h,m=0,count=10,n=6,power=1.):
  def pp(v):return copysign(abs(v)**power,v)
  rows=[]
  for j in range(n+1):
   a=pi*(j/n-.5);r=pp(cos(a)) if j and j<n else 0
   rows.append([(x+w*.5*r*pp(cos(b)),y+H*.5*pp(sin(a)),z-d*.5*r*pp(sin(b)))for b in angles(count)])
  self.rings(rows,h,m)
 def beam(self,p,q,r,h,m=0,count=6,w2=None):
  v=np.array(q)-p;up=unit(v);t=unit(np.cross([0,0,1]if abs(up[2])<.94 else [1,0,0],up))
  k=np.cross(t,up);length=np.linalg.norm(v)
  with self.move(tf=axes((np.array(p)+q)*.5,t,up,k)):self.cyl(0,0,0,r,length,h,m,w2,count,False)
 def hull(self,profile,h,m=0):
  # vehicle sections from rear to nose, widths and heights
  rows=[]
  for z,w,lo,hi,c in profile:
   r=min((hi-lo)*.42,c)
   rows.append([(-w+c,lo,z),(-w,lo+r,z),(-w,hi-r,z),(-w+c,hi,z),(w-c,hi,z),(w,hi-r,z),(w,lo+r,z),(w-c,lo,z)])
  self.rings(rows,h,m,True)
  for face,s in [(rows[0],-1),(rows[-1],1)]:
   for a,b in zip(face[1:],face[2:]):self.add([face[0],a,b],h if not isinstance(h,list) else h[0 if s<0 else -1],m,(0,0,s))
 def bake(self):return np.array(self.v,'f')
@lru_cache(None)
def angles(n):return tuple(i*2*pi/n for i in range(n))
if __name__=='__main__':
 print('atlas',atlas.x,atlas.y,atlas.s)
