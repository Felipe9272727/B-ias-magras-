"""Direction of photography. The race clock only samples the archived telemetry."""
from drawgl import *
from island import here,World,ang,curv,H,right,left,L,grade,pt,at,bank,soda,rf
from cars import wh,chassis,helmet,wheel,face
from verify import z,ev,ds,st,rl,status
from scipy.ndimage import gaussian_filter1d
from bisect import bisect_right
from random import Random
z=z.astype('f8')
sm=gaussian_filter1d(z[:,:,[0,1,4,6,11]],3.9,axis=0,mode='nearest')
pos=z[:,:,13].astype(int);bypos=pos.argsort(axis=1)
evtimes=[f/60 for f,*_ in ev];starts=[a['f']/60 for a in st];turns=starts[::3]+[498.829071]
decks=np.array([st[c]['order']for c in range(18)])
def clamp(a,x=0,y=1):return min(max(a,x),y)
def lerp(a,b,u):return a+(b-a)*u
def smth(u):u=clamp(u);return u*u*(3-2*u)
def bracket(t):
 t=clamp(t*20,0,len(z)-1)
 i=min(int(t),len(z)-2);return i,t-i
def measured(t):
 i,k=bracket(t);u=z[i];v=z[i+1];res=lerp(u,v,k)
 if t>500.45:res[:,0]+=res[:,2]*(t-500.45)
 res[:,12:]=z[i+(k>=.5),:,12:]
 spin=v[:,9]-u[:,9];res[:,9]-=np.rint(spin/(2*pi))*(2*pi*k)
 return res
def tracking(t,i):
 j,k=bracket(t);q=lerp(sm[j,i],sm[j+1,i],k)
 if t>500.45:q[0]+=z[-1,i,2]*(t-500.45)
 return q
def recent(t,n=1.05):
 return ev[bisect_right(evtimes,t-n):bisect_right(evtimes,t)]
def rank(t,k=0):return bypos[int(clamp(t*20+.5,0,len(z)-1)),k]
def who(i,t):
 if isinstance(i,str):return int(rank(t,int(i[1:])-1))
 return i
# shots track the name of the driver throughout, including on a replay
def worldpos(sub,h=0):return np.array(pt(sub[0],sub[1],sub[4]+h))
def point(t,i):return worldpos(measured(t)[i])
def drot(t):return atan2(sin(t),cos(t))
def cpos(s,d=0,h=0):
 j=int(s%L)
 return np.array(pt(s,clamp(d,left[j]+.89,right[j]-.89),h))
def cam(t,i,what,u=.5,dur=4,clock=None):
 if clock is None:clock=t
 q=measured(t);sub=q[i];a,b,h,yaw,skid=tracking(t,i)
 x,d,v,lat,y=sub[:5];anchor=worldpos(sub,1.01)
 if what.startswith('!'):what=what[1:];side=-1
 else:side=1
 h=clamp(h,0,7);e=smth(u);fov=44.;roll=-clamp(bank[int(a%L)]*.67,-.13,.13)
 accel=(sub[12]>5 or sub[21]>0 or sub[18]>4)
 dynam=sin(2*pi*u)
 vv=gaussian_filter1d if False else v/40
 shake=.013*vv*(1+skid)
 nudge=sin(35.17*clock)*shake+sin(64.7*clock)*.43*shake
 target=cpos(a,b,1.14+h);boost=sm[min(round(max(t,0)*20),len(sm)-1),i,4]
 # lateral tracking uses a smaller angle than the steering so collisions remain readable
 if what in ('atrás','seguir','turbo','rastro','chase'):
  dist=8.45+e*1.61 if what!='rastro' else 12.39-e*2.23
  lift=3.86+e*.87+skid*.36
  if what=='turbo':dist=6.47+2.67*e;lift=2.81+e*.61
  if what=='rastro':lift=6.23-.83*e
  b1=clamp(b*.938-side*1.46*cos(u*pi)-yaw*1.68,b-3,b+3)
  eye=cpos(a-dist,b1,lift+h*.66+nudge)
  goal=cpos(a+3.47,b*.86+1.61*yaw,1.24+h*.7+.14*e)
  fov=47.3+2.84*e+clamp(vv-.72,0,1)*8
  if what=='turbo':fov+=3.4
  roll-=yaw*.154
 elif what in ('cara','rosto','grid','frente','olho','retrovisor'):
  dist={'cara':6.17,'rosto':4.52,'grid':5.32,'frente':9.32,'olho':3.97,'retrovisor':6.26}[what]
  lift={'cara':2.31,'rosto':1.68,'grid':1.95,'frente':4.42,'olho':1.59,'retrovisor':2.31}[what]
  eye=cpos(a+dist-.61*e,b+side*(1.97-2.17*e) if what!='frente' else .73*b+2.14*side*dynam,lift+.32*e+h*.84+nudge)
  goal=cpos(a-1.61 if what=='frente'else a-.11,b,1.24+(what in ('rosto','olho'))*.161+h)
  fov=(42. if what!='olho' else 35.7)+1.9*(1-e);roll=.63*bank[int(a%L)]-yaw*.081
 elif what in ('roda','lateral','lado','briga','trilho'):
  # Travelling shot just over the edge of the barrier.
  j=int(a%L);outside=left[j]+.36 if side<0 else right[j]-.36
  xoffset=(-5+10*e) if what!='briga' else 7.-12.4*e
  if what=='roda':xoffset=2.3-e*4.5
  if what=='trilho':xoffset=-9.+e*4.
  sidepos=clamp(b+side*(5.1 if what=='roda' else 11.8),left[j]+.37,right[j]-.37)
  up=1.47 if what=='roda' else 3.51 if what=='lado' else 6.95 if what=='briga' else 4.75
  factor=h*.56
  if abs(b-sidepos)<3.25:
   up+=3.35*(1-smth(abs(b-sidepos)/3.25))
   xoffset-=.31
   sidepos=clamp(b+side*3.25,left[j]-1.94,right[j]+1.94)
  if min(sidepos-left[j],right[j]-sidepos)<1.05:up=max(3.86,up)
  eye=np.array(pt(a+xoffset,sidepos,up+factor+1.08*sin(u*pi)+nudge))
  goal=target*.9+cpos(a+5.,b*.9,1.25+h)*.1
  fov={'roda':43,'briga':52,'trilho':41}.get(what,45)+3.2*e;roll=side*.034*sin(pi*u)
 elif what in ('alto','aerea','grupo','mapa','helicoptero','meio','voar','cima'):
  j=int(a%L);fc=side*(.5+.5*cos(pi*u))
  elev,delta,off,fov={'alto':(19.,15.,4.,42.),'aerea':(31.,24.,14.,39.),'grupo':(12.65,18.,2.8,44.),'mapa':(79.,56.,22.,41.),'helicoptero':(46.,1.,4.,52.),'meio':(9.1,13.,2.73,47.),'voar':(15.,-12.,2.11,44.),'cima':(23.,5.3,1.27,45.)}[what]
  k=1+.115*cos(u*pi)
  offset=off*side*cos(u*pi)
  eye=cpos(a-delta*k,b*.32+offset,elev*k+h*.67)
  if what=='aerea':eye=np.array(pt(a-delta*k,offset,elev*k+h*.62))
  goal=cpos(a+(.6 if what in ('cima','helicoptero') else 2.24),b*.52,.762+h*.7)
  roll=side*.045*dynam
 elif what in ('pov','capo','chao'):
  if what=='capo':eye=cpos(a+1.72,b,1.07+h);goal=cpos(a+18,b+yaw*5,1.88+h*.44);fov=67.
  elif what=='chao':eye=cpos(a+1.97,b, .593+h);goal=cpos(a+22,b+yaw*5,2.35+h*.6);fov=64
  else:
   eye=cpos(x+.33,d+side*.02,1.704+y+nudge);goal=cpos(a+13.91,b+yaw*6.1,.123+h*.69)
   fov=69.+vv*2.9
  roll-=yaw*.21+sub[7]*.3
  if what=='pov' and t<.005:
   # MiMo checks both lanes for the car she is threatening.
   gaze=sin(2*pi*u)*smth(u/.21)*smth((1-u)/.24)
   goal=cpos(a+13.9,d+4.35*gaze,.13+.36*sin(pi*u))
   fov=69.-10.5*smth(u);roll=.023*gaze
 elif what in ('largada','fila','passa','box'):
  offset=(u-.5)*23.2
  if what=='largada':eye=np.array(pt(-35.-e*8.,11.6-14*e,18.-8*e));goal=np.array(pt(-13.+e*6,0,1.2))
  elif what=='fila':eye=np.array(pt(-23.+e*21,-.27,1.24+3.8*e));goal=np.array(pt(-9.+e*16,0,1.3))
  elif what=='passa':eye=np.array(pt(-28+25*u,side*6.15,1.43+1.57*e));goal=np.array(pt(-24.+25.*u,side*2.42,1.26))
  else:eye=cpos(a+6.-e*4.35,b+side*(1.8+2.3*e),1.26+.6*e);goal=target
  roll=-.026*cos(pi*u);fov=47 if what!='box'else 39.
 elif what in ('final','linha','foto','disputa'):
  # The official timing plane intersects the middle of the white stripe.
  if what=='foto':
   eye=np.array(pt(.01,side*7.63,5.03));goal=np.array(pt(.015,-.75,1.));fov=41
  elif what=='linha':
   eye=np.array(pt(.03,side*7.34,5.98+.46*e));goal=np.array(pt(.02,-.36,1.02));fov=56.
  elif what=='final':
   eye=np.array(pt(-1.8,0.,25.4-e*7.5));goal=np.array(pt(.31,0,0));fov=42
  else:eye=cpos(a-5.7,0,17.5-3*e);goal=cpos(a+1,0.,0);fov=45
  roll=0.
 elif what=='pato':
  eye=cpos(a-9,b*.35,4.73);goal=np.array(pt(a+11,2.3,3.16));fov=54;roll=-.063
 elif what=='ilha':
  eye=np.array((cos(u*.85-1.2)*583.,428-e*176,sin(u*.85-1.2)*584.));goal=np.array([0.,0.,0.]);fov=51;roll=.035*sin(u*pi)
 elif what=='feira':
  h0=10.+3.*(1-e)
  eye=cpos(a-6.45,17.62,h0);goal=cpos(a+.95,b*.81+2.52,.61);fov=54;roll=.054
 else:raise KeyError(what)
 return eye,goal,fov,roll,anchor
def botblob():
 g=Geo()
 for i in range(14):
  a=i*pi/7;b=(i+1)*pi/7
  g.add([(0,.082,0),(1.416*cos(a),.082,2.1*sin(a)),(1.416*cos(b),.082,2.1*sin(b))],ink,4,upvec)
 return Model(g)
upvec=(0,1,0)
def flames(j):
 g=Geo()
 for n in [-1,1]:
  with g.move(n*.525,.352,-1.974,rx=-pi/2):
   g.cyl(0,.66,0,.134,1.32,'13c3ff' if j==0 else 'ff2968' if j==1 else 'be54ff',1,0,7,False)
   g.cyl(0,.25,0,.168,.5,'a8ffff' if j==0 else 'ffcb4c',1,0,7,False)
   g.cyl(0,.099,0,.175,.2,'fff9d5',1,0,7,False)
 return Model(g)
def trail(j):
 g=Geo()
 for n in [-1,1]:
  for x in range(3):
   h=.18+.177*x;w=.06 if x==1 else .033
   z0=-1.61;z1=-5.43+(x%2)*1.03
   px=n*(1.14-x*.031)
   g.add([(px,h,z0),(px,h+w,z0),(px*.94,h+w*.5,z1)],['37f5ff','ff404d','ef81ff'][j],9)
 return Model(g)
def shock():
 g=Geo()
 for j in range(2):
  a=1.63-j*.1;b=1.33+j*.36
  for k in range(20):
   t=k*pi/10;u=(k+.88)*pi/10
   g.add([(a*cos(t),.08+j*.4,b*1.66*sin(t)),(a*cos(u),.08+j*.4,b*1.66*sin(u)),(a*cos(u),.144+j*.4,b*1.66*sin(u)),(a*cos(t),.144+j*.4,b*1.66*sin(t))],'63fff3',9)
 return Model(g)
def puffs(color,k=0):
 g=Geo();g.ball(0,0,0,1.,1.,1.,color,9 if k==0 else 1,6,3)
 return Model(g)
def fxbar(color):
 g=Geo();g.cube(0,0,0,.105,.112,.52,color,1);return Model(g)
def wooden():
 g=Geo()
 for i in range(3):
  y=i*.391+.29
  g.cube(0,y,0,1.58,.372,1.253,'b85e35')
  g.cube(0,y-.11,0,1.638,.092,1.301,'fbb758')
  for j in [-1,1]:
   g.cube(j*.72,y,-.65,.145,.399,.092,'ffe6a1')
 g.card(0,.792,-.673,1.12,.746,'cinco')
 for x in [-1,0,1]:
  for t in [-.29,.22]:g.ball(.49*x,1.21,t,.54,.48,.48,'ffe230' if x==0 else 'ff7835',2,7,4)
 return Model(g)
def signals():
 ls=[]
 for c in ['ff1545','3bff7a']:
  g=Geo()
  with g.move(rx=-pi/2):
   g.cyl(0,0,0,.53,.134,c,1,count=18)
   g.cyl(0,.072,0,.39,.038,'ff7655' if c=='ff1545' else 'caff93',1,count=18)
  ls.append(Model(g))
 return ls
class Stage:
 def __init__(self,r):
  self.world=World();self.r=r
  self.models=[[(Model(chassis(i,small)),Model(helmet(i,small)),Model(wheel(i,small)))for i in range(10)]for small in (False,True)]
  self.faces=[Model(face(0,x))for x in range(5)]
  self.sparks=[fxbar(j)for j in (gold,'ff5a23',white,'8efafa')]
  self.smoke=[puffs(x)for x in ['fff5dc','d5ebf3','efe0d9','ffa44d','ff3c44','e6ff2a']]
  self.blob=botblob();self.box=wooden();self.sh=shock();self.sigs=signals()
  self.blast=list(map(flames,range(3)));self.tail=list(map(trail,range(3)))
  self.cones=[(f/60,i,j)for f,k,i,j,*_ in ev if k=='cone']
  self.last=np.zeros(10);self.light=-10
 def car(self,t,clock,q,i,which,focus,reactions):
  r=self.r;s,d,v,lat,h,vy,yaw,tilt,pitch,spin,miles,slip=q[i,:12]
  boosted,rank,draft,shield,inv,tx,leech,air,fin,protect,tread,nitro=q[i,12:]
  P=worldpos(q[i],1.1)
  a=P-r.eye;dist=np.linalg.norm(a)
  if dist>225 or -a@r.orientation[-1,:3]>3.3:return
  stg=which.lstrip('!');camview=(i==focus and stg=='pov')
  if i!=focus and dist<2.8 and stg not in ("linha","foto","disputa","final"):return
  if i==focus and stg in ('capo','chao'):return
  # don't let a passing kart's cockpit cover a close-up
  if i!=focus and stg in ('cara','rosto','olho','box','roda','grid','turbo','seguir','atrás','rastro','frente','lado','trilho'):
   v0=worldpos(q[focus],1.2)-r.eye;scale=float(a@v0/(v0@v0))
   if 0<scale<.79 and np.linalg.norm(v0*scale-a)<1.35:return
  idx=int(s%L);tf0=here(s,d,.015)
  lod=int(dist>42)
  base=tf0@mat(0,h,0,ry=yaw+spin)
  body=base@mat(0,.456+sin(32.5*clock+i)*.009,0,rx=-pitch*.8,rz=tilt*.61)@mat(0,-.456,0)
  c,m,w=self.models[lod][i]
  cast=dist<78
  if camview:
   # Helmet and chest stay behind the visor camera.
   r.put(c,base,cast)
  else:r.put(c,body,cast)
  if not camview:
   alarm=abs(spin)>.17 or h>1.33 or (i in reactions)
   expn=4 if alarm else 3 if (clock+i*.733)%4.09<.112 else 2 if fin>0 and rank==0 else 1 if (v>34 and sin(clock*1.54+i)>.08) else 0
   nod=.037*sin(clock*8.+1.51*i)+.065*tilt
   facept=body@mat(0.,1.636+.018*sin(clock*15.+i),0,ry=clamp(yaw*.75+sin(2.9*clock+i)*.095,-.29,.29),rx=nod,rz=.045*sin(3*clock+i)+tilt*.48)
   r.put(m,facept,cast)
   if dist<49:r.put(self.faces[expn],facept,False)
  step=clamp(-tilt*1.58+yaw*.3,-.44,.44)
  for x,y,z0 in wh:r.put(w,base@mat(x,y,z0,ry=step if z0>0 else 0,rx=miles/.405),cast)
  if camview:return
  if dist<58:
   r.put(self.blob,tf0,False,alpha=True)
   if shield>0:r.put(self.sh,base@mat(y=.045*sin(clock*5)),False,alpha=True)
   if boosted>2 or leech>1 or protect>.1:
    k=(2 if leech else 1 if protect else 0)
    flame=base.copy();flame[:3,2]*=.86+.097*sin(i+34*clock)+.22*vv(v);flame[:3,3]+=base[:3,2]*(flame[:3,2]@base[:3,2]-1.)*1.974
    r.put(self.blast[k],flame,False);r.put(self.tail[k],base,False,alpha=True)
   if slip>.46 and h<.06 and v>5:
    for k in range(2 if dist>28 else 4):
     n=((clock*2.74+i*.21+(k//2)*.5)%1)
     side=(-1 if k%2 else 1)
     a=base@mat(side*(1.+n*.68),.145+n*.55,-1.32-n*4.02,k=(.31+n*.46)*slip)
     r.put(self.smoke[(i+k)%3],a,False,alpha=True)
 def particles(self,t,events,q):
  r=self.r;cnt=0;used=set()
  for f,k,i,j,a,b in reversed(events):
   diff=t-f/60
   if (k!='cone'and diff>.45)or k not in ('bump','wall','cone','leech','land','spin')or(i in used and k!='cone'):continue
   if k=='bump'and a<3.8:continue
   c=measured(f/60);q0=c[i]
   v=worldpos(q0,.588)
   if k=='wall':v=pt(q0[0],q0[1]+.91*j,.51)
   if k in ('leech','bump'):v=(v+worldpos(c[j],.626))*.5
   if k=='cone':v=pt(j,12.85 if j==2303 else 17.55,1.22)
   if k=='land':v=worldpos(q0,.035)
   if np.linalg.norm(r.eye-v)>48:continue
   used.add(i);cnt+=1
   rng=Random(f*137+i)
   l=diff
   for num in range(14 if k=='cone' else 6):
    dx=rng.uniform(-6.,6.);dz=rng.uniform(-5.,5.);dy=rng.uniform(2.,11.) if k=='cone' else rng.uniform(1.,6.62)
    h=dy*l-6.68*l*l
    if h<-.37:continue
    xyz=np.asarray(v)+np.array([dx*l,h,dz*l])+np.array([cos(ang[int(q0[0]%L)]),0,sin(ang[int(q0[0]%L)])])*l*min(22.,q0[2]*.49)
    if k=='cone' or k=='land':
     r.put(self.smoke[(num%3)+(3 if k=='cone'else 0)],mat(*xyz,k=.35+abs(sin(dx))*.36),False,alpha=True)
    else:
     r.put(self.sparks[3 if k=='leech' or b==1 and k=='wall' else num%3],mat(*xyz,ry=atan2(dx,dz),rx=-.63+sin(l*6),k=max(.22,1-l)*1.06),False)
   if cnt>=8:break
 def compose(self,t,i,which,u=.5,dur=4,clock=None,sig=-10.):
  if clock is None:clock=t
  r=self.r;eye,goal,fov,roll,anchor=cam(t,i,which,u,dur,clock)
  self.q=q=measured(t);self.i=i;self.what=which;self.anchor=anchor
  high=which.lstrip('!') in ('ilha','mapa')
  r.begin(eye,goal,fov,roll,clock=clock,w=(87. if high else 33 if which.lstrip('!')in ('frente','cara','rosto','grid','olho','box','roda','turbo')else 46),anchor=anchor,overview=high)
  self.world.put(r,anchor,overview=high,which=which)
  if -4<=sig<=1.2:
   for j in range(5):
    if sig>=0 or (sig+3.5)/.58>=j:r.put(self.sigs[int(sig>=0)],here(0,0)@mat((j-2)*1.63,5.89,-.53),False)
  events=recent(t,1.22)
  reactions=[e[2]for e in events if e[1]in ('spin','cone','wall') and t-e[0]/60<.82]
  for idx in range(10):self.car(t,clock,q,idx,which,i,reactions)
  if not high:
   self.particles(t,events,q)
   for loc,d in [(2303,12.85),(2382,17.55)]:
    if abs((q[i,0]-loc+L/2)%L-L/2)<220:
     for prev,idx,j in self.cones:
      if j==loc and prev<=t<prev+4.:break
     else:r.put(self.box,here(loc,d))
  return r
def vv(v):return clamp(v/60)
if __name__=='__main__':
 import sys
 r=Renderer(*map(int,sys.argv[1:]));stage=Stage(r)
 parts=[(0,5,'largada'),(0,5,'passa'),(0,9,'box'),(4.4,2,'atrás'),(7.8,0,'rosto'),(18.,0,'chase'),(32.2,9,'lado'),(36.8,2,'pov'),(37.36,6,'frente'),(55.47,2,'grupo'),(67.62,3,'aerea'),(85.8,1,'turbo'),(148.2,9,'feira'),(183.8,7,'cima'),(287.7,6,'briga'),(288.1,6,'!roda'),(300.,2,'capo'),(368.4,0,'aerea'),(389.,7,'voar'),(452.96,8,'meio'),(478.61,6,'rastro'),(499.08,6,'foto'),(498.93,6,'final'),(499.35,0,'linha')]
 a=time.time()
 for k,(t,i,n)in enumerate(parts):
  stage.compose(t,i,n,.47,sig=-.29 if t==0 else -10);r.save('tmp/tests/d%02d.jpg'%k)
 print('fps',len(parts)/(time.time()-a))
